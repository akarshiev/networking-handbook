package main

import (
	"fmt"
	"net/http"
	"net/http/httputil"
	"net/url"
	"strconv"
	"sync"
	"time"
)

type LoadBalancer struct {
	mu           sync.Mutex
	upstreams    []UpstreamServer
	proxies      []*httputil.ReverseProxy
	currentIndex int
}

func NewLoadBalancer(upstreams []UpstreamServer) (*LoadBalancer, error) {
	if len(upstreams) == 0 {
		return nil, fmt.Errorf("kamida bitta upstream kerak")
	}
	lb := &LoadBalancer{upstreams: append([]UpstreamServer(nil), upstreams...)}
	for _, upstream := range upstreams {
		target, err := url.Parse(upstream.URL)
		if err != nil || target.Hostname() == "" || target.User != nil || target.Fragment != "" || (target.Scheme != "http" && target.Scheme != "https") {
			return nil, fmt.Errorf("noto'g'ri upstream: %q", upstream.URL)
		}
		if target.Port() != "" {
			port, err := strconv.Atoi(target.Port())
			if err != nil || port < 1 || port > 65535 {
				return nil, fmt.Errorf("invalid upstream port")
			}
		}
		// Reuse one transport per upstream so idle connections can be pooled.
		transport := http.DefaultTransport.(*http.Transport).Clone()
		transport.ResponseHeaderTimeout = 5 * time.Second
		proxy := &httputil.ReverseProxy{
			Rewrite:   func(r *httputil.ProxyRequest) { r.SetURL(target); r.SetXForwarded() },
			Transport: transport,
			ErrorHandler: func(w http.ResponseWriter, r *http.Request, err error) {
				http.Error(w, "upstream unavailable", http.StatusBadGateway)
			},
		}
		lb.proxies = append(lb.proxies, proxy)
	}
	return lb, nil
}
func (lb *LoadBalancer) NextServer() (string, *httputil.ReverseProxy) {
	// Advance the round-robin index atomically across concurrent requests.
	lb.mu.Lock()
	defer lb.mu.Unlock()
	i := lb.currentIndex
	lb.currentIndex = (i + 1) % len(lb.proxies)
	return lb.upstreams[i].URL, lb.proxies[i]
}

type ProxyHandler struct{ lb *LoadBalancer }

func NewProxyHandler(lb *LoadBalancer) *ProxyHandler { return &ProxyHandler{lb: lb} }
func (ph *ProxyHandler) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	_, proxy := ph.lb.NextServer()
	// ReverseProxy removes hop-by-hop headers and streams the upstream reply.
	proxy.ServeHTTP(w, r)
}
