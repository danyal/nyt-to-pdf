"""Exercise browser-style idle connections against the packaged HTTP server."""
import socket
import threading
from urllib.error import HTTPError
from urllib.request import urlopen

import nyt_server as server

httpd = server.make_http_server('127.0.0.1', 0)
thread = threading.Thread(target=httpd.serve_forever, kwargs={'poll_interval': .02}, daemon=True)
thread.start()
idle = []
try:
    idle = [socket.create_connection(httpd.server_address, timeout=1) for _ in range(6)]
    base = f'http://127.0.0.1:{httpd.server_address[1]}'
    with urlopen(base + '/healthz', timeout=1.5) as response:
        assert response.status == 200
    try:
        urlopen(base + '/?mode=closer-look&date=2026-12-07', timeout=1.5)
    except HTTPError as error:
        assert error.code == 503  # no edition is mounted in this smoke container
    else:
        raise AssertionError('Empty smoke container unexpectedly has an edition')
    print('Packaged HTTP server responds with six idle browser connections')
finally:
    for connection in idle:
        connection.close()
    httpd.shutdown()
    httpd.server_close()
    thread.join(timeout=2)
