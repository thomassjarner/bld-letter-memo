"""Portable 3D/2D algorithm playback using Flet's native Canvas."""
from core.messages import message, compose, join_text
from ui.language import present, tr
import asyncio
import math
from core.algorithms import inverse_moves, is_half_turn, unsigned_half
import time

import flet as ft
import flet.canvas as cv

from core.algorithms import Algorithm, Stage, algorithm_states, changed_stickers, normalized_state, parse_algorithm, simplified_algorithm, staged_execution
from core.algorithm_playback import playback_steps
from core.commutator_playback import align_notation, commutator_study, component_execution
from core.tracer import _key, _solved
from ui.components.cube_projection import project_cube
from ui.components.cube_painter import CubePainter
from ui.theme_colors import apply_palette

TARGET_FPS = 60


@ft.control
class AlgorithmCube(ft.Column):
    def init(self):
        self.spacing = 6
        self.algorithm = None
        self.original_algorithm = None
        self.simultaneous_moves = False
        self._steps = ()
        self._sequence_generation = 0
        self._preserve_stages = False
        self._stage_targets = {}
        self._stage_focus = {}
        self._boundary_stage = None
        self._boundary_component = None
        self._studies = {}
        self._notation_views = []
        self._components = []
        self._requested_component_mode = False
        self.pause_after_stage = False
        self._initial = None
        self.states = [_solved()]
        self.index = 0
        self.scheme = None
        self.dark_mode = False
        self.targets = ()
        self.buffer = 'UFR'
        self.edge_colors = True
        self.corner_colors = True
        self.affected = None
        self.yaw, self.pitch = -.62, .45
        self.playing = False
        self._token = 0
        self._step_target = None
        self._caption_key = None
        self._moving, self._fraction = None, 0
        self._drag_revision = 0
        self._drag_pending = False
        self._drag_dirty = False
        self._drag_position = None
        self._drag_active = False
        self._drag_last_paint = float('-inf')
        self._viewport = (460, 300)
        self.mode_picker = ft.Dropdown(value='3D', width=94, height=36, dense=True,
            color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT),
            options=[ft.DropdownOption('3D'), ft.DropdownOption('2D')],
            on_select=self._change_view_mode)
        self.letter_switch = ft.Switch(label=tr('Show letters'), value=True,
            label_text_style=ft.TextStyle(size=11), on_change=lambda e: self._redraw())
        self.focus_switch = ft.Switch(label=tr('Highlight pieces'), value=True,
            label_text_style=ft.TextStyle(size=11), on_change=lambda e: self._redraw())
        self.display_switches = ft.Row([self.letter_switch, self.focus_switch], spacing=12, run_spacing=0, wrap=True)
        self.structure_switch = ft.Checkbox(label=tr('Original commutator stages'), value=False,
            visual_density=ft.VisualDensity.COMPACT, label_style=ft.TextStyle(size=11),
            tooltip=tr('Study the original setup and A/B stages. Clean execution is the default.'), on_change=self._change_structure)
        self.canvas = cv.Canvas(width=460, height=300)
        self.canvas._cube_fixed_paints = True
        self._painter = CubePainter(self.canvas)
        self.drag_area = ft.Container(width=460, height=300, bgcolor=ft.Colors.TRANSPARENT)
        def local_event(callback):
            def handle(event):
                # Camera and stepping handlers publish their own frames.
                # The default Flet after-event update would walk the page too.
                ft.context.disable_auto_update()
                callback(event)
            return handle
        self.canvas.content = ft.GestureDetector(content=present(self.drag_area), mouse_cursor=ft.MouseCursor.GRAB,
            on_pan_start=local_event(self._drag_start), on_pan_update=local_event(self._drag),
            on_pan_end=local_event(self._drag_end), on_pan_cancel=local_event(self._drag_end), drag_interval=16)
        def icon_button(icon, tooltip, callback):
            if icon != ft.Icons.PLAY_ARROW:
                icon = ft.Icon(icon, size=20, semantics_label=present(tooltip))
            return ft.IconButton(icon, tooltip=present(tooltip), on_click=callback,
                                 icon_size=20, width=36, height=36, padding=4)
        self.play_button = icon_button(ft.Icons.PLAY_ARROW, message('Play / pause'), self._toggle)
        self.play_button.style = ft.ButtonStyle(
            color={ft.ControlState.DEFAULT: ft.Colors.ON_PRIMARY_CONTAINER,
                   ft.ControlState.DISABLED: ft.Colors.ON_SURFACE_VARIANT},
            bgcolor={ft.ControlState.DEFAULT: ft.Colors.PRIMARY_CONTAINER,
                     ft.ControlState.DISABLED: ft.Colors.SURFACE_CONTAINER_HIGH},
            shape=ft.RoundedRectangleBorder(radius=8))
        self.reset_view = ft.TextButton(tr('Reset view'), icon=ft.Icons.CENTER_FOCUS_STRONG,
            tooltip=tr('Restore the front, right and upper view without restarting the algorithm.'),
            height=32, on_click=self._reset_camera)
        self.display_switches.spacing = 6
        self.display_switches.controls.append(self.reset_view)
        self.counter = ft.Text('0 / 0', size=13, color=ft.Colors.ON_SURFACE_VARIANT, tooltip=tr('Moves completed'))
        self.speed = ft.Dropdown(value='.6', width=106, height=48, dense=True, text_size=12,
            content_padding=ft.Padding.symmetric(horizontal=8, vertical=3),
            tooltip=tr('Playback speed'),
            color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT),
            options=[ft.DropdownOption('.3', tr('Fast')), ft.DropdownOption('.6', tr('Normal')), ft.DropdownOption('1.2', tr('Slow'))])
        self.playback_mode = ft.Dropdown(value='full', width=138, height=48, dense=True, text_size=12,
            content_padding=ft.Padding.symmetric(horizontal=8, vertical=3),
            color=ft.Colors.ON_SURFACE, visible=False,
            options=[ft.DropdownOption('full', tr('Full alg')), ft.DropdownOption('components', tr('Components'))],
            tooltip=tr('Pause after setup, the whole commutator, and undo setup. Switching mode restarts the current alg.'),
            on_select=self._change_playback_mode)
        for field in (self.speed, self.playback_mode, self.mode_picker):
            field.border_radius = 10
            field.border_color = ft.Colors.OUTLINE_VARIANT
        self.move_text = ft.Text('', size=14, font_family='monospace', color=ft.Colors.ON_SURFACE)
        self.notation_text = ft.Text('', size=13, font_family='monospace', selectable=True,
                                    color=ft.Colors.ON_SURFACE, visible=False)
        self.component_status = ft.Text('', size=11, color=ft.Colors.ON_SURFACE_VARIANT, visible=False)
        self.stage_buttons = ft.Row(spacing=2, wrap=True)
        self.stage_text = ft.Text('', size=11, color=ft.Colors.ON_SURFACE_VARIANT)
        self.current_stage = ft.Text('', size=12, weight=ft.FontWeight.W_600,
                                     color=ft.Colors.PRIMARY, visible=False, max_lines=2)
        self.continue_button = ft.FilledTonalButton(message('Continue to next alg'),
            icon=ft.Icons.PLAY_ARROW, visible=False, on_click=self._toggle,
            style=ft.ButtonStyle(color=ft.Colors.ON_PRIMARY_CONTAINER, bgcolor=ft.Colors.PRIMARY_CONTAINER))
        self.stage_status = ft.Row([self.current_stage, self.continue_button],
                                   spacing=8, run_spacing=4, wrap=True, visible=False)
        self.view_options = ft.ExpansionTile(title=ft.Text(tr('View options & stages'), size=12, color=ft.Colors.ON_SURFACE_VARIANT),
            dense=True, min_tile_height=34, tile_padding=0, controls_padding=ft.Padding.only(bottom=4),
            maintain_state=True, expanded_cross_axis_alignment=ft.CrossAxisAlignment.START,
            controls=[ft.Row([self.mode_picker, ft.Text(tr('Drag the 3D cube to look around.'), size=11,
                          color=ft.Colors.ON_SURFACE_VARIANT, expand=True)], spacing=8),
                      ft.Row([self.structure_switch], tight=True), self.stage_text, self.stage_buttons])
        timeline = ft.Row([icon_button(ft.Icons.FIRST_PAGE, message('First move'), lambda e: self.seek(0)),
                    icon_button(ft.Icons.CHEVRON_LEFT, message('Previous move'), local_event(lambda e: self._step(-1))),
                    self.play_button,
                    icon_button(ft.Icons.CHEVRON_RIGHT, message('Next move'), local_event(lambda e: self._step(1))),
                    icon_button(ft.Icons.LAST_PAGE, message('Last move'), lambda e: self.seek(len(self.states) - 1))],
                    spacing=2, tight=True)
        self.transport = ft.Row([timeline, self.counter, self.speed, self.playback_mode], spacing=8, run_spacing=4, wrap=True)
        def track_row(name, text, tip):
            text.expand = True
            return ft.Row([ft.Text(present(name), size=11, width=63, tooltip=present(tip), color=ft.Colors.ON_SURFACE_VARIANT),
                           text], vertical_alignment=ft.CrossAxisAlignment.START, spacing=6)
        self.notation_row = track_row(message('Notation'), self.notation_text, message('Written commutator. The highlight follows the move above.'))
        self.move_row = track_row(message('Go to move'), self.move_text, message('Select a move to pause just before it.'))
        self.track = ft.Column([self.move_row, self.notation_row, self.component_status], spacing=3, tight=True)
        self.controls = [self.canvas, self.stage_status, self.transport, self.track,
                         self.display_switches, self.view_options]
        self._redraw(update=False)

    def _page(self):
        try:
            return self.page
        except RuntimeError:
            return None

    def _update(self):
        # During an interpolated turn, publish just the Canvas. The controls,
        # stage labels and move list only change at move boundaries.
        if self.playing and self._moving is not None:
            if self._page() is not None:
                self.canvas.update()
            return
        # Canvas paints already have concrete colors. Resolve only the text
        # rebuilt during playback, rather than traversing every polygon/frame.
        apply_palette(self.move_text, self.dark_mode)
        apply_palette(self.stage_text, self.dark_mode)
        apply_palette(self.counter, self.dark_mode)
        apply_palette(self.current_stage, self.dark_mode)
        apply_palette(self.notation_text, self.dark_mode)
        apply_palette(self.component_status, self.dark_mode)
        apply_palette(self.continue_button, self.dark_mode)
        if self._page() is not None:
            self.update()

    def load(self, algorithm, *, initial=None, scheme=None, targets=(), preserve_stages=False,
             stage_targets=None, stage_notations=None, buffer='UFR'):
        self.stop(update=False)
        self.original_algorithm = parse_algorithm(algorithm) if isinstance(algorithm, str) else algorithm
        self._initial = dict(initial) if initial is not None else None
        self.structure_switch.value = False
        self._preserve_stages = preserve_stages
        self._stage_targets = stage_targets or {}
        self.buffer = buffer
        self.structure_switch.visible = not preserve_stages
        self.scheme, self.targets = scheme, tuple(targets)
        parents = self.original_algorithm.stages if preserve_stages else (Stage(message('Algorithm'), 0, len(self.original_algorithm.moves)),)
        self._studies = {}
        for parent in parents:
            moves = self.original_algorithm.moves[parent.start:parent.end]
            source = ((stage_notations or {}).get(parent.label) if stage_notations is not None else join_text(' ', moves)) if preserve_stages else self.original_algorithm.source
            study = commutator_study(source, grouped=True) if source else None
            self._studies[parent.label] = study if align_notation(study, moves) is not None else None
        available = any(self._studies.values()) and sum(
            len(self._studies[p.label].moves) if self._studies.get(p.label) else p.end - p.start for p in parents) <= 4800
        self.playback_mode.disabled = not available
        self.playback_mode.visible = bool(available)
        self.playback_mode.value = 'components' if available and self._requested_component_mode else 'full'
        self._set_playback_algorithm()

    @property
    def component_mode(self): return self.playback_mode.value == 'components'

    def _rebuild_steps(self):
        self._sequence_generation += 1
        grouping = self.algorithm
        if grouping is not None and self.component_mode:
            grouping = Algorithm(grouping.source, grouping.moves,
                                 grouping.stages + tuple(c[0] for c in self._components))
        self._steps = playback_steps(grouping, self.simultaneous_moves) if grouping is not None else ()

    def _set_playback_algorithm(self):
        self.stop(update=False)
        base = (self.original_algorithm if self._preserve_stages else
                staged_execution(self.original_algorithm) if self.structure_switch.value and not self.component_mode else
                simplified_algorithm(self.original_algorithm))
        parents = base.stages if self._preserve_stages else (Stage(message('Algorithm'), 0, len(base.moves)),)
        self._notation_views, self._components = [], []
        moves, stages = [], []
        for parent in parents:
            study = self._studies.get(parent.label)
            if study and self.structure_switch.value and not self.component_mode and not self._preserve_stages:
                # Detailed A/B stages are available when explicitly requested.
                study = commutator_study(study.source)
            local = base.moves[parent.start:parent.end]
            start = len(moves) if self.component_mode else parent.start
            if self.component_mode and study:
                local, tracking, components = component_execution(study, simplified_algorithm(
                    Algorithm(base.source, local, (), explicit_moves=True)).moves)
            else:
                tracking = align_notation(study, local)
                components = (Stage(message('Algorithm'), 0, len(local)),)
            if self.component_mode:
                moves.extend(local)
                stages.append(Stage(parent.label, start, len(moves)))
            view_index = len(self._notation_views)
            self._notation_views.append(dict(label=parent.label, start=start, end=start + len(local),
                                            study=study, tracking=tracking, components=components))
            if self.component_mode:
                self._components.extend((Stage(c.label, start + c.start, start + c.end), view_index, i)
                                        for i, c in enumerate(components) if c.end > c.start)
        if self.component_mode:
            self.algorithm = Algorithm(self.original_algorithm.source, tuple(moves),
                tuple(stages) if self._preserve_stages else tuple(c[0] for c in self._components))
        else: self.algorithm = base
        self.structure_switch.visible = not self._preserve_stages and not self.component_mode
        self.states = algorithm_states(self.algorithm, self._initial)
        self._rebuild_steps()
        self._caption_key, self.index = None, 0
        self._boundary_stage = None
        self._boundary_component = None
        self.affected = (set() if self._preserve_stages else
                         {frozenset(s) for s in changed_stickers(normalized_state(self.original_algorithm)) if len(s) > 1})
        self._stage_focus = {}
        if self._preserve_stages:
            for stage in self.algorithm.stages:
                before, after = self.states[stage.start], self.states[stage.end]
                # Highlight the occupants actually moved by this alg. Home
                # identities at the buffer/targets can differ after every pair.
                affected = {frozenset(home) for position, home in before.items()
                            if len(home) > 1 and home != after[position]}
                colors = {}
                for sticker, color in zip((self.buffer, *self._stage_targets.get(stage.label, ())),
                                          ('#80CFC1', '#6DD8C3', '#FFD08A')):
                    piece = frozenset(before[_key(sticker)])
                    if piece in affected: colors[piece] = color
                highlights = {home: colors.get(frozenset(home), '#6DD8C3')
                              for home in before.values() if frozenset(home) in affected}
                self._stage_focus[stage.label] = affected, highlights
        self.stage_buttons.controls = [ft.TextButton(present(s.label), on_click=lambda e, stage=s: self.play_stage(stage))
                                      for s in self.algorithm.stages] if len(self.algorithm.stages) > 1 else []
        self._redraw(update=False)

    def _change_playback_mode(self, e=None):
        self._requested_component_mode = self.component_mode
        if self.original_algorithm is None: return
        parent = self._active_stage() if self._preserve_stages else None
        label = parent.label if parent else None
        self._set_playback_algorithm()
        if label:
            self.index = next((s.start for s in self.algorithm.stages if s.label == label), 0)
        self._redraw()

    def _change_structure(self, e=None):
        if self.original_algorithm is not None:
            self._set_playback_algorithm()
            self._update()

    def set_simultaneous_moves(self, enabled):
        enabled = bool(enabled)
        if enabled != self.simultaneous_moves:
            self.stop(update=False)
            self.simultaneous_moves = enabled
            self._rebuild_steps()
            self._caption_key = None
            self._redraw(update=False)

    def set_viewport(self, width, height=300):
        width, height = max(180, width), max(140, height)
        self._viewport = (width, height)
        self.width = self.canvas.width = self.drag_area.width = width
        self.canvas.height = self.drag_area.height = height
        self._redraw(update=False)

    def _active_stage(self):
        if self._boundary_stage is not None and self.index == self._boundary_stage.end:
            return self._boundary_stage
        if self.algorithm is None: return None
        return next((s for s in self.algorithm.stages if s.start <= self.index < s.end),
                    self.algorithm.stages[-1] if self.algorithm.stages else None)

    def _redraw(self, update=True):
        # The move boundary paints the exact state and caption together.
        if self.playing and self._moving and self._fraction >= 1:
            return
        highlights = None
        if self._preserve_stages and self.algorithm.stages:
            stage = self._active_stage()
            self.targets = self._stage_targets.get(stage.label, ())
            self.affected, highlights = self._stage_focus[stage.label]
        tiles = project_cube(self.states[self.index], *self._viewport, scheme=self.scheme,
            mode=self.mode_picker.value, yaw=self.yaw, pitch=self.pitch,
            letters=self.letter_switch.value, focus=self.focus_switch.value,
            targets=self.targets, affected=self.affected, moving=self._moving, fraction=self._fraction,
            edge_colors=self.edge_colors, corner_colors=self.corner_colors, buffer=self.buffer, highlight_stickers=highlights)
        self._painter.draw(tiles, net=self.mode_picker.value == '2D')
        caption_key = (id(self.algorithm), self.index, self.simultaneous_moves, self._boundary_stage, self._boundary_component)
        if caption_key != self._caption_key:
            self._caption_key = caption_key
            self._render_caption()
        if update:
            self._update()

    def _render_caption(self):
        self.set_sequence_visible(self.move_text.visible)
        self.counter.value = present(compose('{0} / {1}', self.index, len(self.states) - 1))
        if self.algorithm:
            stage = next((s.label for s in self.algorithm.stages if s.start <= self.index < s.end), message('Finished'))
            self.stage_text.value = present(stage)
            self.current_stage.visible = self._preserve_stages and bool(self.algorithm.stages)
            self.current_stage.value = (present(message('Completed · ') + self._boundary_stage.label if self._boundary_stage else message('Current algorithm · ') + stage if stage != 'Finished' else message('Sequence complete')))
            self.continue_button.visible = ((self._boundary_stage is not None or self._boundary_component is not None)
                                            and self.index < len(self.states) - 1)
            self.stage_status.visible = self.current_stage.visible or self.continue_button.visible
            following = next((c[0] for c in self._components if c[0].start == self.index), None)
            self.continue_button.content = (present(message('Continue to next alg') if self._boundary_stage is not None else message('Continue · ') + following.label if following is not None else message('Continue')))
            active_stage = self._active_stage()
            highlight = max(0, self.index - 1) if self._boundary_stage or self._boundary_component or self.index == len(self.states) - 1 else self.index
            self.move_text.spans = [ft.TextSpan(present(step.caption + ' '),
                semantics_label=tr('Jump to move {0}: {1}', step.start + 1, step.caption),
                on_click=lambda e, index=step.start, gen=self._sequence_generation: self._seek_from_track(index, gen),
                style=ft.TextStyle(
                weight=ft.FontWeight.BOLD if step.start <= highlight < step.end else ft.FontWeight.NORMAL,
                decoration=ft.TextDecoration.UNDERLINE if step.start <= highlight < step.end else None,
                bgcolor=ft.Colors.PRIMARY_CONTAINER if step.start <= highlight < step.end else None,
                color=(ft.Colors.ON_PRIMARY_CONTAINER if step.start <= highlight < step.end else
                       next((ft.Colors.PRIMARY if s.label in ('A', message('Undo A')) else
                             ft.Colors.TERTIARY if s.label in ('B', message('Undo B')) else
                             ft.Colors.ON_SURFACE_VARIANT if 'setup' in s.label.lower() else ft.Colors.ON_SURFACE
                             for s in self.algorithm.stages if s.start <= step.start < s.end), ft.Colors.ON_SURFACE))))
                for step in self._steps if not self._preserve_stages or active_stage is not None
                and active_stage.start <= step.start < active_stage.end]
            self._render_notation(highlight)
            self.notation_row.visible = self.notation_text.visible

    def set_sequence_visible(self, visible):
        self.move_text.visible = bool(visible)
        self.track.visible = bool(visible and self._steps)

    def _seek_from_track(self, index, generation):
        if self.track.visible and generation == self._sequence_generation:
            self.seek(index)

    def _render_notation(self, highlight):
        parent = self._active_stage() if self._preserve_stages else None
        view = (next((v for v in self._notation_views if v['label'] == parent.label), None) if parent else
                self._notation_views[0] if self._notation_views else None)
        study = view['study'] if view else None
        tracking = view['tracking'] if view else None
        self.component_status.color = ft.Colors.ON_SURFACE_VARIANT
        self.notation_text.visible = study is not None
        self.component_status.visible = study is not None or self.component_mode and view is not None
        self.notation_text.spans = []
        if study is None or tracking is None:
            self.component_status.value = present(message('Algorithm · moves only') if self.component_mode else '')
            return
        if not tracking:
            self.notation_text.spans = [ft.TextSpan(present(t.text), style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))
                                        for t in study.tokens]
            self.component_status.value = tr('Identity · no moves')
            return
        local = min(max(0, highlight - view['start']), len(tracking) - 1)
        beat = next((s for s in self._steps if s.start <= highlight < s.end), None)
        finish = min(len(tracking), (beat.end - view['start']) if beat else local + 1)
        current = tracking[local:max(local + 1, finish)]
        refs = frozenset().union(*(m.references for m in current))
        owners = frozenset().union(*(m.components for m in current))
        active_refs = frozenset().union(*(m.references for i in owners
            for m in study.tracked[study.components[i].start:study.components[i].end]))
        labels = join_text(' + ', (study.components[i].label for i in sorted(owners))) or message('Execution move')
        def part_color(label):
            if label == message('Commutator'): return ft.Colors.PRIMARY
            role = label.removeprefix(message('Undo ')).split(' · ')[0]
            return ft.Colors.PRIMARY if role == 'A' else ft.Colors.TERTIARY if role == 'B' else ft.Colors.ON_SURFACE_VARIANT
        colors = {ref: part_color(c.label) for c in study.components
                  for m in study.tracked[c.start:c.end] for ref in m.references}
        if len(owners) == 1: self.component_status.color = part_color(study.components[next(iter(owners))].label)
        completed = self._boundary_component is not None or self._boundary_stage is not None or self.index == len(self.states) - 1
        self.component_status.value = present(message('{0} complete', labels) if completed else labels)
        if self.component_mode and len(owners) == 1 and not completed:
            component = view['components'][next(iter(owners))]
            self.component_status.value += compose(' · {0}/{1}', local - component.start + 1, component.end - component.start)
        self.notation_text.spans = [ft.TextSpan(present(token.text), style=ft.TextStyle(
            weight=ft.FontWeight.BOLD if token.reference in refs else ft.FontWeight.NORMAL,
            decoration=ft.TextDecoration.UNDERLINE if token.reference in refs else None,
            bgcolor=ft.Colors.PRIMARY_CONTAINER if token.reference in refs else None,
            color=ft.Colors.ON_PRIMARY_CONTAINER if token.reference in refs else
                  ft.Colors.ON_SURFACE if token.reference in active_refs and colors.get(token.reference) == ft.Colors.ON_SURFACE_VARIANT else
                  colors.get(token.reference, ft.Colors.ON_SURFACE_VARIANT)))
            for token in study.tokens]

    def _drag_start(self, e):
        self._cancel_drag()
        if self.mode_picker.value == '3D':
            self._drag_active = True
            self._drag_position = getattr(e, 'local_position', None)

    def _drag(self, e):
        if not self._drag_active or self.mode_picker.value != '3D':
            return
        position = getattr(e, 'local_position', None)
        if position is not None and self._drag_position is not None:
            dx, dy = position.x - self._drag_position.x, position.y - self._drag_position.y
        else:
            delta = getattr(e, 'local_delta', None)
            dx, dy = (delta.x, delta.y) if delta is not None else (0, 0)
        self._drag_position = position
        if dx or dy:
            self.yaw += dx * .01
            self.pitch = min(1.2, max(-1.2, self.pitch + dy * .01))
            self._drag_dirty = True
            self._queue_drag_frame()

    def _drag_end(self, e):
        # End events carry the final position even if the last throttled update
        # was omitted. Do not replay a stream of old pointer deltas after release.
        if not self._drag_active:
            return
        if self._drag_position is not None:
            self._drag(e)
        self._drag_active = False
        self._drag_position = None
        if self._drag_dirty:
            self._queue_drag_frame()

    def _queue_drag_frame(self):
        if self._drag_pending or self.playing:
            return  # Playback already paints the latest camera every frame.
        page = self._page()
        if page is None:
            self._drag_dirty = False
            self._redraw(update=False)
            return
        self._drag_pending = True
        try:
            page.run_task(self._draw_drag_frames, self._drag_revision)
        except RuntimeError:
            self._drag_pending = False  # The viewer may have just detached.

    async def _draw_drag_frames(self, revision):
        deadline = self._drag_last_paint + 1 / TARGET_FPS
        try:
            while revision == self._drag_revision and self._drag_dirty:
                await asyncio.sleep(max(0, deadline - time.perf_counter()))
                if revision != self._drag_revision or not self._drag_dirty:
                    return
                page = self._page()
                if page is None or self.mode_picker.value != '3D':
                    return
                started = time.perf_counter()
                self._drag_last_paint = started
                self._drag_dirty = False
                self._redraw(update=False)
                if revision != self._drag_revision or self._page() is None:
                    return
                self.canvas.update()
                deadline = started + 1 / TARGET_FPS
        finally:
            if revision == self._drag_revision:
                self._drag_pending = False
                # A native handler can deliver one more event as this task exits.
                if self._drag_dirty and self._page() is not None and self.mode_picker.value == '3D':
                    self._queue_drag_frame()

    def _cancel_drag(self):
        self._drag_revision += 1
        self._drag_pending = self._drag_dirty = False
        self._drag_position = None
        self._drag_active = False
        self._drag_last_paint = float('-inf')

    def _change_view_mode(self, e=None):
        self.reset_view.visible = self.mode_picker.value == '3D'
        self.canvas.content.mouse_cursor = ft.MouseCursor.GRAB if self.reset_view.visible else ft.MouseCursor.BASIC
        self._cancel_drag()
        self._redraw()

    def _reset_camera(self, e=None):
        self._cancel_drag()
        self.yaw, self.pitch = -.62, .45
        self._redraw()

    def seek(self, index):
        self.stop(update=False)
        self._boundary_stage = None
        self._boundary_component = None
        self.index = max(0, min(index, len(self.states) - 1))
        self._redraw()

    def _step(self, direction):
        # Accumulate rapid clicks as a destination, not competing animation tasks.
        cursor = self.index if self._step_target is None else self._step_target
        if direction > 0:
            end = next((step.end for step in self._steps if step.end > cursor), cursor)
        else:
            end = next((step.start for step in reversed(self._steps) if step.start < cursor), cursor)
        page = self._page()
        if page is None or self.mode_picker.value != '3D':
            self.seek(end)
            return
        if self._step_target is not None:
            self._step_target = end
            return
        self.stop(update=False, keep_drag=True)
        self._step_target = end
        self.playing = True
        self.play_button.icon = ft.Icons.PAUSE
        page.run_task(self._manual_steps, self._token)

    async def _manual_steps(self, token):
        while token == self._token and self.index != self._step_target:
            backwards = self.index > self._step_target
            self._boundary_stage = self._boundary_component = None
            if backwards:
                finish = next(s.start for s in reversed(self._steps) if s.start < self.index)
                # Rewind the very same arc, including explicitly directed half turns.
                moves = tuple((unsigned_half(m) if m.endswith("'") else m + "'")
                              if is_half_turn(m) else m
                              for m in inverse_moves(self.algorithm.moves[finish:self.index]))
                if self._preserve_stages:
                    self._boundary_stage = next((s for s in self.algorithm.stages if s.end == self.index), None)
            else:
                finish = next(s.end for s in self._steps if s.end > self.index)
                moves = self.algorithm.moves[self.index:finish]
            # For the first click the canvas and move track are already current.
            # Don't diff the entire scene before the first frame.
            if (self._caption_key and self._caption_key[1] == self.index
                    and self._caption_key[3:] == (self._boundary_stage, self._boundary_component)):
                if self.play_button.parent is not None:
                    self.play_button.update()
            else:
                self._redraw()
            await self._animate_turn(token, moves, float(self.speed.value) * .55)
            if token != self._token:
                return
            self.index = finish
            self._moving, self._fraction = None, 0
            self._boundary_stage = None
        if token == self._token:
            self.stop(keep_drag=True)

    def stop(self, update=True, *, keep_drag=False):
        if not keep_drag:
            self._cancel_drag()
        self._token += 1
        self._step_target = None
        self.playing = False
        self._moving, self._fraction = None, 0
        self.play_button.icon = ft.Icons.PLAY_ARROW
        if update:
            self._redraw()

    def will_unmount(self):
        self.stop(update=False)
        super().will_unmount()

    def _toggle(self, e=None):
        if self.playing:
            self.stop()
            return
        if self.index == len(self.states) - 1:
            self.index = 0
        self.play_to(len(self.states) - 1)

    def play_to(self, end):
        self.stop(update=False)
        self._boundary_stage = None
        self._boundary_component = None
        if self._page() is None:
            return
        self._redraw(update=False)
        self.playing = True
        self.play_button.icon = ft.Icons.PAUSE
        self._update()
        self._page().run_task(self._play, self._token, end)

    def play_stage(self, stage):
        self.seek(stage.start)
        self.play_to(stage.end)

    async def _play(self, token, end):
        if token != self._token: return
        self._boundary_stage = None
        self._boundary_component = None
        if self.component_mode:
            component = next((c[0] for c in self._components if c[0].start <= self.index < c[0].end), None)
            if component is not None: end = min(end, component.end)
        elif self._preserve_stages and self.pause_after_stage:
            stage = self._active_stage()
            if stage is not None: end = min(end, stage.end)
        while self.index < min(end, len(self.states) - 1) and token == self._token:
            finish = min(end, next(step.end for step in self._steps if step.start <= self.index < step.end))
            moves = self.algorithm.moves[self.index:finish]
            await self._animate_turn(token, moves, float(self.speed.value))
            if token != self._token:
                return
            self.index = finish
            self._moving, self._fraction = None, 0
            if self._preserve_stages and finish == end:
                self._boundary_stage = next((s for s in self.algorithm.stages if s.end == finish), None)
            if self.component_mode and finish == end:
                self._boundary_component = next((c for c in self._components if c[0].end == finish), None)
            if finish < end:
                self._redraw()
        if token == self._token:
            self.stop(keep_drag=True)

    async def _animate_turn(self, token, moves, duration):
        self._moving = moves[0] if len(moves) == 1 else moves
        frames = max(2, math.ceil(duration * TARGET_FPS)) if self.mode_picker.value == '3D' else 1
        started = time.perf_counter()
        frame = 1
        while frame <= frames:
            # Schedule against the move's start time so drawing/transport
            # work does not lengthen every frame and slow the whole alg.
            await asyncio.sleep(max(0, started + duration * frame / frames - time.perf_counter()))
            if token != self._token:
                return
            progress = min(1, max(frame / frames, (time.perf_counter() - started) / duration))
            self._fraction = progress * progress * (3 - 2 * progress)
            self._redraw()
            if progress >= 1:
                break
            # Skip missed deadlines on busy devices instead of queueing
            # stale frames; seeking and pausing remain cancellable.
            frame = max(frame + 1, math.floor((time.perf_counter() - started) / duration * frames) + 1)
