"""A catalog entry is a written execution plus a commutator, not two interchangeable strings."""
import random
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from core.algorithms import (Algorithm, algorithm_states, apply_move, corresponding_turns, execution_signature, inverse_moves,
                             linked_execution, parse_algorithm, simplified_algorithm, storage_fields)
from core.commutator_playback import align_notation, commutator_study
from core.corner_algorithms import blddb_case_algorithms, builtin_algorithms, variant_source
from core.corner_trainer import make_card
from core.corner_walkthrough import build_edge_plan
from core.walkthrough_details import step_commutator
from data.cloud_merge import validate
from data.models import AppData, CaseAlgorithm
from test_edge_library import edge_library
from test_navigation import no_client_mount
from test_supplied_algorithms import tracing_moves
from ui.components.algorithm_converter import AlgorithmConverter

SP = 'BD:RF'
NORMAL = "U Lw E' L' U' L E L' U M' U'"
COMM = "[U l:[E',L' U' L]]"
REORDERED = "U' R U2 D R D' R' U2 R D R' D' R' U"


def test_sp_editor_animates_the_eleven_listed_gestures_and_highlights_both_sources_of_the_slice():
    _,_,view=edge_library()
    view.select_case(SP)
    cube=view.viewer
    assert (view.case_converter.commutator.value, view.case_converter.final_alg.value)==(COMM,NORMAL)
    assert '11 moves' in view.case_converter.status.value and builtin_algorithms(SP)[0].source_count==37
    raw=parse_algorithm(NORMAL)
    assert cube.algorithm.moves==raw.moves and [s.caption for s in cube._steps]==NORMAL.split()
    assert cube.states==algorithm_states(raw, cube.states[0])
    study=cube._notation_views[0]['study']
    tracked=cube._notation_views[0]['tracking'][9]
    assert tracked.move=="M'" and {study.components[i].label for i in tracked.components}=={'Commutator','Undo setup'}
    assert {t.text for t in study.tokens if t.reference in tracked.references}=={'Lw',"L'"}
    cube.playback_mode.value='components';cube._change_playback_mode()
    assert cube.algorithm.moves[-3:]==('L',"Lw'","U'")
    assert len(cube.algorithm.moves)==12 and cube.states[-1]==algorithm_states(raw,cube.states[0])[-1]
    cube.playback_mode.value='full';cube._change_playback_mode()
    assert cube.algorithm.expanded==NORMAL


def test_a_pasted_commutator_cleans_the_same_seam_without_rewriting_deliberately_typed_moves():
    editor=AlgorithmConverter();editor.load(COMM)
    assert editor.final_alg.value==NORMAL
    raw="U Lw E' L' U' L E L' U L Lw' U'"
    editor.load(raw)
    assert editor.final_alg.value==raw
    assert algorithm_states(parse_algorithm(raw))[-1]==algorithm_states(parse_algorithm(NORMAL))[-1]


@pytest.mark.parametrize('outer,slice_turn', [('L','M'),('R',"M'"),('U',"E'"),('D','E'),('F','S'),('B',"S'")])
def test_wide_minus_face_works_in_both_orders_without_changing_cube_effect(outer,slice_turn):
    wide=outer+'w'
    for pair in [(wide,outer+"'"),(outer+"'",wide)]:
        other = 'F' if outer in 'UD' else 'U'
        alg=parse_algorithm('['+' '.join(pair)+', '+other+']')
        final=simplified_algorithm(alg)
        assert slice_turn in final.moves
        assert algorithm_states(alg)[-1]==algorithm_states(final)[-1]


def test_walkthrough_and_trainer_execute_the_same_sp_moves_as_the_editor():
    _,_,view=edge_library()
    scheme=view.scheme;scheme.edges.buffer_piece=scheme.edges.buffer_sticker='UF'
    scramble=' '.join(tracing_moves(inverse_moves(parse_algorithm(NORMAL).moves)))
    plan=build_edge_plan(scramble,scheme)
    with patch('core.corner_trainer.solve_facelets',return_value=None):
        card=make_card(SP,scheme,{},random.Random(7))
    assert len(plan.steps)==1
    assert plan.steps[0].moves==card.moves==parse_algorithm(NORMAL).moves
    assert step_commutator(plan.steps[0])==card.commutator==COMM


def test_reordered_commuting_turns_keep_their_own_highlights_and_saved_directions():
    candidate=next(c for c in builtin_algorithms('UBL:LUF') if c.raw_alg==REORDERED)
    before=simplified_algorithm(candidate.execution)
    study=commutator_study(candidate.alg)
    tracking=align_notation(study,before.moves)
    assert before.moves[2:4]==('U2','D') and simplified_algorithm(candidate.alg).moves[2:4]==('D','U2')
    assert [{t.text for t in study.tokens if t.reference in m.references} for m in tracking[2:4]]==[{'U2'},{'D'}]
    # v2.61.0 saved a direction on the commutator expansion, not on the listed spelling.
    old=list(simplified_algorithm(candidate.alg).moves);old[3]="U2'"
    from core.algorithms import performance_algorithm
    signed=performance_algorithm(candidate.execution,' '.join(old))
    assert signed.moves==before.moves[:2]+("U2'",)+before.moves[3:]


def test_pasting_the_listed_moves_keeps_their_known_commutator_only_for_that_execution():
    choice=next(c for c in builtin_algorithms('UBL:LUF') if c.raw_alg==REORDERED)
    editor=AlgorithmConverter();editor.load(choice.execution)
    editor._input('final',REORDERED.replace('U2',' U2 ',1))
    assert editor.commutator.value==choice.alg and editor.algorithm is choice.execution
    editor._input('final',"R U R' U'")
    assert editor.commutator.value!=choice.alg and editor.algorithm.moves==('R','U',"R'","U'")


def test_when_two_overlapping_turns_are_rewritten_the_slice_highlights_only_its_source_layer():
    choice=next(c for c in builtin_algorithms('UB:UR') if c.raw_alg=="R u' R E' R' U2 R E R' U' E' R'")
    study=commutator_study(choice.alg)
    tracking=align_notation(study,simplified_algorithm(choice.execution).moves)
    assert [m.move for m in tracking[9:11]]==["U'","E'"]
    assert [{t.text for t in study.tokens if t.reference in m.references} for m in tracking[9:11]]==[{"Uw'",'U2'},{"Uw'"}]
    # A recorded cube rotation plus a counterturn can also stand for a
    # single wide turn. The counterturn belongs to the same notation leaf.
    assert corresponding_turns(("Rw'",),("L'","x'"))==((0,),(0,))


def test_copying_and_saving_a_variant_keeps_its_written_order_and_original_notation_across_backup():
    _,repo,view=edge_library()
    key='UBL:LUF';candidate=next(c for c in builtin_algorithms(key) if c.raw_alg==REORDERED)
    view._open_library_case(key,candidate.id)
    assert view.case_converter.final_alg.value==REORDERED
    view.case_converter._input('final',REORDERED.replace('U2',"U2'",1))
    view._open_playground_draft()
    assert view.playground_converter.commutator.value==candidate.alg
    preferred=REORDERED.replace('U2',"U2'",1)
    assert view.playground_converter.final_alg.value==preferred
    view._save_playground()
    saved=repo.data.playground_algorithms[-1];assert (saved.alg,saved.final_moves)==(candidate.alg,preferred)
    view._new_playground();view._choose_playground(SimpleNamespace(control=SimpleNamespace(value=saved.id)))
    assert view.playground_converter.final_alg.value==preferred
    assert view.playground_converter.commutator.value==candidate.alg
    view._open_identified()
    view.name_field.value='My order';view._save_algorithm(False)
    wire=validate(repo.data.to_dict())
    copy=AppData.from_dict(wire);mine=copy.corner_case_library[key].algorithms[-1]
    assert (mine.alg,mine.final_moves)==(candidate.alg,preferred)
    assert simplified_algorithm(variant_source(mine)).expanded==preferred
    assert 'final_moves' not in CaseAlgorithm('x','old format',COMM).to_dict()
    # Same solved state alone cannot establish that two records describe the same execution.
    same_state = NORMAL + " (R U R' U')6"
    assert algorithm_states(parse_algorithm(same_state))[-1] == algorithm_states(parse_algorithm(COMM))[-1]
    with pytest.raises(ValueError): linked_execution(COMM,same_state)
    assert storage_fields(parse_algorithm('U R'))==('U R','')


@pytest.mark.parametrize('kind',['edges','corners'])
def test_all_catalog_variants_follow_their_own_normal_moves_with_an_execution_equivalent_commutator(kind):
    for group in blddb_case_algorithms(kind).values():
        for variant in group:
            supplied=variant_source(variant); normal=simplified_algorithm(variant.raw_alg).moves
            assert supplied.source==variant.alg
            assert simplified_algorithm(supplied).moves==normal
            assert execution_signature(normal)==execution_signature(parse_algorithm(variant.alg).moves)
            study=commutator_study(variant.alg)
            if study is not None:
                tracking=align_notation(study,normal)
                assert tracking is not None and all(m.references for m in tracking)
                assert tuple(m.move for m in tracking)==normal
