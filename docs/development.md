# Development & releasing

Back to [README](../README.md).

## Building & testing locally

Install [Blood](https://github.com/anomalyco/blood/blob/v0.0.21/README.md#get-started) and put `blood` on your `PATH`. The manifest pins the compiler (`0.0.21`) because Blood is pre-alpha. The local toolchain and build cache are excluded from Git.

```sh
blood test --engine native
blood check --all-errors
blood lint --no-color
blood build purge.main -o ./purge-mac
ci/smoke.sh ./purge-mac
ci/package.sh ./purge-mac dist        # Release files, in an ignored folder
ci/install-test.sh dist               # Test the installer offline
```

Run compiler commands sequentially in one checkout; concurrent compiler jobs can supersede one another. Follow the [official Blood agent guide](https://github.com/anomalyco/blood/blob/v0.0.21/skills/blood/SKILL.md): iterate with `blood test`, then run check, lint and build. Scanner and recovery tests create isolated temporary directories. Audit tests use Blood's in-memory filesystem.

## CI & releases

[CI](../.github/workflows/ci.yml) runs the same checks on macOS 15 and 26 (Apple Silicon) with the Blood archive pinned by SHA-256. It also fails on lint advisories in Purge's own code. The [smoke test](../ci/smoke.sh) runs read-only commands in a disposable home and checks that nothing there changed. When you change the version, edit both `package.blood` and `VERSION` in `main.blood`; a test compares them, and a release tag must be `v` plus that version.

To release, push a tag such as `v0.1.0`. When every check passes on both systems, CI drafts a GitHub release with the tested macOS 15 binary, `install.sh`, the Homebrew formula, checksums and build attestations. Review and publish the draft by hand, then copy `purge-mac.rb` into the `Formula` folder of a tap.

## License

Purge is available under the [MIT License](../LICENSE). See [third-party notices](../THIRD-PARTY-NOTICES.md) for Blood, upstream licenses and the optional Mole comparisons.
