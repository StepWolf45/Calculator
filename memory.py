"""Работа с памятью калькулятора: m+, m-, mc, mr."""


class Memory:
    """Хранит одно число в памяти калькулятора.

    m_plus   (m+) — прибавить число к значению в памяти
    m_minus  (m-) — вычесть число из значения в памяти
    m_clear  (mc) — очистить память (сбросить в 0)
    m_recall (mr) — прочитать значение из памяти
    """

    def __init__(self):
        self._value = 0

    def m_plus(self, x):
        self._value += x
        return self._value

    def m_minus(self, x):
        self._value -= x
        return self._value

    def m_clear(self):
        self._value = 0

    def m_recall(self):
        return self._value
