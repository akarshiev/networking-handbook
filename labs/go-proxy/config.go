package main

type UpstreamServer struct{ URL string }
type RateLimitConfig struct {
	Enabled bool
	Rate    int
	Window  int
}
type ProxyConfig struct {
	Port      int
	Upstreams []UpstreamServer
	RateLimit RateLimitConfig
}

func DefaultConfig() *ProxyConfig {
	return &ProxyConfig{
		Port:      8080,
		Upstreams: []UpstreamServer{{URL: "http://127.0.0.1:9001"}, {URL: "http://127.0.0.1:9002"}},
		RateLimit: RateLimitConfig{Enabled: true, Rate: 5, Window: 60},
	}
}
