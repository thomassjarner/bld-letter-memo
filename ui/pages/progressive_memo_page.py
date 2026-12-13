"""Space-driven real-scramble memo, recall, feedback and persistent history."""
from __future__ import annotations
from core.messages import message, compose, join_text, error_message
from ui.language import present, tr

import asyncio
from datetime import datetime, timezone
import time
from uuid import uuid4

import flet as ft

from core.progressive_memo import ProgressiveRun, align_letters, build_plan, normalize_letters, pairs, score_recall
from core.scramble_generator import ScrambleGenerator
from core.tracer import ScrambleError
from data.models import ProgressiveMemoAttempt
from ui.design import panel
from core.training_statistics import format_time as _format_centiseconds
from ui.components.activity_tabs import ActivityHeader
from ui.routes import report_navigation
from ui.components.scheme_picker import scheme_picker, sync_picker
from ui.components.learned_scramble_switch import learned_scramble_switch
from ui.pages.statistics_page import StatisticsPage
from ui.theme_colors import ThemeAwarePage, apply_palette, show_themed_dialog


def order_label(order):
    return join_text(' → ', (message('Corners') if letter == 'C' else message('Edges') for letter in order))


@ft.control
class ProgressiveMemoPage(ThemeAwarePage, ft.Column):
    back_callback = None
    open_scheme_callback = None
    INTRO_SECONDS = 1.0
    SPACE_KEYS = {" ", "Space", "Spacebar"}
    LEFT_KEYS = {"ArrowLeft", "Arrow Left", message('Left')}
    RIGHT_KEYS = {"ArrowRight", "Arrow Right", message('Right')}

    @property
    def state(self):
        return self.data

    @property
    def phase(self):
        return self.run.phase if self.run else ("result" if self.result else "ready")

    @property
    def in_attempt(self):
        return self.run is not None and self.run.phase != "result"

    def init(self):
        self.expand = True
        self.spacing = 12
        self.scroll = None
        self.active = False
        self.activity_tab = "train"
        self.statistics = None
        self.generator = ScrambleGenerator()
        self.learned_only = False
        self._learned_context = None
        self.learned_switch = learned_scramble_switch(self._change_learned)
        self.current_scramble = self.generator.generate()
        self.run: ProgressiveRun | None = None
        self.result: ProgressiveMemoAttempt | None = None
        self.error = ""
        self._generation = 0
        self._focus_revision = 0
        self._viewport = (1400.0, 760.0)
        self._space_submitted = False
        self._last_space_letters = ""
        self.history_limit = 50
        self._history_view = None
        self.presentation = None
        self.presentation_estimate = 0
        self._layout_wide = None

        self.clock = ft.Text("0.00", size=14, font_family="monospace", color=ft.Colors.ON_SURFACE)
        self.cancel_button = ft.TextButton(tr('Cancel'), on_click=self._cancel)
        self.scheme_dropdown = scheme_picker(self.state, self._choose_scheme)
        self.activity_header = ActivityHeader(message('Progressive Memo'), self._back,
            ft.Row([self.clock, self.cancel_button], tight=True, spacing=6), message('Train'), self._select_activity_tab,
            scheme=self.scheme_dropdown)
        self.header, self.title_text = self.activity_header.view, self.activity_header.title
        self.display_letters = ft.Text("", size=84, weight=ft.FontWeight.W_600,
                                       font_family="monospace", text_align=ft.TextAlign.CENTER)
        self.recall_field = self._make_recall_field()
        self.recall_forward = ft.TextButton(tr('Skip'), icon=ft.Icons.ARROW_FORWARD, height=36,
                                           on_click=self._skip_recall)
        self.allow_memo_navigation = ft.Switch(label=tr('Allow memo navigation'),
            value=self.state.data.progressive_memo_allow_navigation, label_text_style=ft.TextStyle(size=13),
            on_change=lambda e:self._constraint_changed('allow_navigation',e.control.value))
        self.show_category_overview = ft.Switch(label=tr('Show category overview'),
            value=self.state.data.progressive_memo_show_overview, label_text_style=ft.TextStyle(size=13),
            on_change=lambda e:self._constraint_changed('show_overview',e.control.value))
        self.stage_scroll = ft.ListView(spacing=12, scroll=ft.ScrollMode.AUTO,
                                        build_controls_on_demand=False)
        self.stage_panel = panel(self.stage_scroll, padding=20)
        self.history_meta = ft.Text("", size=11, color=ft.Colors.ON_SURFACE_VARIANT)
        self.history = ft.ListView(spacing=4, scroll=ft.ScrollMode.ALWAYS)
        self.older_button = ft.TextButton(tr('Older attempts'), height=32, on_click=self._older_attempts)
        self.history_panel = panel(ft.Column([
            ft.Row([ft.Icon(ft.Icons.HISTORY, size=21, color=ft.Colors.PRIMARY),
                    ft.Text(tr('Saved attempts'), size=16, weight=ft.FontWeight.W_600, expand=True),
                    self.history_meta], height=30),
            self.history, self.older_button,
        ], spacing=8), padding=14)
        self.main_region = ft.Column(spacing=12)
        self.keyboard_listener = ft.KeyboardListener(
            content=present(self.main_region), on_key_down=self._key_down,
            on_key_up=self._key_up,
            on_key_repeat=lambda e: None, autofocus=True,
        )
        self.body_host = ft.Container(content=present(self.keyboard_listener), expand=True)
        self.controls = [self.header, self.body_host]
        self.set_viewport(*self._viewport)
        self.refresh(update=False)

    def _page(self):
        try:
            return self.page
        except RuntimeError:
            return None

    def _update(self):
        apply_palette(self, self.state.data.dark_mode, self.state.data.light_theme)
        if self._page() is not None:
            self.update()

    def _task(self, function, *args):
        page = self._page()
        if page is not None:
            page.run_task(function, *args)

    def _make_recall_field(self, run=None, index=None):
        field = ft.TextField(hint_text=tr('Type letters'), width=240, height=58, dense=True,
            text_size=28, text_align=ft.TextAlign.CENTER,
            capitalization=ft.TextCapitalization.CHARACTERS,
            autocorrect=False, enable_suggestions=False)
        def current():
            return run is None or (self.run is run and self.phase == 'recall'
                                   and self.run.recall_index == index and self.recall_field is field)
        field.on_change = lambda e:self._input_changed(e) if current() else None
        field.on_submit = lambda e:self._input_submitted(e) if current() else None
        return field

    def _constraint_changed(self, name, enabled):
        if self.in_attempt:
            return
        self.state.set_progressive_memo_constraint(name, enabled)
        self._update()

    def _sync_recall_forward(self):
        label = message('Next') if self.run and self.phase == 'recall' and self.run.current_input else message('Skip')
        changed = self.recall_forward.content != label
        self.recall_forward.content = present(label)
        self.recall_forward.tooltip = (present(message('Keep this answer and go forward (→)') if label == 'Next' else message('Leave this unanswered and go forward (→)')))
        return changed

    def set_viewport(self, width, height):
        self._viewport = (max(1,float(width)),max(1,float(height)))
        width, height = max(280,self._viewport[0]),max(300,self._viewport[1])
        self.width, self.height = width, height
        self.activity_header.resize(self._viewport[0])
        self.body_host.width = self._viewport[0]
        self.body_host.height = max(1,self._viewport[1]-self.activity_header.view.height-self.spacing)
        if self.statistics is not None:
            self.statistics.set_viewport(self.body_host.width,self.body_host.height)
        main_height = height - self.header.height - self.spacing
        wide = width >= 1000
        history_width = min(360, width * 0.28) if wide else width
        stage_width = width - history_width - 16 if wide else width
        history_height = main_height if wide else min(210, max(120, main_height * 0.28))
        stage_height = main_height if wide else main_height - history_height - 12
        self.stage_panel.width, self.stage_panel.height = stage_width, stage_height
        self.stage_scroll.width, self.stage_scroll.height = stage_width - 40, max(1, stage_height - 40)
        self.history_panel.width, self.history_panel.height = history_width, history_height
        self.history.width, self.history.height = history_width - 28, max(1, history_height - 104)
        self.main_region.width, self.main_region.height = width, main_height
        if wide != self._layout_wide:
            self.main_region.controls = [ft.Row([self.stage_panel, self.history_panel], spacing=16)] if wide else [self.stage_panel, self.history_panel]
            self._layout_wide = wide
            if self.active and self.in_attempt:
                self._focus(self.phase == "recall")
        self.recall_field.width = min(360, max(180, stage_width - 48))
        self.display_letters.size = max(24, min(84, stage_height * 0.24,
                                              (stage_width - 48) / (max(2, len(self.display_letters.value or "")) * 0.65)))
        if self.presentation is not None:
            self.presentation.padding = ft.Padding.symmetric(
                vertical=max(0, (self.stage_scroll.height - self.presentation_estimate) / 2))

    def set_active(self, active):
        self.active = bool(active)
        if not self.active and self.in_attempt:
            # Navigation cancels unfinished work; it never records an attempt.
            self._cancel(update=False)
        elif self.active and self.in_attempt:
            self._focus(self.phase == "recall")

    def _select_activity_tab(self, tab, *, from_history=False):
        if tab not in {"train", "stats"} or (self.in_attempt and not from_history):
            self.activity_header.select(self.activity_tab)
            self._update()
            return
        if tab == self.activity_tab:
            return
        self.activity_tab = tab
        self.activity_header.select(tab)
        self.set_viewport(*self._viewport)
        if tab == "stats":
            if self.statistics is None:
                self.statistics = StatisticsPage(source="memo", data=self.state)
            self.statistics.set_viewport(self.body_host.width,self.body_host.height)
            self.statistics.open_for(self.state.data.active_scheme)
            self.body_host.content = present(self.statistics)
        else:
            self.body_host.content = present(self.keyboard_listener)
            self.refresh(update=False)
        self._update()
        if tab == "train" and self.in_attempt:
            self._focus(self.phase == "recall")
        report_navigation(self)

    def refresh(self, update=True):
        if self.activity_tab == "stats":
            self.statistics.open_for(self.state.data.active_scheme)
            if update:
                self._update()
            return
        self._sync_scheme_picker()
        if self.result and not any(item.id == self.result.id for item in self.state.data.progressive_memo_history):
            self.run, self.result = None, None
            self.clock.value = "0.00"
        if not self.in_attempt:
            if self.phase == "ready":
                self._ensure_learned_scramble()
            self._render_stage()
        self._refresh_history()
        if update:
            self._update()

    def _center(self, controls, estimate=220):
        self.presentation_estimate = estimate
        self.presentation = ft.Container(ft.Column(controls, spacing=12, tight=True,
                                                   horizontal_alignment=ft.CrossAxisAlignment.CENTER))
        self.stage_scroll.controls = [self.presentation]

    def _render_stage(self):
        self.presentation = None
        self._sync_scheme_picker()
        self.activity_header.picker.disabled = self.in_attempt
        self.cancel_button.visible = self.in_attempt
        self.clock.visible = self.phase != "ready"
        if self.phase == "ready":
            self.allow_memo_navigation.value = self.state.data.progressive_memo_allow_navigation
            self.show_category_overview.value = self.state.data.progressive_memo_show_overview
            scheme = self.state.active_scheme
            info = []
            if scheme:
                info = [ft.Text(tr('Memo: {0}', order_label(scheme.memo_order or 'CE')), size=12),
                        ft.Text(tr('Recall: {0}', order_label(scheme.execution_order or 'EC')), size=12),
                        ft.Text(present(message('3-style edges: on · parity helper {0} · complete pairs', scheme.edge_parity_partner or 'UR') if scheme.three_style_enabled else message('3-style edges: off · a single final letter is possible')),
                                size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                        ft.Text(present(join_text(' · ', (compose('{0}: {1}', label, message('letters, grouped') if cat.orientation_memo == 'trace' else message('visual, omitted')) for label, cat in ((message('Twists'), scheme.corners), (message('Flips'), scheme.edges))))),
                                size=12, color=ft.Colors.ON_SURFACE_VARIANT)]
            self.stage_scroll.controls = [
                ft.Text(tr('Memo, then recall'), size=24, weight=ft.FontWeight.W_600),
                ft.Text(tr('Memo each pair, then type the letters from memory. Choose your memo constraints below.'), size=13),
                ft.Container(ft.Column([
                    ft.Row([ft.Text(tr('Real scramble'), size=14, weight=ft.FontWeight.W_600),
                            self.learned_switch], wrap=True, spacing=12, run_spacing=4),
                    ft.Text(present(self.current_scramble), size=16, font_family="monospace", selectable=True),
                    *([ft.Text(present(self.error or message('Choose or create a letter scheme first.')),
                               color=ft.Colors.ERROR)] if self.error or not scheme else []),
                    ft.Row([ft.FilledButton(tr('Start'), icon=ft.Icons.PLAY_ARROW, disabled=scheme is None or not self.current_scramble, on_click=self._start),
                            ft.TextButton(tr('New scramble'), icon=ft.Icons.REFRESH, on_click=self._new_scramble),
                            ft.TextButton(tr('Letter Schemes'), on_click=self._open_scheme)], wrap=True, spacing=8, run_spacing=4),
                ], spacing=10, tight=True), bgcolor=ft.Colors.SURFACE_CONTAINER_LOW, padding=14, border_radius=10),
                panel(ft.Column([
                    ft.Text(tr('Constraints'), size=16, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE),
                    self.allow_memo_navigation, self.show_category_overview,
                    ft.Text(tr('Navigation off = one pass. Overview on = all letters after each category.'),
                            size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                ], spacing=4, tight=True), padding=12),
                *([ft.Row(info[:2], wrap=True, spacing=20), *info[2:]] if info else []),
                ft.Text(tr('Category titles last 1 second. Timing starts at the first letters and ends when you confirm the last answer. Leaving the activity cancels an unfinished attempt.'),
                        size=12, color=ft.Colors.ON_SURFACE_VARIANT),
            ]
        elif self.phase == "intro":
            controls = [ft.Text(tr(self.run.category.category.title()), size=44, weight=ft.FontWeight.W_600)]
            if self.run.can_memo_previous:
                controls.append(ft.OutlinedButton(tr('Previous'), icon=ft.Icons.ARROW_BACK, on_click=self._previous_memo))
            self._center(controls, 120 if len(controls)>1 else 70)
        elif self.phase == "memo":
            prompt = self.run.prompt
            self.display_letters.value = present(join_text(' ', pairs(prompt.letters)))
            self._center([
                ft.Text(present(compose('{0} · {1}', message(prompt.category.title()), prompt.label)), size=14, color=ft.Colors.ON_SURFACE_VARIANT),
                self.display_letters,
                ft.Text(present(message('← Previous · Space / → Next') if self.run.allow_memo_navigation else message('Space → next')),
                        size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                ft.Row([
                    *([ft.OutlinedButton(tr('Previous'), icon=ft.Icons.ARROW_BACK,
                        disabled=not self.run.can_memo_previous, on_click=self._previous_memo)]
                      if self.run.allow_memo_navigation else []),
                    ft.FilledButton(tr('Next'), on_click=self._next),
                ], spacing=8, wrap=True, alignment=ft.MainAxisAlignment.CENTER),
            ])
        elif self.phase == "overview":
            category = self.run.category
            controls = [ft.Text(tr('{0} · Review all pairs', message(category.category.title())), size=21, weight=ft.FontWeight.W_600),
                        ft.Text(present(join_text(' ', category.ordinary_pairs) or message('No ordinary letter targets')), size=32,
                                font_family="monospace", text_align=ft.TextAlign.CENTER)]
            if category.orientation_pairs:
                controls += [ft.Text(present(message('All twists') if category.category == 'corners' else message('All flips')), size=12),
                             ft.Text(present(join_text(' ', category.orientation_pairs)), size=28, font_family="monospace")]
            last = self.run.category_index == len(self.run.plan.categories) - 1
            controls += [ft.Text(present(message('Space → type your recall') if last else message('Space → next category')), size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                         ft.Row([
                             *([ft.OutlinedButton(tr('Previous'),icon=ft.Icons.ARROW_BACK,
                                 disabled=not self.run.can_memo_previous,on_click=self._previous_memo)]
                               if self.run.allow_memo_navigation else []),
                             ft.FilledButton(present(message('Recall') if last else message('Next category')), on_click=self._next),
                         ], spacing=8,wrap=True,alignment=ft.MainAxisAlignment.CENTER)]
            self._center(controls, 260)
        elif self.phase == "recall":
            prompt = self.run.prompt
            self._sync_recall_forward()
            instruction = (message("Type this flip's letter pair.") if prompt.category == "edges"
                           else message('Type all twist letters together.')) if prompt.kind == "orientation" else (
                               message('Type the single final letter.') if len(prompt.letters) == 1 else message('Type the letter pair.'))
            self.recall_field.hint_text = present(message('Type one letter') if len(prompt.letters) == 1 else message('Type letters'))
            self._center([
                ft.Text(tr('Recall {0} · {1}', message(prompt.category.title()), prompt.label), size=20, weight=ft.FontWeight.W_600),
                ft.Text(tr('Answer {0} / {1}', self.run.recall_index + 1, len(self.run.plan.recall_prompts)), size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                self.recall_field,
                ft.Text(present(instruction), size=12),
                ft.Text(tr('← Previous · → Next / skip empty · Space / Enter confirm'), size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                ft.Text(tr('Saved answers stay unless you type replacement letters.'), size=11, color=ft.Colors.ON_SURFACE_VARIANT),
                ft.Row([ft.OutlinedButton(tr('Previous'), icon=ft.Icons.ARROW_BACK, height=36,
                                         disabled=self.run.recall_index == 0, on_click=self._previous),
                        ft.FilledButton(tr('Confirm'), height=36, on_click=self._next),
                        self.recall_forward],
                       alignment=ft.MainAxisAlignment.CENTER, spacing=8, run_spacing=6, wrap=True),
            ], 330)
        else:
            self._render_result()
        self.set_viewport(*self._viewport)

    def _choose_scheme(self, e):
        if self.in_attempt or self.activity_tab != 'train':
            self._sync_scheme_picker()
            self._update()
            return
        self.state.switch_scheme(e.control.value)
        if not self.learned_only:
            self.error = ""
        self.refresh()

    def _sync_scheme_picker(self):
        locked = self.in_attempt
        sync_picker(self.scheme_dropdown, self.state, locked=locked,
                    snapshot=self.run.plan.scheme_name if locked else None)

    def _open_scheme(self, e=None):
        if self.open_scheme_callback:
            self.open_scheme_callback()

    def _new_scramble(self, e=None):
        if self.in_attempt:
            return
        self._generation += 1
        self.run, self.result = None, None
        if self.learned_only:
            self._ensure_learned_scramble(force=True)
        else:
            self.current_scramble = self.generator.generate()
            self.error = ""
        self.clock.value = "0.00"
        self.recall_field.value = ""
        self.refresh()

    def _change_learned(self, e):
        if self.phase != 'ready' or self.activity_tab != 'train':
            self.learned_switch.value = self.learned_only
            return
        self.learned_only = bool(e.control.value)
        self._learned_context = None
        self._new_scramble()

    def _ensure_learned_scramble(self, force=False):
        if not self.learned_only:
            return False
        from core.learned_scrambles import training_context
        records, scheme = self.state.data.corner_case_library, self.state.active_scheme
        allow_breaks = self.state.data.practice_allow_cycle_breaks
        key = training_context(scheme, records, allow_cycle_breaks=allow_breaks)
        if not force and self._learned_context == key:
            return False
        self._learned_context = key
        try:
            self.current_scramble = self.generator.generate(scheme=scheme, learned_records=records, allow_cycle_breaks=allow_breaks)
            self.error = ""
        except ValueError as ex:
            self.current_scramble = ""
            self.error = error_message(ex)
        return True

    def _start(self, e=None):
        if self.activity_tab != "train":
            return
        if not self.active or self.in_attempt or self.state.active_scheme is None:
            return
        changed = self._ensure_learned_scramble()
        if not self.current_scramble or changed:
            if changed and self.current_scramble:
                self.error = message('Scramble updated. Use the new scramble before starting.')
            self._render_stage()
            self._update()
            return
        try:
            plan = build_plan(self.current_scramble, self.state.active_scheme)
        except ScrambleError as error:
            self.error = present(error_message(error))
            self._render_stage()
            self._update()
            return
        self._generation += 1
        self.run = ProgressiveRun(plan,
            allow_memo_navigation=self.state.data.progressive_memo_allow_navigation,
            show_category_overview=self.state.data.progressive_memo_show_overview)
        self.result = None
        self.error = ""
        self.clock.value = "0.00"
        self.recall_field.value = ""
        self._space_submitted = False
        self._render_stage()
        self._refresh_history()
        self._update()
        self._focus(False)
        self._schedule_intro()

    def _schedule_intro(self):
        self._task(self._intro_delay, self._generation, self.run.category_index, self.run.memo_revision)

    async def _intro_delay(self, token, category_index, revision=None):
        await asyncio.sleep(self.INTRO_SECONDS)
        self._finish_intro(token, category_index, revision)

    def _finish_intro(self, token, category_index, revision=None):
        if not self.active or token != self._generation or not self.run or self.phase != "intro" or self.run.category_index != category_index:
            return
        if revision is not None and revision != self.run.memo_revision:
            return
        started = self.run.started_at is not None
        self.run.finish_intro(time.monotonic())
        if self.phase == 'recall':
            self._load_recall_input(new_control=True)
        self._render_stage()
        self._update()
        self._focus(self.phase == 'recall')
        if self.phase == 'intro':
            self._schedule_intro()
        if not started and self.run.started_at is not None:
            self._task(self._tick, token)

    async def _tick(self, token):
        while self.active and token == self._generation and self.in_attempt:
            if self.run.started_at is not None and self.activity_tab == "train":
                self.clock.value = present(_format_centiseconds(round((time.monotonic() - self.run.started_at) * 100)))
                self._update()
            await asyncio.sleep(0.2)

    def _key_down(self, e):
        if self.activity_tab != "train":
            return
        if self.active and self.phase == "recall":
            if e.key in self.LEFT_KEYS:
                self._previous()
            elif e.key in self.RIGHT_KEYS:
                self._skip_recall()
            return
        if self.active and self.run and self.run.allow_memo_navigation:
            if e.key in self.LEFT_KEYS:
                self._previous_memo()
                return
            if e.key in self.RIGHT_KEYS and self.phase in {'memo','overview'}:
                self._next()
                return
        if self.active and e.key in self.SPACE_KEYS and self.phase in {"memo", "overview"}:
            self._next()
        # During recall the TextField's actual edit event submits the answer.
        # This avoids a keyboard callback reading a stale final typed letter.

    def _key_up(self, e):
        if self.activity_tab != "train":
            return
        if e.key in self.SPACE_KEYS:
            self._space_submitted = False
            self._last_space_letters = ""

    def _load_recall_input(self, new_control=False):
        if new_control and self.run and self.phase == 'recall':
            # Each visit gets an input ID bound to that run and prompt. Late
            # events from a discarded field cannot change a different answer.
            self.recall_field = self._make_recall_field(self.run, self.run.recall_index)
        value = self.run.current_input if self.run and self.phase == "recall" else ""
        self.recall_field.value = value[:len(self.run.prompt.letters)] if value else ''
        self.recall_field.selection = None

    def _previous_memo(self, e=None):
        if not self.active or not self.run or not self.run.previous_memo():
            return
        self._focus_revision += 1
        self._render_stage(); self._update(); self._focus(False)

    def _previous(self, e=None):
        if not self.active or not self.run or not self.run.previous(self.recall_field.value or ""):
            return
        self._focus_revision += 1
        self._space_submitted = False
        self._last_space_letters = ""
        self._load_recall_input(new_control=True)
        self._render_stage()
        self._update()
        self._focus(True, select_answer=True)

    def _skip_recall(self, e=None):
        self._submit_recall(self.recall_field.value or "")

    def _next(self, e=None):
        if not self.active or not self.run:
            return
        if self.phase == "recall":
            self._submit_recall(self.recall_field.value or "")
            return
        if self.run.next(time.monotonic()):
            if self.phase == "recall":
                self._load_recall_input(new_control=True)
            self._render_stage()
            self._update()
            self._focus(self.phase == "recall")
            if self.phase == "intro":
                self._schedule_intro()

    def _input_changed(self, e):
        if not self.active or self.phase != "recall":
            return
        raw = e.control.value or ""
        if any(char.isspace() for char in raw):
            letters = normalize_letters(raw)
            retained = self.run.current_input
            # Held Space cannot skip empty answers or re-submit a stale edit.
            if (letters or retained) and (not self._space_submitted or letters and letters != self._last_space_letters):
                self._space_submitted = True
                self._last_space_letters = letters or retained
                self._submit_recall(letters or retained, via_space=True)
            else:
                self._load_recall_input()
                self._update()
        else:
            self._space_submitted = False
            self._focus_revision += 1
            # The restored selection is one-shot. Subsequent text/theme/timer
            # updates must not reselect the replacement while the user types.
            self.recall_field.selection = None
            limited = normalize_letters(raw)[:len(self.run.prompt.letters)]
            self.recall_field.value = limited
            self.run.remember_input(limited)
            changed = self._sync_recall_forward()
            if limited != raw or changed:
                self._update()

    def _input_submitted(self, e):
        self._submit_recall(e.control.value or "")

    def _submit_recall(self, value, via_space=False):
        if not self.active or not self.run or self.phase != "recall":
            return
        value = normalize_letters(value)[:len(self.run.prompt.letters)]
        if not self.run.submit(value, time.monotonic()): return
        self._focus_revision += 1
        if not via_space:
            self._space_submitted = False
            self._last_space_letters = ""
        self._load_recall_input(new_control=True)
        if self.phase == "result":
            self._complete()
        self._render_stage()
        self._update()
        if self.phase == "recall":
            self._focus(True, select_answer=bool(self.recall_field.value))

    def _complete(self):
        memo, recall = self.run.timings()
        correct, scored = score_recall(self.run.recall)
        plan = self.run.plan
        self.result = ProgressiveMemoAttempt(
            id=uuid4().hex, created_at=datetime.now(timezone.utc).isoformat(),
            scramble=plan.scramble, scheme_name=plan.scheme_name, scheme_snapshot=plan.scheme_snapshot,
            memo_order=plan.memo_order, execution_order=plan.execution_order,
            memo_centiseconds=memo, recall_centiseconds=recall,
            correct_letters=correct, scored_letters=scored, recall=list(self.run.recall),
            allow_memo_navigation=self.run.allow_memo_navigation,
            show_category_overview=self.run.show_category_overview,
        )
        self.state.add_progressive_memo_attempt(self.result)
        self.clock.value = present(_format_centiseconds(self.result.centiseconds))
        self._refresh_history()

    def _cancel(self, e=None, update=True):
        self._generation += 1
        self.run, self.result = None, None
        self.recall_field.value = ""
        self.clock.value = "0.00"
        self.refresh(update=update)

    def _back(self, e=None):
        if self.activity_tab == "stats":
            self._select_activity_tab("train")
            return
        if self.back_callback:
            self.back_callback()

    def _focus(self, recall, select_answer=False):
        selected = self.recall_field.value if recall and select_answer else None
        self._task(self._focus_async, recall, self._generation, self.run.recall_index if self.run else 0,
                   self._focus_revision, selected)

    async def _focus_async(self, recall, token, index, revision=None, selected=None):
        if self.activity_tab != "train" or not self.active or token != self._generation or not self.in_attempt:
            return
        if recall != (self.phase == "recall"):
            return
        if recall and (not self.run or self.phase != "recall" or self.run.recall_index != index):
            return
        if revision is not None and revision != self._focus_revision:
            return
        try:
            await (self.recall_field if recall else self.keyboard_listener).focus()
            if (recall and selected and self.active and token == self._generation
                    and self.phase == "recall" and self.run.recall_index == index
                    and (revision is None or revision == self._focus_revision)
                    and self.recall_field.value == selected):
                # Flutter selection offsets count UTF-16 units, including letters
                # outside the BMP. Focus first, then select the restored answer.
                self.recall_field.selection = ft.TextSelection(0, len(selected.encode('utf-16-le')) // 2)
                if self._page() is not None: self.recall_field.update()
        except RuntimeError:
            # Navigation can detach a control between scheduling and focus.
            pass

    def _result_letter(self, expected, entered, correct):
        dark = self.state.data.dark_mode
        foreground = ("#83E0AF" if dark else "#12643D") if correct else ("#FFB4AB" if dark else "#BA1A1A")
        background = ("#173F2C" if dark else "#E1F3E7") if correct else ("#482A29" if dark else "#FCEAE8")
        description = message('Correct: {0}', expected) if correct else (message('Missing: {0}', expected) if not entered else (message('Extra: {0}', entered) if not expected else message('{0} should be {1}', entered, expected)))
        return ft.Container(ft.Column([
            ft.Text(present(entered or '—'), size=19, weight=ft.FontWeight.BOLD, color=foreground),
            ft.Text(present(expected), size=11, color=foreground),
        ], spacing=4, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            width=40, padding=6, border_radius=6, bgcolor=background, tooltip=present(description))

    def _render_result(self):
        result = self.result
        controls = [
            ft.Text(tr('Recall result'), size=24, weight=ft.FontWeight.W_600),
            ft.Row([ft.Text(tr('{0:.1f}% accuracy', result.accuracy), size=23, weight=ft.FontWeight.W_600),
                    ft.Text(tr('Total {0}', _format_centiseconds(result.centiseconds)), size=20, font_family="monospace")], wrap=True, spacing=24),
            ft.Text(tr('Memo {0} · Recall {1} · {2}/{3} scored letters correct', _format_centiseconds(result.memo_centiseconds), _format_centiseconds(result.recall_centiseconds), result.correct_letters, result.scored_letters), size=12),
            ft.Text(present(self._constraints_label(result)), size=12, color=ft.Colors.ON_SURFACE_VARIANT),
            ft.Text(tr('Green = correct · Red = incorrect or missing. Each tile shows your answer above the correct letter. Additional typed letters are listed separately and still reduce the score.'),
                    size=12, color=ft.Colors.ON_SURFACE_VARIANT),
        ]
        for category in (message('corners') if letter == "C" else message('edges') for letter in result.execution_order):
            items = [item for item in result.recall if item.category == category]
            controls.append(ft.Text(tr(category.title()), size=17, weight=ft.FontWeight.W_600))
            if not items:
                controls.append(ft.Text(tr('No letter targets'), size=12))
            pair_index, flip_index = 0, 0
            for item in items:
                pair_index += item.kind == "pair"
                label = (message('All twists') if category == "corners" else message('All flips')) if item.kind == "orientation" else message('Pair {0}', pair_index)
                if category == "edges" and item.kind == "orientation" and len(normalize_letters(item.expected)) <= 2:
                    flip_index += 1
                    label = message('Flip {0}', flip_index)
                aligned = align_letters(item.expected, item.entered)
                controls.append(ft.Row([
                    ft.Text(present(label), size=12, width=72),
                    ft.Row([self._result_letter(*letter) for letter in aligned if letter[0]],
                           spacing=4, wrap=True, expand=True),
                ], spacing=10))
                additional = ''.join(entered for expected, entered, _ in aligned if not expected)
                if additional:
                    controls.append(ft.Text(tr('{0} · Additional input: {1}', label, additional), size=12, color=ft.Colors.ERROR))
        controls += [ft.Divider(),
                     ft.Text(tr('Saved · {0} · Memo {1} / Exec {2}', result.scheme_name, result.memo_order, result.execution_order), size=12),
                     ft.Text(present(result.scramble), size=12, font_family="monospace", selectable=True),
                     ft.Row([ft.FilledButton(tr('Start next attempt'), on_click=self._start_next),
                             ft.TextButton(tr('Back to setup'), on_click=self._cancel)], wrap=True)]
        self.stage_scroll.controls = controls

    def _start_next(self, e=None):
        self._new_scramble()
        self._start()

    @staticmethod
    def _constraints_label(attempt):
        return (message('Memo navigation: ') + (message('allowed') if attempt.allow_memo_navigation else message('one pass')) +
                message(' · Category overview: ') + (message('shown') if attempt.show_category_overview else message('hidden')))

    def _refresh_history(self):
        history = self.state.data.progressive_memo_history
        self.history_meta.value = present(str(len(history)))
        self.older_button.visible = len(history) > self.history_limit
        self.older_button.disabled = self.in_attempt
        # A new scramble does not change history. Keep its buttons mounted so
        # a click made while the scramble is being generated still reaches them.
        shown = history[-self.history_limit:]
        key = (self.in_attempt, tuple((id(item), item.centiseconds, item.accuracy, item.scheme_name,
                    item.created_at, item.scramble, item.allow_memo_navigation, item.show_category_overview)
                    for item in shown))
        if self._history_view == key:
            return
        self._history_view = key
        self.history.controls = [ft.Text(tr('Finished attempts save here automatically.'), size=12, color=ft.Colors.ON_SURFACE_VARIANT)]
        if history:
            self.history.controls = [ft.Row([ft.TextButton(expand=True, content=ft.Column([
                ft.Row([ft.Text(present(_format_centiseconds(item.centiseconds)), size=16, weight=ft.FontWeight.W_600, expand=True),
                        ft.Text(present(compose('{0:.1f}%', item.accuracy)), size=13)], spacing=8),
                ft.Text(tr('{0} · {1} UTC', item.scheme_name, item.created_at[:16].replace('T', ' ')), size=10,
                        color=ft.Colors.ON_SURFACE_VARIANT, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
            ], spacing=3), tooltip=present(item.scramble + '\n' + self._constraints_label(item)), disabled=self.in_attempt,
                on_click=lambda e, saved=item: self._show_saved(saved)),
                ft.IconButton(ft.Icon(ft.Icons.DELETE_OUTLINE, size=18,
                              semantics_label=tr('Delete attempt: {0}', _format_centiseconds(item.centiseconds))),
                              tooltip=tr('Delete attempt'),
                              width=36, height=36, padding=6, disabled=self.in_attempt,
                              on_click=lambda e, saved=item: self._confirm_delete(saved)),
            ], spacing=2) for item in reversed(shown)]

    def _confirm_delete(self, saved):
        if self.in_attempt or not any(a is saved or (saved.id and a.id == saved.id)
                                      for a in self.state.data.progressive_memo_history):
            return
        page = self._page()
        if page is None:
            return
        def remove(e):
            page.pop_dialog()
            if not self.in_attempt and self.state.delete_progressive_memo_attempt(saved):
                self.refresh()
        dialog = ft.AlertDialog(modal=True, title=ft.Text(tr('Delete this attempt?')),
            content=ft.Text(tr('{0} · {1} · {2} UTC', _format_centiseconds(saved.centiseconds),
                               saved.scheme_name, saved.created_at[:16].replace('T', ' '))),
            actions=[ft.TextButton(tr('Cancel'), on_click=lambda e: page.pop_dialog()),
                     ft.TextButton(tr('Delete'), on_click=remove)])
        show_themed_dialog(page, dialog, self.state.data.dark_mode, self.state.data.light_theme)

    def _show_saved(self, saved):
        if self.in_attempt:
            return
        self._generation += 1
        self.run, self.result = None, saved
        self.clock.value = present(_format_centiseconds(saved.centiseconds))
        self._render_stage()
        self._update()

    def _older_attempts(self, e=None):
        self.history_limit += 50
        self._refresh_history()
        self._update()
