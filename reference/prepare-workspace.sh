#!/usr/bin/env bash
# Only prepare a new, empty disposable workspace. Never modify existing user config.
set -euo pipefail
root="$(cd "$(dirname "$0")" && pwd -P)"
[[ $# == 1 ]] || { echo 'Usage: bash reference/prepare-workspace.sh NEW_DIRECTORY' >&2; exit 2; }
[[ ! -e "$1" ]] || { echo 'Refusing existing workspace' >&2; exit 2; }
test "$(git hash-object "$root/plugin/nomos.ts")" = 746f6ee35ad66250b18c959707ba33130a1c70b7
mkdir -p "$1/.opencode/plugins"
cp "$root/plugin/nomos.ts" "$1/.opencode/plugins/nomos.ts"
cp "$root/opencode.json" "$1/opencode.json"
printf 'Prepared partial reference workspace at %s; not an execution or exact Arena adapter.\n' "$1"
