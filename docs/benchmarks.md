# Benchmarks

Reproducible leftover discovery and scan timing comparisons against [Mole](https://github.com/tw93/Mole) 1.78.0.

Back to [README](../README.md).

## Leftover discovery comparison

Run `python3 benchmarks/leftovers.py` with the built binary and Homebrew Mole, or specify `--libexec /path/to/mole/libexec`. Run `python3 benchmarks/orphans_accuracy.py --purge ./purge-mac` to measure automatic `orphans --json` precision, recall, `clean_keys` exact match and read-only invariance across synthetic positive and negative controls (installed, renamed, staged, launch agent, CLI tool, single-area weak evidence, credential keyword, symlink and `chmod 000` denied folders).

The [harness](../benchmarks/leftovers.py) compares `audit --json` against Mole's internal `find_app_files` in disposable homes. Each has 20 seeded data paths (including eight personal paths), eight unrelated or shared controls and one symlink. It checks the file contents and link targets before and after discovery. It invokes neither tool's removal commands. The benchmark uses Mole's internal shell API, which may change across releases.

| Synthetic app | Purge matches | Mole 1.78.0 matches |
| --- | ---: | ---: |
| Firefox | 20/20 | 19/20 |
| Zed | 20/20 | 19/20 |
| Starlight (unknown product) | 17/20 | 19/20 |

Results were identical with and without the synthetic bundle. Both found 57 of 60 unique paths. Mole received a display name and bundle ID; Purge received the ID alone and missed the three display-name folders for Starlight. Mole missed the WebKit Networking fixture in each case, listed two extra candidates per app (a shared group and a sibling preference), and surfaced the symlink. Purge marked the link unchecked and returned partial status. Reported candidates do not prove a file would be selected or deleted. These synthetic paths test the rules, not how frequently real apps use each location, or the safety of either uninstaller. [Raw results](../benchmarks/leftovers-1.78.0.json).

## Reproduce the scan comparison

```sh
python3 benchmarks/compare.py
python3 benchmarks/compare.py --scope root --runs 12 --json
```

Requires macOS, a built `purge-mac`, Python 3 and `mo` on PATH. Pass `--engine /opt/homebrew/opt/mole/libexec/bin/analyze-go` to include the direct Go binary where installed. `--case sharded` selects one workload. The script runs `scan --json` and `analyze --json` in temporary homes, never cleanup commands. Allow roughly 150 MiB of temporary space. `--json` includes raw timings.

Median wall milliseconds on an Apple Silicon Mac, macOS 27.4, installed Mole 1.78.0. One warm-up then 12 timed runs per tool, rotating start order. Timing includes process startup and capturing output, excludes fixture creation and JSON validation. Default `parent` scope points Mole at `Library/Caches` so it returns one top-level entry. Purge visits the same files, probes 13 missing roots and calculates age.

| Layout | Files | Purge | Mole CLI | Mole engine |
| --- | ---: | ---: | ---: | ---: |
| One 4 KiB file (baseline) | 1 | 3.51 | 54.83 | 40.34 |
| 256 directories, 4 KiB files | 32,768 | 16.82 | 52.62 | 37.63 |
| Flat, 4 KiB files | 32,768 | 45.97 | 67.00 | 44.65 |
| Flat, 1-byte files | 10,000 | 16.69 | 70.05 | 48.43 |
| 12 projects × 10 packages × 40 files | 4,800 | 8.68 | 75.63 | 48.48 |

Purge returned a summary sooner than the Mole CLI on each fixture. Mole's one-file baseline was similar to its sharded scan, so fixed costs or caching may explain much of the difference. Its direct Go binary finished the flat 32,768-file case 1.32 ms ahead of Purge. These wall times cannot isolate traversal speed. Other work on the machine was not controlled. Compare tools within a run; the baseline itself varied between runs.

The last two shapes adapt [Mole's scanner benchmarks](https://github.com/tw93/Mole/blob/1ca807b364cc733ec9f5527fb0c0f36a58d024fc/cmd/analyze/scanner_test.go) inside `go-build`. This is a CLI comparison, not a reproduction of Go microbenchmarks. Each run checks completion and file count, Purge's exact logical and allocated bytes, and Mole's [per-file size capped at logical length](https://github.com/tw93/Mole/blob/1ca807b364cc733ec9f5527fb0c0f36a58d024fc/cmd/analyze/read_dir_darwin.go#L144).

`--scope root` points Mole directly at `go-build`, which includes a detailed listing. For the 32,768-file flat case this run measured 213.89 ms for the Mole CLI versus 52.83 ms for Purge's summary. The default comparison better controls output volume. These timings cover warm synthetic scans only. They say nothing about cold disk scans, safe-move validation, uninstall accuracy or overall product parity.

Raw samples: [parent scope](../benchmarks/mole-1.78.0-parent.json) · [root scope](../benchmarks/mole-1.78.0-root.json) · [benchmark script](../benchmarks/compare.py) · [accuracy harness](../benchmarks/orphans_accuracy.py).
