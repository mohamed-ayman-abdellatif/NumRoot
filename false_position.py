from solver_utils import is_underflow_plateau, make_result, opposite_signs


def false_position(f, a, b, tol, max_iter):
    headers = ["Iter", "a", "b", "xr", "f(xr)", "Error"]
    if max_iter <= 0:
        return make_result(headers, error_message="Maximum iterations must be greater than 0")

    fa, fb = f(a), f(b)
    if fa == 0.0 and not is_underflow_plateau(f, a):
        return make_result(headers, root=a, f_root=fa, converged=True)
    if fb == 0.0 and not is_underflow_plateau(f, b):
        return make_result(headers, root=b, f_root=fb, converged=True)
    if not opposite_signs(fa, fb):
        return make_result(headers, error_message="Invalid values for a and b: f(a) and f(b) must have opposite signs")

    rows, previous_p, init_scale = [], None, max(abs(fa), abs(fb), 1.0)
    p, fp = a, fa
    for step in range(1, max_iter + 1):
        denom = fb - fa
        if abs(denom) <= 1e-300:
            return make_result(headers, iterations=step, rows=rows, error_message="Division by zero not possible")

        p = b - (fb * (b - a)) / denom
        fp = f(p)
        error = None if previous_p is None else abs(p - previous_p)
        rows.append([step, a, b, p, fp, error])
        previous_p = p

        if fp == 0.0 and not is_underflow_plateau(f, p):
            return make_result(headers, root=p, f_root=fp, iterations=step, converged=True, rows=rows)
        if error is not None and error <= tol and (abs(fp) <= tol or abs(fp) <= 1e-12 * init_scale):
            if abs(fp) > max(1e3, init_scale * 100.0):
                return make_result(headers, iterations=step, rows=rows, error_message="Discontinuity or vertical asymptote detected in interval")
            return make_result(headers, root=p, f_root=fp, iterations=step, converged=True, rows=rows)

        if opposite_signs(fa, fp):
            b, fb = p, fp
        else:
            a, fa = p, fp

    return make_result(headers, root=p, f_root=fp, iterations=max_iter, rows=rows, error_message="Maximum number of iterations reached")
