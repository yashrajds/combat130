"""Per-user application storage locations."""
import os
from pathlib import Path

def default_data_dir() -> Path:
    base = os.environ.get("LOCALAPPDATA")
    if base:
        return Path(base) / "COMBAT130"
    return Path.home() / ".local" / "share" / "combat130"
