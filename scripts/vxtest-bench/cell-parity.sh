#!/usr/bin/env bash
# Vet parity of go test against vxtest -vet-engine vxlint on one pinned repository, clean and seeded.
# Usage: cell-parity.sh <owner/name> <commit> <rep>
# Env: VXTEST_BIN OUT WORK CMD_TIMEOUT_MIN
set -uo pipefail
[ -n "${DEBUG:-}" ] && set -x
repo=${1:?}; commit=${2:?}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
out=${OUT:?}; work=${WORK:?}; vx=${VXTEST_BIN:?}
vxlint=$(dirname "$vx")/vxlint
tmo=${CMD_TIMEOUT_MIN:-60}
tree=$work/tree
raw=$out/parity-raw
mkdir -p "$raw" "$work" || exit 1
export GOTOOLCHAIN=local GOFLAGS= GOMAXPROCS= CGO_ENABLED=1 GOMODCACHE=$work/modcache
t0=$(date +%s)
log() { echo "[$(( $(date +%s) - t0 ))s] $*"; }

IFS=$'\t' read -r _ _ tag wdir pkgs < <(awk -F'\t' -v r="$repo" '$1==r' "$here/parity-repos.tsv")
[ -n "${pkgs:-}" ] || { echo "no entry for $repo in parity-repos.tsv" >&2; exit 1; }
read -r -a pk <<<"$pkgs"

git init -q "$tree" || exit 1
git -C "$tree" remote add origin "https://github.com/$repo.git"
ok=0
for a in 1 2 3; do git -C "$tree" fetch -q --depth 1 origin "$commit" && ok=1 && break; sleep $((a * 5)); done
[ $ok = 1 ] || { echo "clone failed" >&2; exit 1; }
git -C "$tree" checkout -q -f FETCH_HEAD || exit 1
for a in 1 2 3; do (cd "$tree/$wdir" && go mod download >/dev/null 2>&1) && break; sleep 3; done
export GOPROXY=off
export PATH="$(dirname "$vxlint"):$PATH"
mod=""
jq -nc --arg repo "$repo" --arg pin "$commit" --arg tag "$tag" --arg wdir "$wdir" --arg pkgs "$pkgs" --arg go "$(go version)" --arg mod "$mod" \
  --arg vx "$("$vx" -version 2>&1 | head -n1)" '{repo:$repo,pin:$pin,tag:$tag,workdir:$wdir,pkgs:$pkgs,go:$go,module:$mod,vxtest:$vx}' >"$out/meta.json"

engine=unavailable; reason=""
if [ ! -x "$vxlint" ]; then reason="no vxlint binary built at this ref"
else
  pr=$(cd "$tree/$wdir" && "$vx" -all --dry-run -build native -vet on -vet-engine vxlint "${pk[@]}" -- 2>&1 >/dev/null); prc=$?
  if [ $prc -eq 0 ]; then engine=ok; else reason="probe exit $prc: $(head -c 200 <<<"$pr" | tr '\n' ' ')"; fi
fi
log "vxlint engine: $engine $reason"

run() { # <label> <tool> -- cmd...
  local l=$1 t=$2; shift 3
  local gc=$work/gocache-$t vc=$work/vxcache-$t
  rm -rf "$gc" "$vc" "$tree/$wdir/.vxtest"; mkdir -p "$gc" "$vc"
  (cd "$tree/$wdir" && env GOCACHE="$gc" VXTEST_CACHE="$vc" timeout --signal=KILL "${tmo}m" "$@" >"$raw/$l-$t.out" 2>&1; echo $? >"$raw/$l-$t.rc")
  gzip -f "$raw/$l-$t.out"
  log "$l $t rc=$(cat "$raw/$l-$t.rc")"
}
all() { # <label>
  local l=$1
  run "$l" go -- go test -count=1 -run '^$' "${pk[@]}"
  run "$l" vxgo -- "$vx" -all -build native -vet on -vet-engine go "${pk[@]}" -- -count=1 -run '^$'
  if [ "$engine" = ok ]; then
    run "$l" vxlint -- "$vx" -all -build native -vet on -vet-engine vxlint "${pk[@]}" -- -count=1 -run '^$'
    run "$l" vxlintgo -- "$vx" -all -build go -vet on -vet-engine vxlint "${pk[@]}" -- -count=1 -run '^$'
  else
    echo "$reason" >"$raw/$l-vxlint.unavailable"; echo "$reason" >"$raw/$l-vxlintgo.unavailable"
  fi
}

all clean

seedinfo=$(cd "$tree/$wdir" && go list -f '{{if .GoFiles}}{{.Name}} {{.Dir}}{{end}}' "${pk[@]}" 2>/dev/null | awk '$1!="main"' | head -n1)
[ -n "$seedinfo" ] || seedinfo=$(cd "$tree/$wdir" && go list -f '{{if .GoFiles}}{{.Name}} {{.Dir}}{{end}}' "${pk[@]}" 2>/dev/null | head -n1)
name=${seedinfo%% *}; sdir=${seedinfo#* }
if [ -z "$name" ] || [ ! -d "$sdir" ]; then echo "no seed package for $repo" >"$raw/seeded-go.unavailable"; log "no seed package"
else
  mod=$(cd "$sdir" && go list -f '{{.Module.Path}}' . 2>/dev/null | head -n1)
  moddir=$(cd "$sdir" && go list -f '{{.Module.Dir}}' . 2>/dev/null | head -n1)
  depdir=$moddir/zzvetdep
  mkdir -p "$depdir"
  printf 'package zzvetdep\n\nimport "fmt"\n\n// Logf wraps fmt.Sprintf.\nfunc Logf(format string, args ...interface{}) string { return fmt.Sprintf(format, args...) }\n' >"$depdir/dep.go"
  seed() { printf 'package %s\n\n%s\n' "$name" "$2" >"$sdir/zzvet_$1.go"; }
  seed atomic 'import "sync/atomic"

func zzAtomic() int64 {
	var x int64
	x = atomic.AddInt64(&x, 1)
	return x
}'
  seed bools 'func zzBools(a int) bool { return a == 1 || a == 1 }'
  seed errorsas 'import "errors"

func zzErrorsAs(err error) bool {
	var t string
	return errors.As(err, &t)
}'
  seed ifaceassert 'import "io"

func zzIface(r io.Reader) bool {
	_, ok := r.(interface{ Read(p []byte) string })
	return ok
}'
  seed nilfunc 'func zzNilFunc() bool { return zzNilFunc == nil }'
  seed printf 'import "fmt"

func zzPrintf() string { return fmt.Sprintf("%d", "x") }'
  seed slog 'import "log/slog"

func zzSlog() { slog.Info("msg", "key") }'
  seed stringintconv 'func zzStringInt(i int) string { return string(i) }'
  seed printfdep "import \"$mod/zzvetdep\"

func zzPrintfDep() string { return zzvetdep.Logf(\"%d\", \"x\") }"
  printf '//go:build go1.21\n\npackage %s\n\nimport "math/rand/v2"\n\nfunc zzStdVersion() int { return rand.IntN(5) }\n' "$name" >"$sdir/zzvet_stdversion.go"
  printf 'package %s\n\n// +build zzvet\n' "$name" >"$sdir/zzvet_buildtag.go"
  printf 'package %s\n\nimport "testing"\n\nfunc Testzzbad(t *testing.T) {}\n\nfunc ExampleZzNoSuchIdent() {}\n\n//go:debug panicnil=1\n' "$name" >"$sdir/zzvet_tests_test.go"
  printf 'package %s_test\n\nfunc ExampleZzNoSuchIdentExternal() {}\n' "$name" >"$sdir/zzvet_testsx_test.go"
  printf '%s\n' "$sdir" >"$raw/seed.dir"
  all seeded
  rm -f "$sdir"/zzvet_*.go; rm -rf "$depdir"
fi

python3 -I "$here/parity-check.py" "$out" || echo "parity script failed" >&2
log done
exit 0
