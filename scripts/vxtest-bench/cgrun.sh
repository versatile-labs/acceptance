#!/usr/bin/env bash
# Runs a command and copies the memory.peak and memory.events of its own cgroup.
# Usage: scripts/vxaccept/cgrun.sh <peak file> <events file> -- <command> [args...]
# Must run inside its own cgroup v2 scope: the peak then covers the whole process tree.
set -u
peak=${1:?peak file}
events=${2:?events file}
[ "${3:-}" = -- ] || { echo "cgrun: usage: $0 <peak file> <events file> -- <command>..." >&2; exit 2; }
shift 3
cg=/sys/fs/cgroup$(sed -n 's/^0:://p' /proc/self/cgroup)
(
  ma=0; mf=0
  while :; do
    a=0; f=0
    while read -r k v; do
      case $k in anon) a=$v ;; file) f=$v ;; esac
    done <"$cg/memory.stat" 2>/dev/null
    [ "$a" -gt "$ma" ] && ma=$a
    [ "$f" -gt "$mf" ] && mf=$f
    echo "$ma $mf" >"$peak.anon"
    sleep 0.05
  done
) &
sampler=$!
"$@"
rc=$?
kill "$sampler" 2>/dev/null
wait "$sampler" 2>/dev/null
cp "$cg/memory.peak" "$peak" 2>/dev/null || : >"$peak"
cp "$cg/memory.events" "$events" 2>/dev/null || : >"$events"
exit "$rc"
