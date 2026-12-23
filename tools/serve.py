"""Local server that never lets the browser keep stale files:  python tools/serve.py [port]"""
import functools
import http.server
import pathlib
import sys


class Handler(http.server.SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'  # reuse connections: the game loads about 40 files at once
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.js': 'text/javascript'}

    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def log_message(self, *args):
        pass


class Server(http.server.ThreadingHTTPServer):
    request_queue_size = 128  # the default of 5 makes Windows refuse connections during a page load


port = int(sys.argv[1]) if len(sys.argv) > 1 else 8174
root = pathlib.Path(__file__).resolve().parent.parent
print(f'Harvest Friends is running at http://localhost:{port}', flush=True)
Server(('127.0.0.1', port), functools.partial(Handler, directory=str(root))).serve_forever()
