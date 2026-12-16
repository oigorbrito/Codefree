#!/usr/bin/env bash
# Install verified upstream binaries; no model requests, no credential reads.
set -euo pipefail
cd "$(dirname "$0")"
root="$(pwd -P)"
mkdir -p runtime
tmp="$(mktemp -d "$root/runtime/.stage.XXXXXX")"
trap 'rm -rf "$tmp"' EXIT
python3 - "$tmp" <<'PY'
import hashlib,json,pathlib,sys,urllib.request
m=json.load(open('manifest.json'))
root=pathlib.Path(sys.argv[1])
for key,name in [('opencode','opencode.tar.gz'),('nomos','nomos.deb')]:
    target=root/name
    with urllib.request.urlopen(m[key]['artifact'],timeout=120) as r,target.open('wb') as out:
        while chunk:=r.read(1024*1024):
            out.write(chunk)
    with target.open('rb') as f: got=hashlib.file_digest(f,'sha256').hexdigest()
    if got!=m[key]['sha256']: raise SystemExit('digest mismatch: '+key)
    print(key+' sha256 verified: '+got)
PY
test "$(git hash-object plugin/nomos.ts)" = 746f6ee35ad66250b18c959707ba33130a1c70b7
mkdir "$tmp/oc" "$tmp/nomos" "$tmp/bin"
tar -xzf "$tmp/opencode.tar.gz" -C "$tmp/oc"
dpkg-deb -x "$tmp/nomos.deb" "$tmp/nomos"
install -m 755 "$(find "$tmp/oc" -type f -name opencode -print -quit)" "$tmp/bin/opencode"
install -m 755 "$(find "$tmp/nomos" -type f -name nomos -print -quit)" "$tmp/bin/nomos"
test ! -e runtime/bin || { echo 'runtime/bin already exists; use a fresh clone' >&2; exit 1; }
mv "$tmp/bin" runtime/bin
printf 'Verified binaries installed in %s/runtime/bin; no inference invoked.\n' "$root"
