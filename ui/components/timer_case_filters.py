"""A draft of the timer's case pool. Only Apply changes the scramble on the cube."""
import flet as ft
from core import three_style
from core.corner_trainer import STATUSES, TrainerFilters, matching_cases
from core.corner_walkthrough import catalog_frame
from core.messages import message
from ui.language import tr, present
from ui.theme_colors import apply_palette, show_themed_dialog


def defaults():
    return {k: TrainerFilters(frozenset(three_style.family(k).SUBSETS), statuses=frozenset({'learned'}))
            for k in ('corners', 'edges')}


class TimerCaseFilters:
    def __init__(self, state, category, filters, viewport, apply):
        self.state, self.apply = state, apply
        self.kinds = ('corners', 'edges') if category == 'all' else (category,)
        self.kind = self.kinds[0]
        self.drafts = dict(filters or defaults())
        self.page = None
        self.fields = ft.Column(spacing=6, tight=True)
        self.summary = ft.Text(size=14, weight=ft.FontWeight.W_600)
        self.picker = ft.SegmentedButton(segments=[
            ft.Segment(value=k, label=ft.Text(tr('Corners') if k == 'corners' else tr('Edges'))) for k in self.kinds
        ], selected=[self.kind], show_selected_icon=False, on_change=self._switch) if len(self.kinds)>1 else None
        w, h = viewport
        self.apply_button = ft.FilledButton(tr('Apply filters'), on_click=self._apply)
        self.content_width = min(460, max(160, w - 64))
        scroll = ft.Column([self.fields], scroll=ft.ScrollMode.AUTO, expand=True)
        # Keep the piece selector and live result outside the scrolling fields.
        header = [self.picker] if self.picker else [ft.Text(tr('Edges') if category == 'edges' else tr('Corners'),
                                                            size=14, weight=ft.FontWeight.W_600)]
        count = ft.Container(self.summary, bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
            padding=10, border_radius=10, alignment=ft.Alignment.CENTER)
        self.dialog = ft.AlertDialog(modal=True, bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
            shape=ft.RoundedRectangleBorder(radius=18), inset_padding=14,
            title=ft.Text(tr('Scramble case filters'), size=20, weight=ft.FontWeight.W_600),
            title_padding=ft.Padding.only(top=18, left=18, right=18),
            content_padding=ft.Padding.symmetric(horizontal=18, vertical=12),
            actions_padding=ft.Padding.only(left=14, right=18, bottom=14),
            content=ft.Container(ft.Column([*header, scroll, count], spacing=10,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                width=self.content_width, height=min((450 if self.picker else 434) + (44 if self.content_width < 246 else 0), max(140, h-144))),
            actions=[ft.TextButton(tr('Cancel'), on_click=self._cancel), self.apply_button])
        self._build()

    def open(self, page):
        self.page = page
        show_themed_dialog(page, self.dialog, self.state.data.dark_mode, self.state.data.light_theme)

    def _build(self):
        kind, saved = self.kind, self.drafts[self.kind]
        family, scheme = three_style.family(kind), self.state.active_scheme
        labels, back = {}, {}
        if scheme:
            cat = getattr(scheme, kind)
            labels = cat.stickers
            if (cat.buffer_sticker or cat.buffer_piece) in getattr(family, 'EDGE_STICKER_ORDER' if kind=='edges' else 'CORNER_STICKER_ORDER'):
                frame = catalog_frame(cat.buffer_sticker or cat.buffer_piece, kind)
                back = {v:k for k,v in frame.stickers.items()}
        def target_option(canonical):
            actual = back.get(canonical, canonical)
            letter = labels.get(actual, '')
            return ft.DropdownOption(canonical, f'{letter} · {actual}' if letter and letter != 'BUFFER' else actual)
        def target(name, current):
            return ft.Dropdown(label=present(name), tooltip=present(name), value=current, dense=True,
                options=[ft.DropdownOption('all', tr('Any target'))] + [target_option(s) for s in family.TARGETS],
                on_select=self._edit, border_color=ft.Colors.OUTLINE_VARIANT, border_radius=10,
                text_size=13, content_padding=ft.Padding.symmetric(horizontal=7, vertical=8),
                expand=self.content_width >= 246)
        def checkbox(label, checked):
            return ft.Checkbox(label=label, value=checked, visual_density=ft.VisualDensity.COMPACT,
                label_style=ft.TextStyle(size=13), on_change=self._edit)
        def cell(control, width):
            return ft.Container(control, width=width, alignment=ft.Alignment.CENTER_LEFT)
        self.statuses = {s:checkbox(tr(s.title()), s in saved.statuses) for s in STATUSES}
        layers = tuple(dict.fromkeys(s.split('/')[0] for s in family.SUBSETS))
        cell_width = max(68, (self.content_width - 12) // 3)
        self.subsets = {s:checkbox(s, s in saved.subsets) for s in family.SUBSETS}
        subset_rows = [ft.Row([cell(c, cell_width) for s,c in self.subsets.items() if s.startswith(layer+'/')],
                              wrap=True, spacing=4, run_spacing=0) for layer in layers]
        self.first = target(message('First target'), saved.first)
        self.second = target(message('Second target'), saved.second)
        self.favorites = checkbox(tr('Favorites only'), saved.favorites)
        def action(label, callback):
            return ft.TextButton(label, height=32, on_click=callback,
                style=ft.ButtonStyle(bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
                    padding=ft.Padding.symmetric(horizontal=6),
                    shape=ft.RoundedRectangleBorder(radius=9), text_style=ft.TextStyle(size=12)))
        self.layer_toggle = action('', self._toggle_layers)
        targets = ft.Row if self.content_width >= 246 else ft.Column
        status_width = max(86, cell_width)
        self.fields.controls = [
            ft.Row([action(tr('Learned only'), self._learned), action(tr('Learning only'), self._learning),
                    action(tr('All cases'), self._all)],
                   wrap=True, spacing=6, run_spacing=4),
            ft.Text(tr('Learning status'), size=14, weight=ft.FontWeight.W_600),
            ft.Row([cell(c, status_width) for c in self.statuses.values()], wrap=True, spacing=4, run_spacing=0),
            ft.Divider(height=1, color=ft.Colors.OUTLINE_VARIANT),
            # Wrapping rows must have no expanding children on Flutter web.
            ft.Row([ft.Text(tr('Subset · target layers'), size=14, weight=ft.FontWeight.W_600),
                    self.layer_toggle], wrap=True, spacing=4, run_spacing=0,
                   alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Column(subset_rows, spacing=0, tight=True),
            ft.Divider(height=1, color=ft.Colors.OUTLINE_VARIANT),
            ft.Container(targets([self.first, self.second], spacing=12), padding=ft.Padding.only(top=6)),
            self.favorites]
        self._count()

    def _count(self):
        counts = {k:len(matching_cases(self.drafts[k], self.state.data.corner_case_library, k)) for k in self.kinds}
        self.summary.value = (tr('Corners: {0} · Edges: {1}', counts['corners'], counts['edges'])
            if len(counts)>1 else tr('Matching cases: {0}', next(iter(counts.values()))))
        if self.state.active_scheme is None:
            self.summary.value = tr('Choose a letter scheme first.')
        elif not any(counts.values()):
            self.summary.value = tr('No matching cases')
        self.apply_button.disabled = not any(counts.values()) or self.state.active_scheme is None
        self.summary.color = ft.Colors.ON_SURFACE_VARIANT if self.apply_button.disabled else ft.Colors.PRIMARY
        self.layer_toggle.content = tr('Clear layers') if any(c.value for c in self.subsets.values()) else tr('All layers')

    def _refresh(self):
        if self.page:
            apply_palette(self.dialog, self.state.data.dark_mode, self.state.data.light_theme)
            self.dialog.update()

    def _edit(self, e=None):
        self.drafts[self.kind] = TrainerFilters(frozenset(s for s,c in self.subsets.items() if c.value),
            self.first.value, self.second.value, frozenset(s for s,c in self.statuses.items() if c.value), bool(self.favorites.value))
        self._count()
        self._refresh()

    def _toggle_layers(self, e=None):
        select = not any(c.value for c in self.subsets.values())
        for control in self.subsets.values():
            control.value = select
        self._edit()

    def _learned(self, e=None):
        self.drafts[self.kind] = defaults()[self.kind]
        self._build()
        self._refresh()

    def _learning(self, e=None):
        self.drafts[self.kind] = TrainerFilters(frozenset(three_style.family(self.kind).SUBSETS),
                                              statuses=frozenset({'learning'}))
        self._build()
        self._refresh()

    def _all(self, e=None):
        self.drafts[self.kind] = TrainerFilters(frozenset(three_style.family(self.kind).SUBSETS))
        self._build()
        self._refresh()

    def _switch(self, e):
        self.kind = next(iter(e.control.selected))
        self._build()
        self._refresh()

    def _cancel(self, e=None):
        if self.page: self.page.pop_dialog()

    def _apply(self, e=None):
        if self.apply_button.disabled: return
        if self.page: self.page.pop_dialog()
        self.apply(None if self.drafts == defaults() else dict(self.drafts))
