import ast
import math
import operator
import re

ALLOWED_FUNCS = {
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "asin": math.asin, "acos": math.acos, "atan": math.atan,
    "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
    "exp": math.exp, "log": math.log, "ln": math.log,
    "log10": math.log10, "log2": math.log2, "sqrt": math.sqrt,
    "abs": abs, "fabs": math.fabs, "pow": pow,
}
ALLOWED_CONSTS = {"pi": math.pi, "e": math.e}
ALLOWED_NAMES = {**ALLOWED_FUNCS, **ALLOWED_CONSTS}

_BIN_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub,
    ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Pow: operator.pow,
}
_UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def preprocess_expression(expr_str):
    """Normalize a user-typed equation string into valid Python math syntax."""
    if not isinstance(expr_str, str) or not expr_str.strip():
        raise ValueError("Please enter an equation for f(x).")

    expr = re.sub(r"^(?:f\s*\(\s*x\s*\)|y)\s*=\s*", "", expr_str.strip(), flags=re.IGNORECASE)
    if not expr:
        raise ValueError("Please enter an equation after '='.")

    expr = expr.replace("^", "**")
    # Implicit multiplication without breaking log10(x)/log2(x) or scientific notation (1e-5)
    expr = re.sub(r"(?<![A-Za-z0-9_])(\d+(?:\.\d+)?)([a-df-zA-DF-Z(])", r"\1*\2", expr)
    expr = re.sub(r"(?<![A-Za-z0-9_])(\d+(?:\.\d+)?)([eE])(?![+-]?\d)", r"\1*\2", expr)
    expr = re.sub(r"(\))([0-9a-zA-Z(])", r"\1*\2", expr)
    return re.sub(r"(?<![A-Za-z0-9_])x\s*\(", "x*(", expr)


def _validate_ast(node):
    """Ensure the AST contains only safe, allowlisted mathematical operations."""
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ValueError("Only numeric constants are allowed in equations.")
        return
    if isinstance(node, ast.Name):
        if node.id == "x" or node.id in ALLOWED_CONSTS:
            return
        if node.id in ALLOWED_FUNCS:
            raise ValueError(f"Function '{node.id}' must be called with parentheses, e.g. {node.id}(x).")
        raise ValueError(
            f"Unknown symbol in equation: '{node.id}'. "
            "Use 'x' and standard math functions like sin(x), cos(x), exp(x), sqrt(x), ln(x), log10(x)."
        )
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        _validate_ast(node.operand)
        return
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
        _validate_ast(node.left)
        _validate_ast(node.right)
        return
    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in ALLOWED_FUNCS:
            raise ValueError("Only standard math function calls are allowed.")
        if node.keywords or not node.args:
            raise ValueError(f"Invalid arguments for '{node.func.id}'.")
        for arg in node.args:
            _validate_ast(arg)
        return
    raise ValueError("Unsupported expression syntax. Use standard math operators and functions.")


def _eval_node(node, x_val):
    """Evaluate a validated math AST node in float arithmetic (no eval, no bigint DoS)."""
    if isinstance(node, ast.Constant):
        return float(node.value)
    if isinstance(node, ast.Name):
        return x_val if node.id == "x" else ALLOWED_CONSTS[node.id]
    if isinstance(node, ast.UnaryOp):
        return _UNARY_OPS[type(node.op)](_eval_node(node.operand, x_val))
    if isinstance(node, ast.BinOp):
        return _BIN_OPS[type(node.op)](_eval_node(node.left, x_val), _eval_node(node.right, x_val))
    return ALLOWED_FUNCS[node.func.id](*(_eval_node(arg, x_val) for arg in node.args))


def make_function(expr_str):
    """Convert an equation string into a safe callable f(x); raises ValueError if invalid."""
    clean_expr = preprocess_expression(expr_str)
    try:
        tree = ast.parse(clean_expr, mode="eval").body
    except SyntaxError as exc:
        raise ValueError(f"Invalid equation syntax: '{expr_str}'") from exc
    _validate_ast(tree)

    def f(x):
        result = _eval_node(tree, float(x))
        if isinstance(result, complex):
            raise ValueError(f"Equation produced a complex number at x = {x}.")
        value = float(result)
        if not math.isfinite(value):
            raise ValueError(f"Equation is undefined or infinite at x = {x}.")
        return value

    return f


def numerical_derivative(f, x, h=1e-6):
    """Estimate f'(x) using the central difference formula."""
    return (f(x + h) - f(x - h)) / (2.0 * h)
