"""Rank actual library executions, never a theoretical solution to the permutation."""
from dataclasses import dataclass
from functools import lru_cache
import json
from pathlib import Path

from core.algorithms import _expand, _Parser, inverse_moves, simplified_algorithm
from core.corner_algorithms import builtin_algorithms, variant_source
from core.three_style import for_case
from data.models import CaseAlgorithm


@dataclass(frozen=True)
class CaseMetric:
    moves: int
    setup: int | None
    algorithm_id: str


def setup_count(source):
    """Count the written lead-in to one commutator; plain moves are not zero-setup."""
    def split(node):
        kind, parts = node
        if kind == 'comm':
            return ()
        if kind == 'conj':
            rest = split(parts[1])
            return _expand(parts[0]) + rest if rest is not None else None
        if kind == 'inverse':
            return split(parts)
        if kind == 'repeat' and parts[1] > 0:
            return split(parts[0])
        if kind == 'seq':
            nested = [(i, s) for i, s in enumerate(parts) if s[0] != 'move']
            if len(nested) == 1:
                i, body = nested[0]
                prefix = tuple(p[1] for p in parts[:i])
                if inverse_moves(prefix) == tuple(p[1] for p in parts[i+1:]):
                    rest = split(body)
                    return prefix + rest if rest is not None else None
        return None
    turns = split(_Parser(source).sequence())
    return len(turns) if turns is not None else None


def notation_setup(source, moves, *, recover=False, max_seconds=2):
    count = setup_count(source)
    if count is None and recover:
        from core.commutator_finder import find_commutator
        # Only an exact representation of the listed execution is eligible.
        found = find_commutator(' '.join(moves), max_checks=1500, max_seconds=max_seconds)
        if found: count = setup_count(found.expression)
    return count


def measure_catalog_case(key):
    winner = min(builtin_algorithms(key), key=lambda a: len(simplified_algorithm(a.execution).moves))
    moves = simplified_algorithm(winner.execution).moves
    return CaseMetric(len(moves), notation_setup(winner.alg, moves, recover=True), winner.id)


@lru_cache(maxsize=1)
def _catalog_index():
    raw = json.loads(Path(__file__).with_name('case_metrics.json').read_text(encoding='utf-8'))
    return {key: CaseMetric(*row) for key, row in raw.items()}


@lru_cache(maxsize=1024)
def _personal_metric(key, identifier, alg, final):
    try:
        execution = simplified_algorithm(variant_source(CaseAlgorithm(identifier, '', alg, final)))
        if len(execution.moves) >= _catalog_index()[key].moves:
            return None
        if for_case(key).identify_case(execution) != key:
            return None
        setup = notation_setup(alg, execution.moves, recover=True, max_seconds=.08)
        return CaseMetric(len(execution.moves), setup, identifier)
    except ValueError:
        return None


def shortest_listed(key, record=None):
    best = _catalog_index()[key]
    for alg in record.algorithms if record else ():
        candidate = _personal_metric(key, alg.id, alg.alg, alg.final_moves)
        if candidate and candidate.moves < best.moves:
            best = candidate
    return best
