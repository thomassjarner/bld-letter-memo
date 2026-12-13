import pytest

from core.algorithms import simplified_algorithm
from core.case_metrics import setup_count, shortest_listed
from core.corner_algorithms import builtin_algorithms
from core.three_style import cases
from data.models import CaseAlgorithm, CornerCaseRecord
from test_activity_scheme_switching import pick
from test_edge_library import edge_library, switch
from test_navigation import no_client_mount


@pytest.mark.parametrize('kind', ['corners', 'edges'])
def test_index_uses_shortest_real_execution_and_preserves_catalog_order_for_ties(kind):
    for key in cases(kind):
        variants = builtin_algorithms(key)
        lengths = [len(simplified_algorithm(v.execution).moves) for v in variants]
        best = shortest_listed(key)
        assert (best.algorithm_id, best.moves) == (variants[lengths.index(min(lengths))].id, min(lengths))


@pytest.mark.parametrize('source,n', [('[U, R]', 0), ("[R U: [L, D]]", 2),
    ("R [U,D] R'", 1), ('[U:[D:[R,F]]]', 2), ('F R D', None)])
def test_setup_length_counts_only_the_lead_in_to_a_commutator(source,n):
    assert setup_count(source) == n


def test_library_filters_the_winner_and_clicking_it_preserves_the_saved_preference():
    _, repo, view = edge_library()
    key = 'UL:DR'
    algs = builtin_algorithms(key)
    preferred = algs[0].id
    r = repo.data.corner_case_library[key] = CornerCaseRecord(status='learning', favorite=True,
        preferred_algorithm=preferred, algorithms=[CaseAlgorithm('too-short', 'wrong case', 'R')])
    winner = shortest_listed(key, r)
    assert winner.moves == 7 and winner.setup == 1 and winner.algorithm_id != preferred
    assert any(setup_count(a.alg) == 0 for a in algs)
    pick(view.case_sort, 'moves')
    matches = view.filtered_cases()
    counts = [shortest_listed(c.id, repo.data.corner_case_library.get(c.id)).moves for c in matches]
    assert counts == sorted(counts)
    pick(view.setup_filter, '0')
    assert all(c.id != key for c in view.filtered_cases())
    pick(view.setup_filter, '1')
    pick(view.status_filter, 'learning')
    assert [c.id for c in view.filtered_cases()] == [key]
    view.case_list.controls[0].content.on_click(None)
    assert (view.selected_case, view.selected_algorithm) == (key, winner.algorithm_id)
    assert r.preferred_algorithm == preferred and r.favorite
    switch(view, 'corners')
    assert view.setup_filter.value == 'all'
    switch(view, 'edges')
    assert view.setup_filter.value == '1' and view.case_sort.value == 'moves'
    view._clear_filters()
    assert len(view.filtered_cases()) == 440
    unknown = {c.id for c in view.filtered_cases() if shortest_listed(c.id).setup is None}
    pick(view.setup_filter, 'unknown')
    assert unknown == {c.id for c in view.filtered_cases()}
