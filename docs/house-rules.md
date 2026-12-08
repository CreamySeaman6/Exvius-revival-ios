# House rules

Places where this install deliberately differs from the real game, or from the source it was ported from. If an online guide disagrees with what you see, check here first.

Sources: every "Local change on this install" entry in `CHANGELOG.md` (all 42 are dated 2026-11-22 or later; older entries are the upstream project's own work and aren't listed) and the "Local changes (this install)" section of `README.md`. Each row says where to read more. Started 2026-12-05.

How the tables are sorted:

1. **Rules and numbers we chose** are the real house rules: a guide would give a different answer.
2. **Server behaviour that differs from the real game** covers events, rotations and extras.
3. **Content added that Global doesn't have** covers JP/beta units and gear. The data is real, but a guide for the Global version won't list it.
4. **Display and ordering settings** are preferences, not rules.
5. **Not house rules** covers fixes that aim at the real behaviour. They're listed so they aren't mistaken for rules.

## 1. Rules and numbers we chose

| Rule | What differs from the real game | Where |
|---|---|---|
| Rain & Lasswell's Boost Skill fills the LB gauge for the first **5** turns | The JP wiki says 3 turns (the 10,000,000 HP barrier is 5 turns either way). The beta data, which is what is ported, says 5. Kept on purpose: R&L is the last unit in the game. | `fork_units/rain_lasswell.json` `_note`; CHANGELOG 2026-12-02 |
| Onyx Wings Sephiroth's and Fina's Boost Skills each deal a visible hit of **1500%** to all enemies at the start of battle and again at the start of the next 2 turns (Sephiroth: dark physical, scales with ATK; Fina: light magic, scales with MAG) | JP's version is 10% of enemy HP as fixed damage at the end of each of the first 3 turns, and the iPhone app has no such effect. A real attack hit (effect 1 or 15, with effect 132 queuing turns 2 and 3) scales with the unit's stat, killers and imperils, and shows damage numbers. 1500% is a number we chose (the user's call, 2026-12-07). A 15% unit would use 2250%. Replaced Sephiroth's earlier silent 250x gradual damage. | CHANGELOG 2026-12-07; `fork_units/onyx_wings_sephiroth.json` and `bonds_fina.json` `_note` |
| Sephiroth's Longcoat (FFVII REMAKE) also gives its +500 ATK to Onyx Wings Sephiroth | In JP his own coat (a REBIRTH one) does this, and no data has it, so the REMAKE coat's ability was widened to cover him. | CHANGELOG 2026-12-02 |
| Planet Destroyer Kuja's NV+ Limit Burst is set by hand to the **fire** version (209003210) | A hand choice on the port. | `debug/ported-units.md` (Kuja row) |
| Revolver (FFVIII), Phantom Crystal of Sorrow (KOG) and Mythril Ore (FFXV) (Lunafreya) are **hand-built** | JP stats and abilities were typed in by hand because no data has them. Icons are borrowed (Gold Crystal Shard, Mythril Armlet, Revolver). Values may differ slightly from the real items. | CHANGELOG 2026-12-01 |
| Event points for Land Swarming with Omega Spawn **Lvl 2–5 are estimates** | Lvl 1's values are real; the others were estimated. | CHANGELOG 2026-11-28 |
| Dark Visions' How to Play page shows **this server's scoring rules** | Scoring categories, each battle's base points and when a season ends are the server's own, not the real game's. | CHANGELOG 2026-12-01 |
| In the Arena, a loss still pays 10 points | Ranking, points and the medal exchange are computed by the server. Check real-game numbers before relying on them. | CHANGELOG 2026-12-01 |
| Reconstructed ability names (`exbonus_text.json`, 536 ids) | Global never named these abilities. Names follow Global's style, many taken from the fork, so a guide may spell them differently. | README "Reconstructed ability names" |

## 2. Server behaviour that differs from the real game

| Behaviour | What differs | Where |
|---|---|---|
| **Companions:** the list also offers copies of your own 5 strongest units | The real game's companions are other players' units. `EXVIUS_MIRROR_COMPANIONS` sets how many (0 turns it off). | CHANGELOG 2026-11-24 |
| **Friend units at NV+3** (`friends.yaml` `nv_ex_level`) | For example CloudMain is Cloud Strife at NV+3. | CHANGELOG 2026-11-22 |
| **One Clash of Wills tile and one Dark Visions tile, rotating weekly** | The real game shows many. Settings choose the season and the weeks each lasts. | CHANGELOG 2026-11-22, 2026-12-01 |
| **Seasons restart when they come back** | A season's progress (Clash levels and rewards, Dark Visions scores) starts over each time it returns. Unclaimed Fortuna rewards are mailed first. `EXVIUS_RANKED_RESET=0` keeps old progress. | CHANGELOG 2026-12-01 |
| **World of Visions: one event open at a time, no timer** | It stays open until its last dungeon is cleared, then the next event in Global's order opens. The other tiles are drawn with chains. The tiles are grouped together in the Vortex. | CHANGELOG 2026-12-01 |
| **Raids merged** from Elvlin's exvius-offline (14 raids) | Raid list isn't the Global one. | CHANGELOG 2026-11-22 |
| **A gear change that would use more copies of an item than you own** drops the extra copy off the unit that newly took it | The real game wouldn't let the edit start. | CHANGELOG 2026-12-01 |
| **Over-Level (Emperor Gigantuar) fusion** gives +1 EX Lvl per Gigantuar (up to 10) and no EXP | Implemented to match the game's behaviour, but the used Gigantuars aren't refunded and Over-Lvl Reset units aren't handled. | CHANGELOG 2026-11-22 |

## 3. Content added that Global doesn't have

All of this is real JP or beta data, ported with `ios-server/devtools/fork_units_build.py`. Units are **granted** (grant lines are in `ffbe-runlog.sh`), not summoned, except where a banner is listed. Awakening costs are the real ones (300 pearls or crystals and 3,000,000 gil for NV+).

- **New units:** SeeD Elite Squall (with a Featured Summon banner on the Limited Time tab), Light of Hope Onion Knight, KOG -Revenge of the Lost Nation-, Chosen King's Guide Lunafreya, Careena, Rain & Lasswell, Onyx Wings Sephiroth, Chosen Future King Noctis, Origin of Awakening Taivas, Destined Bloodline Lasswell, Blades of Revolution Rhus, Moon-Guided Paladin Cecil and Light that Weaves Bonds Fina (the last two via the 12-05 fixes to their existing ports), and A Shield to Protect Friends Daisy (ported 12-05).
- **NV and NV+ forms for existing units:** 27 units in the 12-01 batch (`docs/nv-batch-2026-12-01.md`), Young Hero Zack, Legendary Hero Sephiroth, and the NV forms of Eternal Radiance Elena, Richt and Hyoh & Panthera Ultimus.
- **Gear and abilities:** Astralayer Eos (302030300), the three beta materia (Taboo of Lucis, Resolve to Face Chaos (Lasswell), Prayer of the Priestess Who Tamed Omega), Square Vanström's text, the hand-built items in section 1.
- **Extra banner:** Blade Breaker Esther Featured Summon (Limited Time tab).
- **Art:** the beta's `unit6_common.cpk`, `item1_common.cpk`, `unit3_sg_common.cpk` and `visioncard3_common.cpk` are served from `data/fork-units/`. Some icons and Vision Card art are borrowed from shipped ones where no pack has the original (each file's `_note`).
- **Ability text:** Global-style names and descriptions replace placeholders ("Refer to long description", "Use ... once") in several files.

## 4. Display and ordering settings

| Setting | Value on this install | Effect |
|---|---|---|
| `EXVIUS_SUMMON_ORDER` | `newest` | Banners for ported units come right after the permanent summons, then Season 4 down to Season 1, Collab and Standard. |
| `EXVIUS_VORTEX_ORDER` | `1` | Story and limited-time events first, farming chambers last (Global's own order is `0`). |
| `EXVIUS_VORTEX_RANKED_ROTATION`, `EXVIUS_CLASH_SEASON` / `EXVIUS_DV_SEASON`, `EXVIUS_CLASH_WEEKS` / `EXVIUS_DV_WEEKS` | rotation on, defaults | See section 2. Saved in `server/state/ranked_rotation.json`. |
| `EXVIUS_WOV_GATE` / `EXVIUS_WOV_LOCK` / `EXVIUS_WOV_GROUP` / `EXVIUS_WOV_SEASON` | on | See section 2. Saved in `server/state/wov.json`. |
| `EXVIUS_FORK_UNITS` | on | `0` turns off every ported unit and item. |

## 5. Pending decisions

| Item | Status |
|---|---|
| Fina's Boost Skill damage | Done 2026-12-07 as the 1500% light magic hit above. Seen working in a fight 2026-12-07. |
| Fina's MP refill (100% MP at the start of each of 4 turns, rebuilt 2026-12-05) | Matches the JP wiki. First version (a regen effect) did nothing in a fight. Check again in a fight, in later battles of a multi-battle quest too. |

## 6. Not house rules (for reference)

These aim at the real behaviour. They're here so a fix isn't mistaken for a rule.

- Cecil's and Fina's STMR flat bonuses apply to their NV+ forms: the abilities already existed and listed only the pre-NV ids.
- STMR and TMR abilities, crown tiers and Vision Card abilities on ported units were repointed from JP ids to the ported ones, so they work as they did in JP (Squall, Onion Knight, KOG, Lunafreya, Careena, R&L, Taivas, Rhus and others).
- Taivas's, Rhus's, Destined Bloodline Lasswell's, Cecil's and Fina's Boost Skills, and every Triple/Quadruple Ability companion row, were rebuilt from effects the iPhone app lacks. They aim at the real behaviour (Altema and the JP wiki agree on turns and amounts).
- Square Vanström's +500 ATK stays limited to the Rhus unit it belongs to (an earlier edit that gave it to Blades of Revolution Rhus was reverted).
- Ramuh's and Carbuncle's esper rewards: the server swaps two that Global's data had crossed. The game data is unchanged.
- Turn-limit challenges count on quests the server rebuilt from the wiki. Unit-specific Master's Crowns are accepted and spent for ability awakening. World of Visions stages can be tapped.
- Crash and freeze fixes (crown upgrades, Squall's Pride of SeeD, LB levels 41–50 for Sephiroth and Knights of Grandshelt, tapping Rain/Lasswell/Fina NV forms, the Arena screens, party switching) and the faster replies.
- Gear and party handling: multi-party gear saves, "worn by" marks after switching parties, separate Arena and Colosseum party choices, Dark Visions party edits no longer undone at battle start.
- Icons, Vision Card art and English text for ported gear.
- Chain-family badges on the ported units' skills (Taivas, Rhus, Cecil, Fina, Rain & Lasswell) were added from the families the JP wiki shows, so they match the JP game.
