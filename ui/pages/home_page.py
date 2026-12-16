"""Home groups direct actions by the solver's goal."""
import flet as ft

from core.messages import message
from core.pairs import get_active_pairs
from ui.training_progress import case_progress, meter, word_progress
from core.tracer import ScrambleTracer
from data.models import CategoryScheme, LetterScheme
from ui.home_art import cube_diagram, home_icon, sample_art
from ui.language import present, tr
from ui.theme_colors import ThemeAwarePage, show_themed_dialog

HOME_GROUPS = (
    ("letters", message("Letters & memo"), (
        ("schemes", message("Set up your letter scheme"), message("Give each sticker a letter and choose your buffers."), "Letter Schemes"),
        ("pairs", message("Build a word list"), message("Turn letter pairs into words you can picture."), "Letter Pairs"),
        ("memo", message("Trace a scramble"), message("See how your stickers turn into a sequence of letters."), "Scramble Memo"),
    )),
    ("recall", message("Recall drills"), (
        ("progressive", message("Practice memo"), message("Memorize a scramble in pairs, then type it from memory."), "Progressive Memo"),
        ("trainer", message("Drill corners"), message("Recall 3-style algorithms with the UFR buffer."), "3-style corner trainer"),
        ("edge_trainer", message("Drill edges"), message("Recall 3-style algorithms with the UF buffer."), "3-style edge trainer"),
    )),
    ("algorithms", message("3-style algorithms"), (
        ("library", message("Find an algorithm"), message("Browse corner and edge cases and save your favorites."), "Method Library"),
        ("walkthrough", message("Replay a solution"), message("Follow each step of a scramble on the 3D cube."), "Scramble walkthrough"),
        ("playground", message("Test an algorithm"), message("Enter moves or a commutator to see which pieces move."), "Algorithm Playground"),
    )),
)

SAMPLE = "R2 U R U R' U' R' U' R' U R'"


def sample_trace():
    scheme = LetterScheme("BC", corners=CategoryScheme("UFR", "UFR"),
                          edges=CategoryScheme("UF", "UF", {"UR": "B", "UL": "C"}))
    return ScrambleTracer().trace(SAMPLE, scheme)


@ft.control
class HomePage(ThemeAwarePage, ft.Column):
    def set_viewport(self, width, height):
        self.width, self.height = width, height
        available = min(1200, width)
        slim = available < 600
        self.body.width = available
        self._layout_progress(available)
        self.hero_title.size = 29 if slim else 34 if available < 1060 else 40
        self.hero.padding = 18 if slim else 32
        self.art.visible = available >= (1150 if len(self.progress_links) == 3 else 900)
        self.small_cube.visible = available >= 342 and not self.art.visible
        self.hero_actions.controls[0].style.padding = ft.Padding.symmetric(horizontal=12 if slim else 19)
        self.hero_actions.controls[1].style.padding = ft.Padding.symmetric(horizontal=10 if slim else 15)
        self.hero_actions.spacing = 8 if slim else 12
        self.body.spacing = 20 if slim else 32
        wide = available >= 960
        if self.directory.content is None or wide != isinstance(self.directory.content, ft.Row):
            for group in self.groups:
                group.expand = wide
            self.directory.content = (ft.Row(self.groups, spacing=32, vertical_alignment=ft.CrossAxisAlignment.START)
                                      if wide else ft.Column(self.groups, spacing=20, tight=True))
        for key, button in self.launch_buttons.items():
            if key != "timer":
                button.height = 116 if available < 340 else 98 if slim or (wide and available < 1140) else 88

    def _layout_progress(self, available):
        cards = list(self.progress_links.values())
        stacked = available < 555 or (len(cards) == 3 and available < 770)
        for card in cards:
            card.expand = not stacked
        self.progress.content = (ft.Column(cards, spacing=7, tight=True,
                                            horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
                                 if stacked else ft.Row(cards, spacing=10))
        self.progress.visible = bool(cards)

    def refresh(self, update=True):
        self.progress_links = {}
        if self.data is None:
            return
        data = self.data.data
        words = word_progress(data.global_words, get_active_pairs(data.schemes)) if data.global_words else None
        if words and words.done:
            action = tr('Show missing words') if words.done < words.total else tr('Open dictionary')
            self._progress_link('words', tr('Letter pairs'), words,
                                tr('{0} / {1} with words', words.done, words.total), action)
        for kind, title in [('corners', tr('Corner cases')), ('edges', tr('Edge cases'))]:
            counts = case_progress(data.corner_case_library, kind)
            if counts.done or counts.learning:
                label = (tr('{0} / {1} learned · {2} learning', counts.done, counts.total, counts.learning)
                         if counts.learning else tr('{0} / {1} learned', counts.done, counts.total))
                action = (tr('Review a case in progress') if counts.learning else
                          tr('Open a new case') if counts.done < counts.total else tr('Review cases'))
                self._progress_link(kind, title, counts, label, action)
        active = bool(self.progress_links)
        self.intro.visible = not active
        self.hero_title.value = tr('Continue training') if active else tr('What do you want to practice?')
        if self.body.width:
            self.set_viewport(self.width, self.height)
        if update:
            self.update()

    def _progress_link(self, kind, title, counts, summary, action):
        self.progress_links[kind] = ft.TextButton(
            ft.Column([
                ft.Row([ft.Text(title, size=16, weight=ft.FontWeight.W_600, expand=True,
                                color=ft.Colors.ON_SURFACE),
                        ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE if counts.done == counts.total
                                else ft.Icons.ARROW_FORWARD, size=18, color=ft.Colors.PRIMARY)], spacing=4),
                ft.Text(summary, size=13, weight=ft.FontWeight.W_400, color=ft.Colors.ON_SURFACE_VARIANT),
                meter(counts),
            ], spacing=6, tight=True, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            key='home_progress_' + kind, tooltip=action, on_click=lambda e: self.navigate('progress_' + kind),
            style=ft.ButtonStyle(bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                                 shape=ft.RoundedRectangleBorder(radius=12),
                                 padding=ft.Padding.symmetric(horizontal=14, vertical=18)))

    def remember(self, label, reopen):
        self.resume.content = tr("Back to {0}", label)
        self.resume.on_click = reopen
        self.resume.visible = True

    def _sample(self, e):
        trace = sample_trace()
        targets = []
        for target in ["UF", *trace.edge_targets, "UF"]:
            if targets:
                targets.append(ft.Icon(ft.Icons.ARROW_FORWARD, size=16, color=ft.Colors.PRIMARY))
            targets.append(ft.Text(target, size=17, weight=ft.FontWeight.W_600, color=ft.Colors.PRIMARY))
        def close(e):
            self.page.pop_dialog()

        def setup(e):
            close(e)
            self.launch_buttons["schemes"].on_click(e)

        dialog = ft.AlertDialog(
            title=ft.Text(tr("From scramble to word"), size=22, weight=ft.FontWeight.W_600),
            scrollable=True,
            content=ft.Container(ft.Column([
                ft.Text(tr("Try these moves on a solved cube with white on top and green in front.")),
                ft.Text(SAMPLE, selectable=True, size=17, font_family="monospace", color=ft.Colors.PRIMARY),
                ft.Divider(height=10),
                ft.Text(tr("Start at the top front edge (UF). Follow the piece to its home, then repeat until you return to UF.")),
                ft.Row(targets, spacing=5, wrap=True),
                ft.Text(tr("In this sample scheme the top right sticker (UR) is B and the top left (UL) is C.")),
                ft.Text(tr("{0}  ·  bicycle", trace.edge_memo), size=22, weight=ft.FontWeight.W_600,
                        color=ft.Colors.PRIMARY),
                ft.Text(tr("Picture a bicycle. The B and C in bicycle give you the two targets in order.")),
            ], spacing=12, tight=True), width=430),
            actions=[ft.TextButton(tr("Close"), on_click=close),
                     ft.FilledButton(tr("Set up my letters"), on_click=setup)])
        show_themed_dialog(self.page, dialog, self.data.data.dark_mode, self.data.data.light_theme)


def build_home(navigate, data=None):
    home = HomePage(data=data, expand=True, scroll=ft.ScrollMode.AUTO,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    home.hero_title = ft.Text(tr("What do you want to practice?"), weight=ft.FontWeight.W_700,
        style=ft.TextStyle(height=1.12, letter_spacing=-.8), color=ft.Colors.ON_SURFACE)
    timer = ft.FilledButton(ft.Row([
        ft.Icon(ft.Icons.TIMER_OUTLINED, size=22, color=ft.Colors.ON_PRIMARY, key="home_timer_icon"), ft.Text(tr("Time a solve"), size=16, weight=ft.FontWeight.W_600,
                                   color=ft.Colors.ON_PRIMARY),
    ], spacing=9, tight=True), height=46, key='home_open_timer', on_click=lambda e: navigate('Timer'),
        style=ft.ButtonStyle(padding=ft.Padding.symmetric(horizontal=19)))
    sample = ft.OutlinedButton(tr("Try a sample"), height=46, icon=ft.Icons.PLAY_ARROW_ROUNDED,
        style=ft.ButtonStyle(side=ft.BorderSide(1, ft.Colors.PRIMARY),
                            text_style=ft.TextStyle(size=16, weight=ft.FontWeight.W_600),
                            padding=ft.Padding.symmetric(horizontal=15)), on_click=home._sample)
    home.resume = ft.TextButton("", visible=False, height=44, icon=ft.Icons.REPLAY,
                                style=ft.ButtonStyle(text_style=ft.TextStyle(size=15)))
    home.hero_actions = ft.Row([timer, sample, home.resume], wrap=True, run_spacing=8)
    home.art = sample_art()
    home.small_cube = cube_diagram(67)
    home.hero_title.expand = True
    home.navigate = navigate
    home.progress_links = {}
    home.progress = ft.Container(visible=False)
    home.intro = ft.Text(tr("New to blindfold solving? Try a sample to see how a scramble becomes a word."),
                         size=16, color=ft.Colors.ON_PRIMARY_CONTAINER)
    home.hero = ft.Container(ft.Row([
        ft.Column([ft.Row([home.hero_title, home.small_cube], spacing=8),
                   home.intro, home.progress,
                   ft.Container(home.hero_actions, padding=ft.Padding.only(top=9))],
                  spacing=12, tight=True, expand=True),
        home.art,
    ], spacing=20), bgcolor=ft.Colors.PRIMARY_CONTAINER, border_radius=18)
    home.launch_buttons = {'timer': timer}
    home.groups = []
    for key, heading, entries in HOME_GROUPS:
        rows = [ft.Text(present(heading), size=22, weight=ft.FontWeight.W_600,
                        color=ft.Colors.ON_SURFACE, style=ft.TextStyle(letter_spacing=-.35)),
                ft.Divider(height=16, color=ft.Colors.OUTLINE_VARIANT)]
        for icon, name, detail, destination in entries:
            button = ft.TextButton(
                content=ft.Row([
                    ft.Container(home_icon(icon), width=46, alignment=ft.Alignment.CENTER),
                    ft.Column([
                        ft.Text(present(name), size=18, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE),
                        ft.Text(present(detail), size=14, weight=ft.FontWeight.W_400, color=ft.Colors.ON_SURFACE_VARIANT),
                    ], spacing=4, tight=True, expand=True),
                    ft.Icon(ft.Icons.CHEVRON_RIGHT, size=20, color=ft.Colors.ON_SURFACE_VARIANT),
                ], spacing=12),
                key=f"home_open_{icon}", data=destination, tooltip=tr('Open {0}: {1}', name, detail),
                style=ft.ButtonStyle(
                    padding=ft.Padding.symmetric(horizontal=6, vertical=4),
                    shape=ft.RoundedRectangleBorder(radius=10),
                    alignment=ft.Alignment.CENTER_LEFT,
                    bgcolor={ft.ControlState.DEFAULT: ft.Colors.TRANSPARENT,
                             ft.ControlState.FOCUSED: ft.Colors.PRIMARY_CONTAINER}),
                on_click=lambda e, target=destination: navigate(target))
            home.launch_buttons[icon] = button
            rows.append(button)
        home.groups.append(ft.Column(rows, spacing=4, tight=True, key=f"home_group_{key}",
                                     horizontal_alignment=ft.CrossAxisAlignment.STRETCH))
    home.directory = ft.Container()
    home.body = ft.Column([
        home.hero,
        home.directory,
        ft.Row([
            ft.Icon(ft.Icons.SAVE_OUTLINED, size=17, color=ft.Colors.ON_SURFACE_VARIANT),
            ft.Text(tr('Your workspace saves in this browser. Export a backup in Settings to keep a copy.'),
                    size=12, color=ft.Colors.ON_SURFACE_VARIANT, expand=True),
            ft.TextButton(tr('Settings'), key="home_open_settings", on_click=lambda e: navigate('Settings')),
        ], spacing=8),
    ], tight=True, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
    home.controls = [ft.Container(home.body, padding=ft.Padding.symmetric(vertical=12))]
    home.refresh(update=False)
    home.set_viewport(1200, 800)
    return home
