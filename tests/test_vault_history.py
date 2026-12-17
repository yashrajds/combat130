import hashlib
import tempfile
import unittest
from pathlib import Path

from combat130.core.scanner import Scanner
from combat130.database.history import ScanHistory
from combat130.vault.quarantine import Quarantine, file_sha256


class VaultHistoryTests(unittest.TestCase):
    def test_quarantine_restore_requires_confirmation_and_preserves_bytes(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "sample.txt"
            data = b"synthetic harmless fixture"
            source.write_bytes(data)
            history = ScanHistory(base / "history.sqlite3")
            vault = Quarantine(base / "vault", history)
            with self.assertRaises(PermissionError):
                vault.restore("missing")
            item = vault.isolate(source)
            self.assertFalse(source.exists())
            self.assertEqual(file_sha256(base / "vault" / f"{item}.quarantine"), hashlib.sha256(data).hexdigest())
            with self.assertRaises(PermissionError):
                vault.restore(item)
            restored = vault.restore(item, confirm=True)
            self.assertEqual(restored.read_bytes(), data)
            self.assertEqual(vault.list_items()[0][-1], "restored")

    def test_delete_requires_confirmation(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "sample"
            source.write_bytes(b"fixture")
            vault = Quarantine(base / "vault", ScanHistory(base / "history.sqlite3"))
            item = vault.isolate(source)
            with self.assertRaises(PermissionError):
                vault.delete(item)
            vault.delete(item, confirm=True)
            self.assertEqual(vault.list_items()[0][-1], "deleted")

    def test_scan_history_records_real_activity(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "note.txt"
            source.write_text("hello", encoding="utf-8")
            summary = Scanner().scan(source)
            history = ScanHistory(root / "history.sqlite3")
            scan_id = history.add_scan([source], summary)
            self.assertEqual(history.recent()[0][0], scan_id)
            self.assertEqual(history.recent()[0][3], 1)


if __name__ == "__main__":
    unittest.main()
