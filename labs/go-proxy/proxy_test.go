package main

import (
	"fmt"
	"io"
	"net/http"
	"net/http/httptest"
	"strings"
	"sync"
	"testing"
	"time"
)

func TestProxyRouting(t *testing.T) {
	makeUpstream := func(name string) *httptest.Server {
		return httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			fmt.Fprintf(w, "%s|%s|%s|%s", name, r.Host, r.URL.RequestURI(), r.Header.Get("X-Forwarded-For"))
		}))
	}
	a, b := makeUpstream("a"), makeUpstream("b")
	defer a.Close()
	defer b.Close()
	lb, err := NewLoadBalancer([]UpstreamServer{{URL: a.URL + "/base"}, {URL: b.URL + "/base"}})
	if err != nil {
		t.Fatal(err)
	}
	for i := 0; i < 4; i++ {
		r := httptest.NewRequest("GET", "http://public.test/users?q=1", nil)
		r.RemoteAddr = "[::1]:3210"
		r.Header.Set("X-Forwarded-For", "spoofed")
		w := httptest.NewRecorder()
		NewProxyHandler(lb).ServeHTTP(w, r)
		expected := []string{"a|" + strings.TrimPrefix(a.URL, "http://"), "b|" + strings.TrimPrefix(b.URL, "http://")}[i%2] + "|/base/users?q=1|::1"
		if w.Code != 200 || w.Body.String() != expected {
			t.Fatal(w.Code, w.Body.String(), expected)
		}
	}
}
func TestInvalidUpstreams(t *testing.T) {
	for _, v := range [][]UpstreamServer{nil, {{URL: "file:///tmp/x"}}, {{URL: "http://"}}, {{URL: "http://user:pass@localhost"}}, {{URL: "http://localhost:0"}}, {{URL: "http://localhost:70000"}}, {{URL: "http://localhost/#frag"}}} {
		if _, err := NewLoadBalancer(v); err == nil {
			t.Fatal("accepted", v)
		}
	}
}
func TestRateLimitAndPeerIdentity(t *testing.T) {
	limiter := NewRateLimiter(RateLimitConfig{Enabled: true, Rate: 2, Window: 60})
	handler := RateLimitMiddleware(limiter)(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { io.WriteString(w, "ok") }))
	for i := 0; i < 3; i++ {
		r := httptest.NewRequest("GET", "/", nil)
		r.RemoteAddr = "[2001:db8::1]:4567"
		r.Header.Set("X-Forwarded-For", fmt.Sprint(i))
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, r)
		want := 200
		if i == 2 {
			want = 429
		}
		if w.Code != want {
			t.Fatal(w)
		}
	}
	limiter.mu.Lock()
	limiter.clients["2001:db8::1"].StartTime = time.Now().Add(-time.Minute * 2)
	limiter.mu.Unlock()
	if !limiter.Allow("2001:db8::1") {
		t.Fatal("window did not reset")
	}
	if NewRateLimiter(RateLimitConfig{Enabled: true}).Allow("ip") {
		t.Fatal("invalid config allowed")
	}
}
func TestConcurrentBalancerAndLimiter(t *testing.T) {
	lb, err := NewLoadBalancer([]UpstreamServer{{URL: "http://127.0.0.1:9001"}, {URL: "http://127.0.0.1:9002"}})
	if err != nil {
		t.Fatal(err)
	}
	rl := NewRateLimiter(RateLimitConfig{Enabled: true, Rate: 3, Window: 60})
	var wg sync.WaitGroup
	for i := 0; i < 30; i++ {
		wg.Add(1)
		go func() { defer wg.Done(); lb.NextServer(); rl.Allow("127.0.0.1") }()
	}
	wg.Wait()
}
func TestResponseWriter(t *testing.T) {
	rec := httptest.NewRecorder()
	w := &responseWriter{ResponseWriter: rec, statusCode: 200}
	w.WriteHeader(201)
	w.WriteHeader(500)
	w.Write([]byte("ok"))
	if w.statusCode != 201 || rec.Code != 201 || w.Unwrap() != rec {
		t.Fatal(w)
	}
	rec2 := httptest.NewRecorder()
	w2 := &responseWriter{ResponseWriter: rec2}
	w2.Write([]byte("ok"))
	if w2.statusCode != 200 {
		t.Fatal(w2)
	}
}
