# COMBAT130 technical plan

## Product architecture

COMBAT130 will be a layered Windows desktop application. The Python engine will perform local file analysis and expose typed results; a PySide6 UI will call it through a scan manager on worker threads. SQLite will hold scan history and quarantine metadata. A separate vault service will encrypt or otherwise strongly isolate quarantined content, validate paths, and verify integrity before restoration. Optional Windows integrations (filesystem notifications, process telemetry, installer elevation) will be isolated behind narrow interfaces and documented separately.

Planned layers:

1. `core`: safe file traversal, hashes, parsers, signature lookup, heuristics, classification.
2. `database`: versioned local SQLite schema and migrations.
3. `vault`: quarantine, integrity metadata, restore/delete operations.
4. `protection`: optional user-mode filesystem monitoring; no kernel driver in the initial product.
5. `updates`: authenticated metadata, pinned signing trust, staged downloads, verification, rollback-safe installation.
6. `gui`: PySide6 user interface, with truthful status and accessible workflows.
7. `packaging`: frozen application and Inno Setup installer, built and tested on Windows CI.

## Technology choices

- Python 3.11+ for the engine and application logic; pinned dependencies and reproducible build inputs.
- PySide6 Essentials (Qt for Python Widgets/Core) for the desktop interface, packaged for Windows. PySide6 uses LGPL/GPL licensing options; a distribution review and third-party notices are required before distributing a frozen build.
- Standard library `hashlib`, `sqlite3`, and `os.walk` for the first scanner milestone.
- `pefile` may be evaluated for fuller PE parsing after license and supply-chain review; never load/execute samples.
- Inno Setup for a conventional Windows installer, with per-machine installation only where required.
- GitHub Actions Windows runners for tests, packaging, checksums, and release drafts.
- Authenticode signing through protected CI secrets/certificate service when available; unsigned builds labelled explicitly.

## Windows compatibility

Target x64 Windows 11. Support Windows 10 only on versions still receiving Microsoft security updates at each release date; state tested versions in release notes. PySide6 and the frozen runtime must be validated on clean Windows VMs. Filesystem permissions, reparse points, long paths, Defender interaction, and installer elevation require Windows-specific tests. No product feature should disable or weaken Microsoft Defender.

## Development environment

Use Python 3.11+, Git, and a virtual environment. Install development dependencies from a pinned development requirements file once the GUI/build stack is introduced. Develop on Windows for native integration and run CI on Windows. Use isolated Windows VMs for installer and EICAR tests. Keep secrets and signing material out of the repository.

## Repository structure

```text
combat130/                 Python package
  core/                    scanner, signatures, heuristics
  database/                persistence and migrations
  vault/                   quarantine operations
  protection/              monitoring integrations
  updates/                 metadata and update verification
  gui/                     PySide6 interface
tests/                     unit and integration tests
docs/                      architecture, security, guides
installer/                 Inno Setup recipe
.github/workflows/         tests and release build
```

## Packaging and installation

Freeze the application into a self-contained x64 Windows distribution using PyInstaller after the UI is established. Build the Inno Setup installer on a Windows runner. Include Start Menu shortcuts, optional desktop shortcut, per-user data under `%LOCALAPPDATA%`, upgrade-safe settings, and a tested uninstaller. Do not request administrator rights for scanning ordinary user-readable files. Test installation, upgrade, and removal in clean VMs.

## Update architecture

Application release metadata will be fetched only over HTTPS from the configured official GitHub release endpoint. Signed canonical metadata will bind version, platform, artifact URL, and SHA-256. The client must verify a pinned public key before trusting metadata, then independently verify the artifact hash before launching a separately staged installer. Never treat a hash delivered by the same unverified source as authentication. Updates will require explicit user action initially; failed update leaves the current installation intact. Document key rotation and offline recovery before enabling updates.

## Security design

Least privilege, no sample execution, bounded reads for parsers, safe path normalization, symlink/reparse-point avoidance, access-denied reporting, redacted logs, explicit user consent before quarantine/restore/delete, and cryptographic integrity checks. Detection results include rule identifiers and reasons. Empty signatures mean no known-hash coverage. Heuristics are signals, not proof of maliciousness. Do not interfere with other security products.

## Initial limitations

Milestone 0.1 has no GUI, production signatures, real-time protection, quarantine, online updates, installer, or malware efficacy measurement. Its PE checks are intentionally basic. Do not use it as sole protection for a computer.
