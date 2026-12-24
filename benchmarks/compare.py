"""Read-only CLI comparison. Only synthetic homes are scanned; no cleanup commands."""

import argparse
import json
import os
from pathlib import Path
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import time


ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = ("baseline", "sharded", "flat", "tiny", "modules")


def files(case):
    # The last two shapes follow BenchmarkScanFullDirectoryListing and
    # BenchmarkFoldedDirNativeWalker in tw93/Mole cmd/analyze/scanner_test.go.
    if case == "baseline":
        yield "README", b"x" * 4096
    elif case == "tiny":
        for i in range(10_000):
            yield f"entry-{i:05d}.txt", b"x"
    elif case == "modules":
        for project in range(12):
            for package in range(10):
                for i in range(40):
                    yield f"p{project}/node_modules/pkg{package}/f{i}.js", b"export default 1;\n"
    else:
        for i in range(32_768):
            shard = f"{i // 128:02x}"
            prefix = f"{shard}/" if case == "sharded" else ""
            yield f"{prefix}{shard}{i:062x}-a", i.to_bytes(4, "little") * 1024


def fixture(home, case):
    root = home / "Library/Caches/go-build"
    count = logical = allocated = mole_bytes = 0
    for name, content in files(case):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(content)
        st = path.stat()
        count += 1
        logical += st.st_size
        allocated += st.st_blocks * 512
        # Darwin read_dir_darwin.go caps each allocation at its logical length.
        mole_bytes += min(st.st_size, st.st_blocks * 512)
    return dict(count=count, logical=logical, allocated=allocated, mole_bytes=mole_bytes)


def invoke(args, home):
    env = {"PATH": os.environ["PATH"], "HOME": str(home), "TMPDIR": str(home / "tmp"),
           "TERM": "dumb", "NO_COLOR": "1", "MO_NO_OPLOG": "1", "LC_ALL": "C"}
    start = time.perf_counter_ns()
    result = subprocess.run(args, check=True, stdin=subprocess.DEVNULL, capture_output=True,
                            timeout=60, cwd=home, env=env)
    return result.stdout, (time.perf_counter_ns() - start) / 1_000_000


def measure(case, home, args):
    (home / "tmp").mkdir()
    expected = fixture(home, case)
    scope = home / "Library/Caches"
    if args.scope == "root":
        scope /= "go-build"
    tools = {"purge": [args.purge, "scan", "--json"], "mole": [args.mole, "analyze", "--json", scope]}
    if args.engine:
        tools["engine"] = [args.engine, "--json", scope]
    times = {name: [] for name in tools}
    names = list(tools)
    for turn in range(args.runs + 1):
        start = turn % len(names)
        for name in names[start:] + names[:start]:
            stdout, elapsed = invoke(tools[name], home)
            data = json.loads(stdout)
            valid = data["scan_status"] == "complete" and data["total_files"] == expected["count"]
            if name == "purge":
                valid &= data["allocated_bytes"] == expected["allocated"] and data["logical_bytes"] == expected["logical"]
            else:
                valid &= data["total_size"] == expected["mole_bytes"] and Path(data["path"]) == scope
            if not valid:
                raise ValueError(f"{case}/{name}: expected {expected}, got {str(data)[:500]}")
            if turn:
                times[name].append(round(elapsed, 4))
    medians = {name: round(statistics.median(values), 3) for name, values in times.items()}
    return {"case": case, **expected, "median_ms": medians, "samples_ms": times}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--purge", type=Path, default=ROOT / "purge-mac")
    parser.add_argument("--mole", type=Path, default=shutil.which("mo"))
    parser.add_argument("--engine", type=Path, help="Optional Mole analyze-go executable")
    parser.add_argument("--runs", type=int, default=12)
    parser.add_argument("--scope", choices=("parent", "root"), default="parent",
                        help="Where to point Mole: parent emits one entry, root lists top-level children")
    parser.add_argument("--case", choices=SCENARIOS, action="append")
    parser.add_argument("--json", action="store_true", help="Include raw samples in JSON on stdout")
    args = parser.parse_args()
    if sys.platform != "darwin" or not args.mole or not 1 <= args.runs <= 100:
        parser.error("Requires macOS, mo on PATH or --mole, and 1–100 measured runs.")
    for key in ("purge", "mole", "engine"):
        path = getattr(args, key)
        if path:
            setattr(args, key, path.absolute())
    with tempfile.TemporaryDirectory(prefix="purge-version-") as tmp:
        home = Path(tmp).resolve()
        (home / "tmp").mkdir()
        version = invoke([args.mole, "--version"], home)[0].decode().strip().splitlines()[0]
    report = {"mole": version, "machine": platform.machine(), "macOS": platform.mac_ver()[0],
              "runs": args.runs, "scope": args.scope, "warmup": 1, "results": []}
    if not args.json:
        print(f"{version} · macOS {report['macOS']} · {args.scope} · {args.runs} warm runs · wall-clock medians")
    for case in args.case or SCENARIOS:
        with tempfile.TemporaryDirectory(prefix="purge-bench-") as tmp:
            record = measure(case, Path(tmp).resolve(), args)
        report["results"].append(record)
        if not args.json:
            display = "  ".join(f"{tool} {ms:.2f} ms" for tool, ms in record["median_ms"].items())
            print(f"{case:9} {record['count']:6} files  {display}  ✓ totals verified", flush=True)
    if args.json:
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
