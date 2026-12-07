"""Export and independently verify the self-contained hosted generation trial.

    python -m frame.export_automation_trial

Only explicitly selected public prototype sources/assets enter the archive.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image

from .render import render


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT = ROOT / ".local/closer-look/automation-trial"
FIXTURE = "content/closer-look/002-radiolaria-illustrated.json"
ARCHIVE_NAME = "a-closer-look-automation-trial.zip"

# Source => archive path. Do not replace this with directory recursion.
SOURCES = {
    "frame/__init__.py": "frame/__init__.py",
    "frame/render.py": "frame/render.py",
    "assets/fonts/librebodoni/LibreBodoni[wght].ttf": "assets/fonts/librebodoni/LibreBodoni[wght].ttf",
    "assets/fonts/librebodoni/OFL.txt": "assets/fonts/librebodoni/OFL.txt",
    "assets/fonts/librebodoni/SOURCE.json": "assets/fonts/librebodoni/SOURCE.json",
    "assets/fonts/sourcesans3/SourceSans3[wght].ttf": "assets/fonts/sourcesans3/SourceSans3[wght].ttf",
    "assets/fonts/sourcesans3/OFL.txt": "assets/fonts/sourcesans3/OFL.txt",
    "assets/fonts/sourcesans3/SOURCE.json": "assets/fonts/sourcesans3/SOURCE.json",
    FIXTURE: FIXTURE,
    "content/closer-look/assets/radiolaria-cromyatractus.jpg": "content/closer-look/assets/radiolaria-cromyatractus.jpg",
    "content/closer-look/assets/radiolaria-eink-illustration-v1.png": "content/closer-look/assets/radiolaria-eink-illustration-v1.png",
    "content/closer-look/assets/radiolaria-eink-illustration-v1.prompt.txt": "content/closer-look/assets/radiolaria-eink-illustration-v1.prompt.txt",
    "docs/automation-trial/README.md": "README.md",
    "docs/automation-trial/GENERATION-PROMPT.txt": "GENERATION-PROMPT.txt",
    "docs/automation-trial/EDITION-CONTRACT.md": "EDITION-CONTRACT.md",
    "docs/automation-trial/requirements.txt": "requirements.txt",
}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_png(path, *, framed=False):
    with Image.open(path) as image:
        image.load()
        if image.format != "PNG" or image.size != (1440, 2560) or image.mode != "L":
            raise ValueError(f"Invalid native PNG: {path.name}")
        values = {value for _count, value in image.getcolors(256)}
        if not values.issubset(set(range(0, 256, 17))):
            raise ValueError(f"PNG has values outside the 16-gray palette: {path.name}")
        if framed:
            for edge in ((0, 0, 1440, 32), (0, 2528, 1440, 2560), (0, 0, 32, 2560), (1408, 0, 1440, 2560)):
                if image.crop(edge).getextrema() != (0, 0):
                    raise ValueError("Black border is incomplete")
        return {"size_px": list(image.size), "mode": image.mode, "gray_values": sorted(values)}


def make_archive(staging, destination):
    # Fixed metadata and sorted paths make repeated exports byte-reproducible.
    with ZipFile(destination, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(staging.rglob("*")):
            if not path.is_file():
                continue
            info = ZipInfo(path.relative_to(staging).as_posix(), date_time=(2026, 12, 6, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)


def verify_archive(archive_path):
    with tempfile.TemporaryDirectory(prefix="closer-look-trial-check-") as temporary:
        extracted = Path(temporary)
        with ZipFile(archive_path) as archive:
            if archive.testzip() is not None:
                raise ValueError("Trial ZIP integrity failure")
            archive.extractall(extracted)
        manifest = json.loads((extracted / "bundle-manifest.json").read_text())
        expected = set(manifest["files"]) | {"bundle-manifest.json"}
        actual = {path.relative_to(extracted).as_posix() for path in extracted.rglob("*") if path.is_file()}
        if actual != expected:
            raise ValueError("Trial ZIP file set differs from its manifest")
        for relative, details in manifest["files"].items():
            if sha256(extracted / relative) != details["sha256"]:
                raise ValueError(f"Trial ZIP hash mismatch: {relative}")
        environment = os.environ.copy()
        environment.pop("PYTHONPATH", None)
        subprocess.run(
            [sys.executable, "-m", "frame.render", "--record", FIXTURE, "--output-dir", "verified-fixture"],
            cwd=extracted, env=environment, check=True, capture_output=True, text=True,
        )
        checks = {}
        for suffix in ("", "-framed"):
            name = f"a-closer-look-002{suffix}.png"
            result = extracted / "verified-fixture" / name
            checks[name] = validate_png(result, framed=bool(suffix))
            if result.read_bytes() != (extracted / "examples" / name).read_bytes():
                raise ValueError(f"Extracted fixture render differs from bundled example: {name}")
        with Image.open(extracted / "verified-fixture/a-closer-look-002.png") as plain:
            with Image.open(extracted / "verified-fixture/a-closer-look-002-framed.png") as framed:
                if plain.crop((32, 32, 1408, 2528)).tobytes() != framed.crop((32, 32, 1408, 2528)).tobytes():
                    raise ValueError("Border changed interior pixels")
        return {"status": "passed", "method": "extract archive and render fixture using only bundled project files", "files_verified": len(actual), "fixture_outputs": checks}


def export(output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / ARCHIVE_NAME
    with tempfile.TemporaryDirectory(prefix="closer-look-trial-build-") as temporary:
        staging = Path(temporary)
        for source, relative in SOURCES.items():
            target = staging / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / source, target)
        with tempfile.TemporaryDirectory(prefix="closer-look-trial-fixture-") as fixture_dir:
            fixture_output = Path(fixture_dir)
            render(ROOT / FIXTURE, fixture_output)
            for suffix in ("", "-framed"):
                filename = f"a-closer-look-002{suffix}.png"
                target = staging / "examples" / filename
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(fixture_output / filename, target)
        files = {
            path.relative_to(staging).as_posix(): {"sha256": sha256(path), "bytes": path.stat().st_size}
            for path in sorted(staging.rglob("*")) if path.is_file()
        }
        manifest = {"kind": "a-closer-look-hosted-generation-trial", "version": 1, "trial_only": True,
                    "fixture_record": FIXTURE, "next_trial_edition": 3, "next_trial_date": "2026-12-08", "files": files}
        (staging / "bundle-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        make_archive(staging, destination)
    validation = verify_archive(destination)
    validation.update({"archive": destination.name, "archive_sha256": sha256(destination), "archive_bytes": destination.stat().st_size})
    (output_dir / "validation.json").write_text(json.dumps(validation, indent=2) + "\n")
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    print(export(args.output_dir))


if __name__ == "__main__":
    main()
