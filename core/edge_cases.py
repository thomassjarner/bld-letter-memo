"""Fixed UF-buffer edge cases; sticker codes, not memo letters, identify cases."""
from functools import lru_cache

from core.algorithms import inverse_state, normalized_state
from core.cube_definitions import CORNER_STICKER_ORDER, EDGE_PIECES, EDGE_STICKER_ORDER
from core.messages import message
from core.three_style_setups import generate_cases
from core.tracer import _at

BUFFER = 'UF'
TARGETS = tuple(s for s in EDGE_STICKER_ORDER if s not in EDGE_PIECES[BUFFER])
SUBSETS = tuple(a + '/' + b for a in 'UED' for b in 'UED')
BASE_ALG = "[M', U2]"


def valid_targets(first, second):
    return first in TARGETS and second in TARGETS and second not in (first, first[::-1])


def case_id(first, second):
    if not valid_targets(first, second):
        raise ValueError(message('Choose stickers on two different non-buffer edges.'))
    return first + ':' + second


def subset_for(first, second):
    def layer(sticker):
        return 'U' if 'U' in sticker else 'D' if 'D' in sticker else 'E'
    return layer(first) + '/' + layer(second)


@lru_cache(maxsize=1)
def edge_cases():
    keys = [case_id(a, b) for a in TARGETS for b in TARGETS if valid_targets(a, b)]
    return generate_cases(BUFFER, EDGE_STICKER_ORDER, keys, subset_for, (BASE_ALG, "[U2, M']"))


def identify_case_state(net):
    if any(_at(net, s) != s for s in CORNER_STICKER_ORDER):
        raise ValueError(message('A UF edge case must leave all corners unchanged.'))
    initial = inverse_state(net)
    first = _at(initial, BUFFER)
    second = _at(initial, first)
    if not valid_targets(first, second) or _at(initial, second) != BUFFER:
        raise ValueError(message('This algorithm is not a pure UF edge three-cycle.'))
    involved = {s for target in (BUFFER, first, second) for s in (target, target[::-1])}
    if any(s not in involved and _at(net, s) != s for s in EDGE_STICKER_ORDER):
        raise ValueError(message('This algorithm changes or flips additional edges.'))
    return case_id(first, second)


def identify_case(algorithm):
    return identify_case_state(normalized_state(algorithm))
