"""The saved letter scheme, shared by every scheme-aware activity."""
import flet as ft

from ui.language import tr


def scheme_picker(state, on_select, *, width=176):
    field = ft.Dropdown(
        border_color=ft.Colors.OUTLINE_VARIANT, border_radius=10,
        filled=True, fill_color=ft.Colors.SURFACE_CONTAINER_LOWEST,
        label=tr('Letter scheme'), width=width, height=48, dense=True,
        text_size=13, color=ft.Colors.ON_SURFACE,
        content_padding=ft.Padding.symmetric(horizontal=10, vertical=6),
        label_style=ft.TextStyle(size=11, color=ft.Colors.ON_SURFACE_VARIANT),
        on_select=on_select,
    )
    sync_picker(field, state)
    return field


def sync_picker(field, state, *, locked=False, snapshot=None):
    """A running attempt keeps its own name, even if a scheme was renamed."""
    names = state.scheme_names
    selected = snapshot if locked else state.data.active_scheme
    if locked and selected and selected not in names:
        names = [*names, selected]
    if [option.key for option in field.options] != names:
        # A name such as "Home" is user content, including in Chinese.
        field.options = [ft.DropdownOption(name, name) for name in names]
    field.value = selected if selected in names else None
    field.tooltip = tr('Letter scheme: {0}', field.value) if field.value else tr('Letter scheme')
    field.disabled = locked or not names
