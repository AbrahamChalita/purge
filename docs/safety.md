# Safety, permissions & app removal

Security boundaries, recovery guarantees, administrator actions, app verification rules, and leftover detection heuristics for `purge-mac`.

Back to [README](../README.md) · See also [Commands & targets](commands.md).

## Contents

- [macOS permissions](#macos-permissions)
- [Recovery and limitations](#recovery-and-limitations)
- [Administrator actions](#administrator-actions)
- [Remove a verified app](#remove-a-verified-app)
- [Generic app eligibility](#generic-app-eligibility)
- [Find possible leftovers automatically](#find-possible-leftovers-automatically)
- [Review an uninstall](#review-an-uninstall)
- [Safety requirements for broader app support](#safety-requirements-for-broader-app-support)
- [Check what's left after an uninstall](#check-whats-left-after-an-uninstall)

## macOS permissions

`./purge-mac access` checks access to the main folders as the current user. `access --trash` also checks Trash. Folder access is an estimate: individual files, protected app data and app management can have additional restrictions. A scan marks unreadable paths as partial (`access_denied` counts per cache in JSON). An incomplete app review blocks automatic removal. Purge checks directory write access before confirmation and reports permission failures at the move.

Run as yourself, never with `sudo`. Purge does not grant itself access or change privacy settings. Only the fixed [administrator actions](#administrator-actions) use `sudo`, and only when you allow them. macOS may prompt on first access. If appropriate, check **System Settings → Privacy & Security** for the app hosting your terminal. Review Files & Folders or App Management first. Full Disk Access is a broad grant and is optional. It does not override file ownership. Use the vendor uninstaller or Finder for administrator-owned apps. If a move reports an error, check both locations and `history` before retrying.

## Recovery and limitations

- The operation ID encodes Unix time in nanoseconds and the catalog key. Each private record contains the original parent and payload inode, file count, allocated bytes and a BLAKE3 fingerprint of sorted descendant names and metadata. It does not hash file contents or authenticate the journal against another process running as you.
- Purge pins directories without following links, rechecks the tree after confirmation, and uses macOS `renameatx_np` with exclusive, no-follow and beneath flags. It verifies the moved directory and rescans after the move. macOS offers no atomic compare-inode-and-rename here. Concurrent changes can still race checks; the process check is a snapshot.
- `history` shows the last recorded state. After an interruption or verification error inspect both displayed paths and run `undo ID` without `--apply`. The payload may already have moved. An incomplete receipt, changed payload or occupied destination blocks automated recovery. Keep both copies if a tool regenerated the cache. Do not delete the journal directory: it can hold your staged files.
- macOS can restrict `~/.Trash`. If access fails, the command stops. Check `history` and the printed paths; avoid retrying with elevated privileges. Move commands exit `0` for a successful preview or operation, `1` on refusal or failure and `2` for invalid usage.
- See [Stage a developer cache and undo a move](commands.md#stage-a-developer-cache-and-undo-a-move) for the staging/Trash/undo workflow.

## Administrator actions

```sh
./purge-mac optimize dns --apply --admin             # Then type: run dns
./purge-mac remove "App Name" --apply --admin        # For apps that belong to the administrator
```

Only fixed, non-shell `sudo` actions can use administrator rights. Everything else runs as you.

- **Verified moves (`sudo /bin/mv -n -h`):** root-owned apps in `/Applications` (such as Mac App Store apps), system launch plists in `/Library/LaunchAgents` and `/Library/LaunchDaemons`, and eligible third-party folders in `/Library/Caches` and `/Library/Logs`, between their origin, recovery folder and Trash. Purge validates both paths against strict routes before building the command. Both user-owned Developer ID app moves (`Dia.app`) and root-owned Mac App Store app moves & restores (`Affinity.app`, 7,233 files, 1.6 GiB) have been verified live.
- **System launch jobs (`sudo /bin/launchctl bootout` / `bootstrap`):** unloads or reloads validated system launch agents and daemons.
- **Fixed upkeep actions:** `dns` (`killall -HUP mDNSResponder`, with a macOS 27-safe `_mdnsresponder` fallback after validating the SIP-protected plist label), `fonts` (`atsutil databases -remove`), `audio` (`killall coreaudiod`), `bluetooth` (`killall bluetoothd`), `spotlight` (`mdutil -E /`), `snapshots` (`tmutil thinlocalsnapshots / 10000000000 4`), and `touchid` (`cp -n` + `sed` on `/etc/pam.d/sudo_local`).

How it works:

- CLI commands need `--admin` as well as `--apply` and the typed confirmation. In the menu, such choices are marked (`password`).
- Apple's `sudo` asks for the password directly on your terminal. Purge never sees or stores it. Single actions use `-k` so `sudo` asks every time and remembers nothing; **Optimize's** admin batch authenticates once (`sudo -v`), runs each pre-validated job with `sudo -n`, and immediately clears credentials (`sudo -k`).
- Purge itself never runs as the administrator. It starts fixed commands directly, without a shell.
- Apps pass the same checks as any other: publisher signature, no running process, no blocking background items, a full file review and a recovery record. Every file inside must belong to `root`. Purge checks the result after the move.
- `undo` and `trash` for root-owned items ask for the password again. Finder also asks when you empty Trash.
- Cancel the password with Ctrl-D and nothing moves. `history` then shows "Nothing moved".
- While `sudo` waits, another program running as you could still change a folder. Purge detects that after the move, not before.

## Remove a verified app

For direct removal, use [Uninstall in the menu](commands.md#uninstall-apps-from-the-menu): **`2` → highlight → Enter to review → Enter to move to Trash**. Only the reviewed items go to Trash. The **`remove` command below still stages** instead.

```sh
./purge-mac remove bruno           # Preview only
./purge-mac remove bruno --apply   # Verify again, then ask for confirmation
./purge-mac remove "App Name"      # Preview a generic app by filename
./purge-mac remove org.example.app # Preview a generic app by bundle ID
./purge-mac clean                  # Inspect eligible data separately
```

`remove` covers **Zed, Bruno, Obsidian, Firefox, Notion, Notion Calendar, Warp, Claude, Darkline and ID4** from the pinned catalog, plus other Developer ID-signed and App Store apps in `/Applications` or `~/Applications` that pass the checks below. Catalog names, aliases and IDs resolve to their pinned catalog entry. Generic apps can be named by their on-disk filename (with or without `.app`, matched case-insensitively in both Applications folders) or by a unique third-party bundle ID. Ambiguous names, duplicate bundle IDs, unreadable app listings or `Info.plist` files, fixed catalog IDs in nonstandard apps, unsupported bundle IDs and unverified bundles fail closed. Fixed catalog bundle IDs stay on their pinned product and Team ID; they are never accepted by generic identity even if renamed or moved. Use quotes for names with spaces, e.g. `./purge-mac remove "Notion Calendar"`.

The picker lists catalog apps and eligible generic apps with their bundle ID and Team ID. It checks listing completeness, running processes, duplicate bundle IDs, missing or invalid IDs, catalog IDs in nonstandard locations and basic layout before offering an item. For generic apps the listed Team ID is only declared until the full review verifies the signature. Selecting an item starts the full review, including fingerprinting the full layout; blocked or complex apps are shown under **Kept in place** with a reason. With redirected input or output, `remove` only prints the lists. Interactive choices still require the full review, a fresh check and typed confirmation.

## Generic app eligibility

A generic app must have exactly one on-disk filename component ending in lowercase `.app` in `/Applications` or `~/Applications`, with a printable stem of at most 108 UTF-8 bytes. Generic keys encode only that fixed folder and filename: `gapp.<lowercase-hex-UTF-8-stem>` for `/Applications` and `glocal.<lowercase-hex-UTF-8-stem>` for `~/Applications`. Keys and restore paths never come from arbitrary CLI paths or receipts. Generic keys are used for confirmation and recovery; `clean` does not accept them.

The bundle must be self-contained:

- The bundle root contains only `Contents`. Direct `Contents` entries must be normal files or folders with printable names.
- `CFBundlePackageType` is `APPL`; `CFBundleIdentifier` is a valid non-Apple third-party ID that is not one of the fixed catalog IDs.
- `CFBundleExecutable` is a printable, non-blocked name. `Contents/MacOS` contains a regular executable file with that name, not a link.
- Nested helpers, XPC services, app extensions, plug-ins and frameworks are allowed: they are sealed inside the bundle, verified with it and move with it.
- Bundled `Contents/Library/LoginItems` helpers are allowed during uninstall (flagged with a `login item` badge and a System Settings reminder), while `LaunchAgents`, `LaunchDaemons`, `LaunchServices`, `PrivilegedHelperTools`, `SystemExtensions`, `.kext`, `.dext`, `.systemextension`, `.prefPane` and names containing `uninstall` remain rejected at every depth. `slim` still refuses `LoginItems` apps to preserve team-ID identity.
- Links must be relative and stay inside `Contents`. They are never followed.

Publisher identity is derived from the reviewed bundle, never accepted from the command line or a receipt. Purge requires one valid 10-character Team ID from `codesign -d --verbose=4` and verifies with `codesign --verify --strict --deep` using a Developer ID Application requirement anchored to Apple: matching bundle identifier, intermediate marker OID `1.2.840.113635.100.6.2.6`, leaf marker OID `1.2.840.113635.100.6.1.13`, and `subject.OU` equal to that Team ID. Catalog products instead pin both bundle ID and Team ID in [products.blood](../products.blood). Apps from the Mac App Store are signed by Apple instead: they need a store receipt and the leaf marker OID `1.2.840.113635.100.6.1.9`, and the Team ID shown comes from the sealed signature. Generic reviews display the derived bundle ID and Team ID before confirmation and re-derive them on later checks.

The bundle and every entry must belong to you, or all of them to `root` for an [administrator-owned app](#administrator-actions). They must be on the same volume, be free of group/world write bits and privileged mode bits, and contain no hard-linked files. Global moves require a standard `/Users/<login>` home and the root-owned, admin-group `/Applications` directory on the same volume without world write permission. Local moves use your own `~/Applications` directory. Full review also blocks another installed copy, a running app or helper, related/indexed jobs and incomplete checks. A particular release may fail these checks; prefer the vendor uninstaller when available.

Staging moves the bundle out of Applications to `~/.purge-mac/ID/payload.app`. **Menu Uninstall** automatically continues to `~/.Trash/Purge-ID.app` using only the new record IDs. It never finishes older staged work. Do not launch either copy. Recovery verifies the private receipt, parent route, payload fingerprint and bundle identity. Only the derived original, private payload and Trash paths qualify. Signature and layout are rechecked at the endpoint.

In the app picker, **`i`** inspects APFS reclaimable bytes, exclusive App Group Containers, package receipts and background items. The review lists any eligible launch jobs that would be unloaded and removed. **`d`** opts into extra paths such as eligible caches, logs and exclusive Group Containers. Check the list: these can contain personal data. No extra paths discovered after confirmation are added.

The batch stops at the first move failure. Earlier items may already be in Trash; a failed transfer may leave a payload in private recovery. Inspect the result and **`R`** (Recovery) before retrying. **`u`** attempts to restore only this uninstall's records in reverse order. Undo requires intact payloads and vacant original paths. Purge never empties Trash or falls back to permanent deletion.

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

## Safety requirements for broader app support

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

The [audit rules](../audit.blood) cover profile roots, preferences, saved state, recent documents lists, web storage, cookies, containers, autosaves, crash reports, caches and logs. A check counts a path or a group of per-host preferences, regardless of how many files are inside. The audit reads metadata and lists the `ByHost` directory; it never opens profiles or reads file contents. Hardware identifiers are masked.

| Audit exit | Meaning |
| --- | --- |
| 0 | No matches in the checked locations |
| 1 | Incomplete, even if some paths matched. See `Unchecked` for reasons. |
| 2 | Invalid arguments or home directory |
| 3 | All checks completed and at least one path matched |

Matches can still be in use by an installed browser or another channel. These rules do not establish ownership. A clean report covers only the listed locations under the current home directory. It excludes Keychain, shared App Groups, custom profiles, system records, backups, other users and remote synced data. This is not a secure erase tool.
