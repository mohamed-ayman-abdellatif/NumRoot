import math

from math_parser import numerical_derivative
from solver_utils import is_genuine_root, make_result


def newton_raphson(f, x0, tol, max_iter):
    headers = ["Iter", "x", "f(x)", "f'(x)", "x_new", "Error"]
    if max_iter <= 0:
        return make_result(headers, error_message="Maximum iterations must be greater than 0")

    x = float(x0)
    fx = f(x)
    if fx == 0.0 and is_genuine_root(f, x, tol):
        return make_result(headers, root=x, f_root=fx, converged=True)

    rows, init_scale = [], max(abs(fx), 1.0)
    for step in range(1, max_iter + 1):
        derivative = numerical_derivative(f, x)
        if abs(derivative) <= 1e-300 or abs(derivative) < 1e-14 * abs(fx):
            return make_result(headers, iterations=step - 1, rows=rows, error_message="Derivative approached zero — function is flat or has no real root here")

        x_new = x - (fx / derivative)
        if not math.isfinite(x_new):
            return make_result(headers, iterations=step - 1, rows=rows, error_message="Iteration diverged to an infinite value")

        error = abs(x_new - x)
        rows.append([step, x, fx, derivative, x_new, error])
        fx_new = f(x_new)
        if fx_new == 0.0 or (error <= tol and (abs(fx_new) <= tol or abs(fx_new) <= 1e-12 * init_scale)):
            if is_genuine_root(f, x_new, tol):
                return make_result(headers, root=x_new, f_root=fx_new, iterations=step, converged=True, rows=rows)
            return make_result(headers, iterations=step, rows=rows, error_message="Stalled on a flat region or asymptote — no real root found here")
        x, fx = x_new, fx_new

    return make_result(headers, root=x, f_root=fx, iterations=max_iter, rows=rows, error_message="Maximum iterations reached without convergence")
