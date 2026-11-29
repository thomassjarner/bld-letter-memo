"""Generate independent, portable trainer setups from an oriented three-cycle."""
from collections import deque
from dataclasses import dataclass
from core.algorithms import inverse_state, normalized_state, parse_algorithm
from core.tracer import _apply, _at, _solved


@dataclass(frozen=True)
class ThreeStyleCase:
    id: str
    first: str
    second: str
    subset: str
    starter: str
    setup: str


def generate_cases(buffer, stickers, keys, subset, bodies):
    """Visit oriented cycles through face turns; preserve the caller's sticker order."""
    seeds = []
    for body in bodies:
        initial = inverse_state(normalized_state(parse_algorithm(body)))
        covered = set()
        for a in stickers:
            if a in covered or _at(initial, a) == a:
                continue
            b = _at(initial, a)
            triple = (a, b, _at(initial, b))
            covered.update(triple)
            seeds.append((triple, (), body))
    transitions = []
    for face in 'URFDLB':
        for suffix in ('', "'", '2'):
            move = face + suffix
            state = _apply(_solved(), move)
            transitions.append((move, {s: _at(state, s) for s in stickers}))
    queue, seen, found = deque(seeds), {s[0] for s in seeds}, {}
    while queue and len(found) < len(keys):
        triple, setup, body = queue.popleft()
        if buffer in triple:
            index = triple.index(buffer)
            first, second = triple[(index + 1) % 3], triple[(index + 2) % 3]
            key = first + ':' + second
            if key not in found:
                prefix = ' '.join(setup)
                alg = f'[{prefix}: {body}]' if prefix else body
                found[key] = ThreeStyleCase(key, first, second, subset(first, second), alg, prefix)
        for move, mapping in transitions:
            target = tuple(mapping[s] for s in triple)
            if target not in seen:
                seen.add(target)
                queue.append((target, (move,) + setup, body))
    if set(found) != set(keys):
        raise RuntimeError(f"Could not generate portable setups for all {buffer} cases.")
    return {key: found[key] for key in keys}
