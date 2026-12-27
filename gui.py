import tkinter as tk
from tkinter import messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


METHODS = [
    "Bisection",
    "False Position",
    "Newton-Raphson",
    "Secant",
]


class NumRootApp:
    """Pure Tkinter UI for NumRoot. Delegates all math/solving work to on_solve."""

    def __init__(self, root, on_solve):
        self.root = root
        self.on_solve = on_solve

        self.root.title("NumRoot — Numerical Root Finder")
        self.root.geometry("1100x680")
        self.root.minsize(880, 560)

        # Keep track of the currently embedded Matplotlib canvas so we can replace it cleanly.
        self.canvas = None

        self._build_layout()
        self._update_param_fields()

    def _build_layout(self):
        # Main container with padding around all edges.
        main_frame = ttk.Frame(self.root, padding=12)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- Top Input Panel ---
        input_frame = ttk.LabelFrame(main_frame, text="Equation & Parameters", padding=10)
        input_frame.pack(fill=tk.X)

        # Row 0: Equation input and method selector.
        row0 = ttk.Frame(input_frame)
        row0.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(row0, text="f(x) =").pack(side=tk.LEFT)
        self.expr_var = tk.StringVar(value="x^3 - 2*x - 5")
        self.expr_entry = ttk.Entry(row0, textvariable=self.expr_var, width=40)
        self.expr_entry.pack(side=tk.LEFT, padx=(6, 16), fill=tk.X, expand=True)

        ttk.Label(row0, text="Method:").pack(side=tk.LEFT)
        self.method_var = tk.StringVar(value=METHODS[0])
        method_box = ttk.Combobox(
            row0,
            textvariable=self.method_var,
            values=METHODS,
            state="readonly",
            width=18,
        )
        method_box.pack(side=tk.LEFT, padx=(6, 0))
        method_box.bind("<<ComboboxSelected>>", lambda _event: self._update_param_fields())

        # Row 1: Dynamic method parameters + tolerance + max iterations + action buttons.
        row1 = ttk.Frame(input_frame)
        row1.pack(fill=tk.X)

        # Sub-frame whose labels/entries change depending on the chosen method.
        self.param_frame = ttk.Frame(row1)
        self.param_frame.pack(side=tk.LEFT)

        self.param1_var = tk.StringVar(value="2")
        self.param2_var = tk.StringVar(value="3")
        self.param1_label = ttk.Label(self.param_frame, text="a:")
        self.param1_entry = ttk.Entry(self.param_frame, textvariable=self.param1_var, width=10)
        self.param2_label = ttk.Label(self.param_frame, text="b:")
        self.param2_entry = ttk.Entry(self.param_frame, textvariable=self.param2_var, width=10)

        # Common stopping criteria shared by all 4 methods.
        ttk.Label(row1, text="Tolerance:").pack(side=tk.LEFT, padx=(16, 4))
        self.tol_var = tk.StringVar(value="1e-6")
        ttk.Entry(row1, textvariable=self.tol_var, width=10).pack(side=tk.LEFT)

        ttk.Label(row1, text="Max Iter:").pack(side=tk.LEFT, padx=(12, 4))
        self.max_iter_var = tk.StringVar(value="50")
        ttk.Entry(row1, textvariable=self.max_iter_var, width=8).pack(side=tk.LEFT)

        # Solve & Clear buttons on the right.
        ttk.Button(row1, text="Clear", command=self._clear_results).pack(side=tk.RIGHT, padx=(6, 0))
        ttk.Button(row1, text="Solve", command=self.handle_solve).pack(side=tk.RIGHT, padx=(12, 0))

        # Allow pressing Enter anywhere in the window to trigger Solve.
        self.root.bind("<Return>", lambda _event: self.handle_solve())

        # --- Middle Result Summary ---
        summary_frame = ttk.LabelFrame(main_frame, text="Result Summary", padding=8)
        summary_frame.pack(fill=tk.X, pady=10)

        self.summary_var = tk.StringVar(value="Enter an equation and click Solve.")
        ttk.Label(summary_frame, textvariable=self.summary_var).pack(anchor=tk.W)

        # --- Bottom Area: Iteration Table (left) + Graph (right) ---
        content_frame = ttk.PanedWindow(main_frame, orient=tk.HORIZONTAL)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Left side: Scrollable iteration table.
        table_frame = ttk.LabelFrame(content_frame, text="Iteration Table", padding=6)
        content_frame.add(table_frame, weight=1)

        self.tree = ttk.Treeview(table_frame, show="headings")
        y_scroll = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        x_scroll = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        # Right side: Embedded Matplotlib graph.
        self.plot_frame = ttk.LabelFrame(content_frame, text="Function Graph", padding=6)
        content_frame.add(self.plot_frame, weight=1)

        self.plot_placeholder = ttk.Label(
            self.plot_frame,
            text="Graph will appear here after solving.",
        )
        self.plot_placeholder.pack(expand=True)

    def _update_param_fields(self):
        """Show only the parameter inputs required by the currently selected method."""
        for widget in self.param_frame.winfo_children():
            widget.pack_forget()

        method = self.method_var.get()

        if method in ("Bisection", "False Position"):
            self.param1_label.config(text="a:")
            self.param2_label.config(text="b:")
            self.param1_label.pack(side=tk.LEFT, padx=(0, 4))
            self.param1_entry.pack(side=tk.LEFT)
            self.param2_label.pack(side=tk.LEFT, padx=(12, 4))
            self.param2_entry.pack(side=tk.LEFT)
        elif method == "Newton-Raphson":
            self.param1_label.config(text="x0:")
            self.param1_label.pack(side=tk.LEFT, padx=(0, 4))
            self.param1_entry.pack(side=tk.LEFT)
        elif method == "Secant":
            self.param1_label.config(text="x0:")
            self.param2_label.config(text="x1:")
            self.param1_label.pack(side=tk.LEFT, padx=(0, 4))
            self.param1_entry.pack(side=tk.LEFT)
            self.param2_label.pack(side=tk.LEFT, padx=(12, 4))
            self.param2_entry.pack(side=tk.LEFT)

    def _populate_table(self, headers, rows):
        """Replace the Treeview columns and rows with the latest solver iterations."""
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = headers

        for col in headers:
            self.tree.heading(col, text=col)
            width = 55 if col == "Iter" else 95
            self.tree.column(col, width=width, anchor=tk.CENTER, stretch=True)

        for row in rows:
            formatted = []
            for idx, val in enumerate(row):
                if val is None:
                    formatted.append("—")
                elif idx == 0 and isinstance(val, int):
                    formatted.append(str(val))
                elif isinstance(val, float):
                    formatted.append(f"{val:.6g}")
                else:
                    formatted.append(str(val))
            self.tree.insert("", tk.END, values=formatted)

    def _render_plot(self, fig):
        """Embed a Matplotlib Figure inside plot_frame."""
        if self.plot_placeholder is not None:
            self.plot_placeholder.destroy()
            self.plot_placeholder = None

        if self.canvas is not None:
            self.canvas.get_tk_widget().destroy()
            self.canvas = None

        self.canvas = FigureCanvasTkAgg(fig, master=self.plot_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def _clear_results(self):
        self.summary_var.set("Enter an equation and click Solve.")
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = ()

        if self.canvas is not None:
            self.canvas.get_tk_widget().destroy()
            self.canvas = None

        if self.plot_placeholder is None:
            self.plot_placeholder = ttk.Label(
                self.plot_frame,
                text="Graph will appear here after solving.",
            )
            self.plot_placeholder.pack(expand=True)

    def handle_solve(self):
        """Collect UI values, call main.py's solve callback, and display the results."""
        try:
            result, fig = self.on_solve(
                self.expr_var.get().strip(),
                self.method_var.get(),
                self.param1_var.get(),
                self.param2_var.get(),
                self.tol_var.get(),
                self.max_iter_var.get(),
            )
        except ValueError as err:
            messagebox.showerror("Input / Solver Error", str(err))
            return

        # Populate the table and graph even if max iterations was reached without convergence.
        self._populate_table(result["headers"], result["rows"])
        self._render_plot(fig)

        if result["error_message"]:
            if result["root"] is not None:
                self.summary_var.set(
                    f"Status: {result['error_message']}  |  "
                    f"Last x = {result['root']:.6g}  |  "
                    f"f(x) = {result['f_root']:.6g}  |  "
                    f"Iterations = {result['iterations']}"
                )
            else:
                self.summary_var.set(f"Error: {result['error_message']}")
            messagebox.showerror("Solver Notice", result["error_message"])
        else:
            self.summary_var.set(
                f"Root ≈ {result['root']:.8g}  |  "
                f"f(root) = {result['f_root']:.6g}  |  "
                f"Iterations = {result['iterations']}  |  "
                f"Status: Converged"
            )


def launch_app(on_solve):
    root = tk.Tk()
    NumRootApp(root, on_solve=on_solve)
    root.mainloop()
