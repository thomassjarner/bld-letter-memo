from core.messages import message, compose, join_text, error_message
from ui.language import present, tr
import flet as ft
from ui.theme_colors import ThemeAwarePage
from ui.components.cycle_break_picker import open_picker, apply_choice
from ui.components.scheme_picker import scheme_picker, sync_picker

from core.tracer import CycleBreakOverride, ScrambleTracer, ScrambleError
from ui.design import action_button, page_heading, panel, section_title


# Chosen for legibility in both themes. The dark palette is intentionally
# lighter because it is used as foreground text on a dark surface.
# Separate palettes are used because the same foreground colors do not have
# equal contrast on light and dark surfaces.  Orientation targets deliberately
# use blue rather than teal so they cannot be confused with cycle 1 green.
LIGHT_CYCLE_COLORS = ("#2E7D32", "#A85D00", "#C62828", "#6A1B9A")
DARK_CYCLE_COLORS = ("#66BB6A", "#FFD54F", "#EF5350", "#BA68C8")
LIGHT_ORIENTATION_COLOR = "#1565C0"
DARK_ORIENTATION_COLOR = "#42A5F5"


@ft.control
class ScrambleMemoPage(ThemeAwarePage, ft.Column):
    open_scheme_callback = None
    @property
    def state(self):
        # BaseControl.data is a Flet skip_field(), so Python-only AppState
        # never enters the browser serialization protocol.
        return self.data

    def init(self):
        self.expand = True
        self.spacing = 12
        self.scroll = ft.ScrollMode.AUTO
        self.tracer = ScrambleTracer()
        self.scramble = ft.TextField(
            label=tr('Scramble'), border_radius=10, border_color=ft.Colors.OUTLINE_VARIANT,
            multiline=True,
            min_lines=1,
            max_lines=3, dense=True, text_size=16,
            hint_text=tr('Paste a 3x3 scramble here'),
        color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))
        self.error = ft.Text("", color=ft.Colors.ERROR)
        self.details = ft.Text("", size=12, color=ft.Colors.ON_SURFACE_VARIANT, selectable=True)
        self.result_area = ft.Column(spacing=10)
        self.show_words = False
        self.last_result = None
        self.last_scheme_signature = None
        # Temporary, scramble-only cycle-break choices. They are never saved to
        # the letter scheme and therefore never alter the user's priority list.
        self.corner_break_overrides: dict[int, CycleBreakOverride] = {}
        self.edge_break_overrides: dict[int, CycleBreakOverride] = {}
        self.last_trace_input_key = None
        self.scheme_picker = scheme_picker(self.state, self._choose_scheme)
        self.scheme_context = ft.Text('', size=12, color=ft.Colors.ON_SURFACE_VARIANT)
        self.setup_scheme_button = action_button(message('Set up a letter scheme'), icon=ft.Icons.GRID_VIEW,
            on_click=lambda e: self.open_scheme_callback() if self.open_scheme_callback else None)
        self.toggle_button = action_button(message('Show words'), icon=ft.Icons.TRANSLATE, on_click=self._toggle_words)
        self.reset_breaks_button = ft.OutlinedButton(
            tr('Reset to priority'),
            icon=ft.Icons.RESTART_ALT,
            on_click=self._reset_cycle_breaks,
            visible=False, height=36,
        )
        self.trace_diagnostics = ft.ExpansionTile(title=ft.Text(tr('Diagnostic trace'), size=13, color=ft.Colors.ON_SURFACE), controls=[self.details])

        self.controls = [
            page_heading(message('Scramble Memo'), message('Trace a real scramble through your own letter scheme.')),
            panel(ft.Column([
                ft.Row([self.scheme_picker, self.scheme_context], wrap=True, spacing=12, run_spacing=4),
                self.setup_scheme_button,
                self.scramble,
                ft.Row([
                    action_button(message('Generate memo'), primary=True, icon=ft.Icons.PLAY_ARROW, on_click=self.generate),
                    self.toggle_button, self.reset_breaks_button,
                ], wrap=True, spacing=8),
                self.error,
            ], spacing=10)),
            panel(ft.Column([
                section_title(message('Memo'), ft.Icons.NOTES),
                ft.Text(tr('Underlined targets open temporary cycle-break choices.'),
                        size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                self.result_area,
            ], spacing=10)),
            self.trace_diagnostics,
        ]
        self._render_result()

    def _choose_scheme(self, e):
        self.state.switch_scheme(e.control.value)
        self.refresh()

    def _scheme_signature(self, scheme):
        if scheme is None:
            return None
        return (
            scheme.name,
            scheme.memo_up,
            scheme.memo_front,
            scheme.corners.buffer_sticker,
            scheme.edges.buffer_sticker,
            scheme.corners.orientation_memo,
            scheme.edges.orientation_memo,
            tuple(scheme.corners.cycle_break_priority),
            tuple(scheme.edges.cycle_break_priority),
            tuple(sorted(scheme.corners.cycle_break_stickers.items())),
            tuple(sorted(scheme.edges.cycle_break_stickers.items())),
            tuple(sorted(scheme.corners.stickers.items())),
            tuple(sorted(scheme.edges.stickers.items())),
            scheme.three_style_enabled,
            scheme.edge_parity_partner,
            scheme.scramble_from_own_orientation,
        )

    def refresh(self, update: bool = True):
        scheme = self.state.active_scheme
        signature = self._scheme_signature(scheme)
        if (
            self.last_result is not None
            and signature != self.last_scheme_signature
            and scheme is not None
            and (self.scramble.value or "").strip()
        ):
            # Scheme orientation/tracing changed while a memo was already on
            # screen. Recalculate it rather than leaving stale White/Green or
            # previous-scheme output visible. A one-off cycle-break override is
            # tied to the exact scheme configuration, so drop it here.
            self._clear_cycle_break_overrides()
            self._generate_result(scheme)
        elif scheme is None:
            self.last_result = None
            self.details.value = ""
            self.error.value = ""
            self._clear_cycle_break_overrides()
        self.last_scheme_signature = signature
        self._render_result()
        if update and self.page is not None:
            self.update()

    def _generate_result(self, scheme):
        try:
            r = self.tracer.trace(
                self.scramble.value or "",
                scheme,
                corner_cycle_break_overrides=self.corner_break_overrides,
                edge_cycle_break_overrides=self.edge_break_overrides,
            )
            self.error.value = ""
            self.last_result = r
            self.last_scheme_signature = self._scheme_signature(scheme)
            self.last_trace_input_key = ((self.scramble.value or "").strip(), self.last_scheme_signature)
            def joined(values):
                return " ".join(values) or "—"

            def cycles(ids):
                return joined("—" if i is None else str(i + 1) for i in ids)

            def breaks(items):
                return ", ".join(f"{item.chosen_sticker} ({item.chosen_piece})" for item in items) or "—"

            self.details.value = tr(
                "Corner targets: {0}\nCorner letters: {1}\nCorner cycles: {2}\n"
                "Edge targets: {3}\nEdge letters: {4}\nEdge cycles: {5}\n"
                "Corner cycle breaks: {6}\nEdge cycle breaks: {7}\n3-style parity memo-swap: {8}",
                joined(r.corner_targets), joined(r.corner_letters), cycles(r.corner_cycle_ids),
                joined(r.edge_targets), joined(r.edge_letters), cycles(r.edge_cycle_ids),
                breaks(r.corner_cycle_breaks), breaks(r.edge_cycle_breaks),
                message("yes") if r.three_style_parity_applied else message("no"),
            )
            self.reset_breaks_button.visible = bool(self.corner_break_overrides or self.edge_break_overrides)
        except (ScrambleError, ValueError) as ex:
            self.error.value = present(error_message(ex))
            self.last_result = None
            self.details.value = ""
            self.reset_breaks_button.visible = bool(self.corner_break_overrides or self.edge_break_overrides)

    def _clear_cycle_break_overrides(self):
        self.corner_break_overrides.clear()
        self.edge_break_overrides.clear()
        self.reset_breaks_button.visible = False

    def _reset_cycle_breaks(self, e=None):
        self._clear_cycle_break_overrides()
        scheme = self.state.active_scheme
        if scheme and (self.scramble.value or "").strip():
            self._generate_result(scheme)
        self._render_result()
        if self.page is not None:
            self.update()

    def generate(self, e):
        scheme = self.state.active_scheme
        if not scheme:
            self.error.value = tr('Create or select a letter scheme first.')
            self.last_result = None
            self._render_result()
            self.update()
            return
        input_key = ((self.scramble.value or "").strip(), self._scheme_signature(scheme))
        if input_key != self.last_trace_input_key:
            self._clear_cycle_break_overrides()
        self.last_trace_input_key = input_key
        self._generate_result(scheme)
        self._render_result()
        self.update()

    def _toggle_words(self, e):
        self.show_words = not self.show_words
        self.toggle_button.content = present(message('Show letters') if self.show_words else message('Show words'))
        self._render_result()
        self.update()

    def _palette(self):
        if self.state.data.dark_mode:
            return DARK_CYCLE_COLORS, DARK_ORIENTATION_COLOR
        return LIGHT_CYCLE_COLORS, LIGHT_ORIENTATION_COLOR

    def _target_color(self, cycle_id, orientation_target, scheme):
        cycle_palette, orientation_color = self._palette()
        if scheme.highlight_orientation_targets and orientation_target:
            return orientation_color
        if scheme.show_cycle_colors and cycle_id is not None:
            return cycle_palette[cycle_id % len(cycle_palette)]
        return None

    def _open_cycle_break_picker(self, category: str, break_info):
        scheme = self.state.active_scheme
        if scheme is None: return
        overrides = self.corner_break_overrides if category == 'corners' else self.edge_break_overrides
        def choose(choice):
            apply_choice(overrides, break_info, choice)
            self._generate_result(scheme)
            self._render_result()
            self.update()
        return open_picker(self.page, self.state, scheme, category, break_info, choose)

    def _memo_control(self, category, letters, pairs, orientation, cycle_ids, orientation_flags, cycle_breaks):
        if not letters and not orientation:
            return ft.Text(tr('(solved)'), size=18, selectable=True, color=ft.Colors.ON_SURFACE)

        scheme = self.state.active_scheme
        if scheme is None:
            return ft.Text("—", size=18, selectable=True, color=ft.Colors.ON_SURFACE)

        breaks_by_target = {b.target_index: b for b in cycle_breaks}
        spans = []
        index = 0
        for pair in pairs:
            target_count = len(pair)
            target_cycles = cycle_ids[index:index + target_count]
            target_flags = orientation_flags[index:index + target_count]
            pair_breaks = [
                breaks_by_target[i]
                for i in range(index, index + target_count)
                if i in breaks_by_target
            ]

            display_pair = self.state.get_pair_display(pair) if len(pair) == 2 and "?" not in pair else pair
            word = self.state.get_word(pair) if len(pair) == 2 and "?" not in pair else ""
            display = word if self.show_words and word else display_pair

            # When we are displaying letters/aliases and the visible value has
            # one glyph per target, color each target independently. Cycle-break
            # starts are also clickable individually in this mode.
            can_split = (not (self.show_words and word)) and len(display) == target_count
            if can_split:
                for j, char in enumerate(display):
                    absolute_index = index + j
                    color = self._target_color(target_cycles[j], target_flags[j], scheme)
                    break_info = breaks_by_target.get(absolute_index)
                    style = ft.TextStyle(
                        color=color,
                        decoration=ft.TextDecoration.UNDERLINE if break_info else None,
                        weight=ft.FontWeight.BOLD if break_info else None,
                    )
                    kwargs = {}
                    if break_info is not None:
                        kwargs["on_click"] = lambda e, c=category, b=break_info: self._open_cycle_break_picker(c, b)
                    spans.append(ft.TextSpan(text=present(char), style=style, **kwargs))
            else:
                chosen_color = None
                if scheme.highlight_orientation_targets and any(target_flags):
                    _, chosen_color = self._palette()
                elif scheme.show_cycle_colors:
                    first_cycle = next((x for x in target_cycles if x is not None), None)
                    if first_cycle is not None:
                        chosen_color = self._palette()[0][first_cycle % 4]
                style = ft.TextStyle(
                    color=chosen_color,
                    decoration=ft.TextDecoration.UNDERLINE if pair_breaks else None,
                    weight=ft.FontWeight.BOLD if pair_breaks else None,
                )
                kwargs = {}
                if pair_breaks:
                    kwargs["on_click"] = lambda e, c=category, b=pair_breaks[0]: self._open_cycle_break_picker(c, b)
                spans.append(ft.TextSpan(text=present(display), style=style, **kwargs))

            spans.append(ft.TextSpan(text=" "))
            index += target_count

        for annotation in orientation:
            spans.append(ft.TextSpan(text=present(compose('{0} ', annotation))))

        return ft.Text(spans=spans, size=18, selectable=True, color=ft.Colors.ON_SURFACE)

    def _render_result(self):
        scheme = self.state.active_scheme
        sync_picker(self.scheme_picker, self.state)
        self.scheme_picker.visible = bool(self.state.scheme_names)
        colors = {'W':message('White'),'Y':message('Yellow'),'G':message('Green'),'B':message('Blue'),'R':message('Red'),'O':message('Orange')}
        self.scheme_context.value = (present(message('{0} up / {1} front', colors.get(scheme.memo_up, scheme.memo_up), colors.get(scheme.memo_front, scheme.memo_front)) + (message(' · own orientation') if scheme.scramble_from_own_orientation else '') if scheme else message('Choose a letter scheme to generate memo.')))
        self.setup_scheme_button.visible = scheme is None
        self.error.visible = bool(self.error.value)
        self.trace_diagnostics.visible = bool(self.details.value)
        if self.last_result is None:
            order = "EC"
        else:
            scheme = self.state.active_scheme
            order = (scheme.execution_order if scheme else "") or "EC"

        if self.last_result is None:
            sections = {
                "C": (message('Corners'), ft.Text("—", size=18, selectable=True, color=ft.Colors.ON_SURFACE)),
                "E": (message('Edges'), ft.Text("—", size=18, selectable=True, color=ft.Colors.ON_SURFACE)),
            }
        else:
            r = self.last_result
            sections = {
                "C": (message('Corners'), self._memo_control(
                    message('corners'), r.corner_letters, r.corner_pairs, r.corner_orientation,
                    r.corner_cycle_ids, r.corner_orientation_target_flags, r.corner_cycle_breaks,
                )),
                "E": (message('Edges'), self._memo_control(
                    message('edges'), r.edge_letters, r.edge_pairs, r.edge_orientation,
                    r.edge_cycle_ids, r.edge_orientation_target_flags, r.edge_cycle_breaks,
                )),
            }

        controls = []
        for key in order:
            title, memo_control = sections[key]
            controls.extend([
                ft.Text(present(title), weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
                memo_control,
            ])
        self.result_area.controls = controls
