#!/bin/sh
# Install purge-mac for the current user. Never uses sudo and changes no
# shell settings. Each release publishes its own copy of this script, which
# accepts only the archive with the SHA-256 below.
#
#   sh install.sh                  install to ~/.local/bin
#   sh install.sh --dir DIR        install to another folder you own
#   sh install.sh --archive FILE   use a downloaded archive
#   sh install.sh --uninstall      remove the command, keep recovery records
set -eu

VERSION="@VERSION@"
SHA256="@SHA256@"
REPO="https://github.com/AbrahamChalita/purge"

die() { echo "purge-mac: $1" >&2; exit 1; }

main() {
    dir=''; archive=''; remove=''
    while [ $# -gt 0 ]; do
        case $1 in
            --dir) [ $# -gt 1 ] || die "--dir needs a folder."; dir=$2; shift 2 ;;
            --archive) [ $# -gt 1 ] || die "--archive needs a file."; archive=$2; shift 2 ;;
            --uninstall) remove=1; shift ;;
            *) die "unknown option: $1" ;;
        esac
    done

    user_path=$PATH
    PATH="/usr/bin:/bin:/usr/sbin:/sbin"
    [ "$(id -u)" != 0 ] || die "run as your normal user, without sudo."
    case ${HOME:-} in /*) ;; *) die "HOME is not set to a full path." ;; esac
    dir=${dir:-$HOME/.local/bin}
    case $dir in /*) ;; *) die "--dir needs a full path." ;; esac
    target=$dir/purge-mac

    if [ -L "$target" ] || { [ -e "$target" ] && [ ! -f "$target" ]; }; then
        die "$target was not installed by this script. Remove it with the tool that created it, such as Homebrew."
    fi
    if [ -n "$remove" ]; then uninstall; return; fi

    case $VERSION$SHA256 in *@*) die "this is the template. Use install.sh from $REPO/releases." ;; esac
    [ "$(uname -s)" = Darwin ] || die "macOS only."
    # A shell running under Rosetta reports x86_64 on Apple Silicon.
    [ "$(sysctl -n hw.optional.arm64 2>/dev/null || echo 0)" = 1 ] || die "Apple Silicon only."
    major=$(sw_vers -productVersion | cut -d. -f1)
    [ "$major" -ge 15 ] || die "macOS 15 or later is required."

    mkdir -p "$dir" || die "cannot create $dir."
    { [ "$(stat -f %u "$dir")" = "$(id -u)" ] && [ -w "$dir" ]; } || die "$dir is not a folder you own. Choose another with --dir."
    [ -z "$(find "$dir/" -maxdepth 0 -perm -0002)" ] || die "every user can write to $dir. Choose another with --dir."

    tmp=$(mktemp -d)
    new=$dir/.purge-mac.new.$$
    trap 'rm -rf "${tmp:?}"; rm -f "$new" "$new.old"' EXIT
    trap 'exit 130' INT TERM HUP

    name=purge-mac-$VERSION-macos-arm64
    if [ -z "$archive" ]; then
        archive=$tmp/$name.tar.gz
        echo "Downloading purge-mac $VERSION…"
        curl --proto '=https' --tlsv1.2 -fsSL --retry 3 -o "$archive" "$REPO/releases/download/v$VERSION/$name.tar.gz" ||
            die "download failed. Nothing was changed."
    fi
    [ -f "$archive" ] || die "no such archive: $archive"
    actual=$(shasum -a 256 < "$archive" | cut -d' ' -f1)
    [ "$actual" = "$SHA256" ] || die "checksum mismatch. Nothing was changed.
  expected $SHA256
  received $actual"

    tar -xzf "$archive" -C "$tmp" "$name/purge-mac" || die "cannot unpack the archive. Nothing was changed."
    codesign --verify --strict "$tmp/$name/purge-mac" 2>/dev/null || die "the binary's signature is damaged. Nothing was changed."
    [ "$("$tmp/$name/purge-mac" --version)" = "purge-mac $VERSION" ] || die "the binary does not run on this Mac. Nothing was changed."

    # Copy beside the target first, so that each rename is atomic.
    cp "$tmp/$name/purge-mac" "$new"
    chmod 755 "$new"
    if [ -f "$target" ] && ! cmp -s "$target" "$new"; then
        cp -p "$target" "$new.old"
        mv -f "$new.old" "$target.previous"
        echo "Kept the earlier version as $target.previous"
    fi
    mv -f "$new" "$target"
    echo "Installed purge-mac $VERSION in $dir"
    case ":$user_path:" in
        *":$dir:"*) echo "Run: purge-mac" ;;
        *) echo "Run: $target"
           echo "To use the short name, add this folder to your PATH: $dir" ;;
    esac
}

uninstall() {
    # Without the command, staged items would have no tool to restore them.
    for item in "$HOME"/.purge-mac/*/payload "$HOME"/.purge-mac/*/payload.app; do
        [ ! -e "$item" ] || die "items are still staged. Run purge-mac undo or purge-mac trash first."
    done
    [ -e "$target" ] || [ -e "$target.previous" ] || die "not installed in $dir."
    rm -f "$target" "$target.previous"
    echo "Removed purge-mac from $dir"
    echo "Kept your recovery records (~/.purge-mac) and protection list (~/.config/purge-mac)."
}

# The last line, so that a partly downloaded script does nothing.
main "$@"
