package main

import (
	"fmt"
	"log"
	"net/http"
	"os"
	"strings"
	"time"
)

func main() {
	config := DefaultConfig()
	if raw := os.Getenv("UPSTREAMS"); raw != "" {
		config.Upstreams = nil
		for _, address := range strings.Split(raw, ",") {
			config.Upstreams = append(config.Upstreams, UpstreamServer{URL: strings.TrimSpace(address)})
		}
	}
	lb, err := NewLoadBalancer(config.Upstreams)
	if err != nil {
		log.Fatal(err)
	}
	handler := Chain(NewProxyHandler(lb), LoggingMiddleware, RateLimitMiddleware(NewRateLimiter(config.RateLimit)))
	addr := os.Getenv("LISTEN_ADDR")
	if addr == "" {
		addr = fmt.Sprintf("127.0.0.1:%d", config.Port)
	}
	server := &http.Server{Addr: addr, Handler: handler, ReadHeaderTimeout: 5 * time.Second, ReadTimeout: 15 * time.Second, WriteTimeout: 15 * time.Second, IdleTimeout: 60 * time.Second}
	log.Printf("Proxy http://%s; upstreamlar: %v", addr, config.Upstreams)
	log.Fatal(server.ListenAndServe())
}
