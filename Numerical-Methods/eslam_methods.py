def bisection(f, a, b, tol, error_given, max_iter):
    

    if max_iter <= 0:
        raise ValueError("iterations must be greater than 0")

    headers = ["Iter", "a", "b", "p", "f(p)", "Error"]

    if f(a) == 0:
        return {
            "root": a,
            "f_root": f(a),
            "iterations": 0,
            "converged": True,
            "headers": ["Iter", "a", "b", "p", "f(p)", "Error"],
            "rows": [],
            "error_message": None
        }

    if f(b) == 0:
        return {
            "root": b,
            "f_root": f(b),
            "iterations": 0,
            "converged": True,
            "headers": ["Iter", "a", "b", "p", "f(p)", "Error"],
            "rows": [],
            "error_message": None
        }

    if f(a) * f(b) > 0:
        raise ValueError("Invalid interval")

   
    rows = []
    headers = ["Iter", "a", "b", "p", "f(p)", "Error"]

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


def central_difference(f, x):
    h = 0.000001

    derivative = (f(x + h) - f(x - h)) / (2 * h)

    return derivative

def newton_raphson(f, x0, tol, max_iter):

    

    x = x0
    rows = []
    headers = ["Iter", "x", "f(x)", "f'(x)", "x_new", "Error"]

    for i in range(1, max_iter + 1):

        derivative = central_difference(f, x)

        if abs(derivative) < 1e-12:
            return {
                "root": x,
                "f_root": f(x),
                "iterations": i - 1,
                "converged": False,
                "headers": headers,
                "rows": rows,
                "error_message": "Derivative is zero"
            }

        x_new = x - (f(x) / derivative)
        error = abs(x_new - x)

        rows.append([
            i, x, f(x), derivative, x_new, error
        ])

        if abs(f(x_new)) <= tol:
            return {
                "root": x_new,
                "f_root": f(x_new),
                "iterations": i,
                "converged": True,
                "headers": headers,
                "rows": rows,
                "error_message": None
            }

        x = x_new

    return {
        "root": x,
        "f_root": f(x),
        "iterations": max_iter,
        "converged": False,
        "headers": headers,
        "rows": rows,
        "error_message": "Maximum iterations reached without convergence"
    }