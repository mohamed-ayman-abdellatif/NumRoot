import ctypes
import math
import time

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

from plotter import (
    attach_walkthrough_layer,
    compute_error_zoom_window,
    compute_step_view_window,
    create_empty_figure,
    evaluate_curve,
    hide_walkthrough_layer,
    plot_function,
    prepare_walkthrough_step,
    set_overview_markers_visible,
    update_error_reveal,
    update_walkthrough_step,
)


def _system_prefers_reduced_motion():
    """Respect Windows 'Animation effects' setting (SPI_GETCLIENTAREAANIMATION = 0x1042)."""
    try:
        enabled = ctypes.c_int(1)
        ok = ctypes.windll.user32.SystemParametersInfoW(0x1042, 0, ctypes.byref(enabled), 0)
        if ok:
            return enabled.value == 0
    except Exception:
        pass
    return False


def _ease_in_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 4.0 * t ** 3 if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


class PlotController:
    """Manages the embedded Matplotlib canvas, pan/zoom, error-zoom, and iteration walkthrough animations."""

    def __init__(self, root, container, hidden_toolbar_host, theme, coords_label, tool_buttons, on_reset_cb):
        self.root = root
        self.container = container
        self.hidden_toolbar_host = hidden_toolbar_host
        self.theme = theme
        self.coords_label = coords_label
        self.tool_buttons = tool_buttons
        self._on_reset_cb = on_reset_cb

        self.canvas = None
        self.canvas_widget = None
        self.hidden_toolbar = None
        self.current_fig = None
        self.active_tool = None  # None (drag-to-pan) | "zoom" (box zoom)
        self.error_overlay_visible = False

        self.is_walking = False
        self.walk_step_idx = None
        self.reduced_motion_override = None  # Optional bool override for testing

        self._drag_state = None
        self._anim_after_id = None
        self._animated_artists = []
        self._in_glide = False
        self._cached_bg = None
        self._cached_bg_key = None
        self._walk_state_cb = None
        self._func = None

        self.container.bind("<Configure>", self._on_container_resize, add="+")
        self.root.bind_all("<MouseWheel>", self._on_tk_mousewheel, add="+")
        self.root.bind_all("<Button-4>", self._on_tk_mousewheel, add="+")
        self.root.bind_all("<Button-5>", self._on_tk_mousewheel, add="+")

    def _on_container_resize(self, _event=None):
        self._cached_bg = None
        self._cached_bg_key = None

    def prefers_reduced_motion(self):
        if self.reduced_motion_override is not None:
            return bool(self.reduced_motion_override)
        return _system_prefers_reduced_motion()

    def show_empty(self):
        self.cancel_animation()
        self._func = None
        self.error_overlay_visible = False
        self.walk_step_idx = None
        self._mount_figure(create_empty_figure(dpi=100, theme=self.theme.name))

    def render(self, f, root_val, plot_range, expr_str, guesses, true_root, highlight_point=None,
               show_error_overlay=False, preserve_limits=None):
        self._func = f
        self.error_overlay_visible = show_error_overlay
        fig = plot_function(
            f, root=root_val, x_min=plot_range[0], x_max=plot_range[1], expr_str=expr_str,
            guesses=guesses, highlight_point=highlight_point, true_root=true_root,
            show_error_overlay=show_error_overlay, dpi=100, theme=self.theme.name,
        )
        if preserve_limits is not None and hasattr(fig, "_numroot_ax"):
            ax = fig._numroot_ax
            ax.set_xlim(preserve_limits[0])
            ax.set_ylim(preserve_limits[1])
            self._resample_curve(fig)
        self._mount_figure(fig)

    def get_current_limits(self):
        if self.current_fig is not None and hasattr(self.current_fig, "_numroot_ax"):
            ax = self.current_fig._numroot_ax
            return ax.get_xlim(), ax.get_ylim()
        return None

    def _mount_figure(self, fig):
        self._animated_artists = []
        self._in_glide = False
        self._cached_bg = None
        self._cached_bg_key = None

        if self.canvas_widget is not None:
            self.canvas_widget.destroy()
            self.canvas_widget = None
        if self.hidden_toolbar is not None:
            self.hidden_toolbar.destroy()
            self.hidden_toolbar = None

        self.current_fig = fig
        self.active_tool = None
        self._drag_state = None
        self.refresh_tool_buttons()
        self.coords_label.config(text="")

        self.canvas = FigureCanvasTkAgg(fig, master=self.container)
        self.canvas.draw()
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.configure(bg=self.theme.colors["surface"], highlightthickness=0)
        self.canvas_widget.pack(fill="both", expand=True)

        self.hidden_toolbar = NavigationToolbar2Tk(self.canvas, self.hidden_toolbar_host, pack_toolbar=False)
        self.hidden_toolbar.update()

        self.canvas.mpl_connect("button_press_event", self._on_press)
        self.canvas.mpl_connect("motion_notify_event", self._on_motion)
        self.canvas.mpl_connect("button_release_event", self._on_release)

    def refresh_tool_buttons(self):
        c = self.theme.colors
        for key, (border, btn) in self.tool_buttons.items():
            active = self.active_tool == key
            border.configure(bg=c["accent_border" if active else "border"])
            btn.configure(
                bg=c["accent_soft" if active else "surface"],
                fg=c["accent_text" if active else "text_secondary"],
                activebackground=c["accent_soft"],
                activeforeground=c["accent_text"],
                disabledforeground=c["disabled_fg"],
            )

    def toggle_box_zoom(self):
        if self.hidden_toolbar is None:
            return
        self.cancel_animation()
        self.hidden_toolbar.zoom()
        self.active_tool = None if self.active_tool == "zoom" else "zoom"
        self.refresh_tool_buttons()

    def exit_box_zoom(self):
        if self.active_tool == "zoom" and self.hidden_toolbar is not None:
            self.hidden_toolbar.zoom()
            self.active_tool = None
            self.refresh_tool_buttons()

    def save_figure(self):
        if self.hidden_toolbar is not None:
            self.hidden_toolbar.save_figure()

    def _restore_animated_artists(self, redraw=False):
        if self._animated_artists:
            for artist in self._animated_artists:
                try:
                    artist.set_animated(False)
                except Exception:
                    pass
            self._animated_artists = []
            if redraw and self.canvas is not None:
                self.canvas.draw_idle()

    def cancel_animation(self):
        was_running = self._anim_after_id is not None
        was_walking = self.is_walking
        was_gliding = self._in_glide
        if self._anim_after_id is not None:
            try:
                self.root.after_cancel(self._anim_after_id)
            except Exception:
                pass
            self._anim_after_id = None
        self.is_walking = False
        self._in_glide = False
        if was_gliding and self.current_fig is not None:
            self._resample_curve(self.current_fig, num_points=650)
        self._restore_animated_artists(redraw=was_running or was_gliding)
        if was_walking and self._walk_state_cb is not None:
            self._walk_state_cb(False)

    def _hide_error_overlay_artists(self, fig):
        err = getattr(fig, "_numroot_error_artists", None)
        if not err:
            return
        self.error_overlay_visible = False
        err["band"].set_alpha(0.0)
        for k in ("drop_line", "err_line", "cap_calc", "cap_true", "pulse_ring"):
            err[k].set_alpha(0.0)
        for k in ("err_annot", "calc_tag", "true_tag"):
            err[k].set_visible(False)

    def _get_or_snapshot_bg(self, fig_ref, ax, animated_list, tag):
        """Return a cached static background for (fig, xlim, ylim, tag), drawing at most once."""
        xlim = tuple(round(v, 12) for v in ax.get_xlim())
        ylim = tuple(round(v, 12) for v in ax.get_ylim())
        key = (id(fig_ref), xlim, ylim, tag)
        if self._cached_bg is not None and self._cached_bg_key == key:
            for artist in animated_list:
                artist.set_animated(True)
            self._animated_artists = list(animated_list)
            return self._cached_bg

        self._restore_animated_artists(redraw=False)
        for artist in animated_list:
            artist.set_animated(True)
        self._animated_artists = list(animated_list)
        self.canvas.draw()
        bg = self.canvas.copy_from_bbox(ax.bbox)
        self._cached_bg = bg
        self._cached_bg_key = key
        return bg

    def _glide_camera(self, fig_ref, target_xlim, target_ylim, duration, on_done,
                      extra_artists=None, next_animated=None, next_tag=None):
        """
        Anchor-preserving blitted camera zoom/pan:
        Couples center linearly to span via wx = (cur_sx - target_sx) / (start_sx - target_sx)
        so the target glides monotonically straight to viewport center and NEVER leaves the screen.
        """
        ax = getattr(fig_ref, "_numroot_ax", None)
        if ax is None or self.current_fig is not fig_ref or self.canvas is None:
            on_done(None)
            return

        def finish_at_target():
            self._in_glide = False
            self._restore_animated_artists(redraw=False)
            ax.set_xlim(target_xlim)
            ax.set_ylim(target_ylim)
            self._resample_curve(fig_ref, num_points=650)
            self._cached_bg = None
            self._cached_bg_key = None
            if next_animated is not None:
                # Single draw prepares final settled ticks AND snapshots bg for the next blitted phase
                bg = self._get_or_snapshot_bg(fig_ref, ax, next_animated, tag=next_tag)
                on_done(bg)
            else:
                self.canvas.draw()
                on_done(None)

        if self.prefers_reduced_motion() or duration <= 0.0:
            finish_at_target()
            return

        start_xlim, start_ylim = ax.get_xlim(), ax.get_ylim()
        start_cx, start_cy = 0.5 * sum(start_xlim), 0.5 * sum(start_ylim)
        target_cx, target_cy = 0.5 * sum(target_xlim), 0.5 * sum(target_ylim)
        start_sx = max(1e-12, start_xlim[1] - start_xlim[0])
        start_sy = max(1e-12, start_ylim[1] - start_ylim[0])
        target_sx = max(1e-12, target_xlim[1] - target_xlim[0])
        target_sy = max(1e-12, target_ylim[1] - target_ylim[0])

        zoom_artists = list(getattr(fig_ref, "_numroot_zoom_artists", []))
        if extra_artists:
            for a in extra_artists:
                if a not in zoom_artists:
                    zoom_artists.append(a)

        self._restore_animated_artists(redraw=False)
        for artist in zoom_artists:
            artist.set_animated(True)
        self._animated_artists = list(zoom_artists)
        self._in_glide = True
        self.canvas.draw()
        zoom_bg = self.canvas.copy_from_bbox(ax.bbox)
        t0 = time.perf_counter()

        dx_span = start_sx - target_sx
        dy_span = start_sy - target_sy
        use_anchor_x = abs(dx_span) > 1e-12 * max(start_sx, target_sx)
        use_anchor_y = abs(dy_span) > 1e-12 * max(start_sy, target_sy)

        def step():
            if self.current_fig is not fig_ref or self.canvas is None:
                self._anim_after_id = None
                self._in_glide = False
                return
            frame_t0 = time.perf_counter()
            t = min(1.0, (frame_t0 - t0) / duration)
            ease = _ease_in_out_cubic(t)

            # Logarithmic span + anchor-preserving center: target stays locked inside the viewport
            cur_sx = start_sx * ((target_sx / start_sx) ** ease)
            cur_sy = start_sy * ((target_sy / start_sy) ** ease)
            wx = ((cur_sx - target_sx) / dx_span) if use_anchor_x else (1.0 - ease)
            wy = ((cur_sy - target_sy) / dy_span) if use_anchor_y else (1.0 - ease)
            cur_cx = target_cx + (start_cx - target_cx) * wx
            cur_cy = target_cy + (start_cy - target_cy) * wy

            ax.set_xlim(cur_cx - 0.5 * cur_sx, cur_cx + 0.5 * cur_sx)
            ax.set_ylim(cur_cy - 0.5 * cur_sy, cur_cy + 0.5 * cur_sy)
            self._resample_curve(fig_ref, num_points=200)

            self.canvas.restore_region(zoom_bg)
            for artist in zoom_artists:
                if artist.get_visible():
                    ax.draw_artist(artist)
            self.canvas.blit(ax.bbox)

            if t < 1.0:
                work_ms = (time.perf_counter() - frame_t0) * 1000.0
                self._anim_after_id = self.root.after(max(1, int(16.0 - work_ms)), step)
            else:
                finish_at_target()

        step()

    def start_error_zoom_animation(self, f, calc_root, true_root, delay_ms=500):
        """Anchor-preserving zoom into (calc_root, true_root) followed by single-draw blitted error reveal."""
        self.cancel_animation()
        if self.current_fig is None or f is None or calc_root is None or true_root is None:
            return
        ax = getattr(self.current_fig, "_numroot_ax", None)
        if ax is None:
            return

        fig_ref = self.current_fig
        err_dict = getattr(fig_ref, "_numroot_error_artists", None) or {}
        reveal_keys = ("band", "drop_line", "err_line", "cap_calc", "cap_true", "pulse_ring", "err_annot", "calc_tag", "true_tag")
        reveal_artists = [err_dict[k] for k in reveal_keys if k in err_dict]

        def begin_reveal(pre_bg):
            if self.current_fig is not fig_ref or self.canvas is None:
                self._anim_after_id = None
                return
            if self.prefers_reduced_motion():
                update_error_reveal(fig_ref, 1.0)
                self.error_overlay_visible = True
                self._restore_animated_artists(redraw=True)
                self._anim_after_id = None
                return

            reveal_bg = pre_bg if pre_bg is not None else self._get_or_snapshot_bg(
                fig_ref, ax, reveal_artists, tag="error_reveal"
            )
            t0 = time.perf_counter()

            def step_reveal():
                if self.current_fig is not fig_ref or self.canvas is None:
                    self._anim_after_id = None
                    return
                frame_t0 = time.perf_counter()
                p = min(1.0, (frame_t0 - t0) / 0.36)
                update_error_reveal(fig_ref, p)
                self.error_overlay_visible = True
                self.canvas.restore_region(reveal_bg)
                for artist in reveal_artists:
                    if artist.get_visible():
                        ax.draw_artist(artist)
                self.canvas.blit(ax.bbox)
                if p < 1.0:
                    work_ms = (time.perf_counter() - frame_t0) * 1000.0
                    self._anim_after_id = self.root.after(max(1, int(16.0 - work_ms)), step_reveal)
                else:
                    self._restore_animated_artists(redraw=True)
                    self._anim_after_id = None

            step_reveal()

        def begin_zoom():
            if self.current_fig is not fig_ref or self.canvas is None:
                self._anim_after_id = None
                return
            # Clear walkthrough layer right as the finale zoom begins (so the last step stays visible during delay_ms)
            hide_walkthrough_layer(fig_ref)
            set_overview_markers_visible(fig_ref, True)
            self._cached_bg = None
            self._cached_bg_key = None
            self.walk_step_idx = None

            target_xlim, target_ylim = compute_error_zoom_window(f, calc_root, true_root, current_xlim=ax.get_xlim())
            self._glide_camera(
                fig_ref, target_xlim, target_ylim, duration=0.68,
                on_done=begin_reveal,
                next_animated=None if self.prefers_reduced_motion() else reveal_artists,
                next_tag="error_reveal",
            )

        wait = 0 if self.prefers_reduced_motion() else max(0, int(delay_ms))
        if wait > 0:
            self._anim_after_id = self.root.after(wait, begin_zoom)
        else:
            begin_zoom()

    def show_walkthrough_step(self, f, method, rows, step_idx, animate=True, prev_idx=None,
                              shrink_to_next=False, draw_duration=0.22, force_reframe=False,
                              settle_on_done=True, on_done=None):
        """Render one iteration's geometric construction cleanly with cached bg and zero blank flashes."""
        if not rows or self.current_fig is None or self.canvas is None:
            if on_done:
                on_done()
            return
        step_idx = max(0, min(len(rows) - 1, int(step_idx)))
        self._func = f
        fig_ref = self.current_fig
        ax = getattr(fig_ref, "_numroot_ax", None)
        if ax is None:
            if on_done:
                on_done()
            return

        self._hide_error_overlay_artists(fig_ref)
        set_overview_markers_visible(fig_ref, False)
        walk = attach_walkthrough_layer(fig_ref, theme=self.theme.name)
        walk_artists = walk["ordered"]
        self.walk_step_idx = step_idx

        row = rows[step_idx]
        prev_row = rows[prev_idx] if (prev_idx is not None and 0 <= prev_idx < len(rows)) else None
        next_row = rows[step_idx + 1] if (shrink_to_next and step_idx + 1 < len(rows)) else None
        total = len(rows)
        prepared = prepare_walkthrough_step(f, method, row, total, next_row=next_row)

        cur_xlim = None if force_reframe else ax.get_xlim()
        cur_ylim = None if force_reframe else ax.get_ylim()
        target_view = compute_step_view_window(f, method, row, cur_xlim, cur_ylim)

        def run_geometry_sweep(pre_bg):
            if self.current_fig is not fig_ref or self.canvas is None:
                self._anim_after_id = None
                return

            if not animate or self.prefers_reduced_motion() or draw_duration <= 0.0:
                self._restore_animated_artists(redraw=False)
                update_walkthrough_step(fig_ref, f, method, row, total, prev_row=None, next_row=None, progress=1.0, prepared=prepared)
                self.canvas.draw_idle()
                if on_done:
                    on_done()
                return

            step_bg = pre_bg if pre_bg is not None else self._get_or_snapshot_bg(
                fig_ref, ax, walk_artists, tag="walk"
            )
            t0 = time.perf_counter()

            def step_draw():
                if self.current_fig is not fig_ref or self.canvas is None:
                    self._anim_after_id = None
                    return
                frame_t0 = time.perf_counter()
                p = min(1.0, (frame_t0 - t0) / draw_duration)
                update_walkthrough_step(
                    fig_ref, f, method, row, total, prev_row=prev_row,
                    next_row=next_row, progress=p, prepared=prepared,
                )
                self.canvas.restore_region(step_bg)
                for artist in walk_artists:
                    if artist.get_visible():
                        ax.draw_artist(artist)
                self.canvas.blit(ax.bbox)

                if p < 1.0:
                    work_ms = (time.perf_counter() - frame_t0) * 1000.0
                    self._anim_after_id = self.root.after(max(1, int(16.0 - work_ms)), step_draw)
                else:
                    if settle_on_done:
                        self._restore_animated_artists(redraw=True)
                    self._anim_after_id = None
                    if on_done:
                        on_done()

            step_draw()

        if target_view is not None:
            # Keep active bracket borders continuously visible during camera glide on Bisection/False Position
            keep_visible = (prev_row is not None) and (method in ("Bisection", "False Position"))
            if not keep_visible:
                hide_walkthrough_layer(fig_ref)
                glide_extras = None
            else:
                glide_extras = [walk["band"], walk["border_left"], walk["border_right"]]
            glide_dur = 0.34 if (animate and not self.prefers_reduced_motion()) else 0.0
            self._glide_camera(
                fig_ref, target_view[0], target_view[1], duration=glide_dur,
                on_done=run_geometry_sweep,
                extra_artists=glide_extras,
                next_animated=None if (not animate or self.prefers_reduced_motion()) else walk_artists,
                next_tag="walk",
            )
        else:
            run_geometry_sweep(None)

    def start_walkthrough(self, f, method, rows, start_idx=0, delay_ms=0,
                          on_step_cb=None, on_state_cb=None, on_finish_cb=None):
        """Auto-play the numerical method iteration by iteration, then chain on_finish_cb cleanly."""
        self.cancel_animation()
        if not rows or self.current_fig is None or self.canvas is None:
            return

        total = len(rows)
        idx = max(0, min(total - 1, int(start_idx)))
        self._walk_state_cb = on_state_cb
        self.is_walking = True
        if on_state_cb is not None:
            on_state_cb(True)

        # Clean, readable cadence: unhurried on short Newton/Secant runs, brisk on long Bisection runs
        hold_ms = 560 if total <= 5 else (360 if total <= 10 else 240)
        draw_dur = 0.48 if total <= 5 else (0.40 if total <= 10 else 0.34)
        if self.prefers_reduced_motion():
            hold_ms = 520

        fig_ref = self.current_fig

        def play_step(cur_idx, prev_idx):
            if not self.is_walking or self.current_fig is not fig_ref:
                return
            if on_step_cb is not None:
                on_step_cb(cur_idx)

            is_last = (cur_idx + 1 >= total)

            def after_step():
                if not self.is_walking or self.current_fig is not fig_ref:
                    return
                if not is_last:
                    self._anim_after_id = self.root.after(hold_ms, lambda: play_step(cur_idx + 1, cur_idx))
                else:
                    self.is_walking = False
                    self._anim_after_id = None
                    if self._walk_state_cb is not None:
                        self._walk_state_cb(False)
                    if on_finish_cb is not None:
                        on_finish_cb()

            # Never force_reframe on step 0 if the overview already shows step 0 comfortably
            self.show_walkthrough_step(
                f, method, rows, cur_idx, animate=True, prev_idx=prev_idx,
                shrink_to_next=True, draw_duration=draw_dur, force_reframe=False,
                settle_on_done=is_last, on_done=after_step,
            )

        start_delay = 0 if self.prefers_reduced_motion() else max(0, int(delay_ms))
        if start_delay > 0:
            self._anim_after_id = self.root.after(start_delay, lambda: play_step(idx, idx - 1 if idx > 0 else None))
        else:
            play_step(idx, idx - 1 if idx > 0 else None)

    def _resample_curve(self, fig, num_points=650):
        if self._func is None or fig is None:
            return
        ax = getattr(fig, "_numroot_ax", None)
        curve_line = getattr(fig, "_numroot_curve_line", None)
        if ax is None or curve_line is None:
            return
        x_min, x_max = ax.get_xlim()
        if math.isfinite(x_min) and math.isfinite(x_max) and x_max > x_min:
            xs, ys = evaluate_curve(self._func, x_min, x_max, num_points=num_points)
            curve_line.set_data(xs, ys)

    def _on_tk_mousewheel(self, event):
        if self.canvas_widget is None or self.current_fig is None:
            return
        try:
            if self.root.winfo_containing(event.x_root, event.y_root) != self.canvas_widget:
                return
        except Exception:
            return
        ax = getattr(self.current_fig, "_numroot_ax", None)
        if ax is None:
            return
        px = event.x_root - self.canvas_widget.winfo_rootx()
        py = self.canvas_widget.winfo_height() - (event.y_root - self.canvas_widget.winfo_rooty())
        if not ax.bbox.contains(px, py):
            return

        self.cancel_animation()
        self._drag_state = None
        xdata, ydata = ax.transData.inverted().transform((px, py))
        zoom_in = (getattr(event, "num", None) == 4) or (getattr(event, "delta", 0) > 0)
        state = getattr(event, "state", 0)
        self._zoom_axes_at(ax, xdata, ydata, zoom_in=zoom_in, zoom_x=not bool(state & 0x0004), zoom_y=not bool(state & 0x0001))
        return "break"

    def _zoom_axes_at(self, ax, xdata, ydata, zoom_in=True, zoom_x=True, zoom_y=True):
        if xdata is None or ydata is None:
            return
        factor = 0.84 if zoom_in else (1.0 / 0.84)
        cur_xmin, cur_xmax = ax.get_xlim()
        cur_ymin, cur_ymax = ax.get_ylim()
        x_span, y_span = cur_xmax - cur_xmin, cur_ymax - cur_ymin
        new_x_span, new_y_span = x_span * factor, y_span * factor

        x_ok = (max(abs(xdata) * 1e-11, 1e-12) < new_x_span < 1e7) if zoom_x else True
        y_ok = (max(abs(ydata) * 1e-11, 1e-12) < new_y_span < 1e7) if zoom_y else True
        if zoom_x and zoom_y and not (x_ok and y_ok):
            return

        if zoom_x and x_ok:
            rel_x = (xdata - cur_xmin) / x_span if x_span else 0.5
            ax.set_xlim(xdata - rel_x * new_x_span, xdata + (1.0 - rel_x) * new_x_span)
        if zoom_y and y_ok:
            rel_y = (ydata - cur_ymin) / y_span if y_span else 0.5
            ax.set_ylim(ydata - rel_y * new_y_span, ydata + (1.0 - rel_y) * new_y_span)

        self._cached_bg = None
        self._cached_bg_key = None
        self._resample_curve(self.current_fig)
        if self.canvas is not None:
            self.canvas.draw_idle()

    def _on_press(self, event):
        if not event.inaxes:
            return
        self.cancel_animation()
        if event.button == 1 and getattr(event, "dblclick", False):
            self._on_reset_cb()
            return
        if event.button == 1 and self.active_tool is None:
            ax = event.inaxes
            self._drag_state = (ax, event.x, event.y, ax.get_xlim(), ax.get_ylim())
            if self.canvas_widget is not None:
                self.canvas_widget.configure(cursor="fleur")

    def _on_motion(self, event):
        if event.inaxes and event.xdata is not None and event.ydata is not None:
            self.coords_label.config(text=f"x={event.xdata:.5f}  y={event.ydata:.4f}")
        else:
            self.coords_label.config(text="")

        if self._drag_state is not None and event.x is not None and event.y is not None:
            ax, sx, sy, (x0, x1), (y0, y1) = self._drag_state
            if ax.bbox.width > 0 and ax.bbox.height > 0:
                dx = (event.x - sx) / ax.bbox.width * (x1 - x0)
                dy = (event.y - sy) / ax.bbox.height * (y1 - y0)
                ax.set_xlim(x0 - dx, x1 - dx)
                ax.set_ylim(y0 - dy, y1 - dy)
                self._cached_bg = None
                self._cached_bg_key = None
                self._resample_curve(self.current_fig, num_points=260)
                if self.canvas is not None:
                    self.canvas.draw_idle()

    def _on_release(self, _event):
        if self._drag_state is not None:
            self._drag_state = None
            if self.canvas_widget is not None:
                self.canvas_widget.configure(cursor="")
            self._resample_curve(self.current_fig, num_points=650)
            if self.canvas is not None:
                self.canvas.draw_idle()
        elif self.active_tool == "zoom":
            self._cached_bg = None
            self._cached_bg_key = None
            self._resample_curve(self.current_fig, num_points=650)
            if self.canvas is not None:
                self.canvas.draw_idle()
