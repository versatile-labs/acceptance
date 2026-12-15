#!/usr/bin/env bash
# Usage: [FREE_DISK_MIN_GB=40] scripts/free-disk.sh
set -euo pipefail

minimum=${FREE_DISK_MIN_GB:-40}
trap 'df -h /' EXIT
available=$(df --output=avail -BG / | awk 'NR == 2 {print $1}')
if ! [[ "$available" =~ ^[0-9]+G$ && "$minimum" =~ ^[0-9]+$ ]]; then
  echo "free disk: could not read available space ($available) or threshold ($minimum), removing unused tools"
  sudo rm -rf /usr/share/dotnet /usr/local/lib/android /opt/ghc /usr/local/.ghcup /opt/hostedtoolcache/CodeQL /usr/local/share/boost
elif (( 10#${available%G} < 10#$minimum )); then
  echo "free disk: $available available, below ${minimum}G, removing unused tools"
  sudo rm -rf /usr/share/dotnet /usr/local/lib/android /opt/ghc /usr/local/.ghcup /opt/hostedtoolcache/CodeQL /usr/local/share/boost
else
  echo "free disk: $available available, at least ${minimum}G, skipping cleanup"
fi
