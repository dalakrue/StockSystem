"""Background check / precheck calculation — freeze fix, Dec 1 2026.

ROOT CAUSE (why the dashboard still froze for ~10 min at check time
even after the Dec 1 app fix, commit e6da922e)
---------------------------------------------------------------
The Dec 1 fix removed the 10-minute autorefresh and added a
background latest-28 refresh, but it never moved the actual work
off Streamlit's single UI thread. At a check / precheck time the
Field 3 render still runs, synchronously, inside the script run:

* Section 1 — ``_render_combined_signals_table_live`` calls
  ``_evaluate_combined_window`` → ``_fetch_c22_frames`` →
  ``fetch_check_frames`` (``core/check_candle_runtime.py``) →
  ``_twelve_fetch`` → ``replay_section._twelve_fetch_values``.
* Section 2 — ``_render_precheck_possible`` calls
  ``_compute_precheck_possible`` → the SAME fetch, with a
  different window end, so its own M5 + H1 rounds.
* The floating Refresh button sets ``force_signal_refresh`` and
  ``st.rerun()`` — a forced full refetch on the UI thread.
* The manual Calculate buttons call ``replay_check`` /
  ``replay_precheck`` synchronously the same way.

Each Twelve Data request waits (``time.sleep(5)`` loop) up to
``_TWELVE_WAIT_LIMIT_S = 150`` seconds when every key is at its
per-minute limit (``core/replay_section.py``), and the 28 symbols
are fetched SERIALLY — M5 round, then H1 round, then the M15
synthesis round — for the check window AND AGAIN for the
precheck window (different ``end_ts``, so the per-window
``_TWELVE_CACHE`` does not help). Against the 15-key pool
(8 credits/key/min = 120/min) a cold check-time render needs
~56-112 requests, so the UI thread blocks for minutes while
Streamlit cannot paint anything or take any input. A
``st.spinner`` does not help: nothing below it has rendered yet.

FIX
---
All Twelve fetching + signal evaluation now runs on daemon
background threads. The UI thread only:

1. ensures a job exists for the current window (idempotent —
   one job per window per process, shared across sessions),
2. renders the last stored signal + a LIVE progress line
   (phase, symbols done/total, elapsed time),
3. claims a finished job's result into session state on the
   next render (the shared signal bus is published on the UI
   thread, exactly as before),
4. while a job runs — and only inside a live window — installs
   a 5-second poll refresh, so progress moves and the signal
   appears when ready. The poll rerun fetches NOTHING; it only
   repaints. It stops by itself when the job finishes.

The worker runs the SAME evaluation functions as before
(``_evaluate_combined_window``, ``_compute_precheck_possible``,
``_manual_check_calculate`` / ``_manual_precheck_calculate``)
on a detached shallow copy of the session state — the exact
pattern ``maybe_auto_load_field3_async`` already uses. The
Twelve key pool ledger is shared (same dict object, lock
guarded), so per-minute accounting stays correct across
threads. Progress is reported through a callback carried in
the detached state (``PROGRESS_STATE_KEY``) and plumbed
through ``fetch_check_frames`` / ``_twelve_fetch`` /
``fetch_m15_frames`` / ``replay_section._twelve_frames``.

No change to check times, the 28-symbol universe, TP90/SL30,
or the replaced cycle files. No live Twelve Data calls in
tests (mocked only).
"""
from __future__ import annotations

import threading
import time

PROGRESS_STATE_KEY = "_check_async_progress_cb_20261201"
ACTIVE_KEYS_STATE_KEY = "check_async_active_keys_20261201"

_POLL_INTERVAL_MS = 5_000
_POLL_MAX_AGE_S = 15 * 60
_JOB_TTL_S = 2 * 60 * 60
_MAX_JOBS = 16
_CLAIM_MAX_AGE_S = 60 * 60

_JOBS: dict[str, dict] = {}
_LOCK = threading.RLock()  # RLock: _next_run_id nests under ensure_job
_SERIAL_LOCKS: dict[str, threading.Lock] = {}
_RUN_COUNTER = [0]


def _next_run_id() -> str:
    with _LOCK:
        _RUN_COUNTER[0] += 1
        return f"{_RUN_COUNTER[0]}:{time.time():.3f}"


def job_key(kind: str, month: int, window: str) -> str:
    """Stable job id: kind + month + window label."""
    return f"{kind}::{int(month)}::{window}"


def _now() -> float:
    return time.time()


def _snap(job: dict) -> dict:
    prog = dict(job.get("progress") or {})
    return {
        "key": job.get("key"),
        "run_id": job.get("run_id"),
        "status": job.get("status"),
        "phase": prog.get("phase", ""),
        "done": int(prog.get("done") or 0),
        "total": int(prog.get("total") or 0),
        "detail": str(prog.get("detail") or ""),
        "started_at": job.get("started_at"),
        "finished_at": job.get("finished_at"),
        "elapsed_s": round(_now() - float(job.get("started_at") or _now()), 1),
        "result": job.get("result") if job.get("status") == "done" else None,
        "error": job.get("error"),
    }


def _claimed_marker(key: str, run_id) -> str:
    return f"check_async_claimed::{key}::{run_id}"


def _is_claimed(state, key: str, run_id) -> bool:
    try:
        return bool(state.get(_claimed_marker(key, run_id)))
    except Exception:
        return False


def _prune_locked() -> None:
    if len(_JOBS) <= _MAX_JOBS:
        return
    now = _now()
    for key in list(_JOBS):
        job = _JOBS[key]
        if job.get("status") in ("done", "error") and (
                now - float(job.get("finished_at") or 0) > _JOB_TTL_S):
            _JOBS.pop(key, None)
    while len(_JOBS) > _MAX_JOBS:
        oldest = min(
            (j for j in _JOBS.values() if j.get("status") != "running"),
            key=lambda j: float(j.get("started_at") or 0),
            default=None)
        if oldest is None:
            break
        _JOBS.pop(oldest.get("key"), None)


def _snapshot_state(state) -> dict:
    try:
        return {k: state[k] for k in list(state.keys())}
    except Exception:
        try:
            return dict(state)
        except Exception:
            return {}


def _track_active_key(state, key: str) -> None:
    try:
        keys = state.get(ACTIVE_KEYS_STATE_KEY)
        if not isinstance(keys, list):
            keys = []
            state[ACTIVE_KEYS_STATE_KEY] = keys
        if key not in keys:
            keys.append(key)
        del keys[_MAX_JOBS:]
    except Exception:
        pass


def _untrack_active_key(state, key: str) -> None:
    try:
        keys = state.get(ACTIVE_KEYS_STATE_KEY)
        if isinstance(keys, list) and key in keys:
            keys.remove(key)
    except Exception:
        pass


def get_job(key: str) -> dict | None:
    """Snapshot of one job (copy), or None. Safe from any thread."""
    with _LOCK:
        job = _JOBS.get(key)
        return _snap(job) if job is not None else None


def any_job_running() -> bool:
    """True when any background check/precheck job is running now
    (process-wide). Used to defer the latest-28 refresh so it
    never contends with a live check job for Twelve credits."""
    with _LOCK:
        return any(j.get("status") == "running" for j in _JOBS.values())


def ensure_job(state, *, key: str, target, args=(), kwargs=None,
               restart_terminal: bool = False,
               restart_after_s: float = 0.0,
               serialize_key: str | None = None,
               force_refresh: bool = False) -> dict:
    """Start (or reuse) a background job. UI thread only.

    ``target(detached_state, *args, **kwargs)`` runs on a daemon
    thread; its return value (or error) lands in the job record.
    A running job is always reused. A finished job is NEVER
    discarded before this session claimed it — a restart
    (``restart_terminal`` or ``restart_after_s``) only happens
    after the session claimed the finished run, so a result can
    never be lost between finishing and claiming.
    ``serialize_key`` runs jobs sharing it under one lock (used
    for the precheck day log, a read-modify-write file).
    ``force_refresh`` plants ``force_signal_refresh`` in the
    detached state so the fetch layer bypasses its memo (the
    Refresh button path).
    """
    kwargs = dict(kwargs or {})
    with _LOCK:
        _prune_locked()
        job = _JOBS.get(key)
        if job is not None and job.get("status") == "running":
            _track_active_key(state, key)
            return _snap(job)
        if job is not None and job.get("status") in ("done", "error"):
            age = _now() - float(job.get("finished_at") or 0)
            claimed = _is_claimed(state, key, job.get("run_id"))
            restart = False
            if claimed:
                if restart_terminal:
                    restart = True
                elif float(restart_after_s or 0) > 0 \
                        and age > float(restart_after_s):
                    restart = True
            if not restart:
                _track_active_key(state, key)
                return _snap(job)
        detached = _snapshot_state(state)
        if force_refresh:
            try:
                detached["force_signal_refresh"] = True
            except Exception:
                pass
        progress = {"phase": "starting", "done": 0, "total": 0,
                    "detail": "", "updated_at": _now()}
        job = {"key": key, "run_id": _next_run_id(),
               "status": "running", "progress": progress,
               "started_at": _now(), "finished_at": None,
               "result": None, "error": None}
        _JOBS[key] = job
        _track_active_key(state, key)

        def _cb(phase, done, total, detail=""):
            with _LOCK:
                progress.update({
                    "phase": str(phase), "done": int(done),
                    "total": int(total), "detail": str(detail or ""),
                    "updated_at": _now()})

        try:
            detached[PROGRESS_STATE_KEY] = _cb
        except Exception:
            pass

        def _run():
            lock = None
            if serialize_key:
                with _LOCK:
                    lock = _SERIAL_LOCKS.setdefault(
                        serialize_key, threading.Lock())
            try:
                if lock is not None:
                    with lock:
                        res = target(detached, *args, **kwargs)
                else:
                    res = target(detached, *args, **kwargs)
                with _LOCK:
                    job["result"] = res
                    job["status"] = "done"
                    job["finished_at"] = _now()
                    progress.update({"phase": "done",
                                     "updated_at": _now()})
            except Exception as exc:  # never kills the thread pool
                with _LOCK:
                    job["error"] = f"{type(exc).__name__}: {exc}"
                    job["status"] = "error"
                    job["finished_at"] = _now()
                    progress.update({"phase": "error",
                                     "detail": str(exc)[:160],
                                     "updated_at": _now()})

        threading.Thread(target=_run, daemon=True,
                         name=f"check_async:{key}").start()
        return _snap(job)


def claim_result(state, key: str) -> dict | None:
    """UI thread only. Returns ``{"result": ..., "error": ...,
    "run_id": ...}`` when the job finished and this session has
    NOT claimed that run yet, else None. Claiming is two-step
    on purpose: the caller applies the result to session state
    FIRST, then calls ``mark_claimed(state, key, run_id)`` — so
    a failed apply never loses the result. The claim marker is
    per job RUN (not per key), so a later restart of the same
    window can still be claimed. Jobs finished more than an
    hour ago are never claimed (stale window)."""
    with _LOCK:
        job = _JOBS.get(key)
        if job is None or job.get("status") not in ("done", "error"):
            return None
        if _now() - float(job.get("finished_at") or 0) > _CLAIM_MAX_AGE_S:
            return None
        snap = _snap(job)
    try:
        if state.get(_claimed_marker(key, snap.get("run_id"))):
            return None
    except Exception:
        pass
    return {"result": snap.get("result"), "error": snap.get("error"),
            "run_id": snap.get("run_id")}


def mark_claimed(state, key: str, run_id=None) -> None:
    """UI thread only. Record that this session applied the
    given job run's result; also drops the key from the poll
    list. ``run_id`` comes from ``claim_result``."""
    try:
        if run_id is None:
            job = get_job(key)
            run_id = (job or {}).get("run_id")
        state[_claimed_marker(key, run_id)] = True
    except Exception:
        pass
    _untrack_active_key(state, key)


def progress_frac(job: dict | None) -> float | None:
    """0..1 progress within the current phase, or None."""
    if not job:
        return None
    try:
        total = int(job.get("total") or 0)
        done = int(job.get("done") or 0)
        if total > 0:
            return min(max(done / total, 0.0), 1.0)
    except Exception:
        pass
    return None


def progress_text(job: dict | None) -> str:
    """One human line: phase + counts + elapsed, e.g.
    ``Twelve M5 12/28 · 1m 05s``. Never raises."""
    if not job:
        return ""
    try:
        phase = str(job.get("phase") or "")
        label = {
            "starting": "Starting",
            "cache": "Reading stored candles",
            "twelve-M5": "Twelve M5",
            "twelve-M15": "Twelve M15",
            "twelve-H1": "Twelve H1",
            "m15": "Building M15",
            "h1": "Building H1",
            "evaluating": "Evaluating signals",
            "done": "Done",
            "error": "Error",
        }.get(phase, phase.replace("-", " ") or "Working")
        done = int(job.get("done") or 0)
        total = int(job.get("total") or 0)
        counts = f" {done}/{total}" if total > 0 else ""
        detail = str(job.get("detail") or "")
        if detail and phase.startswith("twelve-"):
            counts += f" · {detail}"
        secs = float(job.get("elapsed_s") or 0)
        if secs >= 60:
            elapsed = f"{int(secs // 60)}m {int(secs % 60):02d}s"
        else:
            elapsed = f"{int(secs)}s"
        return f"{label}{counts} · {elapsed}"
    except Exception:
        return "Working…"


def install_poll_refresh(state) -> bool:
    """UI thread only. While one of this session's jobs is still
    running (and younger than 15 min), install a 5-second
    autorefresh so progress moves and the finished signal
    appears without a click. The rerun fetches NOTHING — the
    render path only reads stored results — it only repaints.
    Returns True when polling was installed. Stops by itself
    when no job is running any more."""
    try:
        keys = state.get(ACTIVE_KEYS_STATE_KEY)
        if not isinstance(keys, list) or not keys:
            return False
        now = _now()
        active = False
        with _LOCK:
            for key in list(keys):
                job = _JOBS.get(key)
                if (job is not None and job.get("status") == "running"
                        and now - float(job.get("started_at") or 0)
                        < _POLL_MAX_AGE_S):
                    active = True
                    break
        if not active:
            return False
        from streamlit_autorefresh import st_autorefresh
        st_autorefresh(interval=_POLL_INTERVAL_MS, limit=None,
                       key="check_async_poll_20261201")
        return True
    except Exception:
        return False
