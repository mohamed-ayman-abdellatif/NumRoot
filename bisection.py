from solver_utils import is_underflow_plateau, make_result, opposite_signs


def bisection(f, a, b, tol, max_iter, error_given=None):
    headers = ["Iter", "a", "b", "p", "f(p)", "Error"]
    if max_iter <= 0:
        return make_result(headers, error_message="Maximum iterations must be greater than 0")
    error_given = tol if error_given is None else error_given

    fa, fb = f(a), f(b)
    if fa == 0.0 and not is_underflow_plateau(f, a):
        return make_result(headers, root=a, f_root=fa, converged=True)
    if fb == 0.0 and not is_underflow_plateau(f, b):
        return make_result(headers, root=b, f_root=fb, converged=True)
    if not opposite_signs(fa, fb):
        return make_result(headers, error_message="Invalid interval: f(a) and f(b) must have opposite signs")

    rows, previous_p, init_scale = [], None, max(abs(fa), abs(fb), 1.0)
    p, fp = a, fa
    for step in range(1, max_iter + 1):
        p = (a + b) / 2.0
        fp = f(p)
        error = None if previous_p is None else abs(p - previous_p)
        rows.append([step, a, b, p, fp, error])

        if fp == 0.0 and not is_underflow_plateau(f, p):
            return make_result(headers, root=p, f_root=fp, iterations=step, converged=True, rows=rows)
        if error is not None and error <= error_given:
            if abs(fp) > max(1e3, init_scale * 100.0):
                return make_result(headers, iterations=step, rows=rows, error_message="Discontinuity or vertical asymptote detected in interval")
            return make_result(headers, root=p, f_root=fp, iterations=step, converged=True, rows=rows)

        if opposite_signs(fa, fp):
            b, fb = p, fp
        else:
            a, fa = p, fp
        previous_p = p

    return make_result(headers, root=p, f_root=fp, iterations=max_iter, rows=rows, error_message="Maximum iterations reached without convergence")
