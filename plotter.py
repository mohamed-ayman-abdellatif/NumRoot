import math
from matplotlib.figure import Figure


def choose_plot_range(points_of_interest, root=None):
    """Pick a clean [x_min, x_max] viewing window covering initial guesses and the root."""
    values = []
    for val in points_of_interest:
        if val is not None and math.isfinite(val):
            values.append(float(val))
    if root is not None and math.isfinite(root):
        values.append(float(root))

    if not values:
        return -10.0, 10.0

    low = min(values)
    high = max(values)
    span = high - low

    # Ensure enough horizontal context around a single guess (e.g., Newton-Raphson x0)
    padding = max(2.0, span * 0.45)
    return low - padding, high + padding


def plot_function(
    f,
    root=None,
    x_min=-10.0,
    x_max=10.0,
    expr_str="",
    guesses=None,
    is_bracket=False,
    num_points=600,
    dpi=100,
):
    """
    Create and return a clean Matplotlib Figure showing f(x), the y=0 axis,
    optional initial bracket/guess guides, and a highlighted root marker.
    """
    fig = Figure(figsize=(6.8, 3.1), dpi=dpi, facecolor="#ffffff", layout="constrained")
    ax = fig.add_subplot(111)
    ax.set_facecolor("#ffffff")

    if x_min >= x_max:
        x_min, x_max = x_min - 5.0, x_max + 5.0

    step = (x_max - x_min) / (num_points - 1)
    xs = [x_min + i * step for i in range(num_points)]
    ys = []

    for x in xs:
        try:
            y = f(x)
            ys.append(y if math.isfinite(y) else float("nan"))
        except Exception:
            ys.append(float("nan"))

    # Break huge spikes across vertical asymptotes (e.g., 1/x or tan(x))
    finite_ys = sorted(abs(y) for y in ys if math.isfinite(y))
    if finite_ys:
        median_mag = finite_ys[len(finite_ys) // 2]
        clip_limit = max(50.0, median_mag * 25.0)
        ys = [y if (math.isfinite(y) and abs(y) <= clip_limit) else float("nan") for y in ys]

    # Subtle shaded bracket [a, b] when using a bracketing method
    if is_bracket and guesses and len(guesses) == 2:
        g_low, g_high = sorted(guesses)
        ax.axvspan(g_low, g_high, color="#eff6ff", alpha=0.7, zorder=0, label=f"Bracket [{g_low:g}, {g_high:g}]")
        ax.axvline(g_low, color="#93c5fd", linewidth=1.0, linestyle=":", zorder=1)
        ax.axvline(g_high, color="#93c5fd", linewidth=1.0, linestyle=":", zorder=1)

    # Reference axes
    ax.axhline(0, color="#64748b", linewidth=1.1, linestyle="--", zorder=1)
    if x_min <= 0 <= x_max:
        ax.axvline(0, color="#e2e8f0", linewidth=0.9, zorder=1)

    # Main function curve
    curve_label = f"f(x) = {expr_str}" if expr_str else "f(x)"
    ax.plot(xs, ys, color="#1d4ed8", linewidth=2.1, label=curve_label, zorder=3)

    # Highlight the found root
    if root is not None and math.isfinite(root):
        try:
            y_root = f(root)
            if not math.isfinite(y_root):
                y_root = 0.0
        except Exception:
            y_root = 0.0

        ax.scatter(
            [root],
            [y_root],
            color="#dc2626",
            edgecolors="#ffffff",
            linewidths=1.5,
            s=68,
            zorder=5,
            label=f"Root ≈ {root:.6f}",
        )

        # Keep annotation inside the plot by shifting left if root is near the right edge
        mid_x = (x_min + x_max) / 2.0
        offset_x = -12 if root > mid_x else 12
        align_x = "right" if root > mid_x else "left"
        ax.annotate(
            f"x ≈ {root:.5f}",
            xy=(root, y_root),
            xytext=(offset_x, 14),
            textcoords="offset points",
            ha=align_x,
            fontsize=8.5,
            fontweight="bold",
            color="#991b1b",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#fef2f2", edgecolor="#fca5a5", linewidth=0.9),
            arrowprops=dict(arrowstyle="-", color="#fca5a5", linewidth=0.9),
            zorder=6,
        )

    # Modern scientific plot chrome: remove top/right spines, soft muted ticks
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#cbd5e1")
    ax.spines["bottom"].set_color("#cbd5e1")
    ax.tick_params(colors="#475569", labelsize=8.5)

    ax.set_title(f"Plot of {curve_label}", loc="left", fontsize=9.5, fontweight="bold", color="#0f172a", pad=6)
    ax.set_xlabel("x", fontsize=8.5, color="#475569")
    ax.set_ylabel("f(x)", fontsize=8.5, color="#475569")
    ax.grid(True, linestyle=":", color="#e2e8f0", linewidth=0.8, zorder=0)
    ax.legend(
        loc="best",
        fontsize=8,
        handlelength=1.6,
        frameon=True,
        facecolor="#ffffff",
        edgecolor="#e2e8f0",
        framealpha=0.92,
    )

    return fig
