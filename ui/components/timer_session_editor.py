"""Create or edit a timer session without touching its history."""
import flet as ft

from core.messages import error_message
from data.timer_sessions import MODES
from ui.language import present, tr
from ui.theme_colors import apply_palette, show_themed_dialog


def mode_options():
    return {
        'blind': (tr('Random state BLD'), tr('Full cube with a random starting orientation.')),
        'corners_only': (tr('Corners only'), tr('Keep all edges solved.')),
        'edges': (tr('Edges only'), tr('Keep all corners solved.')),
        'corners': (tr('Corners with parity'), tr('With 3-style, half the scrambles swap the buffer and helper edges.')),
        'moves': (tr('Random moves'), tr('22 moves plus a random blind orientation.')),
    }


class TimerSessionEditor:
    def __init__(self, state, create, viewport, save):
        self.state, self.create, self.save = state, create, save
        self.key = state.data.active_practice_session
        self.page = None
        config = state.timer_config()
        self.original = present(config.label)
        self.mode = 'blind' if create else config.mode
        w, h = viewport
        width = min(414, max(180, w - 60))
        self.name = ft.TextField(width=width, label=tr('Session name'), value='' if create else self.original,
            autofocus=create, max_length=40, border_radius=10, text_size=15,
            on_submit=self._submit, on_change=self._typing)
        self.rows = {}
        options = mode_options()
        for mode in MODES:
            title, hint = options[mode]
            self.rows[mode] = ft.Container(ft.Row([
                ft.Icon(ft.Icons.RADIO_BUTTON_UNCHECKED, size=19),
                ft.Column([ft.Text(title, size=14, weight=ft.FontWeight.W_600),
                           ft.Text(hint, size=12, color=ft.Colors.ON_SURFACE_VARIANT)],
                          spacing=2, tight=True, expand=True)], spacing=12),
                padding=ft.Padding.symmetric(horizontal=12, vertical=7), border_radius=10,
                ink=True, on_click=lambda _, value=mode: self._select(value))
        self._select(self.mode)
        items = [ft.Container(self.name, padding=ft.Padding.only(top=7)), ft.Text(tr('Scramble type'), weight=ft.FontWeight.W_600, size=14),
                 *self.rows.values()]
        if not create and config.filtered:
            items.append(ft.Text(tr('Changing type turns off filters but keeps your selections.'), size=12))
        if not create:
            items.append(ft.Text(tr('Changes apply to future scrambles. Saved solves stay in this session.'),
                                 size=12, color=ft.Colors.ON_SURFACE_VARIANT))
        self.dialog = ft.AlertDialog(modal=True, inset_padding=12,
            shape=ft.RoundedRectangleBorder(radius=18), bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
            title=ft.Text(tr('New timer session') if create else tr('Edit session'), size=20, weight=ft.FontWeight.W_600),
            title_padding=ft.Padding.only(top=18,left=18,right=18),
            content_padding=ft.Padding.symmetric(horizontal=18, vertical=12),
            actions_padding=ft.Padding.only(left=12,right=16,bottom=12),
            content=ft.Container(ft.Column(items, spacing=5, scroll=ft.ScrollMode.AUTO),
                width=width, height=min((410 if create else 456) + (45 if width < 360 else 0), max(140, h-154))),
            actions=[ft.TextButton(tr('Cancel'), on_click=self._close),
                     ft.FilledButton(tr('Create session') if create else tr('Save changes'), on_click=self._submit)])

    def open(self, page):
        self.page = page
        show_themed_dialog(page, self.dialog, self.state.data.dark_mode, self.state.data.light_theme)

    def _select(self, mode):
        self.mode = mode
        for key, row in self.rows.items():
            selected = key == mode
            row.bgcolor = ft.Colors.PRIMARY_CONTAINER if selected else ft.Colors.TRANSPARENT
            icon = row.content.controls[0]
            icon.icon = ft.Icons.RADIO_BUTTON_CHECKED if selected else ft.Icons.RADIO_BUTTON_UNCHECKED
            icon.color = ft.Colors.PRIMARY if selected else ft.Colors.ON_SURFACE_VARIANT
        if self.page:
            apply_palette(self.dialog, self.state.data.dark_mode, self.state.data.light_theme)
            self.dialog.update()

    def _typing(self, e):
        self.name.error = None

    def _close(self, e=None):
        if self.page:
            self.page.pop_dialog()

    def _submit(self, e=None):
        if self.key != self.state.data.active_practice_session:
            self._close()
            return
        label = (self.name.value or '').strip()
        config = self.state.timer_config()
        if not self.create and label == self.original:
            label = config.label
        try:
            self.save(label, self.mode, create=self.create)
        except ValueError as ex:
            self.name.error = present(error_message(ex))
            if self.page:
                self.name.update()
            return
        self._close()
