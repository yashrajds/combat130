# Alpha feature status

| Capability | Status in 0.1 alpha |
|---|---|
| File, folder, home-folder, and system-drive scans | Implemented; system scan reports access errors and can take a long time |
| SHA-256 signatures | Implemented in CLI and GUI with a user-loaded local list; no signatures are bundled |
| Explainable heuristics | One narrow malformed PE structural check; not a general malware classifier |
| Cancellation | Implemented between files; an individual file must finish hashing first |
| Exclusions / scheduled scans / removable-drive detection | Not implemented as automatic workflows; choose a path manually |
| Scan history and CSV findings export | Implemented; local database and current-scan CSV; history view is summary-only |
| Quarantine / restore / permanent delete | Implemented with confirmation and digest checks; local-user vault is not encrypted or protected from that same account |
| EICAR | Not bundled or automatically detected; use a harmless synthetic signature fixture for automated tests. EICAR validation requires an isolated Windows VM and a deliberately loaded matching hash signature |
| Real-time or process monitoring | Not implemented |
| Authenticated threat database or application updater | Not implemented; signatures must be loaded manually and trusted by the user |
| Windows installer | Unsigned GUI setup built locally; installed, launched, and uninstalled on the development host; clean-VM validation remains |
| Code signing | Not configured; any generated artifact is unsigned |
| Windows 10 / Windows 11 validation | Not yet performed on clean versioned VMs |
| Stable release readiness | Not met |

The first public contribution should be treated as a source-code alpha. It is not a general-purpose antivirus product and must not be used as a sole protection layer.
