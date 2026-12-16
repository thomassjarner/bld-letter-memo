from core.messages import message
from ui.language import present, tr
import asyncio
import flet as ft

from data.cloud_client import BrowserCloud
from data.cloud_sync import CloudSync
from data.cloud_endpoint import SYNC_URL
from data.shared_preferences_repository import SharedPreferencesAppDataRepository
from ui.language import configure_language
from core.messages import normalize_language
from ui.design import build_theme, icon_action
from ui.feature_icons import feature_icon
from ui.navigation_motion import route_switcher, set_reduced_motion
from ui.workspace_navigation import WorkspaceNavigation
from ui.theme_colors import apply_palette
from ui.pages.home_page import build_home
from ui.pages.case_library_page import CaseLibraryPage
from ui.pages.letter_pairs_page import LetterPairsPage
from ui.pages.letter_schemes_page import LetterSchemesPage
from ui.pages.practice_page import PracticePage
from ui.pages.practice_hub_page import PracticeHubPage
from ui.pages.scramble_memo_page import ScrambleMemoPage
from ui.pages.settings_page import SettingsPage
from ui.state import AppState

DESTINATIONS = [
    (message('Home'), "home"),
    (message('Letter Schemes'), "schemes"),
    (message('Letter Pairs'), "pairs"),
    (message('Scramble Memo'), "memo"),
    (message('Method Library'), "library"),
    (message('Practice'), "practice"),
    (message('Timer'), "timer"),
    (message('Settings'), "settings"),
]
HOME_INDEX, SCHEMES_INDEX, PAIRS_INDEX, SCRAMBLE_INDEX, METHOD_INDEX, PRACTICE_INDEX, TIMER_INDEX, SETTINGS_INDEX = range(8)


async def main(page: ft.Page):
    page.title = "BLD Letter Memo · 2.71.0"
    page.theme = build_theme()
    page.dark_theme = build_theme(dark=True)
    page.padding = 0
    page.bgcolor = ft.Colors.SURFACE_CONTAINER_LOW

    repository = await SharedPreferencesAppDataRepository.create(page)
    state = AppState(repository)
    if hasattr(repository, "load_language"):
        state.language = await repository.load_language()
    configure_language(page, state.language)
    page.dark_theme = build_theme(dark=True)
    page.theme = build_theme(light_theme=state.data.light_theme)
    page.theme_mode = ft.ThemeMode.DARK if state.data.dark_mode else ft.ThemeMode.LIGHT
    current_index = HOME_INDEX
    popout_open = False

    schemes_page = LetterSchemesPage(data=state)
    pairs_page = LetterPairsPage(data=state)
    scramble_page = ScrambleMemoPage(data=state)
    settings_page = SettingsPage(data=state)
    method_page = CaseLibraryPage(data=state)

    save_status = [ft.Text(tr('Saved'), size=11, color=ft.Colors.ON_SURFACE_VARIANT) for _ in range(3)]

    def on_save_status(status):
        for control in save_status:
            control.value = present(status)
            if control.page is not None:
                control.update()
    state.on_save_status(on_save_status)

    def open_scramble_from_practice(scramble):
        scramble_page.scramble.value = scramble
        scramble_page.error.value = ""
        scramble_page.last_result = None
        scramble_page.details.value = ""
        scramble_page._render_result()
        navigate_to(SCRAMBLE_INDEX)
        if scramble_page.page is not None:
            scramble_page.update()

    def open_analysis_from_timer(scramble, kind):
        method_page.open_scramble_analysis(scramble, state.data.active_scheme, kind)
        navigate_to(METHOD_INDEX)

    # Preserve 2.20.2's separate control instances and asynchronous focus.
    timer_page = PracticePage(data=state)
    timer_page.open_memo_callback = open_scramble_from_practice
    timer_page.open_analysis_callback = open_analysis_from_timer
    timer_page.open_practice_callback = lambda: navigate_to(PRACTICE_INDEX)
    timer_page.show_timer(update=False)
    practice_page = PracticeHubPage(data=state)
    practice_page.open_memo_callback = open_scramble_from_practice
    practice_page.open_timer_callback = lambda: navigate_to(TIMER_INDEX)
    practice_page.open_scheme_callback = lambda: navigate_to(SCHEMES_INDEX)
    scramble_page.open_scheme_callback = lambda: navigate_to(SCHEMES_INDEX)
    practice_page.show_menu(update=False)

    def open_home_destination(name):
        if name == "progress_words":
            pairs_page.open_word_progress()
            navigate_to(PAIRS_INDEX)
        elif name in ("progress_corners", "progress_edges"):
            method_page.continue_study(name.split("_")[1], lambda: navigate_to(METHOD_INDEX, refresh=False))
        elif name == "Method Library":
            method_page._set_mode("overview")
            navigate_to(METHOD_INDEX)
        elif name == "Scramble walkthrough":
            method_page._set_mode("walkthrough")
            navigate_to(METHOD_INDEX)
        elif name == "Algorithm Playground":
            method_page._set_mode("explorer")
            navigate_to(METHOD_INDEX)
        elif name == "Progressive Memo":
            practice_page.open_progressive()
            navigate_to(PRACTICE_INDEX)
        elif name in ("3-style corner trainer", "3-style edge trainer"):
            method_page._set_mode("trainer", "edges" if name == "3-style edge trainer" else "corners")
            navigate_to(METHOD_INDEX)
        else:
            navigate_to(next(i for i, (label, _) in enumerate(DESTINATIONS) if label == name))

    practice_page.open_trainer_callback = lambda: open_home_destination(message('3-style corner trainer'))
    practice_page.open_edge_trainer_callback = lambda: open_home_destination(message('3-style edge trainer'))
    home_page = build_home(open_home_destination, data=state)
    pages = [home_page, schemes_page, pairs_page, scramble_page, method_page, practice_page, timer_page, settings_page]
    for i, view in enumerate(pages):
        view.key = f"workspace_{i}"
    content_area = route_switcher(home_page, left=0, right=0, top=64, bottom=0)

    def apply_dark_mode(enabled):
        page.theme = build_theme(light_theme=state.data.light_theme)
        page.theme_mode = ft.ThemeMode.DARK if enabled else ft.ThemeMode.LIGHT
        settings_page.dark_mode_switch.value = enabled
        settings_page.refresh_appearance()
        # Memo spans use computed cycle colors rather than semantic color tokens.
        scramble_page.refresh(update=False)
        practice_page.refresh(update=False)
        method_page.refresh(update=False)
        rebuild_navigation(update=False)
        page.update()
    settings_page.theme_callback = apply_dark_mode

    def apply_light_theme():
        page.theme = build_theme(light_theme=state.data.light_theme)
        rebuild_navigation(update=False)
        page.update()
    settings_page.light_theme_callback = apply_light_theme

    def toggle_theme(e):
        enabled = not state.data.dark_mode
        state.set_dark_mode(enabled)
        apply_dark_mode(enabled)

    def theme_button():
        return icon_action(ft.Icons.LIGHT_MODE_OUTLINED if state.data.dark_mode else ft.Icons.DARK_MODE_OUTLINED,
                           message('Switch to light mode') if state.data.dark_mode else message('Switch to dark mode'), toggle_theme,
                           size=40)

    def brand(compact=False):
        return ft.Row([
            ft.Icon(ft.Icons.VIEW_IN_AR_OUTLINED, size=28, color=ft.Colors.PRIMARY, key="brand_mark"),
            *([] if compact else [ft.Column([
                ft.Text("BLD Letter Memo", size=16, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE),
                ft.Text(tr("Blindfold training · v{0}", "2.71.0"), size=10, color=ft.Colors.ON_SURFACE_VARIANT),
            ], spacing=1)]),
        ], spacing=9, tight=True)

    def nav_label(index):
        return {METHOD_INDEX: message("3-style algorithms"), TIMER_INDEX: message("Solve timer"),
                SCRAMBLE_INDEX: message("Trace a scramble"), PRACTICE_INDEX: message("Practice menu")
                }.get(index, DESTINATIONS[index][0])

    def nav_button(index, compact=False):
        label, icon = nav_label(index), DESTINATIONS[index][1]
        selected = index == current_index
        color = ft.Colors.ON_PRIMARY_CONTAINER if selected else ft.Colors.ON_SURFACE_VARIANT
        content = ft.Row([
            feature_icon(icon, size=18, selected=selected),
            ft.Text(present(label), size=13 if compact else 14, color=color, weight=ft.FontWeight.W_600,
                    max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
        ], spacing=8, tight=True)
        return ft.TextButton(
            content=present(content), tooltip=present(label), height=40, width=156 if compact else None,
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.PRIMARY_CONTAINER if selected else ft.Colors.TRANSPARENT,
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding.symmetric(horizontal=8 if compact else 9, vertical=8),
                alignment=ft.Alignment.CENTER_LEFT,
            ), on_click=lambda e, i=index: navigate_to(i),
        )

    def restore_training_focus(e=None):
        # Closing a menu must return Space/typing to the active training tool.
        if current_index == TIMER_INDEX:
            if not timer_page.running:
                timer_page._reset_hold_state()
                timer_page._safe_update()
            timer_page.set_active(True)
        elif current_index == PRACTICE_INDEX:
            practice_page.set_active(True)

    top_nav = ft.Container(left=0, right=0, top=0, height=60,
        padding=ft.Padding.symmetric(horizontal=16, vertical=8), bgcolor=ft.Colors.SURFACE,
        border=ft.Border(bottom=ft.BorderSide(1, ft.Colors.OUTLINE_VARIANT)))
    sidebar_nav = ft.Container(left=0, top=0, bottom=0, width=172, padding=8,
        bgcolor=ft.Colors.SURFACE, border=ft.Border(right=ft.BorderSide(1, ft.Colors.OUTLINE_VARIANT)))
    popout_panel = ft.Container(left=12, bottom=64, width=240, padding=8,
        bgcolor=ft.Colors.SURFACE, border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
        border_radius=10, visible=False)

    def toggle_popout(e=None):
        nonlocal popout_open
        popout_open = not popout_open
        popout_panel.visible = popout_open
        if popout_panel.page is not None: popout_panel.update()
        if not popout_open: restore_training_focus()

    popout_button = ft.Container(
        ft.FilledButton(tr('Menu'), icon=ft.Icons.MENU, on_click=toggle_popout),
        left=12, bottom=12,
    )

    def nav_group(label, icon, indices):
        selected = current_index in indices
        color = ft.Colors.ON_PRIMARY_CONTAINER if selected else ft.Colors.ON_SURFACE_VARIANT
        def choose(index):
            if index == PRACTICE_INDEX and practice_page.mode != "menu":
                practice_page.show_menu(update=False)
            navigate_to(index)
        items = [ft.PopupMenuItem(content=present(nav_label(index)), height=44,
                                  on_click=lambda e, i=index: choose(i)) for index in indices]
        if PRACTICE_INDEX in indices:
            items.insert(1, ft.PopupMenuItem(content=tr("Practice memo"), height=44,
                         on_click=lambda e: open_home_destination("Progressive Memo")))
        return ft.PopupMenuButton(
            content=ft.Container(ft.Row([
                feature_icon(icon, size=18, selected=selected),
                ft.Text(present(label), size=14, weight=ft.FontWeight.W_600, color=color),
                ft.Icon(ft.Icons.KEYBOARD_ARROW_DOWN, size=17, color=color),
            ], spacing=7, tight=True), bgcolor=ft.Colors.PRIMARY_CONTAINER if selected else None,
            height=40, padding=ft.Padding.symmetric(horizontal=10), border_radius=8),
            menu_position=ft.PopupMenuPosition.UNDER, border_radius=8, padding=0,
            items=items, on_cancel=restore_training_focus)

    previous_viewport = previous_palette = None

    def rebuild_navigation(update=True):
        nonlocal previous_viewport, previous_palette
        page.bgcolor = build_theme(state.data.dark_mode, state.data.light_theme).color_scheme.surface_container_low
        width = page.width or 1200
        compact = width < 1100
        # A full page menu makes every destination reachable on small screens.
        style = state.data.navigation_style
        if style == "compact_sidebar" and width < 700:
            style = "top_tabs"
        top_nav.visible = style == "top_tabs"
        sidebar_nav.visible = style == "compact_sidebar"
        popout_button.visible = style == "popout"
        popout_panel.visible = style == "popout" and popout_open
        nav_row = ft.Row([
            nav_button(HOME_INDEX),
            nav_group(message("Letters & words"), "pairs", (SCHEMES_INDEX, PAIRS_INDEX)),
            nav_group(message("Memo practice"), "memo", (SCRAMBLE_INDEX, PRACTICE_INDEX)),
            nav_button(METHOD_INDEX), nav_button(TIMER_INDEX),
        ], spacing=6, scroll=ft.ScrollMode.AUTO, expand=True)
        page_menu = ft.PopupMenuButton(icon=ft.Icons.MENU, tooltip=tr('Open navigation'), icon_size=20,
            width=40, height=40, bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST, icon_color=ft.Colors.PRIMARY,
            menu_position=ft.PopupMenuPosition.UNDER, on_cancel=restore_training_focus, items=[
                ft.PopupMenuItem(content=ft.Row([
                    feature_icon(icon, size=18),
                    ft.Text(present(nav_label(i)), size=14, color=ft.Colors.ON_SURFACE, expand=True),
                    ft.Icon(ft.Icons.CHECK, size=17, color=ft.Colors.PRIMARY, visible=i == current_index),
                ], spacing=10, width=210), height=44,
                    on_click=lambda e, index=i: navigate_to(index), data=label)
                for i, (label, icon) in enumerate(DESTINATIONS)])
        save_status[0].visible = width >= 580
        settings = icon_action(ft.Icon(ft.Icons.SETTINGS_OUTLINED, size=19, semantics_label=tr("Settings")), message("Settings"),
                               lambda e: navigate_to(SETTINGS_INDEX), size=40,
                               selected=current_index == SETTINGS_INDEX)
        tools = ft.Row([save_status[0], settings, theme_button()], spacing=4, tight=True)
        top_nav.height = 60
        top_nav.content = ft.Row([
            brand(compact=width < 700),
            ft.Text(present(nav_label(current_index)), size=14, weight=ft.FontWeight.W_600,
                    color=ft.Colors.ON_SURFACE, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS,
                    expand=True, key="current_destination"),
            page_menu, tools,
        ], spacing=6) if compact else ft.Row([brand(), nav_row, tools], spacing=18)
        sidebar_nav.content = ft.Column([
            ft.Row([brand(compact=True), ft.Text("BLD Letter Memo", size=13, weight=ft.FontWeight.W_600,
                    color=ft.Colors.ON_SURFACE, expand=True)], spacing=8, height=44),
            ft.Divider(height=8),
            ft.Column([nav_button(i, compact=True) for i in range(SETTINGS_INDEX)],
                      spacing=4, scroll=ft.ScrollMode.AUTO, expand=True),
            nav_button(SETTINGS_INDEX, compact=True),
            ft.Row([save_status[1], theme_button()], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        ], spacing=6)
        popout_panel.content = ft.Column([
            *[nav_button(i) for i in range(len(DESTINATIONS))], ft.Divider(height=8),
            ft.Row([save_status[2], theme_button()], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        ], spacing=3, tight=True, scroll=ft.ScrollMode.AUTO,
           horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
        popout_panel.height = min(450, max(160, (page.height or 800) - 88))
        inset = 0 if width < 320 else 12 if width < 700 else 20
        content_area.left = (172 if style == "compact_sidebar" else 0) + inset
        content_area.right = inset
        content_area.top = (top_nav.height if style == "top_tabs" else 0) + 12
        content_area.bottom = 64 if style == "popout" else 12
        viewport = (max(1,width - content_area.left - content_area.right),
                    max(1,(page.height or 800) - content_area.top - content_area.bottom))
        # A tab click doesn't resize every hidden workspace or repaint every
        # offscreen sticker. Only a geometry/palette change needs that pass.
        for view in (home_page, timer_page, pairs_page, schemes_page, practice_page, method_page):
            if viewport != previous_viewport or view is pages[current_index]:
                view.set_viewport(*viewport)
        previous_viewport = viewport
        # AnimatedSwitcher lays out its child loosely; even short pages need the
        # full viewport so headers stay aligned with long, scrollable pages.
        for view in (settings_page, scramble_page):
            view.width, view.height = viewport
        palette = (state.data.dark_mode, state.data.light_theme, state.language)
        for view in (pages if palette != previous_palette else (pages[current_index],)):
            apply_palette(view, state.data.dark_mode, state.data.light_theme)
        previous_palette = palette
        for chrome in (top_nav, sidebar_nav, popout_panel, popout_button):
            apply_palette(chrome, state.data.dark_mode, state.data.light_theme)
        if update:
            page.update()

    def apply_navigation_style(style):
        nonlocal popout_open
        popout_open = False
        rebuild_navigation()
    settings_page.navigation_callback = apply_navigation_style

    language_lock = asyncio.Lock()

    async def change_language(code):
        # Two rapid selections must reach storage in the same order as the UI.
        async with language_lock:
            await apply_language_choice(code)

    async def apply_language_choice(code):
        code = normalize_language(code)
        if code == state.language:
            return
        try:
            await repository.save_language(code)
        except Exception:
            settings_page.language_picker.value = state.language
            settings_page.language_hint.value = tr('Could not save the language on this device. Please try again.')
            page.update()
            return
        state.language = code
        configure_language(page, code)
        page.theme = build_theme(light_theme=state.data.light_theme)
        page.dark_theme = build_theme(dark=True)
        settings_page.language_picker.value = code
        settings_page.language_hint.value = tr('Applies to this browser. Your letters, words and algorithms stay as entered.')
        settings_page.account.render()
        rebuild_navigation()

    settings_page.language_callback = change_language
    cloud = None

    def navigate_to(index, *, refresh=True):
        nonlocal current_index, popout_open
        if index == HOME_INDEX and current_index not in (HOME_INDEX, SETTINGS_INDEX):
            previous = current_index
            label = nav_label(previous)
            if previous == METHOD_INDEX:
                label = method_page.section_buttons[method_page.mode].content
                if method_page.mode == "trainer":
                    label = message("Edge trainer") if method_page.kind == "edges" else message("Corner trainer")
                elif method_page.mode == "overview":
                    label = nav_label(previous)
            elif previous == PRACTICE_INDEX and practice_page.mode == "progressive":
                label = message("Progressive Memo")
            home_page.remember(label, lambda e: navigate_to(previous))
            home_page.resume.visible = previous != TIMER_INDEX
        current_index = index
        target = pages[index]
        if refresh and hasattr(target, "refresh"):
            target.refresh(update=False)
        content_area.content = present(target)
        popout_open = False
        rebuild_navigation(update=False)
        page.update()
        timer_page.set_active(index == TIMER_INDEX)
        practice_page.set_active(index == PRACTICE_INDEX)
        method_page.set_active(index == METHOD_INDEX)
        history.entered(workspace_names[index])
        if cloud and cloud.ready and index in (HOME_INDEX, SETTINGS_INDEX) and not cloud.differences:
            cloud.request()

    workspace_names = ("home", "letter-schemes", "letter-pairs", "scramble-memo",
                       "methods", "practice", "timer", "settings")
    history = WorkspaceNavigation(page, dict(zip(workspace_names, pages)),
                                  lambda name, **kwargs: navigate_to(workspace_names.index(name), **kwargs))
    page.on_route_change = lambda e: history.visit(e.route)

    def on_resize(e):
        # Reflow the existing timer body for every size change; its keyboard
        # listener and active solve stay intact even within one nav breakpoint.
        rebuild_navigation()

    state.on_change(lambda: pairs_page.refresh() if content_area.content is pairs_page else None)
    page.on_keyboard_event = lambda e: schemes_page.handle_keyboard_event(e) if content_area.content is schemes_page else None
    page.on_resize = on_resize
    if SYNC_URL:
        def app_visibility(e):
            if cloud and cloud.ready and e.state==ft.AppLifecycleState.RESUME:
                cloud.request()
        page.on_app_lifecycle_state_change=app_visibility
    page.add(ft.Stack([content_area, top_nav, sidebar_nav, popout_panel, popout_button],
                      expand=True, fit=ft.StackFit.EXPAND))
    rebuild_navigation()
    initial_route = getattr(page, "route", "/")
    history.visit(initial_route)

    if isinstance(page, ft.Page):
        async def read_motion_preference():
            try:
                flags = await ft.SemanticsService().get_accessibility_features()
            except (RuntimeError, ValueError, TimeoutError, ft.FletException):
                return  # Older clients use Flutter's native animation behavior.
            page._bld_reduced_motion = flags.disable_animations or getattr(flags, "reduce_motion", False)
            if page._bld_reduced_motion:
                for host in (content_area, practice_page.switcher):
                    set_reduced_motion(host, True)
                page.update()
        page.run_task(read_motion_preference)

    async def start_cloud():
        nonlocal cloud
        try:
            client = await BrowserCloud.open()
            if not client:
                return
            cloud = CloudSync(state, repository, client, page.run_task,
                              safe=lambda: current_index in (HOME_INDEX, SETTINGS_INDEX))
            settings_page.account.cloud = cloud
            cloud.changed = lambda: settings_page.account.render(update=current_index==SETTINGS_INDEX)
            def refresh_workspace():
                home_page.refresh(update=False)
                settings_page.dark_mode_switch.value = state.data.dark_mode
                settings_page.navigation_style_dropdown.value = state.data.navigation_style
                settings_page.refresh_appearance()
                page.theme_mode = ft.ThemeMode.DARK if state.data.dark_mode else ft.ThemeMode.LIGHT
                page.theme = build_theme(light_theme=state.data.light_theme)
                rebuild_navigation()
            cloud.applied = refresh_workspace
            state.on_save_status(cloud.local_saved)
            # Older clients may report "/" even on the special WCA return URL.
            if client.returning and initial_route == "/" and current_index == HOME_INDEX:
                navigate_to(SETTINGS_INDEX)
            await cloud.initialize()
        except Exception:
            settings_page.account.unavailable = message('Could not open cloud sync. Your local workspace is still available.')
            settings_page.account.cloud = None
            settings_page.account.render(update=current_index==SETTINGS_INDEX)
    if SYNC_URL: page.run_task(start_cloud)


def run():
    ft.run(main, route_url_strategy="hash")


if __name__ == "__main__":
    run()
