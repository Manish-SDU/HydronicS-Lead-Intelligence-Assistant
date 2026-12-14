import threading
from http.server import ThreadingHTTPServer
from urllib.request import urlopen

from webapp import Handler


def test_cache_busted_stylesheet_is_served():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{server.server_port}/assets/dashboard.css?v=3"
        with urlopen(url, timeout=3) as response:
            assert response.status == 200
            assert response.headers.get_content_type() == "text/css"
            assert b".workspace-tabs" in response.read()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


def test_favicon_is_served_as_ico():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{server.server_port}/assets/danfoss-favicon.ico?v=1"
        with urlopen(url, timeout=3) as response:
            assert response.status == 200
            assert response.headers.get_content_type() == "image/x-icon"
            assert response.read(4) == b"\x00\x00\x01\x00"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)
