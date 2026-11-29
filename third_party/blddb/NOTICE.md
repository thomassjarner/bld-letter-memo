# BLDDB algorithm snapshots

## Corners · UFR

Source: [BLDDB v2](https://v2.blddb.net), **manmade** corner mode.
Repository: <https://github.com/nbwzx/blddb>, v2 branch.
Pinned revision: `f555e56d93b2f6ca503aa32ad0f3bd93a6938ce5`.
Retrieved: **2026-11-09**.

Credit goes to BLDDB's maintainers, Zixing Wang / nbwzx, and the cubers whose
public algorithm sheets are attributed in its database. Source names and
sheet URLs are retained in `core/blddb_corner_catalog.json`; each case in the
app links back to BLDDB. Popularity means the number of source sheets in a
BLDDB group, not measured execution speed or a guarantee of optimality.

Files under `upstream/` are unmodified copies from that exact revision:

- `public/data/cornerManmade.json`: original all-buffer corner data.
- `public/data/sourceToUrl.json`: original source attribution links.
- `src/utils/codeConverter.ts`: sticker/code mappings and equivalent-cycle rules.
- `src/components/Table/index.tsx`: source-count sorting and variant presentation.
- `README.md` and `LICENSE`: upstream description and full GNU GPL v3 license.

These upstream files and the derived catalog retain BLDDB's
**GPL-3.0-or-later** license. See [upstream/LICENSE](upstream/LICENSE).
Full source and the deterministic transformation script are included in this
release. No BLDDB JavaScript is executed by the app or by the importer.

`tools/import_blddb_corners.py` reads the public literal sticker mappings,
finds the equivalent canonical cycle for each UFR case, uses a stable
descending source-count sort, and preserves spellings within each group.
Every move sequence is verified as the exact pure UFR corner cycle. Supplied
commutators must also match the actual execution and full cube effect.

The compiled catalog contains **378 UFR cases**, **2,252 popularity groups**
and **2,423 algorithm spellings**. Its metadata records every input SHA-256.
It is an offline snapshot; the web app does not fetch changes in the background.

Reproduce and validate the catalog from the vendored source:

```bash
python tools/import_blddb_corners.py --check
```

To fetch the same pinned snapshot again and rebuild, use `--download`.
For a reviewed future revision, explicitly supply its full commit SHA and
snapshot date, then run the tests before deploying.

## Edges · UF

The [BLDDB v2 manmade edge table](https://v2.blddb.net/edge?position=UF-UB-UL&mode=manmade)
was retrieved **2026-11-29** from the same repository at
[`c573091a0819cc43f66e6b3f73dd2c673548e609`](https://github.com/nbwzx/blddb/tree/c573091a0819cc43f66e6b3f73dd2c673548e609).
The original all-buffer `public/data/edgeManmade.json` is retained in
`edge-upstream/`. At this revision the source-sheet URLs, sticker mapping,
table code, upstream README and GPL license are byte-for-byte identical to
the copies under `upstream/`; the edge catalog records all six input hashes.
Both the source and derived edge catalog retain the upstream
[GPL-3.0-or-later license](upstream/LICENSE).

`core/blddb_edge_catalog.json` contains **440 ordered UF cases**, **3,036
source groups**, and **3,394 move spellings**. It retains the original
algorithms, any supplied commutators, and attribution to **76 source sheets**.
The edge importer resolves both sticker orientations of each cycle, keeps
descending source-count order with stable ties, and verifies every move
sequence on the full cube. A missing upstream commutator remains missing;
the actual moves are always available.

To reproduce and check the shipped edge catalog offline:

```bash
python tools/import_blddb_edges.py --check
```
