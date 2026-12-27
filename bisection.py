def bisection(f, a, b, tol, max_iter, error_given=None):

    if max_iter <= 0:
        raise ValueError("iterations must be greater than 0")

    if error_given is None:
        error_given = tol

    headers = ["Iter", "a", "b", "p", "f(p)", "Error"]

    if f(a) == 0:
        return {
            "root": a,
            "f_root": f(a),
            "iterations": 0,
            "converged": True,
            "headers": headers,
            "rows": [],
            "error_message": None
        }

    if f(b) == 0:
        return {
            "root": b,
            "f_root": f(b),
            "iterations": 0,
            "converged": True,
            "headers": headers,
            "rows": [],
            "error_message": None
        }

    if f(a) * f(b) > 0:
        return {
            "root": None,
            "f_root": None,
            "iterations": 0,
            "converged": False,
            "headers": headers,
            "rows": [],
            "error_message": "Invalid interval: f(a) and f(b) must have opposite signs"
        }

    rows = []
    previous_p = None

    for i in range(1, max_iter + 1):

        p = (a + b) / 2

        if previous_p is None:
            error = None
        else:
            error = abs(p - previous_p)

        rows.append([
            i, a, b, p, f(p), error
        ])

        if abs(f(p)) <= tol:
            return {
                "root": p,
                "f_root": f(p),
                "iterations": i,
                "converged": True,
                "headers": headers,
                "rows": rows,
                "error_message": None
            }

        if error is not None and error <= error_given:
            return {
                "root": p,
                "f_root": f(p),
                "iterations": i,
                "converged": True,
                "headers": headers,
                "rows": rows,
                "error_message": None
            }

        if f(a) * f(p) < 0:
            b = p
        else:
            a = p

        previous_p = p

    return {
        "root": p,
        "f_root": f(p),
        "iterations": max_iter,
        "converged": False,
        "headers": headers,
        "rows": rows,
        "error_message": "Maximum iterations reached without convergence"
    }
