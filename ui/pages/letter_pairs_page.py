from core.messages import message, compose, join_text
from ui.language import present, tr
from ui.routes import report_navigation
import flet as ft
from ui.components.scheme_picker import scheme_picker, sync_picker
from ui.theme_colors import ThemeAwarePage, show_themed_dialog

from core.pairs import get_active_pairs
from ui.training_progress import word_progress
from ui.design import panel


@ft.control
class LetterPairsPage(ThemeAwarePage, ft.Column):
    @property
    def state(self):
        return self.data

    def init(self):
        self.expand = True
        self.spacing = 8
        self._viewport = (1400.0, 760.0)
        self._table_columns = 2
        self._compact_cells = False
        self._filters_dialog = None
        self._filter_summary = None
        self.selected_view = "dictionary"
        # Stats sub-sort: mnemonic length defaults to longest -> shortest.
        self.word_length_sort = "length_desc"

        self.tabbar = ft.Tabs(
            length=2,
            selected_index=0,
            on_change=self._on_tab_change,
            content=ft.TabBar(tabs=[ft.Tab(label=tr('Dictionary')), ft.Tab(label=tr('Stats'))]),
        )
        self.tabbar.height = 40
        self.content_area = ft.Column(spacing=8)
        self.stats_scroll = ft.ListView(spacing=12, scroll=ft.ScrollMode.ALWAYS,
                                        build_controls_on_demand=False)

        self.search_field = ft.TextField(
            hint_text=tr('Search letter pairs (AC, A-, -S)...'),
            expand=True,
            prefix_icon=ft.Icons.SEARCH,
            on_change=self._on_search_change,
            dense=True, height=42,
            border_radius=7,
        color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))
        self.search_pairs = ft.Checkbox(
            label=tr('Pairs'), label_style=ft.TextStyle(size=12),
            visual_density=ft.VisualDensity.COMPACT,
            tooltip=tr('Search letter pairs'), value=True, on_change=self._on_search_mode_change
        )
        self.search_words = ft.Checkbox(
            label=tr('Words'), label_style=ft.TextStyle(size=12),
            visual_density=ft.VisualDensity.COMPACT,
            tooltip=tr('Search within mnemonic words'), value=False, on_change=self._on_search_mode_change
        )
        self.stats_scheme = scheme_picker(self.state, self._choose_stats_scheme)
        self._stats_scheme_name = None
        self.scheme_filter = ft.Dropdown(
            width=210, height=42, dense=True,
            value="__all__",
            label=tr('Filter by letter scheme'),
            options=[ft.DropdownOption("__all__", tr('All schemes'))],
            on_select=self._on_search_change,
        color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))
        self.status_filter = ft.Dropdown(
            width=154, height=42, dense=True, value="all", label=tr('Status'), options=[], on_select=self._on_search_change
        , color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))
        self.grade_sort = ft.Dropdown(
            width=164, height=42, dense=True, value="default", label=tr('Sort by rating'), options=[], on_select=self._on_search_change
        , color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))
        self.progress_text = ft.Text(size=13, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE)
        self.duplicate_warning = ft.Text(size=11, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, color=ft.Colors.TERTIARY)
        self.progress_bar = ft.ProgressBar(expand=True, height=7, border_radius=4, value=0,
                                           color=ft.Colors.PRIMARY, bgcolor=ft.Colors.OUTLINE_VARIANT)
        self.missing_button = ft.TextButton(tr('Missing words'), height=30, on_click=self._toggle_missing,
            style=ft.ButtonStyle(padding=ft.Padding.symmetric(horizontal=6), text_style=ft.TextStyle(size=13)))
        self.count_text = ft.Text(size=12, color=ft.Colors.ON_SURFACE_VARIANT)
        self.filter_average_text = ft.Text(size=11, expand=True, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE)
        self.overall_average_text = ft.Text(size=11, expand=True, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, color=ft.Colors.ON_SURFACE_VARIANT)

        # A stable ListView with an explicit height prevents rows from extending
        # past the browser viewport, including long filtered result sets.
        self.rows_view = ft.ListView(spacing=0, scroll=ft.ScrollMode.ALWAYS,
                                    build_controls_on_demand=False)
        self.current_group: str | None = "A"
        self.available_groups: list[str] = []
        self.group_label = ft.Text(tr('A pairs'), weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE)
        self.prev_group = ft.IconButton(ft.Icons.CHEVRON_LEFT, tooltip=tr('Previous letter'), on_click=self._previous_group)
        self.next_group = ft.IconButton(ft.Icons.CHEVRON_RIGHT, tooltip=tr('Next letter'), on_click=self._next_group)
        self._word_fields: list[ft.TextField] = []
        self._editing_alias_pair: str | None = None

        self.search_modes = ft.Row([
            ft.Text(tr('Search in'), size=11, color=ft.Colors.ON_SURFACE_VARIANT),
            self.search_pairs, self.search_words,
        ], spacing=4, width=240, height=32)
        self.progress_line = ft.Row([self.progress_text, self.progress_bar, self.missing_button], spacing=8, height=30)
        self.summary_line = ft.Row([
            self.filter_average_text, self.overall_average_text,
            ft.Icon(ft.Icons.INFO_OUTLINE, size=16, color=ft.Colors.ON_SURFACE_VARIANT,
                    tooltip=tr('Double-click a pair label to edit its display alias (for example AB → ØB).')),
        ], spacing=12, height=22)
        self._summary_info = self.summary_line.controls[-1]
        self.filter_button = ft.OutlinedButton(tr('Filters'), icon=ft.Icons.TUNE, height=36, visible=False,
                                               on_click=self._open_filters)
        self.filters_area = ft.Column(spacing=6)
        self.filters_panel = panel(self.filters_area, padding=10)
        self.table_header = ft.Row(spacing=16, height=28)
        self.group_controls = ft.Row([
            ft.Row([self.prev_group, self.group_label, self.next_group], spacing=4, tight=True),
            self.count_text,
        ], height=32, alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
           vertical_alignment=ft.CrossAxisAlignment.CENTER)
        self.heading_description = ft.Text(tr('Build, rate, and refine your mnemonic dictionary.'),
                                           size=12, color=ft.Colors.ON_SURFACE_VARIANT)
        self.heading = ft.Container(ft.Row([
            ft.Text(tr('Letter Pairs'), size=24, weight=ft.FontWeight.W_600,
                    color=ft.Colors.ON_SURFACE, expand=True, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
            self.heading_description,
            self.filter_button,
            ft.IconButton(ft.Icon(ft.Icons.SETTINGS_OUTLINED, semantics_label=tr('Letter pair ratings')),
                          tooltip=tr('Letter pair ratings'), on_click=self._open_ratings),
        ], spacing=8), height=42)
        self.controls = [self.heading, self.tabbar, self.content_area]
        self._layout_viewport()
        self.refresh(update=False)

    def set_viewport(self, width, height):
        old_mode = (self._table_columns, self._compact_cells)
        self._viewport = (max(280.0, float(width)), max(320.0, float(height)))
        self._table_columns = 2 if self._viewport[0] >= 1100 else 1
        self._compact_cells = self._viewport[0] < 600
        if self.selected_view == "stats" or old_mode != (self._table_columns, self._compact_cells):
            self.refresh(update=False)
        else:
            self._layout_viewport()

    def _layout_viewport(self):
        width, height = self._viewport
        self.width = width
        self.heading.width = width
        self.heading_description.visible = width >= 800
        self.filter_button.visible = width < 800
        active = sum((self.scheme_filter.value != '__all__', self.status_filter.value != 'all', self.grade_sort.value != 'default'))
        self.filter_button.tooltip = present(message('{0} filter{1} active', active, message('s') if active != 1 else '') if active else message('Filter schemes, status and ratings'))
        self.filter_button.style = ft.ButtonStyle(
            bgcolor=ft.Colors.PRIMARY_CONTAINER if active else ft.Colors.TRANSPARENT,
            color=ft.Colors.ON_PRIMARY_CONTAINER if active else ft.Colors.PRIMARY)
        self.tabbar.width = width
        self.content_area.width = width
        self.content_area.height = height - 98
        self.filters_panel.width = width
        inner = width - 20
        self.search_field.expand = True
        self.search_modes.expand = False
        self.progress_line.expand = True
        self.progress_text.size = 12 if width < 500 else 14
        if hasattr(self, '_counts'):
            self._show_progress()
        for control in (self.scheme_filter, self.status_filter, self.grade_sort):
            control.expand = False
        if width >= 800:
            self.filter_average_text.expand = self.overall_average_text.expand = True
            self.summary_line.controls = [self.filter_average_text, self.overall_average_text, self._summary_info]
            self.summary_line.height = 22
            self.scheme_filter.width, self.status_filter.width, self.grade_sort.width = 210, 154, 164
            self.filters_area.controls = [
                ft.Row([self.search_field, self.scheme_filter, self.status_filter, self.grade_sort],
                       spacing=10, height=42),
                ft.Row([self.search_modes, self.progress_line], spacing=16, height=32),
                self.summary_line,
            ]
            filter_height = 128
        else:
            self.progress_line.expand = False
            self.filter_average_text.expand = self.overall_average_text.expand = False
            self.summary_line.controls = [ft.Column([self.filter_average_text, self.overall_average_text],
                                                   spacing=2, expand=True, tight=True), self._summary_info]
            self.summary_line.height = 34
            self.filters_area.controls = [
                ft.Row([self.search_field], height=42),
                self.search_modes,
            ]
            filter_height = 100
            if 390 <= height < 480:
                self.filters_area.controls.append(self.progress_line)
                filter_height = 136
            if height >= 480:
                self.filters_area.controls += [self.progress_line, self.summary_line]
                filter_height = 176
        self.duplicate_warning.visible = bool(self.duplicate_warning.value)
        if self.duplicate_warning.visible:
            self.filters_area.controls.append(self.duplicate_warning)
            filter_height += 22
        self.duplicate_warning.tooltip = present(self.duplicate_warning.value or None)
        self.progress_text.tooltip = present(self.progress_text.value or None)
        self.filter_average_text.tooltip = present(self.filter_average_text.value or None)
        self.overall_average_text.tooltip = present(self.overall_average_text.value or None)
        self.filters_panel.height = filter_height
        self.filters_area.width = inner
        self.summary_line.width = inner
        self.group_controls.width = width
        self.table_header.width = width
        self.rows_view.width = width
        self.rows_view.height = max(24, self.content_area.height - filter_height - 32 - 28 - 24)
        self.stats_scroll.width = width
        self.stats_scroll.height = self.content_area.height
        if self.selected_view == "stats":
            self.content_area.controls = [self.stats_scroll]
        else:
            self.content_area.controls = [self.filters_panel, self.group_controls, self.table_header, self.rows_view]

    def _open_ratings(self, e=None):
        self.rating_mode_dropdown = ft.Dropdown(
            label=tr('Rating system'),
            width=190, height=42, dense=True, text_size=13,
            value=self.state.data.letter_pair_rating_mode,
            options=[
                ft.DropdownOption("numeric", tr('Numerical (1–5)')),
                ft.DropdownOption("colors", tr('Colors')),
                ft.DropdownOption("qualitative", tr('Bad / Mid / Good')),
            ],
            on_select=self._rating_mode_changed,
        color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))
        self.rating_levels_dropdown = ft.Dropdown(
            label=tr('Color levels'), width=125, height=42, dense=True, text_size=13, value=str(self.state.data.rating_color_levels),
            options=[ft.DropdownOption(str(x), present(str(x))) for x in (3, 4, 5)],
            on_select=self._rating_levels_changed,
        color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))
        self.rating_palette_area = ft.ResponsiveRow(spacing=10, run_spacing=10)
        self._rebuild_rating_palette()

        self.rating_dialog = ft.AlertDialog(
            modal=True, scrollable=True, title=ft.Text(tr('Letter pair ratings')),
            content=ft.Container(ft.Column([
                ft.Row([self.rating_mode_dropdown, self.rating_levels_dropdown], wrap=True),
                ft.Text(tr('Ratings stay on a common 1–5 scale. Changing the color scale never rewrites old grades; review those pairs with the Update grades filter.'), size=12),
                self.rating_palette_area,
            ], tight=True), width=min(640, self._viewport[0] - 64)),
            actions=[ft.FilledButton(tr('Done'), on_click=self._close_ratings)],
        )
        self._show_color_options()
        show_themed_dialog(self.page, self.rating_dialog, self.state.data.dark_mode, self.state.data.light_theme)

    def _show_color_options(self):
        colors = self.state.data.letter_pair_rating_mode == 'colors'
        self.rating_levels_dropdown.visible = self.rating_palette_area.visible = colors

    def _close_ratings(self, e):
        self.page.pop_dialog()
        self.refresh()

    def _rating_mode_changed(self, e):
        self.state.set_letter_pair_rating_mode(e.control.value)
        self._show_color_options()
        self.rating_dialog.update()

    def _rating_levels_changed(self, e):
        try:
            levels = int(e.control.value)
        except (TypeError, ValueError):
            return
        self.state.set_rating_color_levels(levels)
        self._rebuild_rating_palette()
        self.rating_palette_area.update()

    def _rebuild_rating_palette(self):
        rows = []
        colors = list(self.state.data.rating_color_hexes)
        grades = list(self.state.data.rating_color_grades)
        for i, (color, grade) in enumerate(zip(colors, grades)):
            color_field = ft.TextField(
                label=tr('Level {0} color', i + 1), value=color, expand=True, height=40, text_size=13, dense=True,
                on_blur=lambda e, idx=i: self._save_rating_color(idx, e.control),
                on_submit=lambda e, idx=i: self._save_rating_color(idx, e.control),
            color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))
            grade_field = ft.TextField(
                label=tr('Rating'), value=(compose('{0:.2f}', grade).rstrip("0").rstrip(".")), width=72, height=40, text_size=13, dense=True,
                on_blur=lambda e, idx=i: self._save_rating_grade(idx, e.control),
                on_submit=lambda e, idx=i: self._save_rating_grade(idx, e.control),
            color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))
            rows.append(panel(ft.Row([
                ft.Container(width=22, height=22, bgcolor=color, border_radius=11),
                color_field, grade_field,
            ], spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER), padding=10,
                col={"xs":12,"sm":6,"lg":4}))
        self.rating_palette_area.controls = rows

    def _save_rating_color(self, index, control):
        if not self.state.set_rating_color(index, control.value):
            control.value = self.state.data.rating_color_hexes[index]
            control.error_text = tr('Use a hex color like #F9A825')
        else:
            control.value = self.state.data.rating_color_hexes[index]
            control.error_text = None
        control.update()

    def _save_rating_grade(self, index, control):
        if not self.state.set_rating_color_grade(index, control.value):
            control.value = str(self.state.data.rating_color_grades[index])
            control.error_text = tr('Grade must be between 1 and 5')
        else:
            control.value = compose('{0:.2f}', self.state.data.rating_color_grades[index]).rstrip('0').rstrip('.')
            control.error_text = None
        control.update()

    def _open_filters(self, e=None):
        controls = []
        for target in (self.scheme_filter, self.status_filter, self.grade_sort):
            controls.append(ft.Dropdown(label=present(target.label), value=target.value, height=42, dense=True, text_size=13,
                color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                options=[ft.DropdownOption(o.key, present(o.text)) for o in target.options],
                on_select=lambda event, field=target: self._filter_selected(field, event.control.value)))
        self._filter_summary = ft.Column([
            ft.Text(present(self.progress_text.value), size=12, color=ft.Colors.ON_SURFACE_VARIANT),
            ft.Text(present(self.filter_average_text.value), size=12, color=ft.Colors.ON_SURFACE),
            ft.Text(present(self.overall_average_text.value), size=12, color=ft.Colors.ON_SURFACE_VARIANT),
        ], spacing=6, tight=True)
        self._filters_dialog = ft.AlertDialog(modal=True, scrollable=True, title=ft.Text(tr('Letter pair filters')),
            content=ft.Container(ft.Column([*controls, self._filter_summary], spacing=12, tight=True), width=300),
            actions=[ft.TextButton(tr('Reset filters'), on_click=self._reset_filters),
                     ft.FilledButton(tr('Done'), on_click=self._close_filters)])
        show_themed_dialog(self.page, self._filters_dialog, self.state.data.dark_mode, self.state.data.light_theme)

    def _filter_selected(self, field, value):
        field.value = value
        self._on_search_change(None)
        if self._filter_summary is not None:
            for text, source in zip(self._filter_summary.controls,
                                    (self.progress_text, self.filter_average_text, self.overall_average_text)):
                text.value = present(source.value)
            if self._filter_summary.page is not None: self._filter_summary.update()

    def _close_filters(self, e=None):
        if self._filters_dialog is not None:
            self.page.pop_dialog()
            self._filters_dialog = None

    def _reset_filters(self, e=None):
        self.scheme_filter.value, self.status_filter.value, self.grade_sort.value = '__all__', 'all', 'default'
        self._close_filters()
        self._on_search_change(None)

    def _compact_header(self):
        if self._compact_cells:
            return ft.Text(tr('Pair / mnemonic'), size=12, weight=ft.FontWeight.W_600,
                           color=ft.Colors.ON_SURFACE)
        return ft.Container(
            ft.Row([
                ft.Container(ft.Text(tr('Pair'), size=11, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE), width=48),
                ft.Container(ft.Text(tr('Word'), size=11, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE), expand=True),
                ft.Container(ft.Text(tr('Rating'), size=11, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE), width=122),
                ft.Container(ft.Text(tr('Status'), size=11, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE), width=72),
                ft.Container(ft.Text(tr('Active in'), size=11, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE), width=110),
            ], spacing=6), expand=True,
            padding=ft.Padding.symmetric(horizontal=6),
        )

    def _on_tab_change(self, e):
        self.selected_view = "stats" if int(e.control.selected_index or 0) == 1 else "dictionary"
        self.refresh()
        report_navigation(self)

    def refresh(self, update: bool = True):
        self._sync_filters()
        if self.selected_view == "stats":
            self.stats_scroll.controls = [self._build_stats_view()]
        else:
            self._refresh_dictionary()
        self._layout_viewport()
        if update and self.page is not None:
            self.update()

    def _sync_filters(self):
        selected_scheme = self.scheme_filter.value or "__all__"
        if selected_scheme != "__all__" and selected_scheme not in self.state.data.schemes:
            self.scheme_filter.value = "__all__"
        self.scheme_filter.options = [ft.DropdownOption("__all__", tr('All schemes'))] + [
            ft.DropdownOption(name, present(name)) for name in self.state.scheme_names
        ]

        status_options = [
            ft.DropdownOption("all", tr('All pairs')),
            ft.DropdownOption("active", tr('Active')),
            ft.DropdownOption("inactive", tr('Inactive')),
            ft.DropdownOption("missing", tr('Missing words')),
        ]
        if self.state.has_outdated_pair_ratings:
            status_options.append(ft.DropdownOption("update_grades", tr('Update grades')))
        self.status_filter.options = status_options
        if self.status_filter.value == "update_grades" and not self.state.has_outdated_pair_ratings:
            self.status_filter.value = "all"

        # Grade sorting is based on grades that actually exist in saved data,
        # not on the currently-selected presentation system. This preserves old
        # ratings when users switch between numerical/color/qualitative modes.
        stored_grades = sorted(
            {round(float(v), 6) for v in self.state.data.pair_ratings.values()},
            reverse=True,
        )
        grade_options = [
            ft.DropdownOption("default", tr('Default')),
            ft.DropdownOption("highest", tr('Highest first')),
            ft.DropdownOption("lowest", tr('Lowest first')),
            ft.DropdownOption("ungraded", tr('Ungraded')),
        ]
        grade_options += [
            ft.DropdownOption(f"grade:{grade}", present(compose('{0:g}', grade)))
            for grade in stored_grades
        ]
        self.grade_sort.options = grade_options
        valid_values = {"default", "highest", "lowest", "ungraded"}
        valid_values.update(f"grade:{grade}" for grade in stored_grades)
        if self.grade_sort.value not in valid_values:
            self.grade_sort.value = "default"

    def _base_rows(self):
        selected_scheme = self.scheme_filter.value or "__all__"
        if selected_scheme == "__all__":
            active_pairs = get_active_pairs(self.state.data.schemes)
            all_pairs = (
                set(active_pairs)
                | set(self.state.data.global_words)
                | set(self.state.data.pair_aliases)
                | set(self.state.data.pair_ratings)
            )
        else:
            active_pairs = get_active_pairs(
                {selected_scheme: self.state.data.schemes[selected_scheme]}
            )
            all_pairs = set(active_pairs)

        query = (self.search_field.value or "").strip()
        status = self.status_filter.value or "all"
        rows = []
        for pair in sorted(all_pairs):
            is_active = pair in active_pairs
            word = self.state.get_word(pair)
            if status == "active" and not is_active:
                continue
            if status == "inactive" and is_active:
                continue
            if status == "missing" and (not is_active or bool(word.strip())):
                continue
            if status == "update_grades" and not self.state.pair_rating_needs_update(pair):
                continue
            if query and not self._matches_search(pair, word, query):
                continue
            rows.append((pair, word, is_active, active_pairs.get(pair, [])))

        grade_mode = self.grade_sort.value or "default"
        if grade_mode == "ungraded":
            rows = [
                row for row in rows
                if row[1].strip() and self.state.get_pair_rating(row[0]) is None
            ]
        elif grade_mode.startswith("grade:"):
            try:
                target = float(grade_mode.split(":", 1)[1])
            except ValueError:
                target = None
            if target is not None:
                rows = [
                    row for row in rows
                    if self.state.get_pair_rating(row[0]) is not None
                    and abs(float(self.state.get_pair_rating(row[0])) - target) < 0.011
                ]
        elif grade_mode in {"highest", "lowest"}:
            reverse = grade_mode == "highest"
            rated = [r for r in rows if self.state.get_pair_rating(r[0]) is not None]
            unrated = [r for r in rows if self.state.get_pair_rating(r[0]) is None]
            rated.sort(
                key=lambda r: float(self.state.get_pair_rating(r[0])),
                reverse=reverse,
            )
            rows = rated + unrated
        return rows, active_pairs

    def open_word_progress(self):
        self.selected_view = "dictionary"
        self.tabbar.selected_index = 0
        self.scheme_filter.value = '__all__'
        counts = word_progress(self.state.data.global_words, get_active_pairs(self.state.data.schemes))
        self._show_missing(counts.done < counts.total)

    def _show_missing(self, missing):
        self.status_filter.value = 'missing' if missing else 'all'
        self.search_field.value = ''
        self.grade_sort.value = 'default'
        self.current_group = None

    def _toggle_missing(self, e):
        self._show_missing(self.status_filter.value != 'missing')
        self.refresh()

    def _show_progress(self):
        counts = self._counts
        remaining = counts.total - counts.done
        missing = self.status_filter.value == 'missing'
        self.missing_button.visible = missing or remaining > 0
        self.missing_button.content = tr('All pairs') if missing else tr('Missing words')
        self.progress_bar.value = counts.fraction
        if not counts.total:
            self.progress_text.value = tr('No active pairs')
        elif not remaining:
            self.progress_text.value = tr('{0}/{1} complete', counts.done, counts.total)
        elif self._viewport[0] < 500:
            self.progress_text.value = tr('{0}/{1} · {2} left', counts.done, counts.total, remaining)
        else:
            self.progress_text.value = tr('{0}/{1} complete · {2}% · {3} left',
                                          counts.done, counts.total, 100 * counts.done // counts.total, remaining)

    def _refresh_dictionary(self):
        rows, active_pairs = self._base_rows()
        query = (self.search_field.value or "").strip()

        self._counts = word_progress(self.state.data.global_words, active_pairs)
        self._show_progress()
        self._update_duplicate_warning()

        grouped_disabled = (
            bool(query)
            or (self.grade_sort.value or "default") != "default"
            or self.status_filter.value == "update_grades"
        )
        groups = sorted({pair[0].upper() for pair, *_ in rows if pair})
        self.available_groups = groups
        self._word_fields = []

        if grouped_disabled:
            page_rows = rows
            self.group_label.value = present(message('Filtered results') if rows else message('No matching pairs'))
            self.prev_group.disabled = True
            self.next_group.disabled = True
            self.count_text.value = tr('{0} matching across all letter groups', len(rows))
        elif not groups:
            self.current_group = None
            page_rows = []
            self.group_label.value = tr('No matching pairs')
            self.prev_group.disabled = True
            self.next_group.disabled = True
            self.count_text.value = tr('0 matching pairs')
        else:
            if self.current_group not in groups:
                self.current_group = groups[0]
            group_index = groups.index(self.current_group)
            page_rows = [row for row in rows if row[0].upper().startswith(self.current_group)]
            self.group_label.value = tr('{0} pairs', self.current_group)
            self.prev_group.disabled = group_index == 0
            self.next_group.disabled = group_index == len(groups) - 1
            self.count_text.value = tr('{0} total · {1} on this page', len(rows), len(page_rows))

        filter_avg, filter_n = self._average_for_rows(page_rows)
        overall_rows = [
            (pair, word, True, [])
            for pair, word in self.state.data.global_words.items()
            if word.strip()
        ]
        overall_avg, overall_n = self._average_for_rows(overall_rows)
        self.filter_average_text.value = (
            present(message('Filtered rating average: {0:.2f} ({1} rated)', filter_avg, filter_n) if filter_avg is not None else message('Filtered rating average: —'))
        )
        self.overall_average_text.value = (
            present(message('Overall rating average: {0:.2f} ({1} rated)', overall_avg, overall_n) if overall_avg is not None else message('Overall rating average: —'))
        )

        cells = [self._build_compact_row(*row) for row in page_rows]
        self.table_header.controls = [self._compact_header() for _ in range(self._table_columns)]
        if self._table_columns == 2:
            split_at = (len(cells) + 1) // 2
            left, right = cells[:split_at], cells[split_at:]
            visual_rows = [
                ft.Row([left[i], right[i] if i < len(right) else ft.Container(expand=True)],
                       spacing=16, vertical_alignment=ft.CrossAxisAlignment.CENTER)
                for i in range(split_at)
            ]
        else:
            for cell in cells:
                cell.expand = False
            visual_rows = cells
        if not visual_rows and self.status_filter.value == 'missing' and self._counts.total and self._counts.fraction == 1:
            self.group_label.value = tr('All words added')
            self.count_text.value = ''
            visual_rows = [ft.Container(ft.Row([
                ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE, color=ft.Colors.PRIMARY),
                ft.Text(tr('Every active pair has a word.'), expand=True, color=ft.Colors.ON_SURFACE),
            ]), padding=12, bgcolor=ft.Colors.PRIMARY_CONTAINER, border_radius=10)]
        self.rows_view.controls = visual_rows or [
            ft.Container(ft.Text(tr('No matching letter pairs.'), color=ft.Colors.ON_SURFACE_VARIANT), padding=16)
        ]

    def _average_for_rows(self, items):
        values = []
        for pair, word, *_ in items:
            rating = self.state.get_pair_rating(pair)
            if word.strip() and rating is not None:
                values.append(float(rating))
        return (sum(values) / len(values), len(values)) if values else (None, 0)

    def _pair_search_match(self, value: str, query: str) -> bool:
        value = (value or "").upper()
        q = (query or "").upper()
        if not q:
            return True
        if q.endswith("-") and len(q) > 1:
            return value.startswith(q[:-1])
        if q.startswith("-") and len(q) > 1:
            return value.endswith(q[1:])
        if len(q) == 1:
            return value.startswith(q)
        return value == q

    def _matches_search(self, pair: str, word: str, query: str) -> bool:
        pair_match = False
        word_match = False
        if self.search_pairs.value:
            display = self.state.get_pair_display(pair)
            pair_match = (
                self._pair_search_match(pair, query)
                or self._pair_search_match(display, query)
            )
        if self.search_words.value:
            word_match = query.casefold() in word.casefold()
        return pair_match or word_match

    def _rating_control(self, pair: str, word: str):
        has_word = bool((word or "").strip())
        mode = self.state.data.letter_pair_rating_mode
        rating = self.state.get_pair_rating(pair)

        # A pair without a mnemonic cannot be graded yet. Render a simple
        # placeholder instead of disabled interactive controls. In current
        # Flet, GestureDetector must have at least one gesture handler, so a
        # handler-less disabled detector causes the red runtime error seen on web.
        if not has_word:
            return ft.Container(
                ft.Text("—", size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                width=118,
                alignment=ft.Alignment.CENTER_LEFT,
            )

        if mode == "colors":
            grades = list(self.state.data.rating_color_grades)
            closest_grade = (
                min(grades, key=lambda grade: abs(float(rating) - float(grade)))
                if rating is not None and grades else None
            )
            controls = []
            for color, grade in zip(self.state.data.rating_color_hexes, grades):
                selected = (
                    closest_grade is not None
                    and abs(float(grade) - float(closest_grade)) < 0.001
                )
                controls.append(
                    ft.GestureDetector(
                        content=ft.Container(
                            width=17,
                            height=17,
                            bgcolor=color,
                            border_radius=9,
                            opacity=1.0,
                            border=(
                                ft.Border.all(2, ft.Colors.ON_SURFACE)
                                if selected else None
                            ),
                            tooltip=tr('Grade {0:g}', grade),
                        ),
                        on_tap=lambda e, p=pair, g=grade: self._rating_changed(p, g),
                    )
                )
            controls.append(
                ft.IconButton(
                    ft.Icons.RESTART_ALT,
                    icon_size=16, width=28, height=28,
                    tooltip=tr('Ungraded'),
                    disabled=False,
                    on_click=lambda e, p=pair: self._rating_changed(p, None),
                )
            )
            return ft.Row(controls, spacing=1, width=118)

        if mode == "qualitative":
            value = "__none__"
            if rating is not None:
                value = message('bad') if rating < 2 else (message('mid') if rating < 4 else message('good'))
            return ft.Dropdown(
                width=104, height=32, text_size=12,
                dense=True, content_padding=ft.Padding.symmetric(horizontal=8, vertical=0),
                value=value,
                disabled=not has_word,
                options=[
                    ft.DropdownOption("__none__", "—"),
                    ft.DropdownOption(message('bad'), tr('Bad')),
                    ft.DropdownOption(message('mid'), tr('Mid')),
                    ft.DropdownOption(message('good'), tr('Good')),
                ],
                on_select=lambda e, p=pair: self._rating_changed(
                    p, {"bad": 1, "mid": 3, "good": 5}.get(e.control.value)
                ),
            color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))

        value = "__none__" if rating is None else str(int(round(float(rating))))
        return ft.Dropdown(
            width=84, height=32, text_size=12,
            dense=True, content_padding=ft.Padding.symmetric(horizontal=8, vertical=0),
            value=value,
            disabled=not has_word,
            options=[ft.DropdownOption("__none__", "—")]
            + [ft.DropdownOption(str(i), present(str(i))) for i in range(1, 6)],
            on_select=lambda e, p=pair: self._rating_changed(p, e.control.value),
        color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))

    def _rating_changed(self, pair: str, value):
        self.state.set_pair_rating(pair, value)
        self.refresh()

    def _build_compact_row(self, pair: str, word: str, is_active: bool, sources: list[str]):
        field = ft.TextField(
            value=word,
            dense=True,
            height=32,
            text_size=12,
            content_padding=ft.Padding.symmetric(horizontal=0, vertical=3),
            border=ft.InputBorder.UNDERLINE,
            expand=True,
            on_change=lambda e, p=pair: self._word_changed(p, e.control.value),
            on_blur=lambda e, p=pair: self._word_committed(p, e.control.value),
            data=pair, key='word_' + pair, on_submit=self._word_submitted,
        color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))
        self._word_fields.append(field)

        display_pair = self.state.get_pair_display(pair)
        if self._editing_alias_pair == pair:
            pair_label = ft.Container(
                ft.TextField(
                    value=display_pair,
                    width=46,
                    dense=True,
                    autofocus=True,
                    max_length=8,
                    capitalization=ft.TextCapitalization.CHARACTERS,
                    tooltip=tr('Underlying pair: {0}', pair),
                    on_blur=lambda e, p=pair: self._save_pair_alias_inline(p, e.control.value),
                    on_submit=lambda e, p=pair: self._save_pair_alias_inline(p, e.control.value),
                color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT)),
                width=48,
            )
        else:
            pair_label = ft.GestureDetector(
                content=ft.Container(
                    ft.Text(
                        present(display_pair),
                        size=12,
                        weight=ft.FontWeight.BOLD,
                        tooltip=tr('Underlying pair: {0}', pair),
                    color=ft.Colors.ON_SURFACE),
                    width=48,
                ),
                on_double_tap=lambda e, p=pair: self._edit_pair_alias(p),
            )

        status_chip = ft.Container(
            content=ft.Text(
                present(message('Active') if is_active else message('Inactive')), size=10, color=ft.Colors.ON_PRIMARY_CONTAINER if is_active else ft.Colors.ON_SURFACE_VARIANT
            ),
            bgcolor=ft.Colors.PRIMARY_CONTAINER if is_active else ft.Colors.SURFACE_CONTAINER_HIGHEST,
            padding=ft.Padding.symmetric(horizontal=6, vertical=1),
            border_radius=12,
        )
        sources_text = ft.Text(
            present(join_text(', ', sources)), size=10, max_lines=2,
            overflow=ft.TextOverflow.ELLIPSIS, color=ft.Colors.ON_SURFACE_VARIANT,
            tooltip=present(join_text(', ', sources) or message('Not active in a scheme')),
        )
        rating = self._rating_control(pair, word)
        if self._compact_cells:
            body = ft.Column([
                ft.Row([pair_label, ft.Container(field, expand=True)], spacing=8),
                ft.Row([ft.Container(rating, width=122), status_chip,
                        ft.Container(sources_text, expand=True)], spacing=8),
            ], spacing=3)
        else:
            body = ft.Row([
                pair_label, ft.Container(field, expand=True),
                ft.Container(rating, width=122),
                ft.Container(status_chip, width=72),
                ft.Container(sources_text, width=110),
            ], vertical_alignment=ft.CrossAxisAlignment.CENTER, spacing=6)
        return ft.Container(
            expand=True, content=present(body),
            padding=ft.Padding.symmetric(horizontal=6, vertical=3),
            border=ft.Border.only(bottom=ft.BorderSide(1, ft.Colors.OUTLINE_VARIANT)),
            bgcolor=None if is_active else ft.Colors.SURFACE_CONTAINER_LOW,
            opacity=1.0 if is_active else 0.75,
        )

    def _scheme_letters(self, scheme):
        return sorted({
            (letter or "").strip().upper()
            for category in (scheme.corners, scheme.edges)
            for letter in category.stickers.values()
            if (letter or "").strip() and (letter or "").strip().upper() != "BUFFER"
        }, key=self._letter_sort_key)

    @staticmethod
    def _letter_sort_key(letter: str):
        """Stable alphabetic ordering with Danish Æ/Ø/Å after Z.

        Other characters fall back to Unicode/casefold ordering, so custom
        alphabets remain deterministic without needing browser locale support.
        """
        order = "ABCDEFGHIJKLMNOPQRSTUVWXYZÆØÅ"
        upper = (letter or "").upper()
        if upper in order:
            return (0, order.index(upper))
        return (1, upper.casefold())

    @staticmethod
    def _mnemonic_length(word: str) -> int:
        # Spaces and punctuation do not inflate the statistic. Unicode letters
        # and digits (including Æ/Ø/Å) count naturally through isalnum().
        return sum(1 for ch in (word or "") if ch.isalnum())

    def _toggle_length_sort(self, e):
        self.word_length_sort = (
            "length_asc" if self.word_length_sort == "length_desc" else "length_desc"
        )
        self.refresh()

    def _toggle_alpha_sort(self, e):
        self.word_length_sort = (
            "alpha_desc" if self.word_length_sort == "alpha_asc" else "alpha_asc"
        )
        self.refresh()

    def _rank_rows_two_columns(self, items, row_builder):
        if not items:
            return ft.Text(tr('No data yet.'), color=ft.Colors.ON_SURFACE_VARIANT)
        cells = [row_builder(index, item) for index, item in enumerate(items, start=1)]
        split_at = (len(cells) + 1) // 2
        left = ft.Column(cells[:split_at], spacing=1, expand=True)
        right = ft.Column(cells[split_at:], spacing=1, expand=True)
        return ft.Row(
            [left, ft.VerticalDivider(width=12), right],
            spacing=4,
            vertical_alignment=ft.CrossAxisAlignment.START,
        )

    def _choose_stats_scheme(self, e):
        self.state.switch_scheme(e.control.value)
        # The mounted dictionary also refreshes on state changes.
        if self._stats_scheme_name != self.state.data.active_scheme:
            self.refresh()
        else:
            sync_picker(self.stats_scheme, self.state)

    def _build_stats_view(self):
        scheme = self.state.active_scheme
        self._stats_scheme_name = self.state.data.active_scheme
        sync_picker(self.stats_scheme, self.state)
        if scheme is None:
            return ft.Column([
                self.stats_scheme,
                ft.Text(tr('Stats'), size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
                ft.Text(tr('Create or select a letter scheme to see letter statistics.'), color=ft.Colors.ON_SURFACE_VARIANT),
            ], spacing=10)

        scheme_letters = self._scheme_letters(scheme)

        # --- Average quality rating by scheme letter -----------------------
        by_letter_rating = {letter: [] for letter in scheme_letters}
        for pair, word in self.state.data.global_words.items():
            if not word.strip():
                continue
            rating = self.state.get_pair_rating(pair)
            if rating is None:
                continue
            canonical = (pair or "").upper()
            for letter in scheme_letters:
                if letter in canonical:
                    by_letter_rating[letter].append(float(rating))

        rating_ranked = []
        for letter in scheme_letters:
            values = by_letter_rating.get(letter, [])
            avg = (sum(values) / len(values)) if values else None
            rating_ranked.append((letter, avg, len(values)))
        rating_ranked.sort(
            key=lambda item: (
                item[1] is None,
                -(item[1] or 0),
                self._letter_sort_key(item[0]),
            )
        )

        def rating_row(index, item):
            letter, avg, count = item
            return ft.Container(
                content=ft.Row([
                    ft.Text(present(compose('{0}.', index)), width=28, size=11, color=ft.Colors.ON_SURFACE_VARIANT),
                    ft.Text(present(letter), width=36, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
                    ft.Text(present(compose('{0:.2f}', avg) if avg is not None else '—'), width=48, color=ft.Colors.ON_SURFACE),
                    ft.Text(present(compose('{0}', count) if count else '—'), size=11, color=ft.Colors.ON_SURFACE_VARIANT),
                ], spacing=4),
                padding=ft.Padding.symmetric(horizontal=4, vertical=1),
            )

        # --- Average mnemonic-word length by scheme letter -----------------
        by_letter_length = {letter: [] for letter in scheme_letters}
        for pair, word in self.state.data.global_words.items():
            clean = (word or "").strip()
            if not clean:
                continue
            canonical = (pair or "").upper()
            length = self._mnemonic_length(clean)
            for letter in scheme_letters:
                if letter in canonical:
                    by_letter_length[letter].append(length)

        length_rows = []
        for letter in scheme_letters:
            values = by_letter_length.get(letter, [])
            avg = (sum(values) / len(values)) if values else None
            length_rows.append((letter, avg, len(values)))

        if self.word_length_sort == "length_desc":
            length_rows.sort(key=lambda x: (x[1] is None, -(x[1] or 0), self._letter_sort_key(x[0])))
        elif self.word_length_sort == "length_asc":
            length_rows.sort(key=lambda x: (x[1] is None, x[1] if x[1] is not None else 0, self._letter_sort_key(x[0])))
        elif self.word_length_sort == "alpha_desc":
            length_rows.sort(key=lambda x: self._letter_sort_key(x[0]), reverse=True)
        else:  # alpha_asc
            length_rows.sort(key=lambda x: self._letter_sort_key(x[0]))

        def length_row(index, item):
            letter, avg, count = item
            return ft.Container(
                content=ft.Row([
                    ft.Text(present(compose('{0}.', index)), width=28, size=11, color=ft.Colors.ON_SURFACE_VARIANT),
                    ft.Text(present(letter), width=36, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
                    ft.Text(present(compose('{0:.2f}', avg) if avg is not None else '—'), width=48, color=ft.Colors.ON_SURFACE),
                    ft.Text(present(compose('{0}', count) if count else '—'), size=11, color=ft.Colors.ON_SURFACE_VARIANT),
                ], spacing=4),
                padding=ft.Padding.symmetric(horizontal=4, vertical=1),
            )

        length_label = message('Length ↓') if self.word_length_sort == "length_desc" else message('Length ↑')
        alpha_label = message('Alphabetical Z–A') if self.word_length_sort == "alpha_desc" else message('Alphabetical A–Z')
        if self.word_length_sort.startswith("alpha"):
            # Keep the inactive length button's label showing its default direction.
            length_label = message('Length ↓')
        if self.word_length_sort.startswith("length"):
            alpha_label = message('Alphabetical A–Z')

        rating_section = ft.Container(
            content=ft.Column([
                ft.Text(tr('Letter ratings'), weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
                ft.Text(
                    tr('All letters used in the active scheme, ranked by average pair rating.'),
                    size=11, color=ft.Colors.ON_SURFACE_VARIANT,
                ),
                self._rank_rows_two_columns(rating_ranked, rating_row),
            ], spacing=4),
            expand=True,
            padding=ft.Padding.all(8),
            border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
            border_radius=8,
        )

        length_section = ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Text(tr('Average mnemonic length'), weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
                    ft.OutlinedButton(present(length_label), on_click=self._toggle_length_sort),
                    ft.OutlinedButton(present(alpha_label), on_click=self._toggle_alpha_sort),
                ], wrap=True, spacing=6),
                ft.Text(
                    tr('Average letters/numbers in mnemonic words for pairs containing each scheme letter.'),
                    size=11, color=ft.Colors.ON_SURFACE_VARIANT,
                ),
                self._rank_rows_two_columns(length_rows, length_row),
            ], spacing=4),
            expand=True,
            padding=ft.Padding.all(8),
            border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
            border_radius=8,
        )

        width = self._viewport[0]
        if width >= 900:
            sections = ft.Row([rating_section, length_section], spacing=12,
                              vertical_alignment=ft.CrossAxisAlignment.START)
        else:
            for section in (rating_section, length_section):
                section.expand = False
                section.width = width
            sections = ft.Column([rating_section, length_section], spacing=12)
        return ft.Column([
            self.stats_scheme,
            sections,
        ], spacing=12, width=width)

    def _edit_pair_alias(self, pair: str):
        self._editing_alias_pair = pair
        self.refresh()

    def _save_pair_alias_inline(self, pair: str, value: str):
        if self._editing_alias_pair != pair:
            return
        self._editing_alias_pair = None
        self.state.set_pair_alias(pair, (value or "").upper())
        self.refresh()


    def _word_committed(self, pair: str, value: str):
        # Save one final time and rebuild the row so the Rating control appears
        # immediately when a mnemonic has been entered (or disappears again if
        # the word was cleared).  We intentionally do not rebuild on every
        # keystroke, which keeps browser typing responsive.
        self.state.set_word(pair, value)
        self.refresh()

    async def _word_submitted(self, e):
        pair = e.control.data
        self.state.set_word(pair, e.control.value)
        self.refresh()
        # A completed word disappears from Missing words. Advance to the
        # next gap, including the first field of a newly displayed group.
        visible = [field.data for field in self._word_fields]
        if pair in visible:
            index = visible.index(pair) + 1
        elif self.status_filter.value == 'missing':
            index = next((i for i, key in enumerate(visible) if key > pair), 0)
        else:
            return
        if index < len(visible):
            await self._word_fields[index].focus()

    def _word_changed(self, pair: str, value: str):
        self.state.set_word(pair, value)
        self._update_duplicate_warning()
        self._refresh_average_labels_only()
        # Only sizing/labels change during typing; keep the current fields
        # mounted and preserve their focus while counters or warnings update.
        self._layout_viewport()
        if self.page is not None:
            self.update()

    def _refresh_average_labels_only(self):
        rows, active_pairs = self._base_rows()
        query = (self.search_field.value or "").strip()
        if (
            query
            or (self.grade_sort.value or "default") != "default"
            or self.status_filter.value == "update_grades"
        ):
            page_rows = rows
        elif self.current_group:
            page_rows = [r for r in rows if r[0].upper().startswith(self.current_group)]
        else:
            page_rows = rows

        self._counts = word_progress(self.state.data.global_words, active_pairs)
        self._show_progress()

        avg, n = self._average_for_rows(page_rows)
        overall_rows = [
            (pair, word, True, [])
            for pair, word in self.state.data.global_words.items()
            if word.strip()
        ]
        oavg, on = self._average_for_rows(overall_rows)
        self.filter_average_text.value = (
            present(message('Filtered rating average: {0:.2f} ({1} rated)', avg, n) if avg is not None else message('Filtered rating average: —'))
        )
        self.overall_average_text.value = (
            present(message('Overall rating average: {0:.2f} ({1} rated)', oavg, on) if oavg is not None else message('Overall rating average: —'))
        )

    def _update_duplicate_warning(self):
        by_word = {}
        for pair, word in self.state.data.global_words.items():
            clean = word.strip()
            if clean:
                by_word.setdefault(clean.casefold(), []).append((pair, clean))
        duplicates = [items for items in by_word.values() if len(items) > 1]
        if duplicates:
            examples = []
            for items in sorted(duplicates, key=lambda x: x[0][1].casefold())[:4]:
                shown_pairs = join_text(', ', (self.state.get_pair_display(pair) for pair, _ in items))
                examples.append(compose('{0}: {1}', items[0][1], shown_pairs))
            more = " …" if len(duplicates) > 4 else ""
            self.duplicate_warning.value = (
                present(message('⚠ Duplicate mnemonic words — ') + '; '.join(examples) + more)
            )
        else:
            self.duplicate_warning.value = ""

    def _previous_group(self, e):
        if not self.available_groups or self.current_group not in self.available_groups:
            return
        idx = self.available_groups.index(self.current_group)
        if idx > 0:
            self.current_group = self.available_groups[idx - 1]
            self.refresh()

    def _next_group(self, e):
        if not self.available_groups or self.current_group not in self.available_groups:
            return
        idx = self.available_groups.index(self.current_group)
        if idx + 1 < len(self.available_groups):
            self.current_group = self.available_groups[idx + 1]
            self.refresh()

    def _on_search_mode_change(self, e):
        if not self.search_pairs.value and not self.search_words.value:
            e.control.value = True
        self.search_field.hint_text = (
            present(message('Search pair or word...') if self.search_words.value else message('Search letter pairs (AC, A-, -S)...'))
        )
        self.current_group = None
        self.refresh()

    def _on_search_change(self, e):
        self.current_group = None
        self.refresh()
