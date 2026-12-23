from __future__ import annotations

import json
import shutil
from pathlib import Path

import polib
import pytest

FIXTURES = Path(__file__).parent / "fixtures"


def make_repo(tmp_path: Path, pot: str = "mini.pot", lang: str = "zh_CN") -> Path:
    repo = tmp_path / "repo"
    ws = repo / "translations" / f"ndiv_translation_{lang}"
    shutil.copytree(FIXTURES / "workspace", ws)
    (ws / "data").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(FIXTURES / pot, ws / "data" / "source.pot")
    (ws / "out").mkdir(exist_ok=True)
    return repo


def pot_index(pot_name: str = "mini.pot") -> dict[str, int]:
    """msgid -> POT index (the `i` ndiv_loc.py assigns, 0-based over non-empty msgids)."""
    po = polib.pofile(str(FIXTURES / pot_name), wrapwidth=0)
    return {e.msgid: i for i, e in enumerate(e for e in po if e.msgid)}


def set_translations(ws, mapping: dict[str, str]) -> None:
    """Overwrite translations in the committed catalogue, as a merged PR or hand edit would."""
    po = polib.pofile(str(ws.out_po), wrapwidth=0)
    remaining = dict(mapping)
    for e in po:
        if e.msgid in remaining:
            e.msgstr = remaining.pop(e.msgid)
    assert not remaining, f"msgids not found: {sorted(remaining)}"
    po.save(str(ws.out_po))


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return make_repo(tmp_path)


@pytest.fixture
def profile() -> dict:
    return json.loads((FIXTURES / "workspace" / "work" / "profile.json").read_text(encoding="utf-8"))


@pytest.fixture
def pot_v1() -> Path:
    return FIXTURES / "mini.pot"


@pytest.fixture
def pot_v2() -> Path:
    return FIXTURES / "mini_v2.pot"
