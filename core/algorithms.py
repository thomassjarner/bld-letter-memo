"""Bounded algorithm notation and sticker simulation for learning tools.

The scramble tracer retains its original parser and behavior. This engine
adds slices, rotations, lowercase/wide turns and structured alg notation.
"""
from core.messages import message
from dataclasses import dataclass
from functools import lru_cache
import re

from core.tracer import MOVES, _at, _key, _orient, _rot, _solved

MAX_MOVES = 600
MAX_INPUT = 8000


def inverse_moves(moves):
    return tuple(m if is_half_turn(m) else m[:-1] if m.endswith("'") else m + "'"
                 for m in reversed(moves))


def is_half_turn(move):
    return move.endswith(("2", "2'"))


def unsigned_half(move):
    return move[:-1] if move.endswith("2'") else move


def turn_amount(move):
    if move.endswith("2'"): return -2
    if move.endswith("2"): return 2
    return -1 if move.endswith("'") else 1


@lru_cache(maxsize=128)
def move_spec(move):
    face = move[0]
    amount = turn_amount(move)
    if face in MOVES:
        axis, layer, direction = MOVES[face]
        layers = (layer, 0) if 'w' in move else (layer,)
    elif face in 'MES':
        axis, direction = {'M': ('x', 1), 'E': ('y', 1), 'S': ('z', -1)}[face]
        layers = (0,)
    else:
        axis, direction = {'x': ('x', -1), 'y': ('y', -1), 'z': ('z', -1)}[face]
        layers = (-1, 0, 1)
    return axis, layers, direction * amount


def apply_move(state, move):
    axis, layers, quarter = move_spec(move)
    index = 'xyz'.index(axis)
    return {(_rot(p, axis, quarter), _rot(n, axis, quarter)) if p[index] in layers else (p, n): home
            for (p, n), home in state.items()}


@dataclass(frozen=True)
class Stage:
    label: str
    start: int
    end: int


@dataclass(frozen=True)
class Algorithm:
    source: str
    moves: tuple[str, ...]
    stages: tuple[Stage, ...]

    @property
    def expanded(self):
        return ' '.join(self.moves)


def _expand(node):
    kind, parts = node
    if kind == 'move':
        return (parts,)
    if kind == 'seq':
        result = ()
        for child in parts:
            result += _expand(child)
            if len(result) > MAX_MOVES:
                raise ValueError(message('Use at most {0} expanded moves.', MAX_MOVES))
        return result
    if kind == 'inverse':
        return inverse_moves(_expand(parts))
    if kind == 'repeat':
        child, count = parts
        moves = _expand(child)
        if len(moves) * count > MAX_MOVES:
            raise ValueError(message('Use at most {0} expanded moves.', MAX_MOVES))
        return moves * count
    a, b = (_expand(child) for child in parts)
    result = a + b + inverse_moves(a)
    if kind == 'comm':
        result += inverse_moves(b)
    if len(result) > MAX_MOVES:
        raise ValueError(message('Use at most {0} expanded moves.', MAX_MOVES))
    return result


class _Parser:
    def __init__(self, source):
        self.text = re.sub(r'//[^\n]*', '', source).replace('’', "'").replace('′', "'")
        self.index = 0

    def space(self):
        while self.index < len(self.text) and self.text[self.index].isspace():
            self.index += 1

    def sequence(self, stops='', depth=0):
        if depth > 16:
            raise ValueError(message('Algorithm groups are nested too deeply.'))
        children = []
        while True:
            self.space()
            if self.index == len(self.text) or self.text[self.index] in stops:
                break
            char = self.text[self.index]
            self.index += 1
            if char in '([':
                left = self.sequence(')' if char == '(' else ',:]', depth + 1)
                if self.index >= len(self.text):
                    raise ValueError(message('Close every algorithm group.'))
                separator = self.text[self.index]
                self.index += 1
                if char == '(':
                    node = left
                else:
                    if separator not in ',:':
                        raise ValueError(message('Use [A, B] or [setup: algorithm].'))
                    right = self.sequence(']', depth + 1)
                    if self.index >= len(self.text) or self.text[self.index] != ']':
                        raise ValueError(message('Close every algorithm group.'))
                    self.index += 1
                    if not _expand(left) or not _expand(right):
                        raise ValueError(message('Both parts of a commutator/setup must contain moves.'))
                    node = ('comm' if separator == ',' else 'conj', (left, right))
                # Group repetition and inverse suffixes, without expanding a
                # large repetition before checking its size.
                if self.index < len(self.text) and self.text[self.index].isdigit():
                    end = self.index
                    while end < len(self.text) and self.text[end].isdigit():
                        end += 1
                    digits = self.text[self.index:end]
                    if len(digits) > 4:
                        raise ValueError(message('Use at most {0} expanded moves.', MAX_MOVES))
                    node = ('repeat', (node, int(digits)))
                    self.index = end
                if self.index < len(self.text) and self.text[self.index] == "'":
                    node = ('inverse', node)
                    self.index += 1
            elif char == ':' and children:
                # Also accept setup:[A,B], the common shorthand used by the
                # supplied alg sheet. Colons belonging to [setup: alg] are
                # already consumed by that group's separator handling.
                left = children[0] if len(children) == 1 else ('seq', tuple(children))
                right = self.sequence(stops, depth + 1)
                if not _expand(left) or not _expand(right):
                    raise ValueError(message('Both parts of a setup must contain moves.'))
                return ('conj', (left, right))
            elif char in 'URFDLBurfdlbMESxyz':
                move = char.upper() + 'w' if char in 'urfdlb' else char
                if self.index < len(self.text) and self.text[self.index] == 'w':
                    if char not in 'URFDLB':
                        raise ValueError(message('Use w only after a face turn, such as Rw.'))
                    move += 'w'
                    self.index += 1
                if self.index < len(self.text) and self.text[self.index] in "2'":
                    suffix = self.text[self.index]
                    move += suffix
                    self.index += 1
                    if suffix == '2' and self.index < len(self.text) and self.text[self.index] == "'":
                        move += "'"
                        self.index += 1
                node = ('move', move)
            else:
                raise ValueError(message('Unexpected notation: {0}. Use face/slice/rotation moves, (groups), or [A, B].', char))
            children.append(node)
            if len(children) > MAX_MOVES:
                raise ValueError(message('Use at most {0} expanded moves.', MAX_MOVES))
        return children[0] if len(children) == 1 else ('seq', tuple(children))


def parse_algorithm(source):
    if not isinstance(source, str) or len(source) > MAX_INPUT:
        raise ValueError(message('Use at most {0} characters.', MAX_INPUT))
    parser = _Parser(source)
    node = parser.sequence()
    parser.space()
    if parser.index != len(parser.text):
        raise ValueError(message('Unexpected closing group.'))
    moves = _expand(node)
    if not moves:
        raise ValueError(message('Enter an algorithm first.'))
    if len(moves) > MAX_MOVES:
        raise ValueError(message('Use at most {0} expanded moves.', MAX_MOVES))
    setup, core = (), node
    if node[0] == 'conj':
        setup, core = _expand(node[1][0]), node[1][1]
    sections = [(message('Setup'), setup)] if setup else []
    if core[0] == 'comm':
        a, b = (_expand(child) for child in core[1])
        sections += [('A', a), ('B', b), (message('Undo A'), inverse_moves(a)), (message('Undo B'), inverse_moves(b))]
    else:
        sections += [(message('Algorithm'), _expand(core))]
    if setup:
        sections.append((message('Undo setup'), inverse_moves(setup)))
    stages, index = [], 0
    for label, section in sections:
        if section:
            stages.append(Stage(label, index, index + len(section)))
            index += len(section)
    return Algorithm(source.strip(), moves, tuple(stages))


def algorithm_states(algorithm, initial=None):
    states = [dict(_solved() if initial is None else initial)]
    for move in algorithm.moves:
        states.append(apply_move(states[-1], move))
    return states


@lru_cache(maxsize=2048)
def wide_pair(first, second):
    """A face and its adjacent slice, expressed in the outer face's frame."""
    outer, middle = (second, first) if first[0] in 'MES' else (first, second)
    if outer.rstrip("2'") not in ('U','D','L','R','F','B') or middle[0] not in 'MES':
        return None
    axis, _, face_q = move_spec(outer)
    other, _, slice_q = move_spec(middle)
    if axis != other or (face_q - slice_q) % 4:
        return None
    # An unsigned double has no directional preference. An explicitly signed
    # slice can set its direction; two explicitly opposing turns stay separate.
    if is_half_turn(outer) and middle.endswith("2'"):
        if outer.endswith("2'") and face_q != slice_q: return None
        face_q = slice_q
    suffix = outer[1:]
    if is_half_turn(outer):
        suffix = "2" if face_q == move_spec(outer[0] + "2")[2] else "2'"
    return outer[0] + 'w' + suffix


def clean_with_indices(moves, *, cancel=True, fold=True):
    """Return execution tokens plus the source occurrences that produced each."""
    items = [(move, (i,)) for i, move in enumerate(moves)]
    while True:
        result = []
        for move, owners in items:
            base, axis = move.rstrip("2'"), move_spec(move)[0]
            match = None
            if cancel:
                for j in range(len(result)-1, -1, -1):
                    old = result[j][0]
                    if move_spec(old)[0] != axis: break
                    if old.rstrip("2'") == base:
                        match = j
                        break
            if match is None:
                result.append((move, owners))
            else:
                old, earlier = result[match]
                q = (turn_amount(old) + turn_amount(move)) % 4
                if q: result[match] = (base + ('', '', '2', "'")[q], earlier + owners)
                else: result.pop(match)
        if not fold: return tuple(result)
        combined = []
        for move, owners in result:
            wide = wide_pair(combined[-1][0], move) if combined else None
            if wide: combined[-1] = (wide, combined[-1][1] + owners)
            else: combined.append((move, owners))
        if not cancel or len(combined) == len(result): return tuple(combined)
        items = combined


def simplify_moves(moves):
    return tuple(m for m, _ in clean_with_indices(moves, fold=False))


def execution_moves(moves):
    return tuple(m for m, _ in clean_with_indices(moves))


def raw_half_directions(raw, final):
    """Map half-turn annotations back to their original, unexpanded occurrences."""
    raw = list(raw)
    cleaned = clean_with_indices(raw)
    if tuple(unsigned_half(m) for m, _ in cleaned) == tuple(map(unsigned_half, final)):
        for (move, indices), target in zip(cleaned, final):
            if move != target and is_half_turn(move):
                for i in indices:
                    if is_half_turn(raw[i]):
                        positive = unsigned_half(raw[i])
                        raw[i] = positive if move_spec(positive)[2] == move_spec(target)[2] else positive + "'"
    return tuple(raw)


def staged_execution(alg):
    """Keep the written stages, folding only gestures inside each one."""
    final = execution_moves(alg.moves)
    try:
        written = parse_algorithm(alg.source)
        if tuple(map(unsigned_half, execution_moves(written.moves))) != tuple(map(unsigned_half, final)):
            written = alg  # e.g. an extra orientation reset was added to a recall card
    except ValueError:
        written = alg
    raw = raw_half_directions(written.moves, final)
    moves, stages = [], []
    for stage in written.stages or (Stage(message('Algorithm'),0,len(raw)),):
        start = len(moves)
        moves.extend(m for m,_ in clean_with_indices(raw[stage.start:stage.end],cancel=False))
        stages.append(Stage(stage.label,start,len(moves)))
    if tuple(moves) == alg.moves and tuple(stages) == alg.stages: return alg
    return Algorithm(alg.source,tuple(moves),tuple(stages))


def performance_algorithm(source, saved=None):
    """Overlay an exact per-occurrence direction preference on the original source."""
    alg = parse_algorithm(source) if isinstance(source, str) else source
    if not saved: return alg
    original = execution_moves(alg.moves)
    edited = tuple(saved.split())
    if edited == original or tuple(map(unsigned_half, original)) != tuple(map(unsigned_half, edited)):
        return alg
    return Algorithm(alg.source, edited, (Stage(message('Execution'), 0, len(edited)),))


def simplified_algorithm(algorithm):
    """A clean execution sequence; retain the exact original source text."""
    if isinstance(algorithm, str):
        algorithm = parse_algorithm(algorithm)
    moves = execution_moves(algorithm.moves)
    if moves == algorithm.moves:
        return algorithm
    stages = (Stage(message('Execution'), 0, len(moves)),) if moves else ()
    return Algorithm(algorithm.source, moves, stages)


def normalized_state(algorithm):
    return _orient(algorithm_states(algorithm)[-1], 'W', 'G')


def inverse_state(state):
    solved = _solved()
    return {_key(home): solved[position] for position, home in state.items()}


def changed_stickers(state):
    return tuple(home for position, home in _solved().items() if state[position] != home)
