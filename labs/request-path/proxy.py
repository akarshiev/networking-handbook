"""A GET reverse proxy for the local text origin on port 9001."""
from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Proxy(BaseHTTPRequestHandler):
    timeout = 5

    def do_GET(self):
        # Configuration fixes the destination. Only the path and query vary.
        if not self.path.startswith("/") or self.path.startswith("//"):
            return self.send_error(400, "Expected a local path")
        upstream = HTTPConnection("127.0.0.1", 9001, timeout=3)
        try:
            upstream.request("GET", self.path, headers={"Accept-Encoding": "identity"})
            reply = upstream.getresponse()
            # Buffer this small text response before committing client headers.
            body = reply.read(65537)
            if len(body) > 65536 or (reply.length is not None and reply.length > 0):
                return self.send_error(502, "Invalid or oversized upstream response")
            status, media = reply.status, reply.getheader("Content-Type", "text/plain")
        except TimeoutError:
            return self.send_error(504, "Upstream timeout")
        except (OSError, HTTPException):
            return self.send_error(502, "Upstream unavailable")
        finally:
            upstream.close()

        # Create fresh framing for the downstream connection.
        self.send_response(status)
        self.send_header("Content-Type", media)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8080), Proxy) as server:
        server.serve_forever()
