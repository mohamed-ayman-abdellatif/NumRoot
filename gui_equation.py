import tkinter as tk

from PIL import ImageTk

from latex_preview import expr_to_latex, render_latex_image


class UnifiedEquationBox:
    """
    Fixed-height equation input box that renders live LaTeX in-place:
    - Unfocused: pure rendered LaTeX (click anywhere to edit).
    - Focused: compact rendered LaTeX above an inline editing caret.
    """

    def __init__(self, parent, root, theme, scale_fn, dpi_scale, expr_var, mode_hint_label, is_error_fn):
        self.root = root
        self.theme = theme
        self._s = scale_fn
        self.dpi_scale = dpi_scale
        self.expr_var = expr_var
        self.mode_hint_label = mode_hint_label
        self._is_error_fn = is_error_fn

        self._editing = False
        self._after_id = None
        self._photo = None
        self._cache_key = None

        c = theme.colors
        self.wrapper = tk.Frame(parent, bg=c["border_strong"], padx=1, pady=1)
        inner = theme.track(
            tk.Frame(self.wrapper, bg=c["input_bg"], height=self._s(52), padx=self._s(9), pady=self._s(3), cursor="xterm"),
            bg="input_bg",
        )
        inner.pack(fill="both", expand=True)
        inner.pack_propagate(False)

        self.preview_label = theme.track(
            tk.Label(inner, text="", bg=c["input_bg"], fg=c["text_muted"], font=(theme.ui_font, 8), anchor="w", cursor="xterm"),
            bg="input_bg", fg="text_muted",
        )
        self.preview_label.pack(side="top", fill="both", expand=True)

        self.edit_row = theme.track(tk.Frame(inner, bg=c["input_bg"]), bg="input_bg")
        theme.track(
            tk.Label(self.edit_row, text="› ", bg=c["input_bg"], fg=c["accent_border"], font=(theme.mono_font, 9, "bold")),
            bg="input_bg", fg="accent_border",
        ).pack(side="left")

        self.entry = theme.track(
            tk.Entry(
                self.edit_row, textvariable=expr_var, font=(theme.mono_font, 9),
                bg=c["input_bg"], fg=c["text_secondary"], insertbackground=c["accent_border"],
                selectbackground=c["accent_soft"], selectforeground=c["accent_text"],
                relief="flat", bd=0, highlightthickness=0,
            ),
            bg="input_bg", fg="text_secondary", insertbackground="accent_border",
            selectbackground="accent_soft", selectforeground="accent_text",
        )
        self.entry.pack(side="left", fill="x", expand=True)

        def enter_edit(_e=None):
            self.set_edit_mode(True)
            self.entry.focus_set()
            self.entry.icursor("end")

        def on_focus_in(_e):
            self.set_edit_mode(True)
            self.wrapper.configure(bg=self.theme.colors["accent_border"])

        def on_focus_out(_e):
            self.set_edit_mode(not bool(self.expr_var.get().strip()))
            self.wrapper.configure(bg=self.theme.colors["error_fg" if self._is_error_fn() else "border_strong"])

        inner.bind("<Button-1>", enter_edit)
        self.preview_label.bind("<Button-1>", enter_edit)
        self.entry.bind("<FocusIn>", on_focus_in)
        self.entry.bind("<FocusOut>", on_focus_out)

        self.expr_var.trace_add("write", self._schedule_preview)
        self.set_edit_mode(False)

    def set_edit_mode(self, editing):
        editing = bool(editing) or not bool(self.expr_var.get().strip())
        if editing == self._editing and self._cache_key is not None:
            return
        self._editing = editing
        if editing:
            self.edit_row.pack(side="bottom", fill="x", pady=(self._s(1), 0))
            self.mode_hint_label.config(text="Editing · Enter to solve")
        else:
            self.edit_row.pack_forget()
            self.mode_hint_label.config(text="Click to edit · Ctrl+L")
        self._cache_key = None
        self.update_preview()

    def focus_and_select(self):
        self.set_edit_mode(True)
        self.entry.focus_set()
        self.entry.select_range(0, "end")

    def invalidate_and_refresh(self):
        self._cache_key = None
        self.update_preview()

    def _schedule_preview(self, *_args):
        if self._after_id is not None:
            self.root.after_cancel(self._after_id)
        self._after_id = self.root.after(70, self.update_preview)

    def update_preview(self):
        self._after_id = None
        raw = self.expr_var.get().strip()
        cache_key = (raw, self.theme.name, self._editing)
        if cache_key == self._cache_key:
            return
        self._cache_key = cache_key

        c = self.theme.colors
        if not raw:
            self._photo = None
            self.preview_label.config(image="", text="Type an equation, e.g. x^3 - 2*x - 5", fg=c["text_muted"])
            return

        try:
            tex = expr_to_latex(raw)
            dpi = int(round((118 if not self._editing else 100) * self.dpi_scale))
            img = render_latex_image(
                tex, fg_color=c["text_primary"], bg_color=c["input_bg"],
                dpi=dpi, max_width_px=self._s(306), max_height_px=self._s(38 if not self._editing else 24),
            )
            self._photo = ImageTk.PhotoImage(img)
            self.preview_label.config(image=self._photo, text="")
        except Exception:
            self._photo = None
            self.preview_label.config(image="", text="Typing equation…", fg=c["text_muted"])
