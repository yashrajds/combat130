"""Local SHA-256 signatures. This module does not download threat data."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

_SHA256 = re.compile(r"^[0-9a-fA-F]{64}$")


@dataclass(frozen=True)
class Signature:
    sha256: str
    name: str
    classification: str = "Unclassified"


class SignatureDatabase:
    """In-memory exact hash database loaded from a simple UTF-8 CSV-like file.

    Each non-empty line is SHA256[,name[,classification]]. Lines beginning
    with # are comments. This is an operator-managed local list, not a signed
    or remotely updated intelligence feed.
    """

    def __init__(self, signatures: list[Signature] | None = None) -> None:
        self._items = {s.sha256.lower(): s for s in signatures or []}

    def lookup(self, sha256: str) -> Signature | None:
        return self._items.get(sha256.lower())

    def __len__(self) -> int:
        return len(self._items)

    @classmethod
    def from_file(cls, path: str | Path) -> "SignatureDatabase":
        items: list[Signature] = []
        with Path(path).open("r", encoding="utf-8-sig") as source:
            for line_number, raw in enumerate(source, 1):
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                parts = [part.strip() for part in line.split(",", 2)]
                if not _SHA256.fullmatch(parts[0]):
                    raise ValueError(f"Invalid SHA-256 on line {line_number}")
                items.append(Signature(
                    parts[0].lower(),
                    parts[1] if len(parts) > 1 and parts[1] else "Known file",
                    parts[2] if len(parts) > 2 and parts[2] else "Unclassified",
                ))
        return cls(items)
