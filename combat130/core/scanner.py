"""Safe, local file scanning primitives for COMBAT130 milestone 0.1."""

from __future__ import annotations

import hashlib
import os
import stat
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable

from .heuristic import HeuristicFinding, analyze_pe
from .signatures import SignatureDatabase

CHUNK_SIZE = 1024 * 1024
PE_SAMPLE_SIZE = 1024 * 1024


def _is_link_or_reparse(path: Path) -> bool:
    """Detect symlinks and Windows reparse points (including junctions)."""
    try:
        info = path.lstat()
    except OSError:
        return False
    attrs = getattr(info, "st_file_attributes", 0)
    reparse = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    return path.is_symlink() or bool(attrs & reparse) or bool(getattr(path, "is_junction", lambda: False)())


@dataclass(frozen=True)
class FileResult:
    path: str
    status: str
    sha256: str | None = None
    signature_name: str | None = None
    classification: str | None = None
    findings: tuple[HeuristicFinding, ...] = ()
    error: str | None = None


@dataclass
class ScanSummary:
    scanned: int = 0
    detections: list[FileResult] = field(default_factory=list)
    errors: list[FileResult] = field(default_factory=list)
    cancelled: bool = False


ProgressCallback = Callable[[str, int, int | None], None]


class Scanner:
    def __init__(self, signatures: SignatureDatabase | None = None) -> None:
        self.signatures = signatures or SignatureDatabase()

    def scan_file(self, path: str | Path) -> FileResult:
        target = Path(path)
        try:
            if _is_link_or_reparse(target):
                return FileResult(str(target), "skipped", error="Symbolic links and reparse points are not followed")
            sample = bytearray()
            digest = hashlib.sha256()
            with target.open("rb") as stream:
                while chunk := stream.read(CHUNK_SIZE):
                    digest.update(chunk)
                    if len(sample) < PE_SAMPLE_SIZE:
                        sample.extend(chunk[:PE_SAMPLE_SIZE - len(sample)])
            sha256 = digest.hexdigest()
            signature = self.signatures.lookup(sha256)
            findings = tuple(analyze_pe(bytes(sample)))
            if signature:
                return FileResult(str(target), "signature_match", sha256, signature.name,
                                  signature.classification, findings)
            if any(item.points > 0 for item in findings):
                return FileResult(str(target), "heuristic", sha256, findings=findings)
            return FileResult(str(target), "clean", sha256, findings=findings)
        except (OSError, PermissionError) as exc:
            return FileResult(str(target), "error", error=f"{type(exc).__name__}: {exc}")

    def scan(self, roots: str | Path | Iterable[str | Path], *,
             cancel: threading.Event | None = None,
             progress: ProgressCallback | None = None,
             exclusions: Iterable[str | Path] = ()) -> ScanSummary:
        """Scan file or directory roots without following directory symlinks."""
        if isinstance(roots, (str, Path)):
            roots = [roots]
        excluded = {os.path.normcase(os.path.abspath(p)) for p in exclusions}
        summary = ScanSummary()
        if cancel and cancel.is_set():
            summary.cancelled = True
            return summary
        for root_value in roots:
            root = Path(root_value)
            try:
                if _is_link_or_reparse(root):
                    summary.errors.append(FileResult(str(root), "skipped", error="Symbolic links and reparse points are not followed"))
                    continue
                if root.is_file():
                    candidates = [root]
                elif root.is_dir():
                    candidates = self._walk(root, lambda exc: summary.errors.append(
                        FileResult(getattr(exc, "filename", str(root)) or str(root), "error",
                                   error=f"{type(exc).__name__}: {exc}")))
                else:
                    summary.errors.append(FileResult(str(root), "error", error="Path does not exist or is not accessible"))
                    continue
                for candidate in candidates:
                    if cancel and cancel.is_set():
                        summary.cancelled = True
                        return summary
                    absolute = os.path.normcase(os.path.abspath(candidate))
                    if any(absolute == item or absolute.startswith(item + os.sep) for item in excluded):
                        continue
                    result = self.scan_file(candidate)
                    if result.status == "error" or result.status == "skipped":
                        summary.errors.append(result)
                    else:
                        summary.scanned += 1
                        if result.status in {"signature_match", "heuristic"}:
                            summary.detections.append(result)
                    if progress:
                        progress(str(candidate), summary.scanned, None)
            except OSError as exc:
                summary.errors.append(FileResult(str(root), "error", error=f"{type(exc).__name__}: {exc}"))
        return summary

    @staticmethod
    def _walk(root: Path, on_error=None):
        for current, dirs, files in os.walk(root, followlinks=False, onerror=on_error):
            dirs[:] = [d for d in dirs if not _is_link_or_reparse(Path(current) / d)]
            for filename in files:
                yield Path(current) / filename
