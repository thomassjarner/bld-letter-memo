"""Public, language-independent addresses for the workspaces. No user data in URLs."""
from dataclasses import dataclass, replace

from core import three_style


@dataclass(frozen=True)
class Destination:
    page: str
    tab: str = ""
    kind: str = ""
    case: str = ""

    @property
    def path(self):
        if self.case:
            return _PATHS[replace(self, case="")] + "/" + self.case.replace(":", "/")
        return _PATHS[self]


HOME = Destination("home")
_ROUTES = {
    "/": HOME,
    "/scramble-memo": Destination("scramble-memo"),
    "/letter-schemes": Destination("letter-schemes", "edges"),
    "/letter-schemes/corners": Destination("letter-schemes", "corners"),
    "/letter-schemes/preferences": Destination("letter-schemes", "preferences", "general"),
    "/letter-pairs": Destination("letter-pairs", "dictionary"),
    "/letter-pairs/stats": Destination("letter-pairs", "stats"),
    "/methods": Destination("methods", "overview"),
    "/methods/playground": Destination("methods", "explorer"),
    "/methods/commutator-lesson": Destination("methods", "lesson"),
    "/practice": Destination("practice"),
    "/progressive-memo": Destination("progressive-memo", "train"),
    "/progressive-memo/stats": Destination("progressive-memo", "stats"),
    "/timer": Destination("timer", "train"),
    "/timer/stats": Destination("timer", "stats"),
    "/settings": Destination("settings"),
}
for _kind in ("edges", "corners"):
    _ROUTES["/letter-schemes/preferences/" + _kind] = Destination("letter-schemes", "preferences", _kind)
    for _slug, _mode in (("cases", "library"), ("trainer", "trainer"), ("walkthrough", "walkthrough")):
        _ROUTES[f"/methods/{_kind}/{_slug}"] = Destination("methods", _mode, _kind)
_PATHS = {value: key for key, value in _ROUTES.items()}


def parse_path(raw):
    """Malformed case links land in the right catalog; unknown sections open Home."""
    path = (raw or "/").split("?", 1)[0].rstrip("/") or "/"
    if path == "/account":  # Existing WCA return URL.
        return _ROUTES["/settings"]
    parts = path.split("/")
    if len(parts) >= 4:
        base = _ROUTES.get("/".join(parts[:4]))
        if base and base.tab == "library":
            if len(parts) == 6:
                first, second = parts[4:]
                if three_style.family(base.kind).valid_targets(first, second):
                    return replace(base, case=first + ":" + second)
            return base
    return _ROUTES.get(path, HOME)


def report_navigation(control):
    """A user selected a destination. Edits, focus and refreshes never call this."""
    callback = getattr(control, "on_location_change", None)
    if callback:
        callback()
