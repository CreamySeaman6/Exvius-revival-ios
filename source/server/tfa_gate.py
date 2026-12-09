"""Clash of Wills tiles open on the stock iPhone app (experiment, 2026-12-01).

Why the tile did nothing. Tapping a Vortex tile runs `GateScene::touchEnded` (GL libgame 0x219a2a0). For a
Clash of Wills area (`GateScene::isTFA`) it takes the area's first in-session dungeon
(`GateUtil::getInSessionDungeonList(area, 1, 0)`, 0x219ac88) and compares that dungeon's id (+0x24) with
`TfaEventInfo::shared()` +0x124 (0x219b000-0x219b014). Only when they match does it call
`changeSceneWithSceneID(940000)`, the Clash of Wills top screen, whose own requests (TfaEntry, ...) this
server already answers. Otherwise it returns: the tile lights up and nothing is sent.

`TfaEventInfo` +0x124 is written only by `TfaEventInfo::setDungeonId` (0x1dd8a0c), called from
`TfaEventInfoResponse::readParam` (0x193d8d8) for the key `U9iHsau3` of the response group `L6XRZb0z`. This
server never sent that group before the tap, so the stored id stayed 0. The Android fork gets past it by
injecting the group from its own code at tap time (exvius-offline `summon_menu.js`, `prepareMode`); the iPhone
app can't run injected code, so this step sends the same row on the reply the phone gets when it opens the
Vortex (`RoutineEventUpdateRequest`).

The row is the one the server's own Clash of Wills handlers use (`exvius_fortuna.ensure`): the player's saved
row for that dungeon when there is one, otherwise a fresh row built on a scratch dict (nothing is saved).
`TfaEventInfo` is ONE record, so only one Clash of Wills tile can open per reply: the first Clash of Wills
event of this week's Vortex (`event_archive.weekly_events`). With `EXVIUS_VORTEX_RANKED_ROTATION=1` that is
the only Clash tile shown.

  EXVIUS_TFA_GATE=0                 turns it off
  EXVIUS_TFA_GATE_CARRIERS=a,b      request ids whose replies carry the row (default 4kA1Ne05,
                                    RoutineEventUpdateRequest)
"""
from __future__ import annotations

import os
from copy import deepcopy

TAG = "L6XRZb0z"   # TfaEventInfoResponse


def enabled():
    return os.environ.get("EXVIUS_TFA_GATE", "1").strip().lower() not in ("0", "off", "false", "no")


def carriers():
    raw = os.environ.get("EXVIUS_TFA_GATE_CARRIERS", "")
    return tuple(x.strip() for x in raw.split(",") if x.strip()) or ("4kA1Ne05",)


def _tfa_dungeon():
    """(area, dungeon) of the first Clash of Wills event open in this week's Vortex, or None."""
    import event_archive
    from exvius_fortuna import missions

    for row in event_archive.weekly_events():
        if row.get("native_mode") != "tfa":
            continue
        for did in row.get("dungeons") or []:
            if missions(did):
                return str(row["area"]), str(did)
    return None


def _event_row(player, did):
    from exvius_fortuna import ensure, missions

    saved = (player.data.get("exvius_tfa") or {}) if player is not None else {}
    import ranked_rotation

    area = str(missions(did)[0]["uv60hgDW"])
    for scope in [saved] + list((saved.get("seasons") or {}).values()):
        if ranked_rotation.stale(scope, area):
            continue   # an earlier run of this season: it starts over when entered
        for row in (scope.get("groups") or {}).get(TAG, []):
            if str(row.get("U9iHsau3")) == did:
                return deepcopy(row)
    return ensure({}, did)   # a scratch dict: builds the row without touching the save


BANNER_SCHEDULE_TAG = "jBL5XNf6"   # BannerScheduleMstResponse: fSxqkF10 banner, VjJQ51uG / m8ivD4NX window
REWARD_BANNER_TYPE = "52"          # TfaUtil::getMostRecentlyActiveRewardBannerMst = getActiveBannerMst(0x34, 1)


def _clash_banners():
    """{dungeon id: (banner id, SumallyId)} for the Clash of Wills reward banners of F_BANNER_MST.

    Each type-52 row names its dungeon (`MST_DUNGEONS_NAME_<dungeon>`); its URL is
    `.../statics/bahamut_raid.php?SumallyId=<n>`."""
    from urllib.parse import parse_qs, urlsplit
    from player_state import _load_ndjson

    out = {}
    for row in _load_ndjson("F_BANNER_MST.ndjson")["__rows__"]:
        if str(row.get("w2A76noc")) != REWARD_BANNER_TYPE:
            continue
        name = str(row.get("G4L0YIB2", ""))
        if not name.startswith("MST_DUNGEONS_NAME_"):
            continue
        sumally = parse_qs(urlsplit(str(row.get("1X65WPLU", ""))).query).get("SumallyId", [""])[0]
        out[name.rsplit("_", 1)[-1]] = (str(row["fSxqkF10"]), sumally)
    return out


def is_clash_rewards_url(path, query):
    """The stock app's Clash of Wills Rewards WebView: the type-52 banner's own URL (Raid reward banners
    share the same `bahamut_raid.php`, so only a Clash SumallyId counts)."""
    if not enabled() or not path.endswith("/statics/bahamut_raid.php"):
        return False
    from urllib.parse import parse_qs

    sumally = parse_qs(query).get("SumallyId", [""])[0]
    try:
        return bool(sumally) and sumally in {s for _, s in _clash_banners().values()}
    except Exception:
        return False


def serve_banner(spec, reply_id, state):
    """Schedule this week's Clash reward banner, so the Rewards WebView has a URL.

    `TfaRewardsViewScene` loads `BannerMst::getUrl()` of `getActiveBannerMst(52, 1)` (0x249bb6c via
    TfaUtil 0x1a25358); a banner is active only with a `BannerScheduleMst` row whose window holds now
    (`BannerScheduleMst::getBannerSchedule`, read from `jBL5XNf6`). No row -> empty URL -> the WebView's
    "unable to load the page". The list is replaced on every arrival, so the row is APPENDED to the rows
    already on the reply, on the same carriers that serve the Raid reward schedules (EVENT_GATE_CARRIERS)."""
    from ffbe_config import EVENT_GATE_CARRIERS

    if not enabled() or reply_id not in EVENT_GATE_CARRIERS or state.player is None:
        return spec
    from ffbe_state import _note

    try:
        pick = _tfa_dungeon()
        if pick is None:
            return spec
        area, did = pick
        banner = _clash_banners().get(did)
        if banner is None:
            return spec
        row = _event_row(state.player, did)
    except Exception as exc:
        _note(f"tfa_gate: banner skipped ({exc})")
        return spec
    bid = banner[0]
    out = dict(spec or {})
    rows = [dict(r) for r in (out.get(BANNER_SCHEDULE_TAG) or []) if str(r.get("fSxqkF10")) != bid]
    rows.append({"fSxqkF10": bid,
                 "VjJQ51uG": row.get("VjJQ51uG", "2020-01-01 00:00:00"),
                 "m8ivD4NX": row.get("m8ivD4NX", "2037-12-31 23:59:59")})
    out[BANNER_SCHEDULE_TAG] = rows
    _note(f"tfa_gate: reward banner {bid} (SumallyId={banner[1]}) for dungeon {did} on {reply_id}")
    return out


GATE_TAG = "0xkoNP8U"   # SpDungeonCondMstResponse; A5efbo71 = getBannerBg, the Clash top screen's boss picture

# The boss art the game itself ships for each Clash of Wills area: `wave_<boss>.png` in
# common_lang/sd/area/wave1_common.cpk (group `wave`, which TfaTopScene::loadFiles binds), 640x258 on the
# Clash arena backdrop. Matched by the missions' names (`TFA 30: Yeti Tier 1`); the four marked ? by
# elimination (the four Clash-arena pictures left over, by look).
BOSS_ART = {
    "7100": "wave_empressfragment.png",   # Morgana ?
    "7101": "wave_Osta.png",
    "7102": "wave_TFAKyros.png",
    "7103": "wave_Morturrim.png",
    "7104": "wave_Treshen.png",
    "9500": "wave_Arboralis.png",
    "9501": "wave_TFANian.png",
    "9502": "wave_TFAEggsterminator.png",
    "9503": "wave_Delphine.png",          # Aldhibah ?
    "9504": "wave_DreamWraith.png",
    "9505": "wave_Shenmon.png",
    "9506": "wave_ProtoDragon.png",
    "9507": "wave_Janhasvara.png",        # Manticore
    "9508": "wave_Raxolotl.png",          # Amphibian
    "9509": "wave_Kappa.png",
    "9510": "wave_DeathGolem.png",
    "9511": "wave_Doll.png",
    "9512": "wave_Gingerbread.png",
    "9513": "wave_Hare.png",
    "9514": "wave_Moth.png",              # Selachimoth
    "9515": "wave_Shogun.png",
    "9516": "wave_Moon.png",              # Mimikres ?
    "9517": "wave_Wolf.png",
    "9518": "wave_Swordswoman.png",       # Eithne
    "9519": "wave_Harpy.png",
    "9520": "wave_MetalDragon.png",       # Mecha Osta ?
    "9521": "wave_Songstress.png",
    "9522": "wave_Inugami.png",
    "9523": "wave_Warmachine.png",
    "9524": "wave_Yeti.png",
    "9525": "wave_Shinobi.png",
    "9526": "wave_SunDragon.png",
    "9527": "wave_seaSerpent.png",        # Sea Hydra
    "9528": "wave_Centaur.png",
    "9529": "wave_Deity.png",
}


def boss_art_enabled():
    return enabled() and os.environ.get("EXVIUS_TFA_BOSS_ART", "1").strip().lower() not in ("0", "off", "false", "no")


def serve_boss_art(spec, reply_id, state):
    """Each Clash area's gate row gets its boss picture as `A5efbo71` (the Clash top screen's background).

    serve_event_gate gives every area the archive's banner there, which for Clash is the generic
    `event_clash_of_wills.png`; the tile itself keeps that (4yT7FUqj). Only rows already on the reply change."""
    if not boss_art_enabled() or not isinstance(spec, dict) or not spec.get(GATE_TAG):
        return spec
    rows, changed = [], 0
    for r in spec[GATE_TAG]:
        art = BOSS_ART.get(str(r.get("uv60hgDW"))) if isinstance(r, dict) else None
        if art and r.get("A5efbo71") != art:
            r = dict(r, A5efbo71=art)
            changed += 1
        rows.append(r)
    if not changed:
        return spec
    from ffbe_state import _note

    out = dict(spec)
    out[GATE_TAG] = rows
    _note(f"tfa_gate: boss art on {changed} Clash gate row(s) on {reply_id}")
    return out


def week_end_enabled():
    return os.environ.get("EXVIUS_RANKED_WEEK_END", "1").strip().lower() not in ("0", "off", "false", "no")


def serve_week_end(spec, reply_id, state):
    """This week's Clash of Wills and Dark Visions tiles end when the weekly rotation moves on.

    The Clash top screen's countdown is the gate row's end time (`TfaTopScene::setTimeLeftValueLabel` 0x24a20e8:
    scene +0x628 = `SpDungeonCondMst` +0x60 - now; +0x60 is `m8ivD4NX`, SpDungeonCondMstResponse::readParam
    0x194dc48). Every gate row carries EVENT_GATE_WINDOW_END (2100), which the phone shows as 3659 days.
    Only the ranked events' rows change (event_archive rows with `windows`: Clash of Wills, Dark Visions), and
    only while EXVIUS_VORTEX_RANKED_ROTATION moves them weekly with the rest of the Vortex rotation off; every
    other tile keeps its open-ended window. The end is the rotation's next change, in UTC like the other dates.
    The reward window (V48um7Jw) is left alone.

      EXVIUS_RANKED_WEEK_END=0   turns it off
    """
    if not week_end_enabled() or not isinstance(spec, dict) or not spec.get(GATE_TAG):
        return spec
    import event_archive

    if event_archive.rotation_enabled() or not event_archive.ranked_rotation_enabled():
        return spec
    try:
        from datetime import timezone
        import gacha_rotation

        import ranked_rotation

        ends = {}
        for name in ranked_rotation.EVENTS:
            cur, nxt = ranked_rotation.current(name), ranked_rotation.next_change(name)
            if cur and nxt:   # a held season (WEEKS=0) keeps its open-ended window
                ends[str(cur["row"]["area"])] = nxt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    except Exception as exc:  # noqa: BLE001 -- the tiles keep their open-ended window
        from ffbe_state import _note
        _note(f"tfa_gate: week end skipped ({exc})")
        return spec
    rows, changed = [], 0
    for r in spec[GATE_TAG]:
        end = ends.get(str(r.get("uv60hgDW"))) if isinstance(r, dict) else None
        if end and r.get("m8ivD4NX") != end:
            r = dict(r, m8ivD4NX=end)
            changed += 1
        rows.append(r)
    if not changed:
        return spec
    from ffbe_state import _note

    out = dict(spec)
    out[GATE_TAG] = rows
    _note(f"tfa_gate: {changed} Clash/Dark Visions gate row(s) end {sorted(set(ends.values()))} UTC on {reply_id}")
    return out


def serve(spec, reply_id, state):
    if not enabled() or reply_id not in carriers() or state.player is None:
        return spec
    from ffbe_state import _note

    try:
        pick = _tfa_dungeon()
        if pick is None:
            return spec
        area, did = pick
        row = _event_row(state.player, did)
    except Exception as exc:   # never break the Vortex reply over this
        _note(f"tfa_gate: skipped ({exc})")
        return spec
    out = dict(spec or {})
    out[TAG] = [row]
    _note(f"tfa_gate: {TAG} dungeon={did} area={area} season={row.get('pvS5A4kE')} on {reply_id}")
    return out


PARADE_TAG = "gXrD1h58"   # ParadeEventInfoResponse


def parade_enabled():
    return os.environ.get("EXVIUS_PARADE_GATE", "1").strip().lower() not in ("0", "off", "false", "no")


def serve_parade(spec, reply_id, state):
    """Dark Visions tiles open on the stock iPhone app (2026-12-01).

    Same cause as Clash of Wills. For a Dark Visions area `GateScene::touchEnded` (GL 0x219abb4) looks the area up
    in `ParadeEventInfoList` (`getObjectWithAreaId`, area at +0xf4 = `uv60hgDW`) and returns when there is no
    row; only then does it check `ParadeUtil::isAvailableToEnter` (team rank >= PARADE_OPEN_TEAM_LV, 4), copy
    the row's `RdV4nK8w` (+0xf8) to UserState +0x224 and open `ParadeEntryScene`. The list is filled only by
    `ParadeEventInfoResponse` (gXrD1h58), which this server sent only after entry; the Android fork injects the
    row at tap time (exvius-offline summon_menu.js `enterMode`). This step sends the Dark Visions areas open in
    this week's Vortex on the Vortex reply, built as the entry handler builds it (`parade_event_row`).

      EXVIUS_PARADE_GATE=0   turns it off
    """
    if not parade_enabled() or reply_id not in carriers() or state.player is None:
        return spec
    from ffbe_state import _note

    try:
        import event_archive
        from exvius_actions_modes import parade_event_row

        areas = [str(r["area"]) for r in event_archive.weekly_events()
                 if r.get("native_mode") == "parade" and r.get("name") == "Dark Visions"]
        rows = [parade_event_row(a) for a in areas]
    except Exception as exc:   # never break the Vortex reply over this
        _note(f"tfa_gate: parade skipped ({exc})")
        return spec
    if not rows:
        return spec
    out = dict(spec or {})
    out[PARADE_TAG] = rows
    _note(f"tfa_gate: {PARADE_TAG} area(s) {','.join(areas)} on {reply_id}")
    return out


PARADE_REWARD_BANNER_TYPE = "14"   # ParadeUtil::getBannerMst (GL 0x1a6ffe0): type 0x1c when RdV4nK8w == 2, else 0xe


def _parade_banners():
    """{banner id: SumallyId} of the Dark Visions point-reward banners (type 14) in F_BANNER_MST."""
    from urllib.parse import parse_qs, urlsplit
    from player_state import _load_ndjson

    out = {}
    for row in _load_ndjson("F_BANNER_MST.ndjson")["__rows__"]:
        if str(row.get("w2A76noc")) == PARADE_REWARD_BANNER_TYPE:
            out[str(row["fSxqkF10"])] = parse_qs(urlsplit(str(row.get("1X65WPLU", ""))).query).get("SumallyId", [""])[0]
    return out


def is_parade_rewards_url(path, query):
    """The stock app's Dark Visions Rewards WebView: a type-14 banner's `bahamut_raid.php?SumallyId=` URL."""
    if not parade_enabled() or not path.endswith("/statics/bahamut_raid.php"):
        return False
    from urllib.parse import parse_qs

    sumally = parse_qs(query).get("SumallyId", [""])[0]
    try:
        clash = {s for _, s in _clash_banners().values()}
        return bool(sumally) and sumally not in clash and sumally in set(_parade_banners().values())
    except Exception:
        return False


def is_parade_howto_url(path):
    return parade_enabled() and path.endswith("/statics/parade_top.php")


def serve_parade_banner(spec, reply_id, state):
    """Schedule one Dark Visions reward banner, so the Rewards button has a URL (2026-12-01).

    `ParadeRewardScene` is built on `ParadeUtil::getBannerMst()`: the first banner of type 14 (the area's
    `RdV4nK8w` is 1) whose `BannerScheduleMst` window holds now. With none it returns null and the button
    fails with a Network Error before any request. The lowest type-14 banner is scheduled for the time the
    Dark Visions season is open; its URL is answered with the server's own reward page (capture_server)."""
    from ffbe_config import EVENT_GATE_CARRIERS

    if not parade_enabled() or reply_id not in EVENT_GATE_CARRIERS or state.player is None:
        return spec
    from ffbe_state import _note

    try:
        import event_archive
        from exvius_actions_modes import parade_event_row

        areas = [str(r["area"]) for r in event_archive.weekly_events()
                 if r.get("native_mode") == "parade" and r.get("name") == "Dark Visions"]
        banners = _parade_banners()
        if not areas or not banners:
            return spec
        bid = min(banners, key=int)
        end = parade_event_row(areas[0])["m8ivD4NX"]
    except Exception as exc:
        _note(f"tfa_gate: parade banner skipped ({exc})")
        return spec
    out = dict(spec or {})
    rows = [dict(r) for r in (out.get(BANNER_SCHEDULE_TAG) or []) if str(r.get("fSxqkF10")) != bid]
    rows.append({"fSxqkF10": bid, "VjJQ51uG": "2020-01-01 00:00:00", "m8ivD4NX": end})
    out[BANNER_SCHEDULE_TAG] = rows
    _note(f"tfa_gate: Dark Visions reward banner {bid} until {end} on {reply_id}")
    return out


def serve_rm(spec, reply_id, state):
    """World of Visions: the active event's RmEventInfo row (Q4kJKh8b) on the Vortex reply, so its tile opens
    (wov.py). EXVIUS_WOV_GATE=0 turns it off."""
    if reply_id not in carriers() or state.player is None:
        return spec
    from ffbe_state import _note

    try:
        import wov
        area = wov.active_area()
        if not area:
            return spec
        row = wov.event_row(area)
    except Exception as exc:   # never break the Vortex reply over this
        _note(f"tfa_gate: World of Visions skipped ({exc})")
        return spec
    out = dict(spec or {})
    out["Q4kJKh8b"] = [row]
    _note(f"tfa_gate: Q4kJKh8b World of Visions area {area} on {reply_id}")
    return out


def serve_rm_locks(spec, reply_id, state):
    """Chains on the World of Visions tiles that are not the active event (wov.lock_tiles)."""
    if state.player is None:
        return spec
    try:
        import wov
        return wov.lock_tiles(spec)
    except Exception as exc:   # never break the Vortex reply over this
        from ffbe_state import _note
        _note(f"tfa_gate: World of Visions chains skipped ({exc})")
        return spec
