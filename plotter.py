import math
from matplotlib.figure import Figure


def plot_function(f, root, x_min, x_max, num_points=400, expr_str=None):
    """Plot f(x) over [x_min, x_max], highlight the root, and return a Figure."""
    if x_min >= x_max:
        raise ValueError("x_min must be less than x_max.")
    if num_points < 2:
        raise ValueError("num_points must be at least 2.")

    # Sample evenly spaced x values and evaluate f(x) safely at each point.
    step = (x_max - x_min) / (num_points - 1)
    xs = []
    ys = []

    for i in range(num_points):
        x = x_min + i * step
        xs.append(x)
        try:
            y = float(f(x))
            ys.append(y if math.isfinite(y) else float("nan"))
        except (ValueError, ZeroDivisionError, OverflowError):
            # NaN creates a clean gap in the curve where f(x) is undefined.
            ys.append(float("nan"))

    # Use Figure directly (not pyplot) so embedding in Tkinter stays clean and leak-free.
    fig = Figure(figsize=(6, 4), dpi=100)
    ax = fig.add_subplot(111)

    curve_label = f"f(x) = {expr_str}" if expr_str else "f(x)"
    ax.plot(xs, ys, color="#1f77b4", linewidth=2, label=curve_label)

    # Reference axes: y = 0 (where roots lie) and x = 0.
    ax.axhline(0, color="black", linewidth=0.9, linestyle="--")
    ax.axvline(0, color="gray", linewidth=0.6, linestyle=":")

    # Highlight the found root on the curve if a valid root exists.
    if root is not None and math.isfinite(root):
        try:
            y_root = float(f(root))
            if not math.isfinite(y_root):
                y_root = 0.0
        except (ValueError, ZeroDivisionError, OverflowError):
            y_root = 0.0

        ax.scatter(
            [root],
            [y_root],
            color="red",
            s=60,
            zorder=5,  # Keep the root marker above the curve and grid lines.
            label=f"Root ≈ {root:.6g}",
        )

    ax.set_title(f"Graph of f(x) = {expr_str}" if expr_str else "Function Graph and Root")
    ax.set_xlabel("x")
    ax.set_ylabel("f(x)")
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend()
    fig.tight_layout()

    return fig


if __name__ == "__main__":
    from math_parser import make_function

    # Test with a standard polynomial and a function that has undefined values (sqrt).
    f1 = make_function("x^3 - 2*x - 5")
    fig1 = plot_function(f1, root=2.094551, x_min=-1, x_max=4, expr_str="x^3 - 2*x - 5")
    print("Created polynomial figure:", fig1)

    f2 = make_function("sqrt(x) - 2")
    fig2 = plot_function(f2, root=4.0, x_min=-2, x_max=6, expr_str="sqrt(x) - 2")
    print("Created sqrt figure (with negative x gap):", fig2)
