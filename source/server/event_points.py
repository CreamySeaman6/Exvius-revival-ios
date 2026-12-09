"""Event Points for Series Events, paid on each clear (local change, 2026-11-28).

Series Events (e.g. Land Swarming with Omega Spawn) gave points per clear, and each point target paid a reward
from the game's own ladder (F_SEASON_EVENT_REWARD_MST, `pvS5A4kE` = the event). The client's Event Point
Rewards button never sends a request on this server (README, 2026-11-22: tabled), so no point was ever counted.
This module does it server-side, the way Dark Visions' point rewards already work (exvius_actions_modes
`_parade_complete`): a successful clear of a listed quest adds its points, times the party's unit bonus, and
every target reached is credited at once, with a mail saying what arrived.

    content/event_points.json        per event: points per quest, featured-unit and everyone-else bonus %
    EXVIUS_EVENT_POINTS=0            turns it off
    EXVIUS_EVENT_POINTS_MULTIPLIER   scales the points of each clear (default 1)

State: player.data["exvius_event_points"] = {"events": {event: {"points": n, "claimed": [reward row ids]}},
"last": [mission, attempt sequence]} -- paid once per loaded attempt, like event_currency.py.
"""
from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path

LEDGER = "exvius_event_points"


def enabled() -> bool:
    return os.environ.get("EXVIUS_EVENT_POINTS", "1").strip().lower() not in ("0", "off", "false", "no")


def multiplier() -> float:
    try:
        return max(0.0, float(os.environ.get("EXVIUS_EVENT_POINTS_MULTIPLIER", "1")))
    except ValueError:
        return 1.0


@lru_cache(maxsize=1)
def _events() -> dict:
    """mission id -> event entry."""
    path = Path(__file__).with_name("content") / "event_points.json"
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {str(mid): ev for ev in doc.get("events") or [] for mid in (ev.get("missions") or {})}


def _ladder(event) -> list:
    from player_state import _load_ndjson
    rows = _load_ndjson("F_SEASON_EVENT_REWARD_MST.ndjson", "rYGk3Q7t").values()
    return sorted((r for r in rows if str(r.get("pvS5A4kE")) == str(event)), key=lambda r: int(r["1UB3Hqfc"]))


def _series(master_id) -> str:
    """A unit id without its last two digits, so every form of a featured unit counts."""
    return str(master_id)[:-2]


def bonus_percent(ev, masters) -> int:
    featured = {_series(k): int(v) for k, v in (ev.get("featured_bonus") or {}).items()}
    other = int(ev.get("other_bonus") or 0)
    return sum(featured.get(_series(m), other) for m in masters if m)


def _party_masters(player, mid, plaintext) -> list:
    from ffbe_battle import mission_result_from
    roster = {str(u["instance_id"]): u for u in player.data.get("roster", [])}
    party = player.battle_party(mid)
    deck = next((d for d in party.get("decks", []) if str(d["id"]) == str(party.get("active_deck"))), {})
    masters = [str(roster[str(m["instance_id"])]["master_id"]) for m in deck.get("members", [])
               if str(m.get("instance_id")) in roster]
    helper = mission_result_from(plaintext).get("helper_master")
    if helper:
        masters.append(str(helper))
    return masters


def pay(spec, mid, plaintext):
    """Pipeline step (MissionEnd reply): add this clear's event points and credit every target reached."""
    from ffbe_config import RESULT_TAG
    from ffbe_state import State
    player = State.player
    ev = _events().get(str(mid)) if enabled() else None
    if (ev is None or player is None or player.mode == "frozen" or not isinstance(spec, dict)
            or RESULT_TAG not in spec):
        return spec
    from first_clear import _succeeded
    attempt = player.data.get("exvius_repeat", {}).get("attempt", {})
    if attempt.get("mid") != str(mid):
        attempt = {}
    mark = [str(mid), attempt.get("sequence")]
    led = player.data.setdefault(LEDGER, {})
    if led.get("last") == mark or not _succeeded(player, str(mid), plaintext):
        return spec
    base = int(ev["missions"][str(mid)])
    bonus = bonus_percent(ev, _party_masters(player, mid, plaintext))
    gained = max(1, round(base * (100 + bonus) / 100 * multiplier()))
    event = str(ev["event"])
    state = led.setdefault("events", {}).setdefault(event, {"points": 0, "claimed": []})
    state["points"] = int(state.get("points") or 0) + gained
    led["last"] = mark
    from exvius_rewards import parse
    awarded, lines = [], []
    for row in _ladder(event):
        key = str(row["rYGk3Q7t"])
        if int(row["1UB3Hqfc"]) > state["points"] or key in state["claimed"]:
            continue
        try:
            items = parse(row["dX6cor8j"])
            granted = player._grant_items(items)
        except Exception as exc:  # noqa: BLE001 -- one bad row must not lose the clear's points
            print(f"event-points: {event} target {row['1UB3Hqfc']} not credited ({exc!r})", flush=True)
            continue
        if granted != items:
            print(f"event-points: {event} target {row['1UB3Hqfc']} only partly credited", flush=True)
        state["claimed"].append(key)
        awarded.extend(items)
        lines.append(format(int(row["1UB3Hqfc"]), ","))
    player.dirty = True
    State.state_dirty = True
    print(f"event-points: mission {mid} +{gained} ({base} base, +{bonus}% units) -> {state['points']} "
          f"({ev.get('name')}); targets reached: {', '.join(lines) or 'none'}", flush=True)
    if awarded:
        nxt = next((int(r["1UB3Hqfc"]) for r in _ladder(event) if int(r["1UB3Hqfc"]) > state["points"]), None)
        player.deliver_mail(
            f"{ev.get('name')}: Point Rewards", [],
            message=(f"Event points: {state['points']:,}. Rewards for {', '.join(lines)} points have been added "
                     f"to your inventory." + (f" Next target: {nxt:,} points." if nxt else "")))
    return spec
