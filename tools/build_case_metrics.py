"""Rebuild the compact search index after importing a BLDDB catalog."""
from dataclasses import astuple
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from core.case_metrics import measure_catalog_case
from core.three_style import cases


if __name__ == '__main__':
    rows = {key: astuple(measure_catalog_case(key)) for kind in ('corners','edges') for key in cases(kind)}
    (ROOT / 'core/case_metrics.json').write_text(json.dumps(rows, separators=(',', ':')) + '\n', encoding='utf-8')
