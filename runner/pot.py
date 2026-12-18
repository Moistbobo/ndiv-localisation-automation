"""POT file helpers."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

_VERSION_RE = re.compile(r"(\d+(?:\.\d+)+)")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def derive_pot_version(pot_path: Path) -> str:
    """Game version from the POT file name, e.g. ndiv-0.7.7.pot -> 0.7.7."""
    stem = Path(pot_path).stem
    m = _VERSION_RE.search(stem)
    if not m:
        raise ValueError(f"cannot derive a game version from {Path(pot_path).name!r}; pass --pot-version")
    return m.group(1)


_BUMP_RE = re.compile(r"^(v?)(\d+)\.(\d+)\.(\d+)$")
_INT_RE = re.compile(r"^\d+$")


def version_to_int(version: str) -> int:
    """The integer a translation_version stands for.

    Plain integers ("2") map to themselves. Legacy major.minor.patch labels
    ("v1.0.2", "1.2.9") are migrated through their patch number (2, 9), so the
    first bumped integer is one higher than the last released patch.
    """
    text = version.strip()
    if _INT_RE.match(text):
        return int(text)
    m = _BUMP_RE.match(text)
    if m:
        return int(m.group(4))
    raise ValueError(f"translation_version {version!r} is not an integer (or legacy X.Y.Z)")


def bump_version(version: str) -> str:
    """1 -> 2; legacy v1.0.2 -> 3. Returns a plain integer string."""
    return str(version_to_int(version) + 1)
