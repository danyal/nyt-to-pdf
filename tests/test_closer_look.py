"""Exercise real native-size exports and failure behavior of the local template."""

import json
from html.parser import HTMLParser
from pathlib import Path
import shutil
import tempfile
import unittest

from PIL import Image, ImageChops, ImageDraw

from frame import render as renderer


class CloserLookTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.record = json.loads(renderer.DEFAULT_RECORD.read_text())
        self.record_path = self.root / "edition.json"
        assets = [self.record["image"]]
        if self.record["image"].get("prepared"):
            assets.append(self.record["image"]["prepared"])
        for asset in assets:
            image = self.root / asset["path"]
            image.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(renderer.DEFAULT_RECORD.parent / asset["path"], image)
        self.write_record()
        self.output = self.root / "output"

    def write_record(self):
        self.record_path.write_text(json.dumps(self.record))

    def test_export_is_native_portrait_grayscale_with_panel_levels(self):
        result = renderer.render(self.record_path, self.output)
        with Image.open(result) as panel:
            self.assertEqual(panel.format, "PNG")
            self.assertEqual(panel.size, (1440, 2560))
            self.assertEqual(panel.mode, "L")
            levels = {value for _, value in panel.getcolors(256)}
            self.assertTrue(levels.issubset(set(range(0, 256, 17))))
            self.assertIn(0, levels)
            self.assertIn(255, levels)
        with Image.open(self.output / "a-closer-look-001-master.png") as master:
            self.assertEqual(master.size, (1440, 2560))
            self.assertGreater(len(master.getcolors(256)), len(levels))

    def test_repeat_render_keeps_number_date_and_identical_artifact(self):
        first = renderer.render(self.record_path, self.output)
        first_bytes = first.read_bytes()
        self.assertEqual(renderer.render(self.record_path, self.output).read_bytes(), first_bytes)
        manifest = json.loads((self.output / "a-closer-look-001-manifest.json").read_text())
        self.assertEqual(manifest["edition"], 1)
        self.assertEqual(manifest["publication_date"], "2026-12-06")

    def test_new_assignment_changes_header_without_changing_subject_art(self):
        original = renderer.render(self.record_path, self.output)
        self.record.update(edition=1000, publication_date="2027-01-02")
        self.write_record()
        updated = renderer.render(self.record_path, self.output)
        self.assertEqual(updated.name, "a-closer-look-1000.png")
        with Image.open(original) as first, Image.open(updated) as second:
            self.assertNotEqual(first.crop((0, 0, 1440, 143)).tobytes(), second.crop((0, 0, 1440, 143)).tobytes())
            self.assertEqual(first.crop((0, 144, 1440, 2560)).tobytes(), second.crop((0, 144, 1440, 2560)).tobytes())
        manifest = json.loads((self.output / "a-closer-look-1000-manifest.json").read_text())
        self.assertEqual(manifest["edition"], 1000)
        self.assertEqual(manifest["publication_date"], "2027-01-02")

    def test_copy_overflow_preserves_previous_successful_outputs(self):
        renderer.render(self.record_path, self.output)
        before = {path.name: path.read_bytes() for path in self.output.iterdir()}
        self.record["body"] = "This explanation is far too long for the frame. " * 50
        self.write_record()
        with self.assertRaisesRegex(ValueError, "available readable space"):
            renderer.render(self.record_path, self.output)
        self.assertEqual({path.name: path.read_bytes() for path in self.output.iterdir()}, before)

    def test_changed_artwork_is_rejected_before_publishing(self):
        (self.root / self.record["image"]["path"]).write_bytes(b"unexpected replacement")
        with self.assertRaisesRegex(ValueError, "checksum"):
            renderer.render(self.record_path, self.output)
        self.assertFalse(self.output.exists())

    def test_sources_and_separate_credits_are_required(self):
        for key in ("factual_sources", "footer_story", "footer_image"):
            with self.subTest(key=key):
                original = self.record.pop(key)
                self.write_record()
                with self.assertRaisesRegex(ValueError, "sources and separate"):
                    renderer.render(self.record_path, self.output)
                self.record[key] = original
        self.assertFalse(self.output.exists())

    def test_transparent_background_is_composited_to_pure_white(self):
        image_path = self.root / "transparent.png"
        with Image.new("RGBA", (100, 100), (0, 0, 0, 0)) as source:
            ImageDraw.Draw(source).rectangle((30, 30, 70, 70), fill=(0, 0, 0, 255))
            source.save(image_path)
        master, metrics = renderer.compose(self.record, image_path)
        panel = renderer.panel_treatment(master)
        try:
            x, y, _, _ = metrics["image_box_xywh"]
            for output in (master, panel):
                self.assertEqual(output.getpixel((x + 4, y + 4)), 255)
                self.assertEqual(output.getpixel((x + 50, y + 50)), 0)
                self.assertEqual(output.getpixel((0, 0)), 255)
                self.assertEqual(output.getpixel((1439, 2559)), 255)
        finally:
            master.close()
            panel.close()

    def test_second_paragraph_draws_real_text_in_the_body_area(self):
        record, original = renderer.load_record(self.record_path)
        prepared = record["image"].get("prepared")
        image_path = renderer.checked_asset(self.record_path.parent, prepared) if prepared else original
        with_second, metrics = renderer.compose(record, image_path)
        without_record = dict(record)
        without_record.pop("second_paragraph")
        without_second, _ = renderer.compose(without_record, image_path)
        try:
            self.assertEqual(len(metrics["paragraph_lines"]), 2)
            difference = ImageChops.difference(with_second, without_second)
            try:
                bounds = difference.getbbox()
            finally:
                difference.close()
            self.assertIsNotNone(bounds)
            self.assertGreater(bounds[1], 1950)
            self.assertLessEqual(bounds[3], 2480)
            self.assertGreaterEqual(bounds[0], 80)
            self.assertLessEqual(bounds[2], 1360)
        finally:
            with_second.close()
            without_second.close()

    def test_prepared_art_retains_original_comparison_exports(self):
        result = renderer.render(self.record_path, self.output)
        original_path = self.output / "a-closer-look-001-original.png"
        original_master_path = self.output / "a-closer-look-001-original-master.png"
        self.assertTrue(original_path.is_file())
        with Image.open(result) as prepared, Image.open(original_path) as original:
            self.assertEqual(original.size, (1440, 2560))
            self.assertEqual(original.mode, "L")
            self.assertNotEqual(prepared.crop((0, 685, 1440, 1740)).tobytes(), original.crop((0, 685, 1440, 1740)).tobytes())
            self.assertEqual(prepared.crop((0, 1740, 1440, 2560)).tobytes(), original.crop((0, 1740, 1440, 2560)).tobytes())
        with Image.open(original_master_path) as original_master:
            self.assertEqual(original_master.size, (1440, 2560))

    def test_credit_metadata_does_not_print_on_artwork(self):
        result = renderer.render(self.record_path, self.output)
        original = result.read_bytes()
        self.record["footer_story"] = "A replacement factual-source credit kept in metadata"
        self.record["footer_image"] = "A replacement image credit kept in metadata"
        self.write_record()
        self.assertEqual(renderer.render(self.record_path, self.output).read_bytes(), original)


class RadiolariaTests(unittest.TestCase):
    record_path = renderer.ROOT / "content/closer-look/002-radiolaria.json"

    def test_second_edition_exports_both_paragraphs_and_its_own_provenance(self):
        class PreviewParser(HTMLParser):
            def __init__(self):
                super().__init__()
                self.button_ids = []
                self.text = []

            def handle_starttag(self, tag, attrs):
                if tag == "button":
                    self.button_ids.append(dict(attrs).get("id"))

            def handle_data(self, text):
                self.text.append(text)

        record = json.loads(self.record_path.read_text())
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            result = renderer.render(self.record_path, output)
            with Image.open(result) as panel:
                self.assertEqual(panel.size, (1440, 2560))
                self.assertEqual(panel.mode, "L")
                levels = {value for _, value in panel.getcolors(256)}
                self.assertTrue(levels.issubset(set(range(0, 256, 17))))
            manifest = json.loads((output / "a-closer-look-002-manifest.json").read_text())
            self.assertEqual(manifest["edition"], 2)
            self.assertEqual(manifest["publication_date"], record["publication_date"])
            self.assertIsNone(manifest["prepared_artwork"])
            self.assertFalse(list(output.glob("*-original*.png")))
            paragraphs = manifest["metrics"]["paragraph_lines"]
            self.assertEqual(len(paragraphs), 2)
            self.assertEqual(" ".join(paragraphs[0]).split(), record["body"].split())
            self.assertEqual(" ".join(paragraphs[1]).split(), record["second_paragraph"].split())
            preview = PreviewParser()
            preview.feed((output / "index.html").read_text())
            self.assertNotIn("background", preview.button_ids)
            visible_text = " ".join(preview.text)
            self.assertIn("Ernst Haeckel", visible_text)
            self.assertIn("Adolf Giltsch", visible_text)
            self.assertNotIn("The Met", visible_text)
            self.assertNotIn("AI background extraction", visible_text)

    def test_descender_headline_is_separated_and_illustration_fits_intact(self):
        record, image_path = renderer.load_record(self.record_path)
        master, metrics = renderer.compose(record, image_path)
        try:
            first, second = metrics["headline_boxes_xyxy"]
            self.assertGreaterEqual(second[1] - first[3], 28)
            self.assertLessEqual(second[3], 645)
            with master.crop((80, first[3], 1360, second[1])) as gap:
                self.assertEqual(gap.getextrema(), (255, 255))
            for bounds in (first, second):
                with master.crop(bounds) as line:
                    self.assertEqual(line.getextrema()[0], 0)
            x, y, width, height = metrics["image_box_xywh"]
            with Image.open(image_path) as source:
                self.assertLessEqual(width, source.width)
                self.assertLessEqual(height, source.height)
                self.assertLessEqual(abs(width * source.height - height * source.width), max(source.size))
            self.assertGreaterEqual(x, 80)
            self.assertLessEqual(x + width, 1360)
            self.assertLessEqual(y + height, 1774)
        finally:
            master.close()


class FramedExportTests(unittest.TestCase):
    def test_both_frame_test_exports_add_border_without_resizing_artwork(self):
        records = (renderer.DEFAULT_RECORD, RadiolariaTests.record_path)
        with tempfile.TemporaryDirectory() as directory:
            for record_path in records:
                with self.subTest(record=record_path.name):
                    output = Path(directory) / record_path.stem
                    result = renderer.render(record_path, output)
                    framed_path = result.with_name(result.stem + "-framed.png")
                    with Image.open(result) as plain, Image.open(framed_path) as framed:
                        self.assertEqual(framed.size, (1440, 2560))
                        self.assertEqual(framed.mode, "L")
                        levels = {value for _, value in framed.getcolors(256)}
                        self.assertTrue(levels.issubset(set(range(0, 256, 17))))
                        # Every artwork pixel, including the header, stays at
                        # the same coordinate; only the outer margin changes.
                        with plain.crop((32, 32, 1408, 2528)) as original_center:
                            with framed.crop((32, 32, 1408, 2528)) as framed_center:
                                self.assertEqual(framed_center.tobytes(), original_center.tobytes())
                        for edge in (
                            (0, 0, 1440, 32), (0, 2528, 1440, 2560),
                            (0, 32, 32, 2528), (1408, 32, 1440, 2528),
                        ):
                            with framed.crop(edge) as border:
                                self.assertEqual(border.getextrema(), (0, 0))


if __name__ == "__main__":
    unittest.main()
