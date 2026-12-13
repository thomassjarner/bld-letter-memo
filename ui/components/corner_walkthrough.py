"""A corner and edge scramble workspace driven by verified scramble plans."""
from core.messages import message, compose, join_text, error_message
from ui.language import present, tr
import json

import flet as ft

from core.corner_walkthrough import build_plan, target_letter, walkthrough_initial
from core.three_style import for_case
from ui.components.cycle_break_picker import apply_choice, open_picker
from core.walkthrough_details import move_statistics, step_commutator
from data.models import LetterScheme
from ui.components.algorithm_cube import AlgorithmCube
from ui.design import panel
from ui.theme_colors import ThemeAwarePage, apply_palette


@ft.control
class CornerWalkthrough(ThemeAwarePage, ft.Column):
    @property
    def state(self): return self.data

    def init(self):
        self.spacing = 8
        self.plan = None
        self.kind = 'corners'
        self._breaks = {'corners': {}, 'edges': {}}
        self._break_context = None
        self.scheme_name = self.state.data.active_scheme
        self._fingerprint = None
        self._viewport = (1200, 650)
        self.viewer = AlgorithmCube()
        self.viewer.pause_after_stage = True
        self.open_case_callback = None
        self.scramble = ft.TextField(label=tr('Scramble'), hint_text=tr('Paste a real 3×3 scramble'),
            multiline=True, min_lines=1, max_lines=3, text_size=16, border_radius=10, border_color=ft.Colors.OUTLINE_VARIANT, color=ft.Colors.ON_SURFACE,
            label_style=ft.TextStyle(size=11, color=ft.Colors.ON_SURFACE_VARIANT),
            hint_style=ft.TextStyle(size=12, color=ft.Colors.ON_SURFACE_VARIANT),
            on_change=self._input_changed, on_submit=self.generate)
        self.generate_button = ft.FilledButton(tr('Generate walkthrough'), height=36, on_click=self.generate)
        self.play_all_button = ft.FilledButton(tr('Play walkthrough'), icon=ft.Icons.PLAY_ARROW,
            height=36,
            tooltip=tr('Restart at the first algorithm. Pause between algs lets you continue at your own pace.'),
            disabled=True, on_click=self._play_all)
        self.previous_button = ft.IconButton(ft.Icons.SKIP_PREVIOUS, tooltip=tr('Previous algorithm'),
            width=32, height=32, icon_size=20, padding=4, on_click=lambda e: self._jump(-1))
        self.next_button = ft.IconButton(ft.Icons.SKIP_NEXT, tooltip=tr('Next algorithm'),
            width=32, height=32, icon_size=20, padding=4, on_click=lambda e: self._jump(1))
        self.restart_button = ft.IconButton(ft.Icons.RESTART_ALT, tooltip=tr('Restart walkthrough'),
            width=32, height=32, icon_size=20, padding=4, on_click=lambda e: self.viewer.seek(0))
        self.pause_switch = ft.Switch(label=tr('Pause between algs'), value=True,
            label_text_style=ft.TextStyle(size=11), on_change=self._pause_changed,
            tooltip=tr('Stop after each algorithm. Press Continue to next alg when you are ready.'))
        self.viewer.display_switches.controls.append(self.pause_switch)
        self.edge_view = ft.Dropdown(label=tr('Edges'), border_radius=10, border_color=ft.Colors.OUTLINE_VARIANT, value='scrambled', width=220, height=42, dense=True,
            text_size=12, color=ft.Colors.ON_SURFACE,
            label_style=ft.TextStyle(size=11, color=ft.Colors.ON_SURFACE_VARIANT),
            options=[ft.DropdownOption('hidden', tr('Hide edge colors')),
                     ft.DropdownOption('solved', tr('Show solved edges')),
                     ft.DropdownOption('scrambled', tr('Show scrambled edges'))], on_select=self._edge_changed,
            tooltip=tr('Solved-edge preview uses UF and your chosen parity helper. Edges move naturally during each alg.'))
        self.corner_view = ft.Dropdown(label=tr('Corners'), tooltip=tr('Corner display'), border_radius=10, border_color=ft.Colors.OUTLINE_VARIANT, value='scrambled', visible=False, width=220, height=42, dense=True,
            text_size=12, color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(size=11, color=ft.Colors.ON_SURFACE_VARIANT),
            options=[ft.DropdownOption('hidden', tr('Hide corner colors')),
                     ft.DropdownOption('solved', tr('Show solved corners')),
                     ft.DropdownOption('scrambled', tr('Show scrambled corners'))], on_select=self._edge_changed)
        self.memo_text = ft.Text(tr('Uses your selected scheme, buffer and cycle-break preferences.'),
                                 size=12, color=ft.Colors.ON_SURFACE_VARIANT)
        self.memo_row = ft.Row(wrap=True, spacing=8, run_spacing=2)
        self.status = ft.Text('', size=12, color=ft.Colors.ON_SURFACE)
        self.twist_text = ft.Text('', size=11, color=ft.Colors.ON_SURFACE_VARIANT, visible=False)
        self.detail_notes = ft.Column(spacing=6, tight=True)
        self.summary = ft.Column([self.status, self.twist_text, self.detail_notes], spacing=6, tight=True)
        self.details = ft.ExpansionTile(title=ft.Text(tr('Walkthrough details'), size=12, color=ft.Colors.ON_SURFACE_VARIANT),
            expanded=False, maintain_state=True, dense=True, min_tile_height=34, tile_padding=0,
            controls_padding=ft.Padding.only(top=4, bottom=6),
            expanded_cross_axis_alignment=ft.CrossAxisAlignment.START, controls=[self.summary],
            on_change=self._details_changed)
        self.feedback = ft.Text('', size=12, color=ft.Colors.ON_SURFACE_VARIANT)
        self.actions = ft.Row([self.play_all_button, self.previous_button, self.next_button,
                               self.restart_button, self.edge_view, self.corner_view], spacing=6, run_spacing=6, wrap=True)
        self.input_area = ft.Container()
        self.step_controls = []
        self._clear(message('Paste a scramble to generate a walkthrough.'), update=False)
        self.set_viewport(*self._viewport)

    def _page(self):
        try: return self.page
        except RuntimeError: return None

    def _update(self):
        apply_palette(self, self.state.data.dark_mode, self.state.data.light_theme)
        if self._page() is not None: self.update()

    def _current_fingerprint(self):
        scheme = self.state.data.schemes.get(self.scheme_name)
        records = {key: (record.preferred_algorithm, record.executions, [(a.id, a.name, a.alg, a.final_moves) for a in record.algorithms])
                   for key, record in self.state.data.corner_case_library.items()
                   if record.preferred_algorithm or record.algorithms or record.executions}
        return json.dumps([self.kind, self.scheme_name, scheme.to_dict() if scheme else None, records],
                          sort_keys=True, ensure_ascii=False)

    def _clear(self, message, *, error=False, update=True):
        self.viewer.stop(update=False)
        self.plan = None
        self.viewer.visible = False
        self.memo_row.controls = []
        self.memo_text.value = tr('Uses your selected scheme, buffer and cycle-break preferences.')
        self.memo_text.tooltip = present(self.memo_text.value)
        self.play_all_button.disabled = self.previous_button.disabled = self.next_button.disabled = self.restart_button.disabled = True
        self.status.value, self.status.color = present(message), ft.Colors.ERROR if error else ft.Colors.ON_SURFACE_VARIANT
        self.feedback.value, self.feedback.color = present(self.status.value), self.status.color
        self.twist_text.visible = False
        self.step_controls = [self.feedback]
        if hasattr(self, 'input_area'): self.set_viewport(*self._viewport)
        if update: self._update()

    def _input_changed(self, e=None):
        if self.plan and (self.scramble.value or '').strip() != self.plan.scramble:
            self._clear(message('Scramble changed. Generate a new walkthrough.'))

    def set_kind(self, kind):
        if kind == self.kind: return
        self.kind = kind
        self.edge_view.visible = kind == 'corners'
        self.corner_view.visible = kind == 'edges'
        if (self.scramble.value or '').strip(): self.generate()
        else: self._clear(message('Paste a scramble to generate a walkthrough.'), update=False)

    def generate(self, e=None, *, reviewing=None):
        self.viewer.stop(update=False)
        source = (self.scramble.value or '').strip()
        scheme = self.state.data.schemes.get(self.scheme_name)
        try:
            if len(source) > 8000 or len(source.split()) > 600:
                raise ValueError(message('Use at most 600 scramble moves.'))
            context = (source, self.scheme_name, json.dumps(scheme.to_dict(), sort_keys=True) if scheme else None)
            if context != self._break_context:
                self._breaks = {'corners': {}, 'edges': {}}
                self._break_context = context
            plan = build_plan(source, scheme, self.state.data.corner_case_library, self.kind, self._breaks[self.kind])
        except ValueError as ex:
            self._clear(error_message(ex), error=True)
            return
        self.plan, self._fingerprint = plan, self._current_fingerprint()
        self._render_memo(plan, scheme)
        moves, _, rotations = move_statistics(plan.algorithm.moves)
        total = message('{0} moves', moves) + (message(' + {0} cube rotations', rotations) if rotations else '')
        self.status.value = tr('{0} algorithms · {1} · buffer {2}', len(plan.steps), total, plan.buffer)
        self.status.color = ft.Colors.ON_SURFACE
        self.twist_text.visible = bool(plan.remaining_twists)
        self.twist_text.value = present((message('Edge flips · ') if self.kind == 'edges' else message('Corner twists · ')) + join_text(', ', plan.remaining_twists))
        self.play_all_button.disabled = self.previous_button.disabled = self.next_button.disabled = self.restart_button.disabled = not bool(plan.algorithm.moves)
        self._build_step_controls()
        self._load_viewer()
        if reviewing is not None and plan.steps:
            self._select_step(min(reviewing, len(plan.steps)-1))
        self.set_viewport(*self._viewport)
        self._update()

    def _render_memo(self, plan, scheme):
        breaks = {b.target_index: b for b in plan.trace_field('cycle_breaks')}
        stream = [(i, target_letter(scheme, t)) for i, (t, flag) in enumerate(
            zip(plan.trace_field('targets'), plan.trace_field('orientation_target_flags'))) if not flag]
        self.memo_text.value = tr('Edge memo · ') if self.kind == 'edges' else tr('Corner memo · ')
        self.memo_text.size, self.memo_text.weight = 15, ft.FontWeight.W_600
        def plain(label):
            return ft.Text(label, size=15, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE)
        groups = []
        for offset in range(0, len(stream), 2):
            group = stream[offset:offset+2]
            letters = ''.join(letter for _,letter in group)
            alias = self.state.get_pair_display(letters) if len(group)==2 and '?' not in letters else letters
            labels = alias if len(alias) == len(group) and all(len(l)==1 for _,l in group) else [l for _,l in group]
            pair = []
            for j, ((raw, _), label) in enumerate(zip(group, labels)):
                if '?' in letters and j: pair.append(plain(' / '))
                if label == '?': label = plan.trace_field('targets')[raw]
                info = breaks.get(raw)
                if info is None:
                    pair.append(plain(label))
                else:
                    pair.append(ft.TextButton(ft.Text(label, size=15, weight=ft.FontWeight.BOLD,
                        style=ft.TextStyle(decoration=ft.TextDecoration.UNDERLINE), color=ft.Colors.PRIMARY),
                        key=f'cycle_break_{self.kind}_{info.break_index}', height=32, width=max(24,9*len(label)+8),
                        tooltip=tr('Change cycle break: {0} · {1}', label, info.chosen_sticker),
                        style=ft.ButtonStyle(padding=ft.Padding.symmetric(horizontal=3),
                            shape=ft.RoundedRectangleBorder(radius=4)),
                        on_click=lambda e, pick=info: self._choose_break(pick)))
            groups.append(ft.Row(pair, spacing=0, tight=True))
        self.memo_row.controls = [self.memo_text, *(groups or [plain(tr('No permutation targets'))])]

    def _choose_break(self, info):
        old_plan = self.plan
        def change(choice):
            if self.plan is not old_plan: return
            apply_choice(self._breaks[self.kind], info, choice)
            first = sum(not flag for flag in old_plan.trace_field('orientation_target_flags')[:info.target_index]) // 2
            self.generate(reviewing=first)
        return open_picker(self._page(), self.state, self.state.data.schemes[self.scheme_name], self.kind, info, change)

    def _build_step_controls(self):
        controls = [self.memo_row]
        if self.plan.trace_field('cycle_breaks'):
            controls.append(ft.Text(tr('Select an underlined letter to change the cycle break.'), size=11,
                                    color=ft.Colors.ON_SURFACE_VARIANT))
        for warning in self.plan.warnings:
            controls.append(ft.Text(present(warning), size=11, color=ft.Colors.ERROR))
        for i, step in enumerate(self.plan.steps):
            pair = self.state.get_pair_display(step.letters) if '?' not in step.letters else compose('{0} / {1}', step.first, step.second)
            title = compose('{0} · {1}', i + 1, pair)
            part = step.parts[0]
            record = self.state.data.corner_case_library.get(part.case_id)
            personal = bool(record and any(a.id == part.algorithm_id for a in record.algorithms))
            moves, quarters, rotations = move_statistics(step.moves)
            stats = [message('{0} moves', moves), message('{0} quarter turns', quarters), message('{0} subset', for_case(part.case_id).subset_for(*part.case_id.split(':')))]
            if rotations: stats.append(message('{0} cube rotations', rotations))
            stats.append((message('Saved custom') if personal else message('Built-in')) + ' · ' + (message(record.status.title()) if record else message('New')))
            notation = step_commutator(step)
            provenance = join_text(' + ', (part.name for part in step.parts))
            setup = next((part.setup for part in step.parts if part.setup), ())
            if setup: provenance += message(' · buffer setup ') + join_text(' ', setup)
            controls.append(panel(ft.Column([
                ft.Row([ft.TextButton(present(title), tooltip=tr('Open this case in the algorithm editor'),
                            on_click=lambda e, selected=part: self._open_step_case(selected)),
                        ft.Container(expand=True),
                        ft.IconButton(ft.Icons.SKIP_NEXT, tooltip=tr('Jump to this algorithm on the cube'), icon_size=18,
                            width=32, height=32, padding=4, on_click=lambda e, index=i: self._select_step(index)),
                        ft.IconButton(ft.Icons.PLAY_ARROW, tooltip=tr('Play this algorithm'), icon_size=20,
                            width=32, height=32, padding=4, on_click=lambda e, index=i: self._select_step(index, play=True))], spacing=4),
                ft.Text(present(compose('{0} → {1} → {2}', self.plan.buffer, step.first, step.second)), size=11, color=ft.Colors.ON_SURFACE_VARIANT),
                ft.Row([ft.Container(ft.Text(present(stat), size=11, color=ft.Colors.ON_SURFACE_VARIANT),
                    padding=ft.Padding.symmetric(horizontal=6, vertical=3), border_radius=5,
                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST) for stat in stats], spacing=5, run_spacing=5, wrap=True),
                ft.Text(tr('Commutator'), size=11, color=ft.Colors.ON_SURFACE_VARIANT),
                ft.Text(present(notation or message('No short commutator found for this execution.')), size=14 if notation else 12,
                    selectable=True, font_family='monospace' if notation else None,
                    color=ft.Colors.PRIMARY if notation else ft.Colors.ON_SURFACE_VARIANT),
                ft.Text(tr('Final alg'), size=11, color=ft.Colors.ON_SURFACE_VARIANT),
                ft.Text(present(join_text(' ', step.moves)), size=14, selectable=True, font_family='monospace', color=ft.Colors.ON_SURFACE,
                    tooltip=present(join_text(' ', step.moves))),
                ft.Text(present(provenance), size=11, color=ft.Colors.ON_SURFACE_VARIANT, max_lines=2, tooltip=present(provenance)),
                ft.TextButton(tr('Open case & edit alg'), icon=ft.Icons.OPEN_IN_NEW,
                    on_click=lambda e, selected=part: self._open_step_case(selected)),
            ], spacing=5, tight=True), padding=10))
        if not self.plan.steps:
            controls.append(ft.Text((tr('No paired edge algorithms for this scramble.') if self.kind == 'edges' else tr('No paired corner algorithms for this scramble.')),
                                    size=14, color=ft.Colors.PRIMARY))
        notes = []
        if self.plan.trace.three_style_parity_applied:
            notes.append(ft.Text(tr('Edge memo uses your parity swap. The cube starts on the original scramble.'),
                                 size=11, color=ft.Colors.ON_SURFACE_VARIANT))
        notes.append(ft.Text(tr('Uses your saved preferred algorithms. Built-in recommendations may not be optimal.'),
                                size=11, color=ft.Colors.ON_SURFACE_VARIANT))
        self.detail_notes.controls = notes
        controls.append(self.details)
        self.step_controls = controls

    def _load_viewer(self, index=0, boundary=None, component_boundary=None):
        plan = self.plan
        initial = walkthrough_initial(plan, (self.corner_view if self.kind == 'edges' else self.edge_view).value)
        self.viewer.edge_colors = self.kind == 'edges' or self.edge_view.value != 'hidden'
        self.viewer.corner_colors = self.kind == 'corners' or self.corner_view.value != 'hidden'
        scheme = LetterScheme.from_dict(plan.scheme_name, plan.scheme_snapshot)
        targets = {stage.label: (step.first, step.second)
                   for stage, step in zip(plan.algorithm.stages, plan.steps)}
        notations = {stage.label: step_commutator(step)
                     for stage, step in zip(plan.algorithm.stages, plan.steps)}
        self.viewer.visible = True
        self.viewer.load(plan.algorithm, initial=initial, scheme=scheme, preserve_stages=True,
                         stage_targets=targets, stage_notations=notations, buffer=plan.buffer)
        self.viewer.index = min(index, len(self.viewer.algorithm.moves))
        self.viewer.dark_mode = self.state.data.dark_mode
        self.viewer.set_simultaneous_moves(self.state.data.simultaneous_moves)
        self.viewer._boundary_stage = boundary
        self.viewer._boundary_component = component_boundary if self.viewer.component_mode else None
        self.viewer.play_button.disabled = not bool(self.viewer.algorithm.moves)
        self.viewer._redraw(update=False)

    def _details_changed(self, e):
        self.details.expanded = e.data is True or str(e.data).lower() == 'true'

    def _open_step_case(self, part):
        self.viewer.stop(update=False)
        if self.open_case_callback: self.open_case_callback(part)

    def _pause_changed(self, e=None):
        self.viewer.stop(update=False)
        self.viewer.pause_after_stage = bool(self.pause_switch.value)
        self._update()

    def _edge_changed(self, e=None):
        if self.plan: self._load_viewer(self.viewer.index, self.viewer._boundary_stage, self.viewer._boundary_component)
        self.set_viewport(*self._viewport)
        self._update()

    def _select_step(self, index, *, play=False):
        if not self.plan: return
        step = self.viewer.algorithm.stages[index]
        self.viewer.seek(step.start)
        if play: self.viewer.play_to(step.end)

    def _play_all(self, e=None):
        if self.plan and self.plan.algorithm.moves:
            self.viewer.seek(0)
            self.viewer.play_to(len(self.viewer.algorithm.moves))

    def _jump(self, direction):
        if not self.plan: return
        if direction > 0:
            index = next((s.start for s in self.viewer.algorithm.stages if s.start > self.viewer.index), len(self.viewer.algorithm.moves))
        else:
            index = next((s.start for s in reversed(self.viewer.algorithm.stages) if s.start < self.viewer.index), 0)
        self.viewer.seek(index)

    def refresh(self, scheme_name, *, update=True):
        switched = self.scheme_name != scheme_name
        self.scheme_name = scheme_name
        self.viewer.dark_mode = self.state.data.dark_mode
        self.viewer.set_simultaneous_moves(self.state.data.simultaneous_moves)
        if switched and self.plan and (self.scramble.value or '').strip() == self.plan.scramble and scheme_name:
            self.generate()
            return
        if self.plan and self._fingerprint != self._current_fingerprint():
            self._clear(message('Scheme or case algorithms changed. Generate again to use the current choices.'), update=False)
        elif self.plan:
            self.viewer._redraw(update=False)
            self._build_step_controls()
            self.set_viewport(*self._viewport)
        if update: self._update()

    def open_scramble(self, source, scheme_name, kind=None):
        if kind:
            self.kind = kind
            self.edge_view.visible = kind == 'corners'
            self.corner_view.visible = kind == 'edges'
        self.scheme_name = scheme_name
        self.scramble.value = source
        self.generate()

    def set_active(self, active):
        if not active: self.viewer.stop(update=False)

    def set_viewport(self, width, height):
        width, height = max(240, width), max(60, height)
        self._viewport = self.width, self.height = width, height
        wide = width >= 980 and height >= 360
        self.scramble.expand = wide
        self.scramble.width = None if wide else width
        self.input_area.padding = None if wide else ft.Padding.only(top=6)
        self.input_area.content = (present(ft.Row([self.scramble, self.generate_button], spacing=10) if wide else ft.Column([self.scramble, self.generate_button], spacing=8, tight=True)))
        self.input_area.height = 62 if wide else None
        self.edge_view.width = self.corner_view.width = min(220, width - 24)
        if wide:
            available = height - self.input_area.height - 42 - self.spacing * 2
            left_width = round((width - 10) * .54)
            right_width = width - left_width - 10
            self.viewer.set_viewport(left_width - 24, min(360, max(140, round(available * .62))))
            cube_scroll = ft.ListView([self.viewer], spacing=4, height=available - 24, scroll=ft.ScrollMode.AUTO,
                                      build_controls_on_demand=False)
            steps_scroll = ft.ListView(self.step_controls, spacing=8, height=available - 24,
                                       scroll=ft.ScrollMode.AUTO, build_controls_on_demand=False)
            self.actions.height = 42
            self.controls = [self.input_area, self.actions, ft.Row([
                panel(cube_scroll, width=left_width, height=available, padding=12),
                panel(steps_scroll, width=right_width, height=available, padding=12),
            ], spacing=10, vertical_alignment=ft.CrossAxisAlignment.START)]
        else:
            self.actions.height = None
            self.viewer.set_viewport(width - 24, min(320, max(160, height * .5)))
            self.controls = [ft.ListView([self.input_area, self.actions, self.viewer,
                ft.Column(self.step_controls, spacing=8, tight=True)], height=height,
                spacing=10, scroll=ft.ScrollMode.AUTO, build_controls_on_demand=False)]
