"""Connect the browser's history to the existing, stateful workspace controls."""
from ui.routes import Destination, HOME, parse_path


class WorkspaceNavigation:
    def __init__(self, page, workspaces, display):
        self.page = page
        self.workspaces = workspaces
        self.display = display
        self.active = "home"
        self.location = HOME
        self.restoring = False
        self.pending = []
        for name, view in workspaces.items():
            view.on_location_change = lambda key=name: self.changed(key)
        workspaces["practice"].progressive.on_location_change = lambda: self.changed("practice")

    def address(self, name):
        view = self.workspaces[name]
        if name == "practice" and view.mode == "progressive":
            return Destination("progressive-memo", view.progressive.activity_tab)
        if name == "methods":
            kind = view.kind if view.mode in ("library", "trainer", "walkthrough") else ""
            return Destination(name, view.mode, kind, view.selected_case if view.mode == "library" else "")
        if name == "timer":
            return Destination(name, view.activity_tab)
        if name == "letter-pairs":
            return Destination(name, view.selected_view)
        if name == "letter-schemes":
            tab = view.selected_category
            return Destination(name, tab, view.preference_section if tab == "preferences" else "")
        return Destination(name)

    def entered(self, name):
        self.active = name
        self.changed(name)

    def changed(self, name):
        if self.restoring or name != self.active:
            return
        dest = self.address(name)
        if dest == self.location:
            return
        self.location = dest
        navigate = getattr(self.page, "navigate", None)
        if navigate:
            self.pending.append(dest.path)
            navigate(dest.path)

    def visit(self, path):
        # A click already drew its destination. Its browser acknowledgement must
        # not rebuild an editor or replay an older click made in quick succession.
        if path in self.pending:
            del self.pending[:self.pending.index(path) + 1]
            return
        self.pending.clear()
        dest = parse_path(path)
        if dest == self.location:
            return
        name = "practice" if dest.page == "progressive-memo" else dest.page
        view = self.workspaces[name]
        self.restoring = True
        try:
            # A browser arrow can leave a workspace while an in-app dialog is
            # open. Dismiss its draft along with the old screen, as Cancel would.
            close = getattr(self.page, "pop_dialog", None)
            if close:
                while close() is not None:
                    pass
            previous = self.address(name)
            if previous != dest:
                if name == "methods":
                    view._set_mode(dest.tab, dest.kind or None, case_id=dest.case or None)
                elif name == "practice":
                    if dest.page == "practice":
                        view.show_menu()
                    else:
                        if view.mode != "progressive":
                            view.open_progressive()
                        view.progressive._select_activity_tab(dest.tab, from_history=True)
                elif name == "timer":
                    view._select_activity_tab(dest.tab, update=self.active == name, from_history=True)
                elif name == "letter-pairs":
                    view.selected_view = dest.tab
                    view.tabbar.selected_index = int(dest.tab == "stats")
                elif name == "letter-schemes":
                    view.selected_category = dest.tab
                    if dest.tab == "preferences":
                        view.preference_section = dest.kind
                    else:
                        view._last_letter_category = dest.tab
                    view._focused_sticker = None
            if self.active != name or name in ("letter-pairs", "letter-schemes"):
                # Methods and practice have already rendered the new subpage.
                refresh = previous == dest or name not in ("methods", "practice", "timer")
                self.display(name, refresh=refresh)
            self.location = dest
        finally:
            self.restoring = False
