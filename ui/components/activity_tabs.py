"""Local activity navigation. The training keyboard only wraps the training body."""
from core.messages import message
from ui.language import present, tr
import flet as ft


class ActivityHeader:
    def __init__(self, title, back, actions, train_label, callback, *, scheme, stack_actions=False):
        self.stack_actions = stack_actions
        self.title = ft.Text(present(title), size=23, weight=ft.FontWeight.W_600, expand=True,
                             max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, tooltip=present(title))
        self.back = ft.IconButton(ft.Icons.ARROW_BACK, tooltip=tr('Back to Practice'), icon_size=19, width=34, on_click=back)
        self.scheme, self.trailing = scheme, actions
        self.heading = ft.Row([self.back, self.title], expand=True, spacing=6)
        self.picker = ft.SegmentedButton(
            segments=[ft.Segment(value="train", label=present(train_label)),
                      ft.Segment(value="stats", label=tr('Statistics'), icon=ft.Icons.SHOW_CHART)],
            selected=["train"], show_selected_icon=False, height=36,
            style=ft.ButtonStyle(padding=ft.Padding.symmetric(horizontal=10),
                                 text_style=ft.TextStyle(size=13)),
            on_change=lambda e: callback(e.control.selected[0]))
        self._top, self._lower = ft.Row(spacing=8, height=48), ft.Row(spacing=8, height=48)
        self._space = ft.Container(expand=True)
        self._tab, self._layout_key, self._width = 'train', None, 1000
        self.view = ft.Column(spacing=4)
        self.resize(self._width)

    def resize(self, width):
        self._width = width
        wide, train = width >= 900, self._tab == 'train'
        stack = self.stack_actions and width < 465 and train
        if self._layout_key != (wide, train, stack):
            self._layout_key = wide, train, stack
            if wide:
                self._top.controls = [self.heading, self.picker, self._space] + ([self.scheme, self.trailing] if train else [])
            elif stack:
                self._top.controls = [self.heading, self.picker]
                self._lower.controls = [self.scheme, self._space, self.trailing]
            elif train:
                self._top.controls = [self.heading, self.scheme]
                self._lower.controls = [self.picker, self._space, self.trailing]
            else:
                self._top.controls = [self.heading, self.picker]
            self.view.controls = [self._top, self._lower] if not wide and train else [self._top]
        self.view.width = width
        self.view.height = 100 if not wide and train else 48
        self.heading.expand = not wide
        self.heading.width = (min(260, width - 702) if self.stack_actions else 260) if wide else None
        self.scheme.width = min(210, max(90, width * (.34 if stack else .40)))
        self.title.size = 23 if wide else (16 if width < 360 else 18)
        self.picker.segments[1].label = tr('Stats') if width < 420 else tr('Statistics')
        self.picker.segments[1].icon = None if width < 420 else ft.Icons.SHOW_CHART

    def select(self, tab):
        self._tab = tab
        self.picker.selected = [tab]
        self.resize(self._width)
        self.back.tooltip = present(message('Back to Practice') if tab == 'train' else message('Back to {0}', self.title.value))
