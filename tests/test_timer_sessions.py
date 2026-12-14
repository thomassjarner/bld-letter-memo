"""Timer presets keep labels, scramble constraints and solve identity separate."""
from copy import deepcopy
from random import Random
from types import SimpleNamespace
from unittest.mock import patch

from core.focused_scrambles import (BLIND_ENDINGS, CORNER_FACELETS, EDGE_FACELETS,
    permutation_parity, sample_state, state_facelets, generate_focused)
from core.tracer import _apply, _solved, _at, simulate
from data.cloud_merge import merge, validate
from data.models import AppData
from test_focused_sessions import decode, switch, timer_with_history
from test_navigation import no_client_mount


def test_random_state_and_strict_corners_keep_cube_constraints():
    rng = Random(621)
    seen = set()
    for _ in range(250):
        facelets, odd = sample_state('blind', rng)
        cp, co = decode(facelets, CORNER_FACELETS)
        ep, eo = decode(facelets, EDGE_FACELETS)
        assert sum(co) % 3 == sum(eo) % 2 == 0
        assert permutation_parity(cp) == permutation_parity(ep) == odd
        seen.add(odd)
    assert seen == {False, True}
    centers = set()
    for ending in BLIND_ENDINGS:
        state = _solved()
        for token in ending.split():
            state = _apply(state, token)
        centers.add((_at(state, 'U'), _at(state, 'F')))
    assert len(centers) == len(BLIND_ENDINGS) == 24
    scheme = SimpleNamespace(three_style_enabled=True)
    for _ in range(15):
        facelets, odd = sample_state('corners_only', rng, scheme)
        assert not odd and decode(facelets, EDGE_FACELETS) == (list(range(12)), [0]*12)


def test_random_state_body_is_the_sampled_cube():
    import pytest, shutil
    if not shutil.which('node'):
        pytest.skip('Browser solver needs Node in native tests')
    expected, _ = sample_state('blind', Random(81))
    body = ' '.join(t for t in generate_focused('blind', Random(81)).split() if 'w' not in t)
    assert state_facelets(simulate(body)) == expected


def test_create_edit_change_modes_and_restore_filters_by_stable_id():
    _, repo, timer = timer_with_history()
    original = deepcopy(repo.data.practice_sessions)
    editor = timer._open_session_editor(True)
    editor.name.value = '  Edge drills '
    editor._select('edges')
    editor._submit()
    key = repo.data.active_practice_session
    assert key not in original and timer.session_dropdown.value == key
    assert timer.state.practice_session_labels[key] == 'Edge drills'
    assert not repo.data.practice_solves and timer.current_scramble
    timer.state.add_practice_solve(999, timer.current_scramble)
    timer.last_solve_index = 0
    before = timer.current_scramble
    timer._save_session('Fast edges', 'edges', create=False)
    assert timer.current_scramble == before and timer.last_solve_index == 0
    f = timer._open_case_filters()
    f._all()
    f._apply()
    assert timer.learned_only
    switch(timer, 'Session 1')
    assert not timer.learned_only and timer.last_solve_index is None
    switch(timer, key)
    assert timer.learned_only and timer.case_filters == f.drafts
    timer._save_session('Mixed practice', 'corners_only', create=False)
    assert not timer.learned_only and timer.current_scramble
    assert decode(state_facelets(simulate(timer.current_scramble)), EDGE_FACELETS) == (list(range(12)), [0]*12)
    with patch.object(timer,'open_analysis_callback') as analysis:
        timer._open_saved_analysis(repo.data.practice_solves[0])
        assert analysis.call_args.args[1] == 'edges'
    assert all(repo.data.practice_sessions[k] == v for k,v in original.items())
    restored = AppData.from_dict(validate(repo.data.to_dict()))
    assert restored.timer_settings[key] == repo.data.timer_settings[key]
    assert restored.active_practice_session == key and restored.practice_solves[0].centiseconds == 999
    timer._select_activity_tab('stats')
    assert timer.statistics.filter_picker.value == key
    assert next(o.text for o in timer.statistics.filter_picker.options if o.key == key) == 'Mixed practice'


def test_duplicate_blank_and_locked_session_edits_do_not_change_data():
    _, repo, timer = timer_with_history()
    before = deepcopy(repo.data.to_dict())
    for name in ('   ', '  SESSION 1 '):
        editor = timer._open_session_editor(True)
        editor.name.value = name
        editor._submit()
        assert editor.name.error and repo.data.to_dict() == before
    timer.holding_space = True
    assert timer._open_session_editor(False) is None
    timer._save_session('Locked', 'edges', create=True)
    assert repo.data.to_dict() == before


def test_session_rename_merges_with_a_solve_saved_on_another_device():
    _, repo, timer = timer_with_history()
    base = validate(repo.data.to_dict())
    remote = deepcopy(base)
    remote['practice_sessions']['Session 1'].append(dict(id='other',centiseconds=100,scramble='U',dnf=False,plus2=False))
    timer._save_session('Competition', 'blind', create=False)
    merged, differences = merge(base, validate(repo.data.to_dict()), remote)
    assert not differences
    result = AppData.from_dict(validate(merged))
    assert result.timer_settings['Session 1'].label == 'Competition'
    assert len(result.practice_solves) == 2
