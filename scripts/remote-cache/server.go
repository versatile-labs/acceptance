// Command server is the HTTP cache backend of the remote-cache proof: GET and PUT of /<prefix>/<64 hex digits>, 404 on
// a miss, atomic writes, per-request counters at GET /_stats and an optional bearer token. Standard library only.
package main

import (
	"crypto/subtle"
	"encoding/hex"
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"log"
	"net"
	"net/http"
	"os"
	"path"
	"path/filepath"
	"sync"
	"sync/atomic"
	"time"
)

type stats struct {
	Gets, Hits, Misses, Puts, Overwrites, Unauthorized atomic.Int64
	BytesOut, BytesIn                                   atomic.Int64
}

func (s *stats) snapshot() map[string]int64 {
	return map[string]int64{"gets": s.Gets.Load(), "hits": s.Hits.Load(), "misses": s.Misses.Load(), "puts": s.Puts.Load(),
		"overwrites": s.Overwrites.Load(), "unauthorized": s.Unauthorized.Load(), "bytes_out": s.BytesOut.Load(), "bytes_in": s.BytesIn.Load()}
}

func main() {
	dir := flag.String("dir", "", "directory of the entries")
	addr := flag.String("addr", "127.0.0.1:0", "listen address")
	portFile := flag.String("port-file", "", "file that receives the bound port")
	token := flag.String("token", os.Getenv("RC_TOKEN"), "bearer token required on every request, empty for none")
	delay := flag.Duration("delay", 0, "latency added to every request, to model a distant cache")
	flag.Parse()
	if *dir == "" {
		log.Fatal("server: -dir is required")
	}
	ln, err := net.Listen("tcp", *addr)
	if err != nil {
		log.Fatal(err)
	}
	if *portFile != "" {
		_, p, _ := net.SplitHostPort(ln.Addr().String())
		if err := os.WriteFile(*portFile, []byte(p), 0o600); err != nil {
			log.Fatal(err)
		}
	}
	var st stats
	var mu sync.Mutex
	mux := http.NewServeMux()
	mux.HandleFunc("/_stats", func(w http.ResponseWriter, r *http.Request) {
		_ = json.NewEncoder(w).Encode(st.snapshot())
	})
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		time.Sleep(*delay)
		if *token != "" && subtle.ConstantTimeCompare([]byte(r.Header.Get("Authorization")), []byte("Bearer "+*token)) != 1 {
			st.Unauthorized.Add(1)
			http.Error(w, "unauthorized", http.StatusUnauthorized)
			return
		}
		name := path.Base(r.URL.Path)
		raw, err := hex.DecodeString(name)
		if err != nil || len(raw) != 32 {
			http.Error(w, "bad key", http.StatusBadRequest)
			return
		}
		file := filepath.Join(*dir, name[:2], name)
		switch r.Method {
		case http.MethodGet:
			st.Gets.Add(1)
			b, err := os.ReadFile(file)
			if err != nil {
				st.Misses.Add(1)
				http.NotFound(w, r)
				return
			}
			st.Hits.Add(1)
			st.BytesOut.Add(int64(len(b)))
			_, _ = w.Write(b)
		case http.MethodPut:
			b, err := io.ReadAll(r.Body)
			if err != nil {
				http.Error(w, err.Error(), http.StatusBadRequest)
				return
			}
			if err := os.MkdirAll(filepath.Dir(file), 0o755); err != nil {
				http.Error(w, err.Error(), http.StatusInternalServerError)
				return
			}
			tmp, err := os.CreateTemp(filepath.Dir(file), ".tmp-")
			if err == nil {
				_, err = tmp.Write(b)
				if cerr := tmp.Close(); err == nil {
					err = cerr
				}
				if err == nil {
					mu.Lock()
					if _, serr := os.Stat(file); serr == nil {
						st.Overwrites.Add(1)
					}
					err = os.Rename(tmp.Name(), file)
					mu.Unlock()
				}
				if err != nil {
					_ = os.Remove(tmp.Name())
				}
			}
			if err != nil {
				http.Error(w, err.Error(), http.StatusInternalServerError)
				return
			}
			st.Puts.Add(1)
			st.BytesIn.Add(int64(len(b)))
		default:
			http.Error(w, "GET or PUT", http.StatusMethodNotAllowed)
		}
	})
	fmt.Fprintf(os.Stderr, "server: %s, entries in %s\n", ln.Addr(), *dir)
	log.Fatal((&http.Server{Handler: mux}).Serve(ln))
}
