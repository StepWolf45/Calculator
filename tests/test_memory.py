"""Тесты работы с памятью калькулятора."""

import pytest

from memory import Memory


@pytest.fixture
def memory():
    return Memory()


class TestMemory:
    def test_initial_value_is_zero(self, memory):
        assert memory.m_recall() == 0

    def test_m_plus_adds_to_memory(self, memory):
        memory.m_plus(5)
        assert memory.m_recall() == 5

    def test_m_plus_accumulates(self, memory):
        memory.m_plus(5)
        memory.m_plus(3)
        assert memory.m_recall() == 8

    def test_m_minus_subtracts_from_memory(self, memory):
        memory.m_plus(10)
        memory.m_minus(4)
        assert memory.m_recall() == 6

    def test_m_minus_from_empty_memory(self, memory):
        memory.m_minus(4)
        assert memory.m_recall() == -4

    def test_m_clear_resets_memory(self, memory):
        memory.m_plus(42)
        memory.m_clear()
        assert memory.m_recall() == 0

    def test_works_with_floats(self, memory):
        memory.m_plus(1.5)
        memory.m_plus(2.25)
        assert memory.m_recall() == pytest.approx(3.75)

    def test_independent_instances(self):
        m1 = Memory()
        m2 = Memory()
        m1.m_plus(10)
        assert m1.m_recall() == 10
        assert m2.m_recall() == 0
