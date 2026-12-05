"""Графический интерфейс калькулятора (Tkinter)."""

import tkinter as tk
from pathlib import Path

from expression_parser import evaluate
from history import History
from memory import Memory

BG = "#1b1b2f"
DISPLAY_BG = "#16213e"
FG = "#f5f6fa"
MUTED = "#8a8fa8"

# стиль кнопки: (обычный цвет, цвет при наведении)
STYLES = {
    "digit": ("#2f3640", "#414b57"),
    "op":    ("#e67e22", "#f39c12"),
    "eq":    ("#0984e3", "#1b9cff"),
    "sci":   ("#6c5ce7", "#7d6ef0"),
    "mem":   ("#00b894", "#0ed1a6"),
    "clear": ("#d63031", "#e74c3c"),
}

FONT_DISPLAY = ("Segoe UI", 24, "bold")
FONT_BUTTON = ("Segoe UI", 12, "bold")
FONT_MEM = ("Segoe UI", 12)

# (текст кнопки, стиль); раскладка — по 4 кнопки в ряд, сверху вниз
BUTTONS = [
    ("(", "op"),    (")", "op"),    ("⌫", "clear"), ("C", "clear"),
    ("7", "digit"), ("8", "digit"), ("9", "digit"), ("/", "op"),
    ("4", "digit"), ("5", "digit"), ("6", "digit"), ("*", "op"),
    ("1", "digit"), ("2", "digit"), ("3", "digit"), ("-", "op"),
    ("0", "digit"), (".", "digit"), ("=", "eq"),    ("+", "op"),
    ("sin", "sci"), ("cos", "sci"), ("^", "sci"),   ("√", "sci"),
    ("floor", "sci"), ("ceil", "sci"), ("%", "op"), ("π", "sci"),
    ("m+", "mem"),  ("m-", "mem"),  ("mc", "mem"),  ("mr", "mem"),
]

# кнопки-функции вставляют имя с открывающей скобкой: sin -> "sin("
FUNCTION_BUTTONS = {"sin", "cos", "floor", "ceil"}


class CalculatorApp:
    def __init__(self, root, history_path=None):
        self.root = root
        self.root.title("Калькулятор")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)

        self.expr = tk.StringVar()
        self.mem = Memory()
        # history_path=None — история только в памяти (удобно для тестов)
        if history_path is None:
            history_path = Path.home() / ".calculator_history.json"
        self.history = History(history_path)

        self.mem_label = tk.Label(
            root, text="", anchor="e", bg=BG, fg=MUTED, font=FONT_MEM
        )
        self.mem_label.grid(row=0, column=0, columnspan=4,
                            sticky="ew", padx=10)

        # readonly: поле само не вставляет символы, весь ввод идёт через _on_key,
        # иначе напечатанный символ появлялся бы дважды — у курсора и в конце строки
        entry = tk.Entry(
            root,
            textvariable=self.expr,
            justify="right",
            font=FONT_DISPLAY,
            bg=DISPLAY_BG,
            fg=FG,
            insertbackground=FG,
            bd=0,
            relief="flat",
            state="readonly",
            readonlybackground=DISPLAY_BG,
        )
        entry.grid(row=1, column=0, columnspan=4,
                   sticky="nsew", padx=8, pady=(0, 8), ipady=12)

        for i, (text, style) in enumerate(BUTTONS):
            self._add_button(text, style, row=2 + i // 4, col=i % 4)

        self._build_history_panel(root)

        for r in range(10):
            root.grid_rowconfigure(r, weight=1)
        for c in range(5):
            root.grid_columnconfigure(c, weight=1)

        root.bind("<Key>", self._on_key)

    def _add_button(self, text, style, row, col):
        bg, hover = STYLES[style]
        btn = tk.Button(
            self.root,
            text=text,
            font=FONT_BUTTON,
            bg=bg,
            fg=FG,
            activebackground=hover,
            activeforeground=FG,
            bd=0,
            relief="flat",
            cursor="hand2",
            command=lambda t=text: self.on_button(t),
        )
        btn.grid(row=row, column=col, sticky="nsew", padx=3, pady=3, ipady=8)
        btn.bind("<Enter>", lambda e: btn.config(bg=hover))
        btn.bind("<Leave>", lambda e: btn.config(bg=bg))

    def _build_history_panel(self, root):
        panel = tk.Frame(root, bg=BG)
        panel.grid(row=0, column=4, rowspan=10,
                   sticky="nsew", padx=(0, 8), pady=8)

        tk.Label(
            panel, text="История", anchor="w", bg=BG, fg=MUTED, font=FONT_MEM
        ).pack(fill="x")

        self.history_list = tk.Listbox(
            panel,
            bg=DISPLAY_BG,
            fg=FG,
            bd=0,
            relief="flat",
            font=("Segoe UI", 10),
            selectbackground=STYLES["eq"][0],
            selectforeground=FG,
            activestyle="none",
            highlightthickness=0,
            width=22,
        )
        self.history_list.pack(fill="both", expand=True, pady=4)
        self.history_list.bind("<Double-Button-1>", self._on_history_click)

        clear = tk.Button(
            panel,
            text="Очистить",
            font=FONT_MEM,
            bg=STYLES["clear"][0],
            fg=FG,
            activebackground=STYLES["clear"][1],
            activeforeground=FG,
            bd=0,
            relief="flat",
            cursor="hand2",
            command=self._on_history_clear,
        )
        clear.pack(fill="x")

        self._refresh_history()

    def _refresh_history(self):
        self.history_list.delete(0, "end")
        for entry in self.history.entries:
            self.history_list.insert("end", entry)

    def _on_history_click(self, event):
        """Двойной клик по записи вставляет её результат в поле ввода."""
        selection = self.history_list.curselection()
        if selection:
            text = self.history_list.get(selection[0])
            self.expr.set(text.rsplit(" = ", 1)[-1])

    def _on_history_clear(self):
        self.history.clear()
        self._refresh_history()

    def on_button(self, text):
        """Единая точка входа для всех кнопок."""
        if text == "C":
            self.expr.set("")
        elif text == "⌫":
            self.expr.set(self.expr.get()[:-1])
        elif text == "=":
            self.calculate()
        elif text == "m+":
            self.mem.m_plus(self._current_value())
            self._update_mem_label()
        elif text == "m-":
            self.mem.m_minus(self._current_value())
            self._update_mem_label()
        elif text == "mc":
            self.mem.m_clear()
            self._update_mem_label()
        elif text == "mr":
            self.expr.set(self._fmt(self.mem.m_recall()))
        elif text in FUNCTION_BUTTONS:
            self.expr.set(self.expr.get() + text + "(")
        else:
            self.expr.set(self.expr.get() + text)

    def _on_key(self, event):
        """Ввод с клавиатуры: цифры, операторы, скобки, буквы (имена функций)."""
        ch = event.char
        if ch and (ch.isdigit() or ch.isalpha() or ch in ".+-*/%^()"):
            self.expr.set(self.expr.get() + ch)
        elif event.keysym in ("Return", "KP_Enter"):
            self.calculate()
        elif event.keysym == "BackSpace":
            self.expr.set(self.expr.get()[:-1])
        elif event.keysym == "Escape":
            self.expr.set("")

    def _update_mem_label(self):
        v = self.mem.m_recall()
        self.mem_label.config(text=f"M = {self._fmt(v)}" if v != 0 else "")

    def _current_value(self):
        """Текущее число из поля ввода (0.0, если пусто или там выражение)."""
        try:
            return float(self.expr.get())
        except ValueError:
            return 0.0

    def calculate(self):
        """Вычислить выражение, показать результат и записать в историю."""
        raw = self.expr.get().strip()
        if not raw:
            return
        try:
            result = self._fmt(evaluate(raw))
        except ZeroDivisionError:
            self.expr.set("Ошибка: деление на ноль")
            return
        except (ValueError, OverflowError):
            self.expr.set("Ошибка")
            return
        self.expr.set(result)
        self.history.add(raw, result)
        self._refresh_history()

    @staticmethod
    def _fmt(x):
        """Красивый вывод: 5.0 -> '5', 0.5 -> '0.5'."""
        if isinstance(x, float) and x.is_integer():
            return str(int(x))
        return str(x)
