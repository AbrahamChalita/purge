#!/bin/sh
# Build the release files from a tested binary.
# Usage: ci/package.sh ./purge-mac dist
set -eu

root=$(cd "$(dirname "$0")/.." && pwd -P)
bin=$1
mkdir -p "$2"
out=$(cd "$2" && pwd -P)
version=$(sed -n 's/^ *version: "\(.*\)"$/\1/p' "$root/package.blood")
name=purge-mac-$version-macos-arm64
fail() { echo "FAIL: $1" >&2; exit 1; }

[ "$("$bin" --version)" = "purge-mac $version" ] || fail "the binary is not version $version"
[ "$(lipo -archs "$bin")" = arm64 ] || fail "the binary is not arm64 only"
otool -l "$bin" | grep -q 'minos 15.0' || fail "the minimum macOS changed. Update install.sh, purge-mac.rb and this check."
# Only the system library, and no path from the machine that built it.
[ "$(otool -L "$bin" | tail -n +2 | awk '{print $1}')" = /usr/lib/libSystem.B.dylib ] || fail "unexpected linked library"
if strings -a "$bin" | grep -E '/Users/[A-Za-z]|/private/(tmp|var/folders)'; then fail "the binary contains a build path"; fi
codesign --verify --strict "$bin" || fail "invalid signature"

tmp=$(mktemp -d)
trap 'rm -rf "${tmp:?}"' EXIT
mkdir "$tmp/$name"
cp "$bin" "$tmp/$name/purge-mac"
cp -R "$root/LICENSE" "$root/THIRD-PARTY-NOTICES.md" "$root/package.lock" "$root/licenses" "$tmp/$name/"
chmod -R u=rwX,go=rX "$tmp/$name"
find "$tmp/$name" -exec touch -h -t 202001010000 {} +
# The same input always gives the same archive.
(cd "$tmp" && find "$name" -type f | LC_ALL=C sort |
    COPYFILE_DISABLE=1 tar --format ustar --no-xattrs --no-mac-metadata --uid 0 --gid 0 --uname root --gname wheel -cf - -T - |
    gzip -9n) > "$out/$name.tar.gz"

sha=$(shasum -a 256 < "$out/$name.tar.gz" | cut -d' ' -f1)
for file in install.sh purge-mac.rb; do
    sed "s/@VERSION@/$version/g; s/@SHA256@/$sha/g" "$root/packaging/$file" > "$out/$file"
    if grep -q '@[A-Z0-9]*@' "$out/$file"; then fail "$file still has a placeholder"; fi
done
chmod 755 "$out/install.sh"
(cd "$out" && shasum -a 256 "$name.tar.gz" install.sh purge-mac.rb > SHA256SUMS)
echo "Packaged $name.tar.gz"
echo "  sha256 $sha"
