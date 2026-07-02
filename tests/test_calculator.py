"""Tests for the calculator tool."""

import pytest

from tools.calculator import calculator, safe_eval


class TestCalculator:
    def test_safe_eval_basic(self):
        assert safe_eval("2 + 3") == 5.0
        assert safe_eval("(10 - 2) * 3") == 24.0
        assert safe_eval("2 ** 10") == 1024.0

    def test_safe_eval_rejects_invalid(self):
        with pytest.raises(ValueError):
            safe_eval("__import__('os')")

    def test_calculator_tool(self):
        result = calculator.invoke({"expression": "(2 + 3) * 4"})
        assert result == "20.0"

    def test_calculator_tool_error(self):
        result = calculator.invoke({"expression": "import os"})
        assert "Error" in result
