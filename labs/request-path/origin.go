// One TCP connection, one HTTP request, one framed response.
package main

import (
	"bufio"
	"fmt"
	"io"
	"log"
	"net"
	"net/http"
	"time"
)

func serve(c net.Conn) {
	defer c.Close()
	// Bound both the lifetime and the number of bytes consumed by the parser.
	c.SetDeadline(time.Now().Add(5 * time.Second))
	req, err := http.ReadRequest(bufio.NewReader(io.LimitReader(c, 20480)))
	status, body := http.StatusOK, "salom\n"
	switch {
	case err != nil:
		status, body = http.StatusBadRequest, "bad request\n"
	case req.Method != http.MethodGet:
		status, body = http.StatusNotImplemented, "GET only\n"
	case req.URL.Path != "/hello":
		status, body = http.StatusNotFound, "missing\n"
	}
	// len(string) counts bytes in Go. The empty CRLF line ends the headers.
	fmt.Fprintf(c, "HTTP/1.1 %d %s\r\nContent-Type: text/plain; charset=utf-8\r\nContent-Length: %d\r\nConnection: close\r\n\r\n%s", status, http.StatusText(status), len(body), body)
}

func main() {
	ln, err := net.Listen("tcp", "127.0.0.1:9001")
	if err != nil {
		log.Fatal(err)
	}
	defer ln.Close()
	for {
		c, err := ln.Accept()
		if err != nil {
			log.Fatal(err)
		}
		go serve(c) // Each accepted connection gets its own handler.
	}
}
