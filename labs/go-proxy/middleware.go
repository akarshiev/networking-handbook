package main

import (
	"log"
	"net"
	"net/http"
	"strconv"
	"sync"
	"time"
)

type clientInfo struct {
	Count     int
	StartTime time.Time
}
type RateLimiter struct {
	mu          sync.Mutex
	clients     map[string]*clientInfo
	config      RateLimitConfig
	lastCleanup time.Time
}

func NewRateLimiter(cfg RateLimitConfig) *RateLimiter {
	return &RateLimiter{clients: make(map[string]*clientInfo), config: cfg}
}

// Har klient uchun birinchi so'rovdan boshlanadigan fixed window.
func (rl *RateLimiter) Allow(ip string) bool {
	if !rl.config.Enabled {
		return true
	}
	if rl.config.Rate <= 0 || rl.config.Window <= 0 {
		return false
	}
	rl.mu.Lock()
	defer rl.mu.Unlock()
	now := time.Now()
	window := time.Duration(rl.config.Window) * time.Second
	if now.Sub(rl.lastCleanup) >= window {
		for ip, client := range rl.clients {
			if now.Sub(client.StartTime) >= window {
				delete(rl.clients, ip)
			}
		}
		rl.lastCleanup = now
	}
	client, ok := rl.clients[ip]
	if !ok || now.Sub(client.StartTime) >= window {
		rl.clients[ip] = &clientInfo{Count: 1, StartTime: now}
		return true
	}
	if client.Count >= rl.config.Rate {
		return false
	}
	client.Count++
	return true
}

type Middleware func(http.Handler) http.Handler

func Chain(handler http.Handler, middlewares ...Middleware) http.Handler {
	for i := len(middlewares) - 1; i >= 0; i-- {
		handler = middlewares[i](handler)
	}
	return handler
}

// Forwarded headerni klient o'zi yozishi mumkin. Ushbu demo faqat TCP peerga ishonadi.
func getClientIP(r *http.Request) string {
	host, _, err := net.SplitHostPort(r.RemoteAddr)
	if err != nil {
		return r.RemoteAddr
	}
	return host
}
func RateLimitMiddleware(limiter *RateLimiter) Middleware {
	return func(next http.Handler) http.Handler {
		return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			if !limiter.Allow(getClientIP(r)) {
				w.Header().Set("Retry-After", strconv.Itoa(limiter.config.Window))
				http.Error(w, "rate limit exceeded", 429)
				return
			}
			next.ServeHTTP(w, r)
		})
	}
}

// ResponseController Unwrap orqali streaming/hijack kabi imkoniyatlarga yetadi.
type responseWriter struct {
	http.ResponseWriter
	statusCode  int
	wroteHeader bool
}

func (rw *responseWriter) Unwrap() http.ResponseWriter { return rw.ResponseWriter }
func (rw *responseWriter) WriteHeader(code int) {
	if code >= 100 && code < 200 && code != 101 {
		rw.ResponseWriter.WriteHeader(code)
		return
	}
	if rw.wroteHeader {
		return
	}
	rw.statusCode = code
	rw.wroteHeader = true
	rw.ResponseWriter.WriteHeader(code)
}
func (rw *responseWriter) Write(p []byte) (int, error) {
	if !rw.wroteHeader {
		rw.WriteHeader(200)
	}
	return rw.ResponseWriter.Write(p)
}
func LoggingMiddleware(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		start := time.Now()
		rw := &responseWriter{ResponseWriter: w, statusCode: 200}
		next.ServeHTTP(rw, r)
		log.Printf("%s %s %d %s", r.Method, r.URL.Path, rw.statusCode, time.Since(start).Round(time.Millisecond))
	})
}
