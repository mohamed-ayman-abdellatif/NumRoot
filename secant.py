import math

from solver_utils import is_genuine_root, make_result


def secant(f, x0, x1, tol, max_iter):
    headers = ["Iter", "x0", "x1", "xr", "f(xr)", "Error"]
    if max_iter <= 0:
        return make_result(headers, error_message="Maximum iterations must be greater than 0")

    x0, x1 = float(x0), float(x1)
    fx0, fx1 = f(x0), f(x1)
    if fx0 == 0.0 and is_genuine_root(f, x0, tol):
        return make_result(headers, root=x0, f_root=fx0, converged=True)
    if fx1 == 0.0 and is_genuine_root(f, x1, tol):
        return make_result(headers, root=x1, f_root=fx1, converged=True)

    rows, previous_p, init_scale = [], None, max(abs(fx0), abs(fx1), 1.0)
    p, fp = x1, fx1
    for step in range(1, max_iter + 1):
        denom = fx1 - fx0
        if abs(denom) <= 1e-300 or abs(denom) < 1e-14 * max(abs(fx0), abs(fx1)):
            return make_result(headers, iterations=step, rows=rows, error_message="Division by zero not possible")

        p = x1 - (fx1 * (x1 - x0)) / denom
        if not math.isfinite(p):
            return make_result(headers, iterations=step, rows=rows, error_message="Iteration diverged to an infinite value")

        fp = f(p)
        error = None if previous_p is None else abs(p - previous_p)
        rows.append([step, x0, x1, p, fp, error])
        previous_p = p

        if fp == 0.0 or (error is not None and error <= tol and (abs(fp) <= tol or abs(fp) <= 1e-12 * init_scale)):
            if is_genuine_root(f, p, tol):
                return make_result(headers, root=p, f_root=fp, iterations=step, converged=True, rows=rows)
            return make_result(headers, iterations=step, rows=rows, error_message="Stalled on a flat region or asymptote — no real root found here")
        x0, fx0, x1, fx1 = x1, fx1, p, fp

    return make_result(headers, root=p, f_root=fp, iterations=max_iter, rows=rows, error_message="Maximum number of iterations reached")
