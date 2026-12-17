"""Integrity-checked quarantine. Operations never execute stored files."""
from __future__ import annotations
import hashlib
import os
import shutil
import uuid
from pathlib import Path
from ..database.history import ScanHistory
from ..database.paths import default_data_dir

CHUNK = 1024 * 1024

def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        while data := f.read(CHUNK):
            digest.update(data)
    return digest.hexdigest()

class Quarantine:
    """Isolate a file after explicit caller confirmation.

    Contents are renamed into a per-user vault on the same volume where
    possible; cross-volume transfers use copy, digest verification, then
    source revalidation before removal. This is not encryption or a hardened
    service boundary: local administrators can access the vault.
    """
    def __init__(self, root: str | Path | None = None, history: ScanHistory | None = None):
        self.root = Path(root) if root else default_data_dir() / "Vault"
        self.root.mkdir(parents=True, exist_ok=True)
        self.history = history or ScanHistory()

    def isolate(self, source: str | Path) -> str:
        requested = Path(source).absolute()
        if requested.is_symlink():
            raise ValueError("Symbolic links cannot be quarantined")
        path = requested.resolve(strict=True)
        if not path.is_file():
            raise ValueError("Only regular, non-symbolic-link files can be quarantined")
        before = file_sha256(path)
        item_id = uuid.uuid4().hex
        destination = self.root / (item_id + ".quarantine")
        try:
            if path.stat().st_dev == self.root.stat().st_dev:
                os.replace(path, destination)
            else:
                with path.open("rb") as src, destination.open("xb") as dst:
                    shutil.copyfileobj(src, dst, CHUNK)
                if file_sha256(destination) != before or file_sha256(path) != before:
                    destination.unlink(missing_ok=True)
                    raise RuntimeError("File changed during quarantine; original was retained")
                path.unlink()
            if file_sha256(destination) != before:
                raise RuntimeError("Quarantine integrity check failed")
            with self.history._connect() as db:
                db.execute("INSERT INTO quarantine(id,original_path,vault_path,sha256) VALUES (?,?,?,?)",
                           (item_id, str(path), str(destination), before))
        except Exception:
            # If recording failed after moving, restore the original when safe.
            if destination.exists() and not path.exists():
                try: os.replace(destination, path)
                except OSError: pass
            raise
        return item_id

    def list_items(self):
        with self.history._connect() as db:
            return db.execute("SELECT id,original_path,sha256,created_utc,state FROM quarantine ORDER BY created_utc DESC").fetchall()

    def restore(self, item_id: str, *, confirm: bool = False) -> Path:
        if not confirm:
            raise PermissionError("Restoring a quarantined file requires explicit confirmation")
        with self.history._connect() as db:
            row = db.execute("SELECT original_path,vault_path,sha256 FROM quarantine WHERE id=? AND state='stored'", (item_id,)).fetchone()
        if not row:
            raise KeyError("Quarantine item not found")
        original, stored, expected = Path(row[0]), Path(row[1]), row[2]
        if file_sha256(stored) != expected:
            raise RuntimeError("Quarantined file integrity check failed")
        if original.exists():
            raise FileExistsError("Original path already exists; refusing to overwrite")
        original.parent.mkdir(parents=True, exist_ok=True)
        os.replace(stored, original)
        with self.history._connect() as db:
            db.execute("UPDATE quarantine SET state='restored' WHERE id=?", (item_id,))
        return original

    def delete(self, item_id: str, *, confirm: bool = False) -> None:
        if not confirm:
            raise PermissionError("Permanent deletion requires explicit confirmation")
        with self.history._connect() as db:
            row = db.execute("SELECT vault_path FROM quarantine WHERE id=? AND state='stored'", (item_id,)).fetchone()
        if not row:
            raise KeyError("Quarantine item not found")
        stored = Path(row[0])
        if stored.parent.resolve() != self.root.resolve():
            raise RuntimeError("Vault path is outside the configured vault")
        stored.unlink(missing_ok=False)
        with self.history._connect() as db:
            db.execute("UPDATE quarantine SET state='deleted' WHERE id=?", (item_id,))
