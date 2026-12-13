"""Persistent repository backed by Flet SharedPreferences.

On web, SharedPreferences uses browser localStorage.  The primary storage key is
kept stable across releases.  A shadow copy and one rollback snapshot are also
kept so a bad deployment/startup cannot silently replace a populated database
with an empty one.
"""
from __future__ import annotations
from core.messages import message

import asyncio
import hashlib
import json

import flet as ft

from data.models import AppData
from data.color_themes import LIGHT_THEMES
from data.repository import AppDataRepository


class SharedPreferencesAppDataRepository(AppDataRepository):
    # NEVER rename this key in a normal release: changing it would make existing
    # browser data appear to have vanished.
    STORAGE_KEY = "bld-letter-memo.app-data"
    SHADOW_KEY = "bld-letter-memo.app-data.shadow"
    ROLLBACK_KEY = "bld-letter-memo.app-data.rollback"
    PREFERENCES_KEY = "bld-letter-memo.workspace-preferences"
    TRAINER_KEY = "bld-letter-memo.trainer-practice"
    LANGUAGE_KEY = "bld-letter-memo.interface-language"
    CLOUD_CURRENT_KEY = "bld-letter-memo.cloud-local-revision"
    asynchronous_saves = True

    def __init__(self, page: ft.Page, prefs: ft.SharedPreferences, initial: AppData, persisted_payload: str | None):
        self._page = page
        self._prefs = prefs
        self._data = initial
        self.trainer_preferences = {}
        self._trainer_lock = asyncio.Lock()
        self._persisted_payload = persisted_payload
        self._pending_payload: str | None = None
        self._deleted_memo_attempts: set[str] = set()
        self._flush_running = False
        self._save_status_callback = None
        self._idle = asyncio.Event()
        self._idle.set()
        self.cloud_anchor = self.cloud_owner = None
        self._cloud_tracking = None

    def save_trainer_preferences(self):
        self._page.run_task(self._save_trainer_preferences)

    async def _save_trainer_preferences(self):
        async with self._trainer_lock:
            try:
                await self._put(self.TRAINER_KEY, json.dumps(self.trainer_preferences))
            except Exception:
                self._status(message('Trainer changes are available in this tab only.'))

    async def load_language(self):
        from core.messages import normalize_language
        try:
            return normalize_language(await self._prefs.get(self.LANGUAGE_KEY))
        except Exception:
            return normalize_language(None)

    async def save_language(self, code):
        from core.messages import normalize_language
        # Independent of cloud snapshots and large, asynchronous workspace saves.
        await self._put(self.LANGUAGE_KEY, normalize_language(code))

    def on_save_status(self, callback):
        self._save_status_callback = callback

    def _status(self, message):
        if self._save_status_callback is not None:
            try:
                self._save_status_callback(message)
            except Exception:
                pass  # A disconnected view must not turn a saved write into a failure.

    @staticmethod
    def _decode(raw) -> tuple[AppData | None, str | None]:
        if not isinstance(raw, str) or not raw.strip():
            return None, None
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                return AppData.from_dict(parsed), raw
        except Exception:
            pass
        return None, None

    @staticmethod
    def _richness(data: AppData) -> int:
        """Prefer a populated recovery copy over an accidentally empty one."""
        data.ensure_default_sessions()
        solves = sum(len(v) for v in data.practice_sessions.values())
        scheme_detail = 0
        for scheme in data.schemes.values():
            scheme_detail += len(scheme.corners.stickers) + len(scheme.edges.stickers)
            scheme_detail += len(scheme.corners.cycle_break_stickers) + len(scheme.edges.cycle_break_stickers)
            scheme_detail += len(scheme.corners.cycle_break_priority) + len(scheme.edges.cycle_break_priority)
        return (
            len(data.schemes) * 1000
            + scheme_detail * 10
            + len(data.global_words) * 20
            + len(data.pair_aliases) * 10
            + solves * 5
            + len(data.progressive_memo_history) * 5
            + len(data.corner_case_library) * 20
            + sum(len(record.algorithms) * 10 for record in data.corner_case_library.values())
            + len(data.playground_algorithms) * 20
        )

    @classmethod
    async def create(cls, page: ft.Page) -> "SharedPreferencesAppDataRepository":
        prefs = ft.SharedPreferences()
        candidates: list[tuple[AppData, str, int]] = []
        # Read all copies.  If a release ever writes an empty primary by
        # mistake, the richest valid shadow/rollback copy wins on next load.
        for priority, key in enumerate((cls.STORAGE_KEY, cls.SHADOW_KEY, cls.ROLLBACK_KEY)):
            try:
                data, payload = cls._decode(await prefs.get(key))
                if data is not None and payload is not None:
                    candidates.append((data, payload, priority))
            except Exception:
                continue

        # Only opt-in cloud copies have a commit marker. An intentional deletion
        # in such a copy must not be resurrected by a richer old rollback.
        anchor = owner = None
        verified = None
        try:
            stored = await prefs.get(cls.CLOUD_CURRENT_KEY)
            mark = json.loads(stored) if isinstance(stored, str) else {}
            if isinstance(mark,dict) and type(mark.get("account")) is int:
                owner = mark["account"]
            for item in candidates:
                if item[2] in (0, 1) and isinstance(mark.get("account"), int) and isinstance(mark.get("revision"), int) and mark.get("digest") == cls._digest(item[1]):
                    anchor = (mark["account"], mark["revision"])
                    verified = item
                    break
        except Exception:
            pass  # Guest storage works even if the optional key is unavailable.

        if candidates:
            # Richness first; on ties prefer the primary, then shadow, rollback.
            data, payload, _ = verified or max(candidates, key=lambda item: (cls._richness(item[0]), -item[2]))
            initial = data
            persisted_payload = payload
            # Heal missing/stale primary and shadow copies in the background.
            try:
                await prefs.set(cls.STORAGE_KEY, payload)
                await prefs.set(cls.SHADOW_KEY, payload)
            except Exception:
                pass
        else:
            initial = AppData()
            persisted_payload = None

        # These small, current preferences are independent of which richer
        # recovery snapshot supplies schemes/history. Never resurrect an older
        # scheme selection or appearance just because that snapshot has data.
        try:
            raw = await prefs.get(cls.PREFERENCES_KEY)
            choices = json.loads(raw) if isinstance(raw, str) else None
            if isinstance(choices, dict):
                selected = choices.get('active_scheme')
                if isinstance(selected, str) and selected in initial.schemes:
                    initial.active_scheme = selected
                if isinstance(choices.get('dark_mode'), bool):
                    initial.dark_mode = choices['dark_mode']
                theme = choices.get('light_theme')
                if isinstance(theme, str) and theme in LIGHT_THEMES:
                    initial.light_theme = theme
        except Exception:
            pass

        repo = cls(page, prefs, initial, persisted_payload)
        try:
            practice = json.loads(await prefs.get(cls.TRAINER_KEY) or '{}')
            if isinstance(practice, dict):
                repo.trainer_preferences = {k:practice[k] for k in ('corners','edges')
                                            if isinstance(practice.get(k), dict)}
        except Exception:
            pass  # A local trainer preference must never block workspace recovery.
        repo.cloud_anchor,repo.cloud_owner = anchor,owner
        return repo

    @staticmethod
    def _digest(text):
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    async def wait_saved(self):
        await self._idle.wait()
        if self._pending_payload is not None:
            raise OSError(message('Browser save did not finish; cloud sync is paused.'))

    def stop_tracking_cloud(self):
        self._cloud_tracking = None

    async def track_cloud(self, account, revision):
        await self.wait_saved()
        self._cloud_tracking = (account, revision)
        self.cloud_owner = account
        if self._persisted_payload:
            await self._mark_cloud_copy(self._persisted_payload)

    async def _put(self,key,value):
        if await self._prefs.set(key,value) is False:
            raise OSError(message('Browser storage rejected the save.'))

    async def _mark_cloud_copy(self, payload):
        account, revision = self._cloud_tracking
        await self._put(self.CLOUD_CURRENT_KEY, json.dumps({
            "account": account, "revision": revision, "digest": self._digest(payload)}))
        self.cloud_anchor = (account, revision)

    def load(self) -> AppData:
        return self._data

    def save(self, data: AppData) -> None:
        self._data = data
        self._pending_payload = json.dumps(data.to_dict(), ensure_ascii=False)
        if not self._flush_running:
            self._idle.clear()
            self._flush_running = True
            self._page.run_task(self._flush_pending)

    def note_deleted_memo_attempt(self, attempt_id):
        # A richer recovery copy must not resurrect an explicitly removed time.
        self._deleted_memo_attempts.add(attempt_id)

    @staticmethod
    def _without_deleted_memo(payload, deleted):
        if not payload:
            return None
        try:
            prior = json.loads(payload)
        except (TypeError, ValueError):
            return None
        if not isinstance(prior, dict):
            return None
        rows = prior.get('progressive_memo_history', [])
        if not isinstance(rows, list) or not any(isinstance(row, dict) for row in rows):
            return payload
        rows = [row for row in rows if isinstance(row, dict)]
        if any(not item.get('id') for item in rows):
            from data.cloud_merge import memo_attempt_ids
            from data.models import ProgressiveMemoAttempt
            keys = memo_attempt_ids(ProgressiveMemoAttempt.from_dict(item).to_dict() for item in rows)
            for item, key in zip(rows, keys):
                item['id'] = key
        prior['progressive_memo_history'] = [row for row in rows if row['id'] not in deleted]
        return json.dumps(prior, ensure_ascii=False)

    async def _flush_pending(self) -> None:
        try:
            while self._pending_payload is not None:
                payload = self._pending_payload
                self._pending_payload = None
                try:
                    snapshot = json.loads(payload)
                    choices = {name: snapshot.get(name) for name in ('active_scheme', 'dark_mode', 'light_theme')}
                    # Save the small workspace selection first, before rotating
                    # potentially much larger history/algorithm backup copies.
                    await self._put(self.PREFERENCES_KEY, json.dumps(choices, ensure_ascii=False))
                    # Preserve the last successfully persisted state before
                    # replacing it, then write two current copies.
                    deleted = self._deleted_memo_attempts.difference(
                        item['id'] for item in snapshot.get('progressive_memo_history', ())
                    ) if self._deleted_memo_attempts else set()
                    rollback = self._persisted_payload if self._persisted_payload != payload else None
                    if deleted:
                        rollback = rollback or await self._prefs.get(self.ROLLBACK_KEY)
                        rollback = self._without_deleted_memo(rollback, deleted)
                    if rollback:
                        await self._put(self.ROLLBACK_KEY, rollback)
                    await self._put(self.STORAGE_KEY, payload)
                    await self._put(self.SHADOW_KEY, payload)
                    self._persisted_payload = payload
                    if self._cloud_tracking is not None:
                        await self._mark_cloud_copy(payload)
                    self._deleted_memo_attempts.difference_update(deleted)
                    if self._pending_payload is None:
                        self._status(message('Saved'))
                except Exception:
                    # Keep the payload queued for one later save attempt instead
                    # of pretending a failed browser-storage write succeeded.
                    if self._pending_payload is None:
                        self._pending_payload = payload
                    self._status(message('Save failed — retry on next change'))
                    break
        finally:
            self._flush_running = False
            self._idle.set()
            # Do not spin forever after a storage exception.  A subsequent user
            # edit will schedule another attempt automatically.
