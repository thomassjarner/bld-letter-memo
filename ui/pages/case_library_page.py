"""Method Library overview, UFR and UF cases, explorer and commutator lesson."""
from core.messages import Message, message, compose, join_text, error_message
from ui.language import present, tr
import random

import flet as ft

from core.algorithms import Algorithm, performance_algorithm, inverse_state, normalized_state, parse_algorithm, simplified_algorithm
from core.algorithm_analysis import analyze_algorithm
from core.corner_algorithms import (QUALITY_NOTICE, variant_source, builtin_algorithms, display_builtin_algorithms,
                                    catalog_metadata, case_source_url)
from core import three_style
from core.case_metrics import shortest_listed
from core.corner_cases import BASE_ALG, corner_cases, identify_case
from core.three_style import case_letters
from data.models import CornerCaseRecord
from ui.components.algorithm_cube import AlgorithmCube
from ui.components.algorithm_converter import AlgorithmConverter
from ui.components.corner_walkthrough import CornerWalkthrough
from ui.components.corner_trainer import CornerTrainer, EdgeTrainer
from ui.components.scheme_picker import scheme_picker, sync_picker
from ui.design import panel, section_title
from ui.feature_icons import feature_icon
from ui.routes import report_navigation
from ui.theme_colors import ThemeAwarePage, apply_palette, show_themed_dialog
from ui.training_progress import case_progress, meter, study_case


def field(**kwargs):
    return ft.TextField(border_color=ft.Colors.OUTLINE_VARIANT, border_radius=10, color=ft.Colors.ON_SURFACE,
        label_style=ft.TextStyle(size=11, color=ft.Colors.ON_SURFACE_VARIANT),
        hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), **kwargs)


def dropdown(**kwargs):
    # The Material dropdown paints a 48px field even when a smaller wrapper
    # is requested. Reserve the actual box so labels do not overlap.
    if 'height' in kwargs:
        kwargs['height'] = max(48, kwargs['height'])
    return ft.Dropdown(border_color=ft.Colors.OUTLINE_VARIANT, border_radius=10, color=ft.Colors.ON_SURFACE, text_size=12,
        content_padding=ft.Padding.symmetric(horizontal=10, vertical=6),
        label_style=ft.TextStyle(size=11, color=ft.Colors.ON_SURFACE_VARIANT), **kwargs)


@ft.control
class CaseLibraryPage(ThemeAwarePage, ft.Column):
    @property
    def state(self):
        return self.data

    def init(self):
        self.expand = True
        self.spacing = 8
        self.mode = 'overview'
        self.kind = 'corners'
        self._destinations = {}
        self._trainers = {}
        self._cases = None
        self.selected_case = None
        self.selected_algorithm = ''
        self.label_scheme = self.state.data.active_scheme
        self._viewport = (1400, 760)
        self.limit = 50
        self.hidden = False
        self.active = False
        self._loaded_key = None
        self._editor_key = None
        self._editor_base = None
        self._target_options_key = None
        self._identified = None
        self.browser_title = None
        self.mobile_browser = None
        self.browser_scroll = self.browser_panel = self.library_row = None
        self.mobile_case_scroll = self.mobile_sidebar = None
        self._case_rows = {}
        self.notes_open = False
        self._navigation_token = 0
        self.detail_scrolls = []
        self.viewer = AlgorithmCube()
        self.search = field(hint_text=message('Search letters or stickers'), height=36, text_size=12, dense=True,
                            on_change=lambda e: self._filter_changed())
        self.subset = dropdown(label=message('Subset · target layers'), value='all', height=38, dense=True,
            options=[],
            on_select=lambda e: self._filter_changed())
        self.first_target = dropdown(label=message('First target sticker'), value='all', height=38, dense=True,
            options=[ft.DropdownOption('all', tr('Any first target'))],
            on_select=lambda e: self._filter_changed())
        self.second_target = dropdown(label=message('Second target (optional)'), value='all', height=38, dense=True,
            options=[ft.DropdownOption('all', tr('Any second target'))],
            on_select=lambda e: self._filter_changed())
        self.status_filter = dropdown(label=message('Filter by status'), value='all', height=38, dense=True,
            options=[ft.DropdownOption('all', tr('Any status'))] +
                    [ft.DropdownOption(s, present(s.title())) for s in (message('new'), message('learning'), message('learned'))],
            on_select=lambda e: self._filter_changed())
        self.favorites = ft.Checkbox(label=tr('Favorites only'), value=False, visual_density=ft.VisualDensity.COMPACT,
            label_style=ft.TextStyle(size=12), on_change=lambda e: self._filter_changed())
        self.case_sort = dropdown(label=message('Sort cases'), tooltip=tr('Sort cases'), value='default', height=40, dense=True,
            options=[ft.DropdownOption('default', tr('Sticker order')), ft.DropdownOption('moves', tr('Fewest moves first'))],
            on_select=lambda e: self._filter_changed())
        self.setup_filter = dropdown(label=message('Setup moves'), tooltip=tr('Setup moves'), value='all', height=40, dense=True,
            options=[ft.DropdownOption('all', tr('Any setup length'))], on_select=lambda e: self._filter_changed())
        self.filter_more = ft.ExpansionTile(title=ft.Text(tr('More filters'), size=12, color=ft.Colors.ON_SURFACE_VARIANT),
            dense=True, min_tile_height=34, tile_padding=0, maintain_state=True,
            expanded_cross_axis_alignment=ft.CrossAxisAlignment.STRETCH,
            controls_padding=ft.Padding.only(top=6, bottom=4),
            controls=[ft.Column([self.case_sort, self.setup_filter,
                      ft.Text(tr('Based on the shortest listed alg.'),
                              tooltip=tr('Uses the shortest listed algorithm for each case. Ties follow library order.'),
                              size=11, color=ft.Colors.ON_SURFACE_VARIANT),
                      self.status_filter, ft.Row([self.favorites], tight=True)],
                      horizontal_alignment=ft.CrossAxisAlignment.STRETCH, spacing=7, tight=True)],
            on_change=self._filter_expanded)
        self.case_list = ft.ListView(height=320, spacing=2, scroll=ft.ScrollMode.ALWAYS)
        self.list_meta = ft.Text('', size=11, height=16, color=ft.Colors.ON_SURFACE_VARIANT)
        self.list_meta.expand = True
        self.list_meta.max_lines = 1
        self.list_meta.overflow = ft.TextOverflow.ELLIPSIS
        self.clear_filters = ft.TextButton(tr('Clear filters'), tooltip=tr('Clear all case filters'), height=28,
            on_click=self._clear_filters, style=ft.ButtonStyle(padding=ft.Padding.symmetric(horizontal=5)))
        self.list_summary = ft.Row([self.list_meta, self.clear_filters], height=28, spacing=3)
        self.more_button = ft.TextButton(tr('More cases'), height=32, on_click=self._more)
        self.scheme_picker = scheme_picker(self.state, self._choose_scheme)
        self.error = ft.Text('', color=ft.Colors.ERROR, size=12)
        self.notice = ft.Text('', color=ft.Colors.PRIMARY, size=12)
        self.case_converter = AlgorithmConverter()
        self.playground_converter = AlgorithmConverter()
        self.case_converter.on_result = self._case_input_changed
        self.case_converter.on_direction_edit = self._save_directions
        self.case_converter.final_alg.tooltip = tr("Add a prime to a half turn (R2') to reverse its animation for this algorithm.")
        self.playground_converter.on_result = self._playground_input_changed
        self.algorithm_field = self.case_converter.final_alg
        self.explorer_field = self.playground_converter.final_alg
        self.name_field = field(label=message('Algorithm name (optional)'), value=tr('My alg'), height=38, dense=True,
                                on_change=self._name_edited)
        self.restore_draft = ft.TextButton(tr('Restore'), height=28, on_click=self._restore_selected,
            tooltip=tr('Discard this edit and restore the selected alternative.'),
            style=ft.ButtonStyle(padding=ft.Padding.symmetric(horizontal=6)))
        self.draft_actions = ft.Row([ft.Text(tr('Unsaved edit'), size=11, color=ft.Colors.ON_SURFACE_VARIANT),
                                     self.restore_draft], visible=False, tight=True, spacing=4)
        self.selected_playground = None
        self._loaded_playground_record = None
        self._playground_analysis_source = None
        self._analysis = None
        self.walkthrough = None
        self._walkthrough_return = False
        self.trainer = None
        self._trainer_return = False
        self.playground_saved = dropdown(label=message('Saved playground algorithms'), value='', height=38, dense=True,
            options=[ft.DropdownOption('', tr('Unsaved playground'))], on_select=self._choose_playground)
        self.playground_name = field(label=message('Name'), value='', height=38, dense=True)
        self.playground_notes = field(label=message('Notes'), value='', multiline=True, min_lines=2, max_lines=4)
        self.playground_save = ft.FilledButton(tr('Save algorithm'), disabled=True, on_click=self._save_playground)
        self.playground_copy = ft.TextButton(tr('Save as new'), disabled=True,
            on_click=lambda e: self._save_playground(e, as_new=True))
        self.playground_delete = ft.IconButton(ft.Icons.DELETE_OUTLINE, tooltip=tr('Delete saved playground algorithm'),
            disabled=True, on_click=self._delete_playground)
        self.open_case_button = ft.TextButton(tr('Edit this alg for the case'), disabled=True, on_click=self._open_identified)
        self.view_case_button = ft.TextButton(tr('Open case in library'), icon=ft.Icons.ARROW_FORWARD,
                                             disabled=True, on_click=self._open_matching_case)
        self.matched_case = panel(ft.Column(spacing=6, tight=True), padding=12, visible=False)
        self.effect_area = ft.Column(spacing=6, tight=True)
        self.explorer_effect = ft.Text('', size=12, color=ft.Colors.ON_SURFACE_VARIANT)
        self.body = ft.Column()
        self.detail_controls = []
        self._make_header()
        self.refresh(update=False)

    @property
    def cases(self):
        # Opening Home or the overview need not generate the algorithm catalog.
        if self._cases is None:
            self._cases = three_style.cases(self.kind)
            if self.selected_case not in self._cases:
                self.selected_case = 'UB:UL' if self.kind == 'edges' else next(iter(self._cases))
                self.selected_algorithm = self.record(self.selected_case).preferred_algorithm
        return self._cases

    def _make_header(self):
        self.title = ft.Text(tr('3-style algorithms'), size=24, weight=ft.FontWeight.W_600,
                             max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, color=ft.Colors.ON_SURFACE)
        self.header_top = ft.Container()
        self.section_buttons = {
            key: ft.TextButton(present(label), height=36, on_click=lambda e, m=key: self._set_mode(m))
            for key, label in (('overview', message('Overview')), ('library', message('Case library')),
                               ('trainer', message('Trainer')), ('explorer', message('Playground')),
                               ('walkthrough', message('Scramble walkthrough')), ('lesson', message('Commutator Lesson')))
        }
        self.section_nav = ft.Row(list(self.section_buttons.values()), spacing=2, height=36,
                                  scroll=ft.ScrollMode.AUTO)
        self.section_menu = dropdown(label=message('Workspace'), value=self.mode, height=38, dense=True,
            options=[ft.DropdownOption(key, present(button.content)) for key, button in self.section_buttons.items()],
            on_select=lambda e: self._set_mode(e.control.value))
        self.piece_picker = ft.SegmentedButton(
            segments=[ft.Segment(value='corners', label=tr('Corners')), ft.Segment(value='edges', label=tr('Edges'))],
            selected=[self.kind], show_selected_icon=False, height=36,
            style=ft.ButtonStyle(padding=ft.Padding.symmetric(horizontal=8), text_style=ft.TextStyle(size=12)),
            on_change=lambda e: self._set_mode(self.mode, e.control.selected[0]))
        self.header = ft.Column(spacing=4)
        self.controls = [self.header, self.body]

    def _render_overview(self):
        # Leave both catalogs on disk until someone actually opens a case or trainer.
        def group(kind, title, subtitle, browse, recall, icon):
            counts = case_progress(self.state.data.corner_case_library, kind)
            metadata = [ft.Text(tr('{0} / {1} learned', counts.done, counts.total), size=14,
                                weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE)]
            if counts.learning:
                metadata.append(ft.Text(tr('{0} learning', counts.learning), size=13, color=ft.Colors.TERTIARY))
            if counts.favorites:
                metadata.append(ft.Text(tr('{0} favorites', counts.favorites), size=12, color=ft.Colors.ON_SURFACE_VARIANT))
            return panel(ft.Column([
                ft.Row([feature_icon(icon, size=32), ft.Column([
                    ft.Text(present(title), size=19, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE),
                    ft.Text(present(subtitle), size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                ], spacing=2, tight=True, expand=True)], spacing=10),
                ft.Row(metadata, wrap=True, spacing=12, run_spacing=2),
                meter(counts),
                ft.Row([
                    ft.TextButton(present(browse), icon=ft.Icons.GRID_VIEW,
                        style=ft.ButtonStyle(bgcolor=ft.Colors.PRIMARY_CONTAINER, color=ft.Colors.ON_PRIMARY_CONTAINER),
                        on_click=lambda e: self._set_mode('library', kind)),
                    ft.TextButton(present(recall), icon=ft.Icons.PSYCHOLOGY_OUTLINED,
                        on_click=lambda e: self._set_mode('trainer', kind)),
                ], wrap=True, spacing=6, run_spacing=4),
            ], spacing=12, tight=True), padding=16, col={'xs': 12, 'md': 6}, key='method_group_' + kind)

        self.overview_controls = [
            ft.Text(tr('Choose a workspace.'), size=18, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE),
            ft.ResponsiveRow([
                group('corners', message('3-style corner cases'), message('UFR buffer · upper and lower layers'),
                      message('Open corner cases'), message('Open corner trainer'), 'cases'),
                group('edges', message('3-style edge cases'), message('UF buffer · upper, middle and lower layers'),
                      message('Open edge cases'), message('Open edge trainer'), 'edge_cases'),
            ], spacing=12, run_spacing=10),
            ft.Text(tr('Explore and learn'), size=16, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE),
        ]
        tools = [
            ('explorer', 'playground', message('Algorithm Playground'), message('Inspect corner and edge cycles in any algorithm.'), message('Open Playground')),
            ('walkthrough', 'walkthrough', message('Scramble walkthrough'), message('Follow your corner and edge algorithms on the interactive cube.'), message('Open walkthrough')),
            ('lesson', 'lesson', message('Commutator Lesson'), message('Play a commutator one part at a time.'), message('Open lesson')),
        ]
        self.overview_controls.append(ft.ResponsiveRow([
            panel(ft.Column([
                ft.Row([feature_icon(icon, size=20), ft.Text(present(title), size=14, weight=ft.FontWeight.W_600,
                    expand=True, color=ft.Colors.ON_SURFACE)], spacing=8),
                ft.Text(present(detail), size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                ft.TextButton(present(action), on_click=lambda e, m=mode: self._set_mode(m)),
            ], spacing=6, tight=True), padding=12, col={'xs': 12, 'sm': 6, 'lg': 4})
            for mode, icon, title, detail, action in tools], spacing=10, run_spacing=8))
        self.simultaneous_moves_switch = ft.Switch(
            label=tr('Simultaneous moves'), value=self.state.data.simultaneous_moves,
            label_text_style=ft.TextStyle(size=13),
            on_change=self._change_playback_grouping,
        )
        playback = panel(ft.Column([
                section_title(message('Algorithm playback'), ft.Icons.SLOW_MOTION_VIDEO),
                self.simultaneous_moves_switch,
                ft.Text(tr("Play consecutive opposite-face turns together, shown as (U D'). Applies to U/D, R/L and F/B, including primes and doubles. Saved algorithms and move counts stay the same."),
                        size=12, color=ft.Colors.ON_SURFACE_VARIANT),
            ], spacing=8, tight=True))
        self.overview_controls.append(playback)
        self.overview_controls.append(ft.Text(present(QUALITY_NOTICE), size=11, color=ft.Colors.ON_SURFACE_VARIANT))
        self._layout()

    def _change_playback_grouping(self, e):
        self.state.set_simultaneous_moves(e.control.value)
        self.viewer.set_simultaneous_moves(e.control.value)

    def _page(self):
        try: return self.page
        except RuntimeError: return None

    def _update(self):
        if self.mode == 'library': self._sync_draft_badge()
        self.error.visible = bool(self.error.value)
        self.notice.visible = bool(self.notice.value)
        self.viewer.dark_mode = self.state.data.dark_mode
        apply_palette(self, self.state.data.dark_mode, self.state.data.light_theme)
        if self._page() is not None:
            self.update()

    @property
    def scheme(self):
        return self.state.data.schemes.get(self.label_scheme)

    def record(self, key=None):
        existing = self.state.data.corner_case_library.get(key or self.selected_case)
        return existing if existing is not None else CornerCaseRecord()

    def _label(self, case):
        letters = case_letters(case, self.scheme)
        return self.state.get_pair_display(letters) if '?' not in letters else compose('{0} / {1}', case.first, case.second)

    def filtered_cases(self):
        search = (self.search.value or '').strip().casefold()
        matches = []
        records = self.state.data.corner_case_library
        for case in self.cases.values():
            if self.subset.value != 'all' and case.subset != self.subset.value: continue
            if self.first_target.value != 'all' and case.first != self.first_target.value: continue
            if self.second_target.value != 'all' and case.second != self.second_target.value: continue
            if self.status_filter.value != 'all' or self.favorites.value:
                record = records.get(case.id)
                if self.favorites.value and not (record and record.favorite): continue
                if self.status_filter.value not in ('all', record.status if record else message('new')): continue
            if search:
                letters = case_letters(case, self.scheme)
                display = self.state.get_pair_display(letters) if '?' not in letters else compose('{0} / {1}', case.first, case.second)
                if search not in compose('{0} {1} {2} {3} {4}', case.id, case.first, case.second, display, letters).casefold(): continue
            if self.setup_filter.value != 'all':
                setup = shortest_listed(case.id, records.get(case.id)).setup
                if self.setup_filter.value != ('unknown' if setup is None else str(setup)): continue
            matches.append(case)
        if self.case_sort.value == 'moves':
            matches.sort(key=lambda c: shortest_listed(c.id, records.get(c.id)).moves)
        return matches

    def _metric_browser(self):
        return self.case_sort.value == 'moves' or self.setup_filter.value != 'all'

    def _browse_case(self, key, *, edit=False):
        choice = shortest_listed(key, self.state.data.corner_case_library.get(key)) if self._metric_browser() else None
        self.select_case(key, edit=edit, algorithm_id=choice.algorithm_id if choice else None)

    def _setup_options(self):
        lengths = {shortest_listed(k, self.state.data.corner_case_library.get(k)).setup for k in self.cases}
        keys = ('all', *(str(n) for n in sorted(n for n in lengths if n is not None)),
                *(('unknown',) if None in lengths else ()))
        if tuple(o.key for o in self.setup_filter.options) != keys:
            self.setup_filter.options = [ft.DropdownOption(k, tr('Any setup length') if k == 'all' else
                tr('Setup unknown') if k == 'unknown' else tr('No setup') if k == '0' else k) for k in keys]

    def _update_target_options(self):
        family = three_style.family(self.kind)
        self.subset.tooltip = tr('U = upper layer · E = middle layer · D = lower layer') if self.kind == 'edges' else None
        targets = family.TARGETS
        stickers = getattr(self.scheme, self.kind).stickers if self.scheme else {}
        letters = tuple(stickers.get(s, '') for s in targets)
        if letters == self._target_options_key: return
        self._target_options_key = letters
        from collections import Counter
        counts = Counter(c.subset for c in self.cases.values())
        self.subset.options = [ft.DropdownOption('all', tr('All cases · {0}', len(self.cases)))] + [
            ft.DropdownOption(name, tr('{0} · {1} cases', name, counts[name])) for name in family.SUBSETS]
        for picker, title in ((self.first_target, message('Any first target')), (self.second_target, message('Any second target'))):
            picker.options = [ft.DropdownOption('all', present(title))] + [
                ft.DropdownOption(s, present(compose('{0} · {1}', letter, s) if letter and letter != 'BUFFER' else s))
                for s, letter in zip(targets, letters)]

    def _reset_filter_values(self):
        self.search.value = ''
        self.subset.value = self.first_target.value = self.second_target.value = self.status_filter.value = 'all'
        self.favorites.value = False
        self.case_sort.value, self.setup_filter.value = 'default', 'all'

    def _clear_filters(self, e=None):
        self._reset_filter_values()
        self._filter_changed()

    def _filter_changed(self):
        self.limit = 50
        self._render_list()
        self._update()

    def _filter_expanded(self, e):
        self.filter_more.expanded = e.data is True or str(e.data).lower() == 'true'
        if self.filter_more.expanded:
            self._setup_options()
        self._layout()
        self._update()

    def _more(self, e=None):
        self.limit += 50
        self._render_list()
        self._update()

    def _render_list(self):
        self._update_target_options()
        if self.filter_more.expanded:
            self._setup_options()
        matches = self.filtered_cases()
        self.match_count = len(matches)
        self.counts = case_progress(self.state.data.corner_case_library, self.kind)
        learned = self.counts.done
        self.clear_filters.visible = bool(self._metric_browser() or self.search.value or self.favorites.value or any(
            f.value != 'all' for f in (self.subset, self.first_target, self.second_target, self.status_filter)))
        self.list_meta.tooltip = tr('{0} matching · {1} / {2} learned', len(matches), learned, len(self.cases))
        self.list_meta.value = present(message('{0} matching', len(matches)) if self.clear_filters.visible else self.list_meta.tooltip)
        if self.browser_title is not None:
            self.browser_title.value = tr('Browse cases · {0} matching', self.match_count)
        rows = []
        for case in matches[:self.limit]:
            record = self.record(case.id)
            if case.id not in self._case_rows:
                label = ft.Text(size=13, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE)
                meta = ft.Text(size=10, color=ft.Colors.ON_SURFACE_VARIANT)
                icon = ft.Icon(ft.Icons.CHEVRON_RIGHT, size=16, color=ft.Colors.PRIMARY)
                row = ft.Container(ft.TextButton(content=ft.Row([
                    ft.Column([label, meta], spacing=1, expand=True), icon,
                ], spacing=4), style=ft.ButtonStyle(padding=ft.Padding.symmetric(horizontal=8, vertical=4)),
                    on_click=lambda e, key=case.id: self._browse_case(key)), height=40,
                    key=f'case-row-{case.id}', border_radius=6)
                self._case_rows[case.id] = row, label, meta, icon
            row, label, meta, icon = self._case_rows[case.id]
            label.value = present(self._label(case))
            meta.value = present(compose('{0} → {1} · {2}', case.first, case.second, message(record.status)))
            if self._metric_browser():
                metric = shortest_listed(case.id, record)
                setup = message('Setup unknown') if metric.setup is None else message('No setup') if not metric.setup else message('Setup: {0}', metric.setup)
                meta.value = tr('{0} → {1} · {2} moves · {3}', case.first, case.second, metric.moves, setup)
            icon.icon = ft.Icons.STAR if record.favorite else ft.Icons.CHECK_CIRCLE if record.status == 'learned' else ft.Icons.CHEVRON_RIGHT
            row.bgcolor = ft.Colors.PRIMARY_CONTAINER if case.id == self.selected_case else ft.Colors.TRANSPARENT
            rows.append(row)
        self.case_list.controls = rows or [ft.Text(tr('No cases match these filters.'), color=ft.Colors.ON_SURFACE_VARIANT)]
        self.more_button.visible = len(matches) > self.limit

    def _before_case_change(self, proceed):
        self._sync_draft_badge()
        page = self._page()
        if not self.draft_actions.visible or page is None:
            proceed()
            return

        def discard(e):
            page.pop_dialog()
            proceed()

        dialog = ft.AlertDialog(title=ft.Text(tr('Discard unsaved edit?')),
            content=ft.Text(tr('Opening another case will discard your algorithm draft.')),
            actions=[ft.TextButton(tr('Cancel'), on_click=lambda e: page.pop_dialog()),
                     ft.FilledButton(tr('Discard and continue'), on_click=discard)])
        show_themed_dialog(page, dialog, self.state.data.dark_mode, self.state.data.light_theme)

    def continue_study(self, kind, show):
        def open_case():
            self._set_mode('library', kind, case_id=study_case(self.state.data.corner_case_library, kind))
            show()
        self._before_case_change(open_case)

    def _go_inverse(self, e):
        case = self.cases[self.selected_case]
        inverse = three_style.family(self.kind).case_id(case.second, case.first)
        # Keep the user's browsing filters even when the reverse isn't in the list.
        self._before_case_change(lambda: self.select_case(inverse))

    def select_case(self, key, *, edit=False, algorithm_id=None):
        self.viewer.stop(update=False)
        self.selected_case = key
        self.selected_algorithm = self.record().preferred_algorithm if algorithm_id is None else algorithm_id
        self.hidden = False
        self.notes_open = False
        self.case_converter.cancel_pending()
        self._navigation_token += 1
        if edit and self.mobile_browser is not None:
            self.mobile_browser.expanded = False
        self.error.value = self.notice.value = ''
        self._render_library()
        if self.viewer.index:  # A different source already starts at zero.
            self.viewer.seek(0)
        self._update()
        if self._page() is not None:
            self._page().run_task(self._reveal_case_editor if edit else self._reset_case_scroll, self._navigation_token)
        report_navigation(self)

    async def _reset_case_scroll(self, token):
        if self._viewport[0] < 980:
            return
        for scroll in self.detail_scrolls:
            if token != self._navigation_token:
                return
            try:
                if scroll.page is not None:
                    await scroll.scroll_to(offset=0, duration=0)
            except RuntimeError:
                return  # navigation can detach the old pane before it scrolls

    async def _reveal_case_editor(self, token):
        if token != self._navigation_token or not self.detail_scrolls:
            return
        try:
            scroll = self.detail_scrolls[-1]
            if scroll.page is not None:
                await scroll.scroll_to(scroll_key=self.algorithm_editor.key, duration=0)
                if token == self._navigation_token:
                    await self.algorithm_field.focus()
        except RuntimeError:
            return

    def _remember_tile(self, name, e):
        setattr(self, name, e.data is True or str(e.data).lower() == 'true')

    def _selected_variant(self):
        case, record = self.cases[self.selected_case], self.record()
        algorithm = next((a for a in record.algorithms if a.id == self.selected_algorithm), None)
        if algorithm is None:
            builtins = builtin_algorithms(case.id)
            algorithm = next((a for a in builtins if a.id == self.selected_algorithm), builtins[0])
        return algorithm

    def _variant(self):
        algorithm = self._selected_variant()
        return algorithm.name, algorithm.alg

    def _save_directions(self, source, moves):
        if self.mode != 'library' or source != self._variant()[1]: return False
        variant = self._selected_variant()
        return self.state.set_execution_directions(self.selected_case, variant.id, variant_source(variant), moves)

    def _load_viewer(self, source, initial, targets=(), identity=None):
        algorithm = source if isinstance(source, Algorithm) else parse_algorithm(source)
        key = (algorithm.source, identity, algorithm.moves)
        self.viewer.scheme = self.scheme
        self.viewer.dark_mode = self.state.data.dark_mode
        self.viewer.play_button.disabled = False
        if key != self._loaded_key:
            buffer = three_style.for_case(':'.join(targets)).BUFFER if targets else 'UFR'
            self.viewer.load(algorithm, initial=initial, scheme=self.scheme, targets=targets, buffer=buffer)
            self._loaded_key = key
        else:
            self.viewer._redraw(update=False)

    def _render_library(self):
        self._render_list()
        case, record = self.cases[self.selected_case], self.record()
        builtins = builtin_algorithms(case.id)
        personal = next((a for a in record.algorithms if a.id == self.selected_algorithm), None)
        if personal is None and not any(a.id == self.selected_algorithm for a in builtins):
            self.selected_algorithm = ''
        selected = self._selected_variant()
        name, source = selected.name, selected.alg
        linked = variant_source(selected)
        directions = record.executions.get(self.selected_algorithm or builtins[0].id)
        editor_key = (case.id, self.selected_algorithm, source, getattr(selected, 'final_moves', ''))
        changed_variant = editor_key != self._editor_key
        if not changed_variant:
            self.case_converter.sync(notify=False)
        try:
            preview = (self.case_converter.algorithm if not changed_variant and self.case_converter.algorithm is not None
                       else performance_algorithm(linked, directions))
            if self._loaded_key != (preview.source, case.id, preview.moves):
                if three_style.for_case(case.id).identify_case(preview) != case.id:
                    raise ValueError(message('Saved algorithm solves another case. Edit it before using it.'))
                self._load_viewer(preview, inverse_state(normalized_state(parse_algorithm(case.starter))),
                                  (case.first, case.second), case.id)
        except ValueError as ex:
            self.error.value = present(error_message(ex) + message(' Showing the most-popular BLDDB algorithm.'))
            self._load_viewer(builtins[0].execution, inverse_state(normalized_state(parse_algorithm(case.starter))),
                              (case.first, case.second), case.id)
        self._editor_base = source, name if personal else tr('My alg')
        if changed_variant:
            self.case_converter.load(linked, performance=directions, track_directions=True)
            self.name_field.value = self._editor_base[1]
            self._editor_key = editor_key
        elif not personal and isinstance(self.name_field.value, Message):
            # Only the untouched suggestion follows the language. Typed names
            # arrive from the text field as plain strings (including "My alg").
            self.name_field.value = self._editor_base[1]
        self.viewer.scheme = self.scheme
        self.viewer.dark_mode = self.state.data.dark_mode
        self.case_converter.visible = not self.hidden
        self.algorithm_field.visible = self.case_converter.commutator.visible = not self.hidden
        self.viewer.set_sequence_visible(not self.hidden)
        self._sync_draft_badge()
        recommended = builtins[0]
        options = [ft.DropdownOption('', present(recommended.name + message(' · most popular') + (message(' · preferred') if not record.preferred_algorithm else '')))]
        options += [ft.DropdownOption(a.id, present(a.name + (message(' · preferred') if a.id == record.preferred_algorithm else '')))
                    for a in display_builtin_algorithms(case.id, (self.selected_algorithm, record.preferred_algorithm))]
        options += [ft.DropdownOption(a.id, present(a.name + (message(' · preferred') if a.id == record.preferred_algorithm else ''))) for a in record.algorithms]
        valid_ids = {o.key for o in options}
        self.selected_algorithm = self.selected_algorithm if self.selected_algorithm in valid_ids else ''
        self.variant_picker = dropdown(label=message('Algorithm alternative'), value=self.selected_algorithm,
                                      options=options, on_select=self._choose_variant, height=38, dense=True,
                                      tooltip=name)
        self.notes_field = field(label=message('Case notes · saves on leaving this field'), value=record.notes,
            multiline=True, min_lines=2, max_lines=4,
            on_blur=lambda e, key=case.id: self._save_notes(key, e.control.value or ''))
        self.status_choices = {
            status: ft.Checkbox(label=tr(status.title()), value=record.status == status,
                visual_density=ft.VisualDensity.COMPACT, label_style=ft.TextStyle(size=12),
                on_change=lambda e, key=case.id, s=status: self._choose_learning_status(key, s, e))
            for status in (message('new'), message('learning'), message('learned'))
        }
        self.learning_status = ft.Column([
            ft.Text(tr('Learning status'), size=14, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE),
            ft.Row(list(self.status_choices.values()), spacing=8, run_spacing=0, wrap=True),
        ], spacing=0, tight=True)
        missing = '?' in case_letters(case, self.scheme)
        selected_builtin = next((a for a in builtins if a.id == self.selected_algorithm), recommended)
        provenance = message('Your saved algorithm') if personal else (
            message('BLDDB · {0} source sheets', selected_builtin.source_count)
            + (message(' · spelling {0}/{1}', selected_builtin.variant, selected_builtin.variant_count) if selected_builtin.variant_count > 1 else '')
            + compose(' · {0}', catalog_metadata(self.kind)['snapshot_date']))
        source_tooltip = provenance if personal else provenance + '\n' + join_text(', ', selected_builtin.sources)
        def small_icon(icon, tooltip, callback, disabled=False):
            return ft.IconButton(icon, tooltip=present(tooltip), on_click=callback,
                icon_size=18, width=32, height=32, padding=4, disabled=disabled)
        back = small_icon(ft.Icons.ARROW_BACK,
            (message('Return to edge trainer') if self.kind == 'edges' else message('Return to corner trainer')) if self._trainer_return else message('Return to scramble walkthrough'),
            lambda e: self._set_mode('trainer' if self._trainer_return else 'walkthrough'))
        back.visible = self._walkthrough_return or self._trainer_return
        status_icons = {'new': ft.Icons.RADIO_BUTTON_UNCHECKED, 'learning': ft.Icons.TIMELAPSE,
                        'learned': ft.Icons.CHECK_CIRCLE}
        status_color = ft.Colors.TERTIARY if record.status == 'learning' else ft.Colors.PRIMARY
        self.status_label = ft.Text(tr(record.status.title()), size=13, color=status_color,
                                    weight=ft.FontWeight.W_600)
        self.status_menu = ft.PopupMenuButton(
            content=ft.Container(ft.Row([ft.Icon(status_icons[record.status], size=18, color=status_color),
                self.status_label, ft.Icon(ft.Icons.KEYBOARD_ARROW_DOWN, size=16, color=status_color)],
                spacing=4, tight=True), height=36, padding=ft.Padding.symmetric(horizontal=5)),
            tooltip=tr('Learning status'), padding=0, border_radius=8, menu_position=ft.PopupMenuPosition.UNDER,
            items=[ft.PopupMenuItem(content=tr(status.title()), icon=icon, height=44,
                       on_click=lambda e, key=case.id, s=status: self._set_record(key, status=s))
                   for status, icon in status_icons.items()])
        self.inverse_button = ft.TextButton(tr('Go to inverse case'), icon=ft.Icons.SWAP_HORIZ,
            height=36, key='case_inverse', tooltip=tr('Open {0} → {1}', case.second, case.first),
            style=ft.ButtonStyle(bgcolor=ft.Colors.PRIMARY_CONTAINER, color=ft.Colors.ON_PRIMARY_CONTAINER,
                                 padding=ft.Padding.symmetric(horizontal=9), text_style=ft.TextStyle(size=13)),
            on_click=self._go_inverse)
        counts = self.counts
        self.learned_text = ft.Text(tr('{0} / {1} learned', counts.done, counts.total),
                                    size=12, color=ft.Colors.ON_SURFACE, weight=ft.FontWeight.W_600)
        self.case_progress = ft.Column([self.learned_text, meter(counts)], spacing=4, tight=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            tooltip=tr('{0} / {1} learned · {2} learning', counts.done, counts.total, counts.learning))
        self.case_toolbar = ft.Column(spacing=2)
        self.case_heading = ft.Row([
            back,
            ft.Column([
                ft.Text(present(self._label(case)), size=20, weight=ft.FontWeight.W_600, max_lines=1,
                        overflow=ft.TextOverflow.ELLIPSIS, color=ft.Colors.ON_SURFACE),
                ft.Text(present(f'{three_style.family(self.kind).BUFFER} · {case.first} → {case.second} · {case.subset}'), size=11,
                        max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, color=ft.Colors.ON_SURFACE_VARIANT),
            ], spacing=0, expand=True,
                tooltip=present(message('Unassigned target letters use sticker IDs.') if missing else None)),
            self.status_menu,
            small_icon(ft.Icons.STAR if record.favorite else ft.Icons.STAR_BORDER, message('Favorite case'),
                lambda e, key=case.id: self._set_record(key, favorite=not self.record(key).favorite)),
            small_icon(ft.Icons.SHUFFLE, message('Random matching case'), self._random_case),
            small_icon(ft.Icons.VISIBILITY if self.hidden else ft.Icons.VISIBILITY_OFF,
                       message('Reveal algorithm') if self.hidden else message('Hide algorithm'), self._hide),
        ], spacing=2, height=42)
        self.algorithm_editor = ft.Column(
            key=ft.ScrollKey('case-algorithm-editor'),
            visible=not self.hidden, spacing=8, tight=True,
            controls=[
                ft.Row([ft.Icon(ft.Icons.EDIT_OUTLINED, size=17, color=ft.Colors.PRIMARY),
                        ft.Text(tr('Edit / replace alg'), size=13, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE),
                        self.draft_actions], wrap=True, run_spacing=2, spacing=6),
                self.case_converter, self.name_field,
                ft.Row([ft.FilledButton(present(message('Save changes & use') if personal else message('Save & use my alg')),
                                       on_click=lambda e, update=bool(personal): self._save_algorithm(update)),
                        ft.TextButton(tr('Preview alg'), on_click=lambda e: self._preview_editor())], wrap=True, spacing=4),
                ft.Row([ft.TextButton(tr('Open in Playground'), on_click=self._open_playground_draft),
                        ft.TextButton(tr('Save as another alternative'), on_click=lambda e: self._save_algorithm(False)),
                        small_icon(ft.Icons.DELETE_OUTLINE, message('Delete selected personal alternative'), self._delete_algorithm,
                                   disabled=not bool(personal))],
                       wrap=True, spacing=4),
            ])
        self.notes_tile = ft.ExpansionTile(title=ft.Text(tr('Case notes'), size=13, color=ft.Colors.ON_SURFACE),
            expanded=self.notes_open, maintain_state=True, dense=True, min_tile_height=38, tile_padding=0,
            controls_padding=ft.Padding.only(top=6, bottom=8),
            expanded_cross_axis_alignment=ft.CrossAxisAlignment.START,
            on_change=lambda e: self._remember_tile('notes_open', e), controls=[self.notes_field])
        self.case_details = panel(ft.Column([
            self.learning_status, self.notes_tile,
        ], spacing=8, tight=True), padding=12)
        self.tool_controls = [
            self.variant_picker,
            ft.Row([
                ft.Text(present(provenance), size=11, color=ft.Colors.PRIMARY, max_lines=2,
                        overflow=ft.TextOverflow.ELLIPSIS, tooltip=present(source_tooltip), expand=True),
                ft.TextButton('BLDDB', icon=ft.Icons.OPEN_IN_NEW, url=case_source_url(case.id),
                              height=32, tooltip=tr('View this case and its source sheets on BLDDB')),
            ], spacing=4),
            ft.TextButton(tr('Use selected alg'), on_click=lambda e: self._set_record(case.id, preferred=self.selected_algorithm)),
            self.algorithm_editor,
            ft.Text(present(QUALITY_NOTICE), size=11, color=ft.Colors.ON_SURFACE_VARIANT),
            self.error, self.notice,
        ]
        self.error.visible, self.notice.visible = bool(self.error.value), bool(self.notice.value)
        self._layout()

    def _sync_draft_badge(self):
        self.draft_actions.visible = (self._editor_base is not None and self._editor_base !=
                                      (self.case_converter.source, self.name_field.value or ''))

    def _name_edited(self, e):
        self._sync_draft_badge()
        if self._page() is not None: self.draft_actions.update()

    def _restore_selected(self, e=None):
        if self.mode != 'library' or not self.draft_actions.visible: return
        self._editor_key = None
        self.error.value, self.notice.value = '', tr('Restored the selected algorithm.')
        self._render_library()
        self._update()

    def _choose_variant(self, e):
        self.case_converter.cancel_pending()
        self.selected_algorithm = e.control.value or ''
        self.error.value = self.notice.value = ''
        self._render_library()
        self._update()

    def _case_input_changed(self, converter):
        if self.mode == 'library':
            if converter.incomplete:
                self.viewer.stop(update=False)
                self.error.value = self.notice.value = ''
                self._update()
            else:
                self._preview_editor(sync=False)

    def _preview_editor(self, *, sync=True):
        case = self.cases[self.selected_case]
        try:
            if sync: self.case_converter.sync(notify=False)
            algorithm = self.case_converter.algorithm
            if algorithm is None:
                raise ValueError(self.algorithm_field.error_text or self.case_converter.commutator.error_text or message('Enter an algorithm to preview it.'))
            if three_style.for_case(case.id).identify_case(algorithm) != case.id:
                raise ValueError(message('This alg solves a different target order/case.'))
            self._load_viewer(algorithm, inverse_state(normalized_state(parse_algorithm(case.starter))),
                              (case.first, case.second), case.id)
            self.error.value = ''
            self.notice.value = (tr('Verified · {0} moves · corners restored.', len(self.viewer.algorithm.moves)) if self.kind == 'edges'
                                 else tr('Verified · {0} moves · edges restored.', len(self.viewer.algorithm.moves)))
        except ValueError as ex:
            self.viewer.stop(update=False)
            self.error.value, self.notice.value = present(error_message(ex)), ''
        self._update()

    def _save_algorithm(self, update):
        self.notice.value = ''
        try:
            self.case_converter.sync(notify=False)
            if self.case_converter.algorithm is None:
                raise ValueError(self.algorithm_field.error_text or self.case_converter.commutator.error_text or message('Enter a valid algorithm before saving.'))
            if self.case_converter.direction_only and self._editor_base and self.name_field.value == self._editor_base[1]:
                self.notice.value = tr('Half-turn direction saved for this algorithm.')
                self._update()
                return
            self.selected_algorithm = self.state.save_case_algorithm(self.selected_case,
                self.name_field.value or '', self.case_converter.algorithm,
                self.selected_algorithm if update else None)
            self.error.value, self.notice.value = '', tr('Algorithm saved and set as preferred.')
            self._render_library()
        except ValueError as ex:
            self.error.value = present(error_message(ex))
        self._update()

    def _delete_algorithm(self, e=None):
        self.state.delete_case_algorithm(self.selected_case, self.selected_algorithm)
        self.selected_algorithm = self.record().preferred_algorithm
        self._render_library()
        self._update()

    def _save_notes(self, key, value):
        self.state.update_corner_case(key, notes=value)

    def _choose_learning_status(self, key, status, e):
        if e.control.value:
            self._set_record(key, status=status)
        else:
            # One status always remains selected; clicking its checkmark again
            # leaves it selected without writing a different or empty status.
            e.control.value = self.record(key).status == status
            self._update()

    def _set_record(self, key, **values):
        try:
            self.state.update_corner_case(key, **values)
            if key == self.selected_case:
                self._render_library()
        except ValueError as ex:
            self.error.value = present(error_message(ex))
        self._update()

    def _hide(self, e=None):
        self.hidden = not self.hidden
        self._render_library()
        self._update()

    def _random_case(self, e=None):
        matches = self.filtered_cases()
        if not matches:
            self.notice.value = tr('No cases match the current filters.')
            self._update()
            return
        alternatives = [c for c in matches if c.id != self.selected_case] or matches
        self._browse_case(random.choice(alternatives).id, edit=True)

    def _playground_input_changed(self, converter):
        if self.mode == 'explorer': self._update_playground_analysis()

    def _analyze(self, e=None):
        self.playground_converter.sync(notify=False)
        self._update_playground_analysis()

    def _update_playground_analysis(self, *, update=True):
        converter = self.playground_converter
        source = converter.source
        if converter.algorithm is None:
            self._analysis = self._identified = None
            self._playground_analysis_source = None
            self._load_viewer("R R'", None, (), 'playground-empty')
            self.viewer.set_sequence_visible(False)
            self.effect_area.controls = [ft.Text(tr('Paste a commutator or final alg to inspect its effect.'),
                size=12, color=ft.Colors.ON_SURFACE_VARIANT)]
            self.explorer_effect.value = ''
        else:
            if source != self._playground_analysis_source or self._loaded_key != (source, 'playground', converter.algorithm.moves):
                self._analysis = analyze_algorithm(converter.algorithm)
                self._identified = self._analysis.ufr_case or self._analysis.uf_case
                targets = tuple(self._identified.split(':')) if self._identified else ()
                self._load_viewer(converter.algorithm, None, targets, 'playground')
                self._playground_analysis_source = source
            self.viewer.set_sequence_visible(True)
            self._render_effect()
        valid = converter.algorithm is not None
        self.viewer.play_button.disabled = not valid
        self.playground_save.disabled = self.playground_copy.disabled = not valid
        self.open_case_button.disabled = self._identified is None
        self.view_case_button.disabled = self._identified is None
        self._render_matched_case(valid)
        if update: self._update()

    def _sticker_label(self, sticker):
        if self.scheme is None: return sticker
        category = self.scheme.corners if len(sticker) == 3 else self.scheme.edges
        letter = category.stickers.get(sticker, '')
        return compose('{0} ({1})', sticker, letter) if letter and letter != 'BUFFER' else sticker

    def _render_effect(self):
        effect = self._analysis
        if effect is None: return
        self.explorer_effect.value = (tr('{0} moves · {1} corners · {2} edges affected', len(effect.moves), len(effect.affected_corners), len(effect.affected_edges)))
        controls = [ft.Text(tr('Effect from solved'), size=14, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE),
                    self.explorer_effect,
                    ft.Text(tr('Arrows show where pieces move. Sticker details include orientation.'),
                            size=11, color=ft.Colors.ON_SURFACE_VARIANT)]
        for label, cycles in ((message('Corner cycles'), effect.corner_cycles), (message('Edge cycles'), effect.edge_cycles)):
            controls.append(ft.Text(present(label + ': ' + ('; '.join((join_text(' → ', (*cycle, cycle[0])) for cycle in cycles)) if cycles else message('None'))),
                                    size=12, color=ft.Colors.ON_SURFACE))
        for label, pieces in ((message('Twists in place'), effect.twisted_in_place), (message('Flips in place'), effect.flipped_in_place)):
            if pieces: controls.append(ft.Text(present(label + ': ' + join_text(', ', pieces)), size=12, color=ft.Colors.ON_SURFACE))
        if effect.reorients_cube:
            controls.append(ft.Text(tr('Includes a whole-cube reorientation. Piece effects are relative to the centers.'),
                                    size=11, color=ft.Colors.ON_SURFACE_VARIANT))
        if effect.sticker_changes:
            controls.append(ft.ExpansionTile(title=ft.Text(tr('Sticker mappings · {0} changed', len(effect.sticker_changes)),
                    size=12, color=ft.Colors.ON_SURFACE_VARIANT), dense=True, min_tile_height=34, tile_padding=0,
                expanded_cross_axis_alignment=ft.CrossAxisAlignment.START,
                controls=[ft.Text(present(compose('{0} → {1}', self._sticker_label(a), self._sticker_label(b))), size=11,
                                  color=ft.Colors.ON_SURFACE) for a, b in effect.sticker_changes]))
        self.effect_area.controls = controls

    def _render_matched_case(self, valid):
        self.matched_case.visible = valid
        if not valid:
            self.matched_case.content.controls = []
            return
        if not self._identified:
            self.matched_case.content.controls = [
                ft.Text(tr('No matching UFR corner or UF edge case'), size=13, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE),
                ft.Text(tr('You can still inspect and save this algorithm in the Playground.'),
                        size=12, color=ft.Colors.ON_SURFACE_VARIANT),
            ]
            return
        kind = three_style.family_name(self._identified)
        case = three_style.cases(kind)[self._identified]
        record = self.record(case.id)
        personal = next((a for a in record.algorithms if a.id == record.preferred_algorithm), None)
        builtins = builtin_algorithms(case.id)
        selected = personal or next((a for a in builtins if a.id == record.preferred_algorithm), builtins[0])
        algorithm_text = ft.Text(present(selected.alg), size=12, selectable=True, font_family='monospace', color=ft.Colors.ON_SURFACE)
        controls = [
            ft.Text(tr('Solves case · {0}', self._label(case)), size=15, weight=ft.FontWeight.W_600, color=ft.Colors.PRIMARY),
            ft.Text(tr('{0} buffer · {1} → {2} · {3}', three_style.family(kind).BUFFER, self._sticker_label(case.first), self._sticker_label(case.second), case.subset),
                    size=12, color=ft.Colors.ON_SURFACE_VARIANT),
            ft.Text(present(message('Current case algorithm · ') + selected.name), size=12, weight=ft.FontWeight.W_600,
                    color=ft.Colors.ON_SURFACE),
            algorithm_text,
        ]
        try:
            algorithm = performance_algorithm(variant_source(selected), record.executions.get(selected.id) if record else None)
            if three_style.for_case(case.id).identify_case(algorithm) != case.id:
                raise ValueError(message('The saved algorithm does not solve this case.'))
            moves = simplified_algorithm(algorithm).expanded
            if '[' not in selected.alg:
                algorithm_text.value = present(moves)
            elif moves != selected.alg.strip():
                controls.append(ft.Text(present(message('Moves: ') + moves), size=11, selectable=True,
                                        font_family='monospace', color=ft.Colors.ON_SURFACE_VARIANT))
        except ValueError:
            controls.append(ft.Text(tr('This saved algorithm needs correction in the case library.'),
                                    size=11, color=ft.Colors.ERROR))
        controls.append(self.view_case_button)
        self.matched_case.content.controls = controls

    def _refresh_playground_saved(self):
        saved = self.state.data.playground_algorithms
        if self.selected_playground not in {a.id for a in saved}: self.selected_playground = None
        self.playground_saved.options = [ft.DropdownOption('', tr('Unsaved playground'))] + [ft.DropdownOption(a.id, present(a.name)) for a in saved]
        self.playground_saved.value = self.selected_playground or ''
        self.playground_delete.disabled = self.selected_playground is None
        self.playground_save.content = present(message('Save changes') if self.selected_playground else message('Save algorithm'))

    def _render_explorer(self):
        self.playground_converter.sync(notify=False)
        self._refresh_playground_saved()
        self.playground_toolbar = ft.Row([
            ft.Container(self.playground_saved, expand=True),
            ft.TextButton(tr('New algorithm'), icon=ft.Icons.ADD, on_click=lambda e: self._new_playground()), self.playground_delete,
        ], spacing=6, height=42)
        notes = ft.ExpansionTile(title=ft.Text(tr('Notes'), size=12, color=ft.Colors.ON_SURFACE_VARIANT),
            dense=True, min_tile_height=34, tile_padding=0, maintain_state=True,
            controls=[self.playground_notes], expanded_cross_axis_alignment=ft.CrossAxisAlignment.START)
        self.playground_tools = [self.playground_converter, self.playground_name, notes,
            ft.Row([self.playground_save, self.playground_copy], wrap=True, spacing=4),
            self.open_case_button, self.error, self.notice]
        self._update_playground_analysis(update=False)
        self._layout()

    def _new_playground(self, source=''):
        self.selected_playground = self._loaded_playground_record = None
        self.playground_name.value = self.playground_notes.value = ''
        self.playground_converter.load(source)
        self._playground_analysis_source = None
        self.error.value = self.notice.value = ''
        self._render_explorer()
        self._update()

    def _choose_playground(self, e):
        identifier = e.control.value or ''
        if not identifier:
            self._new_playground()
            return
        saved = next((a for a in self.state.data.playground_algorithms if a.id == identifier), None)
        if saved is None: return
        self.selected_playground = identifier
        self._loaded_playground_record = (saved.id, saved.name, saved.alg, saved.notes, saved.final_moves)
        self.playground_name.value, self.playground_notes.value = saved.name, saved.notes
        self.playground_converter.load(variant_source(saved))
        self._playground_analysis_source = None
        self.error.value = self.notice.value = ''
        self._render_explorer()
        self._update()

    def _save_playground(self, e=None, *, as_new=False):
        self.notice.value = ''
        try:
            self.playground_converter.sync(notify=False)
            if self.playground_converter.algorithm is None:
                raise ValueError(message('Enter a valid algorithm before saving.'))
            self.selected_playground = self.state.save_playground_algorithm(self.playground_name.value or '',
                self.playground_converter.algorithm, self.playground_notes.value or '',
                None if as_new else self.selected_playground)
            saved = next(a for a in self.state.data.playground_algorithms if a.id == self.selected_playground)
            self.playground_name.value = saved.name
            self._loaded_playground_record = (saved.id, saved.name, saved.alg, saved.notes, saved.final_moves)
            self.error.value, self.notice.value = '', tr('Playground algorithm saved.')
            self._refresh_playground_saved()
            self._update_playground_analysis(update=False)
        except ValueError as ex:
            self.error.value = present(error_message(ex))
        self._update()

    def _delete_playground(self, e=None):
        self.state.delete_playground_algorithm(self.selected_playground)
        self.selected_playground = self._loaded_playground_record = None
        self.notice.value = tr('Removed from saved playground algorithms.')
        self._refresh_playground_saved()
        self._update()

    def _open_playground_draft(self, e=None):
        self.case_converter.sync(notify=False)
        source = self.case_converter.algorithm or self.case_converter.source
        self._set_mode('explorer')
        self._new_playground(source)

    def _open_identified(self, e=None):
        if self._identified:
            source = self.playground_converter.algorithm or self.playground_converter.source
            name = self.playground_name.value or message('My alg')
            self._open_matching_case()
            self.case_converter.load(source)
            self.name_field.value = name
            self._preview_editor(sync=False)

    def _open_matching_case(self, e=None):
        if not self._identified:
            return
        self._open_library_case(self._identified)

    def _open_library_case(self, key, algorithm_id=None, *, edit=True):
        self._use_kind(three_style.family_name(key))
        if self.walkthrough is not None: self.walkthrough.set_active(False)
        self.playground_converter.cancel_pending()
        matches = self.filtered_cases()
        if not any(case.id == key for case in matches):
            self._reset_filter_values()
            matches = self.filtered_cases()
        index = next(i for i, case in enumerate(matches) if case.id == key)
        self.limit = max(self.limit, min(len(matches), (index // 50 + 1) * 50))
        self.mode = 'library'
        self._loaded_key = self._editor_key = None
        self.select_case(key, edit=edit, algorithm_id=algorithm_id)

    def _open_walkthrough_case(self, part):
        self._trainer_return = False
        self._walkthrough_return = True
        self._open_library_case(part.case_id, part.algorithm_id)

    def _open_trainer_case(self, key, algorithm_id):
        self._walkthrough_return = False
        self._trainer_return = True
        self.trainer.set_active(False)
        self._open_library_case(key, algorithm_id)

    def _render_lesson(self):
        alg = parse_algorithm(BASE_ALG)
        key = identify_case(alg)
        case = corner_cases()[key]
        self.viewer.set_sequence_visible(True)
        self._load_viewer(BASE_ALG, inverse_state(normalized_state(alg)), (case.first, case.second), 'lesson')
        self.detail_controls = [
            ft.Text(tr('Your first commutator'), size=20, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE),
            ft.Text(tr('UFR buffer · targets {0}, {1} · {2}', case.first, case.second, BASE_ALG), size=13, color=ft.Colors.ON_SURFACE),
            ft.Text(tr('A commutator has four parts: A, B, undo A, undo B. Watch how the intermediate disturbance is restored while three corners cycle.'),
                    size=13, color=ft.Colors.ON_SURFACE_VARIANT),
            self.viewer,
        ]
        explanations = {'A': message('A turns R and prepares the interchange.'),
                        'B': message("B is U' L' U: the insertion sequence."),
                        'Undo A': message("R' reverses A while the pieces are in their new positions."),
                        'Undo B': message('Undo the insertion. The other pieces return to their starting positions.')}
        for stage in alg.stages:
            self.detail_controls.append(ft.Column([
                ft.Text(present(compose('{0}: {1}', stage.label, join_text(' ', alg.moves[stage.start:stage.end]))),
                        size=14, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE),
                ft.Text(present(explanations[stage.label]), size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                ft.TextButton(tr('Watch this part'), on_click=lambda e, s=stage: self._watch_stage(s)),
            ], spacing=4))
        self.detail_controls.append(ft.TextButton(tr('Explore this case in the library'), on_click=lambda e: self._lesson_case(key)))
        self._layout()

    def _watch_stage(self, stage):
        self.viewer.seek(stage.start)
        self.viewer.play_to(stage.end)

    def _lesson_case(self, key):
        self._open_library_case(key)

    def _use_kind(self, kind):
        if kind == self.kind: return
        three_style.family(kind)  # Validate before changing navigation state.
        if self.trainer is not None:
            self.trainer.set_active(False)
        fields = (self.search, self.subset, self.first_target, self.second_target, self.status_filter, self.favorites,
                  self.case_sort, self.setup_filter)
        self._destinations[self.kind] = (self.selected_case, self.selected_algorithm, self.limit,
                                         tuple(f.value for f in fields))
        self.kind = kind
        self.trainer = self._trainers.get(kind)
        self._cases = self._target_options_key = self._editor_key = self._loaded_key = None
        self.selected_case, self.selected_algorithm, self.limit, values = self._destinations.get(
            kind, (None, '', 50, ('', 'all', 'all', 'all', 'all', False, 'default', 'all')))
        for field, value in zip(fields, values): field.value = value
        self.hidden = self.notes_open = False
        self._case_rows = {}
        self.piece_picker.selected = [kind]

    def _set_mode(self, mode, kind=None, *, case_id=None):
        self.label_scheme = self.state.data.active_scheme
        if kind is not None and kind != self.kind:
            self._trainer_return = self._walkthrough_return = False
            self._use_kind(kind)
        self.case_converter.cancel_pending()
        self.playground_converter.cancel_pending()
        self._navigation_token += 1
        self.viewer.stop(update=False)
        if self.walkthrough is not None: self.walkthrough.set_active(False)
        if self.trainer is not None: self.trainer.set_active(False)
        self.mode = mode
        if mode != 'library': self._walkthrough_return = False
        if mode != 'library': self._trainer_return = False
        self._loaded_key = None
        self.error.value = self.notice.value = ''
        if mode == 'overview': self._render_overview()
        elif mode == 'library' and case_id:
            self._open_library_case(case_id, edit=False)
            return
        elif mode == 'library': self._render_library()
        elif mode == 'explorer': self._render_explorer()
        elif mode == 'walkthrough': self._render_walkthrough()
        elif mode == 'trainer': self._render_trainer()
        else: self._render_lesson()
        self._update()
        report_navigation(self)

    def _render_walkthrough(self):
        if self.walkthrough is None:
            self.walkthrough = CornerWalkthrough(data=self.state)
            self.walkthrough.open_case_callback = self._open_walkthrough_case
        pending = getattr(self, '_incoming_walkthrough', None)
        self._incoming_walkthrough = None
        if pending is not None:
            self.walkthrough.open_scramble(pending, self.label_scheme, self.kind)
        else:
            self.walkthrough.refresh(self.label_scheme, update=False)
            self.walkthrough.set_kind(self.kind)
        self._layout()

    def _sync_trainer_scheme(self):
        session = self.trainer.session if self.trainer is not None and self.mode == 'trainer' else None
        locked = session is not None and self.trainer.view == 'recall'
        sync_picker(self.scheme_picker, self.state, locked=locked,
                    snapshot=session.scheme.name if locked and session.scheme else None)

    def _render_trainer(self):
        if self.trainer is None:
            trainer_type = EdgeTrainer if self.kind == 'edges' else CornerTrainer
            self.trainer = trainer_type(data=self.state)
            self._trainers[self.kind] = self.trainer
            self.trainer.open_case_callback = self._open_trainer_case
            self.trainer.session_change_callback = self._sync_trainer_scheme
        self.trainer.refresh(self.scheme, update=False)
        self.trainer.set_active(self.active)
        self._layout()

    def open_scramble_analysis(self, scramble, scheme_name=None, kind='corners'):
        if scheme_name is not None:
            self.state.switch_scheme(scheme_name)
        self.label_scheme = self.state.data.active_scheme
        self._incoming_walkthrough = scramble
        self._set_mode('walkthrough', kind)

    def open_corner_walkthrough(self, scramble, scheme_name=None):
        self.open_scramble_analysis(scramble, scheme_name, 'corners')

    def _choose_scheme(self, e):
        if self.mode == 'trainer' and self.trainer and self.trainer.view == 'recall' and self.trainer.session:
            self._sync_trainer_scheme()
            self._update()
            return
        self.state.switch_scheme(e.control.value)
        self.refresh()

    def _layout(self):
        width, height = self._viewport
        self._sync_trainer_scheme()
        self.title.size = 20 if width < 760 else 24
        self.section_menu.value = self.mode
        has_picker = self.mode in ('library', 'trainer', 'walkthrough')
        self.piece_picker.selected = [self.kind]
        self.section_menu.width = width
        self.scheme_picker.width = min(174, max(132, width * .40))
        self.scheme_picker.height = 48
        self.header_top.height = 48
        extras = [self.piece_picker] if has_picker else []
        if width >= (1180 if has_picker else 1080):
            self.section_nav.expand = True
            self.header_top.content = ft.Row([self.title, self.section_nav, *extras, self.scheme_picker], spacing=8)
            self.header.controls = [self.header_top]
            self.header.height = 48
        else:
            self.section_nav.expand = True
            self.header_top.content = ft.Row([ft.Container(self.title, expand=True), self.scheme_picker], spacing=6)
            nav = self.section_menu if width < 760 else self.section_nav
            if has_picker:
                nav.expand = True
                nav.width = None
                nav = ft.Row([nav, self.piece_picker], height=48, spacing=4)
            self.header.controls = [self.header_top, nav]
            self.header.height = 100 if width < 760 or has_picker else 88
        for key, button in self.section_buttons.items():
            selected = key == self.mode
            button.style = ft.ButtonStyle(
                color=ft.Colors.ON_PRIMARY_CONTAINER if selected else ft.Colors.ON_SURFACE_VARIANT,
                bgcolor=ft.Colors.PRIMARY_CONTAINER if selected else ft.Colors.TRANSPARENT,
                text_style=ft.TextStyle(size=13), shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding.symmetric(horizontal=9, vertical=6))
        available = max(60, height - self.header.height - self.spacing)
        self.body.width, self.body.height = width, available
        self.detail_scrolls = []
        if self.mode == 'trainer':
            self.trainer.set_viewport(width, available)
            self.body.controls = [self.trainer]
            return
        if self.mode == 'walkthrough':
            self.walkthrough.set_viewport(width, available)
            self.body.controls = [self.walkthrough]
            return
        if self.mode == 'overview':
            self.body.controls = [ft.ListView(controls=self.overview_controls, spacing=12,
                height=available, scroll=ft.ScrollMode.AUTO)]
            return
        if self.mode == 'library':
            self._layout_library(width, available)
            return
        if self.mode == 'explorer':
            self._layout_playground(width, available)
            return
        self.viewer.set_viewport(max(180, width - 24), min(340, max(160, available - 210)))
        self.body.controls = [ft.ListView(controls=[panel(ft.Column(self.detail_controls, spacing=10, tight=True),
            padding=12, width=width)], height=available, scroll=ft.ScrollMode.AUTO,
            build_controls_on_demand=False)]

    def _layout_playground(self, width, available):
        content_height = max(100, available - 60)
        if width >= 980:
            tools_width = min(460, width * .42)
            viewer_width = width - tools_width - 18
            self.viewer.set_viewport(viewer_width, min(360, max(140, content_height - 170)))
            left = ft.ListView(controls=[self.viewer, self.matched_case, self.effect_area], spacing=14,
                height=content_height - 20, build_controls_on_demand=False, scroll=ft.ScrollMode.AUTO)
            right = ft.ListView(controls=self.playground_tools, spacing=10,
                height=content_height - 20, build_controls_on_demand=False, scroll=ft.ScrollMode.AUTO)
            self.body.controls = [self.playground_toolbar, ft.Row([
                panel(left, padding=10, width=viewer_width + 20, height=content_height),
                panel(right, padding=10, width=tools_width - 12, height=content_height),
            ], spacing=10, vertical_alignment=ft.CrossAxisAlignment.START)]
        else:
            self.viewer.set_viewport(width - 24, min(280, max(160, available - 260)))
            self.body.controls = [ft.ListView(controls=[self.playground_toolbar,
                self.playground_converter, self.viewer, self.matched_case, self.effect_area,
                ft.Column(self.playground_tools[1:], spacing=10, tight=True)],
                height=available, spacing=12, build_controls_on_demand=False, scroll=ft.ScrollMode.AUTO)]

    def _layout_library(self, width, available):
        wide = width >= 980
        sidebar_width, gap, padding = 244, 10, 10
        detail_width = width - sidebar_width - gap if wide else width
        inner_width = detail_width - padding * 2
        compact = inner_width < 716
        self.status_label.visible = inner_width >= (380 if self.case_heading.controls[0].visible else 338)
        self.case_progress.width = 166 if not compact else None
        self.case_progress.expand = compact
        self.learned_text.value = (tr('{0}/{1}', self.counts.done, self.counts.total) if inner_width < 296
                                   else tr('{0} / {1} learned', self.counts.done, self.counts.total))
        actions = ft.Row([self.case_progress, self.inverse_button], spacing=10, height=36, tight=not compact)
        self.case_toolbar.controls = [self.case_heading]
        self.case_toolbar.height = 42
        self.detail_controls = [self.case_toolbar, self.viewer,
                                ft.Column(self.tool_controls, spacing=8, tight=True), self.case_details]
        if not compact:
            self.case_heading.expand = True
            self.case_toolbar.controls = [ft.Row([self.case_heading, actions], height=42, spacing=12)]
        else:
            self.case_heading.expand = False
            if available >= 300:
                self.case_toolbar.controls.append(actions)
                self.case_toolbar.height = 80
            else:
                self.detail_controls.insert(2, actions)
        self.case_list.height = max(72, available - 336 - (236 if self.filter_more.expanded else 0)) if wide else 180
        sidebar_content = ft.Column([self.search, self.subset, self.first_target, self.second_target,
            self.filter_more, self.list_summary, self.case_list, self.more_button], spacing=6, tight=True)
        if wide and inner_width >= 760:
            # Keep only algorithm work in the wider right pane. Case metadata
            # uses the room under the compact cube in the left pane.
            tools_width = max(360, round(inner_width * .46))
            viewer_width = inner_width - tools_width - gap
            content_height = max(80, available - padding * 2 - self.case_toolbar.height - 8)
            self.viewer.set_viewport(viewer_width, min(310, max(140, content_height * .5)))
            cube_scroll = ft.ListView(controls=[self.viewer, self.case_details], spacing=12, height=content_height,
                build_controls_on_demand=False, scroll=ft.ScrollMode.AUTO)
            tools_scroll = ft.ListView(controls=self.tool_controls, spacing=8, height=max(56, content_height - 24),
                build_controls_on_demand=False, scroll=ft.ScrollMode.AUTO)
            case_content = ft.Column([self.case_toolbar, ft.Row([
                ft.Container(cube_scroll, width=viewer_width),
                panel(tools_scroll, width=tools_width, height=content_height, padding=12),
            ], spacing=gap, vertical_alignment=ft.CrossAxisAlignment.START)], spacing=8)
            self.detail_scrolls = [cube_scroll, tools_scroll]
            self.case_canvas_top = padding + self.case_toolbar.height + 8
            self.split_tools = True
        else:
            before_cube = padding + self.case_toolbar.height + 8 + (46 if not wide else 0)
            self.viewer.set_viewport(inner_width, min(320, max(140, available - before_cube - 130)))
            case_content = ft.ListView(controls=self.detail_controls, spacing=8,
                height=available - padding * 2, build_controls_on_demand=False,
                scroll=ft.ScrollMode.AUTO, key=f'case-{self.selected_case}')
            self.detail_scrolls = [case_content]
            self.case_canvas_top = before_cube
            self.split_tools = False
        case_panel = panel(case_content, padding=padding, width=detail_width, height=available)
        if wide:
            if self.browser_scroll is None:
                self.browser_scroll = ft.ListView(spacing=6, build_controls_on_demand=False,
                    scroll=ft.ScrollMode.AUTO, key='case-browser-scroll')
                self.browser_panel = panel(self.browser_scroll, padding=padding, width=sidebar_width)
                self.library_row = ft.Row(spacing=gap, vertical_alignment=ft.CrossAxisAlignment.START)
            self.browser_scroll.controls = sidebar_content.controls
            self.browser_scroll.height = available - padding * 2
            self.browser_panel.height = available
            self.library_row.controls = [self.browser_panel, case_panel]
            self.body.controls = [self.library_row]
        else:
            if self.mobile_browser is None:
                self.browser_title = ft.Text('', size=12, color=ft.Colors.ON_SURFACE)
                self.mobile_browser = ft.ExpansionTile(title=present(self.browser_title), dense=True,
                    min_tile_height=38, tile_padding=ft.Padding.symmetric(horizontal=6),
                    expanded_cross_axis_alignment=ft.CrossAxisAlignment.START, maintain_state=True)
            self.browser_title.value = tr('Browse cases · {0} matching', self.match_count)
            if self.mobile_sidebar is None:
                self.mobile_sidebar = ft.Column(spacing=6, tight=True)
            self.mobile_sidebar.controls = sidebar_content.controls
            self.mobile_browser.controls = [self.mobile_sidebar]
            # One outer scroll view avoids nesting another full-height detail
            # viewport below the mobile browser tile.
            case_content.height = None
            case_content = ft.Column(self.detail_controls, spacing=8, tight=True)
            case_panel.content = present(case_content)
            case_panel.height = None
            if self.mobile_case_scroll is None:
                self.mobile_case_scroll = ft.ListView(spacing=8, scroll=ft.ScrollMode.AUTO,
                    build_controls_on_demand=False, key='case-library-mobile')
            self.mobile_case_scroll.controls = [self.mobile_browser, case_panel]
            self.mobile_case_scroll.height = available
            self.body.controls = [self.mobile_case_scroll]
            self.detail_scrolls = [self.mobile_case_scroll]

    def set_viewport(self, width, height):
        self._viewport = (max(240, width), max(220, height))
        self.width, self.height = self._viewport
        self._layout()

    def refresh(self, update=True):
        self.viewer.set_simultaneous_moves(self.state.data.simultaneous_moves)
        self.label_scheme = self.state.data.active_scheme
        if self.mode == 'overview': self._render_overview()
        elif self.mode == 'library': self._render_library()
        elif self.mode == 'lesson': self._render_lesson()
        elif self.mode == 'walkthrough': self._render_walkthrough()
        elif self.mode == 'trainer': self._render_trainer()
        else:
            record = next((a for a in self.state.data.playground_algorithms if a.id == self.selected_playground), None)
            if record is not None and (record.id, record.name, record.alg, record.notes, record.final_moves) != self._loaded_playground_record:
                self._loaded_playground_record = (record.id, record.name, record.alg, record.notes, record.final_moves)
                self.playground_name.value, self.playground_notes.value = record.name, record.notes
                self.playground_converter.load(variant_source(record))
                self._playground_analysis_source = None
            self.viewer.scheme = self.scheme
            self.viewer.dark_mode = self.state.data.dark_mode
            self.viewer._redraw(update=False)
            self._render_explorer()
        if update: self._update()

    def set_active(self, active):
        self.active = bool(active)
        if self.trainer is not None: self.trainer.set_active(active and self.mode == 'trainer')
        if not active:
            self._navigation_token += 1
            self.case_converter.cancel_pending()
            self.playground_converter.cancel_pending()
            self.viewer.stop(update=False)
            if self.walkthrough is not None: self.walkthrough.set_active(False)
