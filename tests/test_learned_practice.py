import asyncio
import json
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import patch

from data.cloud_merge import merge
from data.models import ProgressiveMemoAttempt
from data.shared_preferences_repository import SharedPreferencesAppDataRepository as Repo
from test_activity_scheme_switching import pick, workspace
from test_learned_scrambles import check, learned
from test_navigation import click_nav, no_client_mount
from test_progressive_memo import open_mode
from test_workspace_preferences import Host, Preferences, data_with_schemes, reopen
from ui.state import AppState


def toggle(switch, value):
    switch.value = value
    switch.on_change(SimpleNamespace(control=switch))


def attempt(key):
    return ProgressiveMemoAttempt.from_dict(dict(id=key, scheme_name='gold', scramble='R U',
        created_at='2026-12-01T10:00', memo_centiseconds=1200, recall_centiseconds=800,
        scored_letters=4, correct_letters=3))


def test_timer_honors_session_scheme_and_a_case_being_unlearned():
    page, repo, a, b = workspace()
    b.memo_up, b.memo_front = 'B', 'Y'
    b.scramble_from_own_orientation = False
    records = repo.data.corner_case_library = learned('UB:UL')
    timer = click_nav(page, 'Timer')
    toggle(timer.learned_switch, True)
    assert check(timer.current_scramble, a, records, {'edges'}) == ['UB:UL']
    pick(timer.scheme_dropdown, b.name)
    assert check(timer.current_scramble, b, records, {'edges'}) == ['UB:UL']
    pick(timer.session_dropdown, 'Session 3')  # corners
    assert timer.current_scramble and not timer.learned_only
    toggle(timer.learned_switch, True)
    assert timer.current_scramble == '' and 'corner case' in timer._scramble_error
    assert timer.scramble_stack == ['']
    timer._on_key_down(SimpleNamespace(key='Space'))
    assert not timer.holding_space
    records.update(learned('UBL:UBR'))
    timer.refresh(update=False)
    assert check(timer.current_scramble, b, records, {'corners'}) == ['UBL:UBR']
    timer.running = True
    toggle(timer.learned_switch, False)
    assert timer.learned_only and timer.learned_switch.value
    timer.running = False
    records['UBL:UBR'].status = 'learning'
    timer._new_scramble()
    assert not timer.current_scramble and timer.corner_walkthrough_button.disabled
    toggle(timer.learned_switch, False)
    assert timer.current_scramble and not timer._scramble_error


def test_progressive_empty_pool_ready_state_and_attempt_snapshot():
    _, repo, _, memo = open_mode()
    scheme = memo.state.active_scheme
    toggle(memo.learned_switch, True)
    memo._start()
    assert memo.phase == 'ready' and not memo.current_scramble and 'Mark' in memo.error
    records = repo.data.corner_case_library = learned('UBL:UBR','UB:UL')
    memo.refresh(update=False)
    source = memo.current_scramble
    assert set(check(source, scheme, records, {'corners','edges'})) == set(records)
    memo._start()
    assert memo.run.plan.scramble == source
    records.clear()
    toggle(memo.learned_switch, False)
    memo.refresh(update=False)
    assert memo.in_attempt and memo.learned_only and memo.current_scramble == source
    memo._cancel()
    assert not memo.current_scramble and 'Mark' in memo.error
    toggle(memo.learned_switch, False)
    assert memo.current_scramble and not memo.error


def test_memo_delete_confirmation_keeps_other_attempt_with_the_same_time():
    _, repo, _, memo = open_mode()
    first, second = attempt('a'), attempt('b')
    repo.data.progressive_memo_history = [first, second]
    memo.refresh(update=False)
    memo.history.controls[0].controls[0].on_click(None)
    assert memo.result is second
    dialogs = []
    host = SimpleNamespace(show_dialog=dialogs.append, pop_dialog=lambda: dialogs.pop())
    with patch.object(memo, '_page', return_value=host), patch.object(memo, '_update'):
        delete = memo.history.controls[0].controls[1]
        delete.on_click(None)
        dialogs[-1].actions[0].on_click(None)
        assert repo.data.progressive_memo_history == [first, second] and memo.result is second
        delete.on_click(None)
        dialogs[-1].actions[1].on_click(None)
        assert repo.data.progressive_memo_history == [first]
        assert memo.phase == 'ready' and memo.history_meta.value == '1'
        memo._select_activity_tab('stats')
        assert len(memo.statistics._history) == 1


def test_deleted_attempt_stays_deleted_on_restart_and_other_device_edits_merge():
    async def run():
        host, prefs = Host(), Preferences()
        data = data_with_schemes()
        data.progressive_memo_history = [attempt('old'), attempt('keep')]
        base = data.to_dict()
        repo = Repo(host, prefs, data, json.dumps(base))
        state = AppState(repo)
        assert state.delete_progressive_memo_attempt('old')
        assert not state.delete_progressive_memo_attempt('old')
        await host.finish()
        expected = deepcopy(base)
        expected['progressive_memo_history'].pop(0)
        for key in (Repo.STORAGE_KEY, Repo.SHADOW_KEY, Repo.ROLLBACK_KEY):
            assert json.loads(prefs.values[key]) == expected
        assert (await reopen(host, prefs)).load().to_dict() == expected
        remote = deepcopy(base)
        remote['progressive_memo_history'].append(attempt('elsewhere').to_dict())
        merged, conflicts = merge(base, expected, remote)
        assert not conflicts and {x['id'] for x in merged['progressive_memo_history']} == {'keep','elsewhere'}
    asyncio.run(run())


def test_one_imported_attempt_without_an_id_can_be_deleted_without_losing_its_twin():
    async def run():
        host, prefs = Host(), Preferences()
        data = data_with_schemes()
        data.progressive_memo_history = [attempt(''), attempt('')]
        repo = Repo(host, prefs, data, json.dumps(data.to_dict()))
        assert AppState(repo).delete_progressive_memo_attempt(data.progressive_memo_history[1])
        await host.finish()
        loaded = (await reopen(host, prefs)).load().progressive_memo_history
        assert len(loaded) == 1 and loaded[0].id and loaded[0].id == data.progressive_memo_history[0].id
    asyncio.run(run())
