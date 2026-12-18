from runner.batching import make_batches


def _entries(n: int, length: int = 10) -> list[dict]:
    return [{"i": i, "msgid": "x" * length} for i in range(n)]


def test_empty():
    assert make_batches([]) == []


def test_respects_max_entries():
    batches = make_batches(_entries(7), max_entries=3, max_chars=100000)
    assert [len(b) for b in batches] == [3, 3, 1]
    assert [e["i"] for b in batches for e in b] == list(range(7))


def test_respects_char_budget():
    # each entry weighs 10 + 60 = 70
    batches = make_batches(_entries(5), max_entries=100, max_chars=150)
    assert [len(b) for b in batches] == [2, 2, 1]


def test_oversized_entry_gets_its_own_batch():
    entries = [{"i": 0, "msgid": "short"}, {"i": 1, "msgid": "y" * 500}, {"i": 2, "msgid": "short"}]
    batches = make_batches(entries, max_entries=10, max_chars=200)
    assert [[e["i"] for e in b] for b in batches] == [[0], [1], [2]]


def test_rejects_zero_entries_per_batch():
    try:
        make_batches(_entries(2), max_entries=0)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
