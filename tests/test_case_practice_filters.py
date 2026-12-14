from copy import deepcopy
from random import Random
from types import SimpleNamespace

from core.corner_walkthrough import build_plan
from core.learned_scrambles import eligible_keys
from core.scramble_generator import ScrambleGenerator
from data.cloud_merge import merge, validate
from data.models import AppData, CornerCaseRecord
from test_activity_scheme_switching import pick, workspace
from test_learned_practice import toggle
from test_navigation import click_nav, no_client_mount
from ui.components.timer_case_filters import defaults


def ids(source, scheme, records, kind):
    plan = build_plan(source, scheme, records, kind)
    assert not plan.trace_field('cycle_breaks') and not plan.parity_target and not plan.remaining_twists
    return [p.case_id for step in plan.steps for p in step.parts]


def test_full_timer_applies_independent_drafts_without_leaving_timer_or_changing_records():
    page, repo, scheme, _ = workspace()
    records = repo.data.corner_case_library = {
        'UBL:UBR': CornerCaseRecord(status='learned'), 'UB:UL': CornerCaseRecord(status='learning', favorite=True),
        'UB:UR': CornerCaseRecord(status='learning'), 'FR:UL': CornerCaseRecord(status='learning', favorite=True)}
    before = deepcopy(repo.data.practice_sessions)
    timer = click_nav(page, 'Timer')
    original = timer.current_scramble
    editor = timer._open_case_filters()
    assert editor.drafts == defaults()
    editor.picker.selected = ['edges']
    editor._switch(SimpleNamespace(control=editor.picker))
    for k,c in editor.statuses.items(): c.value = k == 'learning'
    for k,c in editor.subsets.items(): c.value = k == 'U/U'
    editor.first.value, editor.second.value, editor.favorites.value = 'UB', 'UL', True
    editor._edit()
    assert tuple(eligible_keys(records, 'edges', editor.drafts)) == ('UB:UL',)
    assert timer.current_scramble == original and timer.case_filters is None and not timer.learned_only
    editor._apply()
    assert timer.learned_only and timer.learned_switch.label == 'Filtered cases' and timer.activity_tab == 'train'
    assert ids(timer.current_scramble, scheme, records, 'corners') == ['UBL:UBR']
    assert ids(timer.current_scramble, scheme, records, 'edges') == ['UB:UL']
    assert repo.data.practice_sessions == before
    pick(timer.session_dropdown, 'Session 2')
    assert not timer.learned_only and timer.case_filters is None
    separate = timer._open_case_filters()
    separate._learning()
    separate.favorites.value = True
    separate.first.value = 'UB'
    separate._edit()
    separate._apply()
    assert ids(timer.current_scramble, scheme, records, 'edges') == ['UB:UL']
    assert not ids(timer.current_scramble, scheme, records, 'corners')
    records['UB:UL'].favorite = False
    timer.refresh(update=False)
    assert not timer.current_scramble and 'No cases match' in timer._scramble_error
    assert timer._open_case_filters().apply_button.disabled
    toggle(timer.learned_switch, False)
    assert timer.current_scramble and not timer._scramble_error
    pick(timer.session_dropdown, 'Session 1')
    assert timer.learned_only and timer.case_filters == editor.drafts
    assert ids(timer.current_scramble, scheme, records, 'corners') == ['UBL:UBR']


def test_filter_shortcuts_are_scoped_and_cancel_preserves_the_timer():
    page, repo, _, _ = workspace()
    timer = click_nav(page, 'Timer')
    original = timer.current_scramble
    editor = timer._open_case_filters()
    assert editor.apply_button.disabled and editor.summary.value == 'No matching cases'
    editor._all()
    assert not editor.apply_button.disabled
    assert editor.drafts['edges'] == defaults()['edges']
    editor._toggle_layers()
    assert not editor.drafts['corners'].subsets and editor.apply_button.disabled
    editor._toggle_layers()
    assert not editor.apply_button.disabled
    editor._learned()
    assert editor.drafts == defaults()
    editor._all()
    editor._cancel()
    assert timer.current_scramble == original and timer.case_filters is None and not timer.learned_only


def test_unrecorded_cases_are_new_and_empty_piece_pool_is_intentionally_skipped():
    from dataclasses import replace
    _, _, scheme, _ = workspace()
    f = defaults()
    f['corners'] = replace(f['corners'], statuses=frozenset())
    f['edges'] = replace(f['edges'], first='UB', second='UL', statuses=frozenset({'new','learning'}))
    gen = ScrambleGenerator(Random(173))
    assert eligible_keys({}, 'all', f) == ('UB:UL',)
    source = gen.generate(scheme=scheme, case_filters=f)
    assert not ids(source, scheme, {}, 'corners') and ids(source, scheme, {}, 'edges') == ['UB:UL']


def test_cycle_break_setting_round_trips_old_backups_and_cloud_without_touching_a_scheme():
    page, repo, scheme, _ = workspace()
    settings = click_nav(page, 'Settings')
    original = validate(repo.data.to_dict())
    assert 'practice_allow_cycle_breaks' not in original and not settings.cycle_break_switch.value
    toggle(settings.cycle_break_switch, True)
    enabled = validate(repo.data.to_dict())
    assert AppData.from_dict(enabled).practice_allow_cycle_breaks and set(enabled)-set(original) == {'practice_allow_cycle_breaks'}
    remote = deepcopy(original); remote['global_words']['QQ'] = 'queen'
    both, conflicts = merge(original, enabled, remote)
    assert not conflicts and both['practice_allow_cycle_breaks'] and both['global_words']['QQ'] == 'queen'
    toggle(settings.cycle_break_switch, False)
    assert repo.data.to_dict() == original and not AppData.from_dict(original).practice_allow_cycle_breaks
