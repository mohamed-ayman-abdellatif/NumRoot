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
    "log": math.log,  # natural log by default, or log(x, base) for any base
    "ln": math.log,   # alias so users can write ln(x)
    "sqrt": math.sqrt,
    "abs": abs,
    "pi": math.pi,
    "e": math.e,
}


def convert_log_bases(expr):
    """Convert 'log<base>(arg)' like 'log2(x)' or 'log3(x+1)' into 'log(arg, base)'."""
    result = []
    i = 0
    length = len(expr)

    while i < length:
        # Check for 'log' that is not in the middle of another word.
        if expr.startswith("log", i) and (i == 0 or not expr[i - 1].isalpha()):
            # Read the base digits right after 'log' (e.g. '2', '3', '10', or '2.5').
            j = i + 3
            while j < length and (expr[j].isdigit() or expr[j] == "."):
                j += 1

            base = expr[i + 3:j]
            valid_base = base.replace(".", "", 1).isdigit()

            # Rewrite only if a valid base is followed directly by '('.
            if valid_base and j < length and expr[j] == "(":
                # Find the matching closing ')' using a parentheses depth counter.
                depth = 1
                k = j + 1
                while k < length and depth > 0:
                    if expr[k] == "(":
                        depth += 1
                    elif expr[k] == ")":
                        depth -= 1
                    k += 1

                if depth == 0:
                    # Also convert any nested logs inside the parentheses.
                    inner = convert_log_bases(expr[j + 1:k - 1])
                    result.append("log(" + inner + ", " + base + ")")
                    i = k
                    continue

        result.append(expr[i])
        i += 1

    return "".join(result)


def add_implicit_multiplication(expr):
    """Insert '*' where multiplication is implied, e.g. '2x' -> '2*x'."""
    result = []
    length = len(expr)

    for i in range(length):
        current = expr[i]
        result.append(current)

        # No next character to compare at the end of the string.
        if i + 1 >= length:
            continue

        next_char = expr[i + 1]
        needs_star = False

        # Case 1: Digit followed by a letter or '(' -> 2x, 3sin(x), 2(x+1)
        if current.isdigit() and (next_char.isalpha() or next_char == "("):
            needs_star = True

        # Case 2: ')' followed by a number, letter, or '(' -> (x+1)x, (x+1)(x-1)
        elif current == ")" and (next_char.isalnum() or next_char == "("):
            needs_star = True

        # Case 3: Standalone 'x' followed by '(' -> x(x+1)
        elif current == "x" and next_char == "(":
            if i == 0 or not expr[i - 1].isalpha():
                needs_star = True

        if needs_star:
            result.append("*")

    return "".join(result)


def make_function(expr_str):
    """Convert an equation string like 'x^3 - 2x - 5' into a callable f(x)."""
    # Reject non-string or blank input before trying to parse.
    if not isinstance(expr_str, str) or not expr_str.strip():
        raise ValueError("Equation cannot be empty.")

    # Users type '^' for powers, while Python uses '**' ('^' is bitwise XOR).
    expr = expr_str.strip().lower().replace("^", "**")

    # Turn 'log2(x)', 'log3(x)', 'log10(x)', etc. into 'log(x, 2)', 'log(x, 3)', 'log(x, 10)'.
    expr = convert_log_bases(expr)

    # Turn implicit multiplication like '2x' or '2(x+1)' into '2*x' or '2*(x+1)'.
    expr = add_implicit_multiplication(expr)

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
    f1 = make_function("x^3 - 2x - 5")
    print("f1(2) =", f1(2))

    f2 = make_function("log2(x) + log3(x + 1) + log10(100)")
    print("log2(8) + log3(9) + log10(100) =", f2(8))

    f3 = make_function("2log5(25) + log3(log2(8))")
    print("2log5(25) + log3(log2(8)) =", f3(0))

    # Confirm invalid equations raise clear ValueErrors.
    for bad in ["", "x^^2", "foo(x)", "x + y", "log2(x"]:
        try:
            make_function(bad)
        except ValueError as err:
            print(f"Caught expected error for {bad!r}: {err}")
