#!/usr/bin/env bash
# usage: runner-loop.sh <n>   keeps one ephemeral runner container (vxc-runner-<n>) on host `hosting`, with a fresh JIT config per job.
# Runs on the workstation; the JIT config goes over ssh stdin, no GitHub credential is stored on the VPS.
set -uo pipefail
n=${1:?n}; name=vxc-runner-$n; host=${RUNNER_HOST:-hosting}; group=${RUNNER_GROUP_ID:-3}; image=${RUNNER_IMAGE:-vxc-runner:2}
while :; do
  if [[ $(ssh -o BatchMode=yes "$host" "docker inspect -f '{{.State.Running}}' $name 2>/dev/null") == true ]]; then
    ssh -o BatchMode=yes "$host" "docker wait $name" >/dev/null; continue
  fi
  ssh -o BatchMode=yes "$host" "docker rm -f $name >/dev/null 2>&1"
  jit=$(gh api -X POST orgs/versatile-labs/actions/runners/generate-jitconfig -f "name=$name-$(date +%s)" -F "runner_group_id=$group" \
    -f 'labels[]=self-hosted' -f 'labels[]=vxc-accept' --jq .encoded_jit_config) || { echo "jit failed, retry in 30s" >&2; sleep 30; continue; }
  echo "[$(date +%T)] $name starting"
  printf '%s\n' "$jit" | ssh -o BatchMode=yes "$host" "docker run -i --name $name --cpus=2.5 --memory=6g --memory-swap=6g --pids-limit=4096 --cpu-shares=128 --security-opt no-new-privileges -v /root/vxc-runner/cache:/cache $image bash -c 'read -r J; exec ./run.sh --jitconfig \"\$J\"'"
  echo "[$(date +%T)] $name exited rc=$?"; sleep 3
done
