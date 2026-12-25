#!/bin/sh
# Test the packaged installer offline in a disposable home.
# Usage: ci/install-test.sh dist
set -eu

dist=$(cd "$1" && pwd -P)
root=$(cd "$(dirname "$0")/.." && pwd -P)
tmp=$(mktemp -d)
trap 'rm -rf "${tmp:?}"' EXIT
HOME=$(cd "$tmp" && pwd -P)/home
export HOME
mkdir "$HOME"
archive=$(echo "$dist"/purge-mac-*-macos-arm64.tar.gz)
version=$(sed -n 's/^VERSION="\(.*\)"$/\1/p' "$dist/install.sh")
bin=$HOME/.local/bin

fail() { echo "FAIL: $1" >&2; exit 1; }
# run EXPECTED_STATUS TEXT ARGS... runs the installer and checks its output
run() {
    want=$1; text=$2; shift 2
    status=0
    out=$(sh "$dist/install.sh" "$@" 2>&1 </dev/null) || status=$?
    [ "$status" = "$want" ] || { echo "$out" >&2; fail "install.sh $* exited $status, expected $want"; }
    case $out in *"$text"*) ;; *) echo "$out" >&2; fail "output lacks: $text" ;; esac
    [ -z "$(find "$HOME" -name '.purge-mac.new*')" ] || fail "left a temporary file"
    echo "ok: $text"
}

(cd "$dist" && shasum -a 256 -c SHA256SUMS >/dev/null) || fail "SHA256SUMS does not match"
[ "$(tar -tzf "$archive" | grep -c LICENSE)" -ge 2 ] || fail "the archive lacks license files"

run 1 "unknown option" --force
run 1 "not installed" --uninstall
run 1 "no such archive" --archive "$tmp/none"
cp "$archive" "$tmp/bad.tar.gz"; printf x >> "$tmp/bad.tar.gz"
run 1 "checksum mismatch" --archive "$tmp/bad.tar.gz"
head -c 1000 "$archive" > "$tmp/short.tar.gz"
run 1 "checksum mismatch" --archive "$tmp/short.tar.gz"
[ ! -e "$bin/purge-mac" ] || fail "a failed install left a binary"

run 0 "Installed purge-mac $version" --archive "$archive"
[ "$("$bin/purge-mac" --version)" = "purge-mac $version" ] || fail "the installed binary does not run"
run 0 "Installed" --archive "$archive"
[ ! -e "$bin/purge-mac.previous" ] || fail "reinstalling the same version kept a copy"
printf '#!/bin/sh\necho older\n' > "$bin/purge-mac"; chmod 755 "$bin/purge-mac"
run 1 "checksum mismatch" --archive "$tmp/bad.tar.gz"
[ "$("$bin/purge-mac")" = older ] || fail "a failed upgrade changed the installed version"
run 0 "Kept the earlier version" --archive "$archive"
[ "$("$bin/purge-mac.previous")" = older ] || fail "the earlier version was not kept"

mkdir "$tmp/open"; chmod 777 "$tmp/open"
run 1 "every user can write" --archive "$archive" --dir "$tmp/open"
run 1 "not a folder you own" --archive "$archive" --dir /usr/bin
run 1 "full path" --archive "$archive" --dir bin
mkdir "$tmp/brew"; ln -s "$bin/purge-mac" "$tmp/brew/purge-mac"
run 1 "not installed by this script" --archive "$archive" --dir "$tmp/brew"
run 1 "not installed by this script" --uninstall --dir "$tmp/brew"

# Staged items block an uninstall. Records and settings survive one.
mkdir -p "$HOME/.purge-mac/1-go/payload" "$HOME/.config/purge-mac"
echo 'keep' > "$HOME/.config/purge-mac/protected"
run 1 "still staged" --uninstall
[ -x "$bin/purge-mac" ] || fail "a refused uninstall removed the binary"
rmdir "$HOME/.purge-mac/1-go/payload"
run 0 "Removed purge-mac" --uninstall
[ -z "$(ls "$bin")" ] || fail "uninstall left files"
{ [ -d "$HOME/.purge-mac/1-go" ] && [ -f "$HOME/.config/purge-mac/protected" ]; } || fail "uninstall removed records or settings"

# A partly downloaded script and the unrendered template install nothing.
size=$(wc -c < "$dist/install.sh")
head -c $((size - 12)) "$dist/install.sh" > "$tmp/part.sh"
sh "$tmp/part.sh" --archive "$archive" >/dev/null 2>&1 || true
if sh "$root/packaging/install.sh" --archive "$archive" >/dev/null 2>&1; then fail "the template ran"; fi
[ ! -e "$bin/purge-mac" ] || fail "a partial script installed something"
echo "Install test passed: purge-mac $version"
