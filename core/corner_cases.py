"""UFR corner cases, independent of letter labels and preferred algorithms."""
from core.messages import message
from functools import lru_cache

from core.algorithms import inverse_state, normalized_state, parse_algorithm
from core.cube_definitions import CORNER_PIECES, CORNER_STICKER_ORDER, EDGE_STICKER_ORDER, find_piece_for_sticker
from core.tracer import _at
from core.three_style_setups import ThreeStyleCase as CornerCase, generate_cases

BUFFER = 'UFR'
BASE_ALG = "[R, U' L' U]"
SUBSETS = ('U/U', 'U/D', 'D/U', 'D/D')
TARGETS = tuple(s for s in CORNER_STICKER_ORDER if s not in CORNER_PIECES[BUFFER])


def valid_targets(first, second):
    return (first in TARGETS and second in TARGETS
            and find_piece_for_sticker(first, CORNER_PIECES) != find_piece_for_sticker(second, CORNER_PIECES))


def case_id(first, second):
    if not valid_targets(first, second):
        raise ValueError(message('Choose stickers on two different non-buffer corners.'))
    return first + ':' + second


def subset_for(first, second):
    return ('U' if 'U' in first else 'D') + '/' + ('U' if 'U' in second else 'D')


def identify_case(algorithm):
    """Identify the ordered memo targets solved by a pure UFR three-cycle."""
    return identify_case_state(normalized_state(algorithm))


def identify_case_state(net):
    """Identify a case from an effect already normalized to the original frame."""
    initial = inverse_state(net)
    if any(_at(net, s) != s for s in EDGE_STICKER_ORDER):
        raise ValueError(message('This algorithm also changes edges. A UFR corner case must restore all edges.'))
    first = _at(initial, BUFFER)
    second = _at(initial, first)
    if not valid_targets(first, second) or _at(initial, second) != BUFFER:
        raise ValueError(message('This algorithm is not a pure UFR corner three-cycle.'))
    involved = {BUFFER, find_piece_for_sticker(first, CORNER_PIECES), find_piece_for_sticker(second, CORNER_PIECES)}
    if any(_at(net, s) != s for piece, stickers in CORNER_PIECES.items()
           if piece not in involved for s in stickers):
        raise ValueError(message('This algorithm changes additional corners or twists.'))
    return case_id(first, second)


@lru_cache(maxsize=1)
def corner_cases():
    keys = [case_id(a, b) for a in TARGETS for b in TARGETS if valid_targets(a, b)]
    return generate_cases(BUFFER, CORNER_STICKER_ORDER, keys, subset_for, (BASE_ALG, "[U' L' U, R]"))


def case_letters(case, scheme):
    def label(sticker):
        value = scheme.corners.stickers.get(sticker, '') if scheme else ''
        return value if value and value != 'BUFFER' else '?'
    return label(case.first) + label(case.second)
