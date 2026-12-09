"""mirror_companions.py - your own strongest units offered as companions (local change, 2026-11-24).

The Companion list is the reinforcement list ffbe_friends.py serves. This module adds one stand-in
friend per unit: a copy of each of your highest-level units, with that unit's level, LB, NV+, Over-Level,
stat pots/doors, gear and abilities read live from the save. Each copy is its own "friend" (one unit per
friend row, the shape every other companion already has), so the rows reuse _reinforce_row unchanged.

    EXVIUS_MIRROR_COMPANIONS   how many units to offer (default 5; 0 turns it off)

Ranking: level, then Over-Level, NV+ and LB level. Guest units are skipped, and a unit you own several
copies of appears once (its best copy). Ids: friend 920000001.., which is clear of friends.yaml
(9000000xx) and the generated players (910000000+); the instance id is friend_id*10+1, which no roster
unit uses (roster ids are 13 digits).
"""
from __future__ import annotations

import os

ID_BASE = 920000000


def _count() -> int:
    try:
        return max(0, int(os.environ.get("EXVIUS_MIRROR_COMPANIONS", "5")))
    except ValueError:
        return 5


def _rank_key(u: dict):
    return (
        int(u.get("level") or 0),
        int(u.get("ex_lv") or 0),
        int(u.get("nv_ex_level") or 0),
        int(u.get("lb_level") or 0),
    )


def _picks(player) -> list:
    roster = [u for u in player.data.get("roster", []) if not int(u.get("guest") or 0)]
    roster.sort(key=_rank_key, reverse=True)
    seen, out = set(), []
    for u in roster:
        if u["master_id"] in seen:
            continue
        seen.add(u["master_id"])
        out.append(u)
        if len(out) >= _count():
            break
    return out


def _friend(index: int, u: dict, name: str, rank: int) -> dict | None:
    from ffbe_friends import _entry

    equip = u.get("equipment") or {}
    raw = {
        "display_name": name,
        "friend_id": ID_BASE + index,
        "rank": rank,
        "emblem_id": 0,
        "unit": {
            "master_id": u["master_id"],
            "level": u["level"],
            "lb_level": u.get("lb_level") or 0,
            "lb_exp": u.get("lb_exp") or 0,
            "nv_ex_level": u.get("nv_ex_level") or 0,
            "abilities": [str(m) for m in (u.get("materia") or [])],
            "equipment": [str(equip.get(str(s), equip.get(s, "0"))) for s in range(1, 7)],
        },
    }
    try:
        f = _entry(index - 1, raw)
    except ValueError as exc:
        print(f"[mirror] unit {u['master_id']} skipped ({exc})", flush=True)
        return None
    # The owned unit's extra stat columns, which a friends.yaml unit does not have.
    f["unit"]["stat_pots"] = list(u.get("stat_pots") or [0] * 6)
    f["unit"]["stat_doors"] = list(u.get("stat_doors") or [0] * 6)
    f["unit"]["exbonus_stats"] = list(u.get("exbonus_stats") or [0] * 6)
    f["unit"]["ex_lv"] = int(u.get("ex_lv") or 0)
    f["mirror"] = True
    return f


def mirror_friends(player) -> list:
    if player is None or _count() == 0:
        return []
    name = str(player.data.get("identity", {}).get("handle_name") or "You")[:12] + " (You)"
    rank = int(player.data.get("rank", {}).get("level") or 1)
    out = []
    for i, u in enumerate(_picks(player), start=1):
        f = _friend(i, u, name, rank)
        if f:
            out.append(f)
    return out


def by_id(player, friend_id) -> dict | None:
    target = str(friend_id)
    return next((f for f in mirror_friends(player) if str(f["friend_id"]) == target), None)
