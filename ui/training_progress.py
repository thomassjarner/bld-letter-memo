"""Read-only progress for the dictionary, Home and the 3-style library."""
from dataclasses import dataclass
from functools import lru_cache

import flet as ft

from core import three_style


@dataclass(frozen=True)
class Progress:
    done: int
    total: int
    learning: int = 0
    favorites: int = 0

    @property
    def fraction(self):
        return self.done / self.total if self.total else 0


def word_progress(words, pairs):
    return Progress(sum(bool(words.get(pair, '').strip()) for pair in pairs), len(pairs))


@lru_cache(maxsize=2)
def _case_keys(kind):
    # Don't generate starter algorithms or read the catalog just to count cases.
    family = three_style.family(kind)
    return tuple(family.case_id(a, b) for a in family.TARGETS for b in family.TARGETS
                 if family.valid_targets(a, b))


def case_progress(records, kind):
    rows = [records[key] for key in _case_keys(kind) if key in records]
    return Progress(sum(r.status == 'learned' for r in rows), len(_case_keys(kind)),
                    sum(r.status == 'learning' for r in rows), sum(r.favorite for r in rows))


def study_case(records, kind):
    keys = _case_keys(kind)
    for key in keys:
        if key in records and records[key].status == 'learning':
            return key
    return next((key for key in keys if key not in records or records[key].status == 'new'), keys[0])


def meter(progress):
    """Accent shows completed work, with a second segment for cases being learned."""
    segments = [(progress.done, ft.Colors.PRIMARY),
                (progress.learning, ft.Colors.TERTIARY),
                (progress.total - progress.done - progress.learning, ft.Colors.OUTLINE_VARIANT)]
    return ft.Container(ft.Row([ft.Container(expand=n, bgcolor=color) for n, color in segments if n],
                               vertical_alignment=ft.CrossAxisAlignment.STRETCH, spacing=0),
                        height=6, border_radius=3, clip_behavior=ft.ClipBehavior.ANTI_ALIAS)
