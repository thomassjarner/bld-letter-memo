from core.messages import message, compose
from ui.language import present, tr
from ui.routes import report_navigation
import flet as ft
from ui.theme_colors import ThemeAwarePage, show_themed_dialog

from core.cube_definitions import CATEGORY_PIECES, CATEGORY_STICKER_ORDER
from core.tracer import STANDARD_CORNER_PRIORITY, STANDARD_EDGE_PRIORITY
from ui.components.buffer_picker import build_buffer_picker
from ui.components.sticker_grid import build_sticker_grid
from ui.components.cube_net import CUBE_STICKER_ORDER, build_cube_net
from ui.state import AppState
from ui.design import icon_action, page_heading, eyebrow


COLOR_LABELS = {
    "W": message('White'),
    "Y": message('Yellow'),
    "G": message('Green'),
    "B": message('Blue'),
    "R": message('Red'),
    "O": message('Orange'),
}
OPPOSITE = {"W": "Y", "Y": "W", "G": "B", "B": "G", "R": "O", "O": "R"}


@ft.control
class LetterSchemesPage(ThemeAwarePage, ft.Column):
    @property
    def state(self):
        # BaseControl.data is a Flet skip_field(), so Python-only AppState
        # never enters the browser serialization protocol.
        return self.data


    def init(self):
        self.expand = True
        self.spacing = 0
        # Edges first is only a UI/data-entry preference. It does not affect
        # memo/execution order.
        self.selected_category = message('edges')
        self._last_letter_category = message('edges')
        self._viewport = (1400.0, 760.0)
        self._layout_wide = True
        self._layout_key = None
        self._cube_editor = None
        self._cards_editor = None
        self.editor_dropdown = ft.Dropdown(
            label=tr('Editor'), width=170, height=44, dense=True,
            value=self.state.data.letter_scheme_editor,
            options=[ft.DropdownOption("cards", tr('Face cards')), ft.DropdownOption("cube", tr('2D cube'))],
            on_select=self._on_editor_change,
            color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT),
        )
        self.new_scheme_field = ft.TextField(hint_text=tr('New scheme name'), width=144, dense=True, on_submit=self._create_scheme, color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))
        self.new_scheme_field.height = 36
        self.first_scheme_field = ft.TextField(
            label=tr('Scheme name'), hint_text=tr('e.g. My BLD scheme'), width=260, height=44, dense=True,
            on_submit=self._create_first_scheme, color=ft.Colors.ON_SURFACE,
            label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT),
            hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT),
        )
        self.rename_field = ft.TextField(hint_text=tr('Rename active scheme'), width=170, dense=True, on_submit=self._rename_scheme, color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))
        self.scheme_list_view = ft.ListView(expand=True, spacing=2, scroll=ft.ScrollMode.AUTO)
        # Keep one scrollable body control mounted for the lifetime of the
        # page. Replacing the whole Column on every setting change reset its
        # scroll position to the top, which made Advanced settings painful to
        # edit. Updating its controls in place preserves the viewport.
        self.body_scroll = ft.ListView(
            expand=True,
            spacing=8,
            padding=ft.Padding.all(10),
            scroll=ft.ScrollMode.ALWAYS,
        )
        self.settings_message = ft.Text("", size=12, color=ft.Colors.ERROR)
        self._advanced_expanded = False
        self._category_advanced_expanded = {"corners": False, "edges": False}
        self.preference_section = "general"
        self._sticker_fields = {}
        self._sticker_order = []
        self._focused_sticker = None
        self._rename_dialog = None
        self.rename_field.on_submit = self._confirm_rename
        self._standard_heading = page_heading(message('Letter Schemes'), message('Map stickers to letters and tune the way you trace a cube.'), message('01 / Foundation'))
        self._editor_heading = ft.Container(
            ft.Text(tr('Letter Schemes'), size=24, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE),
            height=38, padding=ft.Padding.only(bottom=6),
        )
        self._buffer_pickers = {}
        self._buffer_toolbar = None
        self._category_tabs = None
        self.controls = [self._standard_heading, self._build_layout()]
        self.refresh(update=False)

    # ---- layout -------------------------------------------------------------

    def _build_layout(self) -> ft.Control:
        self.sidebar = ft.Container(
            width=216,
            padding=12,
            bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
            border_radius=10,
            border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
            content=ft.Column(
                [
                    eyebrow(message('Your schemes')),
                    ft.Row([self.new_scheme_field, ft.IconButton(ft.Icons.ADD, width=36, height=36,
                                                               icon_size=18, on_click=self._create_scheme,
                                                               tooltip=tr('Create scheme'))], spacing=6),
                    ft.Divider(),
                    self.scheme_list_view,
                ],
                spacing=6,
                alignment=ft.MainAxisAlignment.START,
            ),
        )
        # Put the ListView directly in the bounded Row. This avoids the
        # static-web layout bug where an expanding ListView nested inside an
        # expanding Container never receives a usable scroll viewport.
        return ft.Row(
            [self.sidebar, self.body_scroll],
            expand=True,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        )

    def set_viewport(self, width, height):
        width, height = max(280.0, float(width)), max(300.0, float(height))
        self._viewport = (width, height)
        self.width, self.height = width, height
        wide = width >= 760
        show_sidebar = bool(self.state.scheme_names)
        workspace_height = height - self._editor_heading.height
        self.sidebar.visible = show_sidebar
        self.sidebar.width = 216 if wide else width
        self.sidebar.height = workspace_height if wide else 188
        self.sidebar.content.height = max(1, self.sidebar.height - 26)
        layout_key = (wide, show_sidebar)
        if layout_key != self._layout_key:
            children = [self.sidebar, self.body_scroll] if show_sidebar else [self.body_scroll]
            self.controls[1] = (ft.Row(children, expand=True,
                                      vertical_alignment=ft.CrossAxisAlignment.STRETCH) if wide else
                                ft.Column(children, expand=True, spacing=12))
            self._layout_key = layout_key
        self._layout_wide = wide
        self.body_scroll.width = width - 226 if wide and show_sidebar else width
        self.first_scheme_field.width = min(260, self.body_scroll.width - 56)
        compact = self._category_tabs is not None
        self.controls[0] = self._editor_heading
        self.body_scroll.spacing = 6 if compact else 8
        self.rename_field.height = 36 if compact else None
        self.editor_dropdown.height = 40 if compact else 44
        if self._category_tabs is not None:
            self._category_tabs.height = self._category_tabs.content.height = 40
        if self._buffer_toolbar is not None:
            inner_width = self.body_scroll.width - 20
            count = len(self._buffer_pickers) + 1
            wrap = count == 3 and inner_width < 312
            slots = 2 if wrap else count
            slot_width = (inner_width - 12 * (slots - 1)) / slots
            self.editor_dropdown.width = min(170, slot_width)
            self._buffer_toolbar.wrap, self._buffer_toolbar.height = wrap, 84 if wrap else 40
            for picker in self._buffer_pickers.values():
                picker.height, picker.dense = 40, True
                picker.width = min(230, slot_width)
        body_height = max(1, workspace_height - (200 if not wide and show_sidebar else 0))
        self.controls[1].height = workspace_height
        self.body_scroll.height = body_height
        # Both empty setup and existing editors need a real, bounded viewport.
        editor = self._cube_editor if self._cube_editor is not None else self._cards_editor
        if editor is not None:
            overhead = 36 + 40 + self._buffer_toolbar.height + 20 + 4 * self.body_scroll.spacing + editor.extra_height + 18
            editor.set_viewport(self.body_scroll.width - 20, body_height - overhead)

    # ---- refresh ------------------------------------------------------------

    def refresh(self, update: bool = True):
        self._refresh_scheme_list()
        self._refresh_body()
        if update:
            self.update()

    def _refresh_scheme_list(self):
        active = self.state.active_scheme
        self.scheme_list_view.controls = []
        for name in self.state.scheme_names:
            is_active = active is not None and active.name == name
            self.scheme_list_view.controls.append(
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Text(present(name), weight=ft.FontWeight.BOLD if is_active else ft.FontWeight.NORMAL, expand=True, color=ft.Colors.ON_SURFACE),
                            icon_action(ft.Icons.CONTENT_COPY, message('Duplicate scheme'), lambda e, n=name: self._duplicate_scheme(n), size=32),
                            icon_action(ft.Icons.DELETE_OUTLINE, message('Delete scheme'), lambda e, n=name: self._delete_scheme(n), size=32),
                        ],
                        spacing=0,
                    ),
                    padding=ft.Padding.symmetric(horizontal=7, vertical=4),
                    border_radius=6,
                    bgcolor=ft.Colors.PRIMARY_CONTAINER if is_active else None,
                    on_click=lambda e, n=name: self._switch_scheme(n),
                )
            )

    def _refresh_body(self):
        scheme = self.state.active_scheme
        self._cube_editor = None
        self._cards_editor = None
        self._buffer_pickers = {}
        self._buffer_toolbar = None
        self._category_tabs = None
        self.editor_dropdown.value = self.state.data.letter_scheme_editor
        if scheme is None:
            self._sticker_fields, self._sticker_order = {}, []
            self._focused_sticker = None
            self.body_scroll.controls = [ft.Container(
                ft.Column([
                    ft.Text(present(message('Create your first letter scheme') if not self.state.scheme_names else message('Choose or create a letter scheme')),
                            size=19, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE),
                    ft.Text(tr('Name your scheme, then choose your buffers and assign letters.'), size=12,
                            color=ft.Colors.ON_SURFACE_VARIANT),
                    ft.Row([self.first_scheme_field,
                            ft.FilledButton(tr('Create scheme'), height=44, tooltip=tr('Create letter scheme'),
                                            on_click=self._create_first_scheme)], wrap=True, spacing=8, run_spacing=8),
                ], spacing=12, tight=True), padding=16, border_radius=10,
                bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
            )]
            self.set_viewport(*self._viewport)
            return

        cube_mode = self.state.data.letter_scheme_editor == "cube"
        tab_index = int(self.selected_category == "preferences") if cube_mode else {"edges": 0, "corners": 1, "preferences": 2}[self.selected_category]
        tabs = ft.Tabs(
            length=2 if cube_mode else 3,
            selected_index=tab_index,
            on_change=self._on_tab_change,
            content=ft.TabBar(
                tabs=[ft.Tab(label=tr('All stickers')), ft.Tab(label=tr('Preferences'))] if cube_mode else [
                    ft.Tab(label=tr('Edges')),
                    ft.Tab(label=tr('Corners')),
                    ft.Tab(label=tr('Preferences')),
                ]
            ),
        )
        self._category_tabs = tabs

        common = [
            ft.Row(
                [
                    ft.Text(present(scheme.name), size=16, weight=ft.FontWeight.BOLD,
                            color=ft.Colors.ON_SURFACE, expand=True,
                            max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, tooltip=present(scheme.name)),
                    ft.TextButton(tr('Rename'), icon=ft.Icons.EDIT_OUTLINED, height=32,
                                  on_click=self._open_rename),
                ], height=36
            ),
            tabs,
        ]

        if self.selected_category == "preferences":
            self._sticker_fields = {}
            self._sticker_order = []
            self.body_scroll.controls = common + [
                self._build_preferences(scheme),
                self.settings_message,
            ]
            self.set_viewport(*self._viewport)
            return

        categories = (message('edges'), message('corners')) if cube_mode else (self.selected_category,)
        for category in categories:
            picker = build_buffer_picker(category, getattr(scheme, category).buffer_sticker,
                                         lambda sticker, c=category: self._set_buffer(sticker, c))
            picker.label = present(message('Edge buffer') if category == 'edges' else message('Corner buffer'))
            picker.tooltip = tr('Choose the exact {0} tracing buffer sticker', message(category[:-1]))
            self._buffer_pickers[category] = picker
        self._buffer_toolbar = ft.Row([*self._buffer_pickers.values(), self.editor_dropdown], spacing=12, run_spacing=4)

        self._sticker_fields = {}
        if self.state.data.letter_scheme_editor == "cube":
            self._cube_editor = build_cube_net(
                "both", scheme, self._set_letter,
                on_field_focus=self._on_sticker_focus, field_registry=self._sticker_fields,
                width=(self._viewport[0] - 246 if self._layout_wide else self._viewport[0] - 20),
            )
            grid = self._cube_editor
        else:
            self._cards_editor = build_sticker_grid(
                self.selected_category, getattr(scheme, self.selected_category), self._set_letter,
                on_field_focus=self._on_sticker_focus,
                field_registry=self._sticker_fields,
                scheme=scheme,
                width=(self._viewport[0] - 246 if self._layout_wide else self._viewport[0] - 20),
            )
            grid = self._cards_editor
        order = CUBE_STICKER_ORDER if cube_mode else CATEGORY_STICKER_ORDER[self.selected_category]
        self._sticker_order = [s for s in order if s in self._sticker_fields]

        self.body_scroll.controls = common + [
            self._buffer_toolbar,
            ft.Container(content=present(grid)),
            self.settings_message,
        ]
        self.set_viewport(*self._viewport)

    def _build_orientation_settings(self, scheme):
        front_options = [c for c in COLOR_LABELS if c not in {scheme.memo_up, OPPOSITE[scheme.memo_up]}]
        if scheme.memo_front not in front_options:
            # Old/invalid data should never strand the UI.
            front_options = [c for c in COLOR_LABELS if c not in {scheme.memo_up, OPPOSITE[scheme.memo_up]}]

        up = ft.Dropdown(
            label=tr('Top color'),
            width=150,
            value=scheme.memo_up,
            options=[ft.DropdownOption(c, present(COLOR_LABELS[c])) for c in COLOR_LABELS],
            on_select=self._orientation_up_changed,
        color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))
        front = ft.Dropdown(
            label=tr('Front color'),
            width=150,
            value=scheme.memo_front if scheme.memo_front in front_options else front_options[0],
            options=[ft.DropdownOption(c, present(COLOR_LABELS[c])) for c in front_options],
            on_select=self._orientation_front_changed,
        color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))
        return ft.Row([
            ft.Text(tr('Memo orientation'), weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
            up,
            front,
        ], wrap=True)

    def _build_preferences(self, scheme):
        nav = ft.Row(
            [
                ft.OutlinedButton(
                    tr('General'),
                    icon=ft.Icons.TUNE,
                    on_click=lambda e: self._set_preference_section("general"),
                    disabled=self.preference_section == "general",
                ),
                ft.OutlinedButton(
                    tr('Corners tracing'),
                    on_click=lambda e: self._set_preference_section(message('corners')),
                    disabled=self.preference_section == "corners",
                ),
                ft.OutlinedButton(
                    tr('Edges tracing'),
                    on_click=lambda e: self._set_preference_section(message('edges')),
                    disabled=self.preference_section == "edges",
                ),
            ],
            wrap=True,
        )

        if self.preference_section == "general":
            memo_field = ft.TextField(
                label=tr('Memo'), hint_text="CE", value=scheme.memo_order, width=90, max_length=2,
                capitalization=ft.TextCapitalization.CHARACTERS,
                on_submit=lambda e: self._save_order("memo", e.control),
                on_blur=lambda e: self._save_order("memo", e.control),
            color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))
            exec_field = ft.TextField(
                label=tr('Exec'), hint_text="EC", value=scheme.execution_order, width=90, max_length=2,
                capitalization=ft.TextCapitalization.CHARACTERS,
                on_submit=lambda e: self._save_order("execution", e.control),
                on_blur=lambda e: self._save_order("execution", e.control),
            color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))
            content = ft.Column(
                [
                    self._build_orientation_settings(scheme),
                    ft.Switch(
                        label=tr('Scramble from own orientation'),
                        value=scheme.scramble_from_own_orientation,
                        on_change=lambda e: self._scramble_from_own_orientation_changed(e.control.value),
                    ),
                    ft.Text(
                        tr("Off: scramble notation is read as White-top / Green-front. On: scramble notation is read from this scheme's own orientation."),
                        size=11, color=ft.Colors.ON_SURFACE_VARIANT,
                    ),
                    ft.Row([
                        ft.Text(tr('Order'), weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
                        memo_field, ft.Text("/", color=ft.Colors.ON_SURFACE), exec_field,
                        ft.Text(tr('Blank = standard CE / EC'), size=11, color=ft.Colors.ON_SURFACE_VARIANT),
                    ], wrap=True),
                    self._build_three_style_settings(scheme),
                    ft.Switch(
                        label=tr('Show cycles with colors'),
                        value=scheme.show_cycle_colors,
                        on_change=lambda e: self._show_cycle_colors_changed(e.control.value),
                    ),
                    ft.Switch(
                        label=tr('Highlight twist/flip targets'),
                        value=scheme.highlight_orientation_targets,
                        on_change=lambda e: self._highlight_orientation_targets_changed(e.control.value),
                    ),
                    ft.Text(
                        tr('Cycle colors affect generated memo display only. Twist/flip highlighting applies when those are memoed as target letters.'),
                        size=11, color=ft.Colors.ON_SURFACE_VARIANT,
                    ),
                ],
                spacing=14,
            )
        else:
            content = self._build_category_preferences(scheme, self.preference_section)

        return ft.Column(
            [
                ft.Text(tr('Preferences'), size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
                ft.Text(
                    tr('Scheme-specific settings used automatically by Scramble Memo and future practice tools.'),
                    size=11, color=ft.Colors.ON_SURFACE_VARIANT,
                ),
                nav,
                ft.Divider(),
                content,
            ],
            spacing=10,
        )

    def _build_three_style_settings(self, scheme):
        buffer_piece = scheme.edges.buffer_piece
        pieces = [p for p in CATEGORY_PIECES["edges"] if p != buffer_piece]
        preferred = scheme.edge_parity_partner or "UR"
        if preferred not in pieces:
            preferred = "UR" if "UR" in pieces else (pieces[0] if pieces else "")

        controls = [
            ft.Switch(
                label="3-style",
                value=scheme.three_style_enabled,
                on_change=lambda e: self._three_style_enabled_changed(e.control.value),
            )
        ]
        if scheme.three_style_enabled:
            controls.extend([
                ft.Dropdown(
                    label=tr('Edge parity partner'),
                    width=190,
                    value=preferred,
                    options=[ft.DropdownOption(p, present(p)) for p in pieces],
                    on_select=lambda e: self._edge_parity_partner_changed(e.control.value),
                color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT)),
                ft.Text(
                    tr('Default: UR. When the corner trace is odd, the edge buffer and parity partner are memo-swapped before the edge trace.'),
                    size=11, color=ft.Colors.ON_SURFACE_VARIANT,
                ),
            ])
        return ft.Row(controls, wrap=True, vertical_alignment=ft.CrossAxisAlignment.CENTER)

    def _build_category_preferences(self, scheme, category: str):
        cat = scheme.corners if category == "corners" else scheme.edges
        title = message('Corners') if category == "corners" else message('Edges')
        noun = message('twists') if category == "corners" else message('flips')
        mode = ft.Dropdown(
            label=tr('{0} handling', noun.capitalize()),
            width=235,
            value=cat.orientation_memo,
            options=[
                ft.DropdownOption("visual", tr('Visualize {0}', noun)),
                ft.DropdownOption("trace", tr('Trace / shoot {0}', noun)),
            ],
            on_select=lambda e, c=category: self._orientation_mode_changed(c, e.control.value),
        color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT))
        mode_label = message('Standard') if cat.tracing_mode == "standard" else message('Custom')
        rows = self._build_cycle_break_rows(scheme, category)
        split = (len(rows) + 1) // 2
        row_grid = ft.Row(
            [
                ft.Column(rows[:split], spacing=3, expand=True),
                ft.Column(rows[split:], spacing=3, expand=True),
            ],
            spacing=18,
            vertical_alignment=ft.CrossAxisAlignment.START,
        )
        return ft.Column(
            [
                ft.Row([
                    ft.Text(tr('{0} tracing — {1}', title, mode_label), size=16, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
                    mode,
                    ft.OutlinedButton(
                        tr('Reset to Standard'), icon=ft.Icons.RESTART_ALT,
                        on_click=lambda e, c=category: self._reset_tracing(c),
                    ),
                ], wrap=True),
                ft.Text(
                    tr('Choose the preferred sticker for each physical piece and rank which pieces you prefer for cycle breaks.'),
                    size=11, color=ft.Colors.ON_SURFACE_VARIANT,
                ),
                row_grid,
            ],
            spacing=8,
        )

    def _effective_priority(self, scheme, category: str):
        cat = scheme.corners if category == "corners" else scheme.edges
        standard = STANDARD_CORNER_PRIORITY if category == "corners" else STANDARD_EDGE_PRIORITY
        pieces = CATEGORY_PIECES[category]
        buffer_piece = cat.buffer_piece
        base = list(cat.cycle_break_priority) if cat.cycle_break_priority else list(standard)
        result = []
        for p in base + list(pieces.keys()):
            if p in pieces and p != buffer_piece and p not in result:
                result.append(p)
        return result

    def _build_cycle_break_rows(self, scheme, category: str):
        cat = scheme.corners if category == "corners" else scheme.edges
        pieces = CATEGORY_PIECES[category]
        order = CATEGORY_STICKER_ORDER[category]
        priority = self._effective_priority(scheme, category)
        rows = []
        for i, piece in enumerate(priority):
            stickers = sorted(pieces[piece], key=lambda s: order.index(s))
            preferred = cat.cycle_break_stickers.get(piece, piece)
            if preferred not in pieces[piece]:
                preferred = stickers[0]
            options = []
            for sticker in stickers:
                letter = cat.stickers.get(sticker, "")
                label = compose('{0} ({1})', sticker, letter) if letter and letter != "BUFFER" else sticker
                options.append(ft.DropdownOption(sticker, present(label)))
            rows.append(
                ft.Row([
                    ft.Container(ft.Text(present(compose('{0}. {1}', i + 1, piece)), weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE), width=85),
                    ft.Dropdown(
                        label=tr('Preferred sticker'),
                        width=170,
                        value=preferred,
                        options=options,
                        on_select=lambda e, c=category, p=piece: self._cycle_sticker_changed(c, p, e.control.value),
                    color=ft.Colors.ON_SURFACE, label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT), hint_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT)),
                    ft.IconButton(
                        ft.Icons.ARROW_UPWARD,
                        tooltip=tr('Higher priority'),
                        disabled=i == 0,
                        on_click=lambda e, c=category, idx=i: self._move_priority(c, idx, -1),
                    ),
                    ft.IconButton(
                        ft.Icons.ARROW_DOWNWARD,
                        tooltip=tr('Lower priority'),
                        disabled=i == len(priority) - 1,
                        on_click=lambda e, c=category, idx=i: self._move_priority(c, idx, 1),
                    ),
                ], spacing=4)
            )
        return rows

    def _set_preference_section(self, section: str):
        if section not in {"general", message('corners'), message('edges')}:
            return
        self.preference_section = section
        self.selected_category = "preferences"
        self._refresh_body()
        self.update()
        report_navigation(self)

    # ---- event handlers -----------------------------------------------------

    def _create_scheme(self, e):
        self._create_named_scheme(self.new_scheme_field)

    def _create_first_scheme(self, e):
        self._create_named_scheme(self.first_scheme_field)

    def _create_named_scheme(self, field):
        name = (field.value or "").strip()
        if not name:
            return
        scheme = self.state.create_scheme(name)
        if self.state.data.active_scheme != scheme.name:
            self.state.switch_scheme(scheme.name)
        self.selected_category = message('edges')
        self._last_letter_category = message('edges')
        self._focused_sticker = None
        field.value = ""
        self.refresh()
        report_navigation(self)

    def _open_rename(self, e=None):
        scheme = self.state.active_scheme
        if scheme is None: return
        self._focused_sticker = None
        self.rename_field.label = tr('Scheme name')
        self.rename_field.value = scheme.name
        self.rename_field.error_text = None
        self.rename_field.width, self.rename_field.height = 280, 42
        self._rename_dialog = ft.AlertDialog(modal=True, title=ft.Text(tr('Rename scheme')),
            content=present(self.rename_field), actions=[
                ft.TextButton(tr('Cancel'), on_click=self._close_rename),
                ft.FilledButton(tr('Save name'), on_click=self._confirm_rename),
            ])
        show_themed_dialog(self.page, self._rename_dialog, self.state.data.dark_mode, self.state.data.light_theme)

    def _close_rename(self, e=None):
        if self._rename_dialog is not None:
            self.page.pop_dialog()
            self._rename_dialog = None
        self.rename_field.value = ""
        self.rename_field.error_text = None

    def _confirm_rename(self, e=None):
        if self._rename_dialog is None: return self._rename_scheme(e)
        name = (self.rename_field.value or "").strip()
        active = self.state.active_scheme
        error = message('Enter a scheme name.') if not name else (
            message('That scheme name already exists.') if name in self.state.scheme_names and active and name != active.name else None)
        if error:
            self.rename_field.error_text = present(error)
            self.rename_field.update()
            return
        self.page.pop_dialog()
        self._rename_dialog = None
        self.rename_field.error_text = None
        self._rename_scheme(e)

    def _rename_scheme(self, e):
        scheme = self.state.active_scheme
        new_name = self.rename_field.value.strip()
        if scheme is None or not new_name:
            return
        self.state.rename_scheme(scheme.name, new_name)
        self.rename_field.value = ""
        self.refresh()

    def _duplicate_scheme(self, name: str):
        self.state.duplicate_scheme(name)
        self.refresh()

    def _delete_scheme(self, name: str):
        self.state.delete_scheme(name)
        self.refresh()

    def _switch_scheme(self, name: str):
        self.state.switch_scheme(name)
        self.refresh()

    def _on_tab_change(self, e):
        if self.state.data.letter_scheme_editor == "cube":
            self.selected_category = "preferences" if e.control.selected_index == 1 else self._last_letter_category
        else:
            self.selected_category = {0: message('edges'), 1: message('corners'), 2: "preferences"}.get(e.control.selected_index, "edges")
            if self.selected_category != "preferences":
                self._last_letter_category = self.selected_category
        self._focused_sticker = None
        self._refresh_body()
        self.update()
        report_navigation(self)

    def _on_editor_change(self, e):
        self.state.set_letter_scheme_editor(e.control.value)
        self._focused_sticker = None
        self._refresh_body()
        if self.page is not None:
            self.update()

    def _set_buffer(self, buffer_sticker: str, category=None):
        scheme = self.state.active_scheme
        if scheme is None:
            return
        category = category or self._category_for_sticker(buffer_sticker)
        if category not in CATEGORY_STICKER_ORDER or buffer_sticker not in CATEGORY_STICKER_ORDER[category]:
            return
        self.state.set_buffer(scheme, category, buffer_sticker)
        self._focused_sticker = None
        self._refresh_body()
        self.update()

    @staticmethod
    def _category_for_sticker(sticker):
        return next((category for category, order in CATEGORY_STICKER_ORDER.items() if sticker in order), None)

    def _set_letter(self, sticker: str, value: str):
        scheme = self.state.active_scheme
        field = self._sticker_fields.get(sticker)
        category = self._category_for_sticker(sticker)
        if scheme is None or field is None or category is None:
            return
        value = (value or "").upper()
        if field is not None and field.value != value:
            field.value = value
            if field.page is not None:
                field.update()
        # Do not rebuild the grid on every keypress; that would steal focus.
        self.state.set_sticker_letter(scheme, category, sticker, value)
        if value.strip():
            self._focus_adjacent_sticker(sticker, +1)

    def _on_sticker_focus(self, sticker: str):
        self._focused_sticker = sticker

    def _focus_control(self, control):
        try:
            if self.page is not None and control is not None:
                self.page.run_task(control.focus)
        except Exception:
            pass

    def _focus_adjacent_sticker(self, sticker: str, delta: int):
        try:
            idx = self._sticker_order.index(sticker)
        except ValueError:
            return
        target_idx = idx + delta
        if 0 <= target_idx < len(self._sticker_order):
            target = self._sticker_order[target_idx]
            self._focused_sticker = target
            self._focus_control(self._sticker_fields.get(target))

    def handle_keyboard_event(self, e):
        """Scheme-entry keyboard helper used by the app-level key router.

        If Backspace is pressed in an already-empty sticker box, erase the
        previous box and move focus back to it. Normal Backspace inside a
        non-empty box is left to the TextField itself.
        """
        if getattr(e, "key", "") != "Backspace" or not self._focused_sticker:
            return
        current = self._sticker_fields.get(self._focused_sticker)
        if current is None or (current.value or ""):
            return
        try:
            idx = self._sticker_order.index(self._focused_sticker)
        except ValueError:
            return
        if idx <= 0:
            return
        prev_sticker = self._sticker_order[idx - 1]
        prev = self._sticker_fields.get(prev_sticker)
        if prev is None:
            return
        scheme = self.state.active_scheme
        if scheme is None:
            return
        category = self._category_for_sticker(prev_sticker)
        if category is None:
            return
        self.state.set_sticker_letter(scheme, category, prev_sticker, "")
        prev.value = ""
        if prev.page is not None:
            prev.update()
        self._focused_sticker = prev_sticker
        self._focus_control(prev)

    def _orientation_up_changed(self, e):
        scheme = self.state.active_scheme
        if scheme is None:
            return
        up = e.control.value
        front = scheme.memo_front
        if front in {up, OPPOSITE[up]}:
            front = next(c for c in COLOR_LABELS if c not in {up, OPPOSITE[up]})
        self.state.set_memo_orientation(scheme, up, front)
        self.settings_message.value = ""
        self._refresh_body()
        self.update()

    def _orientation_front_changed(self, e):
        scheme = self.state.active_scheme
        if scheme is None:
            return
        if not self.state.set_memo_orientation(scheme, scheme.memo_up, e.control.value):
            self.settings_message.value = tr('Top and front colors must be adjacent.')
        else:
            self.settings_message.value = ""
        self._refresh_body()
        self.update()

    def _save_order(self, kind: str, control: ft.TextField):
        scheme = self.state.active_scheme
        if scheme is None:
            return
        value = (control.value or "").strip().upper()
        control.value = value
        if not self.state.set_order(scheme, kind, value):
            self.settings_message.value = tr('Order must be CE, EC, or left blank for the standard.')
            control.error_text = tr('Use CE or EC')
        else:
            self.settings_message.value = ""
            control.error_text = None
        if control.page is not None:
            control.update()
        if self.settings_message.page is not None:
            self.settings_message.update()

    def _show_cycle_colors_changed(self, enabled: bool):
        scheme = self.state.active_scheme
        if scheme is None:
            return
        self.state.set_show_cycle_colors(scheme, enabled)

    def _highlight_orientation_targets_changed(self, enabled: bool):
        scheme = self.state.active_scheme
        if scheme is None:
            return
        self.state.set_highlight_orientation_targets(scheme, enabled)

    def _scramble_from_own_orientation_changed(self, enabled: bool):
        scheme = self.state.active_scheme
        if scheme is None:
            return
        self.state.set_scramble_from_own_orientation(scheme, enabled)

    def _three_style_enabled_changed(self, enabled: bool):
        scheme = self.state.active_scheme
        if scheme is None:
            return
        self.state.set_three_style_enabled(scheme, enabled)
        self.selected_category = "preferences"
        self.preference_section = "general"
        self._refresh_body()
        self.update()

    def _edge_parity_partner_changed(self, piece: str):
        scheme = self.state.active_scheme
        if scheme is None:
            return
        if not self.state.set_edge_parity_partner(scheme, piece):
            self.settings_message.value = tr('Parity partner must be a different edge piece from the buffer.')
        else:
            self.settings_message.value = ""
        self.selected_category = "preferences"
        self.preference_section = "general"
        self._refresh_body()
        self.update()

    def _orientation_mode_changed(self, category: str, value: str):
        scheme = self.state.active_scheme
        if scheme is None:
            return
        self.selected_category = "preferences"
        self.preference_section = category
        self.state.set_orientation_memo_mode(scheme, category, value)
        self.refresh()

    def _cycle_sticker_changed(self, category: str, piece: str, sticker: str):
        scheme = self.state.active_scheme
        if scheme is None:
            return
        self.selected_category = "preferences"
        self.preference_section = category
        self.state.set_cycle_break_sticker(scheme, category, piece, sticker)
        self.refresh()

    def _move_priority(self, category: str, index: int, delta: int):
        scheme = self.state.active_scheme
        if scheme is None:
            return
        priority = self._effective_priority(scheme, category)
        other = index + delta
        if other < 0 or other >= len(priority):
            return
        priority[index], priority[other] = priority[other], priority[index]
        self.selected_category = "preferences"
        self.preference_section = category
        self.state.set_cycle_break_priority(scheme, category, priority)
        self.refresh()

    def _reset_tracing(self, category: str):
        scheme = self.state.active_scheme
        if scheme is None:
            return
        self.selected_category = "preferences"
        self.preference_section = category
        self.state.reset_tracing_preferences(scheme, category)
        self.refresh()
