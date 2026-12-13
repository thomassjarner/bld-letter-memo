"""Scramble generation for practice.

The normal session retains its competition-style random-move scrambles,
avoiding same-face / same-axis redundancies. Focused sessions delegate to
constrained state generation and the bundled solver, while preserving the
same Practice API and saved solve format.
"""
from __future__ import annotations

import random


class ScrambleGenerator:
    FACES = ("U", "D", "L", "R", "F", "B")
    AXIS = {"U": "UD", "D": "UD", "L": "LR", "R": "LR", "F": "FB", "B": "FB"}
    SUFFIXES = ("", "'", "2")

    def __init__(self, rng: random.Random | None = None):
        self.rng = rng or random.SystemRandom()
        self._practice_deck = {}

    def generate(self, length: int = 22, add_bld_orientation: bool = True, *, category: str = "all", scheme=None,
                 learned_records=None, allow_cycle_breaks=False, case_filters=None) -> str:
        if learned_records is not None or case_filters is not None:
            from core.learned_scrambles import generate_learned
            return generate_learned(category, self.rng, scheme, learned_records or {},
                                    allow_cycle_breaks=allow_cycle_breaks, case_filters=case_filters, deck=self._practice_deck)
        if category != "all":
            from core.focused_scrambles import generate_focused
            return generate_focused(category, self.rng, scheme)
        moves: list[str] = []
        last_face = None
        last_axis = None
        same_axis_run = 0

        for _ in range(length):
            candidates = []
            for face in self.FACES:
                if face == last_face:
                    continue
                axis = self.AXIS[face]
                # Avoid three consecutive moves on the same axis. Two can occur
                # (e.g. R L2), matching normal-looking competition scrambles.
                if axis == last_axis and same_axis_run >= 2:
                    continue
                candidates.append(face)

            face = self.rng.choice(candidates)
            axis = self.AXIS[face]
            if axis == last_axis:
                same_axis_run += 1
            else:
                last_axis = axis
                same_axis_run = 1
            last_face = face
            moves.append(face + self.rng.choice(self.SUFFIXES))

        if add_bld_orientation:
            # BLD scrambles commonly end with wide turns that randomize the
            # physical orientation. Keep these separate at the end so the
            # existing memo-orientation logic can handle them naturally.
            orientation_endings = (
                (), ("Rw",), ("Rw'",), ("Rw2",),
                ("Uw",), ("Uw'",), ("Uw2",),
                ("Fw",), ("Fw'",), ("Fw2",),
                ("Rw", "Uw"), ("Rw'", "Uw"), ("Rw", "Uw'"),
                ("Fw", "Uw"), ("Fw'", "Uw'"),
            )
            moves.extend(self.rng.choice(orientation_endings))

        return " ".join(moves)
