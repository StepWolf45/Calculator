"""Графический интерфейс калькулятора (Tkinter)."""

import tkinter as tk

from operations import add, subtract, multiply, divide, modulo
from operations_scientific import sin, cos, power, square_root, floor, ceil
from memory import Memory

BG = "#1b1b2f"
DISPLAY_BG = "#16213e"
FG = "#f5f6fa"
MUTED = "#8a8fa8"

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
FONT_MEM = ("Segoe UI", 9)

BUTTONS = [
    ("7", "digit"), ("8", "digit"), ("9", "digit"), ("/", "op"),
    ("4", "digit"), ("5", "digit"), ("6", "digit"), ("*", "op"),
    ("1", "digit"), ("2", "digit"), ("3", "digit"), ("-", "op"),
    ("0", "digit"), (".", "digit"), ("=", "eq"),    ("+", "op"),
    ("sin", "sci"), ("cos", "sci"), ("^", "sci"),   ("√", "sci"),
    ("floor", "sci"), ("ceil", "sci"), ("%", "op"), ("C", "clear"),
    ("m+", "mem"),  ("m-", "mem"),  ("mc", "mem"),  ("mr", "mem"),
]


class CalculatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Калькулятор")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)

        self.expr = tk.StringVar()
        self.mem = Memory()

        self.mem_label = tk.Label(
            root, text="", anchor="e", bg=BG, fg=MUTED, font=FONT_MEM
        )
        self.mem_label.grid(row=0, column=0, columnspan=4,
                            sticky="ew", padx=10)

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

        for r in range(9):
            root.grid_rowconfigure(r, weight=1)
        for c in range(4):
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

    def on_button(self, text):
        """Единая точка входа для всех кнопок."""
        if text == "C":
            self.expr.set("")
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
        else:
            self.expr.set(self.expr.get() + text)

    def _on_key(self, event):
        """Ввод с клавиатуры: цифры, операторы, Enter, Backspace, Esc."""
        ch = event.char
        if ch and (ch.isdigit() or ch in ".+-*/%^"):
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
        """Текущее число из поля ввода (0.0, если пусто/мусор)."""
        try:
            return float(self.expr.get())
        except ValueError:
            return 0.0

    def calculate(self):
        """Вычислить выражение и показать результат."""
        raw = self.expr.get().strip()
        if not raw:
            return
        try:
            for op in ("+", "-", "*", "/", "%", "^"):
                # ищем оператор начиная со 2-го символа: первый может быть минусом числа
                idx = raw.find(op, 1)
                if idx > 0:
                    a, b = float(raw[:idx]), float(raw[idx + 1:])
                    result = {
                        "+": add,
                        "-": subtract,
                        "*": multiply,
                        "/": divide,
                        "%": modulo,
                        "^": power,
                    }[op](a, b)
                    self.expr.set(self._fmt(result))
                    return

            if raw.startswith("sin"):
                self.expr.set(self._fmt(sin(float(raw[3:]))))
                return
            if raw.startswith("cos"):
                self.expr.set(self._fmt(cos(float(raw[3:]))))
                return
            if raw.startswith("√"):
                self.expr.set(self._fmt(square_root(float(raw[1:]))))
                return
            if raw.startswith("floor"):
                self.expr.set(self._fmt(floor(float(raw[5:]))))
                return
            if raw.startswith("ceil"):
                self.expr.set(self._fmt(ceil(float(raw[4:]))))
                return

            self.expr.set(self._fmt(float(raw)))

        except ZeroDivisionError:
            self.expr.set("Ошибка: деление на ноль")
        except (ValueError, OverflowError):
            self.expr.set("Ошибка")

    @staticmethod
    def _fmt(x):
        """Приведение к красивому формату float: 5.0 -> '5', 0.5 -> '0.5'."""
        if isinstance(x, float) and x.is_integer():
            return str(int(x))
        return str(x)
