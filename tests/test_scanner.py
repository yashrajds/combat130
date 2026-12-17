import hashlib
import tempfile
import threading
import unittest
from pathlib import Path

from combat130.core.scanner import Scanner
from combat130.core.signatures import Signature, SignatureDatabase


class ScannerTests(unittest.TestCase):
    def test_exact_signature_match(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.bin"
            path.write_bytes(b"safe synthetic test sample")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            result = Scanner(SignatureDatabase([Signature(digest, "Test.Sample", "Test")])).scan_file(path)
            self.assertEqual(result.status, "signature_match")
            self.assertEqual(result.signature_name, "Test.Sample")

    def test_regular_file_scans_clean(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "note.txt"
            path.write_text("hello", encoding="utf-8")
            summary = Scanner().scan(path)
            self.assertEqual(summary.scanned, 1)
            self.assertFalse(summary.detections)

    def test_cancel_before_first_file(self):
        with tempfile.TemporaryDirectory() as temp:
            cancel = threading.Event()
            cancel.set()
            summary = Scanner().scan(temp, cancel=cancel)
            self.assertTrue(summary.cancelled)
            self.assertEqual(summary.scanned, 0)

    def test_invalid_signature_file_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "signatures.txt"
            path.write_text("not-a-hash,Example\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                SignatureDatabase.from_file(path)

    def test_simple_mz_file_gets_explainable_finding(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "fake.exe"
            data = bytearray(80)
            data[:2] = b"MZ"
            data[0x3C:0x40] = (64).to_bytes(4, "little")
            path.write_bytes(data)
            result = Scanner().scan_file(path)
            self.assertEqual(result.status, "heuristic")
            self.assertEqual(result.findings[0].rule_id, "PE_TRUNCATED_HEADER")


if __name__ == "__main__":
    unittest.main()
