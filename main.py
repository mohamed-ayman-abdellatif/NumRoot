import math

from bisection import bisection
from false_position import false_position
from gui import launch_app
from math_parser import make_function
from newton_raphson import newton_raphson
from plotter import plot_function
from secant import secant


def parse_float(raw_value, field_name):
    try:
        value = float(raw_value.strip())
    except ValueError as exc:
        raise ValueError(f"{field_name} must be a valid number.") from exc
    if not math.isfinite(value):
        raise ValueError(f"{field_name} must be a finite number.")
    return value


def parse_int(raw_value, field_name):
    try:
        return int(raw_value.strip())
    except ValueError as exc:
        raise ValueError(f"{field_name} must be a valid whole number.") from exc


def compute_plot_range(points, root):
    """Choose a balanced [x_min, x_max] window covering inputs and the found root."""
    values = [p for p in points if math.isfinite(p)]
    if root is not None and math.isfinite(root):
        values.append(root)

    lo = min(values)
    hi = max(values)
    span = hi - lo
    pad = 3.0 if span < 1e-9 else max(span * 0.25, 1.0)
    return lo - pad, hi + pad


def solve(expr_str, method, param1_str, param2_str, tol_str, max_iter_str):
    """Validate inputs, run the selected numerical method, and build the plot Figure."""
    f = make_function(expr_str)
    tol = parse_float(tol_str, "Tolerance")
    max_iter = parse_int(max_iter_str, "Max Iterations")

    if tol <= 0:
        raise ValueError("Tolerance must be greater than 0.")
    if max_iter <= 0:
        raise ValueError("Max Iterations must be greater than 0.")

    if method == "Bisection":
        a = parse_float(param1_str, "a")
        b = parse_float(param2_str, "b")
        ref_points = [a, b]
        result = bisection(f, a, b, tol, tol, max_iter)
    elif method == "False Position":
        a = parse_float(param1_str, "a")
        b = parse_float(param2_str, "b")
        ref_points = [a, b]
        result = false_position(f, a, b, tol, max_iter)
    elif method == "Newton-Raphson":
        x0 = parse_float(param1_str, "x0")
        ref_points = [x0]
        result = newton_raphson(f, x0, tol, max_iter)
    elif method == "Secant":
        x0 = parse_float(param1_str, "x0")
        x1 = parse_float(param2_str, "x1")
        ref_points = [x0, x1]
        result = secant(f, x0, x1, tol, max_iter)
    else:
        raise ValueError(f"Unsupported method: {method}")

    x_min, x_max = compute_plot_range(ref_points, result["root"])
    fig = plot_function(f, result["root"], x_min, x_max, expr_str=expr_str)
    return result, fig


if __name__ == "__main__":
    launch_app(solve)
