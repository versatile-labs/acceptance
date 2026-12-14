#!/usr/bin/env bash
# One repository, cold caches: peak cgroup memory per tool plus a per-process RSS timeline and the vxlint worker's own accounting.
# Usage: rss-profile.sh <owner/name> <commit> <workdir> <packages>   Env: VXTEST_BIN OUT
set -uo pipefail
repo=${1:?}; commit=${2:?}; wdir=${3:-.}; pkgs=${4:-./...}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
vx=${VXTEST_BIN:?}; out=${OUT:?}; vxlint=$(dirname "$vx")/vxlint
work=$(mktemp -d); tree=$work/tree; mkdir -p "$out"
export GOTOOLCHAIN=local GOFLAGS= GOMAXPROCS= CGO_ENABLED=1 GOMODCACHE=$work/modcache
git init -q "$tree"; git -C "$tree" remote add origin "https://github.com/$repo.git"
git -C "$tree" fetch -q --depth 1 origin "$commit" && git -C "$tree" checkout -q -f FETCH_HEAD || exit 1
(cd "$tree/$wdir" && go mod download >/dev/null 2>&1); export GOPROXY=off
read -r -a pk <<<"$pkgs"
sys=(sudo -n systemd-run --scope --quiet --collect --uid="$(id -u)" --gid="$(id -g)" -p MemoryAccounting=yes --)
shim=$work/vxlint-shim
cat >"$shim" <<S
#!/bin/sh
[ -n "\$WGOGC" ] && export GOGC=\$WGOGC; [ -n "\$WMEMLIMIT" ] && export GOMEMLIMIT=\$WMEMLIMIT
export VXC_DEBUG=heap,allocs,counters VXC_DEBUG_DIR=$out/\$PROFTAG-bundle GODEBUG=gctrace=1
exec /usr/bin/time -v -o $out/\$PROFTAG.worker.time $vxlint "\$@" 2>$out/\$PROFTAG.worker.gctrace
S
chmod +x "$shim"
sampler() { # tag
  while :; do
    printf '%s ' "$(date +%s.%N)"
    ps -eo comm=,rss= | awk '{a[$1]+=$2} END{for(k in a) if(a[k]>20000) printf "%s=%d ",k,a[k]/1024; print ""}'
    sleep 0.1
  done >"$out/$1.timeline"
}
run() { # tag, then the command
  local tag=$1; shift
  rm -rf "$work/gocache" "$work/vxcache"; mkdir -p "$work/gocache" "$work/vxcache"
  sampler "$tag" & local sp=$!
  (cd "$tree/$wdir" && PROFTAG=$tag "${sys[@]}" "$here/cgrun.sh" "$out/$tag.peak" "$out/$tag.ev" -- env WGOGC="${WGOGC:-}" WMEMLIMIT="${WMEMLIMIT:-}" PATH="$PATH" HOME="$HOME" GOCACHE="$work/gocache" VXTEST_CACHE="$work/vxcache" GOMODCACHE="$GOMODCACHE" GOPROXY=off GOTOOLCHAIN=local PROFTAG="$tag" VXTEST_VXLINT="$shim" /usr/bin/time -f '%e %U %S %M' -o "$out/$tag.time" "$@" >"$out/$tag.out" 2>"$out/$tag.err")
  kill $sp 2>/dev/null; wait $sp 2>/dev/null
  echo "$tag peak_MiB=$(( $(cat "$out/$tag.peak" 2>/dev/null || echo 0) / 1048576 )) time=$(tail -n1 "$out/$tag.time")"
}
for rep in 1 2 3 4 5; do
  run gotest$rep go test -count=1 -short "${pk[@]}"
  run vxlint-go$rep "$vx" --all -build go -vet on -vet-engine vxlint "${pk[@]}" -- -count=1 -short
  run vxgo-go$rep "$vx" --all -build go -vet on -vet-engine go "${pk[@]}" -- -count=1 -short
  WGOGC=100 run vxlint-go-gogc100-$rep "$vx" --all -build go -vet on -vet-engine vxlint "${pk[@]}" -- -count=1 -short
  WGOGC=50 run vxlint-go-gogc50-$rep "$vx" --all -build go -vet on -vet-engine vxlint "${pk[@]}" -- -count=1 -short
  WMEMLIMIT=64MiB WGOGC=100 run vxlint-go-lim64-$rep "$vx" --all -build go -vet on -vet-engine vxlint "${pk[@]}" -- -count=1 -short
done
