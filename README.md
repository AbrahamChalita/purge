# purge-mac

[![CI](https://github.com/AbrahamChalita/purge/actions/workflows/ci.yml/badge.svg)](https://github.com/AbrahamChalita/purge/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/AbrahamChalita/purge)](https://github.com/AbrahamChalita/purge/releases/latest)
![Language](https://img.shields.io/badge/written%20in-Blood%200.0.21-5b6ef5)
![Platform](https://img.shields.io/badge/macOS-Apple%20Silicon%2015%2B-black)
![License](https://img.shields.io/badge/license-MIT-green)

A fast, stage-first Mac cleanup and app removal tool written in [Blood 0.0.21](https://github.com/anomalyco/blood/tree/v0.0.21) and inspired by [Mole](https://github.com/tw93/Mole). Inspect storage, clean caches, remove verified apps and leftovers, and undo any mistake with one key.

Use `purge-mac` explicitly: macOS ships a separate `/usr/sbin/purge` command.

## Install

### Homebrew *(Apple Silicon macOS 15+)*

```sh
brew install abrahamchalita/tap/purge-mac
```

### Release installer

```sh
curl -fsSL https://github.com/AbrahamChalita/purge/releases/latest/download/install.sh | sh
```

Installs to `~/.local/bin` without `sudo` or editing shell configs, verifies the release SHA-256, keeps `purge-mac.previous` on upgrades, and refuses `--uninstall` while items remain staged. Binaries are signed ad hoc (not notarized); verify build provenance with `gh attestation verify FILE --repo AbrahamChalita/purge`.

### Build from source

Requires Xcode Command Line Tools and [Blood 0.0.21](https://github.com/anomalyco/blood/blob/v0.0.21/README.md#get-started).

```sh
git clone https://github.com/AbrahamChalita/purge.git
cd purge
blood build purge.main -o ./purge-mac
./purge-mac
```

Start with a read-only command such as `purge-mac scan` or `purge-mac orphans`.

## What it does

Run **`./purge-mac`** to open the 5-item home menu with a live disk usage bar, staged-recovery count, truecolor light/dark adaptation, mouse click/scroll support, fuzzy search highlights, and split Master–Detail live preview on wide terminals (`≥ 112` columns).

- **Clean (`1` / `Enter`)** — Zero-prompt **Quick Clean** for safe user-owned developer, app, and browser caches (never touches `Desktop`/`Documents`/`Downloads` or asks for `sudo`). Surfaces an uninstalled-app leftover pill (`o`) and a critical-disk hint pointing to **Explore (`e`)** if your disk is still `≥ 90%` full (`< 30 GB` free).
- **Uninstall (`2`)** — Fast batched app list with graceful Quit for running apps, lazy `Leftovers` and `Services` (including BTM entries) tabs, deep **`i`** inspector (APFS reclaimable bytes, exclusive App Group Containers, `.pkg` `lsbom` files, BTM), live **`d`** toggle for safe caches/logs and exclusive Group Containers, and single-key **`u`** undo.
- **Explore (`3`)** — Interactive disk analyzer for any folder with a clickable squarified treemap (**`v`**), duplicate finder with APFS clonefile dedup (**`D`**), Finder reveal (**`o`**), and multi-folder staging.
- **Optimize (`4`)** — **Smart Auto-Optimize** runs 6 safe maintenance tasks automatically (including backup-verified SQLite compaction), surfaces health/performance diagnostics (Touch ID sudo, Ollama models, mounted disk images, elevated Spotlight/`syspolicyd` CPU), batches 2 admin tasks (`dns` guarded for active VPNs, `fonts`) under one `sudo` prompt (**`a`**), keeps 9 manual resets opt-in (**`m`**), removes Ollama models via `ollama rm` (**`o`**), and lazy-loads recoverable **Slim apps** (**`s`**).
- **Status (`5`)** — Live read-only CPU, GPU, memory, disk, network, battery, and top-process dashboard.

Footer hotkeys from home: **`C`** Custom Clean (parallelized picker across **39** dev caches, 14 browsers, app/system caches, lazy `Projects` & `Installers`) · **`R`** Recovery (`undo`, `Trash`, or permanent `delete`) · **`P`** Protect · **`U`** Update · **`Q`** Quit.

## Safety & recovery

- **Stage-first with undo** — Moves items on the same volume into private `~/.purge-mac` with `renameatx_np` (exclusive, no-follow, beneath) and BLAKE3 metadata receipts so **`u`** restores everything cleanly.
- **Clear about freeing space** — Staging alone frees 0 B. Summary screens clearly show **`x` free space** (parallel `O_NOFOLLOW` permanent delete behind explicit confirmation), **`t` Trash**, **`u` undo**, and **`Enter` keep staged**.
- **Never empties Trash** — Removing items from Trash ends recovery; Purge leaves that decision to you.
- **Strict allowlists & `lsof` checks** — Unknown layouts, protected paths, and files currently open by any process stay in place (generic `node`/`python`/`ruby`/`java` background processes don't block idle caches).
- **Minimal, fixed `sudo`** — Only opted-in administrator actions invoke fixed, non-shell `sudo` commands (both Developer ID and root-owned Mac App Store app moves & restores have been verified live).

## How Purge compares with Mole

Comparison against [Mole](https://github.com/tw93/Mole) (`1ca807b` / local `1.78.0`). See [docs/benchmarks.md](docs/benchmarks.md) for methodology and raw timings.

| Area | Purge | Mole |
| --- | --- | --- |
| Disk explorer | Clickable treemap (`v`), APFS clonefile dedup (`D`), fuzzy highlighting, mouse support, JSON | Interactive disk explorer, large files, JSON |
| Clean up | Zero-prompt Quick Clean + parallelized Custom Clean (**39** dev/AI/IDE caches, 10 project types, 14 browsers, app/system caches, launch jobs, leftovers) | Broad cache, log, temp, leftover, installer and project cleanup |
| Recovery | Stage-first with BLAKE3 receipts, companion restore ordering, optional `x` permanent delete | Text/JSON history; `clean`/`purge`/`installer` delete permanently |
| Uninstall | `mdls`-batched list, deep `i` inspect, Developer ID & App Store (`--admin`), `LoginItems`, launch jobs, `d` data/Group Container toggle, single `u` undo | Remove apps, review associated data, check leftovers |
| Maintenance | 6 auto tasks (incl. backup-verified SQLite), 2 batched admin tasks (VPN-safe DNS), 9 manual, `ollama rm`, self-update, recoverable Slim apps | Health dashboard, 19 auto tasks, slimming, self-update |
| Terminal UI | Truecolor light/dark adaptation, mouse click/scroll, split live preview (`≥ 112` cols), fuzzy highlights | Bubble Tea / shell interactive menus |

## Documentation

| Guide | Contents |
| --- | --- |
| [Commands & targets](docs/commands.md) | All 39 dev cache keys, 17 upkeep tasks, `projects`, `browsers`, `caches`, `installers`, `explore`, `status`, `services`, `update`, `slim`, `protect`, `scan`, and exit codes |
| [Safety & recovery](docs/safety.md) | Permissions, receipts, fixed `sudo` actions, app verification OIDs, `orphans`, `doctor`, `verify`, `uninstall`, and `audit` |
| [Benchmarks](docs/benchmarks.md) | Leftover discovery comparison, orphan accuracy harness, and scan speed tables vs. Mole 1.78.0 |
| [Development](docs/development.md) | Building with Blood 0.0.21, tests, lint, CI pipeline, and cutting releases |

## License

[MIT License](LICENSE) · See [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) for Blood and upstream notices.
