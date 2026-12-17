# COMBAT130

**Detect. Defend. Dominate.**

COMBAT130 is an independent, open-source Windows security project. Its first development milestone is a local file scanner with SHA-256 signature matching and explainable PE heuristics. It is early software, not a replacement for Microsoft Defender or other endpoint protection. It does not claim comprehensive malware detection.

## Current status

Milestone 0.1 alpha: desktop scanning, CSV findings export, local scan history, operator-supplied SHA-256 signatures, basic explainable PE checks, and explicit quarantine/restore/delete operations are implemented. No signatures are bundled; users must load their own hash list. The heuristic rules are deliberately narrow and can produce false positives. There is no real-time protection, secure online updater, or Authenticode signing. A Windows setup executable is available as an unsigned prerelease. See the full [alpha feature status](docs/STATUS.md) and [security limitations](docs/SECURITY.md).

## Download and install (Windows)

Download `COMBAT130-Setup-x64.exe` from [GitHub Releases](https://github.com/yashrajds/combat130/releases), verify its SHA-256 against the adjacent checksum file, then run the installer. It installs for the current user without requiring Python. The alpha installer is unsigned and may display a Windows SmartScreen warning.

## Requirements and setup (developers)

Python 3.11 or later.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m unittest discover -s tests -v
python -m combat130
```

Developers can use the scanner CLI with `python -m combat130.cli PATH` or launch the desktop interface. Do not rely on this alpha for endpoint protection.

To use operator-managed SHA-256 signatures in the CLI, create a UTF-8 file with one hash per line, optionally followed by a comma and label, then run `python -m combat130.cli --signatures signatures.txt PATH`. Treat all supplied signatures as untrusted input until verified.

## Architecture and roadmap

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/ROADMAP.md](docs/ROADMAP.md), [docs/USER_GUIDE.md](docs/USER_GUIDE.md), [docs/STATUS.md](docs/STATUS.md), and [docs/SECURITY.md](docs/SECURITY.md).

## License

Apache-2.0. See [LICENSE](LICENSE).
