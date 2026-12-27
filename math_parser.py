import math

# Whitelist of math functions and constants the user is allowed to type.
# Anything outside this dict (and the variable "x") will be rejected.
ALLOWED_MATH = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "sinh": math.sinh,
    "cosh": math.cosh,
    "tanh": math.tanh,
    "exp": math.exp,
    "log": math.log,      # natural log (base e)
    "ln": math.log,       # alias so users can write ln(x)
    "log10": math.log10,  # base-10 log
    "sqrt": math.sqrt,
    "abs": abs,
    "pi": math.pi,
    "e": math.e,
}


def make_function(expr_str):
    """Convert an equation string like 'x^3 - 2*x - 5' into a callable f(x)."""
    # Reject non-string or blank input before trying to parse.
    if not isinstance(expr_str, str) or not expr_str.strip():
        raise ValueError("Equation cannot be empty.")

    # Users type '^' for powers, while Python uses '**' ('^' is bitwise XOR).
    expr = expr_str.strip().replace("^", "**")

    # Compile once in 'eval' mode to catch syntax errors and disallow statements.
    try:
        code = compile(expr, "<equation>", "eval")
    except SyntaxError as exc:
        raise ValueError(f"Invalid syntax in equation: {expr_str}") from exc

    # Verify every variable/function name in the expression is in the whitelist.
    allowed_names = set(ALLOWED_MATH.keys()) | {"x"}
    for name in code.co_names:
        if name not in allowed_names:
            raise ValueError(f"Unknown function or variable: '{name}'")

    def f(x):
        # Copy the whitelist and bind the current value of x.
        env = dict(ALLOWED_MATH)
        env["x"] = float(x)

        # Disable Python's built-ins so eval can only use our whitelisted names.
        try:
            result = eval(code, {"__builtins__": {}}, env)
        except ZeroDivisionError as exc:
            raise ValueError(f"Division by zero at x = {x}") from exc
        except (TypeError, OverflowError, ValueError) as exc:
            raise ValueError(f"Cannot evaluate equation at x = {x}: {exc}") from exc

        # Reject booleans (bool is a subclass of int), complex numbers, NaN, and inf.
        if isinstance(result, bool) or not isinstance(result, (int, float)) or not math.isfinite(result):
            raise ValueError(f"Function is undefined at x = {x}")

        return float(result)

    return f


if __name__ == "__main__":
    # Quick standalone checks for valid equations.
    f1 = make_function("x^3 - 2*x - 5")
    print("f1(2) =", f1(2))

    f2 = make_function("cos(x) - x")
    print("f2(0) =", f2(0))

    f3 = make_function("exp(-x) - x")
    print("f3(0) =", f3(0))

    # Confirm invalid equations raise clear ValueErrors.
    for bad in ["", "x^^2", "foo(x)", "x + y"]:
        try:
            make_function(bad)
        except ValueError as err:
            print(f"Caught expected error for {bad!r}: {err}")
