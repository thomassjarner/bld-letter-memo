"""Verified BLDDB manmade UFR and UF algorithms, in upstream popularity order.

Code-owned choices never enter the user's saved records. Legacy builtin IDs
remain round-trippable in backups, but are not offered or executed as defaults.
Personal algorithms and their explicit preferences still take precedence.
"""
from core.messages import message
from core.commutator_finder import concise_notation
from collections.abc import Mapping
from dataclasses import dataclass
from functools import cached_property, lru_cache
from hashlib import sha256
import json
from pathlib import Path

from core.algorithms import Algorithm, linked_execution, parse_algorithm
from core.three_style import cases, family, family_name


QUALITY_NOTICE = (message('BLDDB manmade algorithms · ranked by source count. Popularity does not guarantee an optimal alg; you can save your own.'))
CATALOG_PATH = Path(__file__).with_name('blddb_corner_catalog.json')


def case_source_url(key):
    kind = family_name(key)
    case = cases(kind)[key]
    return f'https://v2.blddb.net/{kind[:-1]}?position={family(kind).BUFFER}-{case.first}-{case.second}&mode=manmade'


@dataclass(frozen=True)
class BuiltinAlgorithm:
    id: str
    original_notation: str
    origin: str
    position: str
    source_count: int
    rank: int
    variant: int
    variant_count: int
    raw_alg: str
    commutator: str
    sources: tuple[str, ...]

    @cached_property
    def alg(self):
        return concise_notation(self.original_notation)

    @cached_property
    def name(self):
        label = "{0} · {1} source" if self.source_count == 1 else "{0} · {1} sources"
        return message(label, self.raw_alg, self.source_count)

    @cached_property
    def execution(self):
        # The importer verifies that the two spellings have the same layer
        # rotations. BLDDB's move column records the actual finger sequence.
        written = parse_algorithm(self.raw_alg)
        return Algorithm(self.alg, written.moves, written.stages, explicit_moves=True)

    @property
    def moves(self):
        return self.execution.moves

    @property
    def source_url(self):
        kind = 'edge' if self.position.startswith('UF-') else 'corner'
        return f'https://v2.blddb.net/{kind}?position={self.position}&mode=manmade'


def variant_source(variant):
    """Keep the supplied commutator and its chosen execution together."""
    if isinstance(variant, BuiltinAlgorithm): return variant.execution
    if getattr(variant, 'final_moves', ''):
        try: return linked_execution(variant.alg, variant.final_moves)
        except ValueError: pass  # An invalid imported override cannot replace the underlying algorithm.
    return variant.alg


@lru_cache(maxsize=2)
def _snapshot(kind='corners'):
    path = CATALOG_PATH if kind == 'corners' else CATALOG_PATH.with_name('blddb_edge_catalog.json')
    data = json.loads(path.read_text(encoding='utf-8'))
    if (data.get('schema') != 1 or data['metadata'].get('buffer') != family(kind).BUFFER
            or set(data['cases']) != set(cases(kind))):
        raise ValueError(message('The bundled BLDDB catalog for {0} is incomplete.', family(kind).BUFFER))
    return data


def catalog_metadata(kind='corners'):
    return dict(_snapshot(kind)['metadata'])


class _RankedCases(Mapping):
    """Parse the offline snapshot once; materialize only the alternatives a user visits."""
    def __init__(self, kind):
        self.entries = _snapshot(kind)['cases']
        self.buffer = family(kind).BUFFER
        self.loaded = {}

    def __len__(self):
        return len(self.entries)

    def __iter__(self):
        return iter(self.entries)

    def __getitem__(self, key):
        if key in self.loaded:
            return self.loaded[key]
        entry = self.entries[key]
        variants = []
        previous_count = float('inf')
        for rank, group in enumerate(entry['groups'], 1):
            sources = tuple(group['sources'])
            if not sources or len(sources) > previous_count:
                raise ValueError(message('Invalid BLDDB popularity order: {0}', key))
            previous_count = len(sources)
            count = len(group['variants'])
            for index, item in enumerate(group['variants'], 1):
                # Rank/source count are deliberately absent from the ID: a
                # saved choice survives later popularity changes.
                identifier = 'builtin:blddb:' + sha256((key + '\n' + item['moves']).encode()).hexdigest()[:24]
                variants.append(BuiltinAlgorithm(
                    identifier, item['source'], 'blddb', self.buffer + '-' + key.replace(':', '-'),
                    len(sources), rank, index, count, item['moves'], item['commutator'], sources))
        if not variants:
            raise ValueError(message('No BLDDB alternatives for {0}', key))
        self.loaded[key] = tuple(variants)
        return self.loaded[key]


@lru_cache(maxsize=2)
def blddb_case_algorithms(kind='corners'):
    return _RankedCases(kind)


def builtin_algorithms(key):
    catalog = blddb_case_algorithms('edges') if family_name(key) == 'edges' else blddb_case_algorithms()
    return catalog[key]


def display_builtin_algorithms(key, retained=()):
    # Old supplied/setup/generated choices never reappear through a retained
    # legacy preference. The original preference is left untouched in backups.
    return builtin_algorithms(key)
