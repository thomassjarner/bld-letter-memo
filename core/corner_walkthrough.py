"""Verified, read-only corner and edge execution plans using the existing tracer/library."""
from core.messages import message
from collections import deque
from copy import deepcopy
from dataclasses import dataclass
from functools import lru_cache

from core.algorithms import Algorithm, Stage, apply_move, inverse_moves, inverse_state, execution_moves, performance_algorithm, simplified_algorithm
from core.corner_algorithms import builtin_algorithms, variant_source
from core.cube_definitions import CORNER_PIECES, CORNER_STICKER_ORDER, EDGE_PIECES, EDGE_STICKER_ORDER, find_piece_for_sticker
from core.tracer import (TraceResult, STANDARD_EDGE_PRIORITY, STANDARD_EDGE_STICKER, STANDARD_CORNER_PRIORITY, STANDARD_CORNER_STICKER,
                         _at, _key, _memo_swap_edge_identities, _physical_correct, _solved, _trace_category, simulate)
from data.models import LetterScheme

MAX_WALKTHROUGH_MOVES = 2400
SOLVED = _solved()


def apply_moves(state, moves):
    for move in moves:
        state = apply_move(state, move)
    return state


@dataclass(frozen=True)
class Rotation:
    moves: tuple
    state: dict
    positions: dict
    stickers: dict


@lru_cache(maxsize=1)
def rotations():
    queue, seen, result = deque([((), SOLVED)]), set(), []
    while queue:
        moves, state = queue.popleft()
        signature = tuple(_at(state, face) for face in 'ULFRBD')
        if signature in seen: continue
        seen.add(signature)
        result.append(Rotation(moves, state,
            {_key(home): position for position, home in state.items()},
            {home: SOLVED[position] for position, home in state.items()}))
        for face in 'xyz':
            for suffix in ('', "'", '2'):
                move = face + suffix
                queue.append((moves + (move,), apply_move(state, move)))
    return tuple(result)


@lru_cache(maxsize=576)
def _shot_positions(buffer, target):
    if set(buffer) == set(target):
        raise ValueError(message('A target must be outside the physical buffer piece.'))
    rotation = next(r for r in rotations() if r.stickers[buffer] == target)
    reverse = {destination: source for source, destination in rotation.positions.items()}
    bp, tp = _key(buffer)[0], _key(target)[0]
    return {position: rotation.positions[position] if position[0] == bp else
            reverse[position] if position[0] == tp else position for position in SOLVED}


def corner_shot(state, buffer, target):
    """Oriented virtual two-piece swap, used only to verify paired execution."""
    positions = _shot_positions(buffer, target)
    return {positions[position]: home for position, home in state.items()}


def _pair_effect(buffer, first, second):
    return corner_shot(corner_shot(SOLVED, buffer, first), buffer, second)


@lru_cache(maxsize=2048)
def _normalized_execution(source, performance=None):
    algorithm = performance_algorithm(source, performance)
    end = apply_moves(SOLVED, algorithm.moves)
    centers = tuple(_at(end, face) for face in 'ULFRBD')
    frame = next(r for r in rotations() if tuple(_at(r.state, f) for f in 'ULFRBD') == centers)
    reset = inverse_moves(frame.moves)
    moves = execution_moves(simplified_algorithm(algorithm).moves + reset)
    return moves, apply_moves(end, reset), reset


@dataclass(frozen=True)
class AlgorithmPart:
    case_id: str
    name: str
    source: str
    algorithm_id: str
    setup: tuple
    orientation_reset: tuple


@dataclass(frozen=True)
class CornerStep:
    first: str
    second: str
    letters: str
    moves: tuple
    parts: tuple[AlgorithmPart, ...]
    start: int
    end: int
    correction: bool = False


@dataclass(frozen=True)
class CornerPlan:
    scramble: str
    scheme_name: str
    scheme_snapshot: dict
    buffer: str
    trace: TraceResult
    initial: dict
    final: dict
    steps: tuple[CornerStep, ...]
    algorithm: Algorithm
    parity_target: str | None
    warnings: tuple[str, ...]
    remaining_twists: tuple[str, ...] = ()
    category: str = 'corners'

    def trace_field(self, suffix):
        return getattr(self.trace, self.category[:-1] + '_' + suffix)



def target_letter(scheme, sticker):
    value = (scheme.edges if len(sticker) == 2 else scheme.corners).stickers.get(sticker, '')
    return value if value and value != 'BUFFER' else '?'


def build_corner_plan(scramble, scheme, records=None, corner_cycle_break_overrides=None):
    return build_plan(scramble, scheme, records, 'corners', corner_cycle_break_overrides)


def build_edge_plan(scramble, scheme, records=None, edge_cycle_break_overrides=None):
    return build_plan(scramble, scheme, records, 'edges', edge_cycle_break_overrides)


def _odd_corners(state):
    # Count inversions of physical pieces. Twists do not affect parity; this
    # also lets someone analyze edges before assigning a corner buffer.
    ranks = {frozenset(p): i for i, p in enumerate(CORNER_PIECES)}
    perm = [ranks[frozenset(_at(state, p))] for p in CORNER_PIECES]
    return sum(a > b for i, a in enumerate(perm) for b in perm[i+1:]) % 2


def build_plan(scramble, scheme, records=None, category='corners', overrides=None):
    return _build_plan(scramble, scheme, records, category, overrides, None)


def plan_for_state(initial, scheme, records, category):
    """Run the same trace and algorithm checks before encoding a training scramble."""
    return _build_plan('', scheme, records, category, None, initial)


@lru_cache(maxsize=48)
def catalog_frame(buffer, category):
    stickers = EDGE_STICKER_ORDER if category == 'edges' else CORNER_STICKER_ORDER
    if buffer not in stickers:
        raise ValueError(message('Set a valid edge buffer in Letter Schemes first.') if category == 'edges' else
                         message('Set a valid corner buffer in Letter Schemes first.'))
    standard = 'UF' if category == 'edges' else 'UFR'
    return next(r for r in rotations() if r.stickers[buffer] == standard)


def _build_plan(scramble, scheme, records, category, overrides, initial):
    if scheme is None:
        raise ValueError(message('Choose a letter scheme first.'))
    if category not in ('corners','edges'): raise ValueError('Unknown piece type')
    edge = category == 'edges'
    cat = getattr(scheme, category)
    pieces, order, priority, stickers, catalog_buffer = (
        (EDGE_PIECES, EDGE_STICKER_ORDER, STANDARD_EDGE_PRIORITY, STANDARD_EDGE_STICKER, 'UF') if edge else
        (CORNER_PIECES, CORNER_STICKER_ORDER, STANDARD_CORNER_PRIORITY, STANDARD_CORNER_STICKER, 'UFR'))
    buffer = cat.buffer_sticker or cat.buffer_piece
    frame = catalog_frame(buffer, category)
    snapshot = deepcopy(scheme.to_dict())
    if initial is None:
        initial = simulate(scramble, scheme.memo_up, scheme.memo_front, scheme.scramble_from_own_orientation)
    parity_swap = bool(edge and scheme.three_style_enabled and _odd_corners(initial))
    swap = (find_piece_for_sticker(buffer, pieces), scheme.edge_parity_partner or 'UR')
    # Use the tracer's virtual identities for memo and verification only.
    # Playback starts on the actual scramble, leaving a physical parity swap for later.
    trace_state = _memo_swap_edge_identities(initial, *swap) if parity_swap else initial
    targets, orientation, cycles, flags, breaks = _trace_category(trace_state, cat, order, pieces,
                                                                  priority, stickers, overrides)
    letters = [target_letter(scheme, target) for target in targets]
    trace = TraceResult([], [], [], [], [], [], three_style_parity_applied=parity_swap)
    for suffix, value in [('targets', targets), ('letters', letters), ('orientation', orientation),
                          ('cycle_ids', cycles), ('orientation_target_flags', flags), ('cycle_breaks', breaks),
                          ('pairs', [''.join(letters[i:i+2]) for i in range(0,len(letters),2)])]:
        setattr(trace, category[:-1] + '_' + suffix, value)
    records, warnings, steps, all_moves, stages = records or {}, [], [], [], []

    def resolve_distinct(first, second):
        a, b = frame.stickers[first], frame.stickers[second]
        key = a + ':' + b
        builtins = builtin_algorithms(key)
        record = records.get(key)
        preferred = record.preferred_algorithm if record else ''
        personal = next((alg for alg in record.algorithms if alg.id == preferred), None) if record else None
        selected = personal or next((alg for alg in builtins if alg.id == preferred), builtins[0])
        candidates = [selected] + ([builtins[0]] if selected is not builtins[0] else [])
        for candidate in candidates:
            try:
                moves, effect, reset = _normalized_execution(variant_source(candidate), record.executions.get(candidate.id) if record else None)
                if effect != _pair_effect(catalog_buffer, a, b):
                    raise ValueError('Incorrect algorithm effect')
                result = execution_moves(frame.moves + moves + inverse_moves(frame.moves))
                if apply_moves(SOLVED, result) != _pair_effect(buffer, first, second):
                    raise ValueError(message('Wrong buffer setup'))
                part = AlgorithmPart(key, candidate.name, candidate.alg, candidate.id, frame.moves, reset)
                return result, (part,)
            except (ValueError, StopIteration):
                warnings.append(message('{0}: saved choice could not be verified; using the built-in recommendation.', key.replace(':', ' / ')))
        raise ValueError(message('Could not verify an algorithm for ') + first + ' / ' + second)

    current = initial
    def add_pair(first, second):
        nonlocal current
        if first == second: return
        if set(first) == set(second):
            raise ValueError(message('Twist targets cannot be used as a permutation pair.'))
        moves, parts = resolve_distinct(first, second)
        if len(all_moves) + len(moves) > MAX_WALKTHROUGH_MOVES:
            raise ValueError(message('This walkthrough exceeds 2400 moves. Choose shorter case algorithms first.'))
        letters = target_letter(scheme, first) + target_letter(scheme, second)
        start = len(all_moves)
        all_moves.extend(moves)
        step = CornerStep(first, second, letters, moves, parts, start, len(all_moves))
        steps.append(step)
        label = f'{len(steps)} · {letters if "?" not in letters else first + " / " + second}'
        stages.append(Stage(label, start, len(all_moves)))
        current = apply_moves(current, moves)

    # Orientation targets are deliberately omitted before pairing. With odd
    # permutation parity, pairing the final permutation target with a twist
    # target would execute a different case and reserve the wrong parity shot.
    targets = [target for target, orientation_target in zip(targets, flags)
               if not orientation_target]
    parity = targets[-1] if len(targets) % 2 else None
    for i in range(0, len(targets) - 1, 2): add_pair(targets[i], targets[i + 1])

    # Verify permutation against the reserved parity shot, but leave all
    # residual orientation alone. No twist algorithms are synthesized.
    expected = corner_shot(SOLVED, buffer, parity) if parity else SOLVED
    reverse = inverse_state(expected)
    checked = _memo_swap_edge_identities(current, *swap) if parity_swap else current
    delta = dict(SOLVED)
    for sticker in order:
        position = _key(sticker)
        delta[position] = reverse[_key(checked[position])]
    if not all(_physical_correct(delta, piece, order) for piece in pieces):
        raise ValueError(message('The edge target sequence could not be verified.') if edge else message('The corner target sequence could not be verified.'))
    twists = tuple(piece for piece, stickers in pieces.items()
                   if any(_at(delta, sticker) != sticker for sticker in stickers))
    if any(_at(current, s) != _at(initial, s) for s in (CORNER_STICKER_ORDER if edge else EDGE_STICKER_ORDER) + list('ULFRBD')):
        raise ValueError(message('The edge algorithms unexpectedly changed corners or centers.') if edge else message('The corner algorithms unexpectedly changed edges or centers.'))
    moves = tuple(all_moves)
    algorithm = Algorithm(' '.join(moves), moves, tuple(stages))
    return CornerPlan(scramble.strip(), scheme.name, snapshot, buffer, trace, initial, current,
                      tuple(steps), algorithm, parity, tuple(dict.fromkeys(warnings)), twists, category)


def edge_parity_pair(scheme):
    """Display parity at UF; the tracing buffer is deliberately independent."""
    helper = find_piece_for_sticker(scheme.edge_parity_partner or 'UR', EDGE_PIECES)
    # UF cannot be swapped with itself. Keep a legal preview even when the
    # chosen tracing helper is UF or an older import contains an invalid value.
    return 'UF', helper if helper and helper != 'UF' else 'UR'


def walkthrough_initial(plan, other_pieces='scrambled'):
    """A display-only state; never modify the scramble or the saved scheme."""
    initial = dict(plan.initial)
    if other_pieces != 'solved':
        return initial
    if plan.category == 'corners':
        for position, home in SOLVED.items():
            if len(home) == 2: initial[position] = home
        scheme = LetterScheme.from_dict(plan.scheme_name, plan.scheme_snapshot)
        pair = edge_parity_pair(scheme)
        if plan.parity_target and pair:
            initial = _memo_swap_edge_identities(initial, *pair)
    else:
        # Show the corners after their paired shots. On odd scrambles their
        # one outstanding swap preserves the physical parity of the real edges.
        corners = SOLVED
        if _odd_corners(initial):
            cat = LetterScheme.from_dict(plan.scheme_name, plan.scheme_snapshot).corners
            buffer, target = 'UFR', 'UBL'
            chosen = cat.buffer_sticker or cat.buffer_piece
            if chosen in CORNER_STICKER_ORDER:
                targets, _, _, flags, _ = _trace_category(initial, cat, CORNER_STICKER_ORDER,
                    CORNER_PIECES, STANDARD_CORNER_PRIORITY, STANDARD_CORNER_STICKER, None)
                ordinary = [s for s, flip in zip(targets, flags) if not flip]
                if len(ordinary) % 2:
                    buffer, target = chosen, ordinary[-1]
            corners = corner_shot(SOLVED, buffer, target)
        initial.update({p: corners[p] for p, s in SOLVED.items() if len(s) == 3})
    return initial
