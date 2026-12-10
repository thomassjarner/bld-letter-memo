import pytest

from ui.routes import Destination, HOME, parse_path


@pytest.mark.parametrize("path", [
    "/", "/scramble-memo", "/letter-schemes/preferences/edges", "/letter-schemes/corners",
    "/letter-pairs/stats", "/timer/stats", "/progressive-memo", "/progressive-memo/stats",
    "/methods/corners/cases/UBL/UBR", "/methods/edges/cases/UB/UL", "/methods/edges/trainer",
    "/methods/corners/walkthrough", "/methods/commutator-lesson", "/methods/playground",
])
def test_stable_addresses_round_trip(path):
    assert parse_path(path).path == path


def test_links_are_bounded_and_do_not_treat_input_as_workspace_data():
    catalog = Destination("methods", "library", "edges")
    for pair in ("UB/BU", "UF/UR", "UBL/UBR", "ZZ/DD", "UB", "UR/UL/text"):
        assert parse_path("/methods/edges/cases/" + pair) == catalog
    assert parse_path("/account") == Destination("settings")
    assert parse_path("/timer/stats/?session=my-session").path == "/timer/stats"
    assert parse_path("/progressive-memo/recall/secret") == HOME
    assert parse_path("/some-unknown-area") == HOME
