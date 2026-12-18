from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures"
TOOL = Path(__file__).resolve().parents[1] / "tools" / "ndiv_loc.py"


def test_chunks_puts_unknown_comment_categories_in_extras(tmp_path):
    ws = tmp_path / "ws"
    shutil.copytree(FIXTURES / "workspace", ws)
    (ws / "data").mkdir()
    pot = ws / "data" / "source.pot"
    shutil.copyfile(FIXTURES / "mini.pot", pot)
    pot.write_text(
        pot.read_text(encoding="utf-8")
        + '\n#. pool: the cue ball went in\n#: scripts/pool.gd:1\nmsgid "scratch"\nmsgstr ""\n'
        + '\n#. a server that cannot be reached\n#: scripts/net.gd:1\nmsgid "offline"\nmsgstr ""\n',
        encoding="utf-8",
    )

    for command in ("build", "chunks"):
        result = subprocess.run(
            [sys.executable, str(TOOL), "--root", str(ws), command],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        assert result.returncode == 0, result.stdout + result.stderr

    msgids = set()
    for chunk in (ws / "work" / "chunks").glob("x*.json"):
        msgids.update(e["msgid"] for e in json.loads(chunk.read_text(encoding="utf-8"))["entries"])
    assert {"scratch", "offline"} <= msgids
