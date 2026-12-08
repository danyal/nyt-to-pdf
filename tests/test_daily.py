from datetime import datetime
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from frame import daily, publication


class DailyTests(unittest.TestCase):
    def test_docker_warnings_do_not_hide_successful_publication_receipts(self):
        receipt = {'edition': 2, 'publication_date': '2026-12-08'}
        output = 'WARNING: kernel has no swap limit support\n' + json.dumps(receipt) + '\n'
        self.assertEqual(daily.command_result(output), receipt)
        with self.assertRaises(ValueError):
            daily.command_result('WARNING: container failed without a receipt')

    def test_unavailable_frontend_memory_expires_and_keeps_api_subdomains_available(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = {'home': str(root), 'published': str(root / 'published'), 'codex_state': str(root / 'auth'),
                      'codex_image': 'sha256:' + 'a' * 64, 'render_image': 'sha256:' + 'b' * 64}
            worker = daily.Worker(config)
            daily.atomic_json(root / 'source-retrieval.json', {'unavailable': [
                {'url': 'https://www.metmuseum.org/art/collection/search/1', 'error': 'Source retrieval failed HTTP 429'},
                {'url': 'https://api.artic.edu/a', 'error': 'temporary timeout'}]})
            with patch.object(daily.time, 'time', return_value=100000):
                worker.remember_source_failures(root)
                self.assertEqual(worker.unavailable_hosts(), ['metmuseum.org'])
                self.assertNotIn('collectionapi.metmuseum.org', worker.unavailable_hosts())
            with patch.object(daily.time, 'time', return_value=186401):
                self.assertEqual(worker.unavailable_hosts(), [])

    def test_reserve_catches_up_without_backfilling_missed_days(self):
        with tempfile.TemporaryDirectory() as root:
            clock = datetime.fromisoformat('2026-12-08T18:00:00+00:00')
            self.assertEqual([str(d) for d in daily.target_dates(root, clock)],
                             ['2026-12-08', '2026-12-09', '2026-12-10'])
            with patch.object(publication, 'prepared_days', return_value=[publication.parse_date('2026-12-09')]):
                self.assertEqual([str(d) for d in daily.target_dates(root, clock)], ['2026-12-10'])

    def test_cutoff_and_daylight_saving_use_pacific_clock(self):
        with tempfile.TemporaryDirectory() as root:
            for instant, first in [('2026-12-08T12:44:59+00:00', '2026-12-08'),
                                   ('2026-12-08T12:45:00+00:00', None),
                                   ('2026-12-08T13:59:59+00:00', None),
                                   ('2026-12-08T14:00:00+00:00', '2026-12-08'),
                                   ('2026-07-08T11:45:00+00:00', None)]:
                dates = daily.target_dates(root, datetime.fromisoformat(instant))
                self.assertEqual(str(dates[0]) if dates else None, first)

    def test_evidence_requires_real_quotes_and_file_level_rights(self):
        url = 'https://commons.wikimedia.org/wiki/File:Example.png'
        image = 'https://upload.wikimedia.org/wikipedia/commons/a/ab/Example.png'
        proposal = {'reference': {'source_page': url, 'object_page': url, 'license_page': url,
                                  'download_url': image}, 'factual_sources': [{'url': url}],
                    'claim_checks': [{'claim': 'Documented identity', 'support': 'This exact object was made from wrought iron',
                                      'source_urls': [url]}]}
        page = ('This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication.'
                '<a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0</a>'
                f'<a href="{image}">Original file</a><p>This exact object was made from wrought iron. '
                'Additional description provides sufficient source text for independent evaluation.</p>')
        with tempfile.TemporaryDirectory() as folder, patch.object(daily, 'download', return_value=page.encode()):
            self.assertTrue(daily.evidence_packet(Path(folder), proposal)['claims'])
            proposal['claim_checks'][0]['support'] = 'A fictional invented claim about the object'
            with self.assertRaisesRegex(ValueError, 'quotation'):
                daily.evidence_packet(Path(folder), proposal)
        with tempfile.TemporaryDirectory() as folder, patch.object(daily, 'download', return_value=page.replace(image, 'other-image.png').encode()):
            with self.assertRaisesRegex(ValueError, 'Exact reference'):
                daily.evidence_packet(Path(folder), proposal)
        proposal['claim_checks'][0]['support'] = 'This exact object was made from wrought iron'
        proposal['reference']['object_page'] = 'https://www.metmuseum.org/art/collection/search/123'
        def fetch(url, *args):
            self.assertNotEqual(url, proposal['reference']['object_page'])
            return page.encode()
        with tempfile.TemporaryDirectory() as folder, patch.object(daily, 'download', side_effect=fetch):
            self.assertTrue(daily.evidence_packet(Path(folder), proposal)['claims'])
        footer_only = page.replace('This file is made available under the Creative Commons CC0 1.0 Universal Public Domain Dedication.',
                                   'All structured metadata on this website is available under CC0; the photograph uses a different license.')
        with tempfile.TemporaryDirectory() as folder, patch.object(daily, 'download', return_value=footer_only.encode()):
            with self.assertRaisesRegex(ValueError, 'metadata/footer'):
                daily.evidence_packet(Path(folder), proposal)

    def test_public_downloads_reject_credentials_private_hosts_and_lookalikes(self):
        for url in ('http://commons.wikimedia.org/a', 'https://commons.wikimedia.org.evil.test/a',
                    'https://127.0.0.1/a', 'https://user:pass@commons.wikimedia.org/a',
                    'https://commons.wikimedia.org:8443/a'):
            with self.assertRaises(ValueError):
                daily.public_url(url, daily.SOURCE_HOSTS, resolve=False)
        with patch.object(daily.socket, 'getaddrinfo', return_value=[(0, 0, 0, '', ('127.0.0.1', 443))]):
            with self.assertRaisesRegex(ValueError, 'non-public'):
                daily.public_url('https://commons.wikimedia.org/a', daily.SOURCE_HOSTS)

    def test_failed_job_retries_are_bounded_and_do_not_publish(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            config = {'home': str(folder / 'worker'), 'published': str(folder / 'published'),
                      'codex_state': str(folder / 'credentials'), 'repo': str(folder),
                      'model': 'test', 'codex_image': 'sha256:' + 'a' * 64,
                      'render_image': 'sha256:' + 'b' * 64, 'max_attempts': 2, 'enabled': True}
            clock = datetime.fromisoformat('2026-12-08T18:00:00+00:00')
            with patch.object(daily.Worker, 'prepare', side_effect=ValueError('source evidence missing')) as prepare:
                with self.assertRaises(ValueError):
                    daily.run(config, now=clock)
                daily.run(config, now=clock)
                self.assertEqual(prepare.call_count, 1)
                with self.assertRaises(ValueError):
                    daily.run(config, now=datetime.fromisoformat('2026-12-08T19:00:00+00:00'))
                daily.run(config, now=datetime.fromisoformat('2026-12-08T20:00:00+00:00'))
                self.assertEqual(prepare.call_count, 2)
            self.assertEqual(publication.prepared_days(config['published']), [])
            self.assertEqual(json.loads((folder / 'published/worker-status.json').read_text())['state'], 'held')

    def test_retry_budget_recovers_at_pacific_midnight_before_morning_deadline(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = {'home': str(root), 'published': str(root / 'published'), 'codex_state': str(root / 'auth'),
                      'codex_image': 'sha256:' + 'a' * 64, 'render_image': 'sha256:' + 'b' * 64, 'max_attempts': 1}
            day = publication.parse_date('2026-12-09')
            with patch.object(daily, 'target_dates', return_value=[day]), \
                 patch.object(daily.Worker, 'prepare', side_effect=ValueError('upstream unavailable')) as prepare:
                with self.assertRaises(ValueError):
                    daily.run(config, now=datetime.fromisoformat('2026-12-09T06:00:00+00:00'))  # Dec 8, 22:00
                daily.run(config, now=datetime.fromisoformat('2026-12-09T07:00:00+00:00'))
                self.assertEqual(prepare.call_count, 1)
                with self.assertRaises(ValueError):
                    daily.run(config, now=datetime.fromisoformat('2026-12-09T08:00:00+00:00'))  # Dec 9, midnight
                self.assertEqual(prepare.call_count, 2)


if __name__ == '__main__':
    unittest.main()
