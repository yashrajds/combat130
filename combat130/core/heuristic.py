"""Narrow, explainable static checks; not a general malware classifier."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class HeuristicFinding:
    rule_id: str
    description: str
    points: int


def analyze_pe(sample: bytes) -> list[HeuristicFinding]:
    """Apply basic PE structural checks to a bounded sample of file bytes."""
    findings: list[HeuristicFinding] = []
    if len(sample) < 64 or sample[:2] != b"MZ":
        return findings
    pe_offset = int.from_bytes(sample[0x3C:0x40], "little")
    if pe_offset + 24 > len(sample):
        return [HeuristicFinding("PE_TRUNCATED_HEADER", "PE header is outside the inspected file data", 10)]
    if sample[pe_offset:pe_offset + 4] != b"PE\0\0":
        return [HeuristicFinding("PE_INVALID_SIGNATURE", "MZ file has no valid PE signature at its declared offset", 15)]
    characteristics = int.from_bytes(sample[pe_offset + 22:pe_offset + 24], "little")
    if characteristics & 0x0002:
        findings.append(HeuristicFinding("PE_EXECUTABLE_IMAGE", "File declares itself as an executable image", 0))
    return findings
