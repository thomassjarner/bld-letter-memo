"""Read-only commutator components and move-to-notation tracking."""
from core.messages import message
from dataclasses import dataclass
from functools import lru_cache

from core.algorithms import corresponding_turns, clean_with_indices, raw_half_directions, unsigned_half, _Parser, inverse_moves, parse_algorithm
from core.commutator_finder import execution_signature, find_commutator


@dataclass(frozen=True)
class NotationToken:
    text: str
    reference: int = -1


@dataclass(frozen=True)
class TrackedMove:
    move: str
    references: frozenset = frozenset()
    components: frozenset = frozenset()


@dataclass(frozen=True)
class Component:
    label: str
    start: int
    end: int


@dataclass(frozen=True)
class CommutatorStudy:
    tokens: tuple
    tracked: tuple
    components: tuple

    @property
    def source(self): return ''.join(t.text for t in self.tokens)

    @property
    def moves(self): return tuple(t.move for t in self.tracked)


def _structured(node):
    kind, parts = node
    if kind in ('comm', 'conj'): return True
    if kind == 'seq': return any(_structured(n) for n in parts)
    if kind == 'inverse': return _structured(parts)
    if kind == 'repeat': return _structured(parts[0])
    return False


@lru_cache(maxsize=256)
def commutator_study(source, *, grouped=False):
    """Retain written structure, or recover only execution-equivalent notation."""
    try:
        parsed = parse_algorithm(source)
        node = _Parser(source).sequence()
        if not _structured(node):
            found = find_commutator(source, max_checks=1500, max_seconds=.08)
            if found is None: return None
            node = _Parser(found.expression).sequence()
        tokens, references = [], {}

        def add(text, reference=-1): tokens.append(NotationToken(text, reference))

        def render(n, path=()):
            kind, parts = n
            if kind == 'move':
                reference = len(references)
                references[path] = reference
                add(parts, reference)
            elif kind == 'seq':
                for i, child in enumerate(parts):
                    if i: add(' ')
                    render(child, path + (i,))
            elif kind in ('comm', 'conj'):
                add('['); render(parts[0], path + (0,))
                add(', ' if kind == 'comm' else ': ')
                render(parts[1], path + (1,)); add(']')
            elif kind == 'inverse':
                add('('); render(parts, path + (0,)); add(")'")
            else:
                add('('); render(parts[0], path + (0,)); add(')' + str(parts[1]))

        def undo(items):
            return tuple(TrackedMove(inverse_moves((m.move,))[0], m.references) for m in reversed(items))

        def items(n, path):
            kind, parts = n
            if kind == 'move': return (TrackedMove(parts, frozenset((references[path],))),)
            if kind == 'seq': return tuple(m for i, child in enumerate(parts) for m in items(child, path + (i,)))
            if kind == 'inverse': return undo(items(parts, path + (0,)))
            if kind == 'repeat': return items(parts[0], path + (0,)) * parts[1]
            a, b = items(parts[0], path + (0,)), items(parts[1], path + (1,))
            return a + b + undo(a) + (undo(b) if kind == 'comm' else ())

        def sections(n, path=()):
            kind, parts = n
            if kind == 'conj':
                a = items(parts[0], path + (0,))
                if grouped:
                    body = message('Commutator') if _structured(parts[1]) else message('Algorithm')
                    return [(message('Setup'), a), (body, items(parts[1], path + (1,))),
                            (message('Undo setup'), undo(a))]
                return [(message('Setup'), a)] + sections(parts[1], path + (1,)) + [(message('Undo setup'), undo(a))]
            if kind == 'comm':
                if grouped:
                    return [(message('Commutator'), items(n, path))]
                a, b = items(parts[0], path + (0,)), items(parts[1], path + (1,))
                return [('A', a), ('B', b), (message('Undo A'), undo(a)), (message('Undo B'), undo(b))]
            if kind == 'inverse':
                if grouped:
                    opposite = {message('Setup'): message('Undo setup'), message('Undo setup'): message('Setup')}
                    return [(opposite.get(label, label), undo(m))
                            for label, m in reversed(sections(parts, path + (0,)))]
                return [((label[5:6].upper() + label[6:]) if label.startswith('Undo ') else
                         message('Undo setup') + label[5:] if label.startswith('Setup') else message('Undo ') + label, undo(m))
                        for label, m in reversed(sections(parts, path + (0,)))]
            if kind == 'repeat':
                return [(f'{label} · {i + 1}/{parts[1]}', m) for i in range(parts[1])
                        for label, m in sections(parts[0], path + (0,))]
            if kind == 'seq' and _structured(n):
                if grouped:
                    middle = [i for i, child in enumerate(parts) if _structured(child)]
                    lo, hi = middle[0], middle[-1]
                    pre = tuple(m for i in range(lo) for m in items(parts[i], path + (i,)))
                    post = tuple(m for i in range(hi+1, len(parts)) for m in items(parts[i], path + (i,)))
                    if pre and tuple(m.move for m in post) == tuple(m.move for m in undo(pre)):
                        body = tuple(m for i in range(lo, hi+1) for m in items(parts[i], path + (i,)))
                        return [(message('Setup'), pre), (message('Commutator'), body), (message('Undo setup'), post)]
                result, pending = [], ()
                for i, child in enumerate(parts):
                    if _structured(child):
                        if pending: result.append((message('Moves'), pending)); pending = ()
                        result.extend(sections(child, path + (i,)))
                    else: pending += items(child, path + (i,))
                if pending: result.append((message('Moves'), pending))
                return result
            return [(message('Algorithm'), items(n, path))]

        render(node)
        tracked, components = [], []
        for label, moves in sections(node):
            if not moves: continue
            index, start = len(components), len(tracked)
            tracked.extend(TrackedMove(m.move, m.references, frozenset((index,))) for m in moves)
            components.append(Component(label, start, len(tracked)))
        study = CommutatorStudy(tuple(tokens), tuple(tracked), tuple(components))
        if execution_signature(study.moves) != execution_signature(parsed.moves): return None
        return study
    except (ValueError, KeyError):
        return None


def _clean_tracking(tracked, *, reduce_overlap=False):
    return tuple(TrackedMove(move, frozenset().union(*(tracked[i].references for i in indices)),
                             frozenset().union(*(tracked[i].components for i in indices)))
                 for move, indices in clean_with_indices((m.move for m in tracked), reduce_overlap=reduce_overlap))


def component_execution(study, final):
    """Fold within each part; map signed half turns by occurrence, never by face alone."""
    raw = raw_half_directions(study.moves, final)
    moves, tracking, components = [], [], []
    for part in study.components:
        start = len(moves)
        for move, idx in clean_with_indices(raw[part.start:part.end], cancel=False):
            pieces = [study.tracked[part.start+i] for i in idx]
            moves.append(move)
            tracking.append(TrackedMove(move, frozenset().union(*(x.references for x in pieces)),
                                        frozenset().union(*(x.components for x in pieces))))
        components.append(Component(part.label, start, len(moves)))
    return tuple(moves), tuple(tracking), tuple(components)


def align_notation(study, moves):
    """Track exact leaves, or all contributors to a combined same-axis turn."""
    moves = tuple(moves)
    if study is None or execution_signature(study.moves) != execution_signature(moves): return None
    if moves == study.moves: return study.tracked
    for overlap in (False, True):
        cleaned = _clean_tracking(study.tracked, reduce_overlap=overlap)
        if tuple(map(unsigned_half, moves)) == tuple(unsigned_half(m.move) for m in cleaned):
            return tuple(TrackedMove(m, t.references, t.components) for m, t in zip(moves, cleaned))
    mapping = corresponding_turns(tuple(m.move for m in cleaned), moves)
    if mapping is None: return None
    return tuple(TrackedMove(move, frozenset().union(*(cleaned[i].references for i in owners)),
                             frozenset().union(*(cleaned[i].components for i in owners)))
                 for move, owners in zip(moves, mapping))
