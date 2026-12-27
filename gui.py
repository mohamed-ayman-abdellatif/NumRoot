import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

from bisection import bisection
from false_position import false_position
from math_parser import make_function
from newton_raphson import newton_raphson
from plotter import choose_plot_range, plot_function
from secant import secant


# Single palette dictionary so every color across the GUI stays consistent
PALETTE = {
    "surface": "#ffffff",
    "sidebar_bg": "#f4f6f9",
    "strip_bg": "#f8fafc",
    "border": "#dce3ec",
    "input_border": "#cbd5e1",
    "text": "#0f172a",
    "text_secondary": "#475569",
    "text_muted": "#64748b",
    "accent": "#1d4ed8",
    "accent_hover": "#1e40af",
    "accent_tint": "#eff6ff",
    "accent_border": "#93c5fd",
    "chip_hover": "#e2e8f0",
    "row_alt": "#f8fafc",
    "success_bg": "#ecfdf5",
    "success_fg": "#047857",
    "success_border": "#a7f3d0",
    "warn_bg": "#fffbeb",
    "warn_fg": "#b45309",
    "warn_border": "#fde68a",
    "error_bg": "#fef2f2",
    "error_fg": "#b91c1c",
    "error_border": "#fecaca",
    "neutral_bg": "#e2e8f0",
    "neutral_fg": "#334155",
}

METHODS = ("Bisection", "False Position", "Newton-Raphson", "Secant")

METHOD_META = {
    "Bisection": {
        "hint": "Bracketing • Halves [a, b] each step; requires f(a)·f(b) < 0.",
        "p1": "a (Lower bound)",
        "p2": "b (Upper bound)",
        "two_inputs": True,
    },
    "False Position": {
        "hint": "Bracketing • Secant chord across [a, b]; requires f(a)·f(b) < 0.",
        "p1": "a (Lower bound)",
        "p2": "b (Upper bound)",
        "two_inputs": True,
    },
    "Newton-Raphson": {
        "hint": "Open • Tangent step from x0 using central-difference f'(x).",
        "p1": "x0 (Initial guess)",
        "p2": "",
        "two_inputs": False,
    },
    "Secant": {
        "hint": "Open • Estimates slope from two guesses x0 and x1.",
        "p1": "x0 (First guess)",
        "p2": "x1 (Second guess)",
        "two_inputs": True,
    },
}

PRESETS = [
    ("x^3 - 2*x - 5", "2", "3"),
    ("cos(x) - x", "0", "1"),
    ("exp(-x) - x", "0", "1"),
    ("x^2 - 4", "0", "3"),
]


class NumRootApp:
    """Main Tkinter GUI application for solving roots with 4 numerical methods."""

    def __init__(self, root):
        self.root = root
        self.root.title("NumRoot — Numerical Root Finder")

        # Measure real display DPI so geometry and spacing scale cleanly on 100%-250% displays
        self.dpi = float(self.root.winfo_fpixels("1i"))
        self.scale = max(1.0, self.dpi / 96.0)
        self.plot_dpi = max(100, min(170, int(round(self.dpi * 0.65))))

        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        win_w = min(self.px(1220), int(screen_w * 0.90))
        win_h = min(self.px(780), int(screen_h * 0.88))
        pos_x = max(20, (screen_w - win_w) // 2)
        pos_y = max(20, (screen_h - win_h) // 2)

        self.root.geometry(f"{win_w}x{win_h}+{pos_x}+{pos_y}")
        self.root.minsize(min(self.px(960), screen_w - 40), min(self.px(640), screen_h - 60))
        self.root.configure(bg=PALETTE["surface"])

        self.canvas_widget = None
        self.toolbar_widget = None
        self.method_buttons = {}

        self._configure_styles()
        self._build_layout()
        self._select_method(METHODS[0])
        self._show_empty_graph()

        # Keyboard shortcuts for fast operation
        self.root.bind("<Return>", lambda _event: self._solve())
        self.root.bind("<Escape>", lambda _event: self._clear())

    def px(self, logical_px):
        """Scale a logical pixel value (at 96 DPI) to the current display DPI."""
        return max(1, int(round(logical_px * self.scale)))

    def _configure_styles(self):
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        style.configure("TPanedwindow", background=PALETTE["border"])
        style.configure("Sash", sashthickness=self.px(4), gripcount=0)

        style.configure(
            "NumRoot.Treeview",
            background=PALETTE["surface"],
            fieldbackground=PALETTE["surface"],
            foreground=PALETTE["text"],
            rowheight=self.px(26),
            borderwidth=0,
            font=("Consolas", 9),
        )
        style.configure(
            "NumRoot.Treeview.Heading",
            background=PALETTE["sidebar_bg"],
            foreground=PALETTE["text_secondary"],
            relief="flat",
            borderwidth=0,
            font=("Segoe UI", 9, "bold"),
            padding=(self.px(8), self.px(6)),
        )
        style.map(
            "NumRoot.Treeview",
            background=[("selected", PALETTE["accent_tint"])],
            foreground=[("selected", PALETTE["text"])],
        )

    def _make_entry(self, parent, textvariable, font=("Consolas", 10)):
        """Create a crisp bordered text entry that highlights cobalt when focused."""
        border_frame = tk.Frame(
            parent,
            bg=PALETTE["surface"],
            highlightbackground=PALETTE["input_border"],
            highlightcolor=PALETTE["accent"],
            highlightthickness=max(1, int(round(self.scale * 0.75))),
            bd=0,
        )
        entry = tk.Entry(
            border_frame,
            textvariable=textvariable,
            font=font,
            bg=PALETTE["surface"],
            fg=PALETTE["text"],
            insertbackground=PALETTE["accent"],
            relief="flat",
            bd=0,
        )
        entry.pack(fill="both", expand=True, padx=self.px(8), pady=self.px(5))
        normal_t = max(1, int(round(self.scale * 0.75)))
        focus_t = max(2, int(round(self.scale * 1.25)))
        entry.bind("<FocusIn>", lambda _e: border_frame.config(highlightthickness=focus_t))
        entry.bind("<FocusOut>", lambda _e: border_frame.config(highlightthickness=normal_t))
        return border_frame, entry

    def _build_layout(self):
        # Two-column layout: cool-neutral left control rail + white right workspace
        self.root.columnconfigure(0, weight=0, minsize=self.px(350))
        self.root.columnconfigure(1, weight=0)
        self.root.columnconfigure(2, weight=1)
        self.root.rowconfigure(0, weight=1)

        self._build_sidebar(self.root)

        # Crisp 1px vertical divider between sidebar and workspace
        tk.Frame(self.root, bg=PALETTE["border"], width=max(1, int(round(self.scale * 0.75)))).grid(
            row=0, column=1, sticky="ns"
        )

        self._build_workspace(self.root)

    def _build_sidebar(self, parent):
        sidebar = tk.Frame(parent, bg=PALETTE["sidebar_bg"], padx=self.px(18), pady=self.px(14))
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.columnconfigure(0, weight=1)

        wrap_w = self.px(310)
        thin_border = max(1, int(round(self.scale * 0.6)))

        # Header
        tk.Label(
            sidebar,
            text="NumRoot",
            bg=PALETTE["sidebar_bg"],
            fg=PALETTE["text"],
            font=("Segoe UI", 15, "bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w")
        tk.Label(
            sidebar,
            text="Numerical Root-Finding Workbench",
            bg=PALETTE["sidebar_bg"],
            fg=PALETTE["text_muted"],
            font=("Segoe UI", 9),
            anchor="w",
        ).grid(row=1, column=0, sticky="w", pady=(0, self.px(10)))

        tk.Frame(sidebar, bg=PALETTE["border"], height=thin_border).grid(row=2, column=0, sticky="ew", pady=(0, self.px(10)))

        # Equation section
        tk.Label(
            sidebar,
            text="Equation  f(x) =",
            bg=PALETTE["sidebar_bg"],
            fg=PALETTE["text"],
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        ).grid(row=3, column=0, sticky="w")

        self.expr_var = tk.StringVar(value="x^3 - 2*x - 5")
        expr_box, self.expr_entry = self._make_entry(sidebar, self.expr_var, font=("Consolas", 10))
        expr_box.grid(row=4, column=0, sticky="ew", pady=(self.px(4), self.px(3)))

        tk.Label(
            sidebar,
            text="Supports: +, -, *, /, ^, sin, cos, tan, exp, ln, sqrt, pi, e",
            bg=PALETTE["sidebar_bg"],
            fg=PALETTE["text_muted"],
            font=("Segoe UI", 8),
            anchor="w",
            wraplength=wrap_w,
            justify="left",
        ).grid(row=5, column=0, sticky="w", pady=(0, self.px(8)))

        # Quick examples in a clean 2x2 grid (zero clipping or horizontal overflow)
        tk.Label(
            sidebar,
            text="Quick Examples",
            bg=PALETTE["sidebar_bg"],
            fg=PALETTE["text_secondary"],
            font=("Segoe UI", 8, "bold"),
            anchor="w",
        ).grid(row=6, column=0, sticky="w", pady=(0, self.px(4)))

        preset_grid = tk.Frame(sidebar, bg=PALETTE["sidebar_bg"])
        preset_grid.grid(row=7, column=0, sticky="ew", pady=(0, self.px(12)))
        preset_grid.columnconfigure(0, weight=1, uniform="preset")
        preset_grid.columnconfigure(1, weight=1, uniform="preset")

        for idx, (expr, p1, p2) in enumerate(PRESETS):
            r, c = divmod(idx, 2)
            btn = tk.Button(
                preset_grid,
                text=expr,
                font=("Consolas", 8),
                bg=PALETTE["surface"],
                fg=PALETTE["text_secondary"],
                activebackground=PALETTE["accent_tint"],
                activeforeground=PALETTE["accent"],
                relief="flat",
                bd=0,
                highlightthickness=thin_border,
                highlightbackground=PALETTE["border"],
                cursor="hand2",
                pady=self.px(4),
                command=lambda e=expr, v1=p1, v2=p2: self._apply_preset(e, v1, v2),
            )
            btn.grid(
                row=r,
                column=c,
                sticky="ew",
                padx=(0, self.px(6)) if c == 0 else (0, 0),
                pady=(0, self.px(5)) if r == 0 else (0, 0),
            )
            btn.bind("<Enter>", lambda _e, b=btn: b.config(bg=PALETTE["accent_tint"], fg=PALETTE["accent"]))
            btn.bind("<Leave>", lambda _e, b=btn: b.config(bg=PALETTE["surface"], fg=PALETTE["text_secondary"]))

        # Method selector: 2x2 segmented toggle buttons (all 4 methods visible at once)
        tk.Label(
            sidebar,
            text="Numerical Method",
            bg=PALETTE["sidebar_bg"],
            fg=PALETTE["text"],
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        ).grid(row=8, column=0, sticky="w", pady=(0, self.px(5)))

        self.method_var = tk.StringVar(value=METHODS[0])
        method_grid = tk.Frame(sidebar, bg=PALETTE["sidebar_bg"])
        method_grid.grid(row=9, column=0, sticky="ew")
        method_grid.columnconfigure(0, weight=1, uniform="method")
        method_grid.columnconfigure(1, weight=1, uniform="method")

        for idx, name in enumerate(METHODS):
            r, c = divmod(idx, 2)
            btn = tk.Button(
                method_grid,
                text=name,
                font=("Segoe UI", 9),
                relief="flat",
                bd=0,
                highlightthickness=thin_border,
                cursor="hand2",
                pady=self.px(6),
                command=lambda m=name: self._select_method(m),
            )
            btn.grid(
                row=r,
                column=c,
                sticky="ew",
                padx=(0, self.px(6)) if c == 0 else (0, 0),
                pady=(0, self.px(5)) if r == 0 else (0, 0),
            )
            btn.bind("<Enter>", lambda _e, m=name: self._on_method_hover(m, True))
            btn.bind("<Leave>", lambda _e, m=name: self._on_method_hover(m, False))
            self.method_buttons[name] = btn

        self.method_hint_label = tk.Label(
            sidebar,
            text="",
            bg=PALETTE["sidebar_bg"],
            fg=PALETTE["text_muted"],
            font=("Segoe UI", 8),
            anchor="w",
            wraplength=wrap_w,
            justify="left",
        )
        self.method_hint_label.grid(row=10, column=0, sticky="w", pady=(self.px(2), self.px(10)))

        # Parameter inputs
        params_frame = tk.Frame(sidebar, bg=PALETTE["sidebar_bg"])
        params_frame.grid(row=11, column=0, sticky="ew", pady=(0, self.px(10)))
        params_frame.columnconfigure(0, weight=1, uniform="param")
        params_frame.columnconfigure(1, weight=1, uniform="param")

        self.param1_label = tk.Label(
            params_frame, text="a (Lower bound)", bg=PALETTE["sidebar_bg"], fg=PALETTE["text_secondary"], font=("Segoe UI", 8, "bold"), anchor="w"
        )
        self.param1_label.grid(row=0, column=0, sticky="w", padx=(0, self.px(8)))
        self.param1_var = tk.StringVar(value="2")
        self.param1_box, self.param1_entry = self._make_entry(params_frame, self.param1_var)
        self.param1_box.grid(row=1, column=0, sticky="ew", padx=(0, self.px(8)), pady=(self.px(3), self.px(8)))

        self.param2_label = tk.Label(
            params_frame, text="b (Upper bound)", bg=PALETTE["sidebar_bg"], fg=PALETTE["text_secondary"], font=("Segoe UI", 8, "bold"), anchor="w"
        )
        self.param2_label.grid(row=0, column=1, sticky="w")
        self.param2_var = tk.StringVar(value="3")
        self.param2_box, self.param2_entry = self._make_entry(params_frame, self.param2_var)
        self.param2_box.grid(row=1, column=1, sticky="ew", pady=(self.px(3), self.px(8)))

        tk.Label(
            params_frame, text="Tolerance (tol)", bg=PALETTE["sidebar_bg"], fg=PALETTE["text_secondary"], font=("Segoe UI", 8, "bold"), anchor="w"
        ).grid(row=2, column=0, sticky="w", padx=(0, self.px(8)))
        self.tol_var = tk.StringVar(value="0.0001")
        tol_box, _ = self._make_entry(params_frame, self.tol_var)
        tol_box.grid(row=3, column=0, sticky="ew", padx=(0, self.px(8)), pady=(self.px(3), 0))

        tk.Label(
            params_frame, text="Max Iterations", bg=PALETTE["sidebar_bg"], fg=PALETTE["text_secondary"], font=("Segoe UI", 8, "bold"), anchor="w"
        ).grid(row=2, column=1, sticky="w")
        self.max_iter_var = tk.StringVar(value="50")
        max_iter_box, _ = self._make_entry(params_frame, self.max_iter_var)
        max_iter_box.grid(row=3, column=1, sticky="ew", pady=(self.px(3), 0))

        # Primary + Secondary actions
        btn_row = tk.Frame(sidebar, bg=PALETTE["sidebar_bg"])
        btn_row.grid(row=12, column=0, sticky="ew", pady=(self.px(4), self.px(10)))
        btn_row.columnconfigure(0, weight=3)
        btn_row.columnconfigure(1, weight=1)

        self.solve_btn = tk.Button(
            btn_row,
            text="Solve  (Enter)",
            font=("Segoe UI", 9, "bold"),
            bg=PALETTE["accent"],
            fg="#ffffff",
            activebackground=PALETTE["accent_hover"],
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            cursor="hand2",
            pady=self.px(8),
            command=self._solve,
        )
        self.solve_btn.grid(row=0, column=0, sticky="ew", padx=(0, self.px(8)))
        self.solve_btn.bind("<Enter>", lambda _e: self.solve_btn.config(bg=PALETTE["accent_hover"]))
        self.solve_btn.bind("<Leave>", lambda _e: self.solve_btn.config(bg=PALETTE["accent"]))

        self.clear_btn = tk.Button(
            btn_row,
            text="Clear",
            font=("Segoe UI", 9),
            bg=PALETTE["surface"],
            fg=PALETTE["text_secondary"],
            activebackground=PALETTE["chip_hover"],
            activeforeground=PALETTE["text"],
            relief="flat",
            bd=0,
            highlightthickness=thin_border,
            highlightbackground=PALETTE["input_border"],
            cursor="hand2",
            pady=self.px(8),
            command=self._clear,
        )
        self.clear_btn.grid(row=0, column=1, sticky="ew")
        self.clear_btn.bind("<Enter>", lambda _e: self.clear_btn.config(bg=PALETTE["chip_hover"]))
        self.clear_btn.bind("<Leave>", lambda _e: self.clear_btn.config(bg=PALETTE["surface"]))

        # Inline alert banner (replaces intrusive modal popups)
        self.alert_frame = tk.Frame(
            sidebar,
            bg=PALETTE["error_bg"],
            highlightthickness=thin_border,
            highlightbackground=PALETTE["error_border"],
            padx=self.px(10),
            pady=self.px(7),
        )
        self.alert_title = tk.Label(
            self.alert_frame, text="", bg=PALETTE["error_bg"], fg=PALETTE["error_fg"], font=("Segoe UI", 8, "bold"), anchor="w"
        )
        self.alert_title.pack(fill="x")
        self.alert_body = tk.Label(
            self.alert_frame,
            text="",
            bg=PALETTE["error_bg"],
            fg=PALETTE["error_fg"],
            font=("Segoe UI", 8),
            anchor="w",
            justify="left",
            wraplength=self.px(290),
        )
        self.alert_body.pack(fill="x", pady=(self.px(2), 0))
        self.alert_frame.grid(row=13, column=0, sticky="ew")
        self.alert_frame.grid_remove()

    def _build_workspace(self, parent):
        workspace = tk.Frame(parent, bg=PALETTE["surface"])
        workspace.grid(row=0, column=2, sticky="nsew")
        workspace.columnconfigure(0, weight=1)
        workspace.rowconfigure(2, weight=1)

        thin_border = max(1, int(round(self.scale * 0.6)))

        # 1. Top Result Summary Strip (scannable horizontal bar)
        strip = tk.Frame(workspace, bg=PALETTE["strip_bg"], padx=self.px(20), pady=self.px(11))
        strip.grid(row=0, column=0, sticky="ew")

        status_wrap = tk.Frame(strip, bg=PALETTE["strip_bg"])
        status_wrap.pack(side="left", padx=(0, self.px(20)))
        tk.Label(status_wrap, text="STATUS", bg=PALETTE["strip_bg"], fg=PALETTE["text_muted"], font=("Segoe UI", 7, "bold")).pack(anchor="w")
        self.status_val = tk.Label(
            status_wrap,
            text="Ready",
            bg=PALETTE["neutral_bg"],
            fg=PALETTE["neutral_fg"],
            font=("Segoe UI", 9, "bold"),
            padx=self.px(10),
            pady=self.px(2),
        )
        self.status_val.pack(anchor="w", pady=(self.px(3), 0))

        self.root_val = self._make_kpi_item(strip, "ROOT (x)", "—")
        self.froot_val = self._make_kpi_item(strip, "f(ROOT)", "—")
        self.iter_val = self._make_kpi_item(strip, "ITERATIONS", "—")

        tk.Frame(workspace, bg=PALETTE["border"], height=thin_border).grid(row=1, column=0, sticky="ew")

        # 2. Resizable PanedWindow: Graph on top, Iteration Table on bottom
        paned = ttk.PanedWindow(workspace, orient="vertical")
        paned.grid(row=2, column=0, sticky="nsew")

        # Graph pane
        graph_pane = tk.Frame(paned, bg=PALETTE["surface"], padx=self.px(14), pady=self.px(8))
        graph_pane.columnconfigure(0, weight=1)
        graph_pane.rowconfigure(0, weight=1)
        self.graph_container = tk.Frame(graph_pane, bg=PALETTE["surface"])
        self.graph_container.grid(row=0, column=0, sticky="nsew")
        paned.add(graph_pane, weight=5)

        # Iteration Table pane
        table_pane = tk.Frame(paned, bg=PALETTE["surface"], padx=self.px(16), pady=self.px(10))
        table_pane.columnconfigure(0, weight=1)
        table_pane.rowconfigure(1, weight=1)

        table_header = tk.Frame(table_pane, bg=PALETTE["surface"])
        table_header.grid(row=0, column=0, sticky="ew", pady=(0, self.px(6)))
        tk.Label(
            table_header,
            text="Step-by-Step Iteration Table",
            bg=PALETTE["surface"],
            fg=PALETTE["text"],
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left")
        self.row_count_label = tk.Label(
            table_header,
            text="",
            bg=PALETTE["surface"],
            fg=PALETTE["text_muted"],
            font=("Segoe UI", 8),
        )
        self.row_count_label.pack(side="right")

        table_wrap = tk.Frame(
            table_pane,
            bg=PALETTE["surface"],
            highlightthickness=thin_border,
            highlightbackground=PALETTE["border"],
        )
        table_wrap.grid(row=1, column=0, sticky="nsew")
        table_wrap.columnconfigure(0, weight=1)
        table_wrap.rowconfigure(0, weight=1)

        default_cols = ["Iter", "a", "b", "p", "f(p)", "Error"]
        self.tree = ttk.Treeview(table_wrap, columns=default_cols, show="headings", style="NumRoot.Treeview")
        self.tree.tag_configure("odd", background=PALETTE["surface"])
        self.tree.tag_configure("even", background=PALETTE["row_alt"])
        self.tree.tag_configure("converged", background=PALETTE["success_bg"], foreground=PALETTE["success_fg"])

        for col in default_cols:
            anchor = "center" if col == "Iter" else "e"
            self.tree.heading(col, text=col, anchor=anchor)
            self.tree.column(col, width=self.px(60 if col == "Iter" else 130), minwidth=self.px(55), anchor=anchor)

        y_scroll = ttk.Scrollbar(table_wrap, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(table_wrap, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")

        # Helpful empty-state message overlaid until first solve
        self.table_empty_label = tk.Label(
            table_wrap,
            text="Enter an equation and click Solve to inspect each iteration step.",
            bg=PALETTE["surface"],
            fg=PALETTE["text_muted"],
            font=("Segoe UI", 9),
        )
        self.table_empty_label.place(relx=0.5, rely=0.56, anchor="center")

        paned.add(table_pane, weight=4)

    def _make_kpi_item(self, parent, label_text, initial_value):
        tk.Frame(parent, bg=PALETTE["border"], width=max(1, int(round(self.scale * 0.6))), height=self.px(34)).pack(
            side="left", padx=(0, self.px(18))
        )
        box = tk.Frame(parent, bg=PALETTE["strip_bg"])
        box.pack(side="left", padx=(0, self.px(20)))
        tk.Label(box, text=label_text, bg=PALETTE["strip_bg"], fg=PALETTE["text_muted"], font=("Segoe UI", 7, "bold")).pack(anchor="w")
        val_label = tk.Label(box, text=initial_value, bg=PALETTE["strip_bg"], fg=PALETTE["text"], font=("Consolas", 11, "bold"))
        val_label.pack(anchor="w", pady=(self.px(2), 0))
        return val_label

    def _select_method(self, method_name):
        self.method_var.set(method_name)
        self._on_method_change()

    def _on_method_hover(self, method_name, entering):
        if self.method_var.get() == method_name:
            return
        btn = self.method_buttons[method_name]
        if entering:
            btn.config(bg=PALETTE["accent_tint"], fg=PALETTE["accent"])
        else:
            btn.config(bg=PALETTE["surface"], fg=PALETTE["text_secondary"])

    def _on_method_change(self, _event=None):
        """Sync active button highlight, method hint, and dynamic parameter inputs."""
        method = self.method_var.get()
        meta = METHOD_META.get(method, METHOD_META[METHODS[0]])

        for name, btn in self.method_buttons.items():
            if name == method:
                btn.config(
                    bg=PALETTE["accent_tint"],
                    fg=PALETTE["accent"],
                    font=("Segoe UI", 9, "bold"),
                    highlightbackground=PALETTE["accent"],
                )
            else:
                btn.config(
                    bg=PALETTE["surface"],
                    fg=PALETTE["text_secondary"],
                    font=("Segoe UI", 9),
                    highlightbackground=PALETTE["border"],
                )

        self.method_hint_label.config(text=meta["hint"])
        self.param1_label.config(text=meta["p1"])

        if meta["two_inputs"]:
            self.param1_box.grid_configure(columnspan=1, padx=(0, self.px(8)))
            self.param2_label.config(text=meta["p2"])
            self.param2_label.grid()
            self.param2_box.grid()
        else:
            self.param2_label.grid_remove()
            self.param2_box.grid_remove()
            self.param1_box.grid_configure(columnspan=2, padx=(0, 0))

    def _apply_preset(self, expr, p1, p2):
        self.expr_var.set(expr)
        self.param1_var.set(p1)
        self.param2_var.set(p2)
        self._hide_alert()

    def _show_alert(self, title, message, kind="error"):
        if kind == "warning":
            bg, fg, border = PALETTE["warn_bg"], PALETTE["warn_fg"], PALETTE["warn_border"]
        else:
            bg, fg, border = PALETTE["error_bg"], PALETTE["error_fg"], PALETTE["error_border"]

        self.alert_frame.config(bg=bg, highlightbackground=border)
        self.alert_title.config(text=title, bg=bg, fg=fg)
        self.alert_body.config(text=message, bg=bg, fg=fg)
        self.alert_frame.grid()

    def _hide_alert(self):
        self.alert_frame.grid_remove()

    def _parse_float(self, raw, field_name):
        try:
            value = float(raw.strip())
        except ValueError as exc:
            raise ValueError(f"'{field_name}' must be a valid number.") from exc
        if value != value or value in (float("inf"), float("-inf")):
            raise ValueError(f"'{field_name}' must be a finite number.")
        return value

    def _parse_int(self, raw, field_name):
        try:
            value = int(raw.strip())
        except ValueError as exc:
            raise ValueError(f"'{field_name}' must be a whole integer.") from exc
        return value

    def _format_cell(self, val):
        if val is None:
            return "—"
        if isinstance(val, int):
            return str(val)
        if isinstance(val, float):
            if val != 0 and (abs(val) < 1e-4 or abs(val) >= 1e6):
                return f"{val:.4e}"
            return f"{val:.6f}"
        return str(val)

    def _solve(self):
        self._hide_alert()
        expr_str = self.expr_var.get().strip()
        method = self.method_var.get()

        # 1. Validate equation and numerical inputs
        try:
            f = make_function(expr_str)
            tol = self._parse_float(self.tol_var.get(), "Tolerance")
            if tol <= 0:
                raise ValueError("Tolerance must be greater than 0 (e.g., 0.0001).")

            max_iter = self._parse_int(self.max_iter_var.get(), "Max Iterations")
            if max_iter <= 0:
                raise ValueError("Max Iterations must be a positive integer (e.g., 50).")

            if method in ("Bisection", "False Position"):
                a = self._parse_float(self.param1_var.get(), "a")
                b = self._parse_float(self.param2_var.get(), "b")
                guesses = [a, b]
            elif method == "Newton-Raphson":
                x0 = self._parse_float(self.param1_var.get(), "x0")
                guesses = [x0]
            else:
                x0 = self._parse_float(self.param1_var.get(), "x0")
                x1 = self._parse_float(self.param2_var.get(), "x1")
                guesses = [x0, x1]
        except ValueError as exc:
            self._show_alert("Invalid Input", str(exc), kind="error")
            return

        # 2. Run the selected numerical method
        try:
            if method == "Bisection":
                result = bisection(f, a, b, tol, max_iter)
            elif method == "False Position":
                result = false_position(f, a, b, tol, max_iter)
            elif method == "Newton-Raphson":
                result = newton_raphson(f, x0, tol, max_iter)
            else:
                result = secant(f, x0, x1, tol, max_iter)
        except ZeroDivisionError:
            self._show_alert("Math Error", "Division by zero occurred while evaluating f(x). Try different starting values.", kind="error")
            return
        except (ValueError, OverflowError) as exc:
            self._show_alert("Math Error", f"Could not evaluate f(x): {exc}", kind="error")
            return
        except Exception as exc:
            self._show_alert("Unexpected Error", str(exc), kind="error")
            return

        # 3. Update result summary, table, and interactive plot
        self._update_summary(result)
        self._update_table(result.get("headers", []), result.get("rows", []), converged=result.get("converged", False))

        root_val = result.get("root") if result.get("converged") else None
        is_bracket = method in ("Bisection", "False Position")
        x_min, x_max = choose_plot_range(guesses, root=root_val)
        fig = plot_function(
            f,
            root=root_val,
            x_min=x_min,
            x_max=x_max,
            expr_str=expr_str,
            guesses=guesses,
            is_bracket=is_bracket,
            dpi=self.plot_dpi,
        )
        self._update_graph(fig)

        if result.get("error_message"):
            kind = "error" if result.get("root") is None else "warning"
            title = "Method Stopped" if kind == "error" else "Did Not Converge"
            self._show_alert(title, result["error_message"], kind=kind)

    def _update_summary(self, result):
        root_val = result.get("root")
        f_root = result.get("f_root")
        iterations = result.get("iterations", 0)
        converged = result.get("converged", False)

        if converged:
            self.status_val.config(text="Converged", bg=PALETTE["success_bg"], fg=PALETTE["success_fg"])
        elif root_val is None:
            self.status_val.config(text="Failed", bg=PALETTE["error_bg"], fg=PALETTE["error_fg"])
        else:
            self.status_val.config(text="Did Not Converge", bg=PALETTE["warn_bg"], fg=PALETTE["warn_fg"])

        self.root_val.config(text=self._format_cell(root_val) if root_val is not None else "—")
        self.froot_val.config(text=self._format_cell(f_root) if f_root is not None else "—")
        self.iter_val.config(text=str(iterations))

    def _update_table(self, headers, rows, converged=False):
        self.tree.delete(*self.tree.get_children())

        if headers:
            self.tree.config(columns=headers)
            for col in headers:
                anchor = "center" if col == "Iter" else "e"
                width = self.px(56 if col == "Iter" else 112)
                self.tree.heading(col, text=f"{col}  " if anchor == "e" else col, anchor=anchor)
                self.tree.column(col, width=width, minwidth=self.px(52), anchor=anchor, stretch=True)

        if not rows:
            self.row_count_label.config(text="0 rows")
            self.table_empty_label.config(text="No iteration steps recorded for this run.")
            self.table_empty_label.place(relx=0.5, rely=0.56, anchor="center")
            return

        self.table_empty_label.place_forget()
        count_word = "iteration" if len(rows) == 1 else "iterations"
        self.row_count_label.config(text=f"{len(rows)} {count_word}")

        last_idx = len(rows) - 1
        for idx, row in enumerate(rows):
            formatted = [
                self._format_cell(val) if col_i == 0 else f"{self._format_cell(val)}  "
                for col_i, val in enumerate(row)
            ]
            if converged and idx == last_idx:
                tag = ("converged",)
            else:
                tag = ("even",) if idx % 2 == 1 else ("odd",)
            self.tree.insert("", "end", values=formatted, tags=tag)

        # Scroll smoothly to reveal the final iteration row
        children = self.tree.get_children()
        if children:
            self.tree.see(children[-1])

    def _update_graph(self, fig):
        if self.canvas_widget is not None:
            self.canvas_widget.destroy()
            self.canvas_widget = None
        if self.toolbar_widget is not None:
            self.toolbar_widget.destroy()
            self.toolbar_widget = None

        canvas = FigureCanvasTkAgg(fig, master=self.graph_container)
        toolbar = NavigationToolbar2Tk(canvas, self.graph_container, pack_toolbar=False)
        toolbar.config(bg=PALETTE["surface"])
        toolbar.update()
        # Pack fixed-height toolbar first so it is never pushed off by the expanding plot canvas
        self.toolbar_widget = toolbar
        self.toolbar_widget.pack(side="bottom", fill="x")

        canvas.draw()
        self.canvas_widget = canvas.get_tk_widget()
        self.canvas_widget.pack(side="top", fill="both", expand=True)

    def _show_empty_graph(self):
        fig = Figure(figsize=(6.8, 3.1), dpi=self.plot_dpi, facecolor="#ffffff", layout="constrained")
        ax = fig.add_subplot(111)
        ax.set_facecolor("#ffffff")
        ax.axhline(0, color="#cbd5e1", linewidth=1.0, linestyle="--")
        ax.axvline(0, color="#e2e8f0", linewidth=0.9)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#e2e8f0")
        ax.spines["bottom"].set_color("#e2e8f0")
        ax.tick_params(colors="#94a3b8", labelsize=8.5)
        ax.text(
            0.5,
            0.55,
            "Enter an equation and click Solve to plot f(x)",
            transform=ax.transAxes,
            ha="center",
            va="center",
            fontsize=9.5,
            color="#64748b",
        )
        ax.set_xlabel("x", fontsize=8.5, color="#94a3b8")
        ax.set_ylabel("f(x)", fontsize=8.5, color="#94a3b8")
        ax.grid(True, linestyle=":", color="#f1f5f9")
        self._update_graph(fig)

    def _clear(self):
        self._hide_alert()
        self.expr_var.set("")
        self.param1_var.set("")
        self.param2_var.set("")
        self.tol_var.set("0.0001")
        self.max_iter_var.set("50")
        self.status_val.config(text="Ready", bg=PALETTE["neutral_bg"], fg=PALETTE["neutral_fg"])
        self.root_val.config(text="—")
        self.froot_val.config(text="—")
        self.iter_val.config(text="—")
        self.row_count_label.config(text="")
        self.tree.delete(*self.tree.get_children())
        self.table_empty_label.config(text="Enter an equation and click Solve to inspect each iteration step.")
        self.table_empty_label.place(relx=0.5, rely=0.56, anchor="center")
        self._show_empty_graph()
