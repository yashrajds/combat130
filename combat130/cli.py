"""Command-line access for development and advanced users."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
from .core.scanner import Scanner
from .core.signatures import SignatureDatabase
from .database.history import ScanHistory

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="combat130", description="Local COMBAT130 file scanner")
    parser.add_argument("paths", nargs="+", help="Files or directories to scan")
    parser.add_argument("--signatures", type=Path, help="Operator-managed SHA-256 list")
    parser.add_argument("--json", action="store_true", help="Print machine-readable findings")
    args = parser.parse_args(argv)
    try:
        signatures = SignatureDatabase.from_file(args.signatures) if args.signatures else SignatureDatabase()
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    summary = Scanner(signatures).scan(args.paths)
    try:
        scan_id = ScanHistory().add_scan(args.paths, summary)
    except OSError as exc:
        print(f"warning: scan history could not be saved: {exc}", file=sys.stderr)
        scan_id = None
    records = [{"path": r.path, "status": r.status, "sha256": r.sha256,
                "name": r.signature_name, "classification": r.classification,
                "findings": [f.__dict__ for f in r.findings], "error": r.error}
               for r in summary.detections + summary.errors]
    if args.json:
        print(json.dumps({"scanned": summary.scanned, "scan_id": scan_id,
                          "cancelled": summary.cancelled, "results": records}, indent=2))
    else:
        for record in records:
            label = record["name"] or ", ".join(f["rule_id"] for f in record["findings"]) or record["status"]
            print(f"{record['status']}: {record['path']} ({label})")
        print(f"Scanned {summary.scanned} file(s); {len(summary.detections)} finding(s); {len(summary.errors)} error(s).")
        if not args.signatures:
            print("No signature list loaded. Exact-hash coverage is empty.")
    return 1 if summary.detections or summary.errors else 0

if __name__ == "__main__":
    raise SystemExit(main())
