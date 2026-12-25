def false_position(f, a, b, tol, max_iter):

    headers = ["Iter", "a", "b", "xr", "f(xr)", "Error"]
    rows = []
    previous_p = None
    iter = 0

    if f(a) == 0:
        return {
            "root": a,
            "f_root": f(a),
            "iterations": 0,
            "converged": True,
            "headers": headers,
            "rows": rows,
            "error_message": None
        }

    if f(b) == 0:
        return {
            "root": b,
            "f_root": f(b),
            "iterations": 0,
            "converged": True,
            "headers": headers,
            "rows": rows,
            "error_message": None
        }

    if f(a) * f(b) >= 0:
        return {
            "root": None,
            "f_root": None,
            "iterations": 0,
            "converged": False,
            "headers": headers,
            "rows": rows,
            "error_message": "Invalid values for a and b"
        }

    while iter < max_iter:
        iter += 1

        if f(b) - f(a) == 0:
            return {
                "root": None,
                "f_root": None,
                "iterations": iter,
                "converged": False,
                "headers": headers,
                "rows": rows,
                "error_message": "Division by zero not possible"
            }

        p = b - (f(b) * (b - a)) / (f(b) - f(a))

        if previous_p is None:
            error = None
        else:
            error = abs(p - previous_p)

        rows.append([iter, a, b, p, f(p), error])
        previous_p = p

        if 0 <= f(p) <= tol:
            return {
                "root": p,
                "f_root": f(p),
                "iterations": iter,
                "converged": True,
                "headers": headers,
                "rows": rows,
                "error_message": None
            }

        if f(a) * f(p) < 0:
            b = p
        else:
            a = p

    return {
        "root": p,
        "f_root": f(p),
        "iterations": iter,
        "converged": False,
        "headers": headers,
        "rows": rows,
        "error_message": "Maximum number of iterations reached"
    }


if __name__ == "__main__":
    pass


