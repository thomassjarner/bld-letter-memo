from __future__ import annotations
from core.messages import message, compose, error_message
from ui.language import present, tr


import asyncio
import time

import flet as ft
from ui.theme_colors import SUCCESS_COLOR, ThemeAwarePage, show_themed_dialog
from ui.feature_icons import feature_icon
from ui.components.activity_tabs import ActivityHeader
from ui.routes import report_navigation
from ui.components.scheme_picker import scheme_picker, sync_picker
from ui.components.learned_scramble_switch import learned_scramble_switch
from ui.components.timer_case_filters import TimerCaseFilters
from ui.pages.statistics_page import StatisticsPage

from core.scramble_generator import ScrambleGenerator
from core.training_statistics import effective_time as _effective_centiseconds, format_time as _format_centiseconds, trimmed_time
from ui.design import activity_card, page_heading, panel, eyebrow


def _wca_average(solves, count: int):
    """Return centiseconds, 'DNF', or None using WCA-style trimmed average."""
    if len(solves) < count:
        return None
    return trimmed_time([None if s.dnf else _effective_centiseconds(s) for s in solves[-count:]])


@ft.control
class PracticePage(ThemeAwarePage, ft.Column):
    @property
    def state(self):
        # BaseControl.data is a Flet skip_field(), so Python-only AppState
        # never enters the browser serialization protocol.
        return self.data

    open_memo_callback = None
    open_analysis_callback = None
    open_timer_callback = None
    open_practice_callback = None

    """Practice hub plus Blind Timer.

    Uses ft.KeyboardListener's real on_key_down/on_key_up events (added
    after this app was first built for Flet 0.24, which only exposed a
    global key-down stream). Hold Space to arm (turns green after a short
    delay), release once armed to start; any key stops a running timer.

    All timed/delayed behavior (arm delay, live elapsed-seconds display,
    copy-notice fade) runs as asyncio tasks via page.run_task rather than
    background threads: raw OS threads (threading.Thread) cannot be
    created inside Flet's Pyodide/web runtime ("can't start new thread"),
    only real desktop mode. asyncio tasks work in both.
    """

    HOLD_ARM_SECONDS = 0.10
    SPACE_KEYS = (" ", "Space")


    def init(self):
        self.expand = True
        self.spacing = 0
        # The Practice hub may scroll, but the timer view itself is deliberately
        # fixed to the available app viewport. Solve history gets its own
        # independent scroll area instead of making the whole page taller.
        self.scroll = ft.ScrollMode.AUTO
        self.generator = ScrambleGenerator()
        self.learned_only = False
        self.case_filters = self._filter_editor = None
        self.learned_switch = learned_scramble_switch(self._change_learned)
        self.filter_button = ft.IconButton(ft.Icon(ft.Icons.TUNE, size=20, semantics_label=tr('Scramble case filters')),
            tooltip=tr('Scramble case filters'), width=36, height=36, padding=6, on_click=self._open_case_filters)
        self._filter_controls = ft.Row([self.learned_switch, self.filter_button], tight=True, spacing=0)

        self.mode = "menu"
        self.active = False
        self.activity_tab = "train"
        self.statistics = None

        self._scramble_context_key = None
        self._scramble_error = ""
        try:
            self.current_scramble = self._generate_scramble()
        except ValueError as ex:
            self.current_scramble = ""
            self._scramble_error = error_message(ex)
        self.scramble_stack = [self.current_scramble]
        self.scramble_index = 0

        self.running = False
        self.holding_space = False
        self.armed = False
        self.started_at = 0.0
        self.last_display_second = -1
        self.last_solve_index = None
        self.keyboard_listener: ft.KeyboardListener | None = None

        self.scramble_text = ft.Text(present(self.current_scramble), size=17, selectable=True, font_family="monospace", color=ft.Colors.ON_SURFACE)
        self.timer_text = ft.Text("0.00", size=68, weight=ft.FontWeight.W_500, font_family="monospace", color=ft.Colors.ON_SURFACE)
        self.status_text = ft.Text(present(self._scramble_error), size=14, color=ft.Colors.ON_SURFACE)
        self.stats_text = ft.Text("", color=ft.Colors.ON_SURFACE)
        self.copy_notice = ft.Text("", opacity=0, animate_opacity=300, size=12, color=ft.Colors.ON_SURFACE)
        self._copy_notice_token = 0
        # Keep this ListView mounted and give it an explicit viewport. Flet web
        # can otherwise let a nested expanding history list grow past the page.
        self.history = ft.ListView(spacing=0, scroll=ft.ScrollMode.ALWAYS,
                                   build_controls_on_demand=True)
        self.history_limit = 50
        self.history_sort = message('newest')
        self._history_session = self.state.data.active_practice_session
        self.history_meta = ft.Text("", size=11, color=ft.Colors.ON_SURFACE_VARIANT,
                                    expand=True, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS)
        self.older_solves_button = ft.IconButton(ft.Icons.EXPAND_MORE, width=28, height=28, padding=2,
            tooltip=tr('Show 50 more solves in this order'), on_click=self._load_older_solves)
        self.date_sort_button = ft.TextButton(tr('Newest'), height=28, width=68,
            on_click=lambda e: self._sort_history('date'))
        self.time_sort_button = ft.TextButton(tr('Fastest'), height=28, width=68,
            on_click=lambda e: self._sort_history(message('time')))
        self.metric_values = [ft.Text("—", size=15, weight=ft.FontWeight.W_600,
                                      color=ft.Colors.ON_SURFACE) for _ in range(3)]
        self._viewport = (1400, 760)
        self.scheme_dropdown = scheme_picker(self.state, self._choose_scheme)
        self._timing_scheme = self.state.data.active_scheme
        self.session_dropdown = ft.Dropdown(
            label=tr('Session'),
            width=150, height=44, dense=True,
            value=self.state.data.active_practice_session,
            options=[ft.DropdownOption(name, present(self.state.practice_session_labels[name]))
                     for name in self.state.practice_session_names],
            on_select=self._switch_session,
            tooltip=tr('Session 1: full cube. Edges only: corners solved. Corners only: edges solved; with 3-style, 50% of cases swap your buffer and helper edges for parity.'),
        color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))

        self.previous_scramble_button = ft.IconButton(
            ft.Icons.CHEVRON_LEFT, tooltip=tr('Previous scramble'),
            on_click=self._previous_scramble, disabled=True,
        )
        self.new_scramble_button = ft.IconButton(
            ft.Icons.CHEVRON_RIGHT, tooltip=tr('Next scramble'), on_click=self._new_scramble,
        )
        self.scramble_memo_button = ft.IconButton(feature_icon('memo', 20),
            tooltip=tr('Scramble Memo · current scramble'), width=32, height=32, padding=4,
            disabled=not self.current_scramble or bool(self._scramble_error),
            on_click=lambda e: self._open_current_memo())
        self.corner_walkthrough_button = ft.IconButton(feature_icon('walkthrough', 20),
            tooltip=tr('3-style analysis · current scramble'), width=32, height=32, padding=4,
            disabled=not self.current_scramble or bool(self._scramble_error),
            on_click=lambda e: self._open_analysis(self.current_scramble))
        for button in (self.previous_scramble_button, self.new_scramble_button):
            button.width = button.height = 32
            button.padding = 4
        self.success_button = ft.OutlinedButton(
            tr('Success'), icon=ft.Icons.CHECK_CIRCLE, on_click=lambda e: self._mark_last("ok"), disabled=True
        )
        self.plus2_button = ft.OutlinedButton(
            "+2", icon=ft.Icons.ADD, on_click=lambda e: self._mark_last("plus2"), disabled=True
        )
        self.dnf_button = ft.OutlinedButton(
            tr('DNF'), icon=ft.Icons.CANCEL, on_click=lambda e: self._mark_last("dnf"), disabled=True
        )
        self.memo_button = ft.OutlinedButton(
            tr('Scramble Memo'), icon=feature_icon('memo', 18), tooltip=tr('Scramble Memo · last solve'),
            on_click=self._take_last_to_memo, disabled=True,
        )
        self.corner_analysis_button = ft.OutlinedButton(
            tr('3-style analysis'), icon=feature_icon('walkthrough', 18),
            tooltip=tr('3-style analysis · last solve'),
            on_click=self._take_last_to_corner_analysis, disabled=True)
        for button in (self.success_button, self.plus2_button, self.dnf_button, self.memo_button, self.corner_analysis_button):
            button.style = ft.ButtonStyle(padding=ft.Padding.symmetric(horizontal=10, vertical=9))

        self._show_menu(update=False)
        self._refresh_stats_and_history(update=False)

    # ---- navigation inside Practice -------------------------------------

    def _practice_card(self, title: str, subtitle: str, icon, enabled: bool, on_click=None):
        return activity_card(title, subtitle, icon,
            message('Open Blind Timer') if enabled else message('Coming soon'),
            on_click=on_click, enabled=enabled)

    def show_menu(self, update: bool = True):
        self._show_menu(update=update)

    def show_timer(self, update: bool = True):
        self._show_timer(update=update)

    def _open_timer_from_practice(self, e=None):
        if self.open_timer_callback:
            self.open_timer_callback()
        else:
            self._show_timer()

    def _back_to_practice(self, e=None):
        if self.activity_tab == "stats":
            self._select_activity_tab("train")
            return
        if self.running:
            return
        if self.open_practice_callback:
            self.open_practice_callback()
        else:
            self._show_menu()

    def _show_menu(self, e=None, update=True):
        if self.running:
            return
        self.mode = "menu"
        self.scroll = ft.ScrollMode.AUTO
        self._reset_hold_state()
        self.spacing = 12
        self.controls = [
            page_heading(message('Practice'), message('Choose a focused session. Build confidence one attempt at a time.'), message('03 / Repetition')),
            ft.ResponsiveRow([
                self._practice_card(message('Blind Timer'), message('Generate scrambles, time full blind attempts, and review your session history.'),
                                    ft.Icons.TIMER, True, self._open_timer_from_practice),
                self._practice_card(message('Progressive Memo'), message('Memo a real cube one pair at a time, then recall it.'),
                                    ft.Icons.PSYCHOLOGY, False),
                self._practice_card(message('Delayed Recall'), message('Memo, wait for a countdown, then type what you remember.'),
                                    ft.Icons.HOURGLASS_BOTTOM, False),
                self._practice_card(message('Letter Pair Drill'), message('Build fast, reliable pair-to-word recall from your dictionary.'),
                                    ft.Icons.BOLT, False),
            ], spacing=12, run_spacing=12),
            ft.Text(tr('Blind Timer is ready to use. The other three activities are planned.'),
                    size=12, color=ft.Colors.ON_SURFACE_VARIANT),
        ]
        if update:
            self._safe_update()

    def _show_timer(self, e=None, update=True):
        self.mode = "timer"
        self.activity_tab = "train"
        self.scroll = None
        self.spacing = 12

        self.scramble_text.expand = True
        self._scramble_actions = ft.Row([self.previous_scramble_button, self.new_scramble_button,
                                        self.scramble_memo_button, self.corner_walkthrough_button], spacing=0, tight=True)
        self._scramble_panel = panel(None, padding=12)
        self._scramble_compact = None
        self._timer_hint = ft.Text(tr('Hold Space to arm · Release to start · Any key to stop'),
                                  size=11, color=ft.Colors.ON_SURFACE_VARIANT,
                                  text_align=ft.TextAlign.CENTER)
        self._timer_stage = panel(ft.Column([
            self.timer_text, self.status_text, self._timer_hint, self.copy_notice,
        ], spacing=8, alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER), padding=16)
        self._result_row = ft.Row([
            self.success_button, self.plus2_button, self.dnf_button, self.memo_button, self.corner_analysis_button,
        ], spacing=8, run_spacing=4, wrap=True, alignment=ft.MainAxisAlignment.CENTER)
        self._stats_panel = panel(ft.Row([
            ft.Row([ft.Text(present(label), size=13, color=ft.Colors.ON_SURFACE_VARIANT), value], spacing=8, tight=True)
            for label, value in zip((message('Success / total'), "Ao5", "Ao12"), self.metric_values)
        ], spacing=24, vertical_alignment=ft.CrossAxisAlignment.CENTER), padding=ft.Padding.symmetric(horizontal=14, vertical=6))
        self._timer_workspace = ft.Column([
            self._timer_stage, self._result_row, self._stats_panel,
        ], spacing=12)

        self._stats_button = ft.IconButton(ft.Icons.INSIGHTS, tooltip=tr('Session statistics'),
                                           on_click=self._show_session_stats, visible=False)
        self.history_panel = panel(ft.Column([
            ft.Container(ft.Row([
                ft.Text(tr('Session history'), size=15, weight=ft.FontWeight.W_600,
                        color=ft.Colors.ON_SURFACE, expand=True),
                self._stats_button,
                ft.IconButton(ft.Icons.DELETE_SWEEP_OUTLINED, tooltip=tr('Reset session'),
                              icon_size=18, on_click=self._confirm_reset),
            ], spacing=2), height=32),
            self.history,
            ft.Container(ft.Row([
                self.history_meta, self.date_sort_button, self.time_sort_button, self.older_solves_button,
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, spacing=4), height=28),
        ], spacing=8), padding=12)
        self._main_region = ft.Column(spacing=0)
        self.activity_header = ActivityHeader(message('Blind Timer'), self._back_to_practice, self.session_dropdown,
                                              message('Timer'), self._select_activity_tab, scheme=self.scheme_dropdown)
        self._timer_body = ft.Column([
            self._scramble_panel,
            self._main_region,
        ], spacing=12, expand=True)
        # Reflow updates the existing body. The KeyboardListener is created
        # once and stays mounted through resizing, theme changes, and history.
        self.keyboard_listener = ft.KeyboardListener(
            content=present(self._timer_body), autofocus=True,
            on_key_down=self._on_key_down, on_key_repeat=self._on_key_repeat,
            on_key_up=self._on_key_up, expand=True,
        )
        self.body_host = ft.Container(content=present(self.keyboard_listener), expand=True)
        self.controls = [self.activity_header.view, self.body_host]
        self._timer_layout_wide = None
        self.set_viewport(*self._viewport)
        self._refresh_stats_and_history(update=False)
        if update:
            self._safe_update()
            self._focus_keyboard_listener()

    def set_viewport(self, width, height):
        """Bound both panels to available space without rebuilding keyboard input."""
        self._viewport = (max(1,float(width)),max(1,float(height)))
        width, height = max(280,self._viewport[0]),max(300,self._viewport[1])
        if self.mode != "timer" or not hasattr(self, "_main_region"):
            return
        self.width, self.height = width, height
        self.activity_header.resize(self._viewport[0])
        self.body_host.width = self._viewport[0]
        self.body_host.height = max(1,self._viewport[1]-self.activity_header.view.height-self.spacing)
        if self.statistics is not None:
            self.statistics.set_viewport(self.body_host.width,self.body_host.height)
        wide = width >= 1000
        compact = width < 800
        if compact != self._scramble_compact:
            self._scramble_compact = compact
            self.scramble_text.expand = not compact
            if compact:
                # Keep the entire sequence readable even when the offline setup is long.
                self._scramble_panel.content = ft.Column([
                    ft.Column([self.scramble_text], expand=True, scroll=ft.ScrollMode.AUTO),
                    ft.Row([self._filter_controls, self._scramble_actions], wrap=True, spacing=4, run_spacing=0,
                           alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ], spacing=2)
            else:
                self._scramble_panel.content = ft.Row(
                    [self.scramble_text, self._scramble_actions, self._filter_controls], spacing=10)
        scramble_height = (160 if width < 375 else 124) if compact else (76 if wide else 90)
        main_height = max(120, height - self.activity_header.view.height - scramble_height - 24)
        # Very short phone windows can scroll the complete workspace rather
        # than clip the second row of named analysis actions or history footer.
        short = not wide and main_height < 240
        self._timer_body.scroll = ft.ScrollMode.AUTO if short else None
        if short:
            main_height = 240
        self._scramble_panel.height = scramble_height
        self._scramble_panel.width = width
        self._timer_body.width = width
        self.scramble_text.size = 17 if wide else 14
        self.session_dropdown.width = min(150, max(86, width - 182))
        self.success_button.content = present(message('Success') if width >= 600 else message('OK'))
        for button in (self.success_button, self.plus2_button, self.dnf_button, self.memo_button, self.corner_analysis_button):
            button.height = 30 if width < 600 else 36
            button.style = ft.ButtonStyle(
                padding=ft.Padding.symmetric(horizontal=6 if width < 600 else 10, vertical=4),
                text_style=ft.TextStyle(size=11 if width < 600 else 13))
        self._stats_panel.visible = wide
        self._stats_button.visible = not wide
        if wide:
            history_width = min(420, max(340, width * 0.29))
            timer_width = width - history_width - 20
            history_height = timer_height = main_height
            self._timer_workspace.expand = True
            self.history_panel.width = history_width
            if self._timer_layout_wide is not True:
                self._timer_workspace.controls = [self._timer_stage, self._result_row, self._stats_panel]
                self._main_region.controls = [ft.Row([
                    self._timer_workspace, self.history_panel,
                ], spacing=20, vertical_alignment=ft.CrossAxisAlignment.STRETCH)]
        else:
            timer_width = width
            history_height = min(220, max(100, main_height * 0.37))
            history_height = min(history_height, main_height - 72)
            timer_height = main_height - history_height - 12
            self._timer_workspace.expand = False
            self.history_panel.width = width
            if self._timer_layout_wide is not False:
                self._timer_workspace.controls = [self._timer_stage, self._result_row]
                self._main_region.controls = [ft.Column([
                    self._timer_workspace, self.history_panel,
                ], spacing=12)]
        self._timer_layout_wide = wide
        self._main_region.controls[0].height = main_height
        self._timer_workspace.width = timer_width
        self._timer_workspace.height = timer_height
        self._timer_stage.width = timer_width
        self._stats_panel.width = timer_width
        self._result_row.width = timer_width
        self._stats_panel.height = 40
        self._result_row.height = 64 if width < 600 else 40
        # Desktop gives the time the full remaining left panel. Compact
        # screens keep statistics accessible from the history header.
        self._timer_stage.height = max(24, timer_height - (self._result_row.height + (self._stats_panel.height + 24 if wide else 12)))
        self._timer_stage.content.controls = [self.timer_text]
        if self._timer_stage.height >= 64:
            self._timer_stage.content.controls.append(self.status_text)
        if self._timer_stage.height >= 128:
            self._timer_stage.content.controls.append(self._timer_hint)
        if self._timer_stage.height >= 160:
            self._timer_stage.content.controls.append(self.copy_notice)
        self._timer_stage.tooltip = tr('Hold Space to arm · Release to start · Any key to stop')
        self.history_panel.height = history_height
        self.history.height = max(1, history_height - 100)
        self._main_region.height = main_height
        self._main_region.width = width
        self._timer_width = timer_width
        self._adjust_timer_font()

    def _adjust_timer_font(self):
        if hasattr(self, "_timer_stage"):
            glyphs = max(7, len(self.timer_text.value or "0.00"))
            self.timer_text.size = max(22, min(128, self._timer_stage.height * 0.34,
                                             (self._timer_width - 32) / (glyphs * 0.62)))

    def _load_older_solves(self, e=None):
        self.history_limit += 50
        self._refresh_stats_and_history()
        self._focus_keyboard_listener()

    def _sort_history(self, kind):
        if kind == 'date':
            self.history_sort = message('oldest') if self.history_sort == 'newest' else message('newest')
        else:
            self.history_sort = message('slowest') if self.history_sort == 'fastest' else message('fastest')
        self.history_limit = 50
        self._refresh_stats_and_history()
        if self.page is not None:
            self.page.run_task(self._scroll_history_top, self.history_sort)
        self._focus_keyboard_listener()

    async def _scroll_history_top(self, order):
        await asyncio.sleep(0)
        if order != self.history_sort: return
        try:
            await self.history.scroll_to(offset=0, duration=0)
        except Exception:
            pass

    def _show_session_stats(self, e=None):
        dialog = ft.AlertDialog(
            title=ft.Text(tr('Session statistics'), color=ft.Colors.ON_SURFACE),
            content=ft.Text(present(self.stats_text.value.replace('    ', '\n')),
                            color=ft.Colors.ON_SURFACE),
            actions=[ft.TextButton(tr('Close'), on_click=lambda e: self._close_session_stats())],
        )
        show_themed_dialog(self.page, dialog, self.state.data.dark_mode, self.state.data.light_theme)

    def _select_activity_tab(self, tab, *, update=True, from_history=False):
        if tab not in {"train", "stats"} or (not from_history and (self.running or self.holding_space)):
            self.activity_header.select(self.activity_tab)
            if update: self._safe_update()
            return
        if tab == self.activity_tab:
            return
        if self.holding_space:
            self._reset_hold_state()
        self.activity_tab = tab
        self.activity_header.select(tab)
        self.set_viewport(*self._viewport)
        if tab == "stats":
            if self.statistics is None:
                self.statistics = StatisticsPage(source="timer", data=self.state)
            self.statistics.set_viewport(self.body_host.width,self.body_host.height)
            self.statistics.open_for(self.state.data.active_practice_session)
            self.body_host.content = present(self.statistics)
        else:
            self.body_host.content = present(self.keyboard_listener)
            self.refresh(update=False)
        if update:
            self._safe_update()
            if tab == "train":
                self._focus_keyboard_listener()
        report_navigation(self)

    def _close_session_stats(self):
        self.page.pop_dialog()
        self._focus_keyboard_listener()

    def set_active(self, active: bool):
        self.active = bool(active)
        if not self.active:
            self._reset_hold_state()
        elif self.mode == "timer" and self.activity_tab == "train":
            self._focus_keyboard_listener()

    def refresh(self, update: bool = True):
        if self.activity_tab == "stats":
            self.statistics.open_for(self.state.data.active_practice_session)
            if update:
                self._safe_update()
            return
        self.session_dropdown.value = self.state.data.active_practice_session
        self._sync_scheme_picker()
        if not self.running and not self.holding_space:
            self._sync_scramble_context()
        self._refresh_stats_and_history(update=False)
        if update and self.page is not None:
            self.update()

    def _sync_scheme_picker(self):
        locked = self.running or self.holding_space
        if not locked:
            self._timing_scheme = self.state.data.active_scheme
        sync_picker(self.scheme_dropdown, self.state, locked=locked, snapshot=self._timing_scheme)

    def _choose_scheme(self, e):
        if not (self.running or self.holding_space) and self.activity_tab == 'train':
            if self.state.switch_scheme(e.control.value):
                # Full scrambles and compatible focused scrambles can stay on
                # the cube; regenerate only when its required constraints change.
                self._sync_scramble_context()
            self._focus_keyboard_listener()
        self._safe_update()

    def _switch_session(self, e):
        if self.running or self.holding_space:
            # Do not move a running solve between sessions.
            e.control.value = self.state.data.active_practice_session
            self._safe_update()
            return
        name = e.control.value
        try:
            scramble = self._generate_scramble(name)
        except ValueError as ex:
            if not self.learned_only:
                e.control.value = self.state.data.active_practice_session
                self.status_text.value = present(error_message(ex))
                self._safe_update()
                return
            self._scramble_context_key = self._scramble_context(name)
            self._scramble_error = error_message(ex)
            scramble = ""
        self.state.switch_practice_session(name)
        self.last_solve_index = None
        self._replace_scrambles(scramble)
        self.timer_text.value = "0.00"
        self.timer_text.color = ft.Colors.ON_SURFACE
        self.status_text.value = present(self._scramble_error)
        self.memo_button.disabled = True
        self.success_button.disabled = True
        self.plus2_button.disabled = True
        self.dnf_button.disabled = True
        self._refresh_stats_and_history(update=False)
        self._safe_update()
        self._focus_keyboard_listener()

    def _scramble_context(self, session=None):
        session = session or self.state.data.active_practice_session
        category = self.state.practice_session_category(session)
        scheme = self.state.active_scheme
        if self.learned_only:
            from core.learned_scrambles import training_context
            return (session, 'filtered', training_context(scheme, self.state.data.corner_case_library, category,
                    allow_cycle_breaks=self.state.data.practice_allow_cycle_breaks, case_filters=self.case_filters))
        if category == "all":
            return (session,)
        frame = ((scheme.memo_up, scheme.memo_front) if scheme and not scheme.scramble_from_own_orientation
                 else ('W', 'G'))
        parity = ((scheme.edges.buffer_sticker or scheme.edges.buffer_piece, scheme.edge_parity_partner or 'UR')
                  if category == 'corners' and scheme and scheme.three_style_enabled else None)
        return (session, frame, parity)

    def _generate_scramble(self, session=None):
        session = session or self.state.data.active_practice_session
        category = self.state.practice_session_category(session)
        if self.learned_only:
            scramble = self.generator.generate(category=category, scheme=self.state.active_scheme,
                learned_records=self.state.data.corner_case_library, case_filters=self.case_filters,
                allow_cycle_breaks=self.state.data.practice_allow_cycle_breaks)
        else:
            scramble = (self.generator.generate() if category == "all" else
                        self.generator.generate(category=category, scheme=self.state.active_scheme))
        self._scramble_context_key = self._scramble_context(session)
        self._scramble_error = ""
        return scramble

    def _replace_scrambles(self, scramble):
        self.current_scramble = scramble
        self.scramble_stack = [scramble]
        self.scramble_index = 0
        self.scramble_text.value = present(scramble or self._scramble_error)
        self.previous_scramble_button.disabled = True

    def _sync_scramble_context(self):
        context = self._scramble_context()
        if self._scramble_context_key == context and (self.learned_only or not self._scramble_error):
            return not self._scramble_error
        if self._scramble_context_key and self._scramble_context_key[0] != self.state.data.active_practice_session:
            # Import/restore may change sessions without the dropdown handler.
            self.last_solve_index = None
            for button in (self.memo_button, self.success_button, self.plus2_button, self.dnf_button):
                button.disabled = True
            self.timer_text.value = "0.00"
            self.timer_text.color = ft.Colors.ON_SURFACE
        try:
            scramble = self._generate_scramble()
        except ValueError as ex:
            self._scramble_context_key = context
            self._scramble_error = error_message(ex)
            self._replace_scrambles("")
            self.status_text.value = present(self._scramble_error)
            return False
        self._replace_scrambles(scramble)
        self.status_text.value = ""
        return True

    def _change_learned(self, e):
        if self.running or self.holding_space:
            self.learned_switch.value = self.learned_only
        else:
            self.learned_only = bool(e.control.value)
            self._sync_scramble_context()
            self._focus_keyboard_listener()
        self._safe_update()

    def _open_case_filters(self, e=None):
        if self.running or self.holding_space or self.activity_tab != 'train': return
        editor = TimerCaseFilters(self.state, self.state.practice_session_category(self.state.data.active_practice_session),
                                  self.case_filters, self._viewport, self._apply_case_filters)
        self._filter_editor = editor
        def dismissed(e):
            if self._filter_editor is editor:
                self._filter_editor = None
                self._focus_keyboard_listener()
        editor.dialog.on_dismiss = dismissed
        if self.page is not None: editor.open(self.page)
        return editor

    def _apply_case_filters(self, filters):
        if self.running or self.holding_space: return
        self.case_filters = filters
        self.learned_only = self.learned_switch.value = True
        self.learned_switch.label = tr('Filtered cases') if filters is not None else tr('Learned cases only')
        self.learned_switch.tooltip = (tr('Use the case filters selected for this timer.') if filters is not None else
                                      tr('Use only 3-style cases marked Learned in Method Library.'))
        self._sync_scramble_context()
        self._safe_update()

    # ---- keyboard/timer --------------------------------------------------

    def _on_key_repeat(self, e):
        # Repeated Space key-down events are intentionally ignored. The timer
        # is armed from the first key-down and starts only on key-up.
        return

    def _focus_keyboard_listener(self):
        # In Flet 0.86 focus() is async. Calling it without awaiting only creates
        # a coroutine and does not reliably move browser focus, which can leave
        # the timer deaf to Space after navigation.
        if self.active and self.activity_tab == "train" and self.page is not None:
            self.page.run_task(self._focus_keyboard_listener_async)

    async def _focus_keyboard_listener_async(self):
        try:
            if (self.active and self.activity_tab == "train" and self.keyboard_listener is not None
                    and self.keyboard_listener.page is not None):
                await self.keyboard_listener.focus()
        except Exception:
            # Autofocus remains as a fallback when the control is first mounted.
            pass

    def _reset_hold_state(self):
        self.holding_space = False
        self.armed = False
        if not self.running:
            self.timer_text.color = ft.Colors.ON_SURFACE

    def _on_key_down(self, e: ft.KeyDownEvent):
        if self._filter_editor and self._filter_editor.dialog.open: return
        if not self.active or self.mode != "timer" or self.activity_tab != "train":
            return

        now = time.monotonic()

        # While running, any key stops the timer.
        if self.running:
            self._stop_timer(now)
            return

        # After a solve has stopped, quick keyboard result shortcuts:
        # D = DNF; + or 2 = +2. Space remains reserved for arming the next solve.
        key = (e.key or "").upper()
        if self.last_solve_index is not None and not self.holding_space:
            if key == "D":
                self._mark_last("dnf")
                return
            if e.key in {"+", "2", "Add", "NumpadAdd"}:
                self._mark_last("plus2")
                return

        if e.key in self.SPACE_KEYS and not self.holding_space:
            prior_context = self._scramble_context_key
            if not self._sync_scramble_context():
                self._safe_update()
                return
            if self.learned_only and prior_context != self._scramble_context_key:
                self.status_text.value = tr('Scramble updated. Use the new scramble before starting.')
                self._safe_update()
                return
            self._timing_scheme = self.state.data.active_scheme
            self.holding_space = True
            self.armed = False
            self.status_text.value = ""
            self.timer_text.value = "0.00"
            self.timer_text.color = ft.Colors.ON_SURFACE
            self._safe_update()
            self.page.run_task(self._arm_after_delay)

    def _on_key_up(self, e: ft.KeyUpEvent):
        if not self.active or self.mode != "timer" or self.activity_tab != "train":
            return
        if e.key not in self.SPACE_KEYS or not self.holding_space:
            return

        now = time.monotonic()
        if self.armed:
            self.holding_space = False
            self.armed = False
            self._start_timer(now)
        else:
            # Released before the arm delay elapsed -- a quick tap, not a
            # hold. Cancel rather than starting the timer.
            self._reset_hold_state()
            self.status_text.value = ""
            self._safe_update()

    async def _arm_after_delay(self):
        await asyncio.sleep(self.HOLD_ARM_SECONDS)
        if self.holding_space and not self.armed and self.active and self.mode == "timer" and not self.running:
            self.armed = True
            self.timer_text.color = SUCCESS_COLOR
            self._safe_update()

    async def _tick_loop(self):
        while self.running:
            await asyncio.sleep(0.2)
            if not self.running:
                break
            now = time.monotonic()
            elapsed = max(0.0, now - self.started_at)
            whole = int(elapsed)
            if whole != self.last_display_second:
                self.last_display_second = whole
                if whole >= 60:
                    m, s = divmod(whole, 60)
                    self.timer_text.value = present(compose('{0}:{1:02d}', m, s))
                else:
                    self.timer_text.value = present(str(whole))
                if self.active and self.activity_tab == "train":
                    self._safe_update()

    def _start_timer(self, now: float):
        if self._scramble_error or not self.current_scramble:
            return
        self.running = True
        self.started_at = now
        self.last_display_second = -1
        self.timer_text.color = ft.Colors.ON_SURFACE
        self.status_text.value = tr('RUNNING — press any key to stop')
        self.previous_scramble_button.disabled = True
        self.new_scramble_button.disabled = True
        self.success_button.disabled = True
        self.plus2_button.disabled = True
        self.dnf_button.disabled = True
        self.memo_button.disabled = True
        self._safe_update()
        self.page.run_task(self._tick_loop)

    def _stop_timer(self, now: float):
        elapsed = max(0.0, now - self.started_at)
        self.running = False
        centiseconds = max(0, int(round(elapsed * 100)))
        solved_scramble = self.current_scramble
        self.timer_text.value = present(_format_centiseconds(centiseconds))
        self.timer_text.color = ft.Colors.ON_SURFACE
        self.status_text.value = tr('Stopped — mark Success, +2, or DNF')
        self.last_solve_index = self.state.add_practice_solve(
            centiseconds, solved_scramble, dnf=False, plus2=False
        )
        self.success_button.disabled = False
        self.plus2_button.disabled = False
        self.dnf_button.disabled = False
        self.memo_button.disabled = False
        self.new_scramble_button.disabled = False

        # Prepare the next scramble immediately, while leaving the just-finished
        # time and result controls on screen. The result buttons still refer to
        # last_solve_index, i.e. the solve that just ended.
        self._advance_to_fresh_scramble_preserving_result()

        self._refresh_stats_and_history(update=False)
        self._safe_update()
        self._focus_keyboard_listener()

    def _advance_to_fresh_scramble_preserving_result(self):
        if self._scramble_context_key != self._scramble_context():
            self._sync_scramble_context()
            return
        if self.scramble_index < len(self.scramble_stack) - 1:
            self.scramble_index += 1
        else:
            if not self._append_generated_scramble():
                return
            self.scramble_index += 1
        self.current_scramble = self.scramble_stack[self.scramble_index]
        self.scramble_text.value = present(self.current_scramble)
        self.previous_scramble_button.disabled = self.scramble_index <= 0

    def _update_analysis_availability(self):
        self._sync_scheme_picker()
        self.learned_switch.disabled = self.running or self.holding_space
        self.filter_button.disabled = self.learned_switch.disabled
        self.session_dropdown.disabled = self.running or self.holding_space
        if hasattr(self, "activity_header"):
            self.activity_header.picker.disabled = self.running or self.holding_space
        current_disabled = self.running or self.holding_space or not self.current_scramble or bool(self._scramble_error)
        eligible = self.last_solve_index is not None and 0 <= self.last_solve_index < len(self.state.data.practice_solves)
        result_disabled = self.running or self.holding_space or not eligible
        for button, name, size, disabled in (
                (self.scramble_memo_button, 'memo', 20, current_disabled),
                (self.corner_walkthrough_button, 'walkthrough', 20, current_disabled),
                (self.memo_button, 'memo', 18, result_disabled),
                (self.corner_analysis_button, 'walkthrough', 18, result_disabled)):
            button.disabled = disabled
            if getattr(button, '_analysis_disabled', None) != disabled:
                button.icon = feature_icon(name, size, muted=disabled)
                button._analysis_disabled = disabled

    def _safe_update(self):
        self._update_analysis_availability()
        self._adjust_timer_font()
        if self.page is not None:
            self.update()

    # ---- scramble / result controls -------------------------------------

    def _show_scramble_at_index(self):
        self.current_scramble = self.scramble_stack[self.scramble_index]
        self.scramble_text.value = present(self.current_scramble)
        self.previous_scramble_button.disabled = self.scramble_index <= 0

        # If this scramble already has a solve, restore its latest saved result
        # so a user can go back and capture the time + scramble together.
        matching = [
            (i, s) for i, s in enumerate(self.state.data.practice_solves)
            if s.scramble == self.current_scramble
        ]
        if matching:
            idx, solve = matching[-1]
            self.last_solve_index = idx
            if solve.dnf:
                self.timer_text.value = present(f'DNF ({_format_centiseconds(solve.centiseconds)})')
                self.status_text.value = tr('Previous scramble — saved result: DNF')
            else:
                effective = _effective_centiseconds(solve)
                self.timer_text.value = present(_format_centiseconds(effective) + ('+' if getattr(solve, 'plus2', False) else ''))
                self.status_text.value = tr('Previous scramble — saved result')
            self.memo_button.disabled = False
            self.success_button.disabled = False
            self.plus2_button.disabled = False
            self.dnf_button.disabled = False
        else:
            self.last_solve_index = None
            # Keep the last displayed result on screen. It resets to 0.00 only
            # when Space is held to arm the next solve.
            self.status_text.value = ""
            self.memo_button.disabled = True
            self.success_button.disabled = True
            self.plus2_button.disabled = True
            self.dnf_button.disabled = True
        self.timer_text.color = ft.Colors.ON_SURFACE

    def _append_generated_scramble(self):
        try:
            self.scramble_stack.append(self._generate_scramble())
            return True
        except ValueError as ex:
            self._scramble_error = error_message(ex)
            self._replace_scrambles("")
            self.status_text.value = present(self._scramble_error)
            return False

    def _new_scramble(self, e=None):
        if self.running or self.holding_space:
            return
        if not self._sync_scramble_context():
            self._safe_update()
            return
        if self.scramble_index < len(self.scramble_stack) - 1:
            self.scramble_index += 1
        else:
            if not self._append_generated_scramble():
                self._safe_update()
                return
            self.scramble_index += 1
        self._show_scramble_at_index()
        self._safe_update()
        self._focus_keyboard_listener()

    def _previous_scramble(self, e=None):
        if self.running or self.scramble_index <= 0:
            return
        if not self._sync_scramble_context() or self.scramble_index <= 0:
            self._safe_update()
            return
        self.scramble_index -= 1
        self._show_scramble_at_index()
        self._safe_update()
        self._focus_keyboard_listener()

    def _mark_last(self, result: str):
        if self.last_solve_index is None:
            return
        solves = self.state.data.practice_solves
        if not (0 <= self.last_solve_index < len(solves)):
            return

        solve = solves[self.last_solve_index]
        raw_time = _format_centiseconds(solve.centiseconds)

        if result == "dnf":
            self.state.set_practice_solve_result(self.last_solve_index, dnf=True, plus2=False)
            self.timer_text.value = present(f'DNF ({raw_time})')
            self.status_text.value = tr('DNF')
        elif result == "plus2":
            self.state.set_practice_solve_result(self.last_solve_index, dnf=False, plus2=True)
            # Show the penalized time immediately. Internally the solve keeps
            # its measured time plus a +2 flag, so stats still use 37.26 for
            # a measured 35.26 without losing the original measurement.
            self.timer_text.value = present(_format_centiseconds(solve.centiseconds + 200) + '+')
            self.status_text.value = "+2"
        else:
            self.state.set_practice_solve_result(self.last_solve_index, dnf=False, plus2=False)
            self.timer_text.value = present(raw_time)
            self.status_text.value = tr('Success')
        self._refresh_stats_and_history(update=False)
        self._safe_update()
        self._focus_keyboard_listener()

    def _take_last_to_memo(self, e=None):
        if self.last_solve_index is None or not self.open_memo_callback:
            return
        solves = self.state.data.practice_solves
        if 0 <= self.last_solve_index < len(solves):
            self.open_memo_callback(solves[self.last_solve_index].scramble)

    def _open_solve_memo(self, scramble: str):
        if self.open_memo_callback:
            self.open_memo_callback(scramble)

    def _open_current_memo(self):
        if not self.running and not self.holding_space and self.current_scramble and not self._scramble_error:
            self._open_solve_memo(self.current_scramble)

    def _take_last_to_corner_analysis(self, e=None):
        if self.last_solve_index is None: return
        solves = self.state.data.practice_solves
        if 0 <= self.last_solve_index < len(solves):
            solve = solves[self.last_solve_index]
            self._open_analysis(solve.scramble)

    def _open_analysis(self, scramble: str):
        if self.running or self.holding_space or not scramble: return
        # Focus is part of the permanent session ID, including for old history rows.
        focus = self.state.practice_session_category(self.state.data.active_practice_session)
        if self.open_analysis_callback:
            self.open_analysis_callback(scramble, 'edges' if focus == 'edges' else 'corners')

    # ---- statistics/history ---------------------------------------------

    def _refresh_stats_and_history(self, update=True):
        self._update_analysis_availability()
        solves = self.state.data.practice_solves
        if self._history_session != self.state.data.active_practice_session:
            self._history_session = self.state.data.active_practice_session
            self.history_limit = 50
        successes, best = 0, None
        for solve in solves:
            if not solve.dnf:
                successes += 1
                t = _effective_centiseconds(solve)
                best = t if best is None else min(t,best)  # The fastest history entry stays green.
        ao5 = _wca_average(solves, 5)
        ao12 = _wca_average(solves, 12)
        def fmt_avg(value):
            if value is None:
                return "—"
            if value == "DNF":
                return message('DNF')
            return _format_centiseconds(value)

        metric_texts = (compose('{0}/{1}', successes, len(solves)), fmt_avg(ao5), fmt_avg(ao12))
        self.stats_text.value = (tr('Successful / total: {0}    Ao5: {1}    Ao12: {2}', metric_texts[0], metric_texts[1], metric_texts[2]))
        for control, value in zip(self.metric_values, metric_texts):
            control.value = present(value)
        shown = min(len(solves), self.history_limit)
        self.history_meta.value = tr('{0}/{1} solves', shown, len(solves))
        self.history_meta.tooltip = tr('{0} of {1} solves · {2} first', shown, len(solves), message(self.history_sort))
        date_active = self.history_sort in (message('newest'), message('oldest'))
        for button, active, label in ((self.date_sort_button, date_active,
                message('Oldest') if self.history_sort == 'oldest' else message('Newest')),
                (self.time_sort_button, not date_active, message('Slowest') if self.history_sort == 'slowest' else message('Fastest'))):
            button.content = present(label)
            button.style = ft.ButtonStyle(padding=4, text_style=ft.TextStyle(size=11,
                weight=ft.FontWeight.W_600 if active else ft.FontWeight.NORMAL),
                color=ft.Colors.ON_PRIMARY_CONTAINER if active else ft.Colors.PRIMARY,
                bgcolor=ft.Colors.PRIMARY_CONTAINER if active else ft.Colors.TRANSPARENT,
                shape=ft.RoundedRectangleBorder(radius=6))
            button.tooltip = (present(message('{0} first. Click for ', label) + (message('oldest') if label == 'Newest' else message('newest') if label == 'Oldest' else message('slowest') if label == 'Fastest' else message('fastest')) + message(' first.') if active else message('Sort {0} first.', label.lower())))
        self.older_solves_button.visible = shown < len(solves)
        indices = list(range(len(solves)))
        if self.history_sort == 'newest':
            indices.reverse()
        elif self.history_sort in (message('fastest'), message('slowest')):
            # Sorting is a view only. Keep stored chronology and original IDs
            # for averages, result controls, deletion and analysis callbacks.
            indices.sort(key=lambda i: (solves[i].dnf,
                _effective_centiseconds(solves[i]) if not solves[i].dnf else 0),
                reverse=self.history_sort == 'slowest')
        rows = []
        for idx in indices[:shown]:
            solve = solves[idx]
            effective = _effective_centiseconds(solve)
            if solve.dnf:
                result = f"DNF ({_format_centiseconds(solve.centiseconds)})"
                result_color = ft.Colors.ERROR
            else:
                result = _format_centiseconds(effective) + ("+" if getattr(solve, "plus2", False) else "")
                result_color = SUCCESS_COLOR if best is not None and effective == best else ft.Colors.ON_SURFACE

            rows.append(
                ft.Container(
                    ft.Column([
                        ft.Row([
                            ft.Text(present(compose('#{0}', idx + 1)), width=36, size=11, color=ft.Colors.ON_SURFACE_VARIANT),
                            ft.Container(
                                content=ft.Text(present(result), size=16, weight=ft.FontWeight.W_600, color=result_color),
                                expand=True, tooltip=tr('Click to copy time + scramble'),
                                padding=ft.Padding.symmetric(vertical=4),
                                on_click=lambda e, s=solve: self._copy_time_and_scramble(s),
                            ),
                            ft.IconButton(feature_icon('memo', 18), width=32, height=32, padding=4, tooltip=tr('Scramble Memo · saved solve'),
                                          on_click=lambda e, s=solve.scramble: self._open_solve_memo(s)),
                            ft.IconButton(feature_icon('walkthrough', 18), width=32, height=32, padding=4,
                                          tooltip=tr('3-style analysis · saved solve'),
                                          on_click=lambda e, s=solve: self._open_analysis(s.scramble)),
                            ft.IconButton(ft.Icons.DELETE_OUTLINE, icon_size=17, width=32, height=32, padding=4, tooltip=tr('Delete solve'),
                                          on_click=lambda e, i=idx: self._delete_solve(i)),
                        ], spacing=4, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                        ft.GestureDetector(
                            content=ft.Text(present(solve.scramble), size=11, max_lines=2,
                                            color=ft.Colors.ON_SURFACE_VARIANT, tooltip=tr('Click to copy scramble')),
                            on_tap=lambda e, text=solve.scramble: self._copy_text(text, message('Scramble copied')),
                        ),
                    ], spacing=2),
                    padding=ft.Padding.symmetric(horizontal=4, vertical=10),
                    border=ft.Border.only(bottom=ft.BorderSide(1, ft.Colors.OUTLINE_VARIANT)),
                )
            )
        self.history.controls = rows or [ft.Text(tr('No solves yet.'), italic=True, color=ft.Colors.ON_SURFACE)]
        if update:
            self._safe_update()

    def _copy_text(self, text: str, message: str = message('Copied')):
        try:
            self.page.set_clipboard(text)
            self._show_copy_notice(message)
            self._focus_keyboard_listener()
        except Exception:
            pass

    def _show_copy_notice(self, message: str):
        self._copy_notice_token += 1
        token = self._copy_notice_token
        self.copy_notice.value = present(message)
        self.copy_notice.opacity = 1
        self._safe_update()
        self.page.run_task(self._fade_copy_notice, token)

    async def _fade_copy_notice(self, token: int):
        await asyncio.sleep(2.0)
        if token != self._copy_notice_token:
            return
        try:
            self.copy_notice.opacity = 0
            self._safe_update()
            await asyncio.sleep(0.35)
            if token == self._copy_notice_token:
                self.copy_notice.value = ""
                self._safe_update()
        except Exception:
            pass

    def _copy_time_and_scramble(self, solve):
        if solve.dnf:
            result = f"DNF ({_format_centiseconds(solve.centiseconds)})"
        else:
            result = _format_centiseconds(_effective_centiseconds(solve))
            if getattr(solve, "plus2", False):
                result += "+"
        self._copy_text(compose('{0} - {1}', result, solve.scramble), message('Time + scramble copied'))

    def _delete_solve(self, index: int):
        self.state.delete_practice_solve(index)
        self.last_solve_index = None
        self._refresh_stats_and_history()
        self._focus_keyboard_listener()

    def _confirm_reset(self, e=None):
        def close(dialog=None):
            self.page.pop_dialog()

        def reset(dialog=None):
            self.state.reset_practice_session()
            self.last_solve_index = None
            close()
            self._refresh_stats_and_history()
            self._focus_keyboard_listener()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text(tr('Reset timer session?'), color=ft.Colors.ON_SURFACE),
            content=ft.Text(tr('This deletes all saved timer solves in the current session.'), color=ft.Colors.ON_SURFACE),
            actions=[
                ft.TextButton(tr('Cancel'), on_click=lambda e: close(dialog)),
                ft.TextButton(tr('Reset'), on_click=lambda e: reset(dialog)),
            ],
        )
        show_themed_dialog(self.page, dialog, self.state.data.dark_mode, self.state.data.light_theme)
