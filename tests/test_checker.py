import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from src.checker import check_many


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        code = 200 if self.path == "/ok" else 503
        self.send_response(code)
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, format, *args):
        return


class TestHTTPHealthChecker(unittest.TestCase):
    def test_concurrent_local_checks(self):
        server = HTTPServer(("127.0.0.1", 0), _Handler)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            results = check_many([
                f"http://127.0.0.1:{port}/ok",
                f"http://127.0.0.1:{port}/fail",
            ])
            self.assertTrue(results[0].ok)
            self.assertEqual(results[0].status_code, 200)
            self.assertFalse(results[1].ok)
            self.assertEqual(results[1].status_code, 503)
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
