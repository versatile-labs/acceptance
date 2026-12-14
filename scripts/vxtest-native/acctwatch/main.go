package main

import (
	"bytes"
	"encoding/binary"
	"encoding/json"
	"fmt"
	"io"
	"os"
	"os/signal"
	"strconv"
	"strings"
	"syscall"
	"time"
	"unsafe"
)

type acctV3 struct {
	Flag, Version                                    uint8
	Tty                                              uint16
	Exit, Uid, Gid, Pid, Ppid, Btime                 uint32
	Etime                                            float32
	Utime, Stime, Mem, Io, Rw, Minflt, Majflt, Swaps uint16
	Comm                                             [16]byte
}

func comp(v uint16) float64 { return float64(uint64(v&0x1fff) << (3 * (v >> 13))) }

type seen struct {
	Kind    string   `json:"kind"`
	Pid     int      `json:"pid"`
	StartNs int64    `json:"start_ns"`
	Argv    []string `json:"argv"`
	Exe     string   `json:"exe"`
	HWMkB   int64    `json:"vmhwm_kb"`
}

type exited struct {
	Kind   string  `json:"kind"`
	Pid    int     `json:"pid"`
	Ppid   int     `json:"ppid"`
	Comm   string  `json:"comm"`
	ExitNs int64   `json:"exit_ns"`
	EtimeS float64 `json:"etime_s"`
	UserS  float64 `json:"user_s"`
	SysS   float64 `json:"sys_s"`
	Code   uint32  `json:"exit_code"`
}

func main() {
	if len(os.Args) != 3 {
		fmt.Fprintln(os.Stderr, "usage: acctwatch <pacct file> <out.jsonl>")
		os.Exit(2)
	}
	path, outPath := os.Args[1], os.Args[2]
	f, err := os.OpenFile(path, os.O_CREATE|os.O_RDWR|os.O_TRUNC, 0o644)
	if err != nil {
		panic(err)
	}
	pb, _ := syscall.BytePtrFromString(path)
	if _, _, e := syscall.Syscall(syscall.SYS_ACCT, uintptr(unsafe.Pointer(pb)), 0, 0); e != 0 {
		fmt.Fprintln(os.Stderr, "acct:", e)
		os.Exit(1)
	}
	defer syscall.Syscall(syscall.SYS_ACCT, 0, 0, 0)
	out, err := os.Create(outPath)
	if err != nil {
		panic(err)
	}
	enc := json.NewEncoder(out)
	var up float64
	if b, err := os.ReadFile("/proc/uptime"); err == nil {
		up, _ = strconv.ParseFloat(strings.Fields(string(b))[0], 64)
	}
	bootNs := time.Now().UnixNano() - int64(up*1e9)
	known := map[int]*seen{}
	stop := make(chan os.Signal, 1)
	signal.Notify(stop, syscall.SIGTERM, syscall.SIGINT)
	var version uint8
	var pos int64
	buf := make([]byte, 64)
	drain := func() {
		for {
			if _, err := f.Seek(pos, io.SeekStart); err != nil {
				return
			}
			if _, err := io.ReadFull(f, buf); err != nil {
				return
			}
			pos += 64
			now := time.Now().UnixNano()
			var r acctV3
			_ = binary.Read(bytes.NewReader(buf), binary.LittleEndian, &r)
			version = r.Version
			name := string(r.Comm[:])
			if i := strings.IndexByte(name, 0); i >= 0 {
				name = name[:i]
			}
			_ = enc.Encode(exited{Kind: "exit", Pid: int(r.Pid), Ppid: int(r.Ppid), Comm: name, ExitNs: now, EtimeS: float64(r.Etime) / 100, UserS: comp(r.Utime) / 100, SysS: comp(r.Stime) / 100, Code: r.Exit})
			if s := known[int(r.Pid)]; s != nil {
				_ = enc.Encode(s)
				delete(known, int(r.Pid))
			}
		}
	}
	scan := func() {
		ents, err := os.ReadDir("/proc")
		if err != nil {
			return
		}
		for _, e := range ents {
			pid, err := strconv.Atoi(e.Name())
			if err != nil {
				continue
			}
			s := known[pid]
			if s == nil {
				b, err := os.ReadFile("/proc/" + e.Name() + "/stat")
				if err != nil {
					continue
				}
				st := string(b)
				fs := strings.Fields(st[strings.LastIndex(st, ")")+2:])
				ticks, _ := strconv.ParseInt(fs[19], 10, 64)
				s = &seen{Kind: "seen", Pid: pid, StartNs: bootNs + ticks*10_000_000}
				known[pid] = s
			}
			if len(s.Argv) == 0 || s.Exe == "" || strings.HasSuffix(s.Exe, "/sh") || strings.HasSuffix(s.Exe, "/env") {
				if c, err := os.ReadFile("/proc/" + e.Name() + "/cmdline"); err == nil && len(c) > 0 {
					s.Argv = strings.Split(strings.TrimRight(string(c), "\x00"), "\x00")
				}
				if x, err := os.Readlink("/proc/" + e.Name() + "/exe"); err == nil {
					s.Exe = x
				}
			}
			if b, err := os.ReadFile("/proc/" + e.Name() + "/status"); err == nil {
				for _, l := range strings.Split(string(b), "\n") {
					if v, ok := strings.CutPrefix(l, "VmHWM:"); ok {
						s.HWMkB, _ = strconv.ParseInt(strings.Fields(v)[0], 10, 64)
					}
				}
			}
		}
	}
	poll := time.NewTicker(25 * time.Millisecond)
	tick := time.NewTicker(2 * time.Millisecond)
	for {
		select {
		case <-stop:
			drain()
			fmt.Fprintln(os.Stderr, "acctwatch: acct version", version)
			return
		case <-poll.C:
			scan()
		case <-tick.C:
			drain()
		}
	}
}
