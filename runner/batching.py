"""Split a chunk's entries into model-sized batches."""
from __future__ import annotations

DEFAULT_MAX_BATCH_ENTRIES = 40
DEFAULT_MAX_BATCH_CHARS = 12000
# Rough per-entry overhead for the JSON envelope the model sees.
_ENTRY_OVERHEAD = 60


def entry_weight(entry: dict) -> int:
    return len(entry.get("msgid", "")) + _ENTRY_OVERHEAD


def make_batches(
    entries: list[dict],
    max_entries: int = DEFAULT_MAX_BATCH_ENTRIES,
    max_chars: int = DEFAULT_MAX_BATCH_CHARS,
) -> list[list[dict]]:
    """Greedy batching in source order; an oversized single entry gets its own batch."""
    if max_entries < 1:
        raise ValueError("max_entries must be >= 1")
    batches: list[list[dict]] = []
    current: list[dict] = []
    weight = 0
    for entry in entries:
        w = entry_weight(entry)
        if current and (len(current) >= max_entries or weight + w > max_chars):
            batches.append(current)
            current, weight = [], 0
        current.append(entry)
        weight += w
    if current:
        batches.append(current)
    return batches
