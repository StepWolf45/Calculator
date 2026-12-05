"""Парсер арифметических выражений: приоритет операций, скобки, функции."""

import math

from operations import add, divide, modulo, multiply, subtract

from operations_scientific import ceil, cos, floor, power, sin, square_root

BINARY = {
    "+": add,
    "-": subtract,
    "*": multiply,
    "/": divide,
    "%": modulo,
}

FUNCTIONS = {
    "sin": sin,
    "cos": cos,
    "sqrt": square_root,
    "floor": floor,
    "ceil": ceil,
}

CONSTANTS = {
    "π": math.pi,
    "pi": math.pi,
}


def tokenize(text):
    """Разбить строку на токены: ("num", 3.5), ("name", "sin"), ("op", "+")."""
    tokens = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch.isspace():
            i += 1
        elif ch.isdigit() or ch == ".":
            j = i
            while j < len(text) and (text[j].isdigit() or text[j] == "."):
                j += 1
            try:
                tokens.append(("num", float(text[i:j])))
            except ValueError:
                raise ValueError(f"Некорректное число: {text[i:j]}")
            i = j
        elif ch.isalpha():
            j = i
            while j < len(text) and text[j].isalpha():
                j += 1
            tokens.append(("name", text[i:j]))
            i = j
        elif ch in "+-*/%^()":
            tokens.append(("op", ch))
            i += 1
        elif ch == "√":
            tokens.append(("name", ch))
            i += 1
        else:
            raise ValueError(f"Неизвестный символ: {ch}")
    return tokens


class _Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return (None, None)

    def next(self):
        token = self.peek()
        self.pos += 1
        return token

    def expect_op(self, symbol):
        kind, val = self.next()
        if kind != "op" or val != symbol:
            raise ValueError(f"Ожидалось '{symbol}'")

    def parse_expr(self):
        value = self.parse_term()
        while self.peek() in (("op", "+"), ("op", "-")):
            _, symbol = self.next()
            value = BINARY[symbol](value, self.parse_term())
        return value

    def parse_term(self):
        value = self.parse_unary()
        while self.peek() in (("op", "*"), ("op", "/"), ("op", "%")):
            _, symbol = self.next()
            value = BINARY[symbol](value, self.parse_unary())
        return value

    def parse_unary(self):
        kind, val = self.peek()
        if kind == "op" and val == "-":
            self.next()
            return -self.parse_unary()
        if kind == "op" and val == "+":
            self.next()
            return self.parse_unary()
        if kind == "name" and val == "√":
            self.next()
            return square_root(self.parse_unary())
        return self.parse_power()

    def parse_power(self):
        base = self.parse_call()
        if self.peek() == ("op", "^"):
            self.next()
            return power(base, self.parse_unary())
        return base

    def parse_call(self):
        kind, val = self.peek()
        if kind == "name" and val in FUNCTIONS:
            self.next()
            self.expect_op("(")
            arg = self.parse_expr()
            self.expect_op(")")
            return FUNCTIONS[val](arg)
        return self.parse_primary()

    def parse_primary(self):
        kind, val = self.next()
        if kind == "num":
            return val
        if kind == "name" and val in CONSTANTS:
            return CONSTANTS[val]
        if kind == "op" and val == "(":
            value = self.parse_expr()
            self.expect_op(")")
            return value
        if kind is None:
            raise ValueError("Выражение оборвалось")
        raise ValueError(f"Неожиданный токен: {val}")


def evaluate(text):
    """Вычислить выражение. Ошибки синтаксиса — ValueError, деление на 0 — ZeroDivisionError."""
    tokens = tokenize(text)
    if not tokens:
        raise ValueError("Пустое выражение")
    parser = _Parser(tokens)
    result = parser.parse_expr()
    if parser.pos != len(tokens):
        raise ValueError("Лишние символы в конце выражения")
    return result
