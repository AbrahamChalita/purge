# purge-mac

A Mac cleanup prototype written in [Blood 0.0.21](https://github.com/anomalyco/blood/tree/v0.0.21). Inspired by [Mole](https://github.com/tw93/Mole). Inspect storage, find possible leftovers and stage selected items for recovery. Use `./purge-mac` explicitly: macOS ships a separate `/usr/sbin/purge` command.

## Build from source

**Experimental · Apple Silicon macOS · source only.** There is no published release yet; the [installer and Homebrew formula](#install-from-a-release) are ready for the first one. Install Xcode Command Line Tools and [Blood](https://github.com/anomalyco/blood/blob/v0.0.21/README.md#get-started) first. The compiler targets Apple Silicon macOS 15+; Purge has only been exercised on a limited set of systems.

```sh
git clone https://github.com/AbrahamChalita/purge.git
cd purge
blood build purge.main -o ./purge-mac
./purge-mac --help
./purge-mac
```

Start with a read-only command such as `./purge-mac scan` or `./purge-mac orphans`. Back up important files before trying a move. Staging alone frees no space. See [recovery limits](#stage-a-developer-cache-and-undo-a-move).

### Install from a release

**Not available yet.** These commands work once the first release is published.

```sh
curl -fsSL https://github.com/AbrahamChalita/purge/releases/latest/download/install.sh | sh
```

The script installs to `~/.local/bin` for your user only. It never uses `sudo` or edits shell settings. Each release has its own copy, which accepts only the archive with the SHA-256 written inside it. `--dir DIR` picks another folder you own, `--archive FILE` installs offline, and an upgrade keeps the old binary as `purge-mac.previous`. `--uninstall` removes the command, but refuses while items are still staged. Recovery records and your protection list always stay.

Binaries are signed ad hoc, not notarized. macOS may block one that you download with a browser; the script and Homebrew are not affected. To check where a release was built, run `gh attestation verify FILE --repo AbrahamChalita/purge`.

## Start here

Run **`./purge-mac`** in a terminal to open the streamlined 5-item home menu (**Clean**, **Uninstall**, **Explore**, **Optimize**, **Status**) with a live disk usage bar, staged-recovery pill, truecolor light/dark adaptation (`TuiPalette` + `Event.Background`), mouse click and scroll support, and footer hotkeys (`C` Custom Clean, `R` Recovery with staged count, `P` Protect, `U` Update, `Q` Quit). Wide terminals (`≥ 112` columns) show a split Master–Detail live preview pane, and filters use fuzzy search with bold-cyan matched-character highlighting.

- **Clean (`1` / `Enter`)**: Zero-prompt **Quick Clean** for safe user-owned developer, app and browser caches (never touches `Desktop`/`Documents`/`Downloads` or asks for `sudo`). Shows a read-only uninstalled-app leftover pill (`o` to inspect or remove when leftovers exist), a critical-disk hint pointing to **Explore (`e`)** if the disk is still `≥ 90%` full (`< 30 GB` free), stages everything into `~/.purge-mac`, and finishes with a summary screen (`u` undo all, `t` Trash all, `x` delete permanently with explicit confirmation, `c` Custom Clean, `e` Explore, `b` kept items).
- **Custom Clean (`C`)**: Full-screen tabbed picker with parallelized scanning across `Dev`, `Apps` (including third-party system caches marked `password`), and `Browsers`, plus lazy-loaded `Projects` and `Installers`, with a live Master–Detail preview pane.
- **Uninstall (`2`)**: Fast batched app listing (`mdls` + in-process layout/ownership checks; `Leftovers` and `Services` including Background Task Management entries lazy-loaded on `Tab`). Offers graceful macOS Quit for running apps, a deep **`i`** inspector (APFS reclaimable bytes via `fgetattrlist`, entitlement-verified exclusive App Group Containers, `.pkg` `lsbom` receipt files, and BTM entries), and full Apple-anchored `codesign --verify --strict --deep` on selection. The review screen lets you press **`d`** to toggle eligible safe caches/logs and exclusive App Group Containers alongside the app bundle and removable launch jobs. After staging, a summary screen lets you press **`u`** to undo everything in one step, **`t`** to send to Trash, or **`x`** to delete permanently with explicit confirmation.
- **Explore (`3`)**: Interactive disk analyzer for any folder with **`v`** squarified treemap view (with clickable boxes), **`D`** duplicate finder with APFS copy-on-write clonefile deduplication (`cp -c -p`), fuzzy filtering, and mouse support.
- **Optimize (`4`)**: **Smart Auto-Optimize** runs 6 safe, password-free maintenance tasks automatically (including backup-verified SQLite compaction) and surfaces read-only health checks (including Touch ID sudo, Ollama models, forgotten mounted disk images, and elevated Spotlight/Gatekeeper CPU). Press **`a`** to run the 2 safe admin upkeep tasks (`dns` guarded for active VPNs, `fonts`) under a single `sudo` prompt, **`m`** for manual tools (including `snapshots` and `touchid`), **`o`** to remove Ollama models via official `ollama rm`, or **`s`** for lazy-loaded `Slim apps` (pre-filters non-fat Mach-O binaries in-process before calling `lipo`).
- **Status (`5`)**: Live read-only system dashboard with inline colored bars and mouse support.
- **Recovery (`R`)**: `Active` (`Enter` undo, `t` send to Trash, `x` delete permanently via parallel `O_NOFOLLOW` removal behind explicit confirmation) and `History`.
- **Protect (`P`) & Update (`U`)**: Native TUIs for the protection list (with bracketed paste) and verified GitHub Release self-updates.

Every tabbed picker uses proportional size bars (`Tab` / `←→` switches views, `Space` toggles items, `/` filters live with fuzzy highlights, `s` sorts by size or name, `b` shows items kept in place, mouse wheel scrolls, and `Enter` opens a one-screen review where a single `Enter` confirms or `Esc` cancels).

Explicit CLI commands with `--apply` (e.g. `./purge-mac remove bruno --apply`) still require typed confirmation, and administrator-owned items add `--admin`. Redirected output or a dumb terminal shows help by default. There is no unattended write mode.

`clean` shows allocated size and flags folders that are busy, empty, unreadable or protected. `remove` lists installed catalog apps plus eligible generic apps, with publisher and running checks. Both lists are preliminary: selecting an item starts the full checks. With redirected input or output, `clean` and `remove` only print the lists.

### macOS permissions

`./purge-mac access` checks access to the main folders as the current user. `access --trash` also checks Trash. Folder access is an estimate: individual files, protected app data and app management can have additional restrictions. A scan marks unreadable paths as partial (`access_denied` counts per cache in JSON). An incomplete app review blocks automatic removal. Purge checks directory write access before confirmation and reports permission failures at the move.

Run as yourself, never with `sudo`. Purge does not grant itself access or change privacy settings. Only the two [administrator actions](#administrator-actions) use `sudo`, and only when you allow them. macOS may prompt on first access. If appropriate, check **System Settings → Privacy & Security** for the app hosting your terminal. Review Files & Folders or App Management first. Full Disk Access is a broad grant and is optional. It does not override file ownership. Use the vendor uninstaller or Finder for administrator-owned apps. If a move reports an error, check both locations and `history` before retrying.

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

### Recovery and limitations

- The operation ID encodes Unix time in nanoseconds and the catalog key. Each private record contains the original parent and payload inode, file count, allocated bytes and a BLAKE3 fingerprint of sorted descendant names and metadata. It does not hash file contents or authenticate the journal against another process running as you.
- Purge pins directories without following links, rechecks the tree after confirmation, and uses macOS `renameatx_np` with exclusive, no-follow and beneath flags. It verifies the moved directory and rescans after the move. macOS offers no atomic compare-inode-and-rename here. Concurrent changes can still race checks; the process check is a snapshot.
- `history` shows the last recorded state. After an interruption or verification error inspect both displayed paths and run `undo ID` without `--apply`. The payload may already have moved. An incomplete receipt, changed payload or occupied destination blocks automated recovery. Keep both copies if a tool regenerated the cache. Do not delete the journal directory: it can hold your staged files.
- macOS can restrict `~/.Trash`. If access fails, the command stops. Check `history` and the printed paths; avoid retrying with elevated privileges. Move commands exit `0` for a successful preview or operation, `1` on refusal or failure and `2` for invalid usage.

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
| `openwith` | `lsregister -gc`. Drops entries for missing apps from the Open With menu. |
| `dns` | `sudo killall -HUP mDNSResponder` and `dscacheutil -flushcache`. Fixes sites that moved but still open at the old address. An [administrator action](#administrator-actions). |
| `dsstore` | `defaults write com.apple.desktopservices`. Stops `.DS_Store` files on network and USB drives. Run it again to return to the macOS default. |
| `fonts` | `sudo atsutil databases -remove`, then restarts the font server. An [administrator action](#administrator-actions). |
| `dock` | `killall Dock`. Restarts the Dock and clears its icon cache. |
| `finder` | `killall Finder`. Restarts Finder. |
| `menubar` | `killall SystemUIServer` and `killall ControlCenter`. Restarts menu bar extras. |
| `audio` | `sudo killall coreaudiod`. Restarts Core Audio. An [administrator action](#administrator-actions). |
| `bluetooth` | `sudo killall bluetoothd`. Restarts Bluetooth. An [administrator action](#administrator-actions). |
| `prefs` | `killall cfprefsd`. Refreshes the preferences daemon. |
| `spotlight` | `sudo mdutil -E /`. Rebuilds the Spotlight index. An [administrator action](#administrator-actions). |
| `simulators` | `xcrun simctl delete unavailable`. Removes unavailable Xcode simulators. |
| `docker` | `docker builder prune -f` and `docker image prune -f` (from `/opt/homebrew/bin/docker` or `/usr/local/bin/docker`). Never touches volumes. |
| `snapshots` | `sudo tmutil thinlocalsnapshots / 10000000000 4`. Thins up to 10 GB of local APFS snapshots. An [administrator action](#administrator-actions). |
| `touchid` | Copies `/etc/pam.d/sudo_local.template` to `/etc/pam.d/sudo_local` and enables `auth` so Touch ID works for `sudo` across macOS updates. An [administrator action](#administrator-actions). |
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

## Administrator actions

```sh
./purge-mac optimize dns --apply --admin             # Then type: run dns
./purge-mac remove "App Name" --apply --admin        # For apps that belong to the administrator
```

Only fixed, non-shell `sudo` actions can use administrator rights. Everything else runs as you.

- **Verified moves (`sudo /bin/mv -n -h`):** root-owned apps in `/Applications` (such as Mac App Store apps), system launch plists in `/Library/LaunchAgents` and `/Library/LaunchDaemons`, and eligible third-party folders in `/Library/Caches` and `/Library/Logs`, between their origin, recovery folder and Trash. Purge validates both paths against strict routes before building the command. **Not yet tried on a real App Store app:** the root-owned move, undo and Trash steps were only tested with a stand-in for `sudo` (user-owned Developer ID app moves have been verified live). Start with an app that is easy to download again.
- **System launch jobs (`sudo /bin/launchctl bootout` / `bootstrap`):** unloads or reloads validated system launch agents and daemons.
- **Fixed upkeep actions:** `dns` (`killall -HUP mDNSResponder`), `fonts` (`atsutil databases -remove`), `audio` (`killall coreaudiod`), `bluetooth` (`killall bluetoothd`), `spotlight` (`mdutil -E /`), `snapshots` (`tmutil thinlocalsnapshots / 10000000000 4`), and `touchid` (`cp -n` + `sed` on `/etc/pam.d/sudo_local`).

How it works:

- CLI commands need `--admin` as well as `--apply` and the typed confirmation. In the menu, such choices are marked (`password`).
- Apple's `sudo` asks for the password directly on your terminal. Purge never sees or stores it. Single actions use `-k` so `sudo` asks every time and remembers nothing; **Optimize's** admin batch authenticates once (`sudo -v`), runs each pre-validated job with `sudo -n`, and immediately clears credentials (`sudo -k`).
- Purge itself never runs as the administrator. It starts fixed commands directly, without a shell.
- Apps pass the same checks as any other: publisher signature, no running process, no blocking background items, a full file review and a recovery record. Every file inside must belong to `root`. Purge checks the result after the move.
- `undo` and `trash` for root-owned items ask for the password again. Finder also asks when you empty Trash.
- Cancel the password with Ctrl-D and nothing moves. `history` then shows "Nothing moved".
- While `sudo` waits, another program running as you could still change a folder. Purge detects that after the move, not before.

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

## Remove a verified app

```sh
./purge-mac remove bruno           # Preview only
./purge-mac remove bruno --apply   # Verify again, then ask for confirmation
./purge-mac remove "App Name"      # Preview a generic app by filename
./purge-mac remove org.example.app # Preview a generic app by bundle ID
./purge-mac clean                  # Inspect eligible data separately
```

`remove` covers **Zed, Bruno, Obsidian, Firefox, Notion, Notion Calendar, Warp, Claude, Darkline and ID4** from the pinned catalog, plus other Developer ID-signed and App Store apps in `/Applications` or `~/Applications` that pass the checks below. Catalog names, aliases and IDs resolve to their pinned catalog entry. Generic apps can be named by their on-disk filename (with or without `.app`, matched case-insensitively in both Applications folders) or by a unique third-party bundle ID. Ambiguous names, duplicate bundle IDs, unreadable app listings or `Info.plist` files, fixed catalog IDs in nonstandard apps, unsupported bundle IDs and unverified bundles fail closed. Fixed catalog bundle IDs stay on their pinned product and Team ID; they are never accepted by generic identity even if renamed or moved. Use quotes for names with spaces, e.g. `./purge-mac remove "Notion Calendar"`.

The picker lists catalog apps and eligible generic apps with their bundle ID and Team ID. It checks listing completeness, running processes, duplicate bundle IDs, missing or invalid IDs, catalog IDs in nonstandard locations and basic layout before offering an item. For generic apps the listed Team ID is only declared until the full review verifies the signature. Selecting an item starts the full review, including fingerprinting the full layout; blocked or complex apps are shown under **Kept in place** with a reason. With redirected input or output, `remove` only prints the lists. Interactive choices still require the full review, a fresh check and typed confirmation.

### Generic app eligibility

A generic app must have exactly one on-disk filename component ending in lowercase `.app` in `/Applications` or `~/Applications`, with a printable stem of at most 108 UTF-8 bytes. Generic keys encode only that fixed folder and filename: `gapp.<lowercase-hex-UTF-8-stem>` for `/Applications` and `glocal.<lowercase-hex-UTF-8-stem>` for `~/Applications`. Keys and restore paths never come from arbitrary CLI paths or receipts. Generic keys are used for confirmation and recovery; `clean` does not accept them.

The bundle must be self-contained:

- The bundle root contains only `Contents`. Direct `Contents` entries must be normal files or folders with printable names.
- `CFBundlePackageType` is `APPL`; `CFBundleIdentifier` is a valid non-Apple third-party ID that is not one of the fixed catalog IDs.
- `CFBundleExecutable` is a printable, non-blocked name. `Contents/MacOS` contains a regular executable file with that name, not a link.
- Nested helpers, XPC services, app extensions, plug-ins and frameworks are allowed: they are sealed inside the bundle, verified with it and move with it.
- Bundled `Contents/Library/LoginItems` helpers are allowed during uninstall (flagged with a `login item` badge and a System Settings reminder), while `LaunchAgents`, `LaunchDaemons`, `LaunchServices`, `PrivilegedHelperTools`, `SystemExtensions`, `.kext`, `.dext`, `.systemextension`, `.prefPane` and names containing `uninstall` remain rejected at every depth. `slim` still refuses `LoginItems` apps to preserve team-ID identity.
- Links must be relative and stay inside `Contents`. They are never followed.

Publisher identity is derived from the reviewed bundle, never accepted from the command line or a receipt. Purge requires one valid 10-character Team ID from `codesign -d --verbose=4` and verifies with `codesign --verify --strict --deep` using a Developer ID Application requirement anchored to Apple: matching bundle identifier, intermediate marker OID `1.2.840.113635.100.6.2.6`, leaf marker OID `1.2.840.113635.100.6.1.13`, and `subject.OU` equal to that Team ID. Catalog products instead pin both bundle ID and Team ID in [products.blood](products.blood). Apps from the Mac App Store are signed by Apple instead: they need a store receipt and the leaf marker OID `1.2.840.113635.100.6.1.9`, and the Team ID shown comes from the sealed signature. Generic reviews display the derived bundle ID and Team ID before confirmation and re-derive them on later checks.

The bundle and every entry must belong to you, or all of them to `root` for an [administrator-owned app](#administrator-actions). They must be on the same volume, be free of group/world write bits and privileged mode bits, and contain no hard-linked files. Global moves require a standard `/Users/<login>` home and the root-owned, admin-group `/Applications` directory on the same volume without world write permission. Local moves use your own `~/Applications` directory. Full review also blocks another installed copy, a running app or helper, related/indexed jobs and incomplete checks. A particular release may fail these checks; prefer the vendor uninstaller when available.

The bundle moves to `~/.purge-mac/ID/payload.app`; `trash` uses `~/.Trash/Purge-ID.app`. Do not launch either copy. Recovery verifies the private receipt, parent route, payload fingerprint and bundle identity before and after the move. Staging accepts only the derived original application path; recovery accepts only the private payload or Trash endpoint derived from the key and operation ID. Signature and layout are rechecked at the endpoint. In the interactive **Uninstall (`2`)** TUI, you can also unload and stage removable external launch jobs, inspect deep details with **`i`** (APFS reclaimable bytes, entitlement-verified exclusive App Group Containers, `.pkg` `lsbom` files, BTM entries), and press **`d`** on the review screen to include eligible safe caches/logs and exclusive `Group Containers` so a single **`u`** undo restores everything together. On CLI, generic removal moves only the bundle.

While a catalog app bundle is staged and no installed copy is detected, `clean cache.bruno` and `clean logs.bruno` can separately review the exact `~/Library/Caches/com.usebruno.app` and `~/Library/Logs/com.usebruno.app` directories. Substitute another catalog alias as needed. Only recognized URL cache files and flat `.log` / `.log.gz` layouts qualify. Each directory has its own confirmation and undo record. Restore these folders **before** restoring the app. An installed copy blocks operations on these folders. Profiles, settings, arbitrary Application Support files, credentials, shared locations and uncertain leftovers stay in place.

## Find possible leftovers automatically

```sh
./purge-mac orphans
./purge-mac orphans --json
```

This read-only scan needs no app name. It looks for bundle identifiers in ten `~/Library` locations: Application Support, Caches, Logs, Containers, WebKit, HTTPStorages, Cookies, Preferences, SyncedPreferences and Saved Application State. Purge also checks the mapped app and browser folders. It reads names and metadata, leaving profile and cookie contents alone.

- An unfamiliar ID needs matches in at least two separate Library directories. A mapped product can appear with just one match, including a profile. Keep profiles: they can contain personal data.
- Purge withholds IDs with evidence of an owner from top-level Applications folders, staged bundles, running apps, launch jobs, Spotlight or an installed command with a matching name. Commands are read by name from `~/.local/bin`, `~/bin`, `~/.cargo/bin`, `~/go/bin`, `/usr/local/bin` and `/opt/homebrew/bin`: a command can keep using data after its app is gone. It also excludes common helper, credential and shared identifiers. Name matching and stale index entries can hide genuine leftovers.
- Incomplete app or service inventory, or a Spotlight index that reports no apps at all, stops the scan. Unreadable data paths withhold affected IDs. Incomplete directory listings, links, failed Spotlight queries and discovery limits produce a partial result. Limits include 512 seed IDs, 512 bundle paths, 256 service plists and 64 Spotlight queries.
- A candidate may still belong to a shared tool, unindexed app, external installation or another version. Trash is excluded. Purge cannot prove that an app was uninstalled or that data is safe to remove.

Results are ordered by matched path count. Select a candidate in the `Leftovers` tab of **Uninstall (`2`)** for a fresh detailed review, or run `./purge-mac verify BUNDLE_ID`. `orphans` itself never moves anything. Exit codes: `0` no candidates, `1` partial, `2` invalid invocation or home, `3` candidates found with no reported gaps. Reports may reveal app usage; redact them before sharing.

### Stage a leftover cache or log folder

```sh
./purge-mac clean orphan.cache.org.example.App           # Preview only
./purge-mac clean orphan.logs.org.example.App --apply    # Check again, then ask for confirmation
```

The `Leftovers` tab in **Uninstall (`2`)** offers the same choice after the detailed review (and **Quick Clean** surfaces a read-only leftover pill with `o`), and JSON lists eligible keys as `clean_keys`. Only `~/Library/Caches/<ID>` and `~/Library/Logs/<ID>` have a key. Profiles, containers, cookies, web data, preferences and mapped vendor folders stay in place.

- The preview and the final check each repeat the whole ownership scan for that ID, then the uninstall review for copies, processes and services. Any owner, gap or weak match stops the move.
- The preview shows the folder's last change. Live ownership, process, and open-file checks prevent staging while an app is still installed or running (there is no 24-hour wait after uninstalling an app; project folders still keep their 24-hour guard).
- One nested app or installer, credential, browser store, office document, key file, repository, link, hard link or entry owned by someone else keeps the whole folder in place. These are name checks. They cannot recognize every personal file an app might put in a cache.
- A staged folder uses the same private receipt, `undo` and `trash` as other caches. `undo` does not require the app to be absent, so you can restore after reinstalling it, provided the original path is free. `trash` does not repeat the ownership check.

## Review an uninstall

```sh
./purge-mac doctor
./purge-mac verify chrome
./purge-mac verify org.mozilla.firefox --trash
./purge-mac verify "App Name"
./purge-mac uninstall chrome
```

`doctor` checks the user's `Library/LaunchAgents`, `/Library/LaunchAgents`, `/Library/LaunchDaemons`, current-session job labels, known Google updater paths, and unusual app locations referenced by jobs or running processes. A missing executable is a reason to investigate. The volume could be offline or an update could be in progress. An interpreter such as `osascript` may still exist even when its script is gone. System daemon load status, modern background registration history and embedded jobs are outside this check.

`verify APP` and `uninstall APP` accept a catalog or browser name, a third-party bundle ID such as `org.mozilla.firefox`, or the filename of an installed app in `/Applications` or `~/Applications`. For a name outside the catalog, Purge reads the declared ID and uses the name as a clue for extra data folders. Conflicting IDs block name resolution. This does not enable app moves. Use the bundle ID if the app is gone.

Discovery checks top-level apps in both Applications directories, plus candidates under `/Applications` or the current home from Spotlight, processes and service targets. `--trash` opts into checking app bundles in `~/.Trash`, which macOS may restrict. Trashed copies appear separately. The data review checks 24 bundle-ID locations or 27 locations with a known name. Label matches, shared updaters and data paths are clues about ownership. The read-only signature check verifies an Apple-anchored signature with the declared ID. Only `remove` also requires a Developer ID Application certificate and matching Team ID: pinned for catalog products and derived from the signed bundle for generic apps.

`uninstall APP` is a **guided manual review**. Purge prints the first scan, waits for you to use the vendor uninstaller or Finder, then scans again when you press Enter. Type `q` and Enter to leave. It reports new, persistent and no-longer-observed paths. These are observations by path; a changed file at the same path can appear as persistent. The comparison stays in memory. With redirected input or output it prints a preview only. Run `verify` again after a restart to check for recreated items.

These three commands use fixed macOS tools (`plutil`, `launchctl list`, `ps` with executable names only, `mdfind`, `codesign`) without a shell. They do not execute discovered helpers. Plist checks can read service arguments, but never print the argument list. Each tool invocation has a 3-second budget and a 2 MiB output limit. Unreadable data or timeouts can make results incomplete. Discovery is bounded to 256 service plists and 512 app candidates. Avoid sharing raw reports publicly: they can contain local paths and service labels.

Exit codes: `0` no findings in scope, `1` incomplete checks, `2` invalid invocation or home, `3` findings. A healthy service can be a finding. None of these codes authorizes deletion.

### Safety requirements for broader app support

Generic removal already accepts only the narrow plain-bundle path above. Before broadening app layouts, cleanup rules or automation, check the following:

1. **Confirm identity and scope.** Require a specific selected bundle and trusted publisher identity. Check other copies, running apps, helpers and shared dependencies. Prefer the [vendor's uninstaller](https://support.apple.com/en-us/102610). [Code validity](https://developer.apple.com/library/archive/technotes/tn2206/_index.html) alone cannot tell us who else uses a directory.
2. **Keep sensitive data.** Leave [shared containers](https://developer.apple.com/documentation/xcode/protecting-local-app-data-using-containers), credentials, user documents, cloud folders, system files and uncertain paths alone. [Browser profiles](https://support.google.com/chrome/answer/95319?hl=en) can hold history and bookmarks. Even a cache must have a known regeneration path. Age and disk size are informational.
3. **Preview exact changes.** Make every choice explicit. Require a fresh review after any change to the plan. Refuse partial checks, privileges, wildcards and arbitrary paths. Never reset the entire [background task registry](https://support.apple.com/guide/deployment/manage-login-items-background-tasks-mac-depdca572563/web).
4. **Revalidate at the move.** Follow Apple's [secure file operations guidance](https://developer.apple.com/library/archive/documentation/Security/Conceptual/SecureCodingGuide/Articles/RaceConditions.html). Pin parent directories with no-follow descriptors, check owner, volume, inode, type, link count and change metadata. Reject substitutions and unexpected descendants. A path check followed by a separate move still has a race window. Block the action if the selected object cannot be moved and verified safely.
5. **Make recovery practical.** Check for a [recent backup](https://support.apple.com/en-us/104984) before risking personal data. Use a recoverable same-volume move with no overwrite, a private operation log, and a tested restore path. Never empty Trash. Finder's [Put Back](https://support.apple.com/guide/mac-help/delete-files-and-folders-on-mac-mchlp1093/mac) is useful, but Trash can be emptied automatically. A move to Trash does not free the space immediately.
6. **Test failures before enabling writes.** Exercise replaced files, symlink swaps, external links, concurrent app launches, interrupted moves, full disks, failed restore and occupied restore destinations in disposable homes. Verify both source and destination, rerun the review, and report skipped, recreated and failed items separately.

## Check what's left after an uninstall

```sh
./purge-mac audit chrome
```

Replace `chrome` with `chromium`, `brave`, `edge`, `firefox`, `arc`, another catalog alias or a third-party bundle ID. The audit works even if the app bundle is gone. Run it before and after uninstalling to see which paths remain. Add `--json` to get matched paths, categories and the number of unchecked locations.

Mole [leaves browser profiles unselected even with `--with-data`](https://github.com/tw93/Mole/blob/96c16f36e2ac05e9db9dd36f2b20caf12889a14a/lib/uninstall/review.sh#L28-L81). Its [uninstall preview](https://github.com/tw93/Mole/blob/96c16f36e2ac05e9db9dd36f2b20caf12889a14a/README.md#uninstall) lets you press `D` to select them. This standalone audit gives you a second check after removal.

The [audit rules](audit.blood) cover profile roots, preferences, saved state, recent documents lists, web storage, cookies, containers, autosaves, crash reports, caches and logs. A check counts a path or a group of per-host preferences, regardless of how many files are inside. The audit reads metadata and lists the `ByHost` directory; it never opens profiles or reads file contents. Hardware identifiers are masked.

| Audit exit | Meaning |
| --- | --- |
| 0 | No matches in the checked locations |
| 1 | Incomplete, even if some paths matched. See `Unchecked` for reasons. |
| 2 | Invalid arguments or home directory |
| 3 | All checks completed and at least one path matched |

Matches can still be in use by an installed browser or another channel. These rules do not establish ownership. A clean report covers only the listed locations under the current home directory. It excludes Keychain, shared App Groups, custom profiles, system records, backups, other users and remote synced data. This is not a secure erase tool.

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
- **Files** counts regular file names. Both byte totals charge a hard-linked inode once, to the first cache containing it in [scan order](main.blood). The progress counter incorporates those bytes when each cache finishes.
- **30d+** sums allocated bytes for files last modified at least 30 days ago. Reading a file doesn't generally change its modification time. An old file can still be in use.

Exit codes: `0` complete, `1` partial (skips or I/O errors), `2` invalid arguments, home or terminal, `130` interrupted scan. The scanner skips symlinks, other devices, special files, non-UTF-8 names and directories at depth 64. It opens directories one component at a time without following symlinks. Concurrent changes can still invalidate counts; never use this walk to authorize deletion.

The scanner uses Blood's `walk` package for batched macOS metadata reads (`getattrlistbulk`), with a directory cursor and relative `fstatat` fallback. For each root, up to four workers divide its immediate subdirectories. A flat cache is scanned on one thread. The interactive view uses Blood's `terminal` package. Both dependencies are pinned in `package.lock`.

## How Purge compares with Mole

The comparison below uses [Mole's public README at `1ca807b`](https://github.com/tw93/Mole/blob/1ca807b364cc733ec9f5527fb0c0f36a58d024fc/README.md). The timed runs use the locally installed 1.78.0 binaries. The public snapshot can contain changes made after that release.

| Task | Purge | Mole |
| --- | --- | --- |
| Find large files | Explorer for any folder with clickable squarified treemap (`v`), duplicate finder + APFS clonefile dedup (`D`), fuzzy highlighting, Finder reveal, multiple selection, mouse support and JSON; 39 developer cache keys (25 scan roots) with age and sizes | Interactive disk explorer, arbitrary directories, large files and JSON |
| Clean up | Zero-prompt **Quick Clean** (with read-only leftover pill, critical-disk Explore hint `e`, `u` undo / `t` Trash / `x` delete summary and zero TCC prompts) plus parallelized **Custom Clean** with live Master–Detail preview across **39** developer targets (including AI/model & IDE caches, Go modules, Maven, pnpm store, simulators, Docker logs), ten kinds of rebuildable project folder, 14 browsers, installed app caches/logs, third-party system caches/logs, launch jobs, and leftover caches/logs. Lazy-loaded tabs and native Protect TUI | Broad cache, log, temporary file, app leftover, installer and project cleanup, with dry runs and protection lists |
| Recover | Private history and `undo` picker for verified staged or trashed items (including Quick Clean batches, services, Group Containers and slimmed apps) with companion restore ordering checks, plus optional `x` permanent deletion (parallel `O_NOFOLLOW` removal) behind explicit confirmation | Text and JSON history; uninstall and analyzer use Trash by default, while `clean`, `purge` and `installer` delete permanently |
| Uninstall | Fast `mdls`-batched app list with graceful Quit, lazy `Leftovers`/`Services` (+ BTM), deep in-TUI `i` inspector (APFS reclaimable bytes, exclusive Group Containers, `.pkg` `lsbom`, BTM), ten pinned products plus signed Developer ID & App Store apps (`--admin`), `LoginItems` support, removable launch jobs, `d` toggle for safe caches/logs and exclusive Group Containers, post-uninstall summary (`u` undo, `t` Trash, `x` delete), and guided manual removal | Remove installed apps and associated items, review data choices, check for leftovers after removal |
| Maintain the Mac | Status dashboard, read-only health & performance diagnostics (Touch ID sudo, Ollama models, mounted disk images, Spotlight/`syspolicyd` CPU), **17** upkeep tasks with **Smart Auto-Optimize** (6 auto including backup-verified SQLite compaction, 2 admin under one `sudo` prompt with VPN-safe & macOS 27-safe DNS flush, 9 manual including `snapshots`), interactive `ollama rm` (`o`), verified self-update TUI (`U`), recoverable universal binary slimming with Mach-O pre-filter (`s`), and launch job checks | System health dashboard, optimization, universal binary slimming, self-update and other maintenance commands |
| Terminal UI | Truecolor light/dark adaptation, subtle active-row tint, fuzzy matched-character highlights, mouse click/scroll + clickable treemap, split Master–Detail live preview pane (`≥ 112` cols), hairline dividers and keycap footers | Bubble Tea / shell interactive menus |

For a known cache, Purge adds a recovery path to try before giving up the old copy. For general cleaning or automated uninstall, Mole covers more tasks. No benchmark here measures whether either tool finds more real app leftovers or makes fewer ownership mistakes.

### Leftover discovery comparison

Run `python3 benchmarks/leftovers.py` with the built binary and Homebrew Mole, or specify `--libexec /path/to/mole/libexec`. Run `python3 benchmarks/orphans_accuracy.py --purge ./purge-mac` to measure automatic `orphans --json` precision, recall, `clean_keys` exact match and read-only invariance across synthetic positive and negative controls (installed, renamed, staged, launch agent, CLI tool, single-area weak evidence, credential keyword, symlink and `chmod 000` denied folders). The [harness](benchmarks/leftovers.py) compares `audit --json` against Mole's internal `find_app_files` in disposable homes. Each has 20 seeded data paths (including eight personal paths), eight unrelated or shared controls and one symlink. It checks the file contents and link targets before and after discovery. It invokes neither tool's removal commands. The benchmark uses Mole's internal shell API, which may change across releases.

| Synthetic app | Purge matches | Mole 1.78.0 matches |
| --- | ---: | ---: |
| Firefox | 20/20 | 19/20 |
| Zed | 20/20 | 19/20 |
| Starlight (unknown product) | 17/20 | 19/20 |

Results were identical with and without the synthetic bundle. Both found 57 of 60 unique paths. Mole received a display name and bundle ID; Purge received the ID alone and missed the three display-name folders for Starlight. Mole missed the WebKit Networking fixture in each case, listed two extra candidates per app (a shared group and a sibling preference), and surfaced the symlink. Purge marked the link unchecked and returned partial status. Reported candidates do not prove a file would be selected or deleted. These synthetic paths test the rules, not how frequently real apps use each location, or the safety of either uninstaller. [Raw results](benchmarks/leftovers-1.78.0.json).

### Reproduce the scan comparison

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

Raw samples: [parent scope](benchmarks/mole-1.78.0-parent.json) · [root scope](benchmarks/mole-1.78.0-root.json) · [benchmark script](benchmarks/compare.py).

## Development

Install [Blood](https://github.com/anomalyco/blood/blob/v0.0.21/README.md#get-started) and put `blood` on your `PATH`. The manifest pins the compiler because Blood is pre-alpha. The local toolchain and build cache are excluded from Git.

```sh
blood test --engine native
blood check
blood lint
blood build purge.main -o ./purge-mac
ci/smoke.sh ./purge-mac
ci/package.sh ./purge-mac dist        # Release files, in an ignored folder
ci/install-test.sh dist               # Test the installer offline
```

[CI](.github/workflows/ci.yml) runs the same steps on macOS 15 and 26 (Apple Silicon) with the Blood archive pinned by SHA-256. It also fails on lint advisories in Purge's own code. The [smoke test](ci/smoke.sh) runs read-only commands in a disposable home and checks that nothing there changed. When you change the version, edit both `package.blood` and `VERSION` in `main.blood`; a test compares them, and a release tag must be `v` plus that version.

To release, push a tag such as `v0.1.0`. When every check passes on both systems, CI drafts a GitHub release with the tested macOS 15 binary, `install.sh`, the Homebrew formula, checksums and build attestations. Review and publish the draft by hand, then copy `purge-mac.rb` into the `Formula` folder of a tap.

Run these commands sequentially; concurrent compiler jobs can supersede one another. Follow the [official Blood agent guide](https://github.com/anomalyco/blood/blob/v0.0.21/skills/blood/SKILL.md): iterate with `blood test`, then run check, lint and build. Scanner and recovery tests create isolated temporary directories. Audit tests use Blood's in-memory filesystem.

## License

Purge is available under the [MIT License](LICENSE). See [third-party notices](THIRD-PARTY-NOTICES.md) for Blood, upstream licenses and the optional Mole comparisons.
