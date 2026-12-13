"""Two loopback services: checkout calls a read-only stock endpoint."""
import json
import sys
from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from uuid import uuid4


class Handler(BaseHTTPRequestHandler):
    timeout = 5

    def reply(self, code, data, trace):
        self.log_message("request_id=%s status=%d", trace, code)
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Request-ID", trace)
        self.end_headers()
        self.wfile.write(body)


class Stock(Handler):
    def do_GET(self):
        # Checkout generated this identifier. Echo it after validating its format.
        trace = self.headers.get("X-Request-ID", "")
        if len(trace) != 32 or any(c not in "0123456789abcdef" for c in trace):
            trace = uuid4().hex
        if self.path != "/stock/27":
            return self.reply(404, {"error": "unknown item"}, trace)
        self.reply(200, {"available": 3}, trace)


class Checkout(Handler):
    def do_GET(self):
        trace = uuid4().hex
        if self.path != "/quote/27":
            return self.reply(404, {"error": "unknown quote"}, trace)
        # Keep the destination in configuration and share the request ID across hops.
        conn = HTTPConnection("127.0.0.1", 9101, timeout=2)
        try:
            conn.request("GET", "/stock/27", headers={"X-Request-ID": trace})
            response = conn.getresponse()
            if response.status != 200:
                return self.reply(502, {"error": "stock lookup failed"}, trace)
            data = response.read(4097)
            if len(data) > 4096:
                raise ValueError("oversized stock response")
            stock = json.loads(data)["available"]
            if type(stock) is not int or stock < 0:
                raise ValueError("invalid stock")
        except TimeoutError:
            return self.reply(504, {"error": "stock deadline"}, trace)
        except (OSError, HTTPException, ValueError, TypeError, KeyError):
            return self.reply(502, {"error": "stock unavailable"}, trace)
        finally:
            conn.close()
        self.reply(200, {"item": 27, "in_stock": stock > 0}, trace)


if __name__ == "__main__":
    services = {"stock": (9101, Stock), "checkout": (9100, Checkout)}
    if sys.argv[1:] not in (["stock"], ["checkout"]):
        sys.exit("Usage: python3 services.py stock|checkout")
    port, handler = services[sys.argv[1]]
    with ThreadingHTTPServer(("127.0.0.1", port), handler) as server:
        server.serve_forever()
