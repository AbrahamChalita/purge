"""Compare user-path discovery only. No uninstall, clean or elevated commands."""

import argparse
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CASES = (("Firefox", "org.mozilla.firefox"), ("Zed", "dev.zed.Zed"),
         ("Starlight", "io.purgebench.Starlight"))
UUID = "12345678-ABCD-4EF0-8901-234567890ABC"
MOLE_DISCOVERY = r'''
source "$1/lib/core/common.sh"
# Keep system lookups of the per-user Darwin cache within the fixture.
mole_darwin_user_cache_root() { printf '%s\n' "$HOME/darwin-cache"; }
find_app_files "$2" "$3" "$4"
'''


def seed(home, name, bundle):
    recent = "Application Support/com.apple.sharedfilelist/com.apple.LSSharedFileList.ApplicationRecentDocuments"
    personal = {
        f"Application Support/{name}", f"Application Support/{bundle}",
        f"WebKit/{bundle}", f"WebKit/com.apple.WebKit.Networking/{bundle}",
        f"Containers/{bundle}", f"HTTPStorages/{bundle}", f"Cookies/{bundle}.binarycookies",
        f"Autosave Information/{bundle}",
    }
    owned = personal | {
        f"Caches/{bundle}", f"Caches/{name}", f"Logs/{bundle}", f"Logs/{name}",
        f"Caches/{bundle}.ShipIt", f"Preferences/{bundle}.plist",
        f"Saved Application State/{bundle}.savedState", f"Preferences/ByHost/{bundle}.{UUID}.plist",
        f"{recent}/{bundle}.sfl4", f"Caches/com.plausiblelabs.crashreporter.data/{bundle}",
        f"Caches/com.crashlytics.data/{bundle}", f"Application Support/com.bugsnag.Bugsnag/{bundle}",
    }
    unrelated = {
        f"Caches/{bundle}Fake", f"Logs/{name} Studio", f"Application Support/{name} Beta",
        f"Preferences/{bundle}.beta.plist", f"Application Support/{bundle}.other",
        f"Group Containers/ABCDEFGHIJ.group.{bundle}", "Application Support/Google/GoogleUpdater",
        f"Preferences/ByHost/{bundle}.beta.{UUID}.plist",
    }
    for rel in sorted(owned | unrelated):
        path = home / "Library" / rel
        if not rel.endswith((".plist", ".sfl4", ".binarycookies")):
            path /= "sentinel"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"fixture")
    sentinel = home / "Documents/keep"
    sentinel.mkdir(parents=True)
    (sentinel / "private").write_bytes(b"keep")
    link = f"Library/Application Scripts/{bundle}"
    (home / link).parent.mkdir()
    (home / link).symlink_to(sentinel, target_is_directory=True)
    app = home / "Applications" / f"{name}.app"
    (app / "Contents").mkdir(parents=True)
    (app / "Contents/Info.plist").write_text(
        f'<plist version="1.0"><dict><key>CFBundleIdentifier</key><string>{bundle}</string>'
        f'<key>CFBundleName</key><string>{name}</string></dict></plist>')
    return app, {"Library/" + s for s in owned}, {"Library/" + s for s in personal}, link


def score(paths, expected, personal, link):
    return {
        "found": len(paths & expected), "expected": len(expected),
        "personal_found": len(paths & personal), "personal_expected": len(personal),
        "missed": sorted(expected - paths),
        "other_candidates": sorted(paths - expected - {link}),
        "symlink_listed": link in paths,
    }


def snapshot(home):
    files = {}
    for directory in ("Library", "Documents", "Applications"):
        for path in (home / directory).rglob("*"):
            if path.is_symlink():
                files[str(path)] = str(path.readlink())
            elif path.is_file():
                files[str(path)] = path.read_bytes()
    return files


def compare(home, args, name, bundle):
    app, expected, personal, link = seed(home, name, bundle)
    # common.sh ensures this file exists when loaded, even in dry-run mode.
    (home / "Library/Logs/mole").mkdir()
    (home / "Library/Logs/mole/mole.log").touch(mode=0o600)
    (home / "tmp").mkdir()
    env = dict(PATH="/usr/bin:/bin:/usr/sbin:/sbin", HOME=str(home), TMPDIR=str(home / "tmp"),
               MOLE_TEST_MODE="1", MOLE_TEST_APP_FAMILY_ROOT=str(home / "Applications"),
               MOLE_UNINSTALL_SYSTEM_APPS_DIR=str(home / "Applications"), MOLE_DRY_RUN="1",
               MO_NO_OPLOG="1", NO_COLOR="1", TERM="dumb")
    result = []
    for phase in ("installed", "removed"):
        if phase == "removed":
            app.rename(home / "removed-bundle")
        before = snapshot(home)
        opts = dict(env=env, cwd=home, timeout=45, text=True, stdin=subprocess.DEVNULL, capture_output=True)
        audit = subprocess.run([args.purge, "audit", bundle, "--json"], **opts)
        if audit.returncode != 1 or snapshot(home) != before:
            raise RuntimeError(f"Expected a read-only, incomplete audit for the symlink: {audit}")
        data = json.loads(audit.stdout)
        if data["unchecked"] != 1 or data["id"] != bundle:
            raise ValueError(data)
        purge = {entry["path"].replace("<UUID>", UUID) for entry in data["paths"]}
        mole = subprocess.run(["/bin/bash", "-c", MOLE_DISCOVERY, "discovery", args.libexec,
                               bundle, name, app if phase == "installed" else ""], **opts)
        after = snapshot(home)
        if mole.returncode or after != before:
            changed = [str(Path(p).relative_to(home)) for p in before.keys() | after.keys()
                       if before.get(p) != after.get(p)]
            raise RuntimeError(f"Mole discovery exit {mole.returncode}, changed {changed}: {mole.stderr}")
        # Fail on out-of-scope output, never read or resolve a reported path.
        candidates = {str(Path(line).relative_to(home)) for line in mole.stdout.splitlines() if line}
        if not candidates or not purge or link in purge:
            raise ValueError("Discovery returned no comparable output or Purge listed a symlink")
        result.append(dict(app=name, phase=phase, purge=score(purge, expected, personal, link),
                           mole=score(candidates, expected, personal, link)))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--purge", type=Path, default=ROOT / "purge-mac")
    parser.add_argument("--libexec", type=Path, default=Path("/opt/homebrew/opt/mole/libexec"))
    args = parser.parse_args()
    args.libexec = args.libexec.resolve(strict=True)
    args.purge = args.purge.resolve(strict=True)
    version = next(line.split('"')[1] for line in (args.libexec / "mole").read_text().splitlines()
                   if line.startswith('VERSION="'))
    records = []
    for name, bundle in CASES:
        with tempfile.TemporaryDirectory(prefix="purge-leftovers-") as tmp:
            records.extend(compare(Path(tmp).resolve(), args, name, bundle))
    print(json.dumps(dict(mole_version=version, scope="user data discovery only", results=records), indent=2))


if __name__ == "__main__":
    main()
