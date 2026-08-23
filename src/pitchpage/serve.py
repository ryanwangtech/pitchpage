"""Local preview server — a thin wrapper over stdlib http.server."""

import functools
import http.server


def serve(directory: str, port: int = 8000) -> None:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=directory)
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as httpd:
        print(f"Serving {directory} at http://127.0.0.1:{port} (Ctrl-C to stop)")
        httpd.serve_forever()
