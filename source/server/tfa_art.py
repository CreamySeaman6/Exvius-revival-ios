"""Clash of Wills boss background on the stock iPhone app (2026-12-01).

Why it was white. `TfaTopScene::setLayoutBannerInfo` (GL libgame 0x24a3478) draws the `tfa_boss_bg` sprite from
the area's `SpDungeonCondMst::getBannerBg` (+0x148, response key `A5efbo71`), which `serve_event_gate` sets to
the archive's banner (`event_clash_of_wills.png`). The file is found by bare name in the CPKs bound at that
moment. `ios_art.py` puts the archive's banners into the Vortex pack (`en/sd/area/spdungeon1.cpk`, group
`area`), which `GateScene` binds. But `TfaTopScene::loadFiles` (0x249ff30) binds only the groups `wave`, `unit`,
`item`, `visioncard` and `uieffect`. So the lookup failed and cocos drew its blank white texture.

The fix: the same image also goes into the English `uieffect1.cpk` (resource 117001, group `uieffect`), rebuilt
the way `ios_art.py` rebuilds the Vortex pack (same builder; the pack has the same single-TOC layout). It gets a
new English version (`86SWOBTb` in `F_RESOURCE_VERSION_MST_LOCALIZE`) and size (`MLOSu5E0` in
`F_RESOURCE_CHECKSUM_MST`), and the phone downloads it the next time it reads those tables.

  EXVIUS_IOS_TFA_ART=0   turns it off (the pack stays as shipped)
"""
from __future__ import annotations

import glob
import hashlib
import os
import re
import threading

PACK = "uieffect1.cpk"
PACK_DIR = ("en", "sd", "uieffect")
RESOURCE_ID = "117001"
VERSION_FIELD = "86SWOBTb"
SIZE_FIELD = "MLOSu5E0"
BUILDER = "1"
_LOCK = threading.Lock()
_PATH = re.compile(r"(^|/)en/sd/uieffect/Ver(\d+)_" + re.escape(PACK) + r"$")


def enabled() -> bool:
    return os.environ.get("EXVIUS_IOS_TFA_ART", "1") == "1"


def art_names() -> list[str]:
    """The background images the server names for Clash of Wills areas (A5efbo71 of their gate rows)."""
    import event_archive
    from ffbe_player import event_gate_art

    names = set()
    for row in event_archive.events():
        if row.get("native_mode") == "tfa":
            name = event_gate_art(str(row["area"]))
            if name:
                names.add(name)
    return sorted(n for n in names if re.fullmatch(r"[A-Za-z0-9_.\-]+\.(?:png|jpe?g)", n))


def source_pack(*roots) -> str | None:
    for root in roots:
        if root:
            hits = glob.glob(os.path.join(root, *PACK_DIR, f"Ver*_{PACK}"))
            if hits:
                return max(hits, key=lambda p: int(re.search(r"Ver(\d+)_", os.path.basename(p)).group(1)))
    return None


def plan(*roots):
    """(source pack, [(name, path)], signature) or None when there is nothing to add."""
    if not enabled():
        return None
    import ios_art

    src = source_pack(*roots)
    if not src:
        return None
    adds = [(n, p) for n in art_names() for p in [ios_art._loose(n, *roots)] if p]
    if not adds:
        return None
    digest = hashlib.sha256()
    digest.update(f"{BUILDER}|{os.path.basename(src)}|{os.path.getsize(src)}".encode())
    for name, path in adds:
        digest.update(f"|{name}:{os.path.getsize(path)}".encode())
    return src, adds, digest.hexdigest()[:16]


def built_pack(*roots) -> tuple[str, int, int] | None:
    """(path, version, size) of the rebuilt pack, building it once. None when not rebuilt."""
    import ios_art

    if not any(roots):
        from ios_tables import _roots
        roots = _roots()
    p = plan(*roots)
    if not p:
        return None
    src, adds, signature = p
    base = int(re.search(r"Ver(\d+)_", os.path.basename(src)).group(1))
    cache = ios_art.cache_dir()
    path = os.path.join(cache, f"{PACK[:-4]}-{signature}.cpk")
    with _LOCK:
        if not os.path.isfile(path):
            info = ios_art.build(src, adds, path)
            for old in glob.glob(os.path.join(cache, f"{PACK[:-4]}-*.cpk")):
                if old != path:
                    os.remove(old)
            print(f"[tfa-art] built {os.path.basename(path)}: {info['files']} files, {info['added']} Clash "
                  f"background(s) added, {info['size']} bytes", flush=True)
    return path, base + 1000 + int(signature, 16) % 1000, os.path.getsize(path)


def safe_built(*roots):
    try:
        return built_pack(*roots)
    except Exception as exc:  # noqa: BLE001 -- without it the Clash screen stays white, nothing else breaks
        print(f"[tfa-art] pack not built ({exc!r})", flush=True)
        return None


def wants(rel: str) -> bool:
    return enabled() and bool(_PATH.search(rel))


def serve(rel: str, *roots):
    built = safe_built(*roots)
    m = _PATH.search(rel)
    if not built or not m or int(m.group(2)) != built[1]:
        return None, None   # another version: the shipped pack, as is
    with open(built[0], "rb") as fh:
        return fh.read(), f"Clash of Wills background pack {os.path.basename(built[0])} for the iPhone"


def version_sets(*roots) -> dict:
    built = safe_built(*roots)
    return {RESOURCE_ID: {VERSION_FIELD: str(built[1])}} if built else {}


def size_sets(*roots) -> dict:
    built = safe_built(*roots)
    return {RESOURCE_ID: {SIZE_FIELD: str(built[2])}} if built else {}


def table_bump(*roots) -> int:
    """Added to the two resource tables' versions while the pack is served. Never goes down: the fork-units
    ledger raises it by one each time the pack changes (a phone ignores a table older than its copy)."""
    built = safe_built(*roots)
    if not built:
        return 0
    from fork_units import _monotonic

    return _monotonic("__tfa_art__", f"{built[1]}:{built[2]}", 1000)
