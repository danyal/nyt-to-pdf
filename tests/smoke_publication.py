"""Run inside the delivery image, without repository mounts or network access."""
from datetime import date
import hashlib
import json
from pathlib import Path
import tempfile
from unittest.mock import patch
from wsgiref.util import setup_testing_defaults

from PIL import Image, ImageDraw
from frame import publication
import nyt_server as server

with tempfile.TemporaryDirectory() as directory:
    folder = Path(directory)
    record = folder / 'record.json'
    record.write_text(json.dumps({'edition': 1, 'publication_date': '2026-12-07',
                                  'trial': False, 'headline_lines': ['Built to', 'bend.']}))
    png = folder / 'bordered.png'
    with Image.new('L', (1440, 2560), 255) as image:
        ImageDraw.Draw(image).rectangle((0, 0, 1439, 2559), outline=0, width=32)
        image.save(png)
    manifest = folder / 'render.json'
    manifest.write_text(json.dumps({'edition': 1, 'publication_date': '2026-12-07',
        'record_sha256': hashlib.sha256(record.read_bytes()).hexdigest(),
        'framed_variant': {'sha256': hashlib.sha256(png.read_bytes()).hexdigest(), 'border_px': 32}}))
    root = folder / 'published'
    edition = publication.publish(root, record, manifest, png)
    with patch.object(server, 'CLOSER_LOOK_PATH', root), \
         patch.object(publication, 'publication_day', return_value=date(2026, 12, 7)), \
         patch.object(server, 'refresh_image', side_effect=AssertionError('NYT must not refresh')):
        env = {}
        setup_testing_defaults(env)
        env.update(PATH_INFO='/', QUERY_STRING='mode=closer-look')
        captured = {}
        def start(status, headers, exc_info=None):
            captured.update(status=status, headers=dict(headers))
        body = server.app(env, start)
        try:
            assert edition.image_url.encode() in b''.join(body)
            assert captured['status'] == '200 OK'
            assert captured['headers']['X-Edition'] == '1'
        finally:
            if hasattr(body, 'close'):
                body.close()
    print('Prepared-edition delivery passed: 001, 1440 x 2560, 32px border')
