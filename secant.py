
def secant(f, x0, x1, tol, max_iter):

    headers = ["Iter", "a", "b", "xr", "f(xr)", "Error"]
    rows = []
    previous_p = None
    iter = 0

    while iter < max_iter:
        iter += 1

        if f(x1) - f(x0) == 0:
            return {
                "root": None,
                "f_root": None,
                "iterations": iter,
                "converged": False,
                "headers": headers,
                "rows": rows,
                "error_message": "Division by zero not possible"
            }

        p = x1 - (f(x1) * (x1 - x0)) / (f(x1) - f(x0))

        if previous_p is None:
            error = None
        else:
            error = abs(p - previous_p)

        rows.append([iter, x0, x1, p, f(p), error])
        previous_p = p

        if abs(f(p)) <= tol:
            return {
                "root": p,
                "f_root": f(p),
                "iterations": iter,
                "converged": True,
                "headers": headers,
                "rows": rows,
                "error_message": None
            }

        x0 = x1
        x1 = p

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
