"""Optional, live progress and reversible case navigation."""
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from core import three_style
from core.algorithms import inverse_state, normalized_state, parse_algorithm
from data.models import CategoryScheme, CornerCaseRecord, LetterScheme
from test_navigation import click_nav, mount, no_client_mount, text_values
from ui.training_progress import case_progress, study_case


def test_progress_is_opt_in_and_disappears_when_undone():
    page, repo = mount()
    home = click_nav(page, 'Home')
    assert not home.progress.visible and home.intro.visible
    repo.data.global_words = {'AB': '   ', 'ZZ': 'archived'}
    repo.data.corner_case_library = {'UB:UL': CornerCaseRecord(favorite=True), 'bad': CornerCaseRecord(status='learned')}
    with patch('core.three_style.cases', side_effect=AssertionError):
        home.refresh(update=False)
        assert not home.progress_links
        repo.data.corner_case_library['UB:UL'].status = 'learning'
        home.refresh(update=False)
        assert list(home.progress_links) == ['edges']
        assert '0 / 440 learned · 1 learning' in text_values(home)
        repo.data.corner_case_library['UB:UL'].status = 'new'
        home.refresh(update=False)
        assert not home.progress.visible and home.intro.visible


@pytest.mark.parametrize('width', [320, 390, 1050, 1440])
def test_word_progress_counts_unique_active_pairs_and_opens_missing_words(width):
    page, repo = mount(width=width)
    for name in ['One', 'Two']:
        repo.data.schemes[name] = LetterScheme(name, edges=CategoryScheme('UF', 'UF', {'UB':'A','UL':'B'}))
    repo.data.global_words = {'AB': 'apple', 'ZZ': 'archived'}
    pairs = click_nav(page, 'Letter Pairs')
    pairs.search_field.value = 'ZZ'
    pairs.grade_sort.value = 'highest'
    pairs.selected_view = 'stats'
    home = click_nav(page, 'Home')
    assert list(home.progress_links) == ['words']
    assert '1 / 2 with words' in text_values(home)
    home.progress_links['words'].on_click(None)
    assert page.root.controls[0].content is pairs and pairs.selected_view == 'dictionary'
    assert pairs.status_filter.value == 'missing' and pairs.progress_bar.value == .5
    assert len(pairs._word_fields) == 1
    field = pairs._word_fields[0]
    field.value = 'banana'
    field.on_change(SimpleNamespace(control=field))
    assert pairs._word_fields[0] is field and pairs.progress_bar.value == 1
    field.on_blur(SimpleNamespace(control=field))
    assert pairs.missing_button.visible and pairs.missing_button.content == 'All pairs'
    pairs.missing_button.on_click(None)
    assert pairs.status_filter.value == 'all'
    assert '2 / 2 with words' in text_values(click_nav(page, 'Home'))
    home.progress_links['words'].on_click(None)
    assert pairs.status_filter.value == 'all'
    assert repo.data.global_words['BA'] == 'banana'


@pytest.mark.parametrize('kind,total', [('edges',440), ('corners',378)])
def test_every_inverse_has_the_opposite_cube_effect(kind, total):
    cases = three_style.cases(kind)
    assert case_progress({}, kind).total == len(cases) == total
    family = three_style.family(kind)
    for case in cases.values():
        reverse = cases[family.case_id(case.second, case.first)]
        assert normalized_state(parse_algorithm(reverse.starter)) == inverse_state(normalized_state(parse_algorithm(case.starter)))
    complete = {key: CornerCaseRecord(status='learned') for key in cases}
    assert case_progress(complete, kind).fraction == 1
    assert study_case(complete, kind) in complete
    missing = list(cases)[-1]
    del complete[missing]
    assert study_case(complete, kind) == missing


@pytest.mark.parametrize('kind,key', [('edges','UB:UL'),('corners','UBL:FDR')])
def test_study_and_inverse_keep_direction_specific_status_filters_and_history(kind,key):
    page, repo = mount()
    inverse = ':'.join(reversed(key.split(':')))
    records = repo.data.corner_case_library
    records[key] = CornerCaseRecord(status='learning', notes='forward')
    records[inverse] = CornerCaseRecord(status='learned', notes='reverse', favorite=True)
    before = deepcopy(repo.data.to_dict())
    home = click_nav(page, 'Home')
    home.progress_links[kind].on_click(None)
    view = page.root.controls[0].content
    assert view.mode == 'library' and view.kind == kind and view.selected_case == key
    view.first_target.value = key.split(':')[0]
    view._filter_changed()
    view.viewer.seek(1)
    view.inverse_button.on_click(None)
    assert view.selected_case == inverse and view.record().notes == 'reverse'
    assert view.viewer.index == 0 and view.viewer.targets == tuple(inverse.split(':'))
    assert page.pushes[-1] == '/methods/' + kind + '/cases/' + inverse.replace(':','/')
    assert view.first_target.value == key.split(':')[0]
    view.set_viewport(320,680)
    view.inverse_button.on_click(None)
    assert view.selected_case == key and view.record().notes == 'forward'
    assert repo.data.to_dict() == before
    view.status_menu.items[2].on_click(None)
    assert view.counts.done == 2 and view.counts.learning == 0
    assert view.status_choices['learned'].value and records[key].status == 'learned'
    assert '2 / ' + str(view.counts.total) + ' learned' in text_values(click_nav(page,'Home'))


def test_switching_to_inverse_does_not_silently_discard_a_draft():
    page, _ = mount(route='/methods/edges/cases/UB/UL')
    view = page.root.controls[0].content
    view.algorithm_field.value += " R R'"
    draft = view.algorithm_field.value
    with patch.object(view, '_page', return_value=page), patch('ui.pages.case_library_page.show_themed_dialog') as show:
        page.pop_dialog = lambda: None
        view.inverse_button.on_click(None)
        show.call_args.args[1].actions[0].on_click(None)
        assert view.selected_case == 'UB:UL' and view.algorithm_field.value == draft
    show.call_args.args[1].actions[1].on_click(None)
    assert view.selected_case == 'UL:UB'


def test_enter_advances_to_the_next_missing_word():
    import asyncio
    from unittest.mock import AsyncMock
    import flet as ft
    page, repo = mount()
    repo.data.schemes['Test'] = LetterScheme('Test', edges=CategoryScheme('UF','UF',{'UB':'A','UR':'B','UL':'C'}))
    pairs = click_nav(page, 'Letter Pairs')
    pairs.missing_button.on_click(None)
    first = pairs._word_fields[0]
    assert first.data == 'AB'
    first.value = 'apple'
    with patch.object(ft.TextField, 'focus', new_callable=AsyncMock) as focus:
        asyncio.run(first.on_submit(SimpleNamespace(control=first)))
        focus.assert_awaited_once()
    assert pairs._word_fields[0].data == 'AC' and repo.data.global_words['AB'] == 'apple'
