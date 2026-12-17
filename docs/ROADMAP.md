# Development roadmap

| Milestone | Scope | Acceptance evidence |
|---|---|---|
| 0.1 Scanner foundation | Streaming SHA-256, local exact-match DB, initial explainable PE checks, safe traversal/cancel | Unit tests pass; limitations documented |
| 0.2 Persistence | SQLite schema, scan history, configuration and exclusions | Migration and database integrity tests |
| 0.3 Vault | Isolated quarantine, integrity validation, restore/delete confirmation | Synthetic-file round-trip and path abuse tests |
| 0.4 Desktop app | PySide6 dashboard, quick/custom scans, history, settings | Packaged UI smoke tests on Windows |
| 0.5 Monitoring | User-mode file monitoring with exclusions and resource limits | Windows VM tests and measured resource use |
| 0.6 Packaging foundation | Frozen build and Inno Setup alpha recipe; online updater remains out of scope | Clean install/upgrade/uninstall, tamper checks, and dependency license review |
| 0.8 Public beta | Documentation, GitHub templates, CI and release artifacts | Reproducible beta release with checksum and known issues |
| 1.0 Stable consideration | Independent security review, false-positive and compatibility evaluation | Acceptance criteria supported by recorded test evidence |

An installer release is created as a draft prerelease by CI. A maintainer must review the dependency licensing, inspect the Windows build, and explicitly publish it. No online application updater is implemented; GitHub releases must be checked manually.

Complexity is high: a trustworthy scanner is only one component; reliable quarantine, monitoring, Windows packaging, update trust, and broad compatibility each require dedicated implementation and VM validation. Detection efficacy and false-positive rates cannot be estimated until a representative, legally usable test corpus and methodology exist.
