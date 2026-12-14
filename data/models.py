"""Persistent data model for BLD Letter Memo."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from data.timer_sessions import TimerSession
from data.color_themes import DEFAULT_LIGHT_THEME, normalize_light_theme

CURRENT_VERSION = 18


@dataclass
class CategoryScheme:
    # Physical buffer piece (canonical piece name, e.g. UBL / DF).
    buffer_piece: Optional[str] = None
    # Exact sticker used as the tracing buffer (e.g. LUB / DF).
    buffer_sticker: Optional[str] = None
    stickers: Dict[str, str] = field(default_factory=dict)
    # Reserved for the BLD tracer. Empty means the Standard preset is used.
    tracing_mode: str = "standard"
    cycle_break_stickers: Dict[str, str] = field(default_factory=dict)
    cycle_break_priority: List[str] = field(default_factory=list)
    orientation_memo: str = "visual"

    def to_dict(self) -> dict:
        return {
            "buffer_piece": self.buffer_piece,
            "buffer_sticker": self.buffer_sticker,
            "stickers": dict(self.stickers),
            "tracing_mode": self.tracing_mode,
            "cycle_break_stickers": dict(self.cycle_break_stickers),
            "cycle_break_priority": list(self.cycle_break_priority),
            "orientation_memo": self.orientation_memo,
        }

    @staticmethod
    def from_dict(d: dict) -> "CategoryScheme":
        return CategoryScheme(
            buffer_piece=d.get("buffer_piece"),
            buffer_sticker=d.get("buffer_sticker") or d.get("buffer_piece"),
            stickers=dict(d.get("stickers", {})),
            tracing_mode=d.get("tracing_mode", "standard"),
            cycle_break_stickers=dict(d.get("cycle_break_stickers", {})),
            cycle_break_priority=list(d.get("cycle_break_priority", [])),
            orientation_memo=d.get("orientation_memo", "visual"),
        )


@dataclass
class LetterScheme:
    name: str
    corners: CategoryScheme = field(default_factory=CategoryScheme)
    edges: CategoryScheme = field(default_factory=CategoryScheme)
    # Scheme-level memo orientation. Standard default: white U / green F.
    memo_up: str = "W"
    memo_front: str = "G"
    # Blank means the standard defaults shown as placeholders in the UI.
    # Standard: memo corners->edges (CE), execute edges->corners (EC).
    memo_order: str = ""
    execution_order: str = ""
    # Scheme-specific memo display preferences.
    show_cycle_colors: bool = False
    highlight_orientation_targets: bool = False
    # Optional 3-style parity handling. When enabled and the corner trace is
    # odd, the edge buffer piece and this partner are memo-swapped before
    # tracing edges. UR is the standard suggested partner.
    three_style_enabled: bool = False
    edge_parity_partner: str = "UR"
    # If enabled, scramble notation is applied from the scheme's own U/F orientation
    # instead of the fixed White-up / Green-front frame.
    scramble_from_own_orientation: bool = False

    def to_dict(self) -> dict:
        return {
            "corners": self.corners.to_dict(),
            "edges": self.edges.to_dict(),
            "memo_up": self.memo_up,
            "memo_front": self.memo_front,
            "memo_order": self.memo_order,
            "execution_order": self.execution_order,
            "show_cycle_colors": bool(self.show_cycle_colors),
            "highlight_orientation_targets": bool(self.highlight_orientation_targets),
            "three_style_enabled": bool(self.three_style_enabled),
            "edge_parity_partner": self.edge_parity_partner or "UR",
            "scramble_from_own_orientation": bool(self.scramble_from_own_orientation),
        }

    @staticmethod
    def from_dict(name: str, d: dict) -> "LetterScheme":
        return LetterScheme(
            name=name,
            corners=CategoryScheme.from_dict(d.get("corners", {})),
            edges=CategoryScheme.from_dict(d.get("edges", {})),
            memo_up=d.get("memo_up", "W"),
            memo_front=d.get("memo_front", "G"),
            memo_order=d.get("memo_order", ""),
            execution_order=d.get("execution_order", ""),
            show_cycle_colors=bool(d.get("show_cycle_colors", False)),
            highlight_orientation_targets=bool(d.get("highlight_orientation_targets", False)),
            three_style_enabled=bool(d.get("three_style_enabled", False)),
            edge_parity_partner=str(d.get("edge_parity_partner", "UR") or "UR"),
            scramble_from_own_orientation=bool(d.get("scramble_from_own_orientation", False)),
        )

    def duplicate(self, new_name: str) -> "LetterScheme":
        copy = LetterScheme.from_dict(new_name, self.to_dict())
        copy.name = new_name
        return copy


@dataclass
class PracticeSolve:
    # Stored as centiseconds on purpose: the UI and statistics use two decimals.
    centiseconds: int
    scramble: str
    dnf: bool = False
    plus2: bool = False
    id: str = ""
    recorded_at: int = 0  # UTC epoch milliseconds; unknown for legacy solves.
    focus: str = ""  # Analysis tab at solve time, independent of later mode changes.

    def to_dict(self) -> dict:
        return {
            **({"id": self.id} if self.id else {}),
            **({"focus": self.focus} if self.focus else {}),
            **({"recorded_at": self.recorded_at} if self.recorded_at else {}),
            "centiseconds": int(self.centiseconds),
            "scramble": self.scramble,
            "dnf": bool(self.dnf),
            "plus2": bool(self.plus2),
        }

    @staticmethod
    def from_dict(d: dict) -> "PracticeSolve":
        return PracticeSolve(
            centiseconds=max(0, int(d.get("centiseconds", 0))),
            scramble=str(d.get("scramble", "")),
            dnf=bool(d.get("dnf", False)),
            plus2=bool(d.get("plus2", False)),
            id=d.get("id") if isinstance(d.get("id"), str) else "",
            focus=d.get("focus") if d.get("focus") in ("corners", "edges") else "",
            recorded_at=d.get("recorded_at") if type(d.get("recorded_at")) is int and d["recorded_at"] > 0 else 0,
        )


@dataclass
class ProgressiveRecall:
    category: str
    kind: str
    expected: str
    entered: str

    def to_dict(self) -> dict:
        return {"category": self.category, "kind": self.kind,
                "expected": self.expected, "entered": self.entered}

    @staticmethod
    def from_dict(d: dict) -> "ProgressiveRecall":
        return ProgressiveRecall(str(d.get("category", "")), str(d.get("kind", "pair")),
                                 str(d.get("expected", "")), str(d.get("entered", "")))


@dataclass
class ProgressiveMemoAttempt:
    id: str
    created_at: str
    scramble: str
    scheme_name: str
    scheme_snapshot: dict
    memo_order: str
    execution_order: str
    memo_centiseconds: int
    recall_centiseconds: int
    correct_letters: int
    scored_letters: int
    recall: List[ProgressiveRecall] = field(default_factory=list)
    allow_memo_navigation: bool = False
    show_category_overview: bool = True

    @property
    def centiseconds(self) -> int:
        return self.memo_centiseconds + self.recall_centiseconds

    @property
    def accuracy(self) -> float:
        return 100 * self.correct_letters / self.scored_letters if self.scored_letters else 0.0

    def to_dict(self) -> dict:
        return {"id": self.id, "created_at": self.created_at, "scramble": self.scramble,
                "scheme_name": self.scheme_name, "scheme_snapshot": self.scheme_snapshot,
                "memo_order": self.memo_order, "execution_order": self.execution_order,
                "centiseconds": self.centiseconds, "memo_centiseconds": self.memo_centiseconds,
                "recall_centiseconds": self.recall_centiseconds, "accuracy": self.accuracy,
                "correct_letters": self.correct_letters, "scored_letters": self.scored_letters,
                "recall": [item.to_dict() for item in self.recall],
                "allow_memo_navigation": bool(self.allow_memo_navigation),
                "show_category_overview": bool(self.show_category_overview)}

    @staticmethod
    def from_dict(d: dict) -> "ProgressiveMemoAttempt":
        def number(key):
            try:
                return max(0, int(d.get(key, 0)))
            except (TypeError, ValueError, OverflowError):
                return 0
        scored = number("scored_letters")
        raw_recall = d.get("recall", [])
        snapshot = d.get("scheme_snapshot", {})
        return ProgressiveMemoAttempt(
            id=str(d.get("id", "")), created_at=str(d.get("created_at", "")),
            scramble=str(d.get("scramble", "")), scheme_name=str(d.get("scheme_name", "")),
            scheme_snapshot=dict(snapshot) if isinstance(snapshot, dict) else {},
            memo_order=str(d.get("memo_order", "CE")), execution_order=str(d.get("execution_order", "EC")),
            memo_centiseconds=number("memo_centiseconds"), recall_centiseconds=number("recall_centiseconds"),
            correct_letters=min(scored, number("correct_letters")), scored_letters=scored,
            recall=[ProgressiveRecall.from_dict(item) for item in raw_recall if isinstance(item, dict)] if isinstance(raw_recall, list) else [],
            allow_memo_navigation=d.get("allow_memo_navigation", False) is True,
            show_category_overview=d.get("show_category_overview", True) is not False,
        )


@dataclass
class CaseAlgorithm:
    id: str
    name: str
    alg: str
    final_moves: str = ""

    def to_dict(self):
        return {"id": self.id, "name": self.name, "alg": self.alg,
                **({"final_moves": self.final_moves} if self.final_moves else {})}

    @staticmethod
    def from_dict(d):
        return CaseAlgorithm(str(d.get("id", "")), str(d.get("name", "Personal alg")), str(d.get("alg", "")),
                             d.get("final_moves") if isinstance(d.get("final_moves"),str) else "")


@dataclass
class PlaygroundAlgorithm:
    id: str
    name: str
    alg: str
    notes: str = ""
    final_moves: str = ""

    def to_dict(self):
        return {"id": self.id, "name": self.name, "alg": self.alg, "notes": self.notes,
                **({"final_moves": self.final_moves} if self.final_moves else {})}

    @staticmethod
    def load_many(raw):
        result, seen = [], set()
        for index, item in enumerate(raw if isinstance(raw, list) else []):
            if not isinstance(item, dict): continue
            identifier = str(item.get('id', ''))
            if not identifier or identifier in seen:
                identifier = f'playground-imported-{index}'
                while identifier in seen: identifier += '-'
            seen.add(identifier)
            result.append(PlaygroundAlgorithm(identifier, str(item.get('name', 'Untitled alg')),
                str(item.get('alg', '')), str(item.get('notes', '')),
                item.get('final_moves') if isinstance(item.get('final_moves'),str) else ''))
        return result


@dataclass
class CornerCaseRecord:
    algorithms: List[CaseAlgorithm] = field(default_factory=list)
    preferred_algorithm: str = ""
    status: str = "new"
    notes: str = ""
    favorite: bool = False

    executions: Dict[str, str] = field(default_factory=dict)  # optional half-turn directions by variant ID

    def to_dict(self):
        return {**({"executions": dict(self.executions)} if self.executions else {}), "algorithms": [a.to_dict() for a in self.algorithms],
                "preferred_algorithm": self.preferred_algorithm, "status": self.status,
                "notes": self.notes, "favorite": self.favorite}

    @staticmethod
    def from_dict(d):
        raw = d.get("algorithms", [])
        algorithms, seen = [], set()
        for i, item in enumerate(raw if isinstance(raw, list) else []):
            if not isinstance(item, dict):
                continue
            algorithm = CaseAlgorithm.from_dict(item)
            if not algorithm.id or algorithm.id in seen:
                algorithm.id = f"imported-{i}"
                while algorithm.id in seen:
                    algorithm.id += '-'
            seen.add(algorithm.id)
            algorithms.append(algorithm)
        status = d.get("status", "new")
        return CornerCaseRecord(algorithms=algorithms,
            executions={k:v for k,v in d["executions"].items() if isinstance(k,str) and isinstance(v,str) and len(v)<=8000}
                       if isinstance(d.get("executions"),dict) else {},
            preferred_algorithm=str(d.get("preferred_algorithm", "")),
            status=status if status in ("new", "learning", "learned") else "new",
            notes=str(d.get("notes", "")), favorite=bool(d.get("favorite", False)))


@dataclass
class AppData:
    version: int = CURRENT_VERSION
    active_scheme: Optional[str] = None
    schemes: Dict[str, LetterScheme] = field(default_factory=dict)
    global_words: Dict[str, str] = field(default_factory=dict)
    # Optional display aliases for canonical pair IDs. Example: AB -> ØB.
    # Logic/search can still address the canonical AB pair.
    pair_aliases: Dict[str, str] = field(default_factory=dict)
    # Letter-pair quality ratings are stored on one common 1..5 scale. The
    # selected UI mode only changes how that value is presented.
    pair_ratings: Dict[str, float] = field(default_factory=dict)
    pair_rating_versions: Dict[str, int] = field(default_factory=dict)
    rating_scale_version: int = 1
    letter_pair_rating_mode: str = "numeric"  # numeric / colors / qualitative
    rating_color_levels: int = 3
    rating_color_hexes: List[str] = field(default_factory=lambda: ["#D32F2F", "#F9A825", "#2E7D32"])
    rating_color_grades: List[float] = field(default_factory=lambda: [1.0, 3.0, 5.0])
    practice_sessions: Dict[str, List[PracticeSolve]] = field(
        default_factory=lambda: {"Session 1": [], "Session 2": [], "Session 3": []}
    )
    timer_settings: Dict[str, TimerSession] = field(default_factory=dict)
    active_practice_session: str = "Session 1"
    progressive_memo_history: List[ProgressiveMemoAttempt] = field(default_factory=list)
    # Keep the v18 wire key. UFR keys (UBL:UBR) and UF keys (UB:UL) are disjoint.
    corner_case_library: Dict[str, CornerCaseRecord] = field(default_factory=dict)
    playground_algorithms: List[PlaygroundAlgorithm] = field(default_factory=list)
    dark_mode: bool = False
    navigation_style: str = "top_tabs"  # top_tabs / compact_sidebar / popout
    letter_scheme_editor: str = "cards"  # cards / cube
    simultaneous_moves: bool = False
    practice_allow_cycle_breaks: bool = False
    light_theme: str = DEFAULT_LIGHT_THEME
    progressive_memo_allow_navigation: bool = False
    progressive_memo_show_overview: bool = True

    def ensure_default_sessions(self) -> None:
        for name in ("Session 1", "Session 2", "Session 3"):
            self.practice_sessions.setdefault(name, [])
        if self.active_practice_session not in self.practice_sessions:
            self.active_practice_session = "Session 1"

    @property
    def practice_solves(self) -> List[PracticeSolve]:
        self.ensure_default_sessions()
        return self.practice_sessions[self.active_practice_session]

    @practice_solves.setter
    def practice_solves(self, solves: List[PracticeSolve]) -> None:
        self.ensure_default_sessions()
        self.practice_sessions[self.active_practice_session] = list(solves)

    def to_dict(self) -> dict:
        self.ensure_default_sessions()
        return {
            "version": CURRENT_VERSION,
            "active_scheme": self.active_scheme,
            "schemes": {name: s.to_dict() for name, s in self.schemes.items()},
            "global_words": dict(self.global_words),
            "pair_aliases": dict(self.pair_aliases),
            "pair_ratings": {k: float(v) for k, v in self.pair_ratings.items()},
            "pair_rating_versions": {k: int(v) for k, v in self.pair_rating_versions.items()},
            "rating_scale_version": int(self.rating_scale_version),
            "letter_pair_rating_mode": self.letter_pair_rating_mode,
            "rating_color_levels": int(self.rating_color_levels),
            "rating_color_hexes": list(self.rating_color_hexes),
            "rating_color_grades": [float(v) for v in self.rating_color_grades],
            "practice_sessions": {
                name: [solve.to_dict() for solve in solves]
                for name, solves in self.practice_sessions.items()
            },
            **({"timer_settings": {key: config.to_dict() for key, config in self.timer_settings.items()}}
               if self.timer_settings else {}),
            "active_practice_session": self.active_practice_session,
            "progressive_memo_history": [attempt.to_dict() for attempt in self.progressive_memo_history],
            "corner_case_library": {key: record.to_dict() for key, record in self.corner_case_library.items()},
            "playground_algorithms": [algorithm.to_dict() for algorithm in self.playground_algorithms],
            "dark_mode": bool(self.dark_mode),
            "light_theme": normalize_light_theme(self.light_theme),
            "navigation_style": self.navigation_style,
            "letter_scheme_editor": self.letter_scheme_editor,
            "simultaneous_moves": self.simultaneous_moves,
            **({"practice_allow_cycle_breaks": True} if self.practice_allow_cycle_breaks else {}),
            "progressive_memo_allow_navigation": bool(self.progressive_memo_allow_navigation),
            "progressive_memo_show_overview": bool(self.progressive_memo_show_overview),
        }

    @staticmethod
    def from_dict(d: dict) -> "AppData":
        schemes = {name: LetterScheme.from_dict(name, sd) for name, sd in d.get("schemes", {}).items()}

        raw_sessions = d.get("practice_sessions")
        sessions: Dict[str, List[PracticeSolve]] = {}
        if isinstance(raw_sessions, dict):
            for name, values in raw_sessions.items():
                if not isinstance(name, str) or not isinstance(values, list):
                    continue
                sessions[name] = [
                    PracticeSolve.from_dict(x) for x in values if isinstance(x, dict)
                ]
        else:
            # Migration from pre-session builds.
            sessions["Session 1"] = [
                PracticeSolve.from_dict(x)
                for x in d.get("practice_solves", [])
                if isinstance(x, dict)
            ]

        raw_ratings = {}
        for k, v in dict(d.get("pair_ratings", {})).items():
            try:
                value = float(v)
            except (TypeError, ValueError):
                continue
            if 1.0 <= value <= 5.0:
                raw_ratings[str(k)] = value

        level_count = int(d.get("rating_color_levels", 3) or 3)
        if level_count not in {3, 4, 5}:
            level_count = 3
        default_hexes = ["#D32F2F", "#F9A825", "#2E7D32"]
        default_grades = [1.0, 3.0, 5.0]
        raw_hexes = [str(x) for x in d.get("rating_color_hexes", default_hexes)]
        raw_grades = []
        for x in d.get("rating_color_grades", default_grades):
            try:
                raw_grades.append(float(x))
            except (TypeError, ValueError):
                pass
        if len(raw_hexes) != level_count or len(raw_grades) != level_count:
            if level_count == 3:
                raw_hexes = ["#D32F2F", "#F9A825", "#2E7D32"]
                raw_grades = [1.0, 3.0, 5.0]
            elif level_count == 4:
                raw_hexes = ["#D32F2F", "#E66F1E", "#A8A72C", "#2E7D32"]
                raw_grades = [1.0, 2.33, 3.67, 5.0]
            else:
                raw_hexes = ["#D32F2F", "#E66F1E", "#F9A825", "#91A52B", "#2E7D32"]
                raw_grades = [1.0, 2.0, 3.0, 4.0, 5.0]

        scale_version = max(1, int(d.get("rating_scale_version", 1) or 1))
        raw_rating_versions = {}
        source_versions = d.get("pair_rating_versions", {})
        if isinstance(source_versions, dict):
            for k, v in source_versions.items():
                if str(k) not in raw_ratings:
                    continue
                try:
                    raw_rating_versions[str(k)] = max(1, int(v))
                except (TypeError, ValueError):
                    pass
        for pair in raw_ratings:
            raw_rating_versions.setdefault(pair, scale_version)

        data = AppData(
            version=CURRENT_VERSION,
            active_scheme=d.get("active_scheme"),
            schemes=schemes,
            global_words=dict(d.get("global_words", {})),
            pair_aliases={
                str(k): str(v)
                for k, v in dict(d.get("pair_aliases", {})).items()
                if str(k) and str(v)
            },
            pair_ratings=raw_ratings,
            pair_rating_versions=raw_rating_versions,
            rating_scale_version=scale_version,
            letter_pair_rating_mode=str(d.get("letter_pair_rating_mode", "numeric") or "numeric") if str(d.get("letter_pair_rating_mode", "numeric") or "numeric") in {"numeric", "colors", "qualitative"} else "numeric",
            rating_color_levels=level_count,
            rating_color_hexes=raw_hexes,
            rating_color_grades=raw_grades,
            practice_sessions=sessions,
            timer_settings={key: TimerSession.from_dict(key, row) for key, row in d["timer_settings"].items()
                            if key in sessions} if isinstance(d.get("timer_settings"), dict) else {},
            active_practice_session=str(d.get("active_practice_session", "Session 1")),
            progressive_memo_history=[ProgressiveMemoAttempt.from_dict(item)
                                      for item in d.get("progressive_memo_history", []) if isinstance(item, dict)]
                                     if isinstance(d.get("progressive_memo_history", []), list) else [],
            corner_case_library={str(key): CornerCaseRecord.from_dict(value)
                                 for key, value in (d.get("corner_case_library", {})
                                 if isinstance(d.get("corner_case_library", {}), dict) else {}).items()
                                 if isinstance(value, dict)},
            playground_algorithms=PlaygroundAlgorithm.load_many(d.get('playground_algorithms', [])),
            dark_mode=bool(d.get("dark_mode", False)),
            light_theme=normalize_light_theme(d.get("light_theme")),
            navigation_style=(str(d.get("navigation_style", "top_tabs") or "top_tabs") if str(d.get("navigation_style", "top_tabs") or "top_tabs") in {"top_tabs", "compact_sidebar", "popout"} else "top_tabs"),
            letter_scheme_editor=d.get("letter_scheme_editor", "cards") if d.get("letter_scheme_editor", "cards") in ("cards", "cube") else "cards",
            simultaneous_moves=d.get("simultaneous_moves", False) is True,
            practice_allow_cycle_breaks=d.get("practice_allow_cycle_breaks") is True,
            progressive_memo_allow_navigation=d.get("progressive_memo_allow_navigation", False) is True,
            progressive_memo_show_overview=d.get("progressive_memo_show_overview", True) is not False,
        )
        data.ensure_default_sessions()
        return data
