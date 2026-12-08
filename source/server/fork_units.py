"""Units ported from the Exvius Offline fork's newer game data (local change, 2026-11-30).

The fork (github.com/Elvlin/exvius-offline, v0.1.92+, data r36/r39) added units this install's data never had, e.g.
SeeD Elite Squall (810001007/810001027). Each `content/fork_units/<name>.json` (built by
ios-server/devtools/fork_units_build.py) holds one unit's table rows and English text, taken from the fork's
decoded tables; `content/fork_units/_packs.json` names the fork's rebuilt art packs that hold their sprites.

Three places get them:

* THE SERVER. `build_overlay` (ios-server/serve.py, at startup) writes merged copies of the changed tables next to
  the save (`<server-root>/fork-units/{mst_decoded,text_decoded}`, every other table a symlink to the shipped one)
  and points MST_DIR / TEXT_DIR there, so every reader (summons, awakening, NV EX, fusion, names) sees the rows.
* THE PHONE'S TABLES. `ios_tables` serves each changed table (`Ver<N>_<token>.dat`) with these rows appended, or in
  place of a shipped row with the same id, encrypted the way the file's own rows are, and advertises it
  `bump()` higher so the phone downloads it once. Columns the shipped table doesn't have are left out.
  The English text goes into the localized text tables through `ios_texts` (`texts`).
* THE PHONE'S ART. Each pack in `_packs.json` (e.g. `unit6_common.cpk`, which the fork rebuilt with the new units'
  sprites; all of the shipped pack's 2,153 files are in it unchanged) is given a new version in
  F_RESOURCE_VERSION_MST_LOCALIZE and its size in F_RESOURCE_CHECKSUM_MST, and served under that name from the
  copy in the data folder (`source`, relative to FFBE_DATA_DIR, default /srv/ffbe/data).

`EXVIUS_FORK_UNITS=0` turns all of it off (the phone then gets the shipped tables back, one version higher).
"""
from __future__ import annotations

import glob
import json
import os
import re
import zlib

_HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(_HERE, "content", "fork_units")

# (file token, AES key text) of each table, from libgame's `F_NAME\0token\0key\0` triplets (fork APK v0.1.93,
# arm64 libgame.so; the same strings as the iPhone build: F_UNIT_MST/F_ABILITY_EXPLAIN_MST match ios_tables).
TABLE_KEYS = {
    "F_ABILITY_EXPLAIN_MST": ("7FGj2bCh", "B2Ka3kft"),
    "F_ABILITY_MST": ("TK61DudV", "4sPQ8aXo"),
    "F_CHAIN_FAMILY_DETAIL_MST": ("wBnzcySj", "AxShHtr3"),
    "F_EFFECT_GROUP_MST": ("ZM06fUem", "4WipzuH2"),
    "F_EFFECT_MST": ("HfRPdg65", "d4KR8YSq"),
    "F_EQUIP_ITEM_EXPLAIN_MST": ("psuJ5VE2", "r6PSK8QW"),
    "F_EQUIP_ITEM_MST": ("S67QEJsz", "T1kP80NU"),
    "F_FIELD_EFFECT_MST": ("sd1a2bPL", "GP2Y87Xt"),
    "F_ICON_MST": ("LM1APs6u", "8XT23CYy"),
    "F_ITEM_EXPLAIN_MST": ("E7YMdK3P", "TERM4PD7"),
    "F_ITEM_MST": ("1CUX0Qwr", "L3f8nko1"),
    "F_LEADER_SKILL_MST": ("hJRV5oB0", "XaFEuA43"),
    "F_LIMITBURST_LV_MST": ("0EvyjKh8", "g2hZpVW7"),
    "F_LIMITBURST_MST": ("c5T4PIyL", "6q3eIR9k"),
    "F_MAGIC_MST": ("6J8jwSDW", "2zyP4WQY"),
    "F_MATERIA_MST": ("Af46DrVW", "4MbdRZI6"),
    "F_NV_EX_CLASS_UP_MST": ("0vf1STU2", "Uoqk1TX2"),
    "F_OVER_DRIVE_MST": ("4vVe2hpL", "xr2v7aZV"),
    "F_SACRIFICE_MST": ("w5JFGPh3", "J2u0YBPr"),
    "F_SUBLIMATION_RECIPE_MST": ("M9K0SJgR", "vnkfer76"),
    "F_UNIT_CLASS_UP_MST": ("60FtuAhp", "pjW5TI0K"),
    "F_UNIT_EXPLAIN_MST": ("Da62x85q", "zU6L4Gng"),
    "F_UNIT_MST": ("SsidX62G", "UW0D8ouL"),
    "F_UNIT_SERIES_LV_ACQUIRE_MST": ("Eb5ewi87", "t8QV2WvE"),
    "F_UNIT_SUB_CATEGORY_MST": ("jqv20D3o", "sa7AT3eG"),
    # Vision Cards a unit's NV awakening rewards (2026-11-30: Squall's NV+3 gives the fork's 883000043).
    "F_VISION_CARD_MST": ("G9K8kLXz", "6MS9LGhA"),
    "F_VISION_CARD_ABILITY_ACT_COND_MST": ("jTGeKc87", "S0ATBUP1"),
    "F_VISION_CARD_EXPLAIN_MST": ("y8G2PKDk", "U0jS43vH"),
    "F_VISION_CARD_LV_ACQUIRE_MST": ("9uqRjwS6", "MI28ZNHo"),
    "F_VISION_CARD_GROW_MST": ("utBeD01i", "U6iuscS1"),
    "F_VISION_CARD_EXP_PATTERN_MST": ("8i9R2qUY", "pk73b1XU"),
    "F_VISION_CARD_ABILITY_GROUP_MST": ("2wHP4tXr", "PI8sH9nC"),
}
# Text tables ios_texts doesn't already patch (same source).
TEXT_KEYS = {
    "F_TEXT_FIELD_EFFECT_EXPLAIN_LONG": ("3nLzj22x", "napxPbKe"),
    "F_TEXT_FIELD_EFFECT_EXPLAIN_SHORT": ("fS6QJB84", "rpSN3scP"),
    "F_TEXT_LIMIT_BURST_DES": ("EUsG7rlQ", "ZcXYp8BI"),
    "F_TEXT_LIMIT_BURST_NAME": ("XBS8hLZD", "zswbSb5U"),
    "F_TEXT_NV_UNIT_CLASS_UP": ("eE9ecgGq", "yhUaM7Nj"),
    "F_TEXT_UNITS_NAME": ("sZE3Lhgj", "3IfWAnJ3"),
    "F_TEXT_UNIT_DESCRIPTION": ("w6U2ntyZ", "VNh3r92R"),
    "F_TEXT_UNIT_EVO": ("7tfppWVS", "OYQn68Hu"),
    "F_TEXT_UNIT_SUMMON": ("hWE8dJMC", "GInxSlTN"),
    "F_TEXT_UNIT_SUB_CATEGORY_NAME": ("nB9YJnWE", "nYpzh9Fv"),
    "F_TEXT_VISION_CARD_NAME": ("jDYeUTZA", "PJu2EYP8"),
    "F_TEXT_VISION_CARD_EXPLAIN_SHORT": ("Shyx968X", "U5bJng9G"),
    "F_TEXT_VISION_CARD_EXPLAIN_LONG": ("UfRusvh5", "NhpRUjE2"),
    "F_TEXT_VISION_CARD_ABILITY_ACT_COND": ("J8mBFZUk", "VUtC2VDe"),
    "F_TEXT_VISION_CARD_DICTIONARY": ("tYBPBWfL", "EqFAGvvb"),
    "F_TEXT_VISION_CARD_BGM": ("2txH4bFV", "bsx2wWDf"),
}
# Pack fields (F_RESOURCE_VERSION_MST_LOCALIZE / F_RESOURCE_CHECKSUM_MST, common_lang columns).
PACK_VERSION_FIELD = "OzT5lSz3"
PACK_SIZE_FIELD = "JwbkKrjA"
# Above any version or bump these tables were advertised with before (ios_tables: at most a few thousand).
BUMP_BASE = 10000

_CACHE: dict = {}


def enabled() -> bool:
    return os.environ.get("EXVIUS_FORK_UNITS", "1").strip().lower() not in ("0", "off", "false", "no")


def docs() -> list:
    if "docs" not in _CACHE:
        out = []
        for path in sorted(glob.glob(os.path.join(CONTENT, "*.json"))):
            if os.path.basename(path).startswith("_"):
                continue
            try:
                with open(path, encoding="utf-8") as fh:
                    out.append(json.load(fh))
            except (OSError, ValueError) as exc:
                print(f"[fork-units] {os.path.basename(path)} skipped ({exc})", flush=True)
        _CACHE["docs"] = out
    return _CACHE["docs"] if enabled() else []


def tables() -> dict:
    """{table: {"key": id column or None, "rows": [...]}} of every unit file, merged."""
    out: dict = {}
    for doc in docs():
        for name, t in (doc.get("tables") or {}).items():
            slot = out.setdefault(name, {"key": t.get("key"), "rows": []})
            slot["rows"].extend(t.get("rows") or [])
    return out


def texts() -> dict:
    """{text table: {key: [values]}}."""
    out: dict = {}
    for doc in docs():
        for name, records in (doc.get("texts") or {}).items():
            out.setdefault(name, {}).update(records)
    return out


def units() -> list:
    return [u for doc in docs() for u in doc.get("units") or []]


def _canon(row) -> str:
    return json.dumps(row, sort_keys=True, ensure_ascii=False)


def merge(rows: list, spec: dict) -> list:
    """`rows` (a table's rows) with `spec`'s rows in place of rows with the same id, or appended."""
    key = spec.get("key")
    extra = spec.get("rows") or []
    if key:
        by_id = {str(r.get(key)): r for r in extra}
        out = [by_id.pop(str(r.get(key)), r) for r in rows]
        return out + [r for r in extra if str(r.get(key)) in by_id]
    have = {_canon(r) for r in rows}
    return rows + [r for r in extra if _canon(r) not in have]


# --------------------------------------------------------------------------------------------------
# The server: merged decoded tables
# --------------------------------------------------------------------------------------------------
def _signature() -> str:
    return "%08x" % (zlib.crc32(json.dumps([tables(), texts()], sort_keys=True, ensure_ascii=False).encode()))


def _read_rows(path: str) -> list:
    out = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def _write_rows(path: str, rows: list) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
    os.replace(tmp, path)


def _mirror(src_dir: str, out_dir: str, changed: dict, merge_fn) -> None:
    os.makedirs(out_dir, exist_ok=True)
    for entry in os.listdir(out_dir):
        os.remove(os.path.join(out_dir, entry)) if not os.path.isdir(os.path.join(out_dir, entry)) else None
    for name in os.listdir(src_dir):
        src = os.path.join(src_dir, name)
        dst = os.path.join(out_dir, name)
        table = name[:-7] if name.endswith(".ndjson") else None
        if table in changed:
            _write_rows(dst, merge_fn(_read_rows(src), changed[table]))
        else:
            os.symlink(src, dst)
    for table, spec in changed.items():   # a table the shipped data doesn't have at all
        dst = os.path.join(out_dir, table + ".ndjson")
        if not os.path.exists(dst):
            _write_rows(dst, merge_fn([], spec))


def _merge_text(rows: list, records: dict) -> list:
    out, seen = [], set()
    for r in rows:
        k = r.get("key")
        if k in records:
            r = {"key": k, "v": records[k]}
            seen.add(k)
        out.append(r)
    return out + [{"key": k, "v": v} for k, v in records.items() if k not in seen]


def build_overlay(mst_dir: str, text_dir: str, out_root: str):
    """(mst dir, text dir) to use: merged copies under `out_root`, or the shipped ones when there's nothing to add."""
    if not docs():
        return mst_dir, text_dir
    mst_out = os.path.join(out_root, "mst_decoded")
    text_out = os.path.join(out_root, "text_decoded")
    stamp = os.path.join(out_root, "stamp.json")
    want = {"signature": _signature(), "mst": os.path.realpath(mst_dir), "text": os.path.realpath(text_dir),
            "mst_count": len(os.listdir(mst_dir)), "text_count": len(os.listdir(text_dir))}
    try:
        with open(stamp, encoding="utf-8") as fh:
            if json.load(fh) == want:
                return mst_out, text_out
    except (OSError, ValueError):
        pass
    os.makedirs(out_root, exist_ok=True)
    _mirror(mst_dir, mst_out, tables(), merge)
    _mirror(text_dir, text_out, texts(), _merge_text)
    with open(stamp, "w", encoding="utf-8") as fh:
        json.dump(want, fh)
    print(f"[fork-units] tables merged for {', '.join(d.get('label', '?') for d in docs())} -> {out_root}", flush=True)
    return mst_out, text_out


# --------------------------------------------------------------------------------------------------
# The phone: tables
# --------------------------------------------------------------------------------------------------
def spec_for(name: str):
    t = TABLE_KEYS.get(name)
    return (name, t[0], t[1]) if t else None


def native_tables() -> list:
    """Table specs (name, token, key) served with the fork rows."""
    return [spec_for(n) for n in sorted(tables()) if spec_for(n)]


def _ledger_path() -> str:
    return os.path.join(os.environ.get("FFBE_DATA", "/srv/ffbe/server-root"), "fork-units", "versions.json")


def _monotonic(name: str, signature: str, initial: int, seed: int | None = None) -> int:
    """`initial` the first time, then one more than the last bump served each time `signature` changes: a phone
    keeps a table it holds at a version at least as high as the one advertised, so a bump must never go down
    (2026-11-30: adding two item packs moved the checksum-based bump from 15272 to 14983). `seed` is a bump served
    before this ledger existed. Kept in <server-root>/fork-units/versions.json."""
    led = _CACHE.get("ledger")
    if led is None:
        try:
            with open(_ledger_path(), encoding="utf-8") as fh:
                led = json.load(fh)
        except (OSError, ValueError):
            led = {}
        _CACHE["ledger"] = led
    entry = led.get(name)
    if entry and entry.get("signature") == signature:
        return int(entry["bump"])
    last = int(entry["bump"]) if entry else seed
    value = initial if last is None else max(initial, last + 1)
    led[name] = {"signature": signature, "bump": value}
    try:
        os.makedirs(os.path.dirname(_ledger_path()), exist_ok=True)
        tmp = _ledger_path() + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(led, fh, indent=1, sort_keys=True)
        os.replace(tmp, _ledger_path())
    except OSError as exc:
        print(f"[fork-units] version ledger not saved ({exc})", flush=True)
    return value


def bump(name: str) -> int:
    t = tables().get(name)
    if not t or name not in TABLE_KEYS:
        return 0
    signature = "%08x" % zlib.crc32(_canon(t).encode())
    return _monotonic(name, signature, BUMP_BASE + int(signature, 16) % 1000)


def patch_native(name: str, raw: bytes) -> tuple[bytes, int]:
    """A served (encrypted) table with the fork rows for `name` in it. Returns (table, rows added or replaced)."""
    import ios_tables
    spec = tables().get(name)
    keys = TABLE_KEYS.get(name)
    if not spec or not keys:
        return raw, 0
    key_text = keys[1]
    id_field = spec.get("key")
    extra = spec.get("rows") or []
    by_id = {str(r.get(id_field)): r for r in extra} if id_field else {}
    lines, shape, columns, have = [], None, None, set()
    for line, row, double in ios_tables._rows(raw, key_text):
        shape = double if shape is None else shape
        if columns is None:
            columns = list(row)
        rid = str(row.get(id_field)) if id_field else None
        if rid is not None and rid in by_id:
            lines.append(("replace", by_id.pop(rid), double))
        else:
            have.add(_canon(row))
            lines.append(("line", line, double))
    if shape is None:
        return raw, 0

    def fit(row):
        # Only the columns the phone's table has, in its order; a column the row lacks stays out.
        return {c: row[c] for c in columns if c in row} if columns else row

    out, changed = [], 0
    for kind, value, double in lines:
        if kind == "line":
            out.append(value)
        else:
            out.append(ios_tables._encrypt(key_text, fit(value), double))
            changed += 1
    rest = list(by_id.values()) if id_field else [r for r in extra if _canon(fit(r)) not in have]
    for row in rest:
        out.append(ios_tables._encrypt(key_text, fit(row), shape))
        changed += 1
    return ("\n".join(out) + "\n").encode("ascii"), changed


# --------------------------------------------------------------------------------------------------
# The phone: art packs
# --------------------------------------------------------------------------------------------------
def packs() -> list:
    """[{"resource_id", "dir", "file", "version", "source" (absolute), "size"}] of the packs present on disk."""
    if not enabled():
        return []
    if "packs" not in _CACHE:
        out = []
        try:
            with open(os.path.join(CONTENT, "_packs.json"), encoding="utf-8") as fh:
                listed = json.load(fh).get("packs") or []
        except (OSError, ValueError):
            listed = []
        data = os.environ.get("FFBE_DATA_DIR", "/srv/ffbe/data")
        for p in listed:
            src = os.path.join(data, p["source"])
            if os.path.isfile(src):
                out.append(dict(p, source=src, size=os.path.getsize(src)))
            else:
                print(f"[fork-units] art pack {p['source']} not found in {data}; {p['file']} stays as shipped",
                      flush=True)
        _CACHE["packs"] = out
    return _CACHE["packs"]


def version_sets() -> dict:
    return {str(p["resource_id"]): {PACK_VERSION_FIELD: str(p["version"])} for p in packs()}


def size_sets() -> dict:
    return {str(p["resource_id"]): {PACK_SIZE_FIELD: str(p["size"])} for p in packs()}


def pack_bump() -> int:
    """Added to the two resource tables' versions when any pack is served, so the phone fetches them again."""
    ps = packs()
    if not ps:
        return 0
    crc = zlib.crc32(json.dumps([[p["resource_id"], p["version"], p["size"]] for p in ps]).encode())
    # The first set (the unit pack alone) was served before the ledger existed, with this bump.
    first = BUMP_BASE + zlib.crc32(json.dumps([["101006", 1020, 41793448]]).encode()) % 1000
    return _monotonic("__packs__", "%08x" % crc, BUMP_BASE + crc % 1000, seed=first)


def _pack_for(rel: str):
    for p in packs():
        m = re.search(r"(^|/)" + re.escape(p["dir"].strip("/")) + r"/Ver(\d+)_" + re.escape(p["file"]) + r"$", rel)
        # An earlier served version (1000 and up; shipped versions are lower) gets the current pack: a phone that
        # queued a download before a pack was rebuilt asks for the old name first and showed "An error occurred
        # during download" on the 404 (2026-12-03, item2 Ver1027 after it was replaced by Ver1028).
        if m and 1000 <= int(m.group(2)) <= int(p["version"]):
            return p
    return None


def wants_pack(rel: str) -> bool:
    return _pack_for(rel) is not None


def serve_pack(rel: str):
    p = _pack_for(rel)
    if not p:
        return None, None
    with open(p["source"], "rb") as fh:
        return fh.read(), f"fork unit pack {p['file']} (Ver{p['version']}, {p['size']} bytes)"
