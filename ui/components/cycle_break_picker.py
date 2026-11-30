"""Shared, scramble-local choice of an oriented cycle-break sticker."""
import flet as ft
from core.messages import compose, message
from core.cube_definitions import CATEGORY_PIECES, CATEGORY_STICKER_ORDER
from ui.language import present, tr
from ui.theme_colors import show_themed_dialog


def apply_choice(overrides, info, choice):
    recommended = next((option for option in info.options if option[0] == info.recommended_piece), None)
    if choice == (info.chosen_piece, info.chosen_sticker): return
    if choice is not None and not any(p == choice[0] for p, _ in info.options): return
    # A different entry may change which cycle comes next.
    for index in list(overrides):
        if index >= info.break_index: overrides.pop(index)
    if choice and choice != recommended: overrides[info.break_index] = choice


def open_picker(page, state, scheme, category, break_info, callback):
    cat = getattr(scheme, category)
    def choose(choice):
        if page is not None: page.pop_dialog()
        callback(choice)

    option_controls = []
    for piece, preferred in break_info.options:
        recommended = piece == break_info.recommended_piece
        stickers = [preferred] + [s for s in CATEGORY_STICKER_ORDER[category]
                                 if s in CATEGORY_PIECES[category][piece] and s != preferred]
        buttons = []
        for sticker in stickers:
            selected = (piece, sticker) == (break_info.chosen_piece, break_info.chosen_sticker)
            letter = cat.stickers.get(sticker, "")
            if not letter or letter == "BUFFER":
                letter = "?"
            suffix = message(' · preferred') if sticker == preferred else ""
            button = ft.FilledButton if selected else ft.OutlinedButton
            buttons.append(button(
                compose('{0} · {1}{2}', letter, sticker, suffix),
                icon=ft.Icons.CHECK if selected else None,
                tooltip=message('Use {0} on {1}', sticker, piece),
                on_click=lambda e, p=piece, s=sticker: choose((p, s)),
            ))
        option_controls.append(ft.Column([
            ft.Text(present(compose('{0}', piece) + (message(' · priority piece') if recommended else '')),
                    size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.ON_SURFACE),
            ft.Row(buttons, spacing=6, run_spacing=6, wrap=True),
        ], spacing=4))
    option_controls.append(ft.Divider())
    option_controls.append(
        ft.TextButton(
            tr('Reset to priority'),
            icon=ft.Icons.RESTART_ALT,
            on_click=lambda e: choose(None),
        )
    )
    dialog = ft.AlertDialog(
        title=ft.Text(tr('Temporary {0} cycle break', message(category[:-1])), color=ft.Colors.ON_SURFACE),
        content=ft.Column(
            [
                ft.Text(
                    tr('Choose any sticker on an available piece. Preferred marks your saved sticker. Pieces follow your priority order; this choice only affects this scramble.'),
                    size=12,
                    color=ft.Colors.ON_SURFACE_VARIANT,
                ),
                *option_controls,
            ],
            tight=True,
            width=460,
            scroll=ft.ScrollMode.AUTO,
        ),
    )
    if page is not None:
        show_themed_dialog(page, dialog, state.data.dark_mode, state.data.light_theme)
    return dialog

