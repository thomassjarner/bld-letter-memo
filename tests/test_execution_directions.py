"""Playback geometry, commutator boundaries, and non-destructive variant preferences."""
import random

import pytest

from core.algorithms import (Algorithm, apply_move, execution_moves, is_half_turn, move_spec,
                             parse_algorithm, performance_algorithm, simplified_algorithm, unsigned_half)
from core.corner_algorithms import builtin_algorithms
from core.corner_trainer import make_card
from core.corner_walkthrough import apply_moves, build_edge_plan
from core.tracer import _solved
from core.walkthrough_details import move_statistics
from data.cloud_merge import validate
from data.models import AppData
from ui.components.algorithm_cube import AlgorithmCube
from ui.components.algorithm_converter import AlgorithmConverter
from ui.components.cube_projection import project_cube
from test_edge_library import edge_library
from test_gold_scrambles import GOLD_TESTS
from test_navigation import no_client_mount


@pytest.mark.parametrize('face,slice_move', [('L','M'),('R',"M'"),('D','E'),('U',"E'"),('F','S'),('B',"S'")])
@pytest.mark.parametrize('suffix', ['', "'", '2', "2'"])
def test_face_plus_slice_is_one_real_wide_turn_in_both_orders(face,slice_move,suffix):
    outer = face+suffix
    middle = (slice_move[0]+'2' if '2' in suffix else
              slice_move[0] if (slice_move.endswith("'") == (suffix == "'")) else slice_move[0]+"'")
    original = (outer,middle)
    for moves in (original,original[::-1]):
        wide = face+'w'+suffix
        assert execution_moves(moves) == (wide,)
        assert apply_moves(_solved(), moves) == apply_move(_solved(),wide)
        cube = AlgorithmCube()
        cube.load(' '.join(moves))
        assert len(cube._steps)==1 and cube._steps[0].moves == (wide,)
        assert len(cube.states)==2 and cube.states[-1]==apply_moves(_solved(),original)


def test_mismatched_turns_stay_separate_and_cleanup_is_stable():
    assert execution_moves(("M'","L"))==("M'","L")
    assert execution_moves(("M2'","R2'"))==("M2'","R2'")
    assert execution_moves(("M'","U","L'"))==("M'","U","L'")
    assert execution_moves(("Lw'",'M','L'))==()
    assert execution_moves(('R',"M'",'U','U\'','Rw\''))==()


@pytest.mark.parametrize('move',['R2','M2','Rw2','y2'])
def test_signed_half_turn_reverses_the_gesture_but_keeps_endpoint_and_metrics(move):
    starts = _solved()
    base,signed = parse_algorithm(move),parse_algorithm(move+"'")
    assert base.moves != signed.moves and simplified_algorithm(signed).expanded==move+"'"
    assert move_spec(move)[2] == -move_spec(move+"'")[2]
    assert apply_moves(starts,base.moves)==apply_moves(starts,signed.moves)
    assert move_statistics(base.moves)==move_statistics(signed.moves)
    opts=dict(fraction=.5,letters=True)
    assert project_cube(starts,320,300,moving=move,**opts)!=project_cube(starts,320,300,moving=move+"'",**opts)


def test_component_study_folds_inside_parts_but_never_across_a_pause():
    cube=AlgorithmCube()
    cube.load("[M' L', U]")
    cube.playback_mode.value='components';cube._change_playback_mode()
    assert cube.algorithm.moves==("Lw'",'U','Lw',"U'")
    assert [(s.start,s.end) for s,_,_ in cube._components]==[(0,1),(1,2),(2,3),(3,4)]
    cube.load("[U M', L' F]")
    assert cube.component_mode
    assert cube.algorithm.moves[:4]==('U',"M'","L'",'F')
    assert cube._components[0][0].end==2
    cube.playback_mode.value='full';cube._change_playback_mode()
    assert cube.algorithm.moves[:3]==('U',"Lw'",'F')


def test_final_alg_converts_a_pasted_slice_pair_after_editing_without_rewriting_its_source():
    editor=AlgorithmConverter()
    editor._input('final',"M' L' U",debounce=False)
    assert editor.final_alg.value=="M' L' U"
    editor._finish_final()
    assert editor.final_alg.value=="Lw' U" and editor.source=="M' L' U"


def test_only_the_requested_occurrence_changes_even_in_a_repeated_commutator():
    alg=performance_algorithm('[R2,U]',"R2' U R2 U'")
    cube=AlgorithmCube();cube.load(alg)
    assert cube.algorithm.moves==("R2'",'U','R2',"U'")
    cube.playback_mode.value='components';cube._change_playback_mode()
    assert cube.algorithm.moves==("R2'",'U','R2',"U'")
    assert cube._notation_views[0]['study'].source=='[R2, U]'
    cube.playback_mode.value='full';cube._change_playback_mode()
    cube.structure_switch.value=True;cube._change_structure()
    assert cube.algorithm.moves==("R2'",'U','R2',"U'")
    assert [s.label for s in cube.algorithm.stages]==['A','B','Undo A','Undo B']


def test_direction_edit_survives_reopening_backup_and_trainer_without_a_custom_algorithm():
    _,repo,view=edge_library()
    key='UB:UL'; choice=builtin_algorithms(key)[0];view.select_case(key)
    source,rank,count=choice.alg,choice.rank,choice.source_count
    editor=view.case_converter
    before=tuple(editor.final_alg.value.split()); comm=editor.commutator.value
    i=next(i for i,m in enumerate(before) if is_half_turn(m))
    after=list(before);after[i]=unsigned_half(after[i])+("'" if after[i]==unsigned_half(after[i]) else '')
    editor._input('final',' '.join(after))
    record=repo.data.corner_case_library[key]
    assert record.executions=={choice.id:' '.join(after)}
    assert not record.algorithms and not record.preferred_algorithm
    assert tuple(after)==view.viewer.algorithm.moves and editor.commutator.value==comm
    view._save_algorithm(True); assert not record.algorithms
    assert (choice.alg,choice.rank,choice.source_count)==(source,rank,count)
    wire=repo.data.to_dict()
    assert validate(wire)['corner_case_library'][key]['executions']==record.executions
    restored=AppData.from_dict(wire)
    card=make_card(key,view.scheme,restored.corner_case_library,random.Random(4))
    assert card.moves==tuple(after) and card.algorithm_id==choice.id
    view.select_case('UL:UB');view.select_case(key)
    assert view.case_converter.final_alg.value==' '.join(after)
    editor._input('final',' '.join(before))
    assert not record.executions and not record.algorithms and not record.preferred_algorithm
    editor._input('final','R U F')
    assert not record.executions and view.error.value


def test_walkthrough_uses_the_same_saved_occurrence_as_the_editor():
    _,repo,view=edge_library()
    scheme=view.scheme
    scheme.edges.buffer_sticker=scheme.edges.buffer_piece='UF'
    scramble=GOLD_TESTS[0]['scramble']
    plan=build_edge_plan(scramble,scheme)
    step=next(st for st in plan.steps if any(is_half_turn(m) for m in st.moves) and not st.parts[0].orientation_reset)
    part=step.parts[0]
    moves=list(step.moves);i=next(i for i,m in enumerate(moves) if is_half_turn(m))
    moves[i]=unsigned_half(moves[i])+("'" if moves[i]==unsigned_half(moves[i]) else '')
    assert view.state.set_execution_directions(part.case_id,part.algorithm_id,part.source,moves)
    updated=build_edge_plan(scramble,scheme,repo.data.corner_case_library)
    assert next(st for st in updated.steps if st.parts[0].case_id==part.case_id).moves==tuple(moves)
    assert updated.final==plan.final
