#!/bin/sh
# Read-only smoke test of a built binary in a disposable home.
# Usage: ci/smoke.sh ./purge-mac
set -eu

bin=$(cd "$(dirname "$1")" && pwd -P)/$(basename "$1")
root=$(cd "$(dirname "$0")/.." && pwd -P)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
# Purge refuses a home reached through a link, and macOS links /var.
HOME=$(cd "$tmp" && pwd -P)/home
export HOME

fail() { echo "FAIL: $1" >&2; exit 1; }
# run EXPECTED_STATUS ARGS... leaves the output in $out
run() {
    want=$1; shift
    status=0
    out=$("$bin" "$@" 2>&1 </dev/null) || status=$?
    [ "$status" = "$want" ] || { echo "$out" >&2; fail "purge-mac $* exited $status, expected $want"; }
    echo "ok: purge-mac $* ($status)"
}
has() { case $out in *"$1"*) ;; *) echo "$out" >&2; fail "output lacks: $1" ;; esac; }
valid_json() { printf '%s' "$out" | plutil -convert json -o /dev/null -- - || fail "invalid JSON"; }

app=$HOME/code/app
mkdir -p "$app/node_modules/left/lib" "$app/src" "$HOME/Library/Caches/pip" "$HOME/Library/Logs" \
    "$HOME/Library/Caches/Google/Chrome/Default/Cache/Cache_Data" "$HOME/Library/Logs/Fixture" "$HOME/Downloads"
echo 'line' > "$HOME/Library/Logs/Fixture/main.log"
echo 'page' > "$HOME/Library/Caches/Google/Chrome/Default/Cache/Cache_Data/index"
echo '{}' > "$app/package.json"
echo '{}' > "$app/package-lock.json"
echo 'source' > "$app/src/main.js"
echo 'module' > "$app/node_modules/left/lib/index.js"
echo 'cache' > "$HOME/Library/Caches/pip/entry"
echo 'image' > "$HOME/Downloads/Fixture.dmg"
find "$HOME" -exec touch -h -t 202001010000 {} +
state() { (cd "$HOME" && find . -exec stat -f '%N %i %p %z %m' {} + | sort); }
before=$(state)

version=$(sed -n 's/^ *version: "\(.*\)"$/\1/p' "$root/package.blood")
run 0 --version
[ "$out" = "purge-mac $version" ] || fail "--version printed '$out', package.blood says $version"
if [ "${GITHUB_REF_TYPE:-}" = tag ]; then
    [ "${GITHUB_REF_NAME:-}" = "v$version" ] || fail "tag ${GITHUB_REF_NAME:-} does not match v$version"
fi

run 0 --help; has "--version"
run 0; has "Usage: purge-mac"
run 0 scan --json; has "\"name\":\"pip\",\"measured\":true"; valid_json
run 0 explore "$HOME" --json; valid_json
run 0 browsers --json; has '"browser":"Chrome"'; valid_json
run 0 caches --json; has '"name":"Fixture"'; has '"path":"/Library/Logs"'; valid_json
run 0 installers --json; has '"path":"Downloads/Fixture.dmg"'; has '"eligible":true'; valid_json
run 0 status --json; has '"memory_total_bytes":'; valid_json
run 0 status; has "Memory"
run 0 optimize --json; has '"name":"Settings files","status":"ok"'; valid_json
run 0 services --json; has '"services":'; valid_json
run 0 slim --json; has '"apps":'; valid_json
run 0 update --json; has '"current_version":'; valid_json
run 0 optimize thumbnails; has "Preview only"
run 0 projects --json; has '"path":"code/app/node_modules"'; has '"eligible":true'; valid_json
run 0 clean "$app/node_modules"; has "Preview only"
run 0 history

# Nothing may move without a terminal to confirm in.
run 1 clean "$app/node_modules" --apply
run 1 optimize thumbnails --apply
run 1 optimize dns --apply; has "Add --admin"
run 1 optimize dns --apply --admin; has "interactive terminal"
run 2 optimize dns --admin
run 2 clean pip --apply --admin
run 2 optimize unknown
run 2 clean "$HOME/Library"
run 2 clean svc.user.invalid
run 2 explore "$HOME/missing"
run 2 unknown
run 2 --version extra

[ "$before" = "$(state)" ] || fail "a read-only command changed the home folder"

# The protection list is the only file these commands write.
run 0 protect; has "Nothing yet"
run 0 protect "$HOME/code"; has "Protected: ~/code"
run 1 clean "$app/node_modules"; has "Protected by your list: ~/code"
run 1 protect relative/missing
run 0 unprotect "$HOME/code"
run 0 clean "$app/node_modules"; has "Preview only"
run 2 unprotect
echo "Smoke test passed: purge-mac $version"
