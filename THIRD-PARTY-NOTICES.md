# Third-party notices

Purge's original code, documentation and benchmark harnesses are distributed
under the [MIT License](LICENSE). Third-party works retain their own terms.

## Blood

Purge builds with [Anomaly's Blood v0.0.21](https://github.com/anomalyco/blood/tree/37743b769c9addf5c6ed0357caede6d6e8979992).
The standard library and packages `walk`, `terminal`, `ansi` and `ui.tokens`
come from that project. See [package.lock](package.lock) for the resolved revisions.

The following files are preserved from the pinned toolchain. The upstream
notice lists components across Blood, including some outside Purge's build.

- [Blood MIT license, Copyright (c) 2026 Anomaly](licenses/blood/LICENSE)
- [Upstream attributions and license texts](licenses/blood/THIRD-PARTY-NOTICES.md)
- [Unicode License V3](licenses/blood/UNICODE-LICENSE.txt)

Include Purge's `LICENSE`, this notice and the complete `licenses/` directory
in binary distributions. Recheck the notices whenever the toolchain or
dependency versions change.

## Mole

[Mole](https://github.com/tw93/Mole) by tw93 and contributors inspired the
project and supplied reference workloads for the comparisons in the README.
Mole is distributed under the [GNU General Public License v3](https://github.com/tw93/Mole/blob/1ca807b364cc733ec9f5527fb0c0f36a58d024fc/LICENSE).
The optional benchmarks invoke a separately installed Mole CLI, analyzer or
shell discovery function. This repository includes no Mole distribution and
Purge runs independently of Mole.
