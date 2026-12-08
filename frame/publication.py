"""Atomic prepared-edition publication and read-only display delivery."""

from dataclasses import dataclass
from datetime import date, datetime, timedelta
import fcntl
import hashlib
import json
import logging
import os
from pathlib import Path
import re
import struct
import tempfile
from zoneinfo import ZoneInfo

LOGGER = logging.getLogger(__name__)
PACIFIC = ZoneInfo("America/Los_Angeles")
SHA = re.compile(r"[0-9a-f]{64}")
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def parse_date(value):
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError("Expected YYYY-MM-DD")
    return parsed


def publication_day(now=None):
    now = now or datetime.now(PACIFIC)
    if now.tzinfo is None:
        raise ValueError("Publication clocks must include a timezone")
    local = now.astimezone(PACIFIC)
    return local.date() - timedelta(days=local.hour < 5)


def artifact_path(root, digest):
    if not isinstance(digest, str) or not SHA.fullmatch(digest):
        raise ValueError("Invalid artifact identity")
    root = Path(root).resolve()
    path = root / "artifacts" / (digest + ".png")
    if path.is_symlink() or not path.resolve().is_relative_to(root):
        raise ValueError("Artifact leaves publication storage")
    return path


def validate_png_bytes(data):
    # A bounded header/hash check for readers; full pixel validation is done on publish.
    if not 33 <= len(data) <= 25_000_000 or data[:8] != PNG_SIGNATURE or data[12:16] != b"IHDR":
        raise ValueError("Invalid PNG")
    if struct.unpack(">II", data[16:24]) != (1440, 2560) or data[24:26] != b"\x08\x00":
        raise ValueError("Expected opaque 1440 x 2560 grayscale PNG")


@dataclass(frozen=True)
class Edition:
    number: int
    day: date
    digest: str
    path: Path

    @property
    def image_url(self):
        return f"/image/closer-look/{self.digest}.png"


def load_edition(root, day=None, *, test=False):
    root = Path(root).resolve()
    manifest = root / "test-edition.json" if test else root / "editions" / (day.isoformat() + ".json")
    if manifest.is_symlink() or not manifest.resolve().is_relative_to(root):
        raise ValueError("Manifest leaves publication storage")
    data = json.loads(manifest.read_text())
    if test:
        day = parse_date(data["publication_date"])
    if data.get("schema_version") != 1 or data.get("publication_date") != day.isoformat():
        raise ValueError("Invalid publication manifest")
    number = data.get("edition")
    if (type(number) is not int or (number != 0 if test else number < 1)
            or data.get("border_px") != 32 or bool(data.get("test")) != test):
        raise ValueError("Invalid edition metadata")
    path = artifact_path(root, data["png_sha256"])
    pixels = path.read_bytes()
    validate_png_bytes(pixels)
    if hashlib.sha256(pixels).hexdigest() != data["png_sha256"]:
        raise ValueError("Published PNG checksum changed")
    return Edition(number, day, data["png_sha256"], path)


def prepared_days(root):
    days = []
    for path in (Path(root) / "editions").glob("*.json"):
        try:
            days.append(parse_date(path.stem))
        except ValueError:
            continue
    return sorted(days)


def select_edition(root, *, day=None, exact=False):
    day = day or publication_day()
    candidates = [day] if exact else [d for d in reversed(prepared_days(root)) if d <= day]
    for candidate in candidates:
        try:
            return load_edition(root, candidate)
        except (OSError, ValueError, KeyError, TypeError, struct.error):
            LOGGER.warning("Prepared A Closer Look edition is unavailable: %s", candidate)
    if not exact:
        edition = test_edition(root)
        if edition and edition.day <= day:
            return edition
    return None


def test_edition(root):
    try:
        return load_edition(root, test=True)
    except (OSError, ValueError, KeyError, TypeError, struct.error):
        return None


def status(root):
    day = publication_day()
    edition = select_edition(root, day=day)
    upcoming = None
    for candidate in prepared_days(root):
        if candidate > day:
            upcoming = select_edition(root, day=candidate, exact=True)
            if upcoming:
                break
    worker = None
    worker_path = Path(root) / 'worker-status.json'
    try:
        if not worker_path.is_symlink() and worker_path.stat().st_size <= 16000:
            saved = json.loads(worker_path.read_text())
            allowed = ('enabled', 'state', 'stage', 'timezone', 'reserve_target_days', 'heartbeat_utc',
                       'target_date', 'target_edition', 'last_error', 'last_started_utc', 'last_success_utc',
                       'last_published_date', 'last_published_edition', 'last_failed_utc', 'ready_future_days', 'deadline_missed')
            worker = {key: value for key, value in saved.items() if key in allowed and
                      (value is None or type(value) in (str, bool, int))}
    except (OSError, ValueError, TypeError, AttributeError):
        pass
    return {"mode": "closer-look", "publication_day": day.isoformat(),
            "ready": edition is not None,
            "edition": edition.number if edition else None,
            "test_edition": edition.number == 0 if edition else False,
            "publication_date": edition.day.isoformat() if edition else None,
            "stale": edition.day < day if edition else None,
            "next_prepared_date": upcoming.day.isoformat() if upcoming else None,
            "next_prepared_edition": upcoming.number if upcoming else None,
            "worker": worker}


def _immutable_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        temporary.chmod(0o644)
        try:
            path.hardlink_to(temporary)
        except FileExistsError:
            if path.read_bytes() != data:
                raise ValueError("Immutable publication already exists with different content")
        descriptor = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def publish(root, record_path, render_manifest_path, png_path, *, test=False):
    """Commit one validated dated edition; the first production edition must be 001."""
    from PIL import Image

    record_path, render_manifest_path, png_path = map(Path, (record_path, render_manifest_path, png_path))
    record_bytes = record_path.read_bytes()
    record = json.loads(record_bytes)
    rendered = json.loads(render_manifest_path.read_text())
    number, day = record["edition"], parse_date(record["publication_date"])
    headline = " ".join(record["headline_lines"])
    valid_assignment = type(number) is int and ((number == 0 and record.get("trial") is True) if test else (number >= 1 and record.get("trial") is False))
    if type(number) is not int or not valid_assignment or headline.isupper():
        raise ValueError("Production requires an assigned edition and a sentence-case headline")
    if rendered["record_sha256"] != hashlib.sha256(record_bytes).hexdigest():
        raise ValueError("Record differs from the rendered edition")
    if rendered["edition"] != number or rendered["publication_date"] != day.isoformat():
        raise ValueError("Rendered header and assignment differ")
    pixels = png_path.read_bytes()
    validate_png_bytes(pixels)
    digest = hashlib.sha256(pixels).hexdigest()
    if rendered["framed_variant"]["sha256"] != digest or rendered["framed_variant"]["border_px"] != 32:
        raise ValueError("Expected the validated bordered export")
    with Image.open(png_path) as image:
        image.load()
        if image.mode != "L" or image.size != (1440, 2560):
            raise ValueError("Invalid display profile")
        if not {value for count, value in image.getcolors(256)} <= set(range(0, 256, 17)):
            raise ValueError("Invalid grayscale palette")
        for box in ((0, 0, 1440, 32), (0, 2528, 1440, 2560), (0, 0, 32, 2560), (1408, 0, 1440, 2560)):
            if image.crop(box).getextrema() != (0, 0):
                raise ValueError("Incomplete black border")
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    manifest = {"schema_version": 1, "edition": number, "publication_date": day.isoformat(),
                "png_sha256": digest, "record_sha256": rendered["record_sha256"],
                "size_px": [1440, 2560], "mode": "L", "border_px": 32}
    if test:
        manifest["test"] = True
    encoded = (json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode()
    with (root / ".publish.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        destination = root / "test-edition.json" if test else root / "editions" / (day.isoformat() + ".json")
        if destination.exists():
            if destination.read_bytes() != encoded:
                raise ValueError("Publication date is already assigned")
            return load_edition(root, day, test=test)
        existing = [] if test else [load_edition(root, d) for d in prepared_days(root)]
        if not test and number != max((entry.number for entry in existing), default=0) + 1:
            raise ValueError("Production numbering must continue from 001 without gaps")
        if existing and day <= max(entry.day for entry in existing):
            raise ValueError("New publication dates must follow existing assignments")
        _immutable_write(artifact_path(root, digest), pixels)
        _immutable_write(root / "records" / (rendered["record_sha256"] + ".json"), record_bytes)
        _immutable_write(destination, encoded)  # commit last: readers never see an incomplete edition
    return load_edition(root, day, test=test)


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--record", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--png", type=Path, required=True)
    parser.add_argument("--test", action="store_true", help="Publish isolated reusable edition 000")
    args = parser.parse_args()
    edition = publish(args.root, args.record, args.manifest, args.png, test=args.test)
    print(json.dumps({"edition": edition.number, "publication_date": edition.day.isoformat(), "image_url": edition.image_url}))


if __name__ == "__main__":
    main()
