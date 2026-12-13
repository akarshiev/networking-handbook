"""A loopback HTTP/1.x teaching server. One GET per connection."""
from http import HTTPStatus
from socketserver import StreamRequestHandler, ThreadingTCPServer


class Origin(StreamRequestHandler):
    timeout = 5

    def respond(self, status, body):
        # HTTP counts encoded bytes. A blank line separates headers from data.
        head = (f"HTTP/1.1 {status.value} {status.phrase}\r\n"
                f"Content-Type: text/plain; charset=utf-8\r\n"
                f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n")
        self.wfile.write(head.encode("ascii") + body)

    def handle(self):
        # TCP may split a request across reads. Consume complete lines with a budget.
        line = self.rfile.readline(4097)
        parts = line.rstrip(b"\r\n").split(b" ")
        if len(line) > 4096 or len(parts) != 3 or parts[2] not in (b"HTTP/1.0", b"HTTP/1.1"):
            return self.respond(HTTPStatus.BAD_REQUEST, b"bad request\n")
        budget = 16384
        while budget > 0:
            header = self.rfile.readline(budget + 1)
            budget -= len(header)
            if header == b"\r\n":
                break
            if not header.endswith(b"\r\n") or b":" not in header:
                return self.respond(HTTPStatus.BAD_REQUEST, b"bad header\n")
        else:
            return self.respond(HTTPStatus.REQUEST_HEADER_FIELDS_TOO_LARGE, b"headers too large\n")

        method, target, _ = parts
        if method != b"GET":
            return self.respond(HTTPStatus.NOT_IMPLEMENTED, b"GET only\n")
        if target.split(b"?", 1)[0] == b"/hello":
            return self.respond(HTTPStatus.OK, b"salom\n")
        self.respond(HTTPStatus.NOT_FOUND, b"missing\n")


class Server(ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    with Server(("127.0.0.1", 9001), Origin) as server:
        server.serve_forever()
