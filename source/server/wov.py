"""World of Visions on the stock iPhone app: one event open at a time, chosen by a setting or by finishing the
previous one (2026-12-01).

Why only one. Tapping a Vortex tile whose area equals `RmUtil::getNowAreaMst()` opens World of Visions (GateScene
::touchEnded, GL 0x219a8ec -> scene 13000). getNowAreaMst returns the area of `RmEventInfo` (+8), ONE record,
written only by `RmEventInfoResponse` (`Q4kJKh8b`: uv60hgDW, VjJQ51uG, m8ivD4NX). The tap sends nothing first,
so the server cannot learn which tile is meant: the area it sent last is the only one that opens. (The Android
fork patches getNowAreaMst to answer the tapped tile.) Every other World of Visions tile falls through to the
Dark Visions branch (both are mission subtype 12) and does nothing.

So this module keeps one ACTIVE event and sends its row on the Vortex reply (tfa_gate.serve_rm) and on every
World of Visions reply (exvius_actions_modes._rm). There is no timer: the active event stays until

  * EXVIUS_WOV_SEASON changes: its place in Global's order (1-13) or its area id. It takes effect when the value
    changes, so it can stay set; or
  * its finale (the event's last dungeon) is completed: the next event in Global's order becomes active (after
    the last, the first again).

The active event is kept in <state>/wov.json; deleting it starts again from the first (or the setting).

The other World of Visions tiles wear chains (EXVIUS_WOV_LOCK=0 turns this off). The game draws its own chains
only on the Enhance tab (GateScene::setTabLayout, GL 0x21977d0-0x2198160: no UserSpDungeonInfo for the tile's
dungeon -> `spd_bn_lock_mask.png` + `spd_bn_lock_nomask.png` from `image/ui/special/special.png`); the Event
tab has no lock look. So each World of Visions banner gets a chained copy, made once from those same two frames
(`event_<area>_locked.png`, kept in ios-cache/wov-locked) and packed with the other Vortex art (ios_art.plan);
an inactive tile is served that name instead of its own. Changing the active event only changes the names.
"""
from __future__ import annotations

import json
import os
import threading

_LOCK = threading.Lock()
TAG = "Q4kJKh8b"   # RmEventInfoResponse


def enabled() -> bool:
    return os.environ.get("EXVIUS_WOV_GATE", "1").strip().lower() not in ("0", "off", "false", "no")


def events() -> list:
    """The World of Visions events with stages, in Global's release order."""
    import event_archive
    from exvius_actions_modes import _missions

    areas = {str(r["uv60hgDW"]) for r in _missions("rm")}
    rows = [r for r in event_archive.events()
            if "World of Visions" in (r.get("kind") or "") and str(r["area"]) in areas]
    rows.sort(key=lambda r: (r.get("release") or "", int(r["area"])))
    return rows


def dungeons(area) -> list:
    from exvius_actions_modes import _missions

    return sorted({str(r["U9iHsau3"]) for r in _missions("rm") if str(r["uv60hgDW"]) == str(area)}, key=int)


def _path() -> str:
    import data_paths

    return os.path.join(data_paths.STATE_DIR, "wov.json")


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


def _resolve(raw: str, rows: list):
    if not raw:
        return None
    areas = [str(r["area"]) for r in rows]
    if raw in areas:
        return areas.index(raw)
    if raw.isdigit() and 1 <= int(raw) <= len(rows):
        return int(raw) - 1
    print(f"[wov] EXVIUS_WOV_SEASON={raw!r} is not a World of Visions event (1-{len(rows)} or an area id); "
          "ignored", flush=True)
    return None


def active():
    """The active event's archive row (applying a changed EXVIUS_WOV_SEASON), or None."""
    rows = events()
    if not rows:
        return None
    setting = os.environ.get("EXVIUS_WOV_SEASON", "").strip()
    with _LOCK:
        data = _load()
        index = data.get("index")
        if not isinstance(index, int) or not 0 <= index < len(rows):
            index = 0
        if data.get("setting") != setting:
            chosen = _resolve(setting, rows)
            if chosen is not None:
                index = chosen
            data.update(setting=setting, index=index)
            print(f"[wov] active: {rows[index]['name']} ({rows[index]['area']})", flush=True)
            try:
                _store(data)
            except OSError as exc:
                print(f"[wov] not saved ({exc!r})", flush=True)
        return rows[index]


def active_area() -> str | None:
    row = active() if enabled() else None
    return str(row["area"]) if row else None


def event_row(area) -> dict:
    from exvius_actions_modes import _event

    return _event(area)


def dungeon_completed(area, dungeon) -> bool:
    """Called when a World of Visions dungeon is completed: the active event's finale moves to the next event."""
    if not enabled():
        return False
    rows = events()
    with _LOCK:
        data = _load()
        index = data.get("index") if isinstance(data.get("index"), int) else 0
        if not rows or not 0 <= index < len(rows) or str(rows[index]["area"]) != str(area):
            return False
        finale = (dungeons(area) or [None])[-1]
        if str(dungeon) != str(finale):
            return False
        data["index"] = (index + 1) % len(rows)
        data.setdefault("setting", os.environ.get("EXVIUS_WOV_SEASON", "").strip())
        _store(data)
    nxt = rows[data["index"]]
    print(f"[wov] {rows[index]['name']} finished; next: {nxt['name']} ({nxt['area']})", flush=True)
    return True


# --- stage type on the phone (2026-12-03) ---------------------------------------------------------------------

def stage_type_fix() -> bool:
    return enabled() and os.environ.get("EXVIUS_WOV_STAGE_TYPE", "1").strip().lower() not in ("0", "off", "false", "no")


def typed_stages() -> list:
    """The active event's stages the phone's mission table (ios_tables.patch_first_clears) serves as type 0.

    Why. Tapping a stage on the dungeon map (RmDungeonScene::touchEnded, GL 0x246866c) matches the stage after the
    current one, calls `setBaseLayer(0)` (the map stops taking touches) and then picks the next screen by the
    stage's mission subtype (`MissionMst+0x40` = `gQR24kST`): 0 -> RmReadyMissionScene (or RmMissionChallengeScene
    when the stage has challenges), 3 -> map download; anything else opens nothing. These tables give World of
    Visions stages 12 (also the client's `isParadeMission`), so the map dimmed and stayed dead (seen 2026-12-03).
    Only the active event: the Vortex tile picks World of Visions by area before it looks at the subtype
    (GateScene::touchEnded 0x219a8ec), but an inactive tile falls through to the subtype switch. EXVIUS_WOV_STAGE_TYPE=0
    turns it off. The server's own copy of the table keeps 12 (exvius_actions_modes._missions)."""
    area = active_area() if stage_type_fix() else None
    if not area:
        return []
    from exvius_actions_modes import _missions

    return sorted(str(r["qo3PECw6"]) for r in _missions("rm")
                  if str(r["uv60hgDW"]) == area and str(r.get("gQR24kST")) == "12")


# --- chained banners for the inactive tiles -------------------------------------------------------------------

LOCK_FRAMES = ("spd_bn_lock_mask.png", "spd_bn_lock_nomask.png")   # dark layer, then the chains and padlock
_FRAMES: dict = {}


def lock_enabled() -> bool:
    return enabled() and os.environ.get("EXVIUS_WOV_LOCK", "1").strip().lower() not in ("0", "off", "false", "no")


def locked_name(area) -> str:
    return f"event_{area}_locked.png"


def _locked_dir() -> str:
    import ios_art

    return os.path.join(ios_art.cache_dir(), "wov-locked")


def _lock_frames(*roots):
    """The game's two lock frames (RGBA images), cut from the newest English `resources.cpk`'s special sheet."""
    if "frames" in _FRAMES:
        return _FRAMES["frames"]
    import glob
    import io
    import re

    from PIL import Image

    import ios_art

    packs = [p for root in roots if root
             for p in glob.glob(os.path.join(root, "en", "sd", "resources", "Ver*_resources.cpk"))]
    packs.sort(key=lambda p: int(re.search(r"Ver(\d+)_", os.path.basename(p)).group(1)), reverse=True)
    for pack in packs:
        plist = ios_art.pack_file(pack, "special.plist")
        sheet = ios_art.pack_file(pack, "special.png")
        if not plist or not sheet:
            continue
        text = plist.decode("utf-8", "replace")
        image = Image.open(io.BytesIO(sheet)).convert("RGBA")
        frames = []
        for name in LOCK_FRAMES:
            m = re.search(re.escape(f"<key>{name}</key>") + r"\s*<dict>(.*?)</dict>", text, re.S)
            rect = m and re.search(r"<key>frame</key>\s*<string>\{\{(\d+),(\d+)\},\{(\d+),(\d+)\}\}</string>",
                                   m.group(1))
            if not rect or re.search(r"<key>rotated</key>\s*<true/>", m.group(1)):
                break   # a rotated frame would need turning back; these two are not rotated in any shipped sheet
            x, y, w, h = map(int, rect.groups())
            frames.append(image.crop((x, y, x + w, y + h)))
        if len(frames) == len(LOCK_FRAMES):
            _FRAMES["frames"] = frames
            return frames
    _FRAMES["frames"] = None
    return None


def locked_art(*roots) -> list:
    """[(name, path)] of the chained banners to pack, making any that are missing. [] when turned off."""
    if not lock_enabled():
        return []
    import ios_art
    from ffbe_player import event_gate_art

    out, folder = [], _locked_dir()
    for row in events():
        area = str(row["area"])
        own = event_gate_art(area)
        base = own and ios_art._loose(own, *roots)
        if not base:
            continue
        path = os.path.join(folder, locked_name(area))
        if not os.path.isfile(path) or os.path.getmtime(path) < os.path.getmtime(base):
            frames = _lock_frames(*roots)
            if not frames:
                print("[wov] the game's lock frames were not found; World of Visions tiles are not chained",
                      flush=True)
                return []
            from PIL import Image

            banner = Image.open(base).convert("RGBA")
            for frame in frames:
                layer = frame if frame.size == banner.size else frame.resize(banner.size)
                banner.alpha_composite(layer)
            os.makedirs(folder, exist_ok=True)
            tmp = path + ".tmp"
            banner.save(tmp, format="PNG")
            os.replace(tmp, path)
        out.append((locked_name(area), path))
    return out


def lock_tiles(spec, gate_tag="0xkoNP8U"):
    """Serve the chained banner on every World of Visions tile but the active one (when it is packed)."""
    if not lock_enabled() or not isinstance(spec, dict) or not spec.get(gate_tag):
        return spec
    active = active_area()
    areas = {str(r["area"]) for r in events()}
    folder = _locked_dir()
    changed = False
    rows = []
    for row in spec[gate_tag]:
        area = str(row.get("uv60hgDW")) if isinstance(row, dict) else None
        if area in areas and area != active and os.path.isfile(os.path.join(folder, locked_name(area))):
            row = dict(row, **{"4yT7FUqj": locked_name(area)})
            changed = True
        rows.append(row)
    if not changed:
        return spec
    out = dict(spec)
    out[gate_tag] = rows
    return out
