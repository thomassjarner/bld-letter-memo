"""UF catalog, independent recall setups and user-facing edge/corner navigation."""
from collections import Counter
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import patch

import flet as ft
import pytest

from core.algorithm_analysis import analyze_algorithm
from core.algorithms import inverse_moves, normalized_state, parse_algorithm
from core.corner_algorithms import builtin_algorithms, catalog_metadata
from core.corner_cases import corner_cases
from core.corner_trainer import make_card
from core.corner_walkthrough import apply_moves
from core.cube_definitions import CORNER_STICKER_ORDER, EDGE_PIECES, EDGE_STICKER_ORDER
from core.edge_cases import SUBSETS, TARGETS, edge_cases, identify_case, valid_targets
from core.tracer import STANDARD_EDGE_PRIORITY, STANDARD_EDGE_STICKER, _at, _solved, _trace_category
from data.cloud_merge import Difference, merge, validate
from data.models import AppData, CornerCaseRecord
from test_navigation import click_nav, mount, no_client_mount, text_values, walk
from test_progressive_memo import letter_scheme
from tools.import_blddb_edges import TARGET, build_catalog, render_catalog

EXAMPLE = "L2 U S' L2 S L2 U' L2"
KEY = 'UB:UL'


def edge_library(width=1400):
    page, repo = mount(width=width)
    scheme = letter_scheme()
    # These schemes deliberately reuse letters on corner and edge stickers.
    scheme.edges.stickers.update(UB='Æ', UL='Ø')
    scheme.corners.stickers.update(UBL='Æ', UBR='Ø')
    repo.data.schemes[scheme.name] = scheme
    repo.data.active_scheme = scheme.name
    view = click_nav(page, 'Method Library')
    button(view, 'Open edge cases').on_click(None)
    return page, repo, view


def button(control, name):
    return next(c for c in walk(control) if isinstance(c, ft.TextButton) and c.content == name)


def switch(view, kind):
    view.piece_picker.selected = [kind]
    view.piece_picker.on_change(SimpleNamespace(control=view.piece_picker))


def test_catalog_rebuilds_from_the_blddb_snapshot_and_example_matches_the_source_order():
    assert render_catalog(build_catalog()) == TARGET.read_text(encoding='utf-8')
    meta = catalog_metadata('edges')
    assert (meta['buffer'], meta['cases'], meta['groups'], meta['variants']) == ('UF',440,3036,3394)
    choices = builtin_algorithms(KEY)
    assert len(set(a.rank for a in choices)) == 17
    assert (choices[0].raw_alg, choices[0].source_count) == (EXAMPLE, 25)
    assert choices[0].source_url == 'https://v2.blddb.net/edge?position=UF-UB-UL&mode=manmade'
    assert [a.source_count for a in choices] == sorted((a.source_count for a in choices), reverse=True)
    assert identify_case(parse_algorithm(choices[0].alg)) == KEY
    assert analyze_algorithm(' '.join(inverse_moves(parse_algorithm(EXAMPLE).moves))).uf_case == 'UL:UB'


def test_all_440_portable_setups_trace_the_correct_memo_then_solve_without_corner_changes():
    scheme = letter_scheme()
    scheme.edges.buffer_sticker = scheme.edges.buffer_piece = 'UF'
    groups = Counter(c.subset for c in edge_cases().values())
    assert tuple(groups[s] for s in SUBSETS) == (24,48,48,48,48,64,48,64,48)
    assert 'UF' not in TARGETS and 'FU' not in TARGETS and not valid_targets('UL','LU')
    assert not (set(edge_cases()) & set(corner_cases()))
    with patch('core.corner_trainer.solve_facelets', return_value=None):
        for key, case in edge_cases().items():
            card = make_card(key, scheme, {})
            assert all(_at(card.initial, s) == s for s in CORNER_STICKER_ORDER)
            targets, *_ = _trace_category(card.initial, scheme.edges, EDGE_STICKER_ORDER, EDGE_PIECES,
                                         STANDARD_EDGE_PRIORITY, STANDARD_EDGE_STICKER)
            assert targets == [case.first, case.second]
            assert apply_moves(card.initial, card.moves) == _solved()


def test_favorites_notes_and_algs_round_trip_without_merging_edge_and_corner_records():
    _, repo, view = edge_library()
    corner, edge = 'UBL:UBR', KEY
    baseline = validate(repo.data.to_dict())
    cid = view.state.save_case_algorithm(corner, 'corner', corner_cases()[corner].starter)
    view.state.update_corner_case(corner, status='learned')
    device = validate(repo.data.to_dict())
    cloud_data = AppData.from_dict(baseline)
    cloud_data.corner_case_library[edge] = CornerCaseRecord(notes='Personal edge note', favorite=True)
    combined, conflicts = merge(baseline, device, validate(cloud_data.to_dict()))
    assert not conflicts
    view.state.data = AppData.from_dict(validate(combined))
    personal = view.state.save_case_algorithm(edge,'edge',EXAMPLE)
    view.state.update_corner_case(edge, status='learning', preferred=personal)
    fresh = AppData.from_dict(validate(view.state.data.to_dict()))
    assert fresh.corner_case_library[edge].preferred_algorithm == personal
    assert fresh.corner_case_library[edge].notes == 'Personal edge note'
    assert fresh.corner_case_library[corner].preferred_algorithm == cid
    assert 'Edge case' in Difference(('corner_case_library',edge,'notes'),'a','b').label
    before = deepcopy(view.state.data.to_dict())
    for wrong in [corner_cases()[corner].starter,' '.join(inverse_moves(parse_algorithm(EXAMPLE).moves)), 'R U']:
        with pytest.raises(ValueError): view.state.save_case_algorithm(edge, 'Wrong targets', wrong)
    assert before == view.state.data.to_dict()


@pytest.mark.parametrize('width',[390,1366])
def test_library_filters_playground_links_and_cube_use_the_right_stickers(width):
    _, _, view = edge_library(width)
    assert view.mode == 'library' and view.kind == 'edges' and len(view.filtered_cases()) == 440
    assert view.selected_case == KEY and view.viewer.buffer == 'UF'
    view.first_target.value, view.second_target.value = 'UB','UL'
    view.subset.value = 'U/U'
    view._filter_changed()
    view._random_case()
    assert view.selected_case == KEY and view.viewer.buffer == 'UF'
    assert view.viewer.targets == ('UB','UL') and 'ÆØ' in text_values(view.case_toolbar)
    assert any(o.key == 'UB' and 'Æ' in o.text for o in view.first_target.options)
    assert view.case_converter.algorithm is not None
    switch(view,'corners')
    assert len(view.filtered_cases()) == 378 and view.viewer.buffer == 'UFR'
    switch(view,'edges')
    assert view.selected_case == KEY and [c.id for c in view.filtered_cases()] == [KEY]
    assert view.case_list.controls
    view._set_mode('explorer')
    view.playground_converter.load(EXAMPLE,notify=True)
    assert view._analysis.uf_case == KEY and not view._analysis.ufr_case
    assert view.viewer.buffer == 'UF' and 'UF buffer · UB (Æ) → UL (Ø) · U/U' in text_values(view.matched_case)
    view.view_case_button.on_click(None)
    assert view.kind == 'edges' and view.selected_case == KEY
    view._set_mode('lesson')
    assert view.viewer.buffer == 'UFR'
    button(view, 'Explore this case in the library').on_click(None)
    assert view.kind == 'corners' and view.viewer.buffer == 'UFR'


def test_trainer_retains_the_correct_session_through_switches_and_case_edits():
    page, _, view = edge_library()
    view.state.update_corner_case(KEY,status='learning',favorite=True)
    view._set_mode('trainer','edges')
    et = view.trainer
    et.first_target.value, et.second_target.value = 'UB','UL'
    et.favorites.value = True
    for status,control in et.statuses.items(): control.value = status == 'learning'
    et._filter_changed()
    assert et.match_text.value.startswith('1 matching') and not et.start_button.disabled
    with patch('core.corner_trainer.solve_facelets',return_value=None):
        et._start()
        session,card = et.session, et.session.card
        assert card.letters == 'ÆØ' and et.viewer.buffer == 'UF'
        assert et.viewer.controls == [et.viewer.canvas] and not et.viewer.focus_switch.value
        et._show()
        assert 'ÆØ' in text_values(et) and card.commutator and card.moves
        switch(view,'corners')
        assert view.trainer is not et and view.trainer.session is None
        switch(view,'edges')
        assert view.trainer is et and et.session is session and et.session.revealed
        button(et,'Open case & edit alg').on_click(None)
        assert view.kind == 'edges' and view.mode == 'library' and view.selected_case == KEY
        back = next(c for c in walk(view) if isinstance(c,ft.IconButton) and c.tooltip == 'Return to edge trainer')
        back.on_click(None)
        assert view.trainer is et and et.session is session
        et._grade(False); et._next()
        assert et.view == 'summary' and 'Missed cases · 1' in text_values(et)
        et._retry()
        assert et.session.deck == [KEY] and not et.session.revealed
    home=click_nav(page,'Home')
    home.launch_buttons['edge_trainer'].on_click(None)
    assert view.kind == 'edges' and view.trainer is et
    hub=click_nav(page,'Practice')
    button(hub,'Open edge trainer').on_click(None)
    assert view.trainer is et and view.mode == 'trainer'
