#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p payload/extract payload/nomos
curl -fsSL --retry 2 https://github.com/anomalyco/opencode/releases/download/v2.4.3/opencode-linux-x64.tar.gz -o payload/opencode.tgz
curl -fsSL --retry 2 https://github.com/mgantlett/nomos/releases/download/v4.39.1/nomos_4.39.1_linux_amd64.deb -o payload/nomos.deb
printf '%s  %s\n' 1bf509e8055b00693bf14d1623fd74712a7c6c107565e2acf38044944e7535d7 payload/opencode.tgz 2db0ff8dd4fecdf6d84c3bed86eda237ca679b83ba3eb2f636e320853ffcda11 payload/nomos.deb | sha256sum -c -
tar -xzf payload/opencode.tgz -C payload/extract
dpkg-deb -x payload/nomos.deb payload/nomos
install -m755 "$(find payload/extract -type f -name opencode -print -quit)" payload/opencode
install -m755 "$(find payload/nomos -type f -name nomos -print -quit)" payload/nomos-bin
curl -fsSL --retry 2 https://raw.githubusercontent.com/mgantlett/nomos/ee66b7e07cc021c1cfb0ca76fb6e8770546a0ca1/substrate/cli/templates/hooks/nomos.ts.tmpl -o payload/nomos.ts
sha256sum payload/opencode payload/nomos-bin payload/nomos.ts
cp contracts.py payload/
# Image tag is resolved here, then immutable digest recorded and used for execution.
docker pull python:3.12
image="$(docker image inspect python:3.12 --format '{{index .RepoDigests 0}}')"
echo "Runner image: $image"
# No repository checkout, secrets, host sockets, or external network in the test container.
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --user 1000:1000 --pids-limit 256 --memory 3g --cpus 2 --tmpfs /tmp:rw,exec,nosuid,nodev,mode=1777 --mount "type=bind,src=$PWD/payload,dst=/lab,readonly" "$image" python /lab/contracts.py
