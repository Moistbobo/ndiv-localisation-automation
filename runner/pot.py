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


def bump_version(version: str) -> str:
    """v1.0.1 -> v1.0.2 (patch bump); raises ValueError for anything else."""
    m = _BUMP_RE.match(version.strip())
    if not m:
        raise ValueError(f"cannot auto-bump translation_version {version!r}; pass --translation-version")
    return f"{m.group(1)}{m.group(2)}.{m.group(3)}.{int(m.group(4)) + 1}"
