# COMBAT130

**Detect. Defend. Dominate.**

COMBAT130 is an independent, open-source Windows security project. Its first development milestone is a local file scanner with SHA-256 signature matching and explainable PE heuristics. It is early software, not a replacement for Microsoft Defender or other endpoint protection. It does not claim comprehensive malware detection.

## Current status

Milestone 0.1 alpha: desktop scanning, CSV findings export, local scan history, operator-supplied SHA-256 signatures, basic explainable PE checks, and explicit quarantine/restore/delete operations are implemented. No signatures are bundled; users must load their own hash list. The heuristic rules are deliberately narrow and can produce false positives. There is no real-time protection, secure online updater, or Authenticode signing. See the full [alpha feature status](docs/STATUS.md) and [security limitations](docs/SECURITY.md).

## Requirements and setup

Python 3.11 or later. A packaged Windows installer is not available yet.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m unittest discover -s tests -v
python -m combat130
```

Source users can use the scanner CLI with `python -m combat130.cli PATH` or launch the desktop interface. This alpha still requires Python and dependencies; ordinary users should wait for a reviewed, signed installer.

To use operator-managed SHA-256 signatures in the CLI, create a UTF-8 file with one hash per line, optionally followed by a comma and label, then run `python -m combat130.cli --signatures signatures.txt PATH`. Treat all supplied signatures as untrusted input until verified.

## Architecture and roadmap

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/ROADMAP.md](docs/ROADMAP.md), [docs/USER_GUIDE.md](docs/USER_GUIDE.md), [docs/STATUS.md](docs/STATUS.md), and [docs/SECURITY.md](docs/SECURITY.md).

## License

Apache-2.0. See [LICENSE](LICENSE).
