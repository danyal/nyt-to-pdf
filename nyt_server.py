"""Serve the NYT front page at the dimensions expected by the Visionect display."""

from datetime import date, timedelta
import hashlib
import json
import logging
import os
from pathlib import Path
import tempfile
from socketserver import ThreadingMixIn
import threading
import time
from wsgiref.simple_server import ServerHandler, WSGIRequestHandler, WSGIServer, make_server

from bottle import Bottle, HTTPResponse, request, static_file
from pdf2image import convert_from_bytes
import requests
from frame import publication

app = Bottle()
LOGGER = logging.getLogger(__name__)
IMAGE_PATH = Path(os.environ.get("IMAGE_PATH", str(Path(__file__).with_name("nyt_fp.png"))))
CLOSER_LOOK_PATH = Path(os.environ.get("CLOSER_LOOK_PATH", str(IMAGE_PATH.parent / "closer-look")))
NYT_REFRESH_LOCK = threading.Lock()


class ConcurrentWSGIServer(ThreadingMixIn, WSGIServer):
    """Idle browser connections and slow NYT downloads cannot block the feed."""
    daemon_threads = True
    block_on_close = False
    request_queue_size = 64
    connection_timeout = 5

    def __init__(self, *args, **kwargs):
        self.connection_slots = threading.BoundedSemaphore(32)
        super().__init__(*args, **kwargs)

    def get_request(self):
        connection, address = super().get_request()
        connection.settimeout(self.connection_timeout)
        return connection, address

    def process_request(self, connection, address):
        if not self.connection_slots.acquire(blocking=False):
            self.shutdown_request(connection)
            return
        try:
            super().process_request(connection, address)
        except BaseException:
            self.connection_slots.release()
            raise

    def process_request_thread(self, connection, address):
        try:
            super().process_request_thread(connection, address)
        finally:
            self.connection_slots.release()


class ConcurrentWSGIHandler(WSGIRequestHandler):
    def address_string(self):
        return self.client_address[0]

    def handle(self):
        # WSGIRequestHandler's stock handler hardcodes multithread=False.
        try:
            self.raw_requestline = self.rfile.readline(65537)
            if len(self.raw_requestline) > 65536:
                self.requestline = self.request_version = self.command = ''
                self.send_error(414)
                return
            if not self.parse_request():
                return
            handler = ServerHandler(self.rfile, self.wfile, self.get_stderr(),
                                    self.get_environ(), multithread=True)
            handler.request_handler = self
            handler.run(self.server.get_app())
        except (TimeoutError, ConnectionResetError, BrokenPipeError):
            # Browsers may open a speculative connection without sending a request.
            return


def make_http_server(host='0.0.0.0', port=8001):
    return make_server(host, port, app, ConcurrentWSGIServer, ConcurrentWSGIHandler)


def refresh_image(today=None):
    """Try today, yesterday, then the day before; replace the PNG only on success."""
    today = today or date.today()
    for days_ago in range(3):
        edition = today - timedelta(days=days_ago)
        url = f"https://static01.nyt.com/images/{edition:%Y/%m/%d}/nytfrontpage/scan.pdf"
        with requests.get(url, timeout=(10, 30)) as response:
            if response.status_code == 404:
                continue
            response.raise_for_status()
            images = convert_from_bytes(
                response.content, dpi=600, fmt="png", grayscale=True,
                size=(1480, None), use_cropbox=True, hide_annotations=True,
                first_page=1, last_page=1, timeout=60,
            )
        IMAGE_PATH.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=IMAGE_PATH.parent, suffix=".png", delete=False) as output:
                temporary = Path(output.name)
            images[0].save(temporary, "png")
            temporary.replace(IMAGE_PATH)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
            for image in images:
                image.close()
        return
    raise RuntimeError("No NYT front page found for the last three days")


@app.get('/healthz')
def health():
    return {"status": "ok"}


@app.get('/image/<filename>')
def server_static(filename):
    if filename != "nyt_fp.png":
        return HTTPResponse(status=404, body="Not found")
    return static_file(IMAGE_PATH.name, root=str(IMAGE_PATH.parent))


@app.get('/image/closer-look/<filename>')
def closer_look_image(filename):
    try:
        if not filename.endswith('.png'):
            raise ValueError('Expected PNG')
        path = publication.artifact_path(CLOSER_LOOK_PATH, filename[:-4])
        data = path.read_bytes()
        publication.validate_png_bytes(data)
        if hashlib.sha256(data).hexdigest() != filename[:-4]:
            raise ValueError('Artifact checksum changed')
    except (OSError, ValueError, TypeError):
        return HTTPResponse(status=404, body='Not found')
    return HTTPResponse(body=data, headers={
        'Content-Type': 'image/png', 'Cache-Control': 'public, max-age=31536000, immutable',
        'ETag': '"' + filename[:-4] + '"',
    })


def requested_mode(default='nyt'):
    modes = request.query.getall('mode')
    if len(modes) > 1 or (modes and modes[0] not in ('nyt', 'closer-look')):
        raise ValueError('Unknown or duplicate mode')
    return modes[0] if modes else default


@app.get('/status')
def publication_status():
    try:
        if requested_mode('closer-look') != 'closer-look':
            raise ValueError('Status is available for closer-look')
    except ValueError as error:
        return HTTPResponse(status=400, body=str(error))
    return HTTPResponse(body=json.dumps(publication.status(CLOSER_LOOK_PATH)),
                        headers={'Content-Type': 'application/json', 'Cache-Control': 'no-store'})


@app.get('/preview')
def browser_preview():
    try:
        if requested_mode('closer-look') != 'closer-look':
            raise ValueError('Preview is available for closer-look')
    except ValueError as error:
        return HTTPResponse(status=400, body=str(error))
    return closer_look_page(preview=True)


def closer_look_page(preview=False):
    dates = request.query.getall('date')
    editions = request.query.getall('edition')
    try:
        if editions and (editions != ['000'] or dates):
            raise ValueError('Expected edition=000 without a date')
        if len(dates) > 1:
            raise ValueError('Duplicate date')
        day = publication.parse_date(dates[0]) if dates else publication.publication_day()
    except ValueError:
        return HTTPResponse(status=400, body='Expected one YYYY-MM-DD date')
    edition = (publication.test_edition(CLOSER_LOOK_PATH) if editions else
               publication.select_edition(CLOSER_LOOK_PATH, day=day, exact=bool(dates)))
    headers = {'Cache-Control': 'no-store', 'Content-Type': 'text/html; charset=UTF-8'}
    if edition is None:
        return HTTPResponse(status=503, body='A Closer Look edition is not ready yet.', headers=headers)
    headers.update({'X-Edition': str(edition.number), 'X-Publication-Date': edition.day.isoformat(),
                    'X-Edition-Test': str(edition.number == 0).lower(),
                    'X-Edition-Stale': str(edition.day < day).lower()})
    selector = 'edition=000' if edition.number == 0 else f'date={edition.day.isoformat()}'
    if preview:
        return HTTPResponse(body=(
            '<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>A Closer Look preview</title><style>'
            '*{box-sizing:border-box}body{margin:0;background:#ecebe7;color:#242424;font:15px system-ui,sans-serif}'
            'header{padding:16px 24px;display:flex;gap:16px;align-items:center;flex-wrap:wrap}'
            'header strong{margin-right:auto}a{color:inherit;text-underline-offset:3px}'
            'main{padding:0 16px 16px;display:flex;justify-content:center}'
            'img{display:block;width:auto;height:auto;max-width:100%;max-height:calc(100vh - 120px);'
            'max-height:calc(100dvh - 120px);object-fit:contain;background:white}'
            '</style></head><body><header>'
            f'<strong>A Closer Look {edition.number:03d} · Preview</strong>'
            f'<a href="/?mode=closer-look&amp;{selector}">Native size</a>'
            f'<a href="{edition.image_url}" download="a-closer-look-{edition.number:03d}.png">Download PNG</a>'
            '</header><main>'
            f'<img src="{edition.image_url}" width="1440" height="2560" alt="A Closer Look {edition.number:03d}">'
            '</main></body></html>'
        ), headers=headers)
    return HTTPResponse(body=(
        '<!doctype html><html><head><meta name="viewport" content="width=1440, initial-scale=1">'
        '<style>html,body{margin:0;padding:0;width:1440px;height:2560px;overflow:auto;background:white}'
        'img{display:block;width:1440px;height:2560px}</style></head><body>'
        f'<img src="{edition.image_url}" width="1440" height="2560" alt="A Closer Look {edition.number:03d}">'
        '</body></html>'
    ), headers=headers)


@app.get('/')
def main():
    try:
        mode = requested_mode()
    except ValueError as error:
        return HTTPResponse(status=400, body=str(error))
    if mode == 'closer-look':
        return closer_look_page()
    if NYT_REFRESH_LOCK.acquire(blocking=False):
        try:
            try:
                refresh_image()
            except Exception:
                LOGGER.exception("Unable to refresh NYT front page")
                if not IMAGE_PATH.is_file():
                    return HTTPResponse(status=502, body="<body>Error fetching NYT front page</body>")
                # Keep the display usable during an upstream outage.
        finally:
            NYT_REFRESH_LOCK.release()
    elif not IMAGE_PATH.is_file():
        return HTTPResponse(status=503, body="<body>NYT front page is being prepared</body>")
    return (
        '<body style="margin-left: -23px; margin-top: -35px;">'
        f'<img src="image/nyt_fp.png?{time.time()}" />'
        '</body>'
    )


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    with make_http_server() as httpd:
        LOGGER.info('Serving NYT and A Closer Look on port 8001')
        httpd.serve_forever()
