"""Safe calculator tool for arithmetic expressions."""

import ast
import operator
from typing import Any

from langchain_core.tools import tool

from app.logging import get_logger

logger = get_logger(__name__)

_OPERATORS: dict[type, Any] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def _eval_node(node: ast.AST) -> float:
    """Safely evaluate a restricted AST node (numbers and basic math only)."""
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPERATORS:
        return _OPERATORS[type(node.op)](_eval_node(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _OPERATORS:
        return _OPERATORS[type(node.op)](_eval_node(node.left), _eval_node(node.right))
    raise ValueError(f"Unsupported expression: {ast.dump(node)}")


def safe_eval(expression: str) -> float:
    """Parse and evaluate a math expression without using eval()."""
    tree = ast.parse(expression.strip(), mode="eval")
    return _eval_node(tree.body)


@tool
def calculator(expression: str) -> str:
    """Evaluate a mathematical expression. Supports +, -, *, /, //, %, ** and parentheses.

    Args:
        expression: A math expression such as '(2 + 3) * 4' or 'sqrt is NOT supported'.
    """
    try:
        result = safe_eval(expression)
        logger.info("calculator_used", expression=expression, result=result)
        return str(result)
    except Exception as exc:
        logger.warning("calculator_error", expression=expression, error=str(exc))
        return f"Error evaluating expression: {exc}"
