import ctypes
import tkinter as tk
from tkinter import ttk

METHODS = ("Bisection", "False Position", "Newton-Raphson", "Secant")

METHOD_META = {
    "Bisection": {
        "note": "Bracketing method — requires f(a) and f(b) to have opposite signs.",
        "p1": "a (Lower bound)",
        "p2": "b (Upper bound)",
        "needs_p2": True,
    },
    "False Position": {
        "note": "Bracketing (Regula Falsi) — linear interpolation across [a, b].",
        "p1": "a (Lower bound)",
        "p2": "b (Upper bound)",
        "needs_p2": True,
    },
    "Newton-Raphson": {
        "note": "Open method — uses numerical central-difference f'(x) from x0.",
        "p1": "x0 (Initial guess)",
        "p2": "",
        "needs_p2": False,
    },
    "Secant": {
        "note": "Open method — approximates slope from two points x0 and x1.",
        "p1": "x0 (First guess)",
        "p2": "x1 (Second guess)",
        "needs_p2": True,
    },
}

PRESETS = [
    ("x^3 - 2*x - 5", "2", "3"),
    ("cos(x) - x", "0", "1"),
    ("exp(-x) - x", "0", "1"),
    ("x^2 - 4", "1", "3"),
]

THEMES = {
    "dark": {
        "bg_app": "#0B0F17", "surface": "#121826", "surface_subtle": "#171F30",
        "surface_hover": "#1E293B", "input_bg": "#0E1420", "border": "#243044",
        "border_strong": "#334155", "divider": "#1F2A3C", "text_primary": "#F1F5F9",
        "text_secondary": "#CBD5E1", "text_muted": "#94A3B8", "disabled_fg": "#475569",
        "accent": "#2563EB", "accent_hover": "#3B82F6", "accent_active": "#1D4ED8",
        "accent_soft": "#172554", "accent_text": "#93C5FD", "accent_border": "#3B82F6",
        "success_fg": "#4ADE80", "success_bg": "#052E16", "success_row": "#0B2E22",
        "success_row_fg": "#6EE7B7", "true_fg": "#34D399", "warn_fg": "#FBBF24",
        "warn_bg": "#2D1F07", "warn_border": "#92400E", "error_fg": "#FCA5A5",
        "error_bg": "#2D1116", "error_border": "#991B1B", "ready_fg": "#94A3B8",
        "ready_bg": "#1E293B",
    },
    "light": {
        "bg_app": "#F3F5F8", "surface": "#FFFFFF", "surface_subtle": "#F8FAFC",
        "surface_hover": "#EFF3F8", "input_bg": "#FFFFFF", "border": "#DDE3EC",
        "border_strong": "#CBD5E1", "divider": "#E8ECF2", "text_primary": "#0F172A",
        "text_secondary": "#475569", "text_muted": "#64748B", "disabled_fg": "#94A3B8",
        "accent": "#1D4ED8", "accent_hover": "#1E40AF", "accent_active": "#1E3A8A",
        "accent_soft": "#EFF6FF", "accent_text": "#1E3A8A", "accent_border": "#1D4ED8",
        "success_fg": "#15803D", "success_bg": "#DCFCE7", "success_row": "#ECFDF5",
        "success_row_fg": "#065F46", "true_fg": "#059669", "warn_fg": "#B45309",
        "warn_bg": "#FEF3C7", "warn_border": "#FCD34D", "error_fg": "#B91C1C",
        "error_bg": "#FEF2F2", "error_border": "#FCA5A5", "ready_fg": "#475569",
        "ready_bg": "#F1F5F9",
    },
}


class ThemeManager:
    """Manages Dark/Light color tokens, ttk styles, hover states, and Windows titlebar syncing."""

    def __init__(self, root, ui_font, mono_font, scale_fn):
        self.root = root
        self.ui_font = ui_font
        self.mono_font = mono_font
        self._s = scale_fn
        self.name = "dark"
        self.colors = THEMES[self.name]
        self._roles = []

    def track(self, widget, **token_map):
        self._roles.append((widget, token_map))
        return widget

    def make_card(self, parent):
        c = self.colors
        outer = self.track(tk.Frame(parent, bg=c["border"], padx=1, pady=1), bg="border")
        inner = self.track(tk.Frame(outer, bg=c["surface"]), bg="surface")
        inner.pack(fill="both", expand=True)
        return outer, inner

    def attach_hover(self, widget, normal_bg, hover_bg, normal_fg=None, hover_fg=None, condition=None):
        def _apply(bg_key, fg_key):
            if str(widget.cget("state")) == "disabled":
                return
            if condition is not None and not condition():
                return
            widget.configure(bg=self.colors[bg_key])
            if fg_key is not None:
                widget.configure(fg=self.colors[fg_key])

        widget.bind("<Enter>", lambda _e: _apply(hover_bg, hover_fg))
        widget.bind("<Leave>", lambda _e: _apply(normal_bg, normal_fg))

    def configure_ttk_styles(self):
        c = self.colors
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        style.configure("Workbench.TPanedwindow", background=c["bg_app"])
        style.configure("Sash", sashthickness=self._s(7), gripcount=0, background=c["bg_app"], bordercolor=c["bg_app"])
        style.configure(
            "NumRoot.Treeview",
            background=c["surface"], fieldbackground=c["surface"], foreground=c["text_primary"],
            bordercolor=c["surface"], lightcolor=c["surface"], darkcolor=c["surface"],
            borderwidth=0, rowheight=self._s(26), font=(self.mono_font, 9),
        )
        style.map("NumRoot.Treeview", background=[("selected", c["accent_soft"])], foreground=[("selected", c["accent_text"])])
        style.configure(
            "NumRoot.Treeview.Heading",
            background=c["surface_subtle"], foreground=c["text_secondary"], bordercolor=c["divider"],
            lightcolor=c["surface_subtle"], darkcolor=c["divider"], relief="flat",
            font=(self.ui_font, 9, "bold"), padding=(self._s(8), self._s(6)),
        )
        style.map("NumRoot.Treeview.Heading", background=[("active", c["surface_hover"])])

        for orient in ("Vertical", "Horizontal"):
            style.configure(
                f"NumRoot.{orient}.TScrollbar",
                background=c["border_strong"], troughcolor=c["surface_subtle"],
                bordercolor=c["surface_subtle"], arrowcolor=c["text_muted"], relief="flat", width=self._s(11),
            )
            style.map(f"NumRoot.{orient}.TScrollbar", background=[("active", c["text_muted"])])

    def apply_titlebar_theme(self):
        """Sync native Windows 10/11 window title bar with Dark/Light mode."""
        try:
            self.root.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
            flag = ctypes.c_int(1 if self.name == "dark" else 0)
            for attr in (20, 19):
                ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(flag), ctypes.sizeof(flag))
        except Exception:
            pass

    def toggle(self):
        self.name = "light" if self.name == "dark" else "dark"
        self.colors = THEMES[self.name]
        self.root.configure(bg=self.colors["bg_app"])
        self.configure_ttk_styles()
        for widget, token_map in self._roles:
            widget.configure(**{opt: self.colors[tok] for opt, tok in token_map.items()})
        self.apply_titlebar_theme()
