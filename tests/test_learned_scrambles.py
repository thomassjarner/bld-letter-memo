"""Verify the scramble a user actually receives against their normal walkthrough and memo."""
from copy import deepcopy
from random import Random
from unittest.mock import patch

import pytest

from core.corner_walkthrough import build_plan
from core.focused_scrambles import MOVES
from core.progressive_memo import build_plan as memo_plan
from core.scramble_generator import ScrambleGenerator
from data.models import CornerCaseRecord
from test_progressive_memo import letter_scheme


def learned(*keys):
    return {key: CornerCaseRecord(status='learned') for key in keys}


def check(source, scheme, records, kinds):
    assert source and all(move in MOVES for move in source.split())
    memo = memo_plan(source, scheme)
    solved_with = []
    for kind in ('corners', 'edges'):
        plan = build_plan(source, scheme, records, kind)
        ids = [part.case_id for step in plan.steps for part in step.parts]
        assert bool(ids) == (kind in kinds)
        assert all(records[key].status == 'learned' for key in ids)
        assert not plan.parity_target and not plan.remaining_twists
        prompt = next(c for c in memo.categories if c.category == kind)
        assert list(prompt.ordinary_pairs) == [step.letters for step in plan.steps]
        assert not prompt.orientation_pairs
        solved_with.extend(ids)
    return solved_with


@pytest.mark.parametrize(('kind','key'), [('corners','UBL:UBR'), ('edges','RF:DB')])
def test_one_directed_case_does_not_require_learning_its_inverse(kind, key):
    scheme = letter_scheme()
    records = learned(key)
    records[':'.join(reversed(key.split(':')))] = CornerCaseRecord(status='learning', favorite=True)
    records['DFL:DBL'] = CornerCaseRecord(status='new', favorite=True)
    records['garbage'] = CornerCaseRecord(status='learned')
    gen = ScrambleGenerator(Random(7))
    for category in (kind, 'all'):
        source = gen.generate(category=category, scheme=scheme, learned_records=records)
        assert check(source, scheme, records, {kind}) == [key]


@pytest.mark.parametrize('own_orientation', [True, False])
def test_browser_fallback_uses_real_face_turns_for_rotated_buffers_and_cycle_break_preferences(own_orientation):
    scheme = letter_scheme()  # DF edges and LUB corners, not the catalog buffers
    scheme.memo_up, scheme.memo_front = 'B', 'Y'
    scheme.scramble_from_own_orientation = own_orientation
    scheme.three_style_enabled = True
    scheme.edges.cycle_break_priority = ['UL', 'DB', 'FR']
    scheme.edges.cycle_break_stickers = {'UL':'LU', 'FR':'RF'}
    records = learned('UBL:UBR','LUF:BDL','UBL:BDL','UB:UL','DB:FR','DB:UL','RF:UB')
    before = deepcopy(scheme.to_dict())
    gen = ScrambleGenerator(Random(26))
    used = set()
    # A missing or incorrect shortening solver must never yield a different puzzle.
    for answer in (None, 'R', 'Error 8'):
        with patch('core.learned_scrambles.solve_facelets', return_value=answer):
            for kind in ('all','corners','edges'):
                source = gen.generate(category=kind, scheme=scheme, learned_records=records)
                used.update(check(source, scheme, records, {'edges','corners'} if kind=='all' else {kind}))
    assert len(used) >= 4
    assert scheme.to_dict() == before


def test_no_eligible_case_never_substitutes_an_unrestricted_scramble():
    gen, scheme = ScrambleGenerator(Random(8)), letter_scheme()
    for category, pool, hint in [('all', {}, 'corner or edge'), ('corners', learned('UB:UL'), 'corner'),
                                 ('edges', {'DB:FR':CornerCaseRecord(status='learning', favorite=True)}, 'edge')]:
        with pytest.raises(ValueError, match='Mark .*' + hint):
            gen.generate(scheme=scheme, category=category, learned_records=pool)
    with pytest.raises(ValueError, match='letter scheme'):
        gen.generate(scheme=None, learned_records=learned('UB:UL'))


def test_secondary_cycle_is_kept_only_if_the_actual_cycle_break_pair_is_learned():
    class TwoInOrder:
        def randint(self, lo, hi): return min(2, hi)
        def shuffle(self, seq): pass
    scheme = letter_scheme()
    scheme.edges.buffer_piece = scheme.edges.buffer_sticker = 'UF'
    gen = ScrambleGenerator(TwoInOrder())
    records = learned('DB:FR', 'DB:UL')
    with patch('core.learned_scrambles.solve_facelets', return_value=None):
        source = gen.generate(category='edges', scheme=scheme, learned_records=records)
        assert check(source, scheme, records, {'edges'}) == ['DB:FR']
        records.update(learned('UL:FR'))
        source = gen.generate(category='edges', scheme=scheme, learned_records=records)
        assert check(source, scheme, records, {'edges'}) == ['DB:FR']
        assert not build_plan(source, scheme, records, 'edges').trace.edge_cycle_breaks
        source = gen.generate(category='edges', scheme=scheme, learned_records=records, allow_cycle_breaks=True)
        assert check(source, scheme, records, {'edges'}) == ['UL:FR', 'DB:FR']
        assert build_plan(source, scheme, records, 'edges').trace.edge_cycle_breaks


def test_verified_cases_are_dealt_once_per_pass_even_with_overlapping_targets():
    from core.corner_trainer import TrainerFilters
    from core.edge_cases import SUBSETS
    scheme = letter_scheme()
    keys = ('UB:FR', 'UB:FL', 'UB:DR', 'UB:DL', 'DB:FR', 'UR:UL')
    records = {key: CornerCaseRecord(status='learning') for key in keys}
    filters = {'edges': TrainerFilters(frozenset(SUBSETS), statuses=frozenset({'learning'}))}
    gen = ScrambleGenerator(Random(887))
    rounds = []
    with patch('core.learned_scrambles.solve_facelets', return_value=None):
        for _ in range(4):
            seen = []
            while len(seen) < len(keys):
                source = gen.generate(category='edges', scheme=scheme, learned_records=records,
                    case_filters=filters, allow_cycle_breaks=True)
                steps = build_plan(source, scheme, records, 'edges').steps
                assert steps
                seen.extend(p.case_id for step in steps for p in step.parts)
            assert sorted(seen) == sorted(keys)
            rounds.append(tuple(seen))
    assert len(set(rounds)) > 1
