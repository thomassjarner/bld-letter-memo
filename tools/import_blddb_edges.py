"""Build the offline UF catalog from BLDDB's manmade edge tables.

    python tools/import_blddb_edges.py --check

Only --download accesses the network. To refresh, supply a reviewed full
commit SHA and date. Edge updates never overwrite the retained corner data.
"""
from __future__ import annotations

import argparse
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from core.algorithms import normalized_state, parse_algorithm
from core.commutator_finder import execution_signature
from core.edge_cases import edge_cases, identify_case_state
from tools.import_blddb_corners import _maps, _notation, render_catalog

REVISION = 'c573091a0819cc43f66e6b3f73dd2c673548e609'
SNAPSHOT_DATE = '2026-11-29'
UPSTREAM = ROOT / 'third_party/blddb/edge-upstream'
SHARED = ROOT / 'third_party/blddb/upstream'
TARGET = ROOT / 'core/blddb_edge_catalog.json'
EDGE_FILE = 'public/data/edgeManmade.json'
FILES = (EDGE_FILE, 'public/data/sourceToUrl.json', 'src/utils/codeConverter.ts',
         'src/components/Table/index.tsx', 'LICENSE', 'README.md')


def _revision(value):
    if not re.fullmatch('[0-9a-f]{40}', value):
        raise ValueError('Use an exact reviewed 40-character upstream commit.')


def download(revision):
    _revision(revision)
    for name in FILES:
        req = Request(f'https://raw.githubusercontent.com/nbwzx/blddb/{revision}/{name}',
                      headers={'User-Agent': 'BLD-Letter-Memo-catalog-import'})
        with urlopen(req, timeout=45) as response:
            blob = response.read()
        path = UPSTREAM / name
        # Shared files with identical bytes are already bundled for corners.
        # Keep a private copy if these snapshots ever diverge.
        shared = SHARED / name
        if name != EDGE_FILE and shared.exists() and shared.read_bytes() == blob:
            path.unlink(missing_ok=True)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(blob)


def _equivalent_keys(stickers, letters, following):
    # BLDDB indexes a cycle once. Any of its three starting positions and
    # simultaneous use of the opposite stickers describe the same action.
    for _ in range(2):
        code = ''.join(letters[s] for s in stickers)
        for i in range(3):
            yield code[i:] + code[:i]
        stickers = [following[s] for s in stickers]


def build_catalog(revision=REVISION, snapshot_date=SNAPSHOT_DATE):
    _revision(revision)
    date.fromisoformat(snapshot_date)
    raw = {name: ((UPSTREAM / name) if (UPSTREAM / name).is_file() else SHARED / name).read_bytes()
           for name in FILES}
    edge_data = json.loads(raw[EDGE_FILE])
    source_urls = json.loads(raw['public/data/sourceToUrl.json'])
    letters, following = _maps(raw['src/utils/codeConverter.ts'].decode())
    cases, source_sheets = {}, {}
    groups_count = variants_count = 0
    for key, case in edge_cases().items():
        matches = [code for code in _equivalent_keys(('UF', case.first, case.second), letters, following)
                   if code in edge_data]
        if len(matches) != 1:
            raise ValueError(f'Expected one BLDDB cycle for UF-{key}, found {matches}.')
        groups, seen = [], set()
        # Use every source (no speed filter), keeping upstream order for ties.
        for moves, names, notations in sorted(edge_data[matches[0]], key=lambda g: -len(g[1])):
            if not names or not moves or len(moves) != len(notations):
                raise ValueError(f'Unexpected BLDDB edge group for {key}.')
            variants = []
            for full, comm in zip(moves, notations):
                if full in seen:
                    raise ValueError(f'Duplicate algorithm for {key}: {full}')
                seen.add(full)
                alg = parse_algorithm(full)
                net = normalized_state(alg)
                if identify_case_state(net) != key:
                    raise ValueError(f'Algorithm does not solve UF-{key}: {full}')
                source = _notation(comm)
                if source:
                    structured = parse_algorithm(source)
                    if (execution_signature(structured.moves) != execution_signature(alg.moves)
                            or normalized_state(structured) != net):
                        raise ValueError(f'Mismatched commutator for UF-{key}: {comm}')
                variants.append({'moves': full, 'commutator': comm, 'source': source or full})
            for name in names:
                urls = source_urls.get(name, {})
                source_sheets[name] = urls.get('edge') or urls.get('3bld') or urls.get('bld') or ''
            groups.append({'sources': names, 'variants': variants})
            variants_count += len(variants)
        if not groups:
            raise ValueError(f'Missing BLDDB edge algorithms for {key}.')
        cases[key] = {'upstream_key': matches[0], 'groups': groups}
        groups_count += len(groups)
    if len(cases) != 440:
        raise ValueError(f'Expected 440 ordered UF edge cases, found {len(cases)}.')
    return {'schema': 1, 'metadata': {
        'name': 'BLDDB', 'mode': 'manmade', 'buffer': 'UF',
        'website': 'https://v2.blddb.net', 'repository': 'https://github.com/nbwzx/blddb',
        'revision': revision, 'snapshot_date': snapshot_date, 'license': 'GPL-3.0-or-later',
        'input_sha256': {name: sha256(content).hexdigest() for name, content in raw.items()},
        'cases': len(cases), 'groups': groups_count, 'variants': variants_count,
        'source_sheets': dict(sorted(source_sheets.items())),
    }, 'cases': cases}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--download', action='store_true')
    parser.add_argument('--revision', default=REVISION)
    parser.add_argument('--snapshot-date', default=SNAPSHOT_DATE)
    args = parser.parse_args()
    if args.download:
        download(args.revision)
    result = build_catalog(args.revision, args.snapshot_date)
    text = render_catalog(result)
    if args.check:
        if not TARGET.exists() or TARGET.read_text(encoding='utf-8') != text:
            raise SystemExit('The bundled UF edge catalog is stale. Rebuild and review it.')
    else:
        TARGET.write_text(text, encoding='utf-8')
    meta = result['metadata']
    print(f'Verified {meta["variants"]} variants in {meta["groups"]} popularity groups across {meta["cases"]} UF cases.')


if __name__ == '__main__':
    main()
