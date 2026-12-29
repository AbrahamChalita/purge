# Commands & targets

Complete CLI and TUI reference for `purge-mac`. Run `./purge-mac` with no arguments for the interactive menu, or pass any command below explicitly. Redirected output or `TERM=dumb` prints help or read-only lists by default. There is no unattended write mode.

Back to [README](../README.md) · See also [Safety & recovery](safety.md).

## Contents

- [Uninstall apps from the menu](#uninstall-apps-from-the-menu)
- [Protect files and folders](#protect-files-and-folders)
- [Stage a developer cache and undo a move](#stage-a-developer-cache-and-undo-a-move)
- [Clean rebuildable project folders](#clean-rebuildable-project-folders)
- [Clean browser caches](#clean-browser-caches)
- [Clean app caches and logs](#clean-app-caches-and-logs)
- [Find downloaded installers](#find-downloaded-installers)
- [Explore any folder](#explore-any-folder)
- [Watch system status](#watch-system-status)
- [Check and tune this Mac](#check-and-tune-this-mac)
- [Manage background services](#manage-background-services)
- [Self-update](#self-update)
- [Slim universal apps](#slim-universal-apps)
- [Measure developer caches](#measure-developer-caches)

## Uninstall apps from the menu

1. Run `purge-mac`, press **`2`** for **Uninstall** and highlight an app. Use `/` to search and Enter to finish typing. **`i`** inspects the current app.
2. Press **Enter** to review that app. For a batch, mark apps with **Space** first: Enter reviews **only the marks**, not an extra highlighted row. If a search hides marks, Enter reveals them before review. Press **`c`** to clear marks without losing the search. Switching tabs clears marks. `Leftovers` and `Services` have their own removal options.
3. Check the app paths and any listed launch jobs. App data stays in place by default. **`d`** adds eligible extras to the review and shows their paths; press it again to exclude them. **Esc** cancels and returns to the list.
4. Press **Enter** to **move to Trash** (`t` also works). That's the final decision. No separate command or Recovery step is needed. A running app may need permission to quit first; administrator-owned items require a password for each move.

The result lists what moved and any failures. Press **`u`** to undo this uninstall, or use **`R`** from home later. Emptying Trash ends recovery and frees space. **`x`** is a separate, permanent option for user-owned items and requires another confirmation.

The command-line workflows are different: [`remove APP`](safety.md#remove-a-verified-app) previews or stages an app, while [`uninstall APP`](safety.md#review-an-uninstall) guides a manual removal.

## Protect files and folders

```sh
./purge-mac protect                   # List protected items
./purge-mac protect ~/work/client     # Never move this, anything inside it, or a folder that contains it
./purge-mac unprotect ~/work/client
```

The list applies to every command that stages an item or sends it to Trash. Purge checks it during the review and again just before each move. If you protect something already staged, `trash` refuses it and `undo` still works.

It is a plain text file, `~/.config/purge-mac/protected`, with one full path per line. You can edit it yourself: `~/` means your home folder, `#` starts a comment, and wildcards are not supported. Different capitalization and links to the same folder are recognized. If the file cannot be read or a line is not a full path, nothing moves until you fix it.

## Stage a developer cache and undo a move

```sh
./purge-mac clean go                  # Preview only
./purge-mac clean go --apply          # Inspect again, then type: stage go
./purge-mac history                   # Find the operation ID
./purge-mac undo ID                   # Check whether restore is possible
./purge-mac undo ID --apply           # Restore the cache
```

Replace `ID` with the complete ID from history. To send a staged cache to Trash instead of restoring it:

```sh
./purge-mac trash ID                  # Preview
./purge-mac trash ID --apply          # Separate typed confirmation
```

**Staging frees no space.** `clean` moves one entire cache to `~/.purge-mac/ID/payload` on the same volume. `trash` moves that directory to `~/.Trash/Purge-ID`. `undo` works from either location while the payload is intact and its original path is vacant. Purge never empties Trash. Removing the item from Trash ends recovery; Finder can do this automatically. Use Purge's `undo` rather than relying on Finder's Put Back metadata. A rebuild can consume additional disk space while the original cache is staged.

| Cleanup key | Eligible directory | Contents |
| --- | --- | --- |
| `go` | `~/Library/Caches/go-build` | Build and fuzz caches |
| `npm` | `~/.npm/_cacache` | Content and index files |
| `npm.logs` | `~/.npm/_logs` | Dated debug and dependency-resolution reports |
| `pip` | `~/Library/Caches/pip` | HTTP, wheel and self-check caches |
| `modules` | `~/Library/Developer/Xcode/DerivedData/ModuleCache.noindex` | Module cache only |
| `bun` | `~/Library/Caches/bun/@t@` | Hashed transpiler output |
| `pnpm` | `~/Library/Caches/pnpm/v11` | Public npm registry metadata only; package store and sibling lockfile stay put |
| `node-gyp` | `~/Library/Caches/node-gyp` | Versioned Node headers; future builds may need a download |
| `golangci` | `~/Library/Caches/golangci-lint` | Lint results |
| `homebrew` | `~/Library/Caches/Homebrew` | Downloaded formulae and casks |
| `uv` | `~/.cache/uv` | Python packages and environments created by `uv run` |
| `npx` | `~/.npm/_npx` | Packages run with `npx` |
| `playwright` | `~/Library/Caches/ms-playwright` | Downloaded browsers; refused if it holds MCP browser profiles, which can be signed in |
| `puppeteer` | `~/.cache/puppeteer` | Downloaded browsers |
| `yarn` | `~/Library/Caches/Yarn` | Packages |
| `bun.packages` | `~/.bun/install/cache` | Packages |
| `cargo.sources` | `~/.cargo/registry/src` | Unpacked crates; Cargo recreates them from its download cache |
| `gradle` | `~/.gradle/caches` | Dependencies and build outputs |
| `cocoapods` | `~/Library/Caches/CocoaPods` | Downloaded pods |
| `xcode.derived` | `~/Library/Developer/Xcode/DerivedData` | Built products, indexes and logs for every project |
| `xcode.devices` | `~/Library/Developer/Xcode/iOS DeviceSupport` | Debug symbols, copied again from a connected device |
| `go.mod` | `~/go/pkg/mod/cache` | Downloaded Go module zips and VCS cache |
| `maven` | `~/.m2/repository` | Downloaded Maven artifacts and lock metadata |
| `pnpm.store` | `~/Library/pnpm/store` | Content-addressable pnpm package store (refused if hard-linked to active projects) |
| `xcode.simulators` | `~/Library/Developer/CoreSimulator/Caches` | Simulator runtime `dyld` caches rebuilt on boot |
| `docker.logs` | `~/Library/Containers/com.docker.docker/Data/log` | Docker Desktop logs (volumes and images stay put) |
| `huggingface` | `~/.cache/huggingface/hub` | Downloaded Hugging Face model weights |
| `torch` | `~/.cache/torch` | PyTorch hub weights and inductor kernels |
| `whisper` | `~/.cache/whisper` | Downloaded Whisper speech models |
| `lmstudio` | `~/.cache/lm-studio` | Downloaded LM Studio model files |
| `ruff` | `~/Library/Caches/ruff` | Ruff lint cache |
| `swiftpm` | `~/Library/Caches/org.swift.swiftpm` | Downloaded Swift Package Manager packages |
| `pre-commit` | `~/.cache/pre-commit` | Cached pre-commit hook environments |
| `jetbrains.caches` | `~/Library/Caches/JetBrains` | JetBrains IDE indexes and caches |
| `vscode.cache` | `~/Library/Application Support/Code/CachedData` | VS Code V8 bytecode caches |
| `cursor.cache` | `~/Library/Application Support/Cursor/CachedData` | Cursor V8 bytecode caches |
| `typescript` | `~/Library/Caches/typescript` | Automatic TypeScript type definitions |
| `turbo` | `~/Library/Caches/turbo` | Turborepo local task cache artifacts |
| `codex.cache` | `~/.codex/cache` | Codex CLI cache files (sessions and auth stay put) |

All **39** cleanup keys take the entire named directory. Unrecognized layouts, partial reads, other owners or volumes, group/world-writable entries, busy tool binaries, and path-specific open file handles (`lsof`) block the move (generic `node`/`python`/`ruby`/`java` background processes no longer block idle caches). From `golangci` down, links move with the folder and are never followed. Keep logs you may need for diagnostics. The rules for Yarn, Puppeteer, Gradle, CocoaPods, DerivedData, Go modules, Maven, pnpm store, simulators, Docker logs and the newer AI/dev caches come from documented layouts (covered by fixture tests, not yet tried on every real cache). Stop build processes and editors that may start them.

## Clean rebuildable project folders

```sh
./purge-mac projects                              # Find them in your home folder
./purge-mac projects ~/code --json
./purge-mac clean ~/code/app/node_modules         # Preview only
./purge-mac clean ~/code/app/node_modules --apply # Then type: stage app/node_modules
```

`projects`, or the `Projects` tab in **Custom Clean (`C`)**, lists folders that your tools can create again, largest first, with the days since the folder, its manifest or the Git index last changed. `history`, `undo` and `trash` work as they do for caches. As with caches, staging frees no space.

| Folder | Required beside it |
| --- | --- |
| `node_modules` | `package.json`, plus a lockfile there or in a parent folder below home |
| `target` | `Cargo.toml`, and Cargo's own `CACHEDIR.TAG` inside |
| `.next`, `.nuxt`, `.svelte-kit`, `.turbo`, `.parcel-cache`, `.docusaurus` | `package.json` |
| `.angular` | `angular.json` |
| `.venv` | `pyproject.toml`, plus `uv.lock`, `poetry.lock` or `pdm.lock` |

- Purge refuses if a program has a file open in the folder or is running from the project, if the folder's contents changed in the last 24 hours, or if it contains a Git repository. An idle shell in the project does not count. The check covers your own processes at one moment, so stop dev servers and editors first.
- It cannot tell whether you edited files inside `node_modules` by hand. Reinstalling can need network access or private registry credentials. `target` also holds the programs you built.
- Links move with the folder and are never followed. A file hard-linked to somewhere outside the folder blocks the move, which can include pnpm installs that link to a shared store.
- Undo before you move, rename or delete the project: files return only to their original path.
- Python environments without a lockfile, `dist`, `build` and `vendor` are not offered, because they can hold work that nothing regenerates. Projects in `Library`, hidden folders or paths over 156 bytes are not supported. A whole-home scan also skips Applications, Movies, Music, Pictures and Public.

Exit codes for `projects`: `0` complete, `1` partial or a refused move, `2` invalid path.

## Clean browser caches

```sh
./purge-mac browsers        # Choose browsers to clean
./purge-mac browsers --json
```

`browsers`, or the `Browsers` tab in **Custom Clean (`C`)**, covers Chrome, Chromium, Brave, Edge, Vivaldi, Opera, Arc, Dia, Helium, Ardia, Phi, Ask, Radian and Firefox, across all profiles. It stages page, script and graphics caches: `Cache`, `Code Cache`, the GPU and shader caches, and Firefox's `cache2`. Each folder gets its own recovery record.

- Cookies, history, passwords, extensions, site storage and Service Worker data have no key and cannot be staged. Every file name must match the browser's cache format, or the folder stays.
- Quit the browser first. Purge refuses while it has any file open in its profile or cache.
- The rules were checked against real caches from Helium, Ardia, Dia, Phi, Ask and Radian. The other Chromium browsers share that format. Firefox is untested on real data.
- Safari is not covered, because macOS protects its cache.

## Clean app caches and logs

```sh
./purge-mac caches        # Choose app caches and logs
./purge-mac caches --json
```

`caches`, or the `Apps` tab in **Custom Clean (`C`)**, finds three kinds of folder in your Library:

- **Page caches** of Electron apps, with the same folders and file name rules as browsers.
- **App caches** in `~/Library/Caches`, when everything at the top level is a known web, graphics, crash/telemetry or update cache (`Cache.db*`, `fsCachedData`, `WebKit` network/HSTS caches, `Crashpad`, `Sentry`, `GPUCache`, `Dawn*`, `ShaderCache`, `com.apple.metal*`, `Sparkle`). Folders with unknown entries or offline site data (`CacheStorage`, `ServiceWorkers`) stay in place.
- **Logs** in `~/Library/Logs`, only when the folder holds nothing but log files.

Quit the app first. An open file in any of an app's Library folders blocks all of its caches. Folders under 1 MiB are counted but not listed. Apple's own folders are never offered.

The command also measures `/Library/Caches`, `/Library/Logs` and `/private/var/log`. Eligible third-party folders in `/Library/Caches` and `/Library/Logs` matching strict cache/log layouts can be staged with administrator rights (`--admin` on the CLI, or chosen interactively). Apple folders and `/private/var/log` remain measured only.

## Find downloaded installers

```sh
./purge-mac installers        # Choose installers to stage
./purge-mac installers --json
```

`installers`, or the `Installers` tab in **Custom Clean (`C`)**, looks for `.dmg`, `.iso`, `.pkg`, `.mpkg` and `.xip` files in Downloads, Desktop, Documents and Public, up to three folder levels deep. A `.zip` counts only when everything at its top level is an app or an installer. Purge reads the zip's file list and never unpacks it.

Purge cannot tell whether you installed them, or whether you could download them again. Disk images that are mounted, and files that a program has open, stay in place. Files that exist only in iCloud are counted but never downloaded. Undo and Trash work as they do for [explorer items](#explore-any-folder).

## Explore any folder

```sh
./purge-mac explore                 # Start in your home folder
./purge-mac explore ~/Movies
./purge-mac explore ~/Movies --json # Or redirect the output for plain text
```

`explore`, or **Explore (`3`)**, shows what fills a folder, largest first. Results appear while the scan runs. Use the arrow keys or `j`/`k` (or the mouse wheel) to move, Enter to open a folder, ← to go up, `/` to filter with fuzzy matched-character highlighting, **`v`** to toggle the squarified treemap view (with clickable boxes), **`D`** to find duplicate files and deduplicate them with APFS copy-on-write clonefiles (`cp -c -p`), `o` to show an item in Finder, `r` to measure again and `q` to quit. Press the space bar to select items, across folders if you like, and `d` to review and stage them. Finished folders stay in memory until you quit or press `r`.

Browsing never changes anything. `d` leaves the browser, shows every selected item and asks for typed confirmation. These are your own files, so Purge cannot tell whether you still need them. When a folder matches an existing cleanup key, the view names that command.

- You can select files and folders you own inside your home folder. Hidden items, `Library`, apps, media libraries and the standard folders themselves (such as `Documents`) are refused, as are paths over 156 bytes, items on other volumes and files that a program has open.
- An item inside an iCloud-synced folder also disappears from your other devices while it is staged.
- Sizes are allocated blocks. A hard-linked file counts once per view, so a file linked from two folders is charged to the first. Shared APFS blocks, snapshots and unreadable folders mean totals can differ from Finder and from the space you would recover.
- Links are never followed. Other volumes are listed but not measured until you open them.
- Purge asks macOS not to download online-only iCloud files, and stops if that setting is refused. Such folders are marked and left out of totals.
- macOS may ask whether your terminal can read Documents, Photos or other apps' data. Declining is safe: that folder is marked and the total becomes partial.
- A folder with more than 2,000 files groups the smallest into one row. Their size still counts.

Exit codes for `--json` and redirected output: `0` complete, `1` partial, `2` invalid path.

## Watch system status

```sh
./purge-mac status        # Live view. Press q to quit
./purge-mac status --json # One reading
```

`status`, or **Status (`5`)**, shows processor, graphics, memory, disk, network and battery use, and the busiest programs. It updates every 2 seconds and changes nothing.

- Memory counts app, wired and compressed memory, but not cached files.
- Network adds up the physical interfaces, so VPN traffic is not counted twice. Program percentages are recent averages from `ps`, where 100% is one core.
- Temperatures and fan speeds are not shown, because macOS does not offer them without administrator rights.

## Check and tune this Mac

```sh
./purge-mac optimize                    # Checks, then a choice of tasks
./purge-mac optimize --json             # Checks only
./purge-mac optimize thumbnails         # Preview a task
./purge-mac optimize thumbnails --apply # Then type: run thumbnails
```

`optimize`, or **Optimize (`4`)**, runs read-only health checks: disk space, memory pressure, uptime, battery, Spotlight, local snapshots, damaged settings files, launch jobs whose program is gone, Time Machine backups, third-party system caches, Touch ID sudo availability, installed Ollama models, plus conditional warnings for forgotten mounted user disk images (`.dmg`/`.iso`) and elevated Spotlight or Gatekeeper (`syspolicyd`) CPU usage.

In the TUI, **Smart Auto-Optimize** groups the **17** upkeep tasks into three tiers:

- **Auto (6):** `thumbnails`, `openwith`, `prefs`, `simulators`, `docker`, and `sqlite` run automatically (skipping tools that are not installed, running, or have no closed databases to compact).
- **Admin batch (2):** `dns` (skipped automatically when an active VPN is detected, with a macOS 27-safe `_mdnsresponder` fallback) and `fonts` run together under a single `sudo` prompt when you press **`a`**.
- **Manual (9):** `dsstore`, `dock`, `finder`, `menubar`, `audio`, `bluetooth`, `spotlight`, `snapshots`, and `touchid` stay opt-in under **`m`**.

When Ollama models are found, press **`o`** in Optimize to remove a selected model via the official `ollama rm <model>` CLI (Purge never raw-deletes `~/.ollama/models/blobs`).

| Task | What it runs |
| --- | --- |
| `thumbnails` | `qlmanage -r cache` and `qlmanage -r`. Finder makes previews again as you browse. |
| `openwith` | Scans `lsregister -dump Bundle` for missing root-volume `.app` entries (confirmed absent on disk), unregisters them with `lsregister -u`, and compacts with `lsregister -gc`. Your default apps stay. |
| `dns` | `sudo killall -HUP mDNSResponder` and `dscacheutil -flushcache`. Fixes sites that moved but still open at the old address. An [administrator action](safety.md#administrator-actions). |
| `dsstore` | `defaults write com.apple.desktopservices`. Stops `.DS_Store` files on network and USB drives. Run it again to return to the macOS default. |
| `fonts` | `sudo atsutil databases -remove`, then restarts the font server. An [administrator action](safety.md#administrator-actions). |
| `dock` | `killall Dock`. Restarts the Dock and clears its icon cache. |
| `finder` | `killall Finder`. Restarts Finder. |
| `menubar` | `killall SystemUIServer` and `killall ControlCenter`. Restarts menu bar extras. |
| `audio` | `sudo killall coreaudiod`. Restarts Core Audio. An [administrator action](safety.md#administrator-actions). |
| `bluetooth` | `sudo killall bluetoothd`. Restarts Bluetooth. An [administrator action](safety.md#administrator-actions). |
| `prefs` | `killall cfprefsd`. Refreshes the preferences daemon. |
| `spotlight` | `sudo mdutil -E /`. Rebuilds the Spotlight index. An [administrator action](safety.md#administrator-actions). |
| `simulators` | `xcrun simctl delete unavailable`. Removes unavailable Xcode simulators. |
| `docker` | `docker builder prune -f` and `docker image prune -f` (from `/opt/homebrew/bin/docker` or `/usr/local/bin/docker`). Never touches volumes. |
| `snapshots` | `sudo tmutil thinlocalsnapshots / 10000000000 4`. Thins up to 10 GB of local APFS snapshots. An [administrator action](safety.md#administrator-actions). |
| `touchid` | Copies `/etc/pam.d/sudo_local.template` to `/etc/pam.d/sudo_local` and enables `auth` so Touch ID works for `sudo` across macOS updates. An [administrator action](safety.md#administrator-actions). |
| `sqlite` | Backup-verified `PRAGMA integrity_check`, WAL checkpoint, and `VACUUM` on closed Safari, Messages, Mail (V10/V11), Chrome, Arc, Dia, and Brave Browser databases. |

Tasks have no recovery record, because they only reset data that macOS rebuilds, restart daemons or flip one setting.

## Manage background services

```sh
./purge-mac services              # Inspect and stage third-party launch jobs
./purge-mac services --json       # Read-only JSON inventory
./purge-mac clean svc.user.<KEY> --apply
./purge-mac clean svc.agent.<KEY> --apply --admin
```

`services`, or the `Services` tab in **Uninstall (`2`)**, lists third-party launch agents and daemons from `~/Library/LaunchAgents`, `/Library/LaunchAgents` and `/Library/LaunchDaemons`, prioritizing jobs with missing targets, alongside Background Task Management entries in the TUI. Apple services (`com.apple.*`) are excluded, and shared updaters (Google Keystone/Updater, Microsoft AutoUpdate) stay out of batches. Staging unloads a loaded job (`launchctl bootout`) and moves its plist to `~/.purge-mac/<id>/payload`; `undo` restores the plist and reloads jobs that were previously loaded (`launchctl bootstrap`). System-level launch jobs require `--admin` and use fixed `sudo` commands without a shell.

`remove` can also unload and stage external, non-shared launch agents/daemons associated with a verified app before staging the app bundle itself. Shared, unknown, or label-only loaded jobs still block automatic app removal.

## Self-update

```sh
./purge-mac update                # Check GitHub Releases (read-only)
./purge-mac update --json         # Offline-safe JSON status
./purge-mac update --apply        # Download, verify SHA-256 + codesign, swap
./purge-mac update --archive FILE --apply
```

The **Update (`U`)** TUI checks for newer releases from GitHub. Installs managed by Homebrew (`/opt/homebrew/`, `/usr/local/Cellar/`) are refused with a pointer to `brew upgrade purge-mac`. Updates verify the archive SHA-256 against `SHA256SUMS`, verify `codesign --verify --strict` and `--version`, require typed confirmation on CLI, keep the previous binary as `<target>.previous`, and swap atomically without `sudo`.

## Slim universal apps

```sh
./purge-mac slim                  # Scan universal apps and pick one
./purge-mac slim --json           # Read-only JSON report
./purge-mac slim "App Name"       # Preview reclaimable non-arm64 bytes
./purge-mac slim "App Name" --apply
```

Press **`s`** in **Optimize (`4`)** (or run `./purge-mac slim`) to find universal Mach-O binaries (`arm64` + `x86_64`) inside `Contents/MacOS` and `Contents/Frameworks` using an in-process Mach-O fat header pre-filter and `lipo -detailed_info`. To keep thinning safe and reversible:

- Refuses root-owned apps, Mac App Store apps (`_MASReceipt/receipt`), running apps, protected apps, and apps with background items.
- Clones the bundle via APFS copy-on-write (`cp -cRp`), thins the clone with `lipo -thin arm64`, re-signs ad hoc (`codesign --force --deep --sign -`), and verifies with `codesign --verify --strict`. If any step fails, the original app is never touched.
- Stages the untouched original bundle in `~/.purge-mac/<id>/payload.app` and records the thinned bundle's fingerprint in `thinned`. `undo` verifies the thinned copy has not been updated or modified, moves it to `replaced.app`, and restores the original signed app byte-for-byte.
- **Note:** ad-hoc re-signing replaces the original Developer ID signature; Keychain, firewall or privacy prompts may appear once.

## Measure developer caches

```sh
./purge-mac scan
./purge-mac scan -i
./purge-mac scan --json
```

Run as yourself. The scanner reads directory listings and metadata under `$HOME`. Scans do not run other tools, move files or delete anything. `--json` prints exact byte counts and completion status.

`scan` shows a progress line, then prints a report. `scan -i` (or `scan --interactive`) opens a live terminal view. Completed caches appear while the scan continues. After sorting, use **↑/↓** or **k/j** to move, **Enter** to toggle details, **r** to rescan and **q** to quit. During the scan, **q** or **Ctrl-C** requests cancellation between filesystem reads. A blocked OS call can delay cancellation.

`NO_COLOR=1` disables color. Redirecting stdout disables progress and styling. Interactive mode falls back to a report when stdin or stdout is not a terminal, or when `TERM=dumb`.

Example from a synthetic home directory, with the results sorted by size:

```text
  ◆ Purge  /  Developer caches   read-only

  1.0 MiB on disk  ·  65.0 MiB logical  ·  3 files
  0 B unchanged for 30+ days

  Cache                    On disk     Logical        30d+       Files
  Go        ━━━━━━━━━━     1.0 MiB    65.0 MiB         0 B           3
    ~/Library/Caches/go-build
    Hard links: 1.0 MiB counted here · aliases excluded: 1
  pip       ──────────         0 B         0 B         0 B           0
    ~/Library/Caches/pip
```

The bars compare each cache with the largest by allocated size. Narrow terminals hide the bars. Missing roots are omitted. A dash means the root couldn't be measured. A number next to a warning covers only the entries the scanner could measure.

- **On disk** sums allocated bytes for regular files. APFS clones, snapshots and links outside the scan can reduce the space a deletion would recover. Directory overhead is excluded.
- **Logical** sums file lengths. Sparse files can be much larger logically than on disk. Small files can take up an entire allocation block.
- **Files** counts regular file names. Both byte totals charge a hard-linked inode once, to the first cache containing it in [scan order](../main.blood). The progress counter incorporates those bytes when each cache finishes.
- **30d+** sums allocated bytes for files last modified at least 30 days ago. Reading a file doesn't generally change its modification time. An old file can still be in use.

Exit codes: `0` complete, `1` partial (skips or I/O errors), `2` invalid arguments, home or terminal, `130` interrupted scan. The scanner skips symlinks, other devices, special files, non-UTF-8 names and directories at depth 64. It opens directories one component at a time without following symlinks. Concurrent changes can still invalidate counts; never use this walk to authorize deletion.

The scanner uses Blood's `walk` package for batched macOS metadata reads (`getattrlistbulk`), with a directory cursor and relative `fstatat` fallback. For each root, up to four workers divide its immediate subdirectories. A flat cache is scanned on one thread. The interactive view uses Blood's `terminal` package. Both dependencies are pinned in `package.lock`.
