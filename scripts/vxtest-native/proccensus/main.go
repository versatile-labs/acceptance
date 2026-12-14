package main

import (
	"encoding/json"
	"fmt"
	"os"
	"os/exec"
	"runtime"
	"strconv"
	"strings"
	"syscall"
	"time"
)

type rec struct {
	Pid     int      `json:"pid"`
	Ppid    int      `json:"ppid"`
	Argv    []string `json:"argv"`
	Exe     string   `json:"exe"`
	StartNs int64    `json:"start_ns"`
	EndNs   int64    `json:"end_ns"`
	UserS   float64  `json:"user_s"`
	SysS    float64  `json:"sys_s"`
	HWMkB   int64    `json:"vmhwm_kb"`
}

const (
	evFork   = 1
	evVfork  = 2
	evClone  = 3
	evExec   = 4
	evExit   = 6
	optFlags = syscall.PTRACE_O_TRACEFORK | syscall.PTRACE_O_TRACEVFORK | syscall.PTRACE_O_TRACECLONE | syscall.PTRACE_O_TRACEEXEC | syscall.PTRACE_O_TRACEEXIT
	wall     = 0x40000000
)

func main() {
	runtime.LockOSThread()
	if len(os.Args) < 4 || os.Args[2] != "--" {
		fmt.Fprintln(os.Stderr, "usage: proccensus <out.jsonl> -- cmd args...")
		os.Exit(2)
	}
	out, err := os.Create(os.Args[1])
	if err != nil {
		panic(err)
	}
	defer out.Close()
	cmd := exec.Command(os.Args[3], os.Args[4:]...)
	cmd.Stdin, cmd.Stdout, cmd.Stderr = os.Stdin, os.Stdout, os.Stderr
	cmd.SysProcAttr = &syscall.SysProcAttr{Ptrace: true}
	if err := cmd.Start(); err != nil {
		panic(err)
	}
	root := cmd.Process.Pid
	procs := map[int]*rec{}
	seen := map[int]bool{}
	tgid := func(pid int) int {
		b, err := os.ReadFile("/proc/" + strconv.Itoa(pid) + "/status")
		if err != nil {
			return pid
		}
		for _, l := range strings.Split(string(b), "\n") {
			if v, ok := strings.CutPrefix(l, "Tgid:"); ok {
				n, _ := strconv.Atoi(strings.TrimSpace(v))
				return n
			}
		}
		return pid
	}
	argv := func(pid int) []string {
		b, err := os.ReadFile("/proc/" + strconv.Itoa(pid) + "/cmdline")
		if err != nil {
			return nil
		}
		return strings.Split(strings.TrimRight(string(b), "\x00"), "\x00")
	}
	start := func(pid, ppid int) {
		if _, ok := procs[pid]; !ok {
			procs[pid] = &rec{Pid: pid, Ppid: ppid, StartNs: time.Now().UnixNano()}
		}
	}
	start(root, os.Getpid())
	exit := func(pid int) {
		r := procs[pid]
		if r == nil {
			return
		}
		r.EndNs = time.Now().UnixNano()
		if b, err := os.ReadFile("/proc/" + strconv.Itoa(pid) + "/stat"); err == nil {
			s := string(b)
			f := strings.Fields(s[strings.LastIndex(s, ")")+2:])
			ut, _ := strconv.ParseFloat(f[11], 64)
			st, _ := strconv.ParseFloat(f[12], 64)
			r.UserS, r.SysS = ut/100, st/100
		}
		if b, err := os.ReadFile("/proc/" + strconv.Itoa(pid) + "/status"); err == nil {
			for _, l := range strings.Split(string(b), "\n") {
				if v, ok := strings.CutPrefix(l, "VmHWM:"); ok {
					r.HWMkB, _ = strconv.ParseInt(strings.Fields(v)[0], 10, 64)
				}
			}
		}
		if e, err := os.Readlink("/proc/" + strconv.Itoa(pid) + "/exe"); err == nil && r.Exe == "" {
			r.Exe = e
		}
		_ = json.NewEncoder(out).Encode(r)
		delete(procs, pid)
	}
	var ws syscall.WaitStatus
	status := 0
	for {
		pid, err := syscall.Wait4(-1, &ws, wall, nil)
		if err != nil {
			if err == syscall.EINTR {
				continue
			}
			break
		}
		if ws.Exited() || ws.Signaled() {
			if pid == root {
				status = ws.ExitStatus()
				if ws.Signaled() {
					status = 128 + int(ws.Signal())
				}
			}
			continue
		}
		if !ws.Stopped() {
			continue
		}
		sig := ws.StopSignal()
		if !seen[pid] {
			seen[pid] = true
			_ = syscall.PtraceSetOptions(pid, optFlags)
		}
		switch {
		case sig == syscall.SIGTRAP:
			ev := ws.TrapCause()
			switch ev {
			case evFork, evVfork, evClone:
				msg, _ := syscall.PtraceGetEventMsg(pid)
				child := int(msg)
				if ev != evClone {
					start(child, pid)
					seen[child] = true
				} else {
					seen[child] = true
				}
			case evExec:
				if tgid(pid) == pid {
					start(pid, 0)
					procs[pid].Argv = argv(pid)
					if e, err := os.Readlink("/proc/" + strconv.Itoa(pid) + "/exe"); err == nil {
						procs[pid].Exe = e
					}
				}
			case evExit:
				if tgid(pid) == pid {
					exit(pid)
				}
			}
			_ = syscall.PtraceCont(pid, 0)
		case sig == syscall.SIGSTOP:
			_ = syscall.PtraceCont(pid, 0)
		default:
			_ = syscall.PtraceCont(pid, int(sig))
		}
	}
	os.Exit(status)
}
