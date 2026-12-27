def central_difference(f, x):
    h = 0.000001

    derivative = (f(x + h) - f(x - h)) / (2 * h)

    return derivative


def newton_raphson(f, x0, tol, max_iter):

    if max_iter <= 0:
        raise ValueError("iterations must be greater than 0")

    x = x0
    rows = []
    headers = ["Iter", "x", "f(x)", "f'(x)", "x_new", "Error"]

    if abs(f(x)) <= tol:
        return {
            "root": x,
            "f_root": f(x),
            "iterations": 0,
            "converged": True,
            "headers": headers,
            "rows": rows,
            "error_message": None
        }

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
