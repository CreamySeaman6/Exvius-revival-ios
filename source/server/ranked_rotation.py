"""Clash of Wills and Dark Visions: which season is on, for how long, and starting a season over when it
comes back (2026-12-01).

With EXVIUS_VORTEX_RANKED_ROTATION on (and EXVIUS_VORTEX_ROTATION off), the Vortex shows one Clash of Wills
and one Dark Visions season at a time, in Global's run order, looping forever (35 and 32 seasons). This module
picks that season. With no settings it gives exactly what `event_archive.weekly_events` gave before: season
(week number mod the season count), one week each.

  EXVIUS_CLASH_SEASON / EXVIUS_DV_SEASON   switch to this season: its place in Global's order (1-35 / 1-32)
                                           or its area id (e.g. 9507). It takes effect when the value
                                           changes, and the rotation carries on from it, so leaving it set is
                                           fine. Empty: no change.
  EXVIUS_CLASH_WEEKS / EXVIUS_DV_WEEKS     how many weeks each season lasts (default 1). "0" holds the current
                                           season until it is changed again.
  EXVIUS_RANKED_RESET=0                    keep a season's progress when it comes back (default: start over)

A changed setting takes effect from the current week: changing only WEEKS keeps the season that is on (and its
progress). The schedule is kept in <state>/ranked_rotation.json; deleting it goes back to the default schedule.

A *run* is one stretch of a season in the rotation, identified by the week it started. Each season's saved
progress (exvius_tfa / exvius_parade, per dungeon or area) is stamped with its run; progress from an earlier run
is cleared when the season is entered again (`renew`). Progress saved before this existed has no stamp: it is
kept for the season that was on when this file was first written, and cleared for the others.
"""
from __future__ import annotations

import json
import os
import threading
from datetime import timedelta

EVENTS = {"Clash of Wills": "CLASH", "Dark Visions": "DV"}
_LOCK = threading.Lock()


def reset_enabled() -> bool:
    return os.environ.get("EXVIUS_RANKED_RESET", "1").strip().lower() not in ("0", "off", "false", "no")


def active() -> bool:
    """True while the rotation in this module decides the Clash / Dark Visions seasons."""
    import event_archive

    return not event_archive.rotation_enabled() and event_archive.ranked_rotation_enabled()


def _config(name: str) -> dict:
    key = EVENTS[name]
    season = os.environ.get(f"EXVIUS_{key}_SEASON", "").strip()
    weeks = os.environ.get(f"EXVIUS_{key}_WEEKS", "").strip() or "1"
    try:
        weeks = str(max(0, int(weeks)))
    except ValueError:
        print(f"[ranked-rotation] EXVIUS_{key}_WEEKS={weeks!r} is not a number; using 1", flush=True)
        weeks = "1"
    return {"season": season, "weeks": weeks}


def runs(name: str, rows=None) -> list:
    """The event's seasons in Global's run order (the order the rotation goes through them)."""
    import event_archive

    rows = event_archive.events() if rows is None else rows
    out = [r for r in rows if r.get("windows") and r.get("name") == name]
    out.sort(key=lambda r: (min(first for first, _ in r["windows"]), int(r["area"])))
    return out


def _resolve(name: str, raw: str, seasons: list):
    """The index in `seasons` that a SEASON setting names, or None."""
    if not raw:
        return None
    areas = [str(r["area"]) for r in seasons]
    if raw in areas:
        return areas.index(raw)
    if raw.isdigit() and 1 <= int(raw) <= len(seasons):
        return int(raw) - 1
    print(f"[ranked-rotation] EXVIUS_{EVENTS[name]}_SEASON={raw!r} is not a {name} season "
          f"(1-{len(seasons)} or an area id); ignored", flush=True)
    return None


def _path() -> str:
    import data_paths

    return os.path.join(data_paths.STATE_DIR, "ranked_rotation.json")


def _load() -> dict:
    try:
        with open(_path(), encoding="utf8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _store(data: dict) -> None:
    path = _path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf8") as fh:
        json.dump(data, fh, indent=1, sort_keys=True)
    os.replace(tmp, path)


def _place(sched: dict, number: int, count: int) -> tuple[int, int, int | None]:
    """(season index, week the run started, weeks left including this one or None when held)."""
    weeks, anchor, start = int(sched["weeks"]), int(sched["anchor"]), int(sched["start"])
    if weeks == 0:
        return start % count, anchor, None
    k = max(0, number - anchor) // weeks
    run = anchor + k * weeks
    return (start + k) % count, run, run + weeks - number


def _schedule(name: str, seasons: list) -> dict:
    """The saved schedule for `name`, updated (from the real current week) when its settings changed."""
    import gacha_rotation

    cfg = _config(name)
    with _LOCK:
        data = _load()
        sched = data.get(name)
        if not isinstance(sched, dict) or not {"anchor", "start", "weeks"} <= sched.keys():
            # The schedule used before the settings existed: season (week mod count), one week each.
            now = gacha_rotation.week()[0]
            sched = {"anchor": 0, "start": 0, "weeks": 1, "season": "", "weeks_setting": "1",
                     "legacy": {"area": str(seasons[now % len(seasons)]["area"]), "run": now}}
            data[name] = sched
            changed = True
        else:
            changed = False
        if sched.get("season") != cfg["season"] or sched.get("weeks_setting") != cfg["weeks"]:
            now = gacha_rotation.week()[0]
            index, run, _ = _place(sched, now, len(seasons))
            target = _resolve(name, cfg["season"], seasons) if sched.get("season") != cfg["season"] else None
            if target is None or target == index:
                sched.update(anchor=run, start=index)      # same season, same run: progress stays
            else:
                sched.update(anchor=now, start=target)     # a new run of the chosen season, from this week
            sched.update(weeks=int(cfg["weeks"]), season=cfg["season"], weeks_setting=cfg["weeks"])
            changed = True
            print(f"[ranked-rotation] {name}: season {sched['start'] + 1} ({seasons[sched['start']]['area']}) "
                  f"from week {sched['anchor']}, {cfg['weeks']} week(s) each"
                  + (" (held)" if cfg["weeks"] == "0" else ""), flush=True)
        if changed:
            try:
                _store(data)
            except OSError as exc:
                print(f"[ranked-rotation] schedule not saved ({exc!r})", flush=True)
        return dict(sched)


def current(name: str, number: int | None = None, rows=None) -> dict | None:
    """{row, index, run, left} for the event's season in week `number` (default: this week), or None."""
    import gacha_rotation

    seasons = runs(name, rows)
    if not seasons:
        return None
    sched = _schedule(name, seasons)
    if number is None:
        number = gacha_rotation.week()[0]
    index, run, left = _place(sched, number, len(seasons))
    return {"row": seasons[index], "index": index, "run": run, "left": left, "count": len(seasons)}


def next_change(name: str):
    """When the event's current season ends (aware datetime in the rotation's zone), or None when held."""
    import gacha_rotation

    cur = current(name)
    if not cur or cur["left"] is None:
        return None
    nxt = gacha_rotation.week()[2] + timedelta(days=7 * (cur["left"] - 1))
    from datetime import datetime

    return datetime(nxt.year, nxt.month, nxt.day, nxt.hour, tzinfo=nxt.tzinfo)


def _event_of(area: str):
    import event_archive

    for row in event_archive.events():
        if row.get("windows") and str(row["area"]) == str(area) and row.get("name") in EVENTS:
            return row["name"]
    return None


def run_of(area) -> str | None:
    """The current run's id when `area` is the season on now, else None (rotation off, or another season)."""
    if not active():
        return None
    name = _event_of(str(area))
    cur = current(name) if name else None
    if not cur or str(cur["row"]["area"]) != str(area):
        return None
    return str(cur["run"])


def _legacy_ok(area: str, run: str) -> bool:
    name = _event_of(area)
    legacy = (_load().get(name) or {}).get("legacy") or {}
    return str(legacy.get("area")) == str(area) and str(legacy.get("run")) == str(run)


def ended(scope: dict, area) -> bool:
    """True when the run `scope` (one season's saved progress) belongs to is over: its season is not on now, or
    is on in a later run. False while the rotation is off."""
    if not isinstance(scope, dict) or not active():
        return False
    run = run_of(area)
    if run is None:
        return True
    stamp = scope.get("ranked_run")
    if stamp is None:
        return not _legacy_ok(str(area), run)
    return str(stamp) != run


def stale(scope: dict, area) -> bool:
    """True when `scope` is from an earlier run of a season that is on now (and is cleared on entry)."""
    return reset_enabled() and run_of(area) is not None and ended(scope, area)


def renew(scope: dict, area, keep=("seasons", "dungeon", "area")) -> bool:
    """Stamp `scope` with the current run; clear it first (keeping `keep`) when it is from an earlier run.

    Returns True when it was cleared. A scope with a mission in progress is left as it is until it ends."""
    run = run_of(area)
    if run is None or scope.get("active"):
        return False
    cleared = False
    progress = any(k not in keep and k != "ranked_run" for k in scope)
    if reset_enabled() and progress and stale(scope, area):
        kept = {k: scope[k] for k in keep if k in scope}
        scope.clear()
        scope.update(kept)
        cleared = True
    scope["ranked_run"] = run
    return cleared
