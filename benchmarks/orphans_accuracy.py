#!/usr/bin/env python3
"""Repeatable read-only accuracy benchmark for automatic orphan discovery.

Seeds synthetic `io.purgebench.*` positive and negative controls inside a
disposable HOME directory, runs `purge-mac orphans --json`, verifies the
fixture tree is byte-for-byte unchanged, and reports precision/recall and
clean_key exact match. Exits non-zero on any FP, FN, or filesystem mutation.
"""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]

# Positive controls: must appear in `candidates` with exact `clean_keys`.
POSITIVES = {
    "io.purgebench.removedtwo": [
        "orphan.cache.io.purgebench.removedtwo",
        "orphan.logs.io.purgebench.removedtwo",
    ],
    "io.purgebench.removeddata": [],
    "io.purgebench.removedshipit": [
        "orphan.cache.io.purgebench.removedshipit",
        "orphan.logs.io.purgebench.removedshipit",
    ],
}

# Negative controls: must NOT appear in `candidates`.
NEGATIVES = {
    "io.purgebench.installed",
    "io.purgebench.renamed",
    "io.purgebench.staged",
    "io.purgebench.hasagent",
    "io.purgebench.clitool",
    "io.purgebench.weakonly",
    "io.purgebench.passwordvault",
    "io.purgebench.linked",
    "io.purgebench.denied",
}


def write_file(path: Path, data: bytes = b"fixture"):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def write_plist(path: Path, bundle_id: str):
    write_file(
        path,
        (
            '<plist version="1.0"><dict>'
            f"<key>CFBundleIdentifier</key><string>{bundle_id}</string>"
            "</dict></plist>"
        ).encode(),
    )


def snapshot(home: Path) -> dict:
    state = {}
    for root, dirs, files in os.walk(home, followlinks=False):
        root_p = Path(root)
        for name in sorted(dirs + files):
            p = root_p / name
            rel = str(p.relative_to(home))
            if p.is_symlink():
                state[rel] = ("symlink", os.readlink(p))
            elif p.is_file():
                try:
                    state[rel] = ("file", p.read_bytes())
                except PermissionError:
                    state[rel] = ("unreadable", None)
            elif p.is_dir():
                state[rel] = ("dir", None)
    return state


def seed(home: Path) -> list[Path]:
    locked: list[Path] = []
    # Positive 1: Caches + Logs + Preferences
    write_file(home / "Library/Caches/io.purgebench.removedtwo/entry")
    write_file(home / "Library/Logs/io.purgebench.removedtwo/app.log")
    write_file(home / "Library/Preferences/io.purgebench.removedtwo.plist")

    # Positive 2: Application Support + Saved Application State (no clean_keys)
    write_file(home / "Library/Application Support/io.purgebench.removeddata/state")
    write_file(home / "Library/Saved Application State/io.purgebench.removeddata.savedState/data")

    # Positive 3: Caches + Caches/*.ShipIt + Logs
    write_file(home / "Library/Caches/io.purgebench.removedshipit/entry")
    write_file(home / "Library/Caches/io.purgebench.removedshipit.ShipIt/update")
    write_file(home / "Library/Logs/io.purgebench.removedshipit/app.log")

    # Negative 1: Installed app bundle matching ID
    for bid in ("io.purgebench.installed", "io.purgebench.renamed"):
        write_file(home / f"Library/Caches/{bid}/entry")
        write_file(home / f"Library/Logs/{bid}/app.log")
    write_plist(home / "Applications/InstalledApp.app/Contents/Info.plist", "io.purgebench.installed")
    write_plist(home / "Applications/DifferentDisplayName.app/Contents/Info.plist", "io.purgebench.renamed")

    # Negative 3: Staged app bundle in ~/.purge-mac
    write_file(home / "Library/Caches/io.purgebench.staged/entry")
    write_file(home / "Library/Logs/io.purgebench.staged/app.log")
    staged_hex = "StagedApp".encode().hex()
    op = home / f".purge-mac/1798086659027470000-glocal.{staged_hex}"
    write_plist(op / "payload.app/Contents/Info.plist", "io.purgebench.staged")

    # Negative 4: LaunchAgent plist owner
    write_file(home / "Library/Caches/io.purgebench.hasagent/entry")
    write_file(home / "Library/Logs/io.purgebench.hasagent/app.log")
    write_file(
        home / "Library/LaunchAgents/io.purgebench.hasagent.plist",
        (
            '<plist version="1.0"><dict>'
            "<key>Label</key><string>io.purgebench.hasagent</string>"
            "<key>Program</key><string>/usr/bin/true</string>"
            "</dict></plist>"
        ).encode(),
    )

    # Negative 5: Installed CLI tool matching token in bundle ID
    write_file(home / "Library/Caches/io.purgebench.clitool/entry")
    write_file(home / "Library/Logs/io.purgebench.clitool/app.log")
    cli = home / ".local/bin/clitool"
    write_file(cli, b"#!/bin/sh\n")
    cli.chmod(0o755)

    # Negative 6: Weak evidence (single Library area only)
    write_file(home / "Library/Caches/io.purgebench.weakonly/entry")

    # Negative 7: Security/credential keyword exclusion
    write_file(home / "Library/Caches/io.purgebench.passwordvault/entry")
    write_file(home / "Library/Logs/io.purgebench.passwordvault/app.log")

    # Negative 8: Symlinked Caches entry pointing to user data
    keep = home / "Documents/keep"
    write_file(keep / "private", b"keep")
    (home / "Library/Caches/io.purgebench.linked").parent.mkdir(parents=True, exist_ok=True)
    (home / "Library/Caches/io.purgebench.linked").symlink_to(keep, target_is_directory=True)
    write_file(home / "Library/Logs/io.purgebench.linked/app.log")

    # Negative 9: Permission denied (chmod 000) Caches directory
    denied_dir = home / "Library/Caches/io.purgebench.denied"
    write_file(denied_dir / "secret", b"keep")
    write_file(home / "Library/Logs/io.purgebench.denied/app.log")
    os.chmod(denied_dir, 0o000)
    locked.append(denied_dir)

    return locked


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--purge", type=Path, default=ROOT / "purge-mac")
    args = parser.parse_args()
    purge_bin = args.purge.resolve(strict=True)

    with tempfile.TemporaryDirectory(prefix="purge-orphan-acc-") as tmp:
        home = Path(tmp).resolve() / "home"
        home.mkdir()
        locked = seed(home)
        try:
            before = snapshot(home)
            env = {
                "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
                "HOME": str(home),
                "NO_COLOR": "1",
                "TERM": "dumb",
            }
            proc = subprocess.run(
                [str(purge_bin), "orphans", "--json"],
                env=env,
                cwd=home,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=60,
            )
            after = snapshot(home)
        finally:
            for d in locked:
                try:
                    os.chmod(d, 0o700)
                except OSError:
                    pass

        read_only_ok = before == after
        data = json.loads(proc.stdout)
        candidates = {c["id"]: sorted(c.get("clean_keys", [])) for c in data.get("candidates", [])}
        bench_hits = {cid: keys for cid, keys in candidates.items() if cid.startswith("io.purgebench.")}

        tp = sorted(set(POSITIVES) & set(bench_hits))
        fn = sorted(set(POSITIVES) - set(bench_hits))
        fp = sorted(NEGATIVES & set(bench_hits))
        key_exact = all(bench_hits.get(cid) == sorted(exp) for cid, exp in POSITIVES.items())

        precision = len(tp) / (len(tp) + len(fp)) if (tp or fp) else 1.0
        recall = len(tp) / len(POSITIVES) if POSITIVES else 1.0

        report = {
            "exit_code": proc.returncode,
            "scan_status": data.get("scan_status"),
            "true_positives": tp,
            "false_positives": fp,
            "false_negatives": fn,
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "clean_key_exact_match": key_exact,
            "read_only_verified": read_only_ok,
        }
        print(json.dumps(report, indent=2))
        if fp or fn or not key_exact or not read_only_ok:
            return 1
        return 0


if __name__ == "__main__":
    sys.exit(main())
