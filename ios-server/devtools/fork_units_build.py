#!/usr/bin/env python3
"""Build content/fork_units/<name>.json: one unit's rows and English text, taken from the Exvius Offline fork's
newer game data (local change, 2026-11-30). Run on the Mac, not in the container.

The fork (github.com/Elvlin/exvius-offline, data r36/r39) added units this install's data never had, e.g. SeeD
Elite Squall (810001007). Its decoded tables (static/mst_decoded, static/text_decoded) are read from FORK, ours from
OURS (copies of /srv/ffbe/data/static/{mst_decoded,text_decoded}); the rows the unit needs are written out for
source/server/fork_units.py, which serves them to the server and the phone.

Which rows:
  * every fork row that names one of the unit ids and isn't in our table as is (unit rows, NV EX, awakening,
    fusion, class-up, explain rows; shared rows that only gained the unit in a list replace ours);
  * then, repeatedly, every fork row whose own id (first column) is named by a row already taken and which our
    table doesn't have (abilities, limit bursts and their levels, effects, items, the TMR, ...). Rows of the
    "seed only" tables (other units, their recipes) are never pulled in that way: shared abilities list every
    unit that can use them, and following those lists would bring in dozens of units.
  * chain-family rows of the unit's abilities;
  * text records (`..._<id>`) of every id taken, where ours differ.
Vision Cards come in the same way, through the id the unit's NV awakening rewards (F_NV_EX_CLASS_UP_MST
`dX6cor8j`, kind 27): without the card the server refuses the awakening (2026-11-30, Squall's NV+3). Their tables
are never seeded by unit id, only reached from rows already taken. A card whose art (vc_vignette_*_<id>) isn't
in any shipped visioncard pack is pointed (`efb6J8AZ`, the art id) at a shipped card with the same Japanese name
or the same stats, e.g. the fork's "Acting Debut!" 883000043 at the shipped 208000201; pass --art-dir.

    python3 fork_units_build.py --fork <dir with mst_decoded/ text_decoded/> --ours-mst <dir> --ours-text <dir> \
        --units 810001007,810001027 --name squall --label "SeeD Elite Squall" --out ../../source/server/content/fork_units
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

TOK = re.compile(r"\d{5,}")
SEED_ONLY = {"F_UNIT_MST", "F_UNIT_CLASS_UP_MST", "F_NV_EX_CLASS_UP_MST", "F_SUBLIMATION_RECIPE_MST",
             "F_UNIT_SERIES_LV_ACQUIRE_MST", "F_UNIT_EXPLAIN_MST", "F_SACRIFICE_MST"}
SKIP_PREFIX = ()
VISION = "F_VISION_CARD"
SKIP = {"F_LOCALIZED_TEXT_MST", "F_RESOURCE_MST", "F_RESOURCE_VERSION_MST_LOCALIZE", "F_RESOURCE_MAP_MST",
        "F_RESOURCE_MAP_VERSION_MST_LOCALIZE", "F_RESOURCE_CHECKSUM_MST",
        # Event bonus lists name every unit in a bonus group, so a unit pulls in the whole group (598 rows for
        # Sephiroth's NV forms, 2026-11-30). fork_units.py doesn't serve them.
        "F_SEASON_EVENT_GROUP_ABILITY_MST", "F_SEASON_EVENT_GROUP_MST"}


def rows_of(path):
    out = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
    return out


def canon(row):
    return json.dumps(row, sort_keys=True, ensure_ascii=False)


def _shipped_art(art_dir):
    """Card ids with art in the shipped visioncard packs (their file tables)."""
    import struct
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "source", "server"))
    from ios_art import _cells, _plain
    ids = set()
    for path in glob.glob(os.path.join(art_dir, "*.cpk")):
        with open(path, "rb") as fh:
            head = fh.read(16)
            hdr = {k: v[1] for k, v in _cells(_plain(fh.read(struct.unpack_from("<Q", head, 8)[0])))[1][0].items()}
            fh.seek(hdr.get("TocOffset") or 0)
            toc = fh.read(16)
            for r in _cells(_plain(fh.read(struct.unpack_from("<Q", toc, 8)[0])))[1]:
                m = re.fullmatch(r"vc_vignette_item_icon_(\d+)\.png", str(r["FileName"][1]))
                if m:
                    ids.add(m.group(1))
    return ids


def _vision_art(a, cards):
    """Point each taken card without shipped art at a shipped card with the same Japanese name or stats."""
    if not a.art_dir:
        print("WARNING: no --art-dir; Vision Card art not checked")
        return
    art = _shipped_art(a.art_dir)
    ours = rows_of(os.path.join(a.ours_mst, "F_VISION_CARD_MST.ndjson"))
    explain = {r.get("5giCMUd2"): r for r in rows_of(os.path.join(a.fork, "mst_decoded", "F_VISION_CARD_EXPLAIN_MST.ndjson"))}
    stats = lambda r: tuple(v for k, v in sorted(r.items()) if k not in ("5giCMUd2", "efb6J8AZ", "G4L0YIB2", "cnLF6Cz1"))
    for key, row in list(cards.items()):
        if str(row.get("efb6J8AZ")) in art:
            continue
        jp = (explain.get(row["5giCMUd2"]) or {}).get("BGWpF0i2")
        match = [r["5giCMUd2"] for r in ours if r["5giCMUd2"] in art and r.get("G4L0YIB2") == jp] or \
                [r["5giCMUd2"] for r in ours if r["5giCMUd2"] in art and stats(r) == stats(row)]
        if match:
            row["efb6J8AZ"] = match[0]
            print(f"vision card {row['5giCMUd2']} {row.get('G4L0YIB2')!r}: art of shipped card {match[0]}")
        else:
            print(f"WARNING: vision card {row['5giCMUd2']} {row.get('G4L0YIB2')!r} has no art in this install")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fork", required=True)
    ap.add_argument("--ours-mst", required=True)
    ap.add_argument("--ours-text", required=True)
    ap.add_argument("--units", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--by-id", action="store_true",
                    help="seed only rows whose own id (first column) is one of --units: a single item or materia "
                         "without the units that name it")
    ap.add_argument("--art-dir", help="the shipped native/common_lang/sd/visioncard folder (Vision Card art check)")
    a = ap.parse_args()
    seeds = set(a.units.split(","))

    tables = {}
    for path in glob.glob(os.path.join(a.fork, "mst_decoded", "*.ndjson")):
        name = os.path.basename(path)[:-7]
        if name in SKIP or name.startswith(SKIP_PREFIX):
            continue
        fork = rows_of(path)
        if not fork:
            continue
        first = next(iter(fork[0]))
        unique = len({str(r.get(first)) for r in fork}) == len(fork)
        ours_path = os.path.join(a.ours_mst, name + ".ndjson")
        ours = rows_of(ours_path) if os.path.exists(ours_path) else []
        have = {canon(r) for r in ours}
        have_pk = {str(r.get(first)) for r in ours}
        tables[name] = {"first": first, "unique": unique, "have_pk": have_pk,
                        "new": [r for r in fork if canon(r) not in have]}

    taken = {n: {} for n in tables}

    def take(name, row):
        key = canon(row)
        if key in taken[name]:
            return False
        taken[name][key] = row
        return True

    for name, t in tables.items():
        if name.startswith(VISION):
            continue
        for row in t["new"]:
            if a.by_id:
                if str(row.get(t["first"])) in seeds:
                    take(name, row)
            elif seeds & set(TOK.findall(json.dumps(row))):
                take(name, row)
    # NV forms of a unit we already have learn extra abilities from rows keyed by the family (`woghJa61`, the 7★
    # base), not by the NV form's own id, so the seeding above misses them (2026-11-30: Legendary Hero Sephiroth's
    # NV awakening bonus, Force of Annihilation·Human and ATK +1000). Take the family's NV rows (`5Mgpv8hJ` not 0).
    lv = "F_UNIT_SERIES_LV_ACQUIRE_MST"
    families = {str(r.get("woghJa61")) for r in taken.get("F_UNIT_MST", {}).values()} - seeds
    if lv in tables and not a.by_id:
        for row in tables[lv]["new"]:
            if str(row.get("woghJa61")) in families and str(row.get("5Mgpv8hJ") or "0") != "0":
                take(lv, row)
    # An NV form can keep its 7★ form's LB with a higher cap (`ENwn42DV`, 40 -> 50) and needs that LB's extra
    # level rows (Sephiroth 2026-12-01: without levels 41-50 the LB button showed EXP 0 and the level never
    # saved). The closure can't add them: the LB id is already in our table. Take the LB's new level rows.
    lbl = "F_LIMITBURST_LV_MST"
    lbs = {str(r.get("PR2HIc71")) for r in taken.get("F_UNIT_MST", {}).values()}
    if lbl in tables and not a.by_id:
        for row in tables[lbl]["new"]:
            if str(row.get("PR2HIc71")) in lbs:
                take(lbl, row)
    # A crown enhancement or ability can swap the unit's LB for another (effect type 72, param = the LB id). Those
    # LBs often stop at 40 levels in both games' data while an NV unit's cap is 50; using the LB at level 41+
    # crashed the app (Sephiroth's True Octaslash 900000432, 2026-12-01). The levels don't exist anywhere, so
    # only warn: write them by hand (see sephiroth_nv.json's note for Global's pattern).
    if lbl in tables and not a.by_id:
        lv_count = {}
        for path in (os.path.join(a.ours_mst, lbl + ".ndjson"), os.path.join(a.fork, "mst_decoded", lbl + ".ndjson")):
            if os.path.exists(path):
                per = {}
                for r in rows_of(path):
                    per.setdefault(str(r.get("PR2HIc71")), set()).add(str(r.get("7wV3QZ80")))
                for k, v in per.items():
                    lv_count[k] = max(lv_count.get(k, 0), len(v))
        ab_rows = {}
        rec_rows = []
        for path in (os.path.join(a.ours_mst, "F_ABILITY_MST.ndjson"), os.path.join(a.fork, "mst_decoded", "F_ABILITY_MST.ndjson")):
            if os.path.exists(path):
                ab_rows.update({str(r.get("Ga5V42LZ")): r for r in rows_of(path)})
        for path in (os.path.join(a.ours_mst, "F_SUBLIMATION_RECIPE_MST.ndjson"),
                     os.path.join(a.fork, "mst_decoded", "F_SUBLIMATION_RECIPE_MST.ndjson")):
            if os.path.exists(path):
                rec_rows += rows_of(path)
        for u in taken.get("F_UNIT_MST", {}).values():
            cap = int(u.get("ENwn42DV") or 0)
            ids = {str(u.get("3HriTp6B")), str(u.get("woghJa61")), str(u.get("p7esQ2y3"))}
            abil = {str(r.get("Q1n9iYgz")) for r in rec_rows if ids & set(str(r.get("25oxcKwN")).split(","))}
            for r in taken.get(lv, {}).values():
                if str(r.get("woghJa61")) in ids:
                    abil |= set(filter(None, str(r.get("1Zsh27mS") or "").split(",")))
            for ab in abil:
                r = ab_rows.get(ab) or {}
                types, params = str(r.get("2kq0BpnD") or "").split("@"), str(r.get("Ha9G5sCS") or "").split("@")
                for ty, p in zip(types, params):
                    if ty == "72" and p.isdigit() and lv_count.get(p, 0) and lv_count[p] < cap:
                        print(f"WARNING: unit {u.get('3HriTp6B')} (LB cap {cap}): ability {ab} switches to LB {p}, "
                              f"which has only {lv_count[p]} levels; add the rest by hand", file=sys.stderr)
    grew = True
    while grew:
        grew = False
        named = set()
        for rows in taken.values():
            for row in rows.values():
                named |= set(TOK.findall(json.dumps(row)))
        for name, t in tables.items():
            if name in SEED_ONLY:
                continue
            for row in t["new"]:
                pk = str(row.get(t["first"]))
                if pk in named and pk not in t["have_pk"] and take(name, row):
                    grew = True
    # A unit's leader skill (`Uv6Rj1b0` -> F_LEADER_SKILL_MST `Ga5V42LZ`, an ability) may be in our tables with no
    # F_ABILITY_EXPLAIN_MST row: Rain's NV leader skill 10000188 -> 3000184 (2026-12-01). The unit screen reads that
    # row and dereferences null, so tapping the unit crashed the iPhone app (crash log: x1 = 3000184). The closure
    # can't reach it because the leader skill row is already ours. Take the explain row and its text.
    leaders = {str(r.get("Uv6Rj1b0")) for r in taken.get("F_UNIT_MST", {}).values()} - {"", "0", "None"}
    leader_abilities = set()
    ls_path = os.path.join(a.fork, "mst_decoded", "F_LEADER_SKILL_MST.ndjson")
    if leaders and os.path.exists(ls_path) and not a.by_id:
        leader_abilities = {str(r.get("Ga5V42LZ")) for r in rows_of(ls_path) if str(r.get("Uv6Rj1b0")) in leaders}
        ex = "F_ABILITY_EXPLAIN_MST"
        if ex in tables:
            for row in tables[ex]["new"]:
                pk = str(row.get("Ga5V42LZ"))
                if pk in leader_abilities and pk not in tables[ex]["have_pk"]:
                    take(ex, row)
    abilities = {str(r.get("Ga5V42LZ")) for r in taken.get("F_ABILITY_MST", {}).values()}
    if "F_CHAIN_FAMILY_DETAIL_MST" in tables:
        for row in tables["F_CHAIN_FAMILY_DETAIL_MST"]["new"]:
            if str(row.get("ULAYukCb")) in abilities:
                take("F_CHAIN_FAMILY_DETAIL_MST", row)

    # An ability can turn on only while an item is equipped (`t5Q4wZ7v` "6@21:<equip>@1,6@22:<materia>@1", usually
    # the unit's TMR/STMR). The fork's SeeD Elite Squall row named JP ids that exist in no data (Rinoa's Knight,
    # 2026-12-01), so it never turned on. Warn; fix by hand with the unit's TMR (`9mu4boy7`) / STMR (`C74EmZ1I`).
    owned = {"21": set(), "22": set()}
    for kind, name, col in (("21", "F_EQUIP_ITEM_MST", "J1YX9kmM"), ("22", "F_MATERIA_MST", "H5jBL0Vf")):
        path = os.path.join(a.ours_mst, name + ".ndjson")
        if os.path.exists(path):
            owned[kind] |= {str(r.get(col)) for r in rows_of(path)}
        owned[kind] |= {str(r.get(col)) for r in taken.get(name, {}).values()}
    for r in taken.get("F_ABILITY_MST", {}).values():
        for part in filter(None, str(r.get("t5Q4wZ7v") or "").split(",")):
            bits = part.split("@")
            if len(bits) > 1 and bits[1].count(":") == 1:
                kind, item = bits[1].split(":")
                if kind in owned and item not in owned[kind]:
                    print(f"WARNING: ability {r.get('Ga5V42LZ')} {r.get('G4L0YIB2')!r} needs "
                          f"{'equipment' if kind == '21' else 'materia'} {item}, which doesn't exist here; "
                          "point it at the unit's TMR/STMR by hand", file=sys.stderr)
    # The same with an ability's unit list (`6p90IFnC`): the fork renumbered JP units (SeeD Elite Squall 208002907
    # -> 810001007) but his ring's Legendary Lion Emblem still named the JP id, so the game showed it as "for
    # exclusive unit(s) only" on him (2026-12-01).
    unit_ids = {str(r.get("3HriTp6B")) for r in taken.get("F_UNIT_MST", {}).values()}
    path = os.path.join(a.ours_mst, "F_UNIT_MST.ndjson")
    if os.path.exists(path):
        unit_ids |= {str(r.get("3HriTp6B")) for r in rows_of(path)}
    for r in taken.get("F_ABILITY_MST", {}).values():
        lst = str(r.get("6p90IFnC") or "")
        if lst and "@" not in lst:
            missing = [u for u in lst.split(",") if u not in unit_ids]
            if missing:
                print(f"WARNING: ability {r.get('Ga5V42LZ')} {r.get('G4L0YIB2')!r} is limited to unit(s) "
                      f"{','.join(missing)}, which don't exist here; point it at the ported unit's ids by hand",
                      file=sys.stderr)
    # An upgraded (crown) tier names its base ability in `iUIxB65H` (SeeD Elite Squall's Pride of SeeD tiers name
    # 1800004216). The fork renumbered JP abilities but left some tiers naming the JP base id (Onion Knight's Onion
    # Swordsmanship 1840010076 -> 1465280, which is 1840010064 in the fork). Awakening that crown crashed the iPhone
    # app (crash log: x2 = 1465280) and hid the next tier (2026-12-01). Warn; fix by hand: a main tier names its
    # recipe chain's root (F_SUBLIMATION_RECIPE_MST hxu12ZFS -> Q1n9iYgz), an unlocked sub-ability the base tier's sub.
    known = {str(r.get("Ga5V42LZ")) for r in taken.get("F_ABILITY_MST", {}).values()}
    path = os.path.join(a.ours_mst, "F_ABILITY_MST.ndjson")
    if os.path.exists(path):
        known |= {str(r.get("Ga5V42LZ")) for r in rows_of(path)}
    for r in taken.get("F_ABILITY_MST", {}).values():
        base = str(r.get("iUIxB65H") or "")
        if base not in ("", "0") and base not in known:
            print(f"WARNING: ability {r.get('Ga5V42LZ')} {r.get('G4L0YIB2')!r} names base ability {base}, "
                  "which doesn't exist here (a JP id?); point it at the fork's base tier by hand", file=sys.stderr)

    cards = taken.get("F_VISION_CARD_MST", {})
    if cards:
        _vision_art(a, cards)

    out_tables = {}
    ids = set(seeds)
    for name, rows in sorted(taken.items()):
        if not rows:
            continue
        t = tables[name]
        out_tables[name] = {"key": t["first"] if t["unique"] else None,
                            "rows": list(rows.values())}
        ids |= {str(r.get(t["first"])) for r in rows.values()}

    # Abilities a taken learning row names may exist here without any English text (Sephiroth's NV bonus 155260,
    # 2026-11-30); their text records come over with the rest.
    for row in taken.get("F_UNIT_SERIES_LV_ACQUIRE_MST", {}).values():
        ids |= set(TOK.findall(str(row.get("1Zsh27mS") or "")))
    ids |= leader_abilities
    # Items an awakening or NV EX level costs may exist here with no English text (the ten NV fragments, e.g.
    # Rain Fragment 250026500, showed as MST_ITEM_NAME_... on the phone, 2026-12-01): bring their text too.
    for name in ("F_UNIT_CLASS_UP_MST", "F_NV_EX_CLASS_UP_MST"):
        for row in taken.get(name, {}).values():
            ids |= {e.split(":")[1] for e in str(row.get("KCk8u0am") or "").split(",") if e.count(":") >= 2}
    texts = {}
    for path in sorted(glob.glob(os.path.join(a.fork, "text_decoded", "*.ndjson"))):
        name = os.path.basename(path)[:-7]
        ours_path = os.path.join(a.ours_text, name + ".ndjson")
        ours = {r["key"]: r.get("v") for r in rows_of(ours_path) if isinstance(r, dict) and "key" in r} \
            if os.path.exists(ours_path) else {}
        for r in rows_of(path):
            if not isinstance(r, dict) or "key" not in r:
                continue
            m = re.search(r"_(\d{5,})(?:_\d+)?$", r["key"])
            if m and m.group(1) in ids and ours.get(r["key"]) != r.get("v"):
                texts.setdefault(name, {})[r["key"]] = r.get("v")

    doc = {
        "_provenance": (f"{a.label}: rows and English text from the Exvius Offline fork's game data "
                        "(github.com/Elvlin/exvius-offline, data r36/r39), built by ios-server/devtools/"
                        "fork_units_build.py (local change 2026-11-30). Served by fork_units.py."),
        "label": a.label,
        "units": sorted(seeds),
        "tables": out_tables,
        "texts": texts,
    }
    os.makedirs(a.out, exist_ok=True)
    target = os.path.join(a.out, a.name + ".json")
    with open(target, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=1)
    for name, t in out_tables.items():
        replaced = sum(1 for r in t["rows"] if t["key"] and str(r.get(t["key"])) in tables[name]["have_pk"])
        print(f"{name:40} {len(t['rows']):4} rows" + (f" ({replaced} replace ours)" if replaced else ""))
    print("texts:", {k: len(v) for k, v in texts.items()})
    print("wrote", target)


if __name__ == "__main__":
    main()
