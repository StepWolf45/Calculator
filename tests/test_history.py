"""Тесты истории вычислений."""

import json

import pytest

from history import MAX_ENTRIES, History


@pytest.fixture
def history():
    return History()


class TestHistoryInMemory:
    def test_empty_by_default(self, history):
        assert history.entries == []

    def test_add_formats_entry(self, history):
        history.add("2+3", "5")
        assert history.entries == ["2+3 = 5"]

    def test_newest_first(self, history):
        history.add("1+1", "2")
        history.add("2*3", "6")
        assert history.entries == ["2*3 = 6", "1+1 = 2"]

    def test_clear(self, history):
        history.add("1+1", "2")
        history.clear()
        assert history.entries == []

    def test_max_entries(self, history):
        for i in range(MAX_ENTRIES + 10):
            history.add(f"{i}+{i}", str(2 * i))
        assert len(history.entries) == MAX_ENTRIES
        # самые старые записи вытеснены, первой — последняя добавленная
        assert history.entries[
            0] == f"{MAX_ENTRIES + 9}+{MAX_ENTRIES + 9} = {2 * (MAX_ENTRIES + 9)}"


class TestHistoryPersistence:
    def test_saves_and_loads(self, tmp_path):
        path = tmp_path / "history.json"
        h1 = History(path)
        h1.add("2+3", "5")
        h1.add("√16", "4")

        h2 = History(path)
        assert h2.entries == ["√16 = 4", "2+3 = 5"]

    def test_file_is_readable_json(self, tmp_path):
        path = tmp_path / "history.json"
        History(path).add("π*2", "6.28")
        data = json.loads(path.read_text(encoding="utf-8"))
        assert data == ["π*2 = 6.28"]

    def test_clear_removes_from_file(self, tmp_path):
        path = tmp_path / "history.json"
        h = History(path)
        h.add("1+1", "2")
        h.clear()
        assert History(path).entries == []

    def test_corrupted_file_ignored(self, tmp_path):
        path = tmp_path / "history.json"
        path.write_text("не json", encoding="utf-8")
        assert History(path).entries == []

    def test_missing_file_ok(self, tmp_path):
        assert History(tmp_path / "nope.json").entries == []
