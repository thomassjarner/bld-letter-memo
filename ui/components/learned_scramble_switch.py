import flet as ft
from ui.language import tr


def learned_scramble_switch(on_change):
    return ft.Switch(label=tr('Learned cases only'), value=False, on_change=on_change,
                     label_text_style=ft.TextStyle(size=13),
                     tooltip=tr('Use only 3-style cases marked Learned in Method Library.'))
