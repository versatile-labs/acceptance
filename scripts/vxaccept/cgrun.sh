#!/usr/bin/env bash
# Runs a command and copies the memory.peak and memory.events of its own cgroup.
# Usage: scripts/vxaccept/cgrun.sh <peak file> <events file> -- <command> [args...]
# Must run inside its own cgroup v2 scope: the peak then covers the whole process tree.
set -u
peak=${1:?peak file}
events=${2:?events file}
[ "${3:-}" = -- ] || { echo "cgrun: usage: $0 <peak file> <events file> -- <command>..." >&2; exit 2; }
shift 3
"$@"
rc=$?
cg=/sys/fs/cgroup$(sed -n 's/^0:://p' /proc/self/cgroup)
cp "$cg/memory.peak" "$peak" 2>/dev/null || : >"$peak"
cp "$cg/memory.events" "$events" 2>/dev/null || : >"$events"
exit "$rc"
