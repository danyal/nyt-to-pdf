from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit
from wsgiref.util import setup_testing_defaults

from PIL import Image, ImageDraw

from frame import publication
import nyt_server as server


def request(url):
    env = {}
    setup_testing_defaults(env)
    parsed = urlsplit(url)
    env.update(PATH_INFO=parsed.path, QUERY_STRING=parsed.query)
    result = {}
    def start(status, headers, exc_info=None):
        result.update(status=status, headers=dict(headers))
    body = server.app(env, start)
    try:
        result['body'] = b''.join(body)
    finally:
        if hasattr(body, 'close'):
            body.close()
    return result


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.root = self.directory / 'published'

    def fixture(self, number=1, day='2026-12-07'):
        folder = self.directory / f'input-{number}-{day}'
        folder.mkdir(exist_ok=True)
        record = {'edition': number, 'publication_date': day, 'trial': number == 0,
                  'headline_lines': ['Built to', 'bend.']}
        record_path = folder / 'record.json'
        record_path.write_text(json.dumps(record))
        png = folder / 'bordered.png'
        with Image.new('L', (1440, 2560), 255) as image:
            draw = ImageDraw.Draw(image)
            draw.rectangle((0, 0, 1439, 2559), outline=0, width=32)
            draw.rectangle((100, 100, 110 + number, 110), fill=17 * number)
            image.save(png)
        manifest = {'edition': number, 'publication_date': day,
                    'record_sha256': hashlib.sha256(record_path.read_bytes()).hexdigest(),
                    'framed_variant': {'sha256': hashlib.sha256(png.read_bytes()).hexdigest(), 'border_px': 32}}
        render_manifest = folder / 'render.json'
        render_manifest.write_text(json.dumps(manifest))
        return record_path, render_manifest, png

    def publish(self, number=1, day='2026-12-07'):
        return publication.publish(self.root, *self.fixture(number, day))

    def test_first_edition_is_one_and_retry_does_not_advance_it(self):
        first = self.publish()
        again = self.publish()
        self.assertEqual(first, again)
        self.assertEqual(first.number, 1)
        self.assertEqual(len(publication.prepared_days(self.root)), 1)
        with self.assertRaisesRegex(ValueError, 'numbering'):
            self.publish(5, '2026-12-08')
        with self.assertRaisesRegex(ValueError, 'already assigned'):
            self.publish(2, '2026-12-07')
        self.assertEqual(publication.load_edition(self.root, first.day), first)

    def test_reusable_zero_is_isolated_and_gives_way_to_production_at_cutoff(self):
        inputs = self.fixture(0, '2026-12-06')
        with self.assertRaises(ValueError):
            publication.publish(self.root, *inputs)
        zero = publication.publish(self.root, *inputs, test=True)
        self.assertEqual(publication.publish(self.root, *inputs, test=True), zero)
        self.assertEqual(publication.prepared_days(self.root), [])
        first = self.publish()
        self.assertEqual(publication.prepared_days(self.root), [first.day])
        with patch.object(server, 'CLOSER_LOOK_PATH', self.root):
            for instant, number in (('2026-12-07T12:59:59+00:00', 0), ('2026-12-07T13:00:00+00:00', 1)):
                day = publication.publication_day(datetime.fromisoformat(instant))
                with patch.object(publication, 'publication_day', return_value=day):
                    response = request('/?mode=closer-look')
                    self.assertEqual(response['headers']['X-Edition'], str(number))
                    self.assertEqual(json.loads(request('/status')['body'])['test_edition'], number == 0)
            response = request('/preview?edition=000')
            self.assertEqual(response['status'], '200 OK')
            self.assertIn(zero.image_url.encode(), response['body'])
            self.assertIn(b'&amp;edition=000', response['body'])
            self.assertEqual(request('/?mode=closer-look&edition=000')['headers']['X-Edition'], '0')
            for query in ('edition=001', 'edition=000&edition=000', 'edition=000&date=2026-12-06'):
                self.assertTrue(request('/preview?' + query)['status'].startswith('400'))
            zero.path.write_bytes(b'broken')
            self.assertTrue(request('/preview?edition=000')['status'].startswith('503'))
        self.assertEqual(publication.select_edition(self.root, day=date(2026, 12, 7)), first)

    def test_five_am_cutoff_uses_pacific_local_time_in_both_seasons(self):
        for instant, expected in (
            ('2026-12-07T12:59:59+00:00', '2026-12-06'),
            ('2026-12-07T13:00:00+00:00', '2026-12-07'),
            ('2026-07-07T11:59:59+00:00', '2026-07-06'),
            ('2026-07-07T12:00:00+00:00', '2026-07-07'),
        ):
            self.assertEqual(publication.publication_day(datetime.fromisoformat(instant)).isoformat(), expected)

    def test_future_assignment_is_not_released_early_and_corruption_keeps_last_good(self):
        first = self.publish()
        second = self.publish(2, '2026-12-08')
        self.assertIsNone(publication.select_edition(self.root, day=date(2026, 12, 6)))
        self.assertEqual(publication.select_edition(self.root, day=date(2026, 12, 7)), first)
        self.assertEqual(publication.select_edition(self.root, day=date(2026, 12, 8)), second)
        second.path.write_bytes(b'broken')
        with self.assertLogs(publication.LOGGER, level='WARNING'):
            self.assertEqual(publication.select_edition(self.root, day=date(2026, 12, 8)), first)

    def test_bad_render_never_commits_or_replaces_the_last_good_edition(self):
        first = self.publish()
        record, manifest, png = self.fixture(2, '2026-12-08')
        png.write_bytes(b'broken')
        with self.assertRaises(ValueError):
            publication.publish(self.root, record, manifest, png)
        self.assertEqual(publication.prepared_days(self.root), [first.day])
        self.assertEqual(publication.load_edition(self.root, first.day), first)

    def test_all_caps_and_trial_assignments_are_rejected(self):
        record, manifest, png = self.fixture()
        for values in ({'headline_lines': ['BUILT TO', 'BEND']}, {'trial': True}):
            data = json.loads(record.read_text())
            data.update(values)
            record.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                publication.publish(self.root, record, manifest, png)
        self.assertFalse((self.root / 'editions').exists())

    def test_delivery_is_pinned_read_only_and_does_not_generate_or_refresh_nyt(self):
        edition = self.publish()
        with patch.object(server, 'CLOSER_LOOK_PATH', self.root), \
             patch.object(publication, 'publication_day', return_value=date(2026, 12, 7)), \
             patch.object(server, 'refresh_image') as refresh, \
             patch.object(server, 'convert_from_bytes') as convert:
            for _ in range(2):
                result = request('/?mode=closer-look')
                self.assertEqual(result['status'], '200 OK')
                self.assertIn(edition.image_url.encode(), result['body'])
                self.assertEqual(result['headers']['Cache-Control'], 'no-store')
                self.assertNotIn(b'-23px', result['body'])
            preview = request('/preview?date=2026-12-07')
            self.assertEqual(preview['status'], '200 OK')
            self.assertIn(edition.image_url.encode(), preview['body'])
            self.assertEqual(preview['headers']['X-Edition'], result['headers']['X-Edition'])
            self.assertEqual(preview['headers']['X-Publication-Date'], result['headers']['X-Publication-Date'])
            image = request(edition.image_url)
            self.assertEqual(image['body'], edition.path.read_bytes())
            self.assertIn('immutable', image['headers']['Cache-Control'])
            info = json.loads(request('/status?mode=closer-look')['body'])
            self.assertEqual(info['edition'], 1)
            request('/healthz')
            refresh.assert_not_called()
            convert.assert_not_called()

    def test_missing_edition_preview_and_invalid_queries(self):
        self.publish()
        with patch.object(server, 'CLOSER_LOOK_PATH', self.root), \
             patch.object(publication, 'publication_day', return_value=date(2026, 12, 6)):
            self.assertTrue(request('/?mode=closer-look')['status'].startswith('503'))
            self.assertEqual(request('/?mode=closer-look&date=2026-12-07')['status'], '200 OK')
            self.assertEqual(request('/preview?date=2026-12-07')['status'], '200 OK')
            for url in ('/?mode=unknown', '/?mode=nyt&mode=closer-look',
                        '/?mode=closer-look&date=20261207',
                        '/?mode=closer-look&date=2026-12-07&date=2026-12-08',
                        '/preview?mode=nyt', '/preview?date=20261207',
                        '/preview?date=2026-12-07&date=2026-12-08'):
                self.assertTrue(request(url)['status'].startswith('400'), url)
            self.assertTrue(request('/image/closer-look/anything.png')['status'].startswith('404'))

    def test_worker_status_is_optional_bounded_and_does_not_expose_private_fields(self):
        self.publish()
        path = self.root / 'worker-status.json'
        path.write_text(json.dumps({'enabled': True, 'stage': 'research', 'codex_state': '/private/credentials',
                                    'ready_future_days': 2, 'secret': 'never expose', 'last_error': None}))
        with patch.object(server, 'CLOSER_LOOK_PATH', self.root):
            response = request('/status')
            data = json.loads(response['body'])
            self.assertEqual(data['worker']['stage'], 'research')
            self.assertEqual(data['worker']['ready_future_days'], 2)
            self.assertNotIn(b'credentials', response['body'])
            self.assertNotIn(b'never expose', response['body'])
            path.write_text('invalid json')
            self.assertIsNone(json.loads(request('/status')['body'])['worker'])


if __name__ == '__main__':
    unittest.main()
