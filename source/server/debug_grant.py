"""Operator convenience ops for a self-hosted save: grant items/tickets on demand and flush every dated
replay mail right now, instead of waiting on drops or on the replay's calendar.

Local-access-only HTTP actions (see capture_server.py's `/__exvius/...` family, same trust boundary as
`new-game`): no game client ever calls these, so they carry no MST/shipped-data dependency beyond
`F_TICKET_MST` (for `grant-tickets`' group lookup).

  grant-items        [(item_type, item_id, count), ...]  -> PlayerState.grant_item per row
  grant-tickets      (ticket_group_id, count)             -> PlayerState.grant_ticket_group
  grant-gil          (amount)                             -> PlayerState.add_currency("gil", ...)
  grant-units        (master_id, count)                   -> PlayerState.grant_unit per copy (roster; same
                                                              primitive as a unit reward/summon result --
                                                              e.g. King Metal Minituar, master_id 900020401)
  grant-vision-card  (vc_id, count, level)                 -> PlayerState._grant_items, kind 27 (its own
                                                              instance-id bookkeeping; NOT grant_item)
  grant-series-points (door_id, count)                      -> PlayerState._grant_items, kind 28 (EX points
                                                              into a SPECIFIC unit's own power-up bank;
                                                              NOT a bag item at all -- see series_point_award
                                                              in exvius_actions_shops.py. The only ids this
                                                              server recognizes are the 18 rows in
                                                              content/series_point_rewards.json: 6 stat
                                                              "Doors" each for Y'shtola the Sorceress, Hero
                                                              and Kira.)
  grant-trust        (instance_id, amount, channel)        -> PlayerState.gain_trust (1000 = 100%; channel
                                                              0 = normal trust, 1 = NV/super trust on a 7-star
                                                              unit). The real "set a unit's trust" path --
                                                              capped at that unit's own requirement, and
                                                              automatically grants its Trust Master reward
                                                              once 100% is reached, same as a real quest-clear
                                                              trust gain or trust fusion would.
  flush-mail         ()                                    -> every content/replay_mails.json entry
                                                              delivered now, ignoring the replay's date gate.
                                                              REPEATABLE: each run is a fresh, receivable
                                                              copy (its own mailbox id), and does not touch
                                                              the real schedule's own ledger -- run it as
                                                              many times as you want.

All eight persist the save immediately (`State.player.save`), same as `new-game`/`convert-test`, since there
is no later request in this flow that would otherwise trigger `save_state()`.
"""

from __future__ import annotations


def grant_items(state, state_file, rows: list) -> dict:
    """`rows`: [[item_type, item_id, count], ...]. Returns the new count for each row, in order.

    Type 21 (equipment) is routed to `PlayerState.grant_equipment` (`inventory.equipment`), NOT the generic
    bag `grant_item` uses: an equip id dropped into the bag is owned-but-invisible on the Equipment screen
    (see player_state.py's `_grant_items` docstring, "EQUIP goes to inventory.equipment, NOT the generic
    bag"). Every other type still goes through `grant_item` as before."""
    player = state.player
    if player is None:
        raise ValueError("No save loaded.")
    if not isinstance(rows, list) or not rows:
        raise ValueError(
            'Expected a non-empty "items" list of [item_type, item_id, count].'
        )
    granted = []
    for row in rows:
        if not (isinstance(row, (list, tuple)) and len(row) == 3):
            raise ValueError(f"Bad row {row!r}; expected [item_type, item_id, count].")
        item_type, item_id, count = row
        item_type, item_id, count = int(item_type), int(item_id), int(count)
        if count <= 0:
            raise ValueError(f"Row {row!r}: count must be positive.")
        if item_type == 21:
            new_count = player.grant_equipment(item_id, count)
        else:
            new_count = player.grant_item(item_type, item_id, count)
        granted.append(
            {
                "item_type": item_type,
                "item_id": item_id,
                "added": count,
                "new_count": new_count,
            }
        )
    if not player.save(str(state_file)):
        raise OSError("The save could not be written.")
    state.state_dirty = False
    return {"granted": granted}


def grant_tickets(state, state_file, group_id, count: int) -> dict:
    player = state.player
    if player is None:
        raise ValueError("No save loaded.")
    count = int(count)
    if count <= 0:
        raise ValueError("count must be positive.")
    granted_rows = player.grant_ticket_group(group_id, count)
    if not granted_rows:
        raise ValueError(
            f"Ticket group {group_id!r} is empty or unknown (check F_TICKET_MST.zF6QIY2r)."
        )
    if not player.save(str(state_file)):
        raise OSError("The save could not be written.")
    state.state_dirty = False
    return {
        "ticket_group_id": str(group_id),
        "ticket_rows_granted": granted_rows,
        "count_each": count,
    }


def grant_gil(state, state_file, amount: int) -> dict:
    """Credit `amount` Gil directly (not routed through `gil_economy.earned`: a direct grant, not something
    "earned" by playing, same policy as a Shop sale)."""
    player = state.player
    if player is None:
        raise ValueError("No save loaded.")
    amount = int(amount)
    if amount <= 0:
        raise ValueError("amount must be positive.")
    before = int(player.currencies.get("gil", 0))
    new_total = player.add_currency("gil", amount)
    if new_total == before:
        raise ValueError("Gil could not be credited (frozen save?).")
    if not player.save(str(state_file)):
        raise OSError("The save could not be written.")
    state.state_dirty = False
    return {"added": amount, "new_total": new_total}


def grant_units(state, state_file, master_id, count: int = 1) -> dict:
    """`count` copies of a unit (same primitive `_grant_reward_units`/a real unit reward uses). Works for
    King Metal Minituar (900020401) and any other F_UNIT_MST id exactly like a normal 5-star summon."""
    player = state.player
    if player is None:
        raise ValueError("No save loaded.")
    count = int(count)
    if count <= 0:
        raise ValueError("count must be positive.")
    from player_state import unit_mst

    master_id = str(master_id)
    if unit_mst(master_id) is None:
        raise ValueError(f"{master_id!r} is not an F_UNIT_MST id.")
    granted = []
    for _ in range(count):
        unit = player.grant_unit(master_id)
        if unit is None:
            break
        granted.append(unit["instance_id"])
    if not granted:
        raise ValueError("No copies were granted (frozen save?).")
    if not player.save(str(state_file)):
        raise OSError("The save could not be written.")
    state.state_dirty = False
    return {
        "master_id": master_id,
        "instance_ids": granted,
        "requested": count,
        "granted": len(granted),
    }


def grant_vision_card(state, state_file, vc_id, count: int = 1, level: int = 1) -> dict:
    """`count` copies of a Vision Card at `level`, via `PlayerState._grant_items` (kind 27) -- its own
    instance-id bookkeeping, NOT `grant_item`'s bag path."""
    player = state.player
    if player is None:
        raise ValueError("No save loaded.")
    count, level = int(count), int(level)
    if count <= 0:
        raise ValueError("count must be positive.")
    row = {"kind": 27, "id": int(vc_id), "count": count, "level": level}
    if not player._can_credit(row):
        raise ValueError(
            f"{vc_id!r} is not a valid F_VISION_CARD_MST id, or level {level} exceeds its cap."
        )
    before = len(player.data.get("vision_cards") or [])
    projected = player._grant_items([row])
    if not projected:
        raise ValueError("No copies were granted (frozen save?).")
    after = player.data.get("vision_cards") or []
    new_rows = after[before:]
    if not player.save(str(state_file)):
        raise OSError("The save could not be written.")
    state.state_dirty = False
    return {
        "vc_id": str(vc_id),
        "level": level,
        "granted": len(new_rows),
        "user_vc_ids": [r["user_vc_id"] for r in new_rows],
    }


def grant_series_points(state, state_file, door_id, count: int = 1) -> dict:
    """`count` copies of a "Door" reward (kind 28), via `PlayerState._grant_items` -- credits EX points into
    the SPECIFIC unit's own power-up bank `series_point_award` (exvius_actions_shops.py) names for `door_id`,
    not a bag item. `door_id` must be a row in content/series_point_rewards.json (the only ids this server
    recognizes: Y'shtola/Hero/Kira's HP/MP/ATK/DEF/MAG/SPR Doors)."""
    player = state.player
    if player is None:
        raise ValueError("No save loaded.")
    count = int(count)
    if count <= 0:
        raise ValueError("count must be positive.")
    row = {"kind": 28, "id": int(door_id), "count": count}
    if not player._can_credit(row):
        raise ValueError(
            f"{door_id!r} is not a known series-points door id "
            f"(check content/series_point_rewards.json)."
        )
    before = dict(
        player.data.get("exvius_unit_points", {}).get("banks", {}).get("0", {})
    )
    projected = player._grant_items([row])
    if not projected:
        raise ValueError("No points were granted (frozen save?).")
    after = player.data.get("exvius_unit_points", {}).get("banks", {}).get("0", {})
    changed = {
        token: after[token] for token in after if after.get(token) != before.get(token)
    }
    if not player.save(str(state_file)):
        raise OSError("The save could not be written.")
    state.state_dirty = False
    return {"door_id": str(door_id), "count": count, "bank_changes": changed}


def grant_trust(state, state_file, instance_id, amount: int, channel: int = 0) -> dict:
    """Add `amount` trust points (1000 = 100%) to one roster unit, via `PlayerState.gain_trust` -- the same
    path a quest-clear trust gain or trust fusion uses. `channel` 0 = normal trust, 1 = NV/super trust (only
    meaningful on a 7-star unit). Capped at the unit's own requirement; automatically grants its Trust
    Master reward once 100% is reached (exactly once, same de-dup key fusion/quest-clear trust use)."""
    player = state.player
    if player is None:
        raise ValueError("No save loaded.")
    amount, channel = int(amount), int(channel)
    if amount <= 0:
        raise ValueError("amount must be positive.")
    if channel not in (0, 1):
        raise ValueError("channel must be 0 (normal trust) or 1 (NV/super trust).")
    unit = player.roster_row(instance_id)
    if unit is None:
        raise ValueError(
            f"{instance_id!r} is not a unit on this save's roster "
            f"(use the instance_id from the Unit list, not a master_id)."
        )
    target, _ = player._unit_trust_info(unit, channel)
    requirement = target[3] if target else None
    result = player.gain_trust(instance_id, amount, channel)
    if result is None:
        raise ValueError(
            f"No trust was gained for {instance_id!r} (already at master, frozen save, "
            f"a Trust Moogle, or this unit has no trust channel {channel})."
        )
    before, after, rewards = result
    if not player.save(str(state_file)):
        raise OSError("The save could not be written.")
    state.state_dirty = False
    return {
        "instance_id": str(instance_id),
        "channel": channel,
        "before": before,
        "after": after,
        "requirement": requirement,
        "mastered": requirement is not None and after >= requirement,
        "trust_master_rewards": rewards,
    }


def flush_mail(state, state_file) -> dict:
    """Deliver every `content/replay_mails.json` entry right now, ignoring the replay's `due()` date gate
    (replay_mails.deliver only sends mail whose Global date the replay clock has reached).

    REPEATABLE BY DESIGN (operator's request, 2026-11-17): unlike `replay_mails.deliver`, this does NOT
    touch `player.data['replay_mails']` (the real schedule's own "already sent" ledger) and does NOT reuse
    a mail's real id -- each mail is delivered under a fresh auto-assigned id (`deliver_mail`'s default),
    so `deliver_mail`'s per-mail-id idempotency never blocks a re-run: running this again hands you a brand
    new, receivable copy of every mail and its items, same as the first run. Because the real ledger is
    untouched, the normal scheduled delivery is unaffected -- a mail here is a bonus copy, not a substitute
    for the one the replay clock will still send (under its own real id) once it reaches that date."""
    player = state.player
    if player is None:
        raise ValueError("No save loaded.")
    import replay_mails

    delivered = []
    try:
        import replay

        start = replay.start_date()
    except Exception:  # noqa: BLE001 -- no replay config: by_days mails get 0 items, fixed-item mails still work
        from datetime import date

        start = date(2016, 12, 16)
    for mail in replay_mails.mails():
        items = replay_mails.items_for(mail, start)
        if not items:
            continue
        entry = player.deliver_mail(
            mail["title"],
            items,
            message=mail.get("message", ""),
            icon_type=2,
            attach_type=1,
        )
        delivered.append(
            {
                "id": mail["id"],
                "mailbox_id": entry["mail_id"] if entry else None,
                "date": mail["date"],
                "title": mail["title"],
                "items": items,
            }
        )
    player.dirty = True
    if not player.save(str(state_file)):
        raise OSError("The save could not be written.")
    state.state_dirty = False
    return {"delivered": delivered}
