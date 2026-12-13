"""Two linked editable fields: commutator notation and final moves."""
from core.messages import message, error_message
from ui.language import present, tr
import asyncio

import flet as ft

from core.algorithms import Algorithm, execution_moves, unsigned_half, performance_algorithm, parse_algorithm, simplified_algorithm, simplify_moves
from core.commutator_finder import concise_notation, find_commutator, has_commutator_structure
from ui.commutator_editing import (CommutatorEditor, constrain_selection, contains_square_bracket, empty_commutator,
                                   index_to_utf16, utf16_to_index)


@ft.control
class AlgorithmConverter(ft.Column):
    on_result = None
    on_direction_edit = None

    def init(self):
        self.spacing = 8
        self._revision = 0
        self._source = ''
        self._linked_algorithm = None
        self._direction_base = self._direction_moves = None
        self._direction_notation = ''
        self._has_directions = False
        self.direction_only = False
        self._comm_snapshot = self._final_snapshot = ''
        self.algorithm = None
        self.pending = False
        self._needs_reverse = False
        self._caret_request = None
        self._caret_acknowledged = False
        self.incomplete = False
        self._brackets = CommutatorEditor()
        self.last_input = 'final'
        self.commutator = self._field(message('Commutator'), message('[A, B] or [setup: [A, B]]'),
            lambda e: self._input('commutator', self.commutator.value or ''))
        self.commutator.value = '[]'
        self.commutator.on_focus = self._commutator_focus
        self.commutator.on_selection_change = self._commutator_selection
        self.commutator.helper = message('Auto brackets · : opens a pair · keep typing after ,')
        self.commutator.helper_style = ft.TextStyle(size=11, color=ft.Colors.ON_SURFACE_VARIANT)
        self.commutator.helper_max_lines = 2
        self.final_alg = self._field(message('Final alg'), message("R U R' U' · wide/slice moves also work"),
            lambda e: self._input('final', self.final_alg.value or ''))
        self.final_alg.on_blur = self.final_alg.on_submit = self._finish_final
        self.status = ft.Text(tr('Paste in either field; the other updates automatically.'), size=11,
                              color=ft.Colors.ON_SURFACE_VARIANT)
        self.shorter = ft.TextButton(tr('Use shorter setup'), icon=ft.Icons.AUTO_FIX_HIGH,
            visible=False, height=34, on_click=self._shorten)
        self.controls = [self.commutator, self.shorter, self.final_alg, self.status]
        self._snapshots()

    def _field(self, label, hint, callback):
        return ft.TextField(label=present(label), hint_text=present(hint), multiline=True, min_lines=2, max_lines=5,
            text_size=14, border_radius=10, border_color=ft.Colors.OUTLINE_VARIANT, color=ft.Colors.ON_SURFACE,
            label_style=ft.TextStyle(size=12, color=ft.Colors.ON_SURFACE_VARIANT),
            hint_style=ft.TextStyle(size=11, color=ft.Colors.ON_SURFACE_VARIANT),
            autocorrect=False, enable_suggestions=False,
            on_change=callback, on_submit=lambda e: self.sync())

    def _page(self):
        try: return self.page
        except RuntimeError: return None

    @property
    def source(self):
        # Also handle programmatic edits, imports and tests before on_change.
        if (self.final_alg.value or '') != self._final_snapshot: return self.final_alg.value or ''
        if (self.commutator.value or '') != self._comm_snapshot:
            return '' if empty_commutator(self.commutator.value) else self.commutator.value or ''
        return self._source

    def _commutator_focus(self, e=None):
        if (self.commutator.value or '').strip() == '[]':
            self.commutator.selection = ft.TextSelection(1, 1)
            if self._page() is not None: self.commutator.update()

    def _commutator_selection(self, e):
        native = getattr(e, 'selection', None) or self.commutator.selection
        if native is None: return
        text = self.commutator.value or ''
        offsets = native.base_offset, native.extent_offset
        pending = self._caret_request
        if pending is not None:
            revision, expected, desired = pending
            if revision != self._revision:
                self._caret_request = None
            elif text != expected:
                return  # A queued text edit will consume the intended caret.
            elif offsets == desired:
                self._caret_acknowledged = True
                return
            elif not self._caret_acknowledged and offsets == (index_to_utf16(text, len(text)),) * 2:
                # The pinned client resets its controller to the end when it
                # applies formatted text. That listener also overwrites the
                # selection in the same patch. Its selection event acknowledges
                # the text update: now send the intended caret separately.
                self.commutator.selection = ft.TextSelection(*desired)
                self._caret_acknowledged = True
                if self._page() is not None: self.commutator.update()
                return
            elif all(0 <= p <= index_to_utf16(text, len(text)) for p in offsets):
                self._caret_request = None  # Respect a different deliberate selection.
        start, end = (utf16_to_index(text, offset) for offset in offsets)
        if start is None or end is None or offsets[0] > index_to_utf16(text, len(text)):
            return  # Selection-before-change may refer to the next text value.
        bounded = constrain_selection(text, (start, end))
        if bounded == (start, end) or text != self._brackets.text: return
        page = self._page()
        if page is not None:
            # Let a queued value/on_change event cancel a pure selection clamp.
            page.run_task(self._constrain_caret_later, self._revision, text, offsets)
        else:
            self.commutator.selection = ft.TextSelection(*(index_to_utf16(text, p) for p in bounded))

    async def _constrain_caret_later(self, revision, text, offsets):
        await asyncio.sleep(.02)
        native = self.commutator.selection
        if (revision != self._revision or text != self.commutator.value or native is None
                or (native.base_offset, native.extent_offset) != offsets): return
        points = tuple(utf16_to_index(text, p) for p in offsets)
        if None in points: return
        bounded = constrain_selection(text, points)
        if bounded != points:
            self.commutator.selection = ft.TextSelection(*(index_to_utf16(text, p) for p in bounded))
            if self._page() is not None: self.commutator.update()

    def _set_commutator(self, source):
        self._caret_request = None
        display = source or '[]'
        if source and not contains_square_bracket(source):
            display = CommutatorEditor().edit(source).text
        self.commutator.value = display
        self.commutator.selection = None
        self._brackets.reset(display)

    def _edit_commutator(self, source, pending_caret=None):
        native = self.commutator.selection
        selection = None
        if native is not None:
            start = utf16_to_index(source, native.base_offset)
            end = utf16_to_index(source, native.extent_offset)
            if start is not None and end is not None: selection = start, end
        resume_at = None
        if pending_caret is not None and pending_caret[1] == self._brackets.text:
            resume_at = utf16_to_index(self._brackets.text, pending_caret[2][1])
        result = self._brackets.edit(source, selection, resume_at=resume_at)
        self.commutator.value = result.text
        if result.selection is not None:
            start, end = result.selection
            self.commutator.selection = ft.TextSelection(
                index_to_utf16(result.text, start), index_to_utf16(result.text, end))
            if result.text != source:
                self._caret_acknowledged = False
                self._caret_request = (self._revision, result.text,
                    (index_to_utf16(result.text, start), index_to_utf16(result.text, end)))
        return '' if empty_commutator(result.text) else result.text

    def _shorten(self, e=None):
        self.sync(notify=False)
        if self.shorter.visible and self.algorithm:
            clean = simplified_algorithm(self.algorithm)
            self.load(Algorithm(self._suggestion, clean.moves, clean.stages, explicit_moves=True), notify=True)

    def _snapshots(self):
        self._comm_snapshot = self.commutator.value or ''
        self._final_snapshot = self.final_alg.value or ''
        self._suggestion = self._comm_snapshot
        if self.algorithm and ':' in self._comm_snapshot and not self.pending:
            self._suggestion = concise_notation(self._comm_snapshot)
        self.shorter.visible = self._suggestion != self._comm_snapshot
        self.shorter.tooltip = self._suggestion if self.shorter.visible else None

    def cancel_pending(self):
        self._revision += 1
        self.pending = False
        self._caret_request = None

    def _publish(self, notify=True):
        if notify and self.on_result is not None: self.on_result(self)
        if self._page() is not None: self.update()

    def load(self, source, *, notify=False, performance=None, track_directions=False):
        self.cancel_pending()
        self._needs_reverse = False
        self.incomplete = False
        supplied = source if isinstance(source, Algorithm) else None
        self._source = supplied.source if supplied else source or ''
        self._linked_algorithm = supplied
        self._direction_base = self._source if track_directions else None
        self._has_directions = bool(performance)
        self.direction_only = False
        self.algorithm = None
        self.commutator.error_text = self.final_alg.error_text = None
        self._set_commutator('')
        self.final_alg.value = ''
        if not self._source.strip():
            self.status.value = tr('Paste in either field; the other updates automatically.')
        else:
            try:
                self.algorithm = supplied or parse_algorithm(self._source)
                self.final_alg.value = simplified_algorithm(self.algorithm).expanded
                self.last_input = 'commutator' if contains_square_bracket(self._source) or has_commutator_structure(self._source) else 'final'
                if self.last_input == 'commutator':
                    self._set_commutator(self._source)
                    self._set_status(True)
                else:
                    result = find_commutator(self._source)
                    self._set_commutator(result.expression if result is not None else '')
                    self._set_status(result is not None)
            except ValueError as ex:
                self.final_alg.value = self._source
                self.final_alg.error_text = present(error_message(ex))
                self.status.value = tr('Edit the algorithm to preview it.')
        self._direction_notation = self.commutator.value or ''
        self._direction_moves = simplified_algorithm(self.algorithm).moves if track_directions and self.algorithm is not None else None
        if performance and self.algorithm is not None:
            base = self.algorithm
            self.algorithm = performance_algorithm(base, performance)
            self.final_alg.value = simplified_algorithm(self.algorithm).expanded
            self.direction_only = self.algorithm is not base or self.final_alg.value == performance
        self._snapshots()
        self._publish(notify)

    def _finish_final(self, e=None):
        if self.last_input != 'final': return
        self.sync(notify=False)
        if self.algorithm is None: return
        clean = execution_moves(self.algorithm.moves)
        if clean and len(clean) < len(simplify_moves(self.algorithm.moves)):
            # Show the wide spelling once editing ends. Preserve the exact pasted
            # source for commutator tracking and leave the caret alone while typing.
            self.final_alg.value = ' '.join(clean)
            self._snapshots()
        self._publish(notify=False)

    def _set_status(self, found):
        count = len(simplified_algorithm(self.algorithm).moves)
        self.status.value = present(message('{0} moves', count) + (message(' · fields linked') if found else message(' · no short commutator found; final alg is usable.')))

    def _input(self, direction, source, *, debounce=True, notify=True):
        pending_caret = self._caret_request
        self.cancel_pending()
        self._needs_reverse = False
        self.incomplete = False
        was_direction_edit = self.direction_only
        self.direction_only = False
        if direction == 'final' and self._direction_moves is not None and self.on_direction_edit:
            raw = tuple(source.split())
            usual = self._direction_moves
            if ((raw != usual or was_direction_edit or self._has_directions) and tuple(map(unsigned_half, raw)) == tuple(map(unsigned_half, usual))
                    and self.on_direction_edit(self._direction_base, raw)):
                self.direction_only = True
                self._has_directions = raw != usual
                self._source, self.last_input = self._direction_base, 'final'
                self.algorithm = performance_algorithm(self._linked_algorithm or self._source, ' '.join(raw))
                self.commutator.error_text = self.final_alg.error_text = None
                self.final_alg.value = source
                self._set_commutator(self._direction_notation)
                self.status.value = tr('Half-turn direction saved for this algorithm.')
                self._snapshots()
                self._publish(notify)
                return
        self.last_input, self.algorithm = direction, None
        self.commutator.error_text = self.final_alg.error_text = None
        target = self.commutator if direction == 'commutator' else self.final_alg
        output = self.final_alg if direction == 'commutator' else self.commutator
        if direction == 'commutator':
            source = self._edit_commutator(source, pending_caret)
            self.final_alg.value = ''
        else:
            target.value = source
            self._set_commutator('')
        self._source = source
        try:
            if not source.strip():
                self.incomplete = direction == 'commutator'
                self.status.value = tr('Paste in either field; the other updates automatically.')
            else:
                algorithm = parse_algorithm(source)
                if (direction == 'commutator' and self._linked_algorithm is not None
                        and algorithm.moves == parse_algorithm(self._linked_algorithm.source).moves):
                    # Keeping or reformatting the same commutator keeps its supplied execution.
                    algorithm = Algorithm(source, self._linked_algorithm.moves, self._linked_algorithm.stages, explicit_moves=True)
                if direction == 'commutator' and not contains_square_bracket(source) and not has_commutator_structure(source):
                    raise ValueError(message('Use [A, B] or [setup: [A, B]], or put plain moves in Final alg.'))
                self.algorithm = algorithm
                if direction == 'commutator':
                    output.value = simplified_algorithm(algorithm).expanded
                    self._set_status(True)
                elif (self._linked_algorithm is not None and
                      algorithm.moves == simplified_algorithm(self._linked_algorithm).moves):
                    # The normal spelling already has verified notation, even when
                    # a commutator finder would pick another valid representation.
                    self.algorithm = self._linked_algorithm
                    self._set_commutator(self._direction_notation)
                    self._set_status(bool(self._direction_notation))
                elif debounce and self._page() is not None:
                    self.pending = True
                    self._needs_reverse = True
                    self.status.value = tr('Finding commutator…')
                else:
                    result = find_commutator(source)
                    self._set_commutator(result.expression if result is not None else '')
                    self._set_status(result is not None)
        except ValueError as ex:
            self.incomplete = direction == 'commutator' and error_message(ex) in (
                message('Both parts of a commutator/setup must contain moves.'),
                message('Both parts of a setup must contain moves.'),
                message('Use [A, B] or [setup: algorithm].'), message('Close every algorithm group.'))
            target.error_text = present(None if self.incomplete else error_message(ex))
            self.status.value = (present(message('Finish both parts using , or : inside the brackets.') if self.incomplete else message('Finish the notation to preview it.')))
        self._snapshots()
        self._publish(notify)
        if self.pending:
            self._page().run_task(self._find_later, self._revision, source)

    async def _find_later(self, revision, source):
        await asyncio.sleep(.25)
        if revision != self._revision or source != self._source: return
        result = find_commutator(source)
        if revision != self._revision or source != self._source: return
        self.pending = False
        self._needs_reverse = False
        self._set_commutator(result.expression if result is not None else '')
        self._set_status(result is not None)
        self._snapshots()
        self._publish()

    def sync(self, *, notify=True):
        if (self.final_alg.value or '') != self._final_snapshot:
            self._input('final', self.final_alg.value or '', debounce=False, notify=notify)
        elif (self.commutator.value or '') != self._comm_snapshot:
            self._input('commutator', self.commutator.value or '', debounce=False, notify=notify)
        elif self.pending or self._needs_reverse:
            self._input(self.last_input, self._source, debounce=False, notify=notify)
        return self.algorithm
