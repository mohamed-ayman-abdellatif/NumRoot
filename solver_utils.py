import math


def make_result(headers, root=None, f_root=None, iterations=0, converged=False, rows=None, error_message=None):
    """Build the standardized solver result dictionary shared across all four methods."""
    return {
        "root": root, "f_root": f_root, "iterations": iterations,
        "converged": converged, "headers": headers,
        "rows": [] if rows is None else rows, "error_message": error_message,
    }


def opposite_signs(a, b):
    """Compare signs without multiplying (avoids float64 underflow like 1e-209 * 1e-209 -> 0.0)."""
    return (a > 0.0 and b < 0.0) or (a < 0.0 and b > 0.0)


def same_sign(a, b):
    return (a > 0.0 and b > 0.0) or (a < 0.0 and b < 0.0)


def safe_eval(f, x):
    try:
        y = f(x)
        return float(y) if math.isfinite(y) else None
    except Exception:
        return None


def is_underflow_plateau(f, x):
    """Detect f(x) == 0 caused by float64 underflow on a flat asymptote."""
    d = max(abs(x) * 1e-5, 1e-4)
    return safe_eval(f, x - d) == 0.0 and safe_eval(f, x + d) == 0.0


def is_genuine_root(f, x, tol):
    """Verify x sits at a sign-change, even-multiplicity tangent, or boundary root (not an asymptote)."""
    fx = safe_eval(f, x)
    if fx is None:
        return False

    base_d = max(tol * 4.0, abs(x) * 1e-6, 1e-5)
    for scale in (1.0, 10.0, 100.0):
        d = base_d * scale
        fl, fr = safe_eval(f, x - d), safe_eval(f, x + d)
        if fl is None and fr is None:
            return scale == 1.0 and fx == 0.0
        if fl is None or fr is None:
            neighbor = fr if fl is None else fl
            if abs(neighbor) > abs(fx) * 2.0 and abs(neighbor) > 0.0:
                return True
            continue
        if opposite_signs(fl, fr):
            return True
        if abs(fl) > abs(fx) * 2.0 and abs(fr) > abs(fx) * 2.0 and abs(fl) > 0.0 and abs(fr) > 0.0:
            return True
    return False
