"""Real timer routes, parity-adjusted physical playback, and temporary oriented break choices."""
from copy import deepcopy
from types import SimpleNamespace

import flet as ft
import pytest

from core.corner_walkthrough import SOLVED, apply_moves, build_edge_plan, corner_shot, walkthrough_initial
from core.cube_definitions import CORNER_STICKER_ORDER, EDGE_PIECES, EDGE_STICKER_ORDER, find_piece_for_sticker
from core.tracer import ScrambleTracer, _at, _memo_swap_edge_identities, simulate
from test_edge_library import edge_library, switch
from test_gold_scrambles import GOLD_TESTS,make_gold_scheme
from test_navigation import click_nav,no_client_mount,walk
from ui.components.cube_projection import project_cube


@pytest.mark.parametrize('buffer',['UF','DF','BU','RF'])
@pytest.mark.parametrize('parity',[False,True])
def test_edge_plan_matches_scramble_memo_and_restores_permutation_without_touching_corners(buffer,parity):
    scheme=make_gold_scheme()
    scheme.edges.buffer_sticker=buffer;scheme.edges.buffer_piece=find_piece_for_sticker(buffer,EDGE_PIECES)
    scheme.edges.orientation_memo='trace';scheme.three_style_enabled=parity
    for sample in GOLD_TESTS:
        initial=simulate(sample['scramble'],scheme.memo_up,scheme.memo_front)
        plan=build_edge_plan(sample['scramble'],scheme)
        reference=ScrambleTracer().trace(sample['scramble'],scheme)
        assert plan.trace.edge_targets==reference.edge_targets
        assert plan.trace_field('cycle_breaks')==reference.edge_cycle_breaks
        assert plan.trace.three_style_parity_applied==reference.three_style_parity_applied
        assert plan.initial==initial==walkthrough_initial(plan,'scrambled')
        solved_preview = walkthrough_initial(plan, 'solved')
        assert all(solved_preview[p] == initial[p] for p,s in SOLVED.items() if len(s) != 3)
        virtual=(_memo_swap_edge_identities(plan.final,scheme.edges.buffer_piece,'UR')
                 if reference.three_style_parity_applied else plan.final)
        if plan.parity_target: virtual=corner_shot(virtual,buffer,plan.parity_target)
        assert all(set(_at(virtual,s))==set(s) for s in EDGE_STICKER_ORDER)
        assert all(_at(plan.final,s)==_at(initial,s) for s in CORNER_STICKER_ORDER+list('ULFRBD'))
        assert apply_moves(initial,plan.algorithm.moves)==plan.final
        assert all(not step.correction for step in plan.steps)


@pytest.mark.parametrize('source', ['R', 'R U'])
def test_solved_corner_preview_preserves_real_edges_and_uses_the_leftover_corner_target(source):
    from core.corner_walkthrough import build_corner_plan
    scheme=make_gold_scheme()
    edge_plan=build_edge_plan(source,scheme)
    corner_plan=build_corner_plan(source,scheme)
    expected=corner_shot(SOLVED,corner_plan.buffer,corner_plan.parity_target) if corner_plan.parity_target else SOLVED
    preview=walkthrough_initial(edge_plan,'solved')
    assert preview=={p: (expected[p] if len(s)==3 else edge_plan.initial[p]) for p,s in SOLVED.items()}
    assert walkthrough_initial(edge_plan,'scrambled')==simulate(source, scheme.memo_up, scheme.memo_front)


def test_switching_corner_display_preserves_edge_playhead_and_hidden_letters_on_both_views():
    _,_,view=edge_library()
    view.open_scramble_analysis(GOLD_TESTS[1]['scramble'],view.scheme.name,'edges')
    w=view.walkthrough; plan=w.plan
    assert w.corner_view.visible and not w.edge_view.visible
    w.viewer.seek(2)
    for mode in ('hidden','solved','scrambled'):
        w.corner_view.value=mode;w._edge_changed()
        assert w.plan is plan and w.viewer.index==2 and w.viewer.edge_colors
        assert w.viewer.corner_colors==(mode!='hidden')
        assert w.viewer.states[0]==walkthrough_initial(plan,mode)
        if mode=='hidden':
            for perspective in ('3D','2D'):
                tiles=project_cube(w.viewer.states[0],550,350,scheme=view.scheme,mode=perspective,
                    buffer=plan.buffer,corner_colors=False)
                hidden=[t for t in tiles if t.color=='#35403C']
                assert len(hidden)==(24 if perspective=='2D' else 12)
                assert all(not t.label for t in hidden) and any(t.label for t in tiles)
    w.corner_view.value='hidden';w._edge_changed()
    w.set_kind('corners')
    assert w.edge_view.visible and not w.corner_view.visible and w.viewer.corner_colors
    w.set_kind('edges')
    assert w.corner_view.value=='hidden' and not w.viewer.corner_colors


@pytest.mark.parametrize('kind',['corners','edges'])
def test_changing_clickable_memo_break_rebuilds_cards_and_playback_and_resets_only_for_this_scramble(kind):
    _,repo,view=edge_library()
    scheme=view.scheme
    source=GOLD_TESTS[1]['scramble']
    before=deepcopy(scheme.to_dict())
    view.open_scramble_analysis(source,scheme.name,kind)
    w=view.walkthrough;old=w.plan
    assert old is not None
    breaks=old.trace_field('cycle_breaks')
    buttons=[c for c in walk(w.memo_row) if isinstance(c,ft.TextButton) and str(c.key).startswith('cycle_break_')]
    assert len(buttons)==len(breaks)>0
    info=breaks[0]
    dialog=buttons[0].on_click(None)
    button=next(c for c in walk(dialog.content) if isinstance(c,ft.OutlinedButton) and c.content)
    button.on_click(None)
    override=w._breaks[kind][0]
    changed=w.plan
    assert changed.scramble==old.scramble and changed.initial==old.initial
    assert changed.trace_field('targets')!=old.trace_field('targets')
    assert changed.trace_field('cycle_breaks')[0].chosen_sticker==override[1]
    assert [(s.first,s.second) for s in changed.steps]!=[(s.first,s.second) for s in old.steps]
    assert w.viewer.states[-1]==apply_moves(w.viewer.states[0],changed.algorithm.moves)
    assert w.viewer.index==changed.steps[min(info.target_index//2,len(changed.steps)-1)].start
    assert scheme.to_dict()==before
    switch(view,'edges' if kind=='corners' else 'corners')
    assert w.plan.scramble==source
    switch(view,kind);assert w.plan.trace_field('targets')==changed.trace_field('targets')
    dialog=w._choose_break(w.plan.trace_field('cycle_breaks')[0])
    reset=next(c for c in walk(dialog.content) if isinstance(c,ft.TextButton) and c.content=='Reset to priority')
    reset.on_click(None)
    assert w.plan.trace_field('targets')==old.trace_field('targets') and not w._breaks[kind]
    assert scheme.to_dict()==before


@pytest.mark.parametrize('session,kind',[('Session 1','corners'),('Session 2','edges'),('Session 3','corners')])
def test_current_last_and_history_analysis_use_their_own_scramble_and_session_focus(session,kind):
    page,repo,lib=edge_library()
    timer=click_nav(page,'Timer')
    timer.session_dropdown.value=session
    timer._switch_session(SimpleNamespace(control=timer.session_dropdown))
    assert timer.state.data.active_practice_session==session
    a,b,c=[sample['scramble'] for sample in GOLD_TESTS[:3]]
    timer.state.add_practice_solve(3000,b);timer.last_solve_index=timer.state.add_practice_solve(2000,c)
    timer.current_scramble=a;timer._refresh_stats_and_history(update=False);timer._safe_update()
    row=next(row for row in timer.history.controls if any(isinstance(x,ft.Text) and x.value==b for x in walk(row)))
    old=next(x for x in walk(row) if x.tooltip=='3-style analysis · saved solve')
    for action,expected in ((timer.corner_walkthrough_button,a),(timer.corner_analysis_button,c),(old,b)):
        action.on_click(None)
        assert lib.walkthrough.plan.scramble==expected and lib.walkthrough.plan.category==kind
        assert lib.walkthrough.scheme_name==repo.data.active_scheme
        click_nav(page,'Timer')
