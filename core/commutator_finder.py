"""Bounded recovery of commutator notation from a move sequence.

Only same-axis turn cleanup is used to match executions. A different alg for
the same target case is never presented as a recovered commutator. Every
returned expression also passes an exact full-sticker-state comparison.
"""
from collections import deque
from dataclasses import dataclass
from functools import lru_cache
import time

from core.algorithms import execution_signature, is_half_turn, _Parser, _expand, algorithm_states, inverse_moves, move_spec, parse_algorithm, simplify_moves
from core.legacy_corner_algorithms import ALL_SUBMISSIONS

BASES = ('R', 'L', 'M', 'Rw', 'Lw', 'x', 'U', 'D', 'E', 'Uw', 'Dw', 'y', 'F', 'B', 'S', 'Fw', 'Bw', 'z')
MOVES = tuple(base + suffix for base in BASES for suffix in ('', "'", '2'))


@dataclass(frozen=True)
class CommutatorResult:
    expression: str
    method: str


@lru_cache(maxsize=1)
def _axis_forms():
    forms = {}
    for axis in 'xyz':
        found = {(0, 0, 0): ()}
        queue = deque([(0, 0, 0)])
        moves = [(move, execution_signature((move,))[0][1]) for move in MOVES if move_spec(move)[0] == axis]
        while queue:
            vector = queue.popleft()
            for move, delta in moves:
                target = tuple((a + b) % 4 for a, b in zip(vector, delta))
                if target not in found:
                    found[target] = found[vector] + (move,)
                    queue.append(target)
        forms[axis] = found
    return forms


def _normal_moves(signature):
    forms = _axis_forms()
    return tuple(move for axis, vector in signature for move in forms[axis][vector])


def _parts(node):
    kind, values = node
    if kind == 'comm': return (), _expand(values[0]), _expand(values[1])
    if kind == 'conj':
        inner = _parts(values[1])
        if inner is not None: return _expand(values[0]) + inner[0], inner[1], inner[2]
    if kind == 'inverse':
        inner = _parts(values)
        if inner is not None: return inner[0], inner[2], inner[1]
    return None


def _notation_parts(source):
    parser = _Parser(source)
    return _parts(parser.sequence())


def has_commutator_structure(source):
    parse_algorithm(source)
    return _notation_parts(source) is not None


def _format(setup, a, b):
    setup, a, b = simplify_moves(setup), simplify_moves(a), simplify_moves(b)
    if not a or not b: return None
    body = f'[{" ".join(a)}, {" ".join(b)}]'
    return f'[{" ".join(setup)}: {body}]' if setup else body


@lru_cache(maxsize=1024)
def concise_notation(source):
    """Shorten a conjugator without replacing the underlying execution.

    Rotate the four arms of the commutator through its setup, or pull
    a commuting setup turn into an insertion. Never bury a long setup
    in two complex arms or split an existing one-turn interchange.
    """
    if ':' not in source or ',' not in source:
        return source
    parts = _notation_parts(source)
    if not parts:
        return source
    setup, left, right = parts
    if not setup or len(setup) > 24 or max(len(left), len(right)) > 12:
        return source
    target = execution_signature(parse_algorithm(source).moves)
    def clean(moves):
        simple = simplify_moves(moves)
        normal = _normal_moves(execution_signature(simple))
        return normal if len(normal) < len(simple) else simple

    def score(s, a, b):
        # Prefer a traditional single interchange and compact insertion.
        return (len(s), min(len(a), len(b)), len(a) + len(b))

    best, answer = score(*parts), source
    queue = deque([(clean(setup), left, right)])
    seen = set()
    while queue and len(seen) < 48:
        s, a, b = queue.popleft()
        if (s, a, b) in seen or not a or not b:
            continue
        seen.add((s, a, b))
        if (score(s, a, b) < best and len(s) < len(setup)
                and min(len(a), len(b)) <= min(len(left), len(right))
                and max(len(a), len(b)) <= max(5, len(left), len(right))
                and len(s)+len(a)+len(b) <= sum(map(len, parts)) + int(len(setup) >= 4 or max(len(a),len(b)) <= 3)):
            expr = _format(s, a, b)
            if expr and execution_signature(parse_algorithm(expr).moves) == target:
                best, answer = score(s, a, b), expr
        if not s:
            continue
        # [A,B] = A [B,A'] A' = B [B',A] B'.
        for arm, x, y in ((a, b, inverse_moves(a)), (b, inverse_moves(b), a)):
            prefix = clean(s + arm)
            if len(prefix) < len(s):
                queue.append((prefix, x, y))
        # A final run of parallel layers can be peeled in either order.
        for i in range(len(s)-1, -1, -1):
            if move_spec(s[i])[0] != move_spec(s[-1])[0]:
                break
            c = (s[i],)
            x, y = (clean(c + arm + inverse_moves(c)) for arm in (a, b))
            if min(len(x), len(y)) == 1 and max(len(x), len(y)) <= 5:
                queue.append((s[:i]+s[i+1:], x, y))
    return answer


@lru_cache(maxsize=1)
def _known_forms():
    found = {}
    for _, _, notation in ALL_SUBMISSIONS:
        if notation.strip().casefold() in ('not found.', 'not found', ''): continue
        parts = _notation_parts(notation)
        if parts is None: continue
        setup, a, b = parts
        for left, right in ((a, b), (b, a)):
            expression = _format(setup, left, right)
            if expression is None: continue
            signature = execution_signature(parse_algorithm(expression).moves)
            if signature not in found or len(expression) < len(found[signature][0]):
                found[signature] = (expression, (setup, left, right))
    return found


def find_commutator(source, *, max_checks=5000, max_seconds=.45):
    original = parse_algorithm(source)
    target = execution_signature(original.moves)
    if not target: return None

    def verified(expression, method):
        if expression is None: return None
        candidate = parse_algorithm(expression)
        if (execution_signature(candidate.moves) == target
                and algorithm_states(candidate)[-1] == algorithm_states(original)[-1]):
            return CommutatorResult(concise_notation(expression), method)
        return None

    parts = _notation_parts(source)
    if parts is not None:
        return verified(_format(*parts), 'notation')
    known = _known_forms()
    if target in known:
        return verified(known[target][0], 'library')
    start = _normal_moves(target)
    if not 4 <= len(start) <= 80 or max_checks <= 0 or max_seconds <= 0: return None
    deadline, checks = time.perf_counter() + max_seconds, 0
    queue, seen, states = deque([(start, ())]), {target}, []

    def matches(moves, signature):
        nonlocal checks
        checks += 1
        return execution_signature(moves) == signature

    def exhausted():
        return checks >= max_checks or time.perf_counter() >= deadline

    while queue and len(states) < 64 and not exhausted():
        moves, setup = queue.popleft()
        signature = execution_signature(moves)
        states.append((moves, setup, signature))
        if signature in known:
            _, (prefix, a, b) = known[signature]
            result = verified(_format(setup + prefix, a, b), 'library')
            if result is not None: return result
        if len(moves) % 2 == 0:
            half = len(moves) // 2
            for split in range(1, half):
                a, b = moves[:split], moves[split:half]
                if matches(a + b + inverse_moves(a) + inverse_moves(b), signature):
                    result = verified(_format(setup, a, b), 'structure')
                    if result is not None: return result
        if len(setup) >= 6: continue
        children = []
        axes = {signature[0][0], signature[-1][0]}
        cost = (len(moves), sum(2 if is_half_turn(m) else 1 for m in moves))
        for move in MOVES:
            if move_spec(move)[0] not in axes or exhausted(): continue
            core = execution_signature(inverse_moves((move,)) + moves + (move,))
            checks += 1
            if core in known:
                _, (prefix, a, b) = known[core]
                result = verified(_format(setup + (move,) + prefix, a, b), 'library')
                if result is not None: return result
            if not core or core in seen: continue
            candidate = _normal_moves(core)
            next_cost = (len(candidate), sum(2 if is_half_turn(m) else 1 for m in candidate))
            if next_cost < cost:
                seen.add(core)
                children.append((next_cost, candidate, setup + (move,)))
        for _, moves, setup in sorted(children): queue.append((moves, setup))

    # Merging a half turn at an A/B boundary can hide an otherwise ordinary
    # commutator split. Try bounded partial-turn prefixes after quick peeling.
    def prefixes(moves):
        found = set()
        for length in range(1, min(10, len(moves)) + 1):
            prefix = moves[:length]
            base = prefix[-1].rstrip("2'")
            for last in (prefix[-1], base, base + "'", base + '2'):
                candidate = prefix[:-1] + (last,)
                if candidate not in found:
                    found.add(candidate)
                    yield candidate
    for moves, setup, signature in states:
        for a in prefixes(moves):
            if exhausted(): return None
            remainder = _normal_moves(execution_signature(inverse_moves(a) + moves))
            for b in prefixes(remainder):
                if exhausted(): return None
                if matches(a + b + inverse_moves(a) + inverse_moves(b), signature):
                    result = verified(_format(setup, a, b), 'structure')
                    if result is not None: return result
    return None
