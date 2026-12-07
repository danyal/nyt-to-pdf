from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
import socket
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.request import urlopen

from frame.publication import Edition
import nyt_server as server


class HTTPConcurrencyTests(unittest.TestCase):
    def setUp(self):
        self.httpd = server.make_http_server('127.0.0.1', 0)
        self.thread = threading.Thread(target=self.httpd.serve_forever, kwargs={'poll_interval': .02}, daemon=True)
        self.thread.start()
        self.addCleanup(self.close_server)
        self.address = self.httpd.server_address
        self.base = f'http://127.0.0.1:{self.address[1]}'

    def close_server(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.thread.join(timeout=2)

    def fetch(self, path):
        with urlopen(self.base + path, timeout=1.5) as response:
            return response.status, response.read()

    def test_idle_browser_connections_do_not_block_health_or_dated_edition(self):
        idle = [socket.create_connection(self.address, timeout=1) for _ in range(6)]
        try:
            edition = Edition(1, date(2026, 12, 7), 'a' * 64, Path('/unused'))
            with patch.object(server.publication, 'select_edition', return_value=edition):
                self.assertEqual(self.fetch('/healthz')[0], 200)
                status, body = self.fetch('/?mode=closer-look&date=2026-12-07')
                self.assertEqual(status, 200)
                self.assertIn(edition.image_url.encode(), body)
        finally:
            for connection in idle:
                connection.close()

    def test_incomplete_request_headers_expire(self):
        self.httpd.connection_timeout = .15
        with socket.create_connection(self.address, timeout=1) as connection:
            connection.sendall(b'GET /healthz HTTP/1.1\r\nHost: localhost\r\n')
            connection.settimeout(1)
            self.assertEqual(connection.recv(1), b'')
        self.assertEqual(self.fetch('/healthz')[0], 200)

    def test_slow_nyt_refresh_does_not_block_other_requests_or_duplicate_downloads(self):
        started, release = threading.Event(), threading.Event()
        def slow_refresh():
            started.set()
            release.wait(4)
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / 'nyt.png'
            cache.write_bytes(b'last good cache')
            edition = Edition(1, date(2026, 12, 7), 'a' * 64, Path('/unused'))
            with patch.object(server, 'IMAGE_PATH', cache), \
                 patch.object(server, 'refresh_image', side_effect=slow_refresh) as refresh, \
                 patch.object(server.publication, 'select_edition', return_value=edition), \
                 ThreadPoolExecutor(max_workers=1) as executor:
                slow = executor.submit(self.fetch, '/')
                try:
                    self.assertTrue(started.wait(1))
                    self.assertEqual(self.fetch('/healthz')[0], 200)
                    self.assertEqual(self.fetch('/?mode=closer-look&date=2026-12-07')[0], 200)
                    self.assertEqual(self.fetch('/')[0], 200)
                    self.assertEqual(refresh.call_count, 1)
                finally:
                    release.set()
                self.assertEqual(slow.result(timeout=2)[0], 200)

    def test_wsgi_environment_reports_threaded_execution(self):
        def app(environ, start):
            body = str(environ['wsgi.multithread']).encode()
            start('200 OK', [('Content-Type', 'text/plain')])
            return [body]
        self.httpd.set_app(app)
        self.assertEqual(self.fetch('/')[1], b'True')


if __name__ == '__main__':
    unittest.main()
