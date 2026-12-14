"""
AppState: the single place the UI talks to for reading/mutating data.
Every mutating method saves via the repository immediately afterward, so
the app is always autosaved. Pages register on_change callbacks so they
can refresh when something they don't own changes.
"""
from core.messages import message, compose

from typing import Callable, List, Optional

from data.color_themes import LIGHT_THEMES
from core.cube_definitions import CATEGORY_PIECES
from data.models import AppData, CaseAlgorithm, CornerCaseRecord, CategoryScheme, LetterScheme, PlaygroundAlgorithm
from data.timer_sessions import TimerSession, default_session, category, MODES
from data.repository import AppDataRepository

BUFFER_MARKER = message('BUFFER')


class AppState:
    def __init__(self, repository: AppDataRepository):
        self.language = "en"  # Device preference; never part of the synced workspace.
        self._repo = repository
        self.trainer_preferences = getattr(repository, 'trainer_preferences', {})
        self.data: AppData = self._repo.load()
        self._listeners: List[Callable[[], None]] = []
        self._save_status_listeners: List[Callable[[str], None]] = []
        if getattr(repository, 'asynchronous_saves', False):
            repository.on_save_status(self._set_save_status)

    # ---- change notification -------------------------------------------------

    def remember_training(self, kind, **values):
        self.trainer_preferences.setdefault(kind, {}).update(values)
        if hasattr(self._repo, 'save_trainer_preferences'):
            self._repo.save_trainer_preferences()

    def on_change(self, callback: Callable[[], None]) -> None:
        self._listeners.append(callback)

    def _notify(self) -> None:
        for cb in self._listeners:
            cb()

    def on_save_status(self, callback: Callable[[str], None]) -> None:
        self._save_status_listeners.append(callback)

    def _set_save_status(self, status: str) -> None:
        for cb in self._save_status_listeners:
            cb(status)

    def _save(self, notify: bool = True) -> None:
        self._set_save_status(message('Saving…'))
        self._repo.save(self.data)
        if not getattr(self._repo, 'asynchronous_saves', False):
            self._set_save_status(message('Saved'))
        if notify:
            self._notify()

    def replace_data(self, data: AppData) -> None:
        """Replace all app data, used by Settings -> Import Backup."""
        self.data = data
        self._save()

    # ---- scheme CRUD -----------------------------------------------------

    @property
    def scheme_names(self) -> List[str]:
        return sorted(self.data.schemes.keys())

    @property
    def active_scheme(self) -> Optional[LetterScheme]:
        if self.data.active_scheme and self.data.active_scheme in self.data.schemes:
            return self.data.schemes[self.data.active_scheme]
        return None

    def create_scheme(self, name: str) -> LetterScheme:
        name = self._unique_name(name)
        scheme = LetterScheme(name=name)
        self.data.schemes[name] = scheme
        if self.data.active_scheme is None:
            self.data.active_scheme = name
        self._save()
        return scheme

    def rename_scheme(self, old_name: str, new_name: str) -> None:
        if old_name not in self.data.schemes or old_name == new_name:
            return
        new_name = self._unique_name(new_name)
        scheme = self.data.schemes.pop(old_name)
        scheme.name = new_name
        self.data.schemes[new_name] = scheme
        if self.data.active_scheme == old_name:
            self.data.active_scheme = new_name
        self._save()

    def duplicate_scheme(self, name: str) -> Optional[LetterScheme]:
        if name not in self.data.schemes:
            return None
        new_name = self._unique_name(f"{name} copy")
        new_scheme = self.data.schemes[name].duplicate(new_name)
        self.data.schemes[new_name] = new_scheme
        self._save()
        return new_scheme

    def delete_scheme(self, name: str) -> None:
        if name not in self.data.schemes:
            return
        del self.data.schemes[name]
        if self.data.active_scheme == name:
            remaining = self.scheme_names
            self.data.active_scheme = remaining[0] if remaining else None
        self._save()

    def switch_scheme(self, name: str) -> bool:
        if name == self.data.active_scheme or name not in self.data.schemes:
            return False
        self.data.active_scheme = name
        self._save()
        return True

    def _unique_name(self, base: str) -> str:
        if base not in self.data.schemes:
            return base
        i = 2
        while f"{base} ({i})" in self.data.schemes:
            i += 1
        return compose('{0} ({1})', base, i)

    # ---- editing a scheme's stickers/buffer -------------------------------

    def _category_scheme(self, scheme: LetterScheme, category: str) -> CategoryScheme:
        return scheme.corners if category == "corners" else scheme.edges

    def set_buffer(self, scheme: LetterScheme, category: str, buffer_sticker: str) -> None:
        cat = self._category_scheme(scheme, category)
        pieces = CATEGORY_PIECES[category]

        if cat.buffer_piece and cat.buffer_piece in pieces:
            for sticker in pieces[cat.buffer_piece]:
                if cat.stickers.get(sticker) == BUFFER_MARKER:
                    del cat.stickers[sticker]

        piece_name = next((p for p, stickers in pieces.items() if buffer_sticker in stickers), None)
        if piece_name is None:
            return
        cat.buffer_piece = piece_name
        cat.buffer_sticker = buffer_sticker
        for sticker in pieces[piece_name]:
            cat.stickers[sticker] = BUFFER_MARKER
        self._save()

    def set_sticker_letter(self, scheme: LetterScheme, category: str, sticker: str, letter: str) -> None:
        cat = self._category_scheme(scheme, category)
        letter = letter.strip().upper()
        if not letter:
            cat.stickers.pop(sticker, None)
        else:
            cat.stickers[sticker] = letter[0]
        self._save()


    # ---- BLD scheme settings -----------------------------------------------

    def set_memo_orientation(self, scheme: LetterScheme, up: str, front: str) -> bool:
        """Set the scheme's memo orientation. Returns False for an invalid pair."""
        colors = {"W", "Y", "G", "B", "R", "O"}
        opposite = {"W": "Y", "Y": "W", "G": "B", "B": "G", "R": "O", "O": "R"}
        if up not in colors or front not in colors or front in {up, opposite[up]}:
            return False
        scheme.memo_up = up
        scheme.memo_front = front
        self._save()
        return True

    def set_scramble_from_own_orientation(self, scheme: LetterScheme, enabled: bool) -> None:
        scheme.scramble_from_own_orientation = bool(enabled)
        self._save()

    def set_order(self, scheme: LetterScheme, kind: str, value: str) -> bool:
        """Save CE/EC, or blank to use the standard placeholder/default."""
        value = (value or "").strip().upper()
        if value not in {"", "CE", "EC"}:
            return False
        if kind == "memo":
            scheme.memo_order = value
        else:
            scheme.execution_order = value
        self._save()
        return True

    def set_show_cycle_colors(self, scheme: LetterScheme, enabled: bool) -> None:
        scheme.show_cycle_colors = bool(enabled)
        self._save()

    def set_highlight_orientation_targets(self, scheme: LetterScheme, enabled: bool) -> None:
        scheme.highlight_orientation_targets = bool(enabled)
        self._save()

    def set_three_style_enabled(self, scheme: LetterScheme, enabled: bool) -> None:
        scheme.three_style_enabled = bool(enabled)
        self._save()

    def set_edge_parity_partner(self, scheme: LetterScheme, piece: str) -> bool:
        pieces = CATEGORY_PIECES["edges"]
        buffer_piece = scheme.edges.buffer_piece
        if piece not in pieces or piece == buffer_piece:
            return False
        scheme.edge_parity_partner = piece
        self._save()
        return True

    def set_orientation_memo_mode(self, scheme: LetterScheme, category: str, mode: str) -> None:
        if mode not in {"visual", "trace"}:
            return
        cat = self._category_scheme(scheme, category)
        cat.orientation_memo = mode
        cat.tracing_mode = "custom"
        self._save()

    def set_cycle_break_sticker(self, scheme: LetterScheme, category: str, piece: str, sticker: str) -> None:
        cat = self._category_scheme(scheme, category)
        pieces = CATEGORY_PIECES[category]
        if piece not in pieces or sticker not in pieces[piece]:
            return
        cat.cycle_break_stickers[piece] = sticker
        cat.tracing_mode = "custom"
        self._save()

    def set_cycle_break_priority(self, scheme: LetterScheme, category: str, priority: list[str]) -> None:
        cat = self._category_scheme(scheme, category)
        pieces = CATEGORY_PIECES[category]
        seen = set()
        clean = []
        for piece in priority:
            if piece in pieces and piece not in seen:
                clean.append(piece)
                seen.add(piece)
        cat.cycle_break_priority = clean
        cat.tracing_mode = "custom"
        self._save()

    def reset_tracing_preferences(self, scheme: LetterScheme, category: str) -> None:
        cat = self._category_scheme(scheme, category)
        cat.tracing_mode = "standard"
        cat.cycle_break_stickers.clear()
        cat.cycle_break_priority.clear()
        cat.orientation_memo = "visual"
        self._save()


    # ---- general settings -------------------------------------------------

    def set_dark_mode(self, enabled: bool) -> None:
        self.data.dark_mode = bool(enabled)
        self._save(notify=False)

    def set_light_theme(self, theme: str) -> bool:
        if not isinstance(theme, str) or theme not in LIGHT_THEMES:
            return False
        if theme != self.data.light_theme:
            self.data.light_theme = theme
            self._save(notify=False)
        return True

    def set_navigation_style(self, style: str) -> None:
        if style not in {"top_tabs", "compact_sidebar", "popout"}:
            return
        self.data.navigation_style = style
        self._save(notify=False)

    def set_letter_scheme_editor(self, editor: str) -> None:
        if editor not in {"cards", "cube"}:
            return
        self.data.letter_scheme_editor = editor
        self._save(notify=False)

    def set_simultaneous_moves(self, enabled: bool) -> None:
        self.data.simultaneous_moves = bool(enabled)
        self._save(notify=False)

    def set_practice_cycle_breaks(self, enabled: bool) -> None:
        self.data.practice_allow_cycle_breaks = bool(enabled)
        self._save(notify=False)

    def set_progressive_memo_constraint(self, name: str, enabled: bool) -> None:
        fields = {"allow_navigation": "progressive_memo_allow_navigation",
                  "show_overview": "progressive_memo_show_overview"}
        if name not in fields:
            return
        setattr(self.data, fields[name], bool(enabled))
        self._save(notify=False)

    # ---- global words ------------------------------------------------------

    def set_word(self, pair: str, word: str) -> None:
        pair = (pair or "").strip().upper()
        word = word.strip()
        old_word = self.data.global_words.get(pair, "")
        if old_word != word and pair in self.data.pair_ratings:
            self.data.pair_ratings.pop(pair, None)
            self.data.pair_rating_versions.pop(pair, None)
        if word:
            self.data.global_words[pair] = word
        else:
            self.data.global_words.pop(pair, None)
        self._save(notify=False)

    def get_word(self, pair: str) -> str:
        return self.data.global_words.get(pair, "")


    def set_pair_alias(self, pair: str, alias: str) -> None:
        pair = (pair or "").strip().upper()
        alias = (alias or "").strip().upper()
        if not pair:
            return
        if alias and alias != pair:
            self.data.pair_aliases[pair] = alias
        else:
            self.data.pair_aliases.pop(pair, None)
        self._save(notify=False)

    def get_pair_display(self, pair: str) -> str:
        return self.data.pair_aliases.get(pair, pair)

    # ---- letter-pair rating settings --------------------------------------

    @staticmethod
    def _default_rating_palette(levels: int):
        if levels == 4:
            return ["#D32F2F", "#E66F1E", "#A8A72C", "#2E7D32"], [1.0, 2.33, 3.67, 5.0]
        if levels == 5:
            return ["#D32F2F", "#E66F1E", "#F9A825", "#91A52B", "#2E7D32"], [1.0, 2.0, 3.0, 4.0, 5.0]
        return ["#D32F2F", "#F9A825", "#2E7D32"], [1.0, 3.0, 5.0]

    def set_letter_pair_rating_mode(self, mode: str) -> None:
        if mode not in {"numeric", "colors", "qualitative"}:
            return
        self.data.letter_pair_rating_mode = mode
        self._save()

    def set_rating_color_levels(self, levels: int) -> None:
        if levels not in {3, 4, 5}:
            return
        if levels == self.data.rating_color_levels:
            return
        colors, grades = self._default_rating_palette(levels)
        self.data.rating_color_levels = levels
        self.data.rating_color_hexes = colors
        self.data.rating_color_grades = grades
        self.data.rating_scale_version += 1
        self._save()

    def set_rating_color(self, index: int, color_hex: str) -> bool:
        value = (color_hex or "").strip().upper()
        if not value.startswith("#"):
            value = "#" + value
        if len(value) != 7 or any(c not in "0123456789ABCDEF#" for c in value):
            return False
        if 0 <= index < len(self.data.rating_color_hexes):
            self.data.rating_color_hexes[index] = value
            self._save(notify=False)
            return True
        return False

    def set_rating_color_grade(self, index: int, grade) -> bool:
        try:
            value = float(grade)
        except (TypeError, ValueError):
            return False
        if not 1.0 <= value <= 5.0:
            return False
        if 0 <= index < len(self.data.rating_color_grades):
            if float(self.data.rating_color_grades[index]) != value:
                self.data.rating_color_grades[index] = value
                self.data.rating_scale_version += 1
                self._save(notify=False)
            return True
        return False

    def set_pair_rating(self, pair: str, rating) -> None:
        pair = (pair or "").strip().upper()
        if not pair:
            return
        if rating in {None, "", "none", "__none__"}:
            self.data.pair_ratings.pop(pair, None)
            self.data.pair_rating_versions.pop(pair, None)
            self._save(notify=False)
            return
        try:
            value = float(rating)
        except (TypeError, ValueError):
            return
        value = max(1.0, min(5.0, value))
        self.data.pair_ratings[pair] = value
        self.data.pair_rating_versions[pair] = int(self.data.rating_scale_version)
        self._save(notify=False)

    def get_pair_rating(self, pair: str):
        return self.data.pair_ratings.get(pair)

    def pair_rating_needs_update(self, pair: str) -> bool:
        if pair not in self.data.pair_ratings:
            return False
        return int(self.data.pair_rating_versions.get(pair, self.data.rating_scale_version)) != int(self.data.rating_scale_version)

    @property
    def has_outdated_pair_ratings(self) -> bool:
        return any(self.pair_rating_needs_update(pair) for pair in self.data.pair_ratings)

    # ---- 3-style case library ----------------------------------------

    def save_case_algorithm(self, key, name, source, algorithm_id=None):
        from uuid import uuid4
        from core.algorithms import parse_algorithm, storage_fields
        source, final_moves = storage_fields(source)
        from core import three_style
        kind = three_style.family_name(key)
        family = three_style.family(kind)
        if key not in three_style.cases(kind) or family.identify_case(parse_algorithm(source)) != key:
            raise ValueError(message('Check the target order and the {0} buffer.', family.BUFFER))
        current = self.data.corner_case_library.get(key)
        existing = next((a for a in current.algorithms if a.id == algorithm_id), None) if current else None
        if algorithm_id and existing is None:
            raise ValueError(message('The algorithm no longer exists. Save it as a new alternative.'))
        record = self.data.corner_case_library.setdefault(key, CornerCaseRecord())
        if existing:
            if (existing.alg, existing.final_moves) != (source.strip(), final_moves): record.executions.pop(existing.id, None)
            existing.name, existing.alg = name.strip() or message('Personal alg'), source.strip()
            existing.final_moves = final_moves
            algorithm = existing
        else:
            algorithm = CaseAlgorithm(str(uuid4()), name.strip() or message('Personal alg'), source.strip(), final_moves)
            record.algorithms.append(algorithm)
        record.preferred_algorithm = algorithm.id
        self._save(notify=False)
        return algorithm.id

    def set_execution_directions(self, key, variant_id, source, moves):
        from core.algorithms import simplified_algorithm, unsigned_half
        from core.corner_algorithms import builtin_algorithms
        if isinstance(source, str) and variant_id.startswith('builtin:blddb:'):
            candidate = next((v for v in builtin_algorithms(key) if v.id == variant_id and v.alg == source), None)
            if candidate is None: return False
            source = candidate.execution
        base = simplified_algorithm(source).moves
        moves = tuple(moves)
        if tuple(map(unsigned_half, moves)) != tuple(map(unsigned_half, base)): return False
        record = self.data.corner_case_library.get(key)
        value = ' '.join(moves) if moves != base else ''
        if (record.executions.get(variant_id, '') if record else '') != value:
            if value:
                record = self.data.corner_case_library.setdefault(key, CornerCaseRecord())
                record.executions[variant_id] = value
            else:
                record.executions.pop(variant_id, None)
            self._save(notify=False)
        return True

    def update_corner_case(self, key, *, status=None, notes=None, favorite=None, preferred=None):
        from core import three_style
        kind = three_style.family_name(key)
        if key not in three_style.cases(kind):
            raise ValueError(message('Unknown 3-style case.'))
        if status is not None and status not in (message('new'), message('learning'), message('learned')):
            raise ValueError(message('Choose New, Learning or Learned.'))
        current = self.data.corner_case_library.get(key)
        if preferred:
            from core.algorithms import parse_algorithm
            from core.corner_algorithms import builtin_algorithms
            algorithm = next((a for a in current.algorithms if a.id == preferred), None) if current else None
            if algorithm is None:
                algorithm = next((a for a in builtin_algorithms(key) if a.id == preferred), None)
            if algorithm is None:
                raise ValueError(message('Choose an existing algorithm.'))
            if three_style.family(kind).identify_case(parse_algorithm(algorithm.alg)) != key:
                raise ValueError(message('This algorithm solves another case. Correct it before making it preferred.'))
        record = self.data.corner_case_library.setdefault(key, CornerCaseRecord())
        for name, value in (('status', status), ('notes', notes), ('favorite', favorite), ('preferred_algorithm', preferred)):
            if value is not None:
                setattr(record, name, value)
        self._save(notify=False)

    def delete_case_algorithm(self, key, algorithm_id):
        record = self.data.corner_case_library.get(key)
        if record is None or not any(a.id == algorithm_id for a in record.algorithms):
            return
        record.executions.pop(algorithm_id, None)
        record.algorithms = [a for a in record.algorithms if a.id != algorithm_id]
        if record.preferred_algorithm == algorithm_id:
            record.preferred_algorithm = ''
        self._save(notify=False)

    # ---- standalone playground algorithms -------------------------------

    def save_playground_algorithm(self, name, source, notes='', algorithm_id=None):
        from uuid import uuid4
        from core.algorithms import parse_algorithm, storage_fields
        source, final_moves = storage_fields(source)
        parse_algorithm(source)
        existing = next((a for a in self.data.playground_algorithms if a.id == algorithm_id), None)
        if algorithm_id and existing is None:
            raise ValueError(message('The saved algorithm no longer exists. Save it as a new algorithm.'))
        if existing is None:
            existing = PlaygroundAlgorithm(str(uuid4()), name.strip() or message('Untitled alg'), source.strip(), notes)
            self.data.playground_algorithms.append(existing)
        else:
            existing.name, existing.alg, existing.notes = name.strip() or message('Untitled alg'), source.strip(), notes
        existing.final_moves = final_moves
        self._save(notify=False)
        return existing.id

    def delete_playground_algorithm(self, algorithm_id):
        if not any(a.id == algorithm_id for a in self.data.playground_algorithms): return
        self.data.playground_algorithms = [a for a in self.data.playground_algorithms if a.id != algorithm_id]
        self._save(notify=False)

    # ---- progressive memo ------------------------------------------------

    def add_progressive_memo_attempt(self, attempt) -> None:
        # Keep activity history separate from the Blind Timer's solve sessions.
        if any(saved.id == attempt.id for saved in self.data.progressive_memo_history):
            return
        self.data.progressive_memo_history.append(attempt)
        self._save(notify=False)

    def delete_progressive_memo_attempt(self, saved) -> bool:
        history = self.data.progressive_memo_history
        attempt_id = saved if isinstance(saved, str) else saved.id
        for index, attempt in enumerate(history):
            if attempt is saved or (attempt_id and attempt.id == attempt_id):
                if not attempt.id:
                    from data.cloud_merge import memo_attempt_ids
                    for row, key in zip(history, memo_attempt_ids(item.to_dict() for item in history)):
                        row.id = key
                del history[index]
                note = getattr(self._repo, 'note_deleted_memo_attempt', None)
                if note:
                    note(attempt.id)
                self._save(notify=False)
                return True
        return False

    # ---- practice timer ---------------------------------------------------

    @property
    def practice_session_names(self) -> List[str]:
        self.data.ensure_default_sessions()
        return list(self.data.practice_sessions)

    def timer_config(self, key=None):
        key = key or self.data.active_practice_session
        return self.data.timer_settings.get(key) or default_session(key)

    @property
    def practice_session_labels(self) -> dict[str, str]:
        return {key: self.timer_config(key).label for key in self.practice_session_names}

    def practice_session_category(self, name: str) -> str:
        return category(self.timer_config(name).mode)

    def configure_timer(self, label, mode, *, create=False):
        from uuid import uuid4
        from dataclasses import replace
        key = None if create else self.data.active_practice_session
        from ui.language import present
        label = label.strip()
        if not label or len(label) > 40:
            raise ValueError(message('Enter a session name (1–40 characters).'))
        if any(other != key and label.casefold() in (name.casefold(), present(name).casefold())
               for other, name in self.practice_session_labels.items()):
            raise ValueError(message('A session with this name already exists.'))
        if mode not in MODES:
            raise ValueError(message('Choose a scramble type.'))
        if create:
            key = str(uuid4())
            self.data.practice_sessions[key] = []
            config = TimerSession(label, mode)
        else:
            current = self.timer_config(key)
            config = replace(current, label=current.label if current.label == label else label, mode=mode,
                             filtered=current.filtered and mode == current.mode)
        self.data.timer_settings[key] = config
        self.switch_practice_session(key)
        return key

    def save_timer_filters(self, enabled, filters):
        from dataclasses import replace
        key = self.data.active_practice_session
        self.data.timer_settings[key] = replace(self.timer_config(), filtered=enabled, filters=filters)
        self._save(notify=False)

    def switch_practice_session(self, name: str) -> None:
        self.data.ensure_default_sessions()
        if name not in self.data.practice_sessions:
            return
        self.data.active_practice_session = name
        self._save(notify=False)

    def add_practice_solve(self, centiseconds: int, scramble: str, dnf: bool = False, plus2: bool = False) -> int:
        from data.models import PracticeSolve
        from time import time_ns
        from uuid import uuid4
        solve = PracticeSolve(
            focus='edges' if self.timer_config().mode == 'edges' else 'corners',
            id=str(uuid4()), recorded_at=time_ns() // 1_000_000,
            centiseconds=max(0, int(centiseconds)),
            scramble=scramble,
            dnf=bool(dnf),
            plus2=bool(plus2) and not bool(dnf),
        )
        self.data.practice_solves.append(solve)
        self._save(notify=False)
        return len(self.data.practice_solves) - 1

    def set_practice_solve_result(self, index: int, dnf: bool = False, plus2: bool = False) -> None:
        if 0 <= index < len(self.data.practice_solves):
            solve = self.data.practice_solves[index]
            solve.dnf = bool(dnf)
            solve.plus2 = bool(plus2) and not solve.dnf
            self._save(notify=False)

    def set_practice_solve_dnf(self, index: int, dnf: bool) -> None:
        # Kept for backwards compatibility with older UI code.
        self.set_practice_solve_result(index, dnf=dnf, plus2=False)

    def delete_practice_solve(self, index: int) -> None:
        if 0 <= index < len(self.data.practice_solves):
            del self.data.practice_solves[index]
            self._save(notify=False)

    def reset_practice_session(self) -> None:
        self.data.practice_solves.clear()
        self._save(notify=False)
