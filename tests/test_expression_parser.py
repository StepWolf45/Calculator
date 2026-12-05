"""Тесты парсера выражений."""

import math

import pytest

from expression_parser import evaluate


class TestBasicOps:
    def test_addition(self):
        assert evaluate("2+3") == 5

    def test_all_ops(self):
        assert evaluate("10-4") == 6
        assert evaluate("3*7") == 21
        assert evaluate("9/4") == 2.25
        assert evaluate("10%3") == 1

    def test_floats_and_spaces(self):
        assert evaluate(" 1.5 + 2.25 ") == pytest.approx(3.75)

class TestPrecedence:
    def test_multiply_before_add(self):
        assert evaluate("2+3*4") == 14

    def test_power_before_multiply(self):
        assert evaluate("2*3^2") == 18

    def test_power_right_associative(self):
        assert evaluate("2^3^2") == 512

    def test_parentheses_override(self):
        assert evaluate("(2+3)*4") == 20

    def test_nested_parentheses(self):
        assert evaluate("((1+2)*(3+4))/7") == 3

class TestUnary:
    def test_negative_number(self):
        assert evaluate("-5+3") == -2

    def test_unary_minus_after_power(self):
        assert evaluate("-2^2") == -4

    def test_negative_exponent(self):
        assert evaluate("2^-3") == pytest.approx(0.125)

    def test_double_minus(self):
        assert evaluate("--5") == 5

    def test_unary_plus(self):
        assert evaluate("2++3") == 5

class TestFunctions:
    def test_sin(self):
        assert evaluate("sin(0)") == pytest.approx(0.0)

    def test_cos(self):
        assert evaluate("cos(0)") == pytest.approx(1.0)

    def test_sqrt_function(self):
        assert evaluate("sqrt(16)") == 4

    def test_sqrt_symbol(self):
        assert evaluate("√9") == 3

    def test_sqrt_symbol_with_parens(self):
        assert evaluate("√(9+7)") == 4

    def test_floor_ceil(self):
        assert evaluate("floor(3.7)") == 3
        assert evaluate("ceil(3.2)") == 4

    def test_function_inside_expression(self):
        assert evaluate("sin(0)+2*3") == pytest.approx(6.0)

    def test_nested_functions(self):
        assert evaluate("sqrt(sqrt(16))") == 2

class TestConstants:
    def test_pi_symbol(self):
        assert evaluate("π") == pytest.approx(math.pi)

    def test_pi_name(self):
        assert evaluate("pi") == pytest.approx(math.pi)

    def test_sin_of_pi(self):
        assert evaluate("sin(π)") == pytest.approx(0.0)

    def test_circle_area(self):
        assert evaluate("π*2^2") == pytest.approx(math.pi * 4)

class TestErrors:
    def test_empty(self):
        with pytest.raises(ValueError):
            evaluate("")

    def test_unclosed_paren(self):
        with pytest.raises(ValueError):
            evaluate("(2+3")

    def test_trailing_operator(self):
        with pytest.raises(ValueError):
            evaluate("2+")

    def test_double_operator(self):
        with pytest.raises(ValueError):
            evaluate("2**3")

    def test_unknown_function(self):
        with pytest.raises(ValueError):
            evaluate("foo(1)")

    def test_trailing_garbage(self):
        with pytest.raises(ValueError):
            evaluate("2 3")

    def test_division_by_zero(self):
        with pytest.raises(ZeroDivisionError):
            evaluate("1/0")

    def test_sqrt_of_negative(self):
        with pytest.raises(ValueError):
            evaluate("√-4")