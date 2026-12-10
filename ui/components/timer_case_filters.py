"""A draft of the timer's case pool. Only Apply changes the scramble on the cube."""
import flet as ft
from core import three_style
from core.corner_trainer import STATUSES, TrainerFilters, matching_cases
from core.corner_walkthrough import catalog_frame
from core.messages import message
from ui.language import tr, present
from ui.theme_colors import show_themed_dialog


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
        self.fields = ft.Column(spacing=8, tight=True)
        self.summary = ft.Text(size=12, color=ft.Colors.ON_SURFACE_VARIANT)
        self.picker = ft.SegmentedButton(segments=[
            ft.Segment(value=k, label=ft.Text(tr('Corners') if k == 'corners' else tr('Edges'))) for k in self.kinds
        ], selected=[self.kind], on_change=self._switch) if len(self.kinds)>1 else None
        w, h = viewport
        self.apply_button = ft.FilledButton(tr('Apply filters'), on_click=self._apply)
        self.content_width = min(440, max(140, w - 128))
        scroll = ft.Column(([self.picker] if self.picker else []) + [self.fields],
                           spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)
        self.dialog = ft.AlertDialog(modal=True, title=ft.Text(tr('Scramble case filters')),
            content=ft.Container(ft.Column([scroll, self.summary], spacing=6),
                width=self.content_width, height=min(420, max(120, h-210))),
            actions=[ft.TextButton(tr('Cancel'), on_click=lambda _: self.page.pop_dialog()), self.apply_button])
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
                on_select=self._edit, col={'xs':12, 'sm':6})
        def checkbox(label, checked):
            return ft.Checkbox(label=label, value=checked, visual_density=ft.VisualDensity.COMPACT,
                label_style=ft.TextStyle(size=13), on_change=self._edit)
        def cell(control, width):
            return ft.Container(control, width=width, alignment=ft.Alignment.CENTER_LEFT)
        self.statuses = {s:checkbox(tr(s.title()), s in saved.statuses) for s in STATUSES}
        layers = tuple(dict.fromkeys(s.split('/')[0] for s in family.SUBSETS))
        cell_width = min(80, max(60, (self.content_width - 4*(len(layers)-1)) // len(layers)))
        self.subsets = {s:checkbox(s, s in saved.subsets) for s in family.SUBSETS}
        subset_rows = [ft.Row([cell(c, cell_width) for s,c in self.subsets.items() if s.startswith(layer+'/')],
                              wrap=True, spacing=4, run_spacing=0) for layer in layers]
        self.first = target(message('First target'), saved.first)
        self.second = target(message('Second target'), saved.second)
        self.favorites = checkbox(tr('Favorites only'), saved.favorites)
        self.fields.controls = [
            # A wrapping row has no flex slots. Expanding its label prevents
            # Flutter from painting the filter form, even when semantics exist.
            ft.Row([ft.Text(tr('Learning status'), weight=ft.FontWeight.W_600),
                    ft.TextButton(tr('Select all cases'), on_click=self._all)], wrap=True,
                   alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Row([cell(c, 94) for c in self.statuses.values()], wrap=True, spacing=4, run_spacing=0),
            ft.Text(tr('Subset · target layers'), size=13),
            ft.Column(subset_rows, spacing=0, tight=True),
            ft.ResponsiveRow([self.first, self.second], spacing=8, run_spacing=6), self.favorites]
        self._count()

    def _count(self):
        counts = {k:len(matching_cases(self.drafts[k], self.state.data.corner_case_library, k)) for k in self.kinds}
        self.summary.value = (tr('Corners: {0} · Edges: {1}', counts['corners'], counts['edges'])
            if len(counts)>1 else tr('Matching cases: {0}', next(iter(counts.values()))))
        self.apply_button.disabled = not any(counts.values()) or self.state.active_scheme is None

    def _refresh(self):
        if self.page: self.dialog.update()

    def _edit(self, e=None):
        self.drafts[self.kind] = TrainerFilters(frozenset(s for s,c in self.subsets.items() if c.value),
            self.first.value, self.second.value, frozenset(s for s,c in self.statuses.items() if c.value), bool(self.favorites.value))
        self._count()
        self._refresh()

    def _all(self, e=None):
        self.drafts[self.kind] = TrainerFilters(frozenset(three_style.family(self.kind).SUBSETS))
        self._build()
        self._refresh()

    def _switch(self, e):
        self.kind = next(iter(e.control.selected))
        self._build()
        self._refresh()

    def _apply(self, e=None):
        if self.apply_button.disabled: return
        if self.page: self.page.pop_dialog()
        self.apply(None if self.drafts == defaults() else dict(self.drafts))
