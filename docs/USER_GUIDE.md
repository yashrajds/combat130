# User guide (alpha)

## Start from source

Install 64-bit Python 3.11 or later, open PowerShell in the project folder, create a virtual environment, install dependencies, and launch:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m combat130
```

This development workflow is not the intended end-user installer experience. Do not install this alpha on a system where you need dependable endpoint protection.

## Scan

Use Quick Scan to scan Downloads (or your home folder if Downloads is absent), Full Scan to attempt the Windows system drive, or Choose Folder for a custom scan. Cancellation is available. Some protected paths will be inaccessible and appear as errors.

The desktop application currently loads no signature database. Its findings come only from a narrow PE structural check and are not a malware verdict. The CLI supports an operator-managed local hash list; see the README.

## Quarantine

Select a finding and choose Quarantine Selected. Review the path carefully and confirm. Stored files are moved into `%LOCALAPPDATA%\COMBAT130\Vault` on Windows. The vault is not encrypted or protected from local administrators. Restore and permanent deletion are currently available through the Python API; inspect `Quarantine` in `combat130/vault/quarantine.py` before use.

## Reports and history

The application stores actual scan summaries in `%LOCALAPPDATA%\COMBAT130\history.sqlite3`. Export the displayed scan results to CSV from the interface. History is not yet browsable in the UI. Do not share exports without reviewing paths for personal information.
