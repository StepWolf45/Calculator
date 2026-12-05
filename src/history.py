"""История вычислений калькулятора с сохранением в JSON-файл."""

import json
from pathlib import Path

MAX_ENTRIES = 50


class History:
    """Хранит записи вида "2+3*4 = 14", новые сверху.

    Если передан path — загружает историю из JSON при старте
    и сохраняет после каждого изменения. Без path — только в памяти.
    """

    def __init__(self, path=None):
        self.path = Path(path) if path else None
        self.entries = []
        if self.path:
            self._load()

    def add(self, expression, result):
        self.entries.insert(0, f"{expression} = {result}")
        del self.entries[MAX_ENTRIES:]
        self._save()

    def clear(self):
        self.entries.clear()
        self._save()

    def _load(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(data, list):
                self.entries = [str(e) for e in data][:MAX_ENTRIES]
        except (OSError, ValueError):
            self.entries = []

    def _save(self):
        if not self.path:
            return
        try:
            self.path.write_text(
                json.dumps(self.entries, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError:
            pass
