#!/usr/bin/env bash
# CODEFREE interactive distribution. Linux x86-64/glibc, no sudo.
set -euo pipefail
umask 077
die() { printf '%s\n' "$*" >&2; exit 1; }
[[ "$(uname -s)" == Linux && "$(uname -m)" == x86_64 ]] || die 'Supported initially: Linux x86-64 (including compatible WSL).'
getconf GNU_LIBC_VERSION >/dev/null 2>&1 || die 'glibc required.'
for cmd in curl tar dpkg-deb sha256sum git install mktemp find cmp; do
  command -v "$cmd" >/dev/null || die "Missing prerequisite: $cmd"
done
root="$HOME/.local/share/codefree"
release="$root/releases/2.4.3-4.39.1"
bindir="$HOME/.local/bin"
mkdir -p "$root/releases" "$bindir"
[[ ! -e "$bindir/codefree" && ! -L "$bindir/codefree" ]] || die "Command already exists: $bindir/codefree (not overwritten)."
[[ ! -e "$release" ]] || die "Release already exists: $release (not overwritten)."
stage="$(mktemp -d "$root/releases/.install.XXXXXX")"
trap 'rm -rf -- "$stage"' EXIT
mkdir -p "$stage/bin" "$stage/oc" "$stage/nomos"
curl --fail --silent --show-error --location --retry 3 --proto '=https' \
  'https://github.com/anomalyco/opencode/releases/download/v2.4.3/opencode-linux-x64.tar.gz' -o "$stage/oc.tar.gz"
curl --fail --silent --show-error --location --retry 3 --proto '=https' \
  'https://github.com/mgantlett/nomos/releases/download/v4.39.1/nomos_4.39.1_linux_amd64.deb' -o "$stage/nomos.deb"
printf '%s  %s\n' '1bf509e8055b00693bf14d1623fd74712a7c6c107565e2acf38044944e7535d7' "$stage/oc.tar.gz" \
  '2db0ff8dd4fecdf6d84c3bed86eda237ca679b83ba3eb2f636e320853ffcda11' "$stage/nomos.deb" | sha256sum --check
tar -xzf "$stage/oc.tar.gz" -C "$stage/oc"
dpkg-deb -x "$stage/nomos.deb" "$stage/nomos"
install -m 755 "$(find "$stage/oc" -type f -name opencode -print -quit)" "$stage/bin/opencode"
install -m 755 "$(find "$stage/nomos" -type f -name nomos -print -quit)" "$stage/bin/nomos"
"$stage/bin/opencode" --version
"$stage/bin/nomos" --version
rm -rf -- "$stage/oc" "$stage/nomos" "$stage/oc.tar.gz" "$stage/nomos.deb"
cat > "$stage/bin/codefree" <<'LAUNCHER'
#!/usr/bin/env bash
set -euo pipefail
umask 077
bin="$(dirname "$(readlink -f "$0")")"
profile="$HOME/.local/share/codefree/profile"
export XDG_CONFIG_HOME="$profile/config"
export XDG_DATA_HOME="$profile/data"
export XDG_STATE_HOME="$profile/state"
export XDG_CACHE_HOME="$profile/cache"
export PATH="$bin:$PATH"
# Do not inherit paid API credentials or custom OpenAI endpoints.
unset OPENAI_API_KEY OPENAI_BASE_URL OPENAI_API_BASE OPENAI_ORG_ID OPENAI_PROJECT_ID
unset OPENROUTER_API_KEY OPENCODE_API_KEY OPENCODE_CONFIG OPENCODE_CONFIG_CONTENT OPENCODE_CONFIG_DIR
# Local interactive use is not a Harbor container. Do not pretend it is.
unset NOMOS_CONTAINER_SANDBOX
mkdir -p "$XDG_CONFIG_HOME/opencode" "$XDG_DATA_HOME" "$XDG_STATE_HOME" "$XDG_CACHE_HOME"
config="$XDG_CONFIG_HOME/opencode/opencode.json"
if [[ ! -e "$config" ]]; then
  cat > "$config" <<'CONFIG'
{
  "update": "disable",
  "warming": false,
  "policies": [
    {"action":"provider.use","resource":"*","effect":"deny"},
    {"action":"provider.use","resource":"openai","effect":"allow"},
    {"action":"integration.connect","resource":"*","effect":"deny"},
    {"action":"integration.connect","resource":"openai","effect":"allow"},
    {"action":"tool.use","resource":"websearch:*","effect":"deny"},
    {"action":"tool.use","resource":"webfetch:*","effect":"deny"}
  ]
}
CONFIG
fi
plugin="$XDG_CONFIG_HOME/opencode/plugins/nomos.ts"
if [[ ! -f "$plugin" ]]; then
  "$bin/nomos" hook install --user --opencode
fi
[[ -f "$plugin" ]] || { echo "Nomos hook not found at $plugin; refusing to start" >&2; exit 1; }
[[ "$(git hash-object "$plugin")" == 746f6ee35ad66250b18c959707ba33130a1c70b7 ]] || { echo 'Nomos hook differs from pinned reference; refusing to start.' >&2; exit 1; }
if [[ "${1:-}" == "--codefree-check" ]]; then
  "$bin/opencode" --version
  "$bin/nomos" --version
  printf 'CODEFREE: pinned Nomos hook verified; no inference.\n'
  exit 0
fi
if [[ $# == 0 ]]; then
  printf '%s\n' 'CODEFREE: OpenCode + Nomos. First use: /connect -> OpenAI -> Sign in with ChatGPT, then /models.' \
    'Do not enter API keys or enable paid credits. Use a trusted workspace; local mode is not a sandbox.' >&2
fi
exec "$bin/opencode" "$@"
LAUNCHER
chmod 755 "$stage/bin/codefree"
# Validate setup without making any model request.
"$stage/bin/codefree" --codefree-check
mv -T -- "$stage" "$release"
ln -s "$release/bin/codefree" "$bindir/codefree"
printf '\nInstalled: %s\nRun: %s\n' "$bindir/codefree" "$bindir/codefree"
case ":$PATH:" in *":$bindir:"*) ;; *) printf 'Add to your shell PATH: export PATH="$HOME/.local/bin:$PATH"\n';; esac
