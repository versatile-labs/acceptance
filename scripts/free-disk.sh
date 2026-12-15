#!/usr/bin/env bash
set -euo pipefail

minimum=${FREE_DISK_MIN_GB:-60}
trap 'df -h / || true' EXIT
if ! available=$(df --output=avail -B1 / | awk 'NR == 2 && NF == 1 {print $1}'); then
  reason="df failed"
elif ! [[ "$available" =~ ^[0-9]+$ ]]; then
  reason="could not parse available bytes from df"
elif ! [[ "$minimum" =~ ^[0-9]+$ ]]; then
  reason="could not parse threshold ($minimum)"
else
  if (( 10#$available >= 10#$minimum * 1024 ** 3 )); then
    echo "free disk: $available bytes available, at least ${minimum} GiB, skipping cleanup"
    exit 0
  fi
  reason="$available bytes available, below ${minimum} GiB"
fi
echo "free disk: $reason, removing unused tools"
sudo rm -rf /usr/share/dotnet /usr/local/lib/android /opt/ghc /usr/local/.ghcup /opt/hostedtoolcache/CodeQL /usr/local/share/boost
