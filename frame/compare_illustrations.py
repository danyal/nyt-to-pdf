"""Build the source-versus-redraw comparison and native device-test ZIP."""

import argparse
import hashlib
import html
import json
from pathlib import Path
import shutil
import zipfile

from PIL import Image

from .render import ROOT, SIZE, render


STUDIES = (
    (1, "Music made of glass", "glass-armonica"),
    (2, "Built by one cell", "radiolaria"),
)
CONTENT = ROOT / "content/closer-look"


def build(output):
    output = Path(output)
    entries = []
    records = []
    for number, title, slug in STUDIES:
        for version in ("current", "regenerated"):
            suffix = "-illustrated" if version == "regenerated" else ""
            record_path = CONTENT / f"{number:03d}-{slug}{suffix}.json"
            record = json.loads(record_path.read_text())
            records.append({"edition": number, "version": version, "record": str(record_path.relative_to(ROOT))})
            folder = output / f"{number:03d}-{version}"
            render(record_path, folder)
            for framed in (False, True):
                source_suffix = "-framed" if framed else ""
                treatment = "black-border" if framed else "no-border"
                name = f"{number:03d}-{version}-{treatment}.png"
                target = output / name
                shutil.copyfile(folder / f"a-closer-look-{number:03d}{source_suffix}.png", target)
                with Image.open(target) as image:
                    assert image.format == "PNG" and image.mode == "L" and image.size == SIZE
                    assert {v for _, v in image.getcolors(256)} <= set(range(0, 256, 17))
                entries.append({"file": name, "sha256": hashlib.sha256(target.read_bytes()).hexdigest()})

    archive = output / "a-closer-look-illustration-comparison.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        for entry in entries:
            bundle.write(output / entry["file"], entry["file"])
    (output / "comparison-manifest.json").write_text(json.dumps({
        "profile": "1440x2560 portrait, 16 fixed grays, approximately 94 ppi",
        "border_px": 32, "records": records, "files": entries,
        "status": "Current editions reported good on device; regenerated variants await device comparison",
    }, indent=2) + "\n")
    (output / "index.html").write_text(comparison_html())
    return archive


def comparison_html():
    sections = []
    for number, title, _ in STUDIES:
        cards = []
        for version, label in (("current", "Current — device-tested"), ("regenerated", "Regenerated — interpretive illustration")):
            prefix = f"{number:03d}-{version}"
            cards.append(f'''<figure>
<figcaption>{html.escape(label)}</figcaption>
<a class="image-link" data-prefix="{prefix}" href="{prefix}-black-border.png"><img data-prefix="{prefix}" src="{prefix}-black-border.png" width="1440" height="2560" alt="{html.escape(title)}: {version}"></a>
<p><a class="download" data-prefix="{prefix}" href="{prefix}-black-border.png" download>Download native PNG</a> · <a href="{prefix}/">Full preview</a></p>
</figure>''')
        sections.append(f'<section><h2>{number:03d} — {html.escape(title)}</h2><div class="pair">{"".join(cards)}</div></section>')
    return '''<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>A Closer Look · Illustration comparison</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#e9e8e4;color:#242424;font:15px system-ui,sans-serif}
header,main,footer{max-width:1200px;margin:auto;padding:24px}h1{margin:0 0 10px;font-size:25px}h2{margin:0 0 16px;font-size:20px}
p{line-height:1.6}header p{max-width:900px;color:#5e5d57}.toolbar{display:flex;gap:12px;align-items:center;flex-wrap:wrap}
button{padding:9px 13px;background:transparent;border:1px solid #aaa9a2;border-radius:4px;cursor:pointer}button[aria-pressed=true]{background:#242424;color:white;border-color:#242424}
a{color:inherit;text-underline-offset:3px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:24px}section{margin:0 0 48px}figure{margin:0}figcaption{font-weight:600;margin-bottom:12px}
img{display:block;width:100%;height:auto;background:white;box-shadow:0 4px 16px #0001}figure p{font-size:14px;margin-top:12px}footer{color:#5e5d57;padding-top:0}
@media(max-width:600px){header,main,footer{padding:16px}.pair{gap:12px}figcaption{font-size:13px;min-height:34px}}
</style>
<header><h1>A Closer Look · Source images and regenerated artwork</h1>
<p>The current versions are the ones reported good on the frame. The redraws use clearer contours and deliberately grouped shading. Main copy, typography and layout stay the same; the small subtitle identifies the new illustration. Compare on the device before deciding which treatment to use.</p>
<div class="toolbar"><button id="border" aria-pressed="true">32px black border</button><button id="plain" aria-pressed="false">No border (diagnostic)</button><a href="a-closer-look-illustration-comparison.zip" download>Download all 8 device-test PNGs</a></div></header>
<main>''' + "".join(sections) + '''</main>
<footer>Every download is 1440 × 2560 pixels, opaque grayscale, with 16 fixed gray values. No version has been declared better on the device yet. Regenerated images are interpretive illustrations, not exact museum or specimen reproductions. Built-in imagegen prompts and source/asset hashes are saved with the content records. <a href="comparison-manifest.json">Export manifest</a></footer>
<script>
const plain=document.querySelector('#plain'),border=document.querySelector('#border');
function showBorder(active){const suffix=active?'-black-border.png':'-no-border.png';document.querySelectorAll('[data-prefix]').forEach(el=>{const file=el.dataset.prefix+suffix;if(el.tagName==='IMG')el.src=file;else el.href=file});plain.setAttribute('aria-pressed',!active);border.setAttribute('aria-pressed',active)}
plain.onclick=()=>showBorder(false);border.onclick=()=>showBorder(true);
showBorder(true);
</script></html>'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / ".local/closer-look/illustration-tests")
    args = parser.parse_args()
    print(build(args.output_dir))


if __name__ == "__main__":
    main()
