#!/usr/bin/env bash
# Convenience wrapper around `ffbe.py grant-items` for the item grants asked for most often.
# Run from anywhere; it cds to this script's own folder so `docker compose` finds docker-compose.yml.
# Written for bash 3.2 (macOS's shipped /bin/bash) as well as newer bash -- no associative arrays.
#
# Usage:
#   ./grant-presets.sh PRESET [COUNT]
#   ./grant-presets.sh custom TYPE:ID:COUNT [TYPE:ID:COUNT ...]
#   ./grant-presets.sh king-metal [COUNT]                 (a unit, kind 10 -- uses grant-units, not grant-items)
#   ./grant-presets.sh units MASTER_ID [COUNT]             (passthrough to ffbe.py grant-units)
#   ./grant-presets.sh vision-card VC_ID [COUNT] [LEVEL]   (passthrough to ffbe.py grant-vision-card)
#   ./grant-presets.sh series-points DOOR_ID [COUNT]       (passthrough to ffbe.py grant-series-points)
#   ./grant-presets.sh ex-doors [COUNT]                    (all 18 known series-points Door ids, 10 each)
#   ./grant-presets.sh pot-units-mini|pot-units|pot-units-king [COUNT]
#                                                           (the 7 Mini/normal/King Pot units -- real
#                                                           grantable UNITS, kind 10; see the long note below)
#   ./grant-presets.sh door-units-mini|door-units [COUNT]  (the 6 Mini/normal Door units -- also kind 10;
#                                                           no King tier)
#   ./grant-presets.sh trust INSTANCE_ID [AMOUNT] [CHANNEL]
#                                                           (passthrough to ffbe.py grant-trust; AMOUNT
#                                                           default 1000 -- harmlessly over-shoots and gets
#                                                           capped at the unit's own requirement, so this
#                                                           is effectively "max this unit's trust")
#   ./grant-presets.sh list
#
# COUNT (presets only) multiplies every row's count in that preset; default 1 (i.e. the amounts below as-is).
#
# Item ids below are confirmed against this repo's own data:
# - ore/cryst ids are from source/server/content/collection_points.json's most common exploration drops.
# - "writ" is CALAMITY_WRIT in source/server/ffbe_battle.py (20:290060400), the awakening material
#   EXVIUS_CALAMITY_WRIT_DROP governs. Exact in-game names for the ore/cryst ids aren't in this checkout
#   (they come from the shipped game data `fetch-data` downloads, not this repo) -- check the Bag screen
#   once to confirm what each id reads as on your save before granting a big stack.
# - "rare" ids are the raid-drop-tier awakening materials from source/server/gacha_raids.json's reward
#   labels (same 2900xxxxx item-id block as Calamity Writ): Divine Crystal 290050500, Fairies' Writ
#   290060000, Rainbow Bloom 290060100, Calamity Gem 290060200, Prismatic Horn 290060300, Calamity Writ
#   290060400.
# - "purecryst" ids are the 8 colors of Purecryst (top tier of the Alcryst/Milcryst/Heavicryst/Giancryst/
#   Purecryst ability-awakening progression), confirmed from source/server/raid_archive.json's milestone
#   reward labels: White 270000500, Black 270001000, Green 270001500, Power 270003000, Guard 270003500,
#   Healing 270004000, Support 270004500, Tech 270005000.
# - "currencies" is every event-exchange currency item (72 of them), from the "currency"/"currency_name"
#   field of each entry in source/server/content/event_exchanges.json's "exchanges" list (Auracite Shard,
#   Candy, Phantoma, Zombie Finger, etc.). Granting these is how you get the Moogle Guard Captain
#   (EXVIUS_CAPTAIN_MENU) to list every exchange at once: he only lists a currency you already hold at
#   least 1 of. King Mog/the Mog Minister only ever run ONE exchange each (this week's live event, or a
#   held currency's) -- EXVIUS_EXCHANGE_SCHEDULE does not open "all of them" there; see
#   ios-server/docker-compose.yml's comment on that setting. NOTE: "Super Trust Moogle" is NOT a grantable
#   item -- 106211340 here is the Super Trust Moogle EXCHANGE TICKET (the currency you trade in); the
#   moogle itself is a kind:10 trust-grant reward this server has no code path to grant directly.
# - "ulric-kukri" is equipment (type 21, NOT 20 -- see debug_grant.py's grant_items, which routes type 21
#   to PlayerState.grant_equipment so it lands in inventory.equipment, not the bag). Ids confirmed live on
#   the server from its own shipped F_EQUIP_ITEM_MST/F_TEXT_ITEM_EQUIP_NAME tables (2026-11-16): base True
#   Ulric's Kukri 301009300 (ATK 79) and the maxed enhancement 301009700 (ATK 211); the three steps between
#   them (301009400/301009500/301009600, ATK 112/145/178) are left out here, add with `custom` if wanted.
# - "king-metal" grants King Metal Minituar (F_UNIT_MST id 900020401, see EXVIUS_LAPIS_SHOP_EXCLUDE's
#   comment in docker-compose.yml) -- it's a UNIT (kind 10), not a bag item, so it goes through
#   `grant-units`/PlayerState.grant_unit, the same primitive a real unit reward uses, not `grant-items`.
# - "alcryst"/"milcryst"/"heavicryst"/"giancryst" are the 4 tiers below Purecryst in the same 8-color
#   ability-awakening progression (White/Black/Green/Power/Guard/Healing/Support/Tech), 1000 each. Ids
#   confirmed from source/server/content/raid_summons.json's "expanded" field: each color is a flat
#   5-row block +100 per tier (Alcryst -> Milcryst -> Heavicryst -> Giancryst -> Purecryst), e.g. White is
#   270000100/200/300/400/500. "cryst-all" grants every tier x1000 (Purecryst included, replacing its
#   smaller default of 20).
# - "forticite" is the 18 named Forticite colors (Red/Vermilion/Ruby/Yellow/Saffron/Amber/Blue/Cerulean/
#   Sapphire/Green/Viridian/Emerald/White/Ivory/Pearl/Violet/Lavender/Amethyst), 1000 each, ids 271000100
#   through 271001800 -- confirmed both from raid_summons.json and live on the server's own
#   F_TEXT_ITEM_NAME.ndjson (2026-11-16).
# - "brave-insignia-all" is every Brave Insignia variant (one per FF title/collab/season), 1000 each, 42
#   ids total -- found live on the server (not in this repo's data) via F_TEXT_ITEM_NAME.ndjson, 2026-11-18.
#   Replaces the old single-item "brave-insignia-ffxv" preset (260000260 is still in this list).
# - "noctis-fragments" is True King Noctis Fragment (250025000) + Regis Fragment (250025200), the pair
#   from the same catchup-bonus day (source/server/catchup_bonus.json id 1359), confirmed live on the
#   server. Default 50 each (fragments are usually needed in smaller counts than bulk materials; scale
#   with the COUNT argument same as any other preset).
# - "transcension-pearl" is item 293000100, 50 -- confirmed live on the server.
# - "azure-pearl" is item 1209002041, 50 -- confirmed from source/server/content/trust_exchange.json
#   ("Azure Pearl x10" exchange row, 20:1209002041:10).
# - Vision Cards (kind 27) need a real F_VISION_CARD_MST id, which (like equipment names) only exists in
#   the shipped game data this repo doesn't carry -- look it up on the server (search
#   F_TEXT_VISION_CARD_NAME.ndjson for the card's name, then that id's `aU3o2D4t` max-level field in
#   F_VISION_CARD_MST.ndjson), then `./grant-presets.sh vision-card VC_ID [COUNT] [LEVEL]`.
# - "ex-doors" grants all 18 unit-specific "Door" ids this server actually implements (kind 28 -- NOT a
#   bag item: PlayerState._grant_items routes them through series_point_award in exvius_actions_shops.py,
#   which credits EX points into a SPECIFIC unit's own power-up bank, keyed by that unit's series). This is
#   a small, FULLY ENUMERABLE SUPPLEMENTAL set from source/server/content/series_point_rewards.json --
#   only 3 units have one here: Y'shtola the Sorceress, Hero and Kira, each with 6 stat Doors
#   (HP/MP/ATK/DEF/MAG/SPR). The real SHIPPED F_UNIT_SERIES_POWER_UP_POINT_MST has one such block per unit
#   in the game (confirmed live, 157 rows just in this repo's supplement alone); `series-points DOOR_ID
#   [COUNT]` takes any id from either table. Default 10 of each of the 18 known doors.
# - "pot-units" is the REAL "HP/MP/ATK/DEF/MAG/SPR/LB Boost" family: these are UNITS (kind 10), not items
#   or series-points credits -- fusion-fodder enhancer units in the same "9xxxxxxxx" family as King Metal
#   Minituar (first_clear.py calls this category out by name: "Trust Moogles, cactuars, pots"). Confirmed
#   live on the server (F_UNIT_MST ids + F_TEXT_UNITS_NAME, 2026-11-16), 3 tiers x 7 stats = 21 units:
#     Tough (HP)  900000101 / 900000201 / 900000301   (Mini / normal / King)
#     Magi (MP)   900001101 / 900001201 / 900001301
#     Power (ATK) 900002101 / 900002201 / 900002301
#     Shield (DEF) 900003101 / 900003201 / 900003301
#     Smart (MAG) 900004101 / 900004201 / 900004301
#     Soul (SPR)  900005101 / 900005201 / 900005301
#     Burst (LB)  905000102 / 905000103 / 905000104
#   Goes through `grant-units` (the roster), not `grant-items`. "pot-units-mini"/"pot-units"/
#   "pot-units-king" each grant their one tier (7 units); COUNT (default 1) sets how many copies of each.
# - "door-units-mini"/"door-units" are the "Tough/Magi/Power/Shield/Smart/Soul Door" enhancement units --
#   same family as Pot units (kind 10, through `grant-units`), but their OWN id block (903001xxx, not
#   90000xxxx) and only 2 tiers (Mini/normal; no King, no Burst/LB variant). Confirmed live on the server
#   (F_UNIT_MST/F_TEXT_UNITS_NAME, 2026-11-16): Tough 903001101/903001102, Magi 903001201/903001202,
#   Power 903001301/903001302, Shield 903001401/903001402, Smart 903001501/903001502,
#   Soul 903001601/903001602 (Mini/normal). NOT the same thing as "ex-doors" (kind 28, a different,
#   unrelated mechanic despite the shared name).
# - "equip-set" is 4 equipment pieces (type 21, same PlayerState.grant_equipment path as "ulric-kukri"),
#   ids confirmed live on the server from F_TEXT_ITEM_EQUIP_NAME.ndjson (2026-11-16): Mystic Knight's
#   Turban (FFV) 403057800, Cloud's Clothes (FFVII REMAKE) 405024500, Crystal Gloves (FFX-2) 409070300,
#   Zack's Gloves (CCFFVIIR) 409075000.
# - "dual-form" is the Dual Form materia (type 22, id 504230370, confirmed live on the server from
#   F_TEXT_MATERIA_NAME.ndjson, 2026-11-16) -- Wondrous Flash Lightning's Trust Master Reward (+100%
#   equipment ATK when dual wielding). Goes through the plain `grant-items`/`grant_item` bag path (no
#   special routing needed, unlike equipment/units/vision cards).
# - "trust INSTANCE_ID [AMOUNT] [CHANNEL]" is the real way to raise a unit's trust (no "100% Trust Moogle"
#   unit exists to grant directly -- that's always the Super Trust Moogle, a kind:10 trust_percent/
#   trust_unit_id reward this server has no code path to grant). Uses PlayerState.gain_trust, the SAME
#   mechanism a quest-clear trust gain or trust fusion uses: 1000 = 100%, clamped at the unit's own
#   requirement (an overshoot like the 1000 default is always safe -- it just gets capped), and its Trust
#   Master reward (e.g. a TMR materia like Dual Form) is granted automatically, exactly once, the moment
#   100% is reached. INSTANCE_ID is the unit's roster instance id (from `status`), NOT its master_id.
#   CHANNEL 0 (default) = normal trust; 1 = NV/super trust, only meaningful on a 7-star unit.
set -euo pipefail
cd "$(dirname "$0")"

preset_rows() {
  case "$1" in
    ore-cryst)    echo "20:201000700:50 20:203000400:50 20:201001300:50 20:203000300:50" ;;
    magicite)     echo "20:201001500:20 20:107002000:20 20:107001300:20" ;;
    writ)         echo "20:290060400:5" ;;
    rare)         echo "20:290050500:40 20:290060000:40 20:290060100:40 20:290060200:40 20:290060300:40 20:290060400:40" ;;
    omniprism)    echo "20:900000001:10" ;;
    sptr-tickets) echo "20:106211340:1000" ;;
    purecryst)    echo "20:270000500:20 20:270001000:20 20:270001500:20 20:270003000:20 20:270003500:20 20:270004000:20 20:270004500:20 20:270005000:20" ;;
    alcryst)      echo "20:270000100:1000 20:270000600:1000 20:270001100:1000 20:270002600:1000 20:270003100:1000 20:270003600:1000 20:270004100:1000 20:270004600:1000" ;;
    milcryst)     echo "20:270000200:1000 20:270000700:1000 20:270001200:1000 20:270002700:1000 20:270003200:1000 20:270003700:1000 20:270004200:1000 20:270004700:1000" ;;
    heavicryst)   echo "20:270000300:1000 20:270000800:1000 20:270001300:1000 20:270002800:1000 20:270003300:1000 20:270003800:1000 20:270004300:1000 20:270004800:1000" ;;
    giancryst)    echo "20:270000400:1000 20:270000900:1000 20:270001400:1000 20:270002900:1000 20:270003400:1000 20:270003900:1000 20:270004400:1000 20:270004900:1000" ;;
    cryst-all)    echo "20:270000100:1000 20:270000600:1000 20:270001100:1000 20:270002600:1000 20:270003100:1000 20:270003600:1000 20:270004100:1000 20:270004600:1000 20:270000200:1000 20:270000700:1000 20:270001200:1000 20:270002700:1000 20:270003200:1000 20:270003700:1000 20:270004200:1000 20:270004700:1000 20:270000300:1000 20:270000800:1000 20:270001300:1000 20:270002800:1000 20:270003300:1000 20:270003800:1000 20:270004300:1000 20:270004800:1000 20:270000400:1000 20:270000900:1000 20:270001400:1000 20:270002900:1000 20:270003400:1000 20:270003900:1000 20:270004400:1000 20:270004900:1000 20:270000500:1000 20:270001000:1000 20:270001500:1000 20:270003000:1000 20:270003500:1000 20:270004000:1000 20:270004500:1000 20:270005000:1000" ;;
    forticite)    echo "20:271000100:1000 20:271000200:1000 20:271000300:1000 20:271000400:1000 20:271000500:1000 20:271000600:1000 20:271000700:1000 20:271000800:1000 20:271000900:1000 20:271001000:1000 20:271001100:1000 20:271001200:1000 20:271001300:1000 20:271001400:1000 20:271001500:1000 20:271001600:1000 20:271001700:1000 20:271001800:1000" ;;
    brave-insignia-all) echo "20:260000020:1000 20:260000030:1000 20:260000040:1000 20:1209001274:1000 20:260000090:1000 20:260000050:1000 20:260000080:1000 20:260000120:1000 20:260000100:1000 20:1209001294:1000 20:260000110:1000 20:260000130:1000 20:260000150:1000 20:260000140:1000 20:260000160:1000 20:260000170:1000 20:260000190:1000 20:260000200:1000 20:260000180:1000 20:260000220:1000 20:260000230:1000 20:260000240:1000 20:260000250:1000 20:260000260:1000 20:260000280:1000 20:260000300:1000 20:260000290:1000 20:260000010:1000 20:260000310:1000 20:260000330:1000 20:260000320:1000 20:260000210:1000 20:260000350:1000 20:260000340:1000 20:260000370:1000 20:260000380:1000 20:260000390:1000 20:260000070:1000 20:260000060:1000 20:260000360:1000 20:260000400:1000 20:260000440:1000" ;;
    tk-noctis-fragments)    echo "20:250025000:50 20:250025200:50" ;;
    ascension-pearl)  echo "20:293000200:50" ;;
    transcension-pearl)  echo "20:293000100:50" ;;
    azure-pearl)         echo "20:1209002041:500" ;;
    currencies)   echo "20:106302700:10 20:106314400:10 20:106303300:10 20:235017200:10 20:106307900:10 20:106315000:10 20:106300100:10 20:106306200:10 20:106305600:10 20:1209001544:10 20:106305800:10 20:106300800:10 20:106310600:10 20:106300400:10 20:1106300101:10 20:106309600:10 20:106306800:10 20:1106300102:10 20:106302900:10 20:106308400:10 20:106307000:10 20:106308900:10 20:106304800:10 20:106309100:10 20:106304000:10 20:106305000:10 20:1209001273:10 20:106212070:10 20:106304600:10 20:106310900:10 20:106305400:10 20:106301600:10 20:1209001538:10 20:106301100:10 20:1209000928:10 20:106316500:10 20:106300700:10 20:106306500:10 20:1209000833:10 20:106300900:10 20:106305200:10 20:106307700:10 20:1209000834:10 20:106302400:10 20:106310000:10 20:106301200:10 20:106307200:10 20:106300300:10 20:106303800:10 20:1209001114:10 20:106309800:10 20:106300600:10 20:106310300:10 20:106211240:10 20:106308100:10 20:106308700:10 20:106211340:10 20:106310800:10 20:106314600:10 20:106315700:10 20:106303100:10 20:106304200:10 20:106304400:10 20:106300200:10 20:106303600:10 20:1209001336:10 20:106306400:10 20:106307500:10 20:106301400:10 20:106300500:10 20:106307400:10 20:1209001694:10" ;;
    ulric-kukri)  echo "21:301009300:1 21:301009700:1" ;;
    equip-set)    echo "21:403057800:1 21:405024500:1 21:409070300:1 21:409075000:1" ;;
    dual-form)    echo "22:504230370:1" ;;
    all)          echo "20:201000700:50 20:203000400:50 20:201001300:50 20:203000300:50 20:201001500:20 20:107002000:20 20:107001300:20 20:290050500:40 20:290060000:40 20:290060100:40 20:290060200:40 20:290060300:40 20:290060400:40 20:270000500:20 20:270001000:20 20:270001500:20 20:270003000:20 20:270003500:20 20:270004000:20 20:270004500:20 20:270005000:20" ;;
    *) return 1 ;;
  esac
}

usage() {
  echo "Usage: $0 PRESET [COUNT]   or   $0 custom TYPE:ID:COUNT [...]   or   $0 list"
  echo "Presets:"
  for name in ore-cryst magicite writ rare purecryst alcryst milcryst heavicryst giancryst cryst-all \
              forticite brave-insignia-all tk-noctis-fragments transcension-pearl azure-pearl \
              currencies ulric-kukri equip-set dual-form all; do
    echo "  $name: $(preset_rows "$name")"
  done
}

if [ $# -lt 1 ]; then
  usage
  exit 1
fi

cmd="$1"
shift || true

if [ "$cmd" = "list" ]; then
  usage
  exit 0
fi

if [ "$cmd" = "custom" ]; then
  if [ $# -eq 0 ]; then
    echo "Usage: $0 custom TYPE:ID:COUNT [TYPE:ID:COUNT ...]"
    exit 1
  fi
  exec docker compose exec server python3 /app/ffbe.py grant-items "$@"
fi

if [ "$cmd" = "king-metal" ]; then
  count="${1:-1}"
  if ! [[ "$count" =~ ^[0-9]+$ ]] || [ "$count" -lt 1 ]; then
    echo "COUNT must be a positive integer, got '$count'."
    exit 1
  fi
  exec docker compose exec server python3 /app/ffbe.py grant-units 900020401 "$count"
fi

pot_tier=""
case "$cmd" in
  pot-units-mini) pot_tier=1 ;;
  pot-units)      pot_tier=2 ;;
  pot-units-king) pot_tier=3 ;;
esac
if [ -n "$pot_tier" ]; then
  count="${1:-1}"
  if ! [[ "$count" =~ ^[0-9]+$ ]] || [ "$count" -lt 1 ]; then
    echo "COUNT must be a positive integer, got '$count'."
    exit 1
  fi
  # Tough(HP)/Magi(MP)/Power(ATK)/Shield(DEF)/Smart(MAG)/Soul(SPR) are 90000{0..5}{tier}01; Burst Pot
  # (LB) is its own 905000{1,2,3} id, one tier lower in its last digit (Mini=1, normal=2, King=3).
  stat_ids=""
  for n in 0 1 2 3 4 5; do
    stat_ids="$stat_ids 90000${n}${pot_tier}01"
  done
  case "$pot_tier" in
    1) burst_id=905000102 ;;
    2) burst_id=905000103 ;;
    3) burst_id=905000104 ;;
  esac
  for unit_id in $stat_ids "$burst_id"; do
    echo "docker compose exec server python3 /app/ffbe.py grant-units $unit_id $count"
    docker compose exec server python3 /app/ffbe.py grant-units "$unit_id" "$count"
  done
  exit 0
fi

door_tier=""
case "$cmd" in
  door-units-mini) door_tier=1 ;;
  door-units)      door_tier=2 ;;
esac
if [ -n "$door_tier" ]; then
  count="${1:-1}"
  if ! [[ "$count" =~ ^[0-9]+$ ]] || [ "$count" -lt 1 ]; then
    echo "COUNT must be a positive integer, got '$count'."
    exit 1
  fi
  # Tough/Magi/Power/Shield/Smart/Soul Door are 903001{1..6}0{tier} (Mini=1, normal=2; no King tier).
  for n in 1 2 3 4 5 6; do
    unit_id="903001${n}0${door_tier}"
    echo "docker compose exec server python3 /app/ffbe.py grant-units $unit_id $count"
    docker compose exec server python3 /app/ffbe.py grant-units "$unit_id" "$count"
  done
  exit 0
fi

if [ "$cmd" = "units" ]; then
  if [ $# -eq 0 ]; then
    echo "Usage: $0 units MASTER_ID [COUNT]"
    exit 1
  fi
  exec docker compose exec server python3 /app/ffbe.py grant-units "$@"
fi

if [ "$cmd" = "vision-card" ]; then
  if [ $# -eq 0 ]; then
    echo "Usage: $0 vision-card VC_ID [COUNT] [LEVEL]"
    exit 1
  fi
  exec docker compose exec server python3 /app/ffbe.py grant-vision-card "$@"
fi

if [ "$cmd" = "series-points" ]; then
  if [ $# -eq 0 ]; then
    echo "Usage: $0 series-points DOOR_ID [COUNT]"
    exit 1
  fi
  exec docker compose exec server python3 /app/ffbe.py grant-series-points "$@"
fi

if [ "$cmd" = "trust" ]; then
  if [ $# -eq 0 ]; then
    echo "Usage: $0 trust INSTANCE_ID [AMOUNT] [CHANNEL]"
    exit 1
  fi
  instance_id="$1"
  shift || true
  amount="${1:-1000}"
  shift || true
  exec docker compose exec server python3 /app/ffbe.py grant-trust "$instance_id" "$amount" "$@"
fi

if [ "$cmd" = "ex-doors" ]; then
  count="${1:-10}"
  if ! [[ "$count" =~ ^[0-9]+$ ]] || [ "$count" -lt 1 ]; then
    echo "COUNT must be a positive integer, got '$count'."
    exit 1
  fi
  for door in 214000611 214000612 214000613 214000614 214000615 214000616 \
              311000111 311000112 311000113 311000114 311000115 311000116 \
              346000211 346000212 346000213 346000214 346000215 346000216; do
    docker compose exec server python3 /app/ffbe.py grant-series-points "$door" "$count"
  done
  exit 0
fi

if ! preset="$(preset_rows "$cmd")"; then
  echo "Unknown preset '$cmd'."
  usage
  exit 1
fi

multiplier="${1:-1}"
if ! [[ "$multiplier" =~ ^[0-9]+$ ]] || [ "$multiplier" -lt 1 ]; then
  echo "COUNT must be a positive integer, got '$multiplier'."
  exit 1
fi

rows=()
for entry in $preset; do
  type_id="${entry%:*}"
  count="${entry##*:}"
  rows+=("${type_id}:$((count * multiplier))")
done

echo "docker compose exec server python3 /app/ffbe.py grant-items ${rows[*]}"
docker compose exec server python3 /app/ffbe.py grant-items "${rows[@]}"
