"""Resolve presentation colors before sending controls to the Flet client.

Keep semantic roles with each UI object so repeated palette/mode transitions are
reversible. User-entered rating colors and memo-cycle colors remain untouched.
No application data or persistent settings are traversed or changed.
"""
from dataclasses import fields, is_dataclass
from enum import Enum
from functools import lru_cache

import flet as ft
from core.messages import Message, in_language
from ui.language import current_language
from ui.design import build_theme
from data.color_themes import DEFAULT_LIGHT_THEME, normalize_light_theme


# Success is a status, independent of the selected decorative accent palette.
SUCCESS_COLOR = 'bld_success'


def success_color(dark):
    return '#79D99B' if dark else '#126734'


# Anchor the button at its lower edge. Its label rises a fraction of a pixel
# while the layout and the pointer's target stay put.
def _button_scale(active):
    return ft.Scale(scale=1.025 if active else 1.0, alignment=ft.Alignment.BOTTOM_CENTER,
                    transform_hit_tests=False)


async def _hover_button(event):
    button = event.control
    if button.parent is None:
        return
    entered = event.data is True or str(event.data).lower() == "true"
    active = entered and not button.disabled and not getattr(event.page, "_bld_reduced_motion", False)
    target = _button_scale(active)
    if button.scale != target:
        button.scale = target
        button.update()


def _prepare_button_motion(button):
    if button.on_hover is None and button.scale is None and button.animate_scale is None:
        button.scale = _button_scale(False)
        button.animate_scale = ft.Animation(240, ft.AnimationCurve.EASE_OUT_CUBIC)
        button.on_hover = _hover_button
    elif button.disabled and button.on_hover is _hover_button and button.scale.scale != 1.0:
        button.scale = _button_scale(False)


def _defaults(control):
    if isinstance(control, (ft.Text, ft.TextField, ft.Dropdown)) and control.color is None:
        control.color = ft.Colors.ON_SURFACE
    for name in ('label_style', 'label_text_style', 'hint_style'):
        if hasattr(control, name):
            style = getattr(control, name)
            if style is None:
                setattr(control, name, ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT if name == 'hint_style' else ft.Colors.ON_SURFACE))
            elif style.color is None:
                style.color = ft.Colors.ON_SURFACE
    if isinstance(control, ft.TabBar):
        if control.label_color is None:
            control.label_color = ft.Colors.PRIMARY
        if control.unselected_label_color is None:
            control.unselected_label_color = ft.Colors.ON_SURFACE_VARIANT
    if isinstance(control, (ft.TextButton, ft.OutlinedButton, ft.FilledButton, ft.Button, ft.IconButton)):
        _prepare_button_motion(control)
        if control.style is None:
            control.style = ft.ButtonStyle()
        if control.style.color is None:
            control.style.color = {
                ft.ControlState.DEFAULT: ft.Colors.ON_PRIMARY if isinstance(control, ft.FilledButton) else ft.Colors.PRIMARY,
                ft.ControlState.DISABLED: ft.Colors.ON_SURFACE_VARIANT,
            }
        if isinstance(control, ft.FilledButton) and control.style.bgcolor is None:
            control.style.bgcolor = {
                ft.ControlState.DEFAULT: ft.Colors.PRIMARY,
                ft.ControlState.DISABLED: ft.Colors.SURFACE_CONTAINER_HIGH,
            }


@lru_cache(maxsize=12)
def _resolved_palette(dark, light_theme):
    scheme = build_theme(dark, light_theme).color_scheme
    palette = {f.name.replace('_', ''): getattr(scheme, f.name)
               for f in fields(scheme) if getattr(scheme, f.name) is not None}
    palette[SUCCESS_COLOR] = success_color(dark)
    return palette


def apply_palette(root, dark, light_theme=None):
    # Playback updates a few existing text controls between full page updates.
    # Retain their parent's last palette so newly built spans use that palette.
    light_theme = normalize_light_theme(light_theme if light_theme is not None else
                                       getattr(root, '_bld_light_theme', DEFAULT_LIGHT_THEME))
    palette = _resolved_palette(dark, light_theme)
    language = current_language()
    seen = set()

    def resolve(value):
        if isinstance(value, Enum):
            value = value.value
        if isinstance(value, str):
            return palette.get(value, value)
        if isinstance(value, dict):
            return {key: resolve(item) for key, item in value.items()}
        return value

    def visit(obj):
        if isinstance(obj, (list, tuple)):
            for child in obj:
                visit(child)
            return
        if not is_dataclass(obj) or id(obj) in seen:
            return
        seen.add(id(obj))
        if isinstance(obj, ft.Control):
            object.__setattr__(obj, '_bld_light_theme', light_theme)
            _defaults(obj)
        roles = getattr(obj, '_bld_color_roles', None)
        if roles is None:
            roles = {}
            object.__setattr__(obj, '_bld_color_roles', roles)
        for field in fields(obj):
            name = field.name
            if name.startswith('_') or name in ('data', 'parent', 'theme', 'dark_theme'):
                continue
            if name == 'shapes' and getattr(obj, '_cube_fixed_paints', False):
                continue  # Cube stickers and outlines are physical colors in every theme.
            value = getattr(obj, name)
            if isinstance(value, Message):
                # Only presentation fields: never translate editable values, option
                # keys, routing data, algorithm text, or selections.
                if value.language != language and (name in {
                    "text", "label", "title", "content", "tooltip", "hint_text", "helper_text",
                    "error_text", "error", "semantics_label", "semantic_label", "message"
                } or (name == "value" and isinstance(obj, ft.Text))):
                    setattr(obj, name, in_language(value, language))
            elif name == 'color' or name.endswith('color'):
                previous = roles.get(name)
                source = previous[0] if previous is not None and value == previous[1] else value
                resolved = resolve(source)
                roles[name] = (source, resolved)
                if resolved != value:
                    setattr(obj, name, resolved)
            else:
                visit(value)
    visit(root)


class ThemeAwarePage:
    def before_update(self):
        settings = getattr(getattr(self, 'data', None), 'data', None)
        apply_palette(self, bool(getattr(settings, 'dark_mode', False)),
                      getattr(settings, 'light_theme', DEFAULT_LIGHT_THEME))


def show_themed_dialog(page, dialog, dark, light_theme=DEFAULT_LIGHT_THEME):
    apply_palette(dialog, dark, light_theme)
    page.show_dialog(dialog)
