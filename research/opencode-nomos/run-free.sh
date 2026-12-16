#!/usr/bin/env bash
# No credentials, no paid model, no repository code executed inside probe container.
set -euo pipefail
cd "$(dirname "$0")"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/bin" "$tmp/oc" "$tmp/nomos"
curl --fail --silent --show-error --location --retry 2 --max-time 180 \
  https://github.com/anomalyco/opencode/releases/download/v2.4.3/opencode-linux-x64.tar.gz -o "$tmp/opencode.tar.gz"
curl --fail --silent --show-error --location --retry 2 --max-time 120 \
  https://github.com/mgantlett/nomos/releases/download/v4.39.1/nomos_4.39.1_linux_amd64.deb -o "$tmp/nomos.deb"
printf '%s  %s\n' 1bf509e8055b00693bf14d1623fd74712a7c6c107565e2acf38044944e7535d7 "$tmp/opencode.tar.gz" 2db0ff8dd4fecdf6d84c3bed86eda237ca679b83ba3eb2f636e320853ffcda11 "$tmp/nomos.deb" | sha256sum -c -
tar -xzf "$tmp/opencode.tar.gz" -C "$tmp/oc"
dpkg-deb -x "$tmp/nomos.deb" "$tmp/nomos"
install -m 755 "$(find "$tmp/oc" -type f -name opencode -print -quit)" "$tmp/bin/opencode"
install -m 755 "$(find "$tmp/nomos" -type f -name nomos -print -quit)" "$tmp/bin/nomos"
curl --fail --silent --show-error --location --max-time 60 \
  https://raw.githubusercontent.com/mgantlett/nomos/ee66b7e07cc021c1cfb0ca76fb6e8770546a0ca1/substrate/cli/templates/hooks/nomos.ts.tmpl -o "$tmp/nomos.ts"
test "$(git hash-object "$tmp/nomos.ts")" = 746f6ee35ad66250b18c959707ba33130a1c70b7
cp probe.py "$tmp/probe.py"
chmod 755 "$tmp" "$tmp/bin"
chmod 644 "$tmp/nomos.ts" "$tmp/probe.py"
# Image tag is mutable: record the resolved image ID; benchmark image pinning is a later prerequisite.
docker pull python:3.12-bookworm
image="$(docker image inspect --format '{{.Id}}' python:3.12-bookworm)"
printf 'LAB_IMAGE=%s\n' "$image"
# Explicitly no credentials, host workspace, Docker socket or host network mounted.
# Container has a disposable /tmp; all input artifacts are read-only.
cid="$(docker create --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
  --user 65534:65534 --pids-limit 256 --memory 4g --cpus 2 \
  --tmpfs /tmp:rw,nosuid,nodev,exec,mode=1777,size=2g \
  --mount "type=bind,src=$tmp,dst=/input,readonly" \
  "$image" python /input/probe.py)"
trap 'docker rm -f "$cid" >/dev/null 2>&1 || true; rm -rf "$tmp"' EXIT
test "$(docker inspect --format '{{.HostConfig.NetworkMode}}' "$cid")" = none
test "$(docker inspect --format '{{.HostConfig.ReadonlyRootfs}}' "$cid")" = true
docker inspect --format 'LAB_ISOLATION={{json .HostConfig.NetworkMode}} {{json .HostConfig.ReadonlyRootfs}} {{json .HostConfig.CapDrop}} {{json .Config.User}}' "$cid"
timeout --signal=TERM --kill-after=10 300 docker start -a "$cid"
test "$(docker inspect --format '{{.State.ExitCode}}' "$cid")" = 0
