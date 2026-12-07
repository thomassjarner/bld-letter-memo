"""Use the same saved scheme from the activity; freeze only the attempt in progress."""
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import patch

from core.tracer import ScrambleTracer
from data.models import AppData, PracticeSolve
from test_gold_scrambles import GOLD_TESTS
from test_navigation import click_nav, mount, no_client_mount, walk
from test_progressive_memo import letter_scheme


def workspace():
    page, repo = mount()
    a = letter_scheme()
    b = deepcopy(a)
    b.name = 'M2 / 3-style'
    for cat in (b.edges, b.corners):
        cat.stickers = {sticker: chr(65 + (ord(letter)-65+3) % 26) if len(letter)==1 else letter
                        for sticker, letter in cat.stickers.items()}
    repo.data.schemes = {a.name: a, b.name: b}
    repo.data.active_scheme = a.name
    return page, repo, a, b


def pick(field, value):
    field.value = value
    field.on_select(SimpleNamespace(control=field))


def test_switch_from_timer_follows_navigation_and_saved_choice_without_losing_the_scramble_or_history():
    page, repo, a, b = workspace()
    timer = click_nav(page, 'Timer')
    timer._replace_scrambles(GOLD_TESTS[0]['scramble'])
    repo.data.practice_solves.append(PracticeSolve(centiseconds=1212, scramble='F R'))
    before = deepcopy(repo.data.practice_sessions)
    pick(timer.scheme_dropdown, b.name)
    assert timer.current_scramble == GOLD_TESTS[0]['scramble'] and repo.data.practice_sessions == before
    assert AppData.from_dict(repo.data.to_dict()).active_scheme == b.name
    timer._open_current_memo()
    memo = page.root.controls[0].content
    assert memo.scheme_picker.value == b.name and memo.scramble.value == timer.current_scramble
    view = click_nav(page, 'Method Library')
    view._set_mode('library')
    assert view.scheme_picker.value == b.name and view.scheme.name == b.name
    view._set_mode('explorer')
    pick(view.scheme_picker, a.name)
    assert click_nav(page, 'Timer').scheme_dropdown.value == a.name
    hub = click_nav(page, 'Practice')
    hub.open_progressive()
    assert hub.progressive.scheme_dropdown.value == a.name


def test_retrace_a_generated_memo_and_walkthrough_using_the_same_scramble():
    page, repo, a, b = workspace()
    source = GOLD_TESTS[1]['scramble']
    memo = click_nav(page, 'Scramble Memo')
    memo.scramble.value = source
    memo._generate_result(a)
    original = list(memo.last_result.corner_letters)
    pick(memo.scheme_picker, b.name)
    assert memo.scramble.value == source
    assert memo.last_result.corner_letters == ScrambleTracer().trace(source, b).corner_letters != original
    view = click_nav(page, 'Method Library')
    view.open_scramble_analysis(source, b.name, 'edges')
    guided = view.walkthrough
    assert guided.plan.scheme_name == b.name
    pick(view.scheme_picker, a.name)
    assert guided.scheme_name == guided.plan.scheme_name == repo.data.active_scheme == a.name
    assert guided.plan.scramble == source and guided.kind == 'edges'
    assert not any(guided._breaks.values())


def test_timer_keeps_compatible_focused_scrambles_and_freezes_the_picker_while_timing():
    page, repo, a, b = workspace()
    timer = click_nav(page, 'Timer')
    a.three_style_enabled = False
    b.three_style_enabled = True
    b.edge_parity_partner = 'UR'
    with patch.object(timer.generator, 'generate', side_effect=['R U','R D','U F','F D']) as generate:
        pick(timer.session_dropdown, 'Session 2')
        pick(timer.scheme_dropdown, b.name)
        assert timer.current_scramble == 'R U' and generate.call_count == 1
        pick(timer.session_dropdown, 'Session 3')
        pick(timer.scheme_dropdown, a.name)
        assert timer.current_scramble == 'U F' and generate.call_count == 3
        for holding, running in ((True, False), (False, True)):
            timer.holding_space, timer.running = holding, running
            timer._safe_update()
            pick(timer.scheme_dropdown, b.name)
            assert repo.data.active_scheme == a.name and timer.scheme_dropdown.disabled
            assert timer.scheme_dropdown.value == a.name and timer.current_scramble == 'U F'
        timer.holding_space = timer.running = False
        timer._safe_update()
        pick(timer.scheme_dropdown, b.name)
        assert not timer.scheme_dropdown.disabled and timer.current_scramble == 'F D'


def test_progressive_memo_pins_its_plan_and_3style_trainer_pins_its_round():
    page, repo, a, b = workspace()
    hub = click_nav(page, 'Practice')
    hub.open_progressive()
    memo = hub.progressive
    initial = memo.current_scramble = GOLD_TESTS[0]['scramble']
    pick(memo.scheme_dropdown, b.name)
    assert memo.current_scramble == initial and memo.scheme_dropdown in list(walk(memo.header))
    assert memo.scheme_dropdown not in list(walk(memo.stage_panel))
    memo._start()
    plan = memo.run.plan
    assert plan.scheme_name == b.name and memo.scheme_dropdown.disabled
    pick(memo.scheme_dropdown, a.name)
    assert memo.run.plan is plan and memo.scheme_dropdown.value == repo.data.active_scheme == b.name
    memo._cancel()
    assert not memo.scheme_dropdown.disabled
    view = click_nav(page, 'Method Library')
    view._set_mode('trainer','edges')
    trainer = view.trainer
    trainer._start(cases=['UB:UL'])
    assert view.scheme_picker.disabled
    pick(view.scheme_picker, a.name)
    assert trainer.session.scheme.name == view.scheme_picker.value == repo.data.active_scheme == b.name


def test_dictionary_filter_is_independent_of_active_scheme_but_letter_statistics_can_switch_it():
    page, repo, a, b = workspace()
    pairs = click_nav(page, 'Letter Pairs')
    pick(pairs.scheme_filter, b.name)
    assert repo.data.active_scheme == a.name
    pairs.selected_view = 'stats'
    pairs.refresh()
    assert pairs.stats_scheme in list(walk(pairs.stats_scroll))
    pick(pairs.stats_scheme, b.name)
    assert repo.data.active_scheme == b.name and pairs._stats_scheme_name == b.name
    assert click_nav(page, 'Timer').scheme_dropdown.value == b.name
