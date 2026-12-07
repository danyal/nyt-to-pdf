"""Render A Closer Look template studies without changing the NYT service.

    python -m frame.render --output-dir .local/closer-look/001

Pixel sizes are the display contract. PNG DPI metadata is only a viewing hint.
"""

import argparse
from datetime import date
import hashlib
import html
import json
from pathlib import Path
import tempfile

from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RECORD = ROOT / "content/closer-look/001-glass-armonica.json"
SIZE = (1440, 2560)
PPI = 94
MARGIN = 80
INK = 0
PAPER = 255
BODY_SIZE = 44
BODY_LEADING = 59
FRAME_BORDER = 32
SERIF = ROOT / "assets/fonts/librebodoni/LibreBodoni[wght].ttf"
SANS = ROOT / "assets/fonts/sourcesans3/SourceSans3[wght].ttf"


def font(path, size, weight):
    face = ImageFont.truetype(str(path), size)
    face.set_variation_by_axes([weight])
    return face


def text_width(draw, text, face, tracking=0):
    if not tracking:
        return draw.textlength(text, font=face)
    return sum(draw.textlength(ch, font=face) for ch in text) + tracking * max(0, len(text) - 1)


def put_text(draw, xy, text, face, *, tracking=0, right=None):
    """Place text by its visible top, preserving its actual glyph bounds."""
    x, y = xy
    width = text_width(draw, text, face, tracking)
    if right is not None:
        x = right - width
    if x < MARGIN or x + width > SIZE[0] - MARGIN + 1:
        raise ValueError(f"Text exceeds horizontal safe area: {text!r}")
    if tracking:
        # Use a shared baseline, rather than aligning each letter's ink top.
        top = face.getbbox(text)[1]
        for ch in text:
            draw.text((x, y - top), ch, font=face, fill=INK)
            x += draw.textlength(ch, font=face) + tracking
    else:
        draw.text((x, y - face.getbbox(text)[1]), text, font=face, fill=INK)
    return width


def wrap_text(draw, text, face, width):
    lines = []
    line = ""
    for word in text.split():
        candidate = f"{line} {word}".strip()
        if text_width(draw, candidate, face) <= width:
            line = candidate
        else:
            if not line or text_width(draw, word, face) > width:
                raise ValueError(f"Word exceeds text area: {word!r}")
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def load_record(path):
    record = json.loads(path.read_text())
    if " ".join(record["headline_lines"]).isupper():
        raise ValueError("Main headlines must use sentence case, not all caps")
    date.fromisoformat(record["publication_date"])
    if (type(record["edition"]) is not int or record["edition"] < 0
            or (record["edition"] == 0 and record.get("trial") is not True)):
        raise ValueError("Edition must be positive, or zero for a test edition")
    if not record.get("factual_sources") or not record.get("footer_story") or not record.get("footer_image"):
        raise ValueError("Factual sources and separate story/image credits are required")
    if record["image"]["license"] != "CC0-1.0":
        raise ValueError("This prototype supports explicitly CC0 image assets")
    image_path = checked_asset(path.parent, record["image"])
    return record, image_path


def checked_asset(directory, asset):
    image_path = (directory / asset["path"]).resolve()
    if not image_path.is_relative_to(directory.resolve()):
        raise ValueError("Artwork must stay inside the edition content directory")
    if hashlib.sha256(image_path.read_bytes()).hexdigest() != asset["sha256"]:
        raise ValueError("Artwork checksum does not match the reviewed source")
    return image_path


def compose(record, image_path):
    canvas = Image.new("L", SIZE, PAPER)
    draw = ImageDraw.Draw(canvas)
    header = font(SANS, 32, 600)
    header_number = font(SANS, 32, 400)
    date_face = font(SANS, 30, 500)
    title_face = font(SERIF, 182, 500)
    object_face = font(SANS, 48, 650)
    detail_face = font(SANS, 35, 400)
    body_face = font(SANS, BODY_SIZE, 400)

    name_width = put_text(draw, (MARGIN, 83), record["series"], header, tracking=4)
    number = f"{record['edition']:03d}"
    number_x = MARGIN + name_width + 32
    put_text(draw, (number_x, 83), number, header_number, tracking=2)
    day = date.fromisoformat(record["publication_date"])
    month = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")[day.month - 1]
    label = f"{month} {day.day:02d}, {day.year}"
    date_width = text_width(draw, label, date_face, 1)
    if number_x + text_width(draw, number, header_number, 2) + 48 > SIZE[0] - MARGIN - date_width:
        raise ValueError("Series, number and date collide in the header")
    put_text(draw, (MARGIN, 85), label, date_face, tracking=1, right=SIZE[0] - MARGIN)
    draw.line((MARGIN, 143, SIZE[0] - MARGIN, 143), fill=INK, width=3)

    if len(record["headline_lines"]) != 2:
        raise ValueError("Template 01 expects a two-line headline")
    headline_boxes = []
    title_y = 234
    for i, line in enumerate(record["headline_lines"]):
        bounds = title_face.getbbox(line)
        height = bounds[3] - bounds[1]
        if title_y + height > 645:
            raise ValueError("Headline exceeds its readable layout area")
        width = put_text(draw, (MARGIN, title_y), line, title_face)
        headline_boxes.append((MARGIN, title_y, MARGIN + width, title_y + height))
        # Visible-top placement needs extra room when a line contains descenders.
        title_y = max(234 + (i + 1) * 192, title_y + height + 28)

    # Composite prepared transparency onto flat white before grayscale mapping.
    # A prepared derivative can be compared against its retained source image.
    with Image.open(image_path) as source:
        source.load()
        rgba = source.convert("RGBA")
        with Image.new("RGBA", rgba.size, (255, 255, 255, 255)) as paper:
            paper.alpha_composite(rgba)
            artwork = ImageOps.grayscale(paper)
        rgba.close()
    image_size = (min(1200, artwork.width), min(1050, artwork.height))
    artwork.thumbnail(image_size, Image.Resampling.LANCZOS)
    image_box = ((SIZE[0] - artwork.width) // 2, 685, artwork.width, artwork.height)
    canvas.paste(artwork, image_box[:2])
    artwork.close()

    put_text(draw, (MARGIN, 1774), record["object_name"], object_face, tracking=1)
    put_text(draw, (MARGIN, 1850), record["object_detail"], detail_face)

    paragraphs = [record["body"]]
    if record.get("second_paragraph"):
        paragraphs.append(record["second_paragraph"])
    body_lines = []
    paragraph_lines = []
    y = 1950
    for paragraph in paragraphs:
        lines = wrap_text(draw, paragraph, body_face, 1200)
        height = (len(lines) - 1) * BODY_LEADING + body_face.getbbox(paragraph)[3] - body_face.getbbox(paragraph)[1]
        if y + height > SIZE[1] - MARGIN:
            raise ValueError("Body copy exceeds available readable space; edit it instead of shrinking type")
        for i, line in enumerate(lines):
            put_text(draw, (MARGIN, y + i * BODY_LEADING), line, body_face)
        y += len(lines) * BODY_LEADING + 34
        body_lines.extend(lines)
        paragraph_lines.append(lines)
    return canvas, {
        "image_box_xywh": image_box,
        "headline_px": 182,
        "headline_boxes_xyxy": headline_boxes,
        "body_px": BODY_SIZE,
        "body_lines": body_lines,
        "paragraph_lines": paragraph_lines,
        "smallest_type_px": 30,
        "safe_margin_px": MARGIN,
    }


def panel_treatment(master):
    """Sixteen fixed gray values; avoid noisy dithering in the photo and text."""
    return master.point([min(15, (v + 8) // 17) * 17 for v in range(256)])


def framed_copy(image):
    """Add a native-pixel border inside the safe margin, without resizing art."""
    framed = image.copy()
    ImageDraw.Draw(framed).rectangle((0, 0, SIZE[0] - 1, SIZE[1] - 1), outline=INK, width=FRAME_BORDER)
    return framed


def save_png(image, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=destination.parent, suffix=".png", delete=False) as output:
            temporary = Path(output.name)
        image.save(temporary, "PNG", dpi=(PPI, PPI))
        with Image.open(temporary) as check:
            check.load()
            if check.format != "PNG" or check.mode != "L" or check.size != SIZE:
                raise ValueError("Rendered PNG does not match the display profile")
        temporary.replace(destination)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def preview_html(record, base):
    title = html.escape(record["series"].title())
    headline = html.escape(" ".join(record["headline_lines"]))
    prepared = record["image"].get("prepared")
    prepared_label = prepared.get("preview_label", "Clean background") if prepared else ""
    reference_label = prepared.get("reference_label", "Original photo") if prepared else ""
    image_controls = f'<button id="background" aria-pressed="true">{html.escape(prepared_label)}</button>' if prepared else ""
    prepared_label_js = json.dumps(prepared_label).replace("<", "\\u003c")
    reference_label_js = json.dumps(reference_label).replace("<", "\\u003c")
    original_suffix = "-original" if prepared else ""
    sources = " · ".join(f'<a href="{html.escape(source["url"], quote=True)}">{html.escape(source["title"])}</a>' for source in record["factual_sources"])
    image_note = html.escape(f"Image: {record['image']['credit']} · {record['image']['license']}.")
    if prepared:
        image_note = html.escape(f"Reference image: {record['image']['credit']} · {record['image']['license']}.")
        image_note += " Displayed treatment: " + html.escape(prepared["method"]) + ". Reference retained for comparison."
    else:
        image_note += " " + html.escape(record["image"].get("depiction", "Original source image")) + "."
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · {record['edition']:03d} template preview</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#e9e8e4;color:#242424;font:15px system-ui,sans-serif}}
header{{padding:24px 32px;display:flex;gap:18px;align-items:center;flex-wrap:wrap;border-bottom:1px solid #d1d0cb}}
h1{{font-size:18px;margin:0}}.meta{{color:#686761;flex:1}}button,a{{color:inherit}}button{{background:transparent;border:1px solid #b8b7b0;border-radius:4px;padding:8px 12px;cursor:pointer}}
button[aria-pressed=true]{{background:#292929;color:white;border-color:#292929}}
main{{padding:32px;display:flex;justify-content:center}}.frame{{background:#141414;padding:15px;box-shadow:0 12px 35px #0002;line-height:0}}
body.no-frame .frame{{padding:0;background:transparent;box-shadow:none}}
img{{display:block;width:auto;height:calc(100vh - 190px);max-width:calc(100vw - 94px);object-fit:contain;background:white}}
body.actual img{{width:1440px;height:2560px;max-width:none}}body.actual main{{display:block;width:max-content;margin:auto}}
footer{{max-width:900px;margin:0 auto;padding:0 32px 32px;line-height:1.65;color:#686761}}footer a{{text-underline-offset:3px}}
@media(max-width:640px){{header{{padding:16px}}main{{padding:20px 12px}}.frame{{padding:10px}}img{{height:auto;width:100%;max-width:calc(100vw - 44px)}}footer{{padding:0 16px 24px}}}}
</style>
<header><h1>{title}</h1><span class="meta">Edition {record['edition']:03d} · Template study 02</span>
<button id="panel" aria-pressed="true">16 gray levels</button><button id="master" aria-pressed="false">Grayscale master</button>
{image_controls}<button id="frame-toggle" aria-pressed="true">Frame surround</button>
<button id="zoom" aria-pressed="false">Actual pixels</button>
<span>Download PNG:</span><a id="download" href="{base}-framed.png" download>32px black border</a>
<a id="download-plain" href="{base}.png" download>No border (diagnostic)</a></header>
<main><div class="frame"><img id="art" src="{base}-framed.png" width="1440" height="2560" alt="{headline}"></div></main>
<footer>Native portrait export: 1440 × 2560 pixels · approximately 94 ppi · 16 fixed gray levels.
The frame surround simulates the hardware. The selected native export includes a 32px black border inside the canvas; the unframed file remains available for diagnostics. Fit-to-window scaling cannot establish physical-frame legibility.
<br>Body: 44 px (about 34 pt on the panel). Header: 30–32 px. Margins: 80 px.
<br>{image_note}
<br>{sources} · <a href="{base}-manifest.json">Render details</a></footer>
<script>
const art=document.querySelector('#art'), panel=document.querySelector('#panel'), master=document.querySelector('#master');
const background=document.querySelector('#background');let isPanel=true,isClean=true;
function updateImage(){{const name='{base}'+(isClean?'':'{original_suffix}');art.src=name+(isPanel?'-framed.png':'-master.png');document.querySelector('#download').href=name+'-framed.png';document.querySelector('#download-plain').href=name+'.png'}}
function treatment(value){{isPanel=value;updateImage();panel.setAttribute('aria-pressed',isPanel);master.setAttribute('aria-pressed',!isPanel)}}
panel.onclick=()=>treatment(true);master.onclick=()=>treatment(false);
if(background) background.onclick=function(){{isClean=!isClean;this.setAttribute('aria-pressed',isClean);this.textContent=isClean?{prepared_label_js}:{reference_label_js};updateImage()}};
document.querySelector('#frame-toggle').onclick=function(){{const hidden=document.body.classList.toggle('no-frame');this.setAttribute('aria-pressed',!hidden)}};
document.querySelector('#zoom').onclick=function(){{const active=document.body.classList.toggle('actual');this.setAttribute('aria-pressed',active);this.textContent=active?'Fit to window':'Actual pixels'}};
</script></html>
"""


def render(record_path, output_dir):
    record_path, output_dir = Path(record_path), Path(output_dir)
    record, original_path = load_record(record_path)
    prepared = record["image"].get("prepared")
    if prepared and prepared["source_sha256"] != record["image"]["sha256"]:
        raise ValueError("Prepared artwork does not belong to this source image")
    image_path = checked_asset(record_path.parent, prepared) if prepared else original_path
    master, metrics = compose(record, image_path)
    panel = panel_treatment(master)
    base = f"a-closer-look-{record['edition']:03d}"
    original_master = original_panel = None
    try:
        if prepared:
            original_master, _ = compose(record, original_path)
            original_panel = panel_treatment(original_master)
            save_png(original_master, output_dir / f"{base}-original-master.png")
            save_png(original_panel, output_dir / f"{base}-original.png")
            with framed_copy(original_panel) as framed:
                save_png(framed, output_dir / f"{base}-original-framed.png")
        save_png(master, output_dir / f"{base}-master.png")
        save_png(panel, output_dir / f"{base}.png")
        with framed_copy(panel) as framed:
            save_png(framed, output_dir / f"{base}-framed.png")
        preview = preview_html(record, base)
        (output_dir / "index.html").write_text(preview)
        manifest = {
            "series": record["series"], "edition": record["edition"],
            "publication_date": record["publication_date"], "profile": "place-play-32-portrait",
            "size_px": SIZE, "approx_ppi": PPI, "gray_values": sorted(panel.getcolors(256), key=lambda v: v[1]),
            "metrics": metrics,
            "record_sha256": hashlib.sha256(record_path.read_bytes()).hexdigest(),
            "artwork_sha256": record["image"]["sha256"],
            "prepared_artwork": prepared,
            "printed_credits": False,
            "frame_surround_in_export": False,
            "framed_variant": {
                "filename": f"{base}-framed.png", "border_px": FRAME_BORDER,
                "sha256": hashlib.sha256((output_dir / f"{base}-framed.png").read_bytes()).hexdigest(),
            },
            "png_sha256": hashlib.sha256((output_dir / f"{base}.png").read_bytes()).hexdigest(),
            "fonts": [{"file": str(p.relative_to(ROOT)), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in (SERIF, SANS)],
            "review_status": "local template study; not validated on the physical panel",
        }
        (output_dir / f"{base}-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    finally:
        panel.close()
        master.close()
        if original_master is not None:
            original_master.close()
        if original_panel is not None:
            original_panel.close()
    return output_dir / f"{base}.png"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path, default=DEFAULT_RECORD)
    parser.add_argument("--output-dir", type=Path, default=ROOT / ".local/closer-look/001")
    args = parser.parse_args()
    print(render(args.record, args.output_dir))


if __name__ == "__main__":
    main()
