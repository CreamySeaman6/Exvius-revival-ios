# Changelog

Each entry is one update to this repo. To update: in your repo folder run `git pull`, then from `ios-server` run `docker compose build`, `docker compose run --rm server fetch-data` and `docker compose up -d`. Your save isn't touched. Open the game twice afterwards so it picks up the new data. If you downloaded the ZIP instead of using git, see **Updating** in the README.

## 2026-12-07: Daisy's Cover - Physical upgrade crash fixed; Boost Skill damage for Sephiroth and Fina rebuilt

*Local change on this install, not yet in upstream.*

- Upgrading A Shield to Protect Friends Daisy's Cover - Physical crashed the app. Her Cover - Physical I (1800018171) upgraded into the shipped III and V (709020, 709021), whose upgrade chain starts at another unit's ability, so the app dereferenced a null pointer. She now has her own III and V (1800018172, 1800018173), recipes 810202025 and 810202026 point at them, and the Triple/Quadruple exclude lists name her ids. A check of all 203 upgrade recipes in every ported unit found no other bad link (Squall's three "missing" ids are older). Rule: a recipe's target must have the same base tier (`iUIxB65H`) as the root of the source's chain.
- Onyx Wings Sephiroth's Boost Skill (1899000007) and Light that Weaves Bonds Fina's (new 1899000023) now deal a visible hit to all enemies at the start of battle and again at the start of the next 2 turns (effect 132 queues 1899000021/22 and 1899000024/25). Sephiroth: dark physical (effect 1), Fina: light magic (effect 15), 1500% each. It replaces Sephiroth's silent gradual damage and fills the open gap for Fina's missing 10%-HP damage. Fina's passive 1800018366 is now `103@103` (MP refill plus the hit). Listed in `docs/house-rules.md`. Untested in a fight. Text version 52.

## 2026-12-06: Beta data r44 and r45 pulled in; one R&L link fixed

*Local change on this install, not yet in upstream.*

- The beta (github.com/Elvlin/exvius-offline-beta) published data r42 to r45 on 2026-12-03 to 12-05. Downloaded `exvius-content-r44.zip` and `exvius-content-r45.zip` (the decoded tables inside each are full tables) and built `data/beta/merged_r45/` (the old `merged/` plus r44 and r45 copied over; `merged/` itself is unchanged, so every earlier port still rebuilds the same). Raw zips are in `data/beta/dl/`; extracted tables and banner art in `data/beta/r44/` and `data/beta/r45/`. r42 (unit movies) and r43 (ID audit) were not downloaded.
- Checked all seven ported units against the new tables. The beta now fixes the same stale-id rows we had fixed by hand (normal Attack, Triple/Quadruple and their children for Taivas, Rhus, Cecil, Fina, Destined Lasswell and Daisy), and the values match ours. Our files already carry the unit-limit, Boost Skill and chain-badge differences on purpose.
- One real fix: Rain & Lasswell's True Undermine +1 (1800030078) had its base tier set to the shipped id 231393 (another unit's True Undermine); it now names R&L's own True Undermine (1800030063), as the beta's release note ("Ability Awakening ... Rain & Lasswell") and its r44 data do. Only this row was affected in any of the seven ports (checked every base-tier link).
- Not taken: the beta narrows Rain and Lasswell's Trusted Blades to the pre-NV unit id; ours keeps both ids on purpose. The beta's Daisy Sorcery Guard still excludes the shipped Cover id 243392; ours keeps her own 1800018171.
- New in r44/r45, not ported yet: Rhus -Esper of Destruction-, Burning Blitz Soul Wakka, Alaya Rundall, Dark Roca, Rebel Soldier Guy, Black Thunder Claw Calice, Oracle of Legend Snovlinka, Black-Robed Witch Helena (with her staff, headdress, materia and fragment), plus 17 Dark Visions summon tickets.
- Files: `source/server/content/fork_units/rain_lasswell.json`. Deployed with `docker cp` and a restart.

## 2026-12-05: A Shield to Protect Friends Daisy is ported from the beta

*Local change on this install, not yet in upstream.*

- New unit A Shield to Protect Friends Daisy (810004607, NV+ 810004627), built with `fork_units_build.py` into `content/fork_units/friends_daisy.json` and then given every fix learned on the first five ported units (see `memory/port-fix-checklist-2026-12-05.md`):
  - Four rows named other abilities by JP-era numbers (her normal Attack, Triple Physical Guard, Triple Sorcery Guard, Lead of "Of Swords and Shields"); they now name the real ids and the child rows (1800020025, 1800020027, 1800020029, 1800020100) are ported.
  - Triple Physical Guard / Triple Sorcery Guard have the passive and the command row (id+1) with the same new ids; the Sorcery one excludes Cover - Physical I as 1800018171 (the id she owns), III and V as 709020/709021, plus Physical Role and Last Catharsis.
  - Daisy's Hat (STMR, +500 ATK/DEF/SPR) now lists both 810004607 and 810004627. Her trust passive (+2000 ATK) is satisfied by the TMR materia or the STMR hat.
  - Chain-family badges: Earth/Wind/Light Act and Last Catharsis show Absolute Mirror of Equity, Scene of the Fight shows Bolting Strike (JP wiki).
- She has no Boost Skill (the wiki and Altema agree). Her Warring Spirit fills the LB gauge once at the start of battle (same 6000 as the other units' Boost Skill fills); Preemptive LB Boost adds LB damage for 5 turns.
- Awakening: 300 "The Girl Protecting the Hollow's Wormhole Azure Pearl" (882000426, the same item Fina uses) and 3,000,000 gil for NV+; EX+1/2/3 take 50/100/200 of her fragments (882000354) and 1/2/2 Transcension Pearls.
- Not changed: her Overdrive for Transcendent allies uses effect type 176 (a party-wide damage boost the app lacks), exactly as the Overdrives of Taivas, Rhus, Cecil, Fina and Rain & Lasswell do. The Flowers of the Battlefield variant uses supported effects. Untested in a fight.

## 2026-12-05: Chain-family badges for Taivas, Rhus, Cecil, Fina and Rain & Lasswell

*Local change on this install, not yet in upstream.*

- The little badges on a skill (for example BS = Bolting Strike, AMoE = Absolute Mirror of Equity, CWA = Chaos Wave Awakened) come from `F_CHAIN_FAMILY_DETAIL_MST`, one row per ability. The beta had no rows for these units' skills, so none showed. Added 43 rows, using the family printed beside each skill on the JP wiki:
  - Taivas: Vattarsvard AMoE; Helt Sverd and Andasverd BS.
  - Rhus: the four sword skills (Wave-Piercing, Lightning Flash, Vanguard Stoneblade, Radiant) and Dimidius AMoE; Exceed Sonic - Scatter BS.
  - Cecil: the three Sacred Fangs and Double Phase AMoE; Dark Claws BS.
  - Fina: the four Arrow skills and Souls Strike BS.
  - Rain & Lasswell: Ice and Flame AMoE; Soul Fusion, Twin Ruin/Dual Rend and the eight Infinity Nova skills BS; the eight Infinity skills CWA.
- Where a skill is a menu row that casts a second row (type 130), both rows are listed, as the beta does.
- Not done: Destined Bloodline Lasswell (no wiki page was checked), and Limit Bursts (the wiki lists a "walk" family for them, but the menu doesn't show a badge on LBs).

## 2026-12-05: Fina's Boost Skill refills MP at the start of each of 4 turns

*Local change on this install, not yet in upstream.*

- The first version used the gradual-MP-regen effect (type 30) with a guessed value, and in a fight her MP didn't move. The JP wiki says "Recover MP (100%) to caster at the beginning of the turn for 4 turns", so the helper (1899000017) now restores 100% MP at battle start (type 64, as in the shipped Convert ability) and casts three copies (1899000018, 1899000019, 1899000020) after 1, 2 and 3 turns (type 132), built like Taivas's LB Max helper.
- Still not done: her fixed damage of 10% of enemy HP at the end of turns 1 to 3 (see `docs/house-rules.md`, pending decisions).

## 2026-12-05: Normal attacks, battle-start buffs and support skills of the ported units were empty shells; their child rows are added

*Local change on this install, not yet in upstream.*

- Same cause as the Triple Ability menu: about 60 ability rows of Taivas, Rhus, Cecil, Fina and Destined Bloodline Lasswell (plus the Triple Ability command rows of Noctis and Lasswell) trigger a second "child" row (the next id up) that holds the real effect, and named it by a JP-era number. The game's own abilities always name it by id, so the phone couldn't find it, and the builder, following ids, never ported those rows. Taivas's status panel was empty at the start of a fight for this reason (Runda's Partner and Bond with Yshe never fired).
- Pointed 61 parameters (types 100, 102, 103, 130, 132) at the real ids in `origin_taivas`, `revolution_rhus`, `moon_cecil`, `bonds_fina`, `destined_lasswell`, `chosen_king_noctis` and `onyx_wings_sephiroth`, and ported the 64 child rows with their text and fields into `content/fork_units/beta_children.json`. Affected: all four units' normal Attack (Taivas hits all enemies and fills the LB gauge); Taivas's Runda's Partner and Bond with Yshe; Fina's Daughter of the Will of Light, Azure Veil, Light's Blessing, Diminish Guard, Souls Strike, Blue Lotus Morning Dew's Reraise and her field skills; Cecil's Paladin Cover, Evil-Smiting Radiance, I...Will Protect You!, I'm Counting on You!, Paladin's Domain, Domain of the Valiant Paladin and his three battle-start casts.
- Not changed: one remaining old number in Onyx Wings Sephiroth's Triple Ability (1521172) has no match in any data.
- No new effect types: every new row uses types the shipped table already has.

## 2026-12-05: Triple/Quadruple Ability passives point at the real command rows

*Local change on this install, not yet in upstream.*

- Adding the command rows (below) wasn't enough: the passive Triple/Quadruple Ability rows of Taivas, Rhus, Cecil and Fina still named JP-era ability ids in their parameters (for example 1558011 for Taivas), so the game couldn't find the command row and the skill stayed out of the battle menu. Rain & Lasswell's passive already names the new ids, which is why hers showed. All seven passives now use the same parameters as their command rows (1800020103, 1800020166, 1800020214, 1800018656, 1800018703, 1800019957, 1800019959).

## 2026-12-05: House rules file started; Rain & Lasswell's 5-turn LB fill is the first entry

*Documentation only, no data change.*

- Added `docs/house-rules.md`, then filled it from every local-change entry in this file and the README. It lists the rules and numbers we chose, server behaviour that differs from the real game, ported content, display settings, pending decisions and, for reference, the fixes that are not rules. First decided entry: Rain & Lasswell's Boost Skill keeps filling the LB gauge for 5 turns (the beta data) although the JP wiki says 3; kept on purpose. Fina's Boost Skill damage is listed as a pending decision.

## 2026-12-05: Light that Weaves Bonds Fina's Boost Skill restores MP (damage part is a follow-up)

*Local change on this install, not yet in upstream.*

- Her Boost Skill (1800018366) used JP-only effects 110 and 112, so it showed "No Effect". Per the JP wiki it restores MP (100%) at the start of each of the first 4 turns, and deals 10% of enemy HP as fixed damage to all enemies at the end of each of the first 3 turns. The MP part is rebuilt: it casts "Boost Skill: MP Refill" (1899000017) at battle start, a gradual MP restore (effect 30) with a large value for 4 turns. The value is a guess about how that effect reads its numbers; check it in a fight.
- **Follow-up, not done:** the 10% HP damage. The phone has no "percent of enemy HP" effect, so it needs an approximation (for example gradual magic damage scaled to her MAG, as Sephiroth's was scaled to his ATK). That number would be a house rule, so it needs a decision.

## 2026-12-05: Moon-Guided Paladin Cecil's Boost Skill grants its HP barrier

*Local change on this install, not yet in upstream.*

- His Boost Skill (1800018225) used JP's effect 111 (10,000,000 HP barrier for 4 turns), which in Global is "Detach" (remove stat reductions from allies), so he got no barrier. It now casts a new "Boost Skill: HP Barrier" (1899000016) at battle start: a 10,000,000 HP barrier on himself for 4 turns, as on Altema's page for him. Not changed: Fina's Boost Skill (110 + 112, "MP Boost / Boost attack [Follow-up]"), which still needs a source page.

## 2026-12-05: Triple and Quadruple Ability appear in the battle menu for Taivas, Rhus, Cecil and Fina

*Local change on this install, not yet in upstream.*

- Each Triple/Quadruple Ability is two rows: the passive (shown on the unit screen) and a command row, the next id up, which is what the battle menu lists. Only the passive had been ported for these four, so the skill never appeared in battle. Added 1800020104 (Taivas), 1800020167 and 1800020215 (Rhus), 1800018657 and 1800018704 (Cecil), 1800019958 and 1800019960 (Fina). Rain & Lasswell's pair was already complete.
- Open: Cecil's passives name a skill with the id 1525230 that exists in no table here, so his multi-cast may have nothing to apply to.

## 2026-12-05: Boost Skill works for Origin of Awakening Taivas, Blades of Revolution Rhus and Destined Bloodline Lasswell

*Local change on this install, not yet in upstream.*

- Their Boost Skill (1800015526) showed "No Effect" and the app crashed on launching the first attack in battle. JP's version uses effect type 109, which the iPhone app doesn't have. It is rebuilt the way Rain & Lasswell's was: it casts "Boost Skill: LB Max" (1899000013) at battle start, filling the LB gauge to max, then again at the start of turns 2 and 3 (1899000014, 1899000015). Taivas's page on Altema gives "LB gauge MAX at the start of each of the first 3 turns".
- Not changed: Fina's Boost Skill (1800018366) also uses types the app lacks (110, "MP Boost / Boost attack [Follow-up]").

## 2026-12-05: Astralayer Eos ported; Square Vanström named, and its +500 ATK reaches NV/NV+ Rhus

*Local change on this install, not yet in upstream.*

- **Astralayer Eos** (302030300: one-handed sword, ATK 256, MAG 209; Shining Dawn 100% killer and Sworn Warrior of Crystal, +500 ATK, only for Curse of Immunity Melissa's ids 401014307/401014317) is now served. It is a different item from the global "Astraea Eos" (1100000742, Eternal Radiance Elena's two-handed STMR), which is unchanged. The STMR copy 880000197 isn't ported.
- **Square Vanström** (302025700, Rhus's sword) showed `MST_EQUIP_ITEM_NAME_302025700` and no ability text; the name, description and the two ability names now exist. Its abilities are unchanged: the +500 ATK (Rending Sword of Turbulent Waves) stays limited to the Leviathan-blessing Rhus unit (100043707/100043717), whose gear this is, so Blades of Revolution Rhus doesn't get it. (An earlier version of this entry added his ids; removed the same day.)

## 2026-12-05: Three beta abilities ported for the R&L team

*Local change on this install, not yet in upstream.*

- **Taboo of Lucis** (1820000482: ATK +80%, +75% vs humans, fairies, insects and undead), **Resolve to Face Chaos (Lasswell)** (881000145: +100% vs dragons and fairies, +100% equipment ATK single-wielding) and **Prayer of the Priestess Who Tamed Omega** (881000159, Legend of Origin Snovlinka's materia: ATK/MAG +50%, +100% vs aquatics and machines) were only in the beta. All three work for any unit and fit a normal ability slot. Added in `content/fork_units/beta_abilities.json` (built with `--by-id`). Text GENERATION 42.

## 2026-12-05: Cecil's and Fina's STMR flat stats work on their NV+ forms

*Local change on this install, not yet in upstream.*

- Moon-Guided Paladin Cecil's Paladin Who Wields the Holy Blade (1800016107, ATK +1000 / SPR +500, Ragnarok (FFIV)) and Light that Weaves Bonds Fina's Hat of Fina the World Traveler (1800016168, MAG +500, Ciel Bleu) were limited to the base forms (810002407, 810004707), so the NV+ forms (810002427, 810004727) got no flat stat. Both now list both forms, like Taivas's, Rhus's and Rain & Lasswell's. Fixed in `moon_cecil.json` and `bonds_fina.json`.

## 2026-12-03: World of Visions stages can be tapped

*Local change on this install, not yet in upstream.*

- Tapping a stage on a World of Visions dungeon map dimmed the screen and nothing opened. The map only opens a stage of mission type 0 (or 3), and World of Visions stages are type 12. The mission table the phone downloads now gives the active event's stages type 0 (`EXVIUS_WOV_STAGE_TYPE=0` turns this off). The table has a new version, so the phone downloads it again once.
- The map treats a dungeon's first stage as already passed and offers the second one, while the server expected the first. The server now accepts the stage the map offers.

## 2026-12-04: Real icons for the other ported units' gear and fragments

*Local change on this install, not yet in upstream.*

- `item2_common.cpk` (now version 1031) adds 10 JP icons from the DaddyRaegen dump: True Ring of Radiant Light (item_2250345), True Masamune (FFVII REBIRTH) (item_2040052), True Raging Tempest (item_2030058), True Lasswell's Clothes (item_2170190), Caledfwlch Medal of Valor (item_2250374) and the fragments of Chosen Future King Noctis (item_1040916), Onyx Wings Sephiroth (item_1040956), Origin of Awakening Taivas (item_1041001), Destined Bloodline Lasswell (item_1040991) and Blades of Revolution Rhus (item_1040995). Matched by look and by the beta's icon-id order. Those items no longer borrow other icons. Untested on the phone.

## 2026-12-03: Real icons for Rain & Lasswell's STMR, fragment and the Boost Skill

*Local change on this install, not yet in upstream.*

- The served item packs are rebuilt with three real JP icons from github.com/DaddyRaegen/ffbe_asset_dump: `item2_common.cpk` (now version 1028) adds `item_2030059.png` (Crimson Saber & Purple Lightning) and `item_1041002.png` (Rain & Lasswell Fragment); `item1_common.cpk` (now 1170) adds `ability_6000500.png` (the BOOST icon). Built with `ios_art.build`; every earlier file is unchanged. Rain & Lasswell's STMR and fragment no longer borrow other icons, and every ported Boost Skill shows the BOOST icon.
- Fix the same day: the first rebuild (1027/1169) crashed the iPhone app on load. These packs store their header and TOC as plain `@UTF` (chunk flag 0xFF), and the builder masked them. `ios_art.build` now keeps each table as the original stores it, and the fork packer's size fields.

## 2026-12-03: English text for Onion gear and a Vision Card

*Local change on this install, not yet in upstream.*

- Later the same day: the card itself also had no English name or description in the served data, so it showed up nameless. Added (GENERATION 41).
- The Vision Card I Wanted to Go with You (209000301) had no English for its three abilities, and five Onion gear abilities (Onion Sword, Helm, Boots, Gauntlets) only said "Refer to long description", which doesn't exist. New file `content/fork_units/onion_gear_texts.json`; text cache GENERATION 40.

## 2026-12-03: Origin of Awakening Taivas, Destined Bloodline Lasswell, Blades of Revolution Rhus

*Local change on this install, not yet in upstream.*

- Three units from the fork's beta, each with an NV+ form and a 2000% ATK/MAG leader skill: Taivas (Elite Soldiers), Lasswell (The Rebellion; 1700% to Lightning) and Rhus (The Guardians). Files: `content/fork_units/{origin_taivas,destined_lasswell,revolution_rhus}.json`.
- Their STMR abilities named only the base form; both forms now. Six item icons and the Boost Skill icon are in no pack, so they borrow shipped ones (each file's `_note`). Onyx Wings Sephiroth's and Rain & Lasswell's files now use the same Boost Skill icon.

## 2026-12-03: Fix app freeze with SeeD Elite Squall

*Local change on this install, not yet in upstream.*

- Squall's Pride of SeeD battle-start effect (1800004268) pointed at itself as its base tier since the 2026-12-01 crown fix; the app hung on it (watchdog kills on 2026-12-02 and 2026-12-03 with the same stack). Its base tier is now 0.

## 2026-12-03: Careena

*Local change on this install, not yet in upstream.*

- Added Careena (810000607/810000617, NV+ 810000627/810000637) from the Exvius Offline fork's data (`content/fork_units/careena.json`). Art comes from packs already served.
- Fixed fork data slips: three ability chains pointed at JP base ids; the STMR ability and the NV EX materia A New Dream were limited to JP unit ids (one of them Yun's here). All now point at Careena's own rows and forms.
- `ios_texts.py` GENERATION 38.

## 2026-12-02: Season 5 units from the fork's beta: Rain & Lasswell, Onyx Wings Sephiroth, Noctis, and three more NV forms

*Local change on this install, not yet in upstream.*

- Added Rain & Lasswell (810005107, NV+ 810005127), Onyx Wings Sephiroth (810002007/810002027) and Chosen Future King Noctis (891000054/891000055) from the Exvius Offline fork's **beta** repo (github.com/Elvlin/exvius-offline-beta, data r40/r41), which is where its Season 5 content shipped. They're granted, with no banner; each awakens to NV+ with 300 pearls/sapphires and 3,000,000 gil. Grant lines are in the runlog.
- Added the NV forms of Eternal Radiance Elena (401014827), Richt (401014927) and Hyoh & Panthera Ultimus (401015627). They were left out of the 2026-12-01 NV batch because no pack had their sprites; the beta's `unit3_sg_common.cpk` does.
- Art: the beta's `unit6_common.cpk`, `item1_common.cpk`, `unit3_sg_common.cpk` and `visioncard3_common.cpk` are now served from `data/fork-units/` (each holds every file of the pack it replaces). The phone downloads about 150 MB in the background the first time.
- Real Vision Card art for Onward to the Floating City (KOG) and Farewell to Lunafreya (Lunafreya, Noctis), which borrowed other cards' art until now. Crystal's Revelation (Onion Knight) and Acting Debut! (FFVIII) still borrow.
- The TMRs of Noctis and Onyx Wings Sephiroth, Rain & Lasswell's STMR, and the three units' fragments showed a white square: their icons aren't in any pack (ours, the beta's, or the DaddyRaegen dump). They now use the closest shipped icon: Ring of the Lucii (the same ring), Masamune (FFVII REMAKE), Crimson Saber Provectus, and the Rain, Legendary Hero Sephiroth and True King Noctis fragments.
- Sephiroth's Longcoat (FFVII REMAKE) now gives its +500 ATK to Onyx Wings Sephiroth too (there's no REBIRTH coat in any data).
- Vision Cards and materia that NV EX levels give showed their internal name (e.g. `MST_VISION_CARD_NAME_207001401` for Bougenhagen's Observatory, Onyx Wings Sephiroth's NV EX 3 reward). 34 of them had no English text in our data; it now comes from the beta (`nv_reward_texts.json`).
- Onyx Wings Sephiroth's Boost Skill now works: at the start of battle it deals dark physical damage (250x) to all enemies every turn for 3 turns. JP's version (10% HP damage at the end of each turn) uses a mechanic the iPhone app doesn't have, so it's rebuilt from Global's gradual-damage effect and scales with his ATK.
- Rain & Lasswell's Boost Skill now works: a 10,000,000 HP barrier for 5 turns at the start of battle, and their LB gauge fills to max at the start of each of the first 5 turns (rebuilt from Global effects; JP's uses effects the iPhone app doesn't have).
- Onyx Wings Sephiroth's ability names and descriptions cleaned up (e.g. Child of Jenova, Counterattack Stance, Impulse from Purgatory, Simply Returning to the Planet, Element [Ice]), and his card is now Bugenhagen's Observatory with properly translated abilities.
- Fixed in the fork's data: Rain & Lasswell's TMR is Azure and Crimson Souls Side by Side (881000161). The beta gave them Necron's Salvation Through Destruction (881000140), also in their TMR+STMR combo ability. Their STMR's +500 ATK/MAG, Onyx Wings Sephiroth's Lightning-Fast Swordplay and Noctis's Ring of the Kings' Souls were limited to one form or a JP id; they now cover both forms. Eight crown tiers named JP base abilities and now name the fork's.

## 2026-12-01: Gear changes across parties save, and other units' gear stays marked

*Local change on this install, not yet in upstream.*

- Fixed: changing gear in one party, switching parties in the unit screen and changing gear there was never saved. The phone sends both changes in one request with the units separated by ";", which the server didn't split, so it dropped the whole request. File: `source/server/exvius_actions.py` (`unit_equip`).
- Fixed: after switching parties in the unit screen, the equip list stopped showing which units wear an item until you went home and back. The phone builds that list from its gear cache for the party it switched to, and the server filled that cache only for the party's own members. Every saved party now also gets every unit that wears something. File: `source/server/player_state.py` (`_equip_rows`).
- A gear change that would put more copies of an item on units than you own no longer goes through: the extra copy comes off the unit that newly took it, and the rest of the change is kept. This happens when you equip an item, switch parties and equip it again before leaving the unit screen: the phone keeps gear edits on the device until you leave, so the other party's list still shows the item as free. File: `source/server/exvius_actions.py` (`_drop_extra_copies`).

## 2026-12-01: Exclusive accessories for KOG and Lunafreya

*Local change on this install, not yet in upstream.*

- Added KOG -Revenge of the Lost Nation-'s JP exclusive accessory, Phantom Crystal of Sorrow (409099900): ATK +89, survive fatal damage once while above 30% HP, and +500 ATK for KOG only. No data or icon for it exists in Global, the fork or the DaddyRaegen dump, so it's built by hand from the JP stats and uses Gold Crystal Shard's icon. Grant it with `grant-items 21:409099900:1`.
- Added Chosen King's Guide Lunafreya's JP exclusive accessory, Mythril Ore (FFXV) (409099901): MAG +94, MAG and MP +30%, and +500 MAG for Lunafreya only. Also built by hand, with Mythril Armlet's icon. Grant it with `grant-items 21:409099901:1`.

## 2026-12-01: Art for the ported units' Vision Cards

*Local change on this install, not yet in upstream.*

- The NV+ reward Vision Cards of Light of Hope Onion Knight, KOG and Lunafreya showed a blank white card. Their art isn't in any pack we have, the fork's, or the DaddyRaegen dump, so they borrow a shipped card's art: Crystal's Revelation uses the shipped card of the same name (203000101); Onward to the Floating City uses Knights who Soar the Skies (100000201); Farewell to Lunafreya uses Duty as the Oracle (215000301).
- Crystal's Revelation's Lv10 ability [VC] Last Hope (237892) was missing its +500 ATK (FFIII units); the JP card has it, but neither the Global nor the fork data did. It now has that third effect (`onion_knight_hope.json`). This also fixes the shipped Crystal's Revelation (203000101), which uses the same ability.

## 2026-12-01: Crown upgrades on ported units no longer crash the app

*Local change on this install, not yet in upstream.*

- Fixed: awakening Light of Hope Onion Knight's crown ability crashed the iPhone app, and the next crown tier then disappeared. Each upgraded tier names its base ability (`F_ABILITY_MST` `iUIxB65H`). The fork renumbered the JP abilities but left these tiers naming the JP base id (1465280 for Onion Swordsmanship, which the fork calls 1840010064), so the game couldn't find the base. Twelve base ids were wrong across the ported units: Onion Knight's Onion Swordsmanship and The Light That Illuminates All; KOG's Aura of the Fused Swordsman and Sprite Increase; Lunafreya's Astral Blessing, Oracle's Counsel and Summon Leviathan; SeeD Elite Squall's You're Nobody and Pride of SeeD. All now name the fork's ids. The builder warns when a ported ability names a base that doesn't exist.

## 2026-12-01: Light of Hope Onion Knight, KOG -Revenge of the Lost Nation- and Chosen King's Guide Lunafreya

*Local change on this install, not yet in upstream.*

- Three Light-category units ported from the fork with their NV and NV+ forms (plus Brave Shift forms), TMRs, STMRs, LBs (50 levels), leader skills and English text: **Light of Hope Onion Knight**, **KOG -Revenge of the Lost Nation-** and **Chosen King's Guide Lunafreya**. They're granted, not summoned; the grant lines are in the runlog.
- Fixed in the ported data: each unit's ability that turns on with its own TMR or STMR named the JP item ids, and each TMR's unit-only ability named the JP unit ids. Both now name the ported ids, so they work as they did in JP.
- Their NV+ reward Vision Cards have no art yet. Text GENERATION 29.

## 2026-12-01: Squall's Ring's Legendary Lion Emblem works on SeeD Elite Squall

*Local change on this install, not yet in upstream.*

- Fixed: Squall's Ring (FFVIII)'s Legendary Lion Emblem (+500 flat ATK and DEF) showed as "for exclusive unit(s) only" on SeeD Elite Squall. It was limited to 208002907, his JP unit id, which the fork renumbered to 810001007 without updating this ability. It now lists his NV and NV+ forms (810001007, 810001027). No other ported ability names a missing unit. The builder now warns when one does.

## 2026-12-01: Revolver (FFVIII) for SeeD Elite Squall

*Local change on this install, not yet in upstream.*

- New weapon **Revolver (FFVIII)** (303099900), SeeD Elite Squall's exclusive gunblade from JP: great sword, ATK 241, two-handed, accuracy +50%, variance 1.25–1.75. Abilities: **Revolver-type Gunblade** (ATK +50%) and **Reliable Weapon** (+500 ATK, SeeD Elite Squall only). The fork's data doesn't have it, so the rows are built by hand from the JP stats (`content/fork_units/revolver_ffviii.json`), using Global's Revolver (and its icon), ATK +50% and Jet-Black Attire as templates. It isn't sold or dropped anywhere; it's granted. Text GENERATION 28.

## 2026-12-01: SeeD Elite Squall's Rinoa's Knight works with his TMR or STMR

*Local change on this install, not yet in upstream.*

- Fixed: SeeD Elite Squall's Rinoa's Knight (ability 1800004213) never turned on, even with Squall's Ring (FFVIII) equipped. Its condition named the JP ids of his TMR and STMR (409099100, 504245918), which exist in neither this install's data nor the fork's. It now names the ported ones: Squall's Ring (FFVIII) 880000174 and Young Mercenary's Combat Arts 881000109, the same ids as his unit row's TMR/STMR columns. The builder now warns when a ported ability's equip condition names an item or materia that doesn't exist.

## 2026-12-01: World of Visions opens on the iPhone, one event at a time, the others in chains

*Local change on this install, not yet in upstream.*

- A World of Visions tile opens. The iPhone app opens World of Visions only for the area in its one World of Visions record, filled by `Q4kJKh8b`, which the server sent only after entry; it now comes with the Vortex screen. Because the record holds one area, one event is open at a time (the other tiles still do nothing when tapped). It has no timer: it stays until its finale (last dungeon) is cleared, which opens the next event in Global's order, or until `EXVIUS_WOV_SEASON` changes (1-13 or an area id). Kept in `server/state/wov.json`. `EXVIUS_WOV_GATE=0` turns it off. File: `source/server/wov.py` (new).
- The other World of Visions tiles wear chains, the same chains and dark layer the game puts on closed Enhance chambers, so the open one is easy to find. The game draws its chains only on the Enhance tab, so the server makes a chained copy of each World of Visions banner from the game's own lock frames (`image/ui/special/special.png`), adds them to the Vortex banner pack, and serves the chained banner on every tile but the active one. Switching events only changes which banner each tile gets. The phone downloads the banner pack again once. `EXVIUS_WOV_LOCK=0` turns the chains off. Files: `source/server/wov.py`, `source/server/ios_art.py` (`pack_file`, `plan`), `source/server/tfa_gate.py` (`serve_rm_locks`), `source/server/ffbe_pipeline.py` (step `serve_rm_locks`).
- The World of Visions tiles sit together in the Vortex, newest first, where the newest one (Rosfield) was; before, they were spread through the other limited-time events by date. The phone sorts the tiles itself by `F_AREA_MST`'s priority, so the server serves those priorities grouped; the area table's version changes, so the phone fetches it again. `EXVIUS_WOV_GROUP=0` restores the date order. Files: `source/server/vortex_order.py`, `ios-server/docker-compose.yml`.
- World of Visions maps: the story stage (e.g. 94309, the nameless "CLEARED" one) gave a network error because the server only took type-12 missions and the story stage's mission is an ordinary one; the World of Visions handlers now take a map's story-only stage too, and it is named "Story". The map header said "Dark Visions" because World of Visions areas share Dark Visions' mission type and were renamed with them; they keep their own names now. Files: `source/server/exvius_actions_modes.py` (`_rm_story`, `_in_mode`), `source/server/ios_texts.py`.
- Faster replies (2026-12-02). Ordinary replies went from ~8 MB / ~1.3 s to ~4.2 MB / ~0.5 s, the world-map and download-check replies from 12.7 / 6.4 MB to 8.9 / 4.7 MB. (1) Equipment lists: the per-party copies added for party switching gave party 0 a copy of every unit and were also made for the Arena, Dark Visions and Clash of Wills parties, ~7,000 rows per list, four lists per reply; the Arena, Dark Visions and Clash of Wills lists are back to their active party only, as before. (Party 0 was also trimmed to geared units at first; that crashed the phone on switching parties in the unit screen, so it keeps every unit.) (2) Every request rewrote the whole save (0.4-0.9 s) because granting an already-set switch marked it changed; it no longer does. (3) Vortex rows per mission only for missions with the schedule flag (`69fVGgcI`, the only ones the game looks up by mission). The log names any reply step slower than 300 ms. Files: `source/server/player_state.py` (`_equip_rows`, `special_party_groups`, `grant_switch`), `source/server/ffbe_player.py` (`serve_event_gate`), `source/server/ffbe_pipeline.py` (`reply_pipeline`).
- Party switching in the unit screen crashed the phone (three reports, 2026-12-02, the same native path each time, with no request sent). The 2026-12-01 change that gave every saved party a copy of every geared unit (so gear worn outside the party showed as taken) is the likely trigger: the game keeps a separate gear store per party and the crashes began with it. Those copies are now off by default (`EXVIUS_EQUIP_GEARED_COPIES=1` turns them back on); each party again gets its own members, and party 0 every unit, as on 2026-11-16. Replies drop to ~3.3 MB. File: `source/server/player_state.py` (`_equip_rows`).
- Fixed: the World of Visions screen's own replies named a Dark Visions area (the first type-12 mission's) as the World of Visions area; they now name the active event (or the run's area during a dungeon).

## 2026-12-01: Dark Visions opens on the iPhone; How to Play and Rewards pages; Clash Fortuna picks mailed at the week's end

*Local change on this install, not yet in upstream.*

- The Dark Visions tile opens. The game looks the area up in its Dark Visions list when the tile is tapped, and the server filled that list only after entry; it now sends this week's Dark Visions row with the Vortex screen (`tfa_gate.serve_parade`). The season ends with the weekly rotation. `EXVIUS_PARADE_GATE=0` turns this off.
- Dark Visions' **How to Play** button shows a page with this server's rules: scoring categories, each battle's base points and when the season ends (it was a blank page).
- Dark Visions' **Rewards** button opens the point-reward list (it failed with a Network Error before sending anything: the screen needs an active type-14 reward banner, which is now scheduled).
- Fixed: a Dark Visions party change (switching party, adding a unit) was undone when the battle started, so it fought with the old party. Starting a battle sends a switch update just before the party edit, and its reply carried the saved parties, which replaced the unsaved edit on the phone. That reply (like the gear reply already) no longer carries the parties or the active-party numbers. File: `source/server/player_state.py` (`PARTY_EDIT_PRELUDE`).
- Fixed: the Arena (and Colosseum) team choice was ignored. The phone keeps a separate party choice for each (sent with every party edit), but the server always fought the Arena with the main active party and told the phone "-1, use the active party" in every reply, which reset the choice. Both choices are now saved and sent back, and the Arena uses its own. The Arena's own equipment list (`IqkX0gV1`) also carried gear only for the main active party, so any other party showed up and fought without gear; it now carries every party's, like the other screens. Files: `source/server/player_state.py` (`mode_deck`), `ffbe_player.py`, `exvius_arena.py`, `event_archive.py`.
- Fixed: the Arena screen said "No rank information exists." The ranking list was sent only when the phone asked for it, which the main Arena screen usually doesn't; it now comes with every Arena reply. Its display selector was 0, which the game uses as a 1-based index; that read memory outside its list table and crashed the iPhone app (now 1).
- Fixed: the Arena result showed an empty rank-up message. The "rank before the battle" it compares against was always 0; it is now your actual weekly rank before the battle (a loss still pays 10 points, so a small rank-up after a loss is real).
- Fixed: the Arena's medal exchange button did nothing (the phone opens it only for a board group with a time window, and the server's group had none), then crashed once it opened (it reads the current board's opened-pieces row, which the server sent only after a piece was opened; an empty one is now sent). Files: `source/server/exvius_actions_arena.py` (`board_groups`, `ranking_rows`), `exvius_arena.py`.
- Clash of Wills Fortuna rewards picked but not collected are mailed when the season's run ends, as the Clash screen says ("sent to your mailbox at the end of the event").

## 2026-12-01: Clash of Wills and Dark Visions rotation settings; seasons start over when they come back

*Local change on this install, not yet in upstream.*

- New settings for the weekly Clash of Wills / Dark Visions rotation (`EXVIUS_VORTEX_RANKED_ROTATION`): `EXVIUS_CLASH_SEASON` / `EXVIUS_DV_SEASON` switch to a season now (its number in Global's order or its area id; the rotation continues from it), and `EXVIUS_CLASH_WEEKS` / `EXVIUS_DV_WEEKS` set how many weeks each season lasts (`0` holds it). Changing only the weeks keeps the current season and its progress. The schedule is saved in `server/state/ranked_rotation.json`; delete it to go back to the default. With no settings the order is unchanged. File: `source/server/ranked_rotation.py` (new).
- A season's progress (Clash levels, level rewards, scores; Dark Visions scores and point rewards) now starts over when the season comes back around. Fortuna rewards picked but not collected in its previous run are mailed first. Progress saved before this update is kept for the season on now. `EXVIUS_RANKED_RESET=0` keeps old progress instead.
- The Clash and Dark Visions countdowns follow these settings (several weeks, or no end while held).

## 2026-12-01: 27 more units can awaken to NV

*Local change on this install, not yet in upstream.*

- 27 units can now awaken to NV forms ported from the fork: 17 7★ units (Dark Rain, Dioxus, Bart, Evoker, Flaring Aether Rain, Fledgling Warrior, Genesis, Knights of Grandshelt, Kuja, Snovlinka, Sophie, Sorceress's Knight Squall, Agrias, Orlandeau, Taivas, Ramza, Vanharma), 6 units with full NV kits (Warrior of Light, Black Mage Arc, Dressy Aileen, Braska, Magitek Warrior Terra, Palom & Porom) and Rain, Lasswell, Fina and Zile (new 7★ and NV forms). List and new skills: `docs/nv-batch-2026-12-01.md`. Files: `source/server/content/fork_units/nv_*.json` (new).
- Fixed: the NV fragments and some awakening items showed raw names ("MST_ITEM_NAME_250026500"); they now have English names.
- Fixed: tapping Rain's NV form in the unit list crashed the app (also Lasswell and Fina NV): their leader skills had no description row. They now show Bold Knight, Honest Knight and Crystal Maiden.
- Fixed: Sephiroth's LB crashed the app in battle once his crown enhancement swapped it to True Octaslash (that LB stopped at level 40). Levels 41-50 added for his and Knights of Grandshelt's swapped LBs.

## 2026-12-01: Young Hero Zack can awaken to NV

*Local change on this install, not yet in upstream.*

- Young Hero Zack (207002607) now awakens to his NV form (207002627), with a Brave Shift form (207002637). The awakening costs 300 Thunder Clap Power Azure Pearl and 3,000,000 gil; the NV form learns Force of Annihilation·Human, Lightning Field and ATK +1000, and has its own EX levels. File: `source/server/content/fork_units/zack_nv.json` (new).

## 2026-12-01: Ability names and descriptions corrected from the fork

*Local change on this install, not yet in upstream.*

- 60 reconstructed ability names now follow Global's own naming (e.g. "Elemental Burst - Ice", "ATK +1000", "Burst Soul (Kall)"), and 185 placeholder descriptions ("Use … once") are replaced by the fork's English. File: `source/server/content/exbonus_text.json` (old text kept as `name_was`/`description_was`). Details in the README.
- Legendary Hero Sephiroth's NV bonus is named "Force of Annihilation·Human" (the fork's name).
- The materia Spirit Imparted to Blade (all-race killers with a katana) now has its English name and description. File: `source/server/content/fork_units/spirit_blade.json` (new).
- Fixed: Legendary Hero Sephiroth's NV form couldn't raise its LB past level 40 (the LB Level Up button showed EXP 0). His LBs now have levels 41–50. File: `source/server/content/fork_units/sephiroth_nv.json`, and the builder picks these rows up for later ports.

## 2026-11-30: Legendary Hero Sephiroth can awaken to NV

*Local change on this install, not yet in upstream.*

- Legendary Hero Sephiroth (207002407) now awakens to his NV form (207002427), with One-Winged Angel Sephiroth (207002437) as its Brave Shift. The NV forms learn Bane of Humans (a human killer) and ATK +1000, his NV awakening bonus. Ported from the fork's data. The awakening costs 300 Dark Force Crystal I and 3,000,000 gil. Files: `source/server/content/fork_units/sephiroth_nv.json` (new), `source/server/ios_texts.py`, `ios-server/devtools/fork_units_build.py`.
- New `docs/fork-unit-survey.md`: every unit the fork has that this install doesn't, and what porting each one needs.

## 2026-11-30: Summon list order setting; Vortex tile order back on

*Local change on this install, not yet in upstream.*

- New setting `EXVIUS_SUMMON_ORDER` (used when `EXVIUS_SUMMON_ROTATION` is `0`). `newest` puts the banners of units ported from the fork right after the permanent summons, then lists Season 4 down to Season 1, Collab and Standard, each newest first. `oldest` (the default) keeps the old order. This install uses `newest`. Files: `source/server/gacha_archive.py`, `source/server/content/late_banners.json` (`"fork_unit": true` on the SeeD Elite Squall banner), `ios-server/docker-compose.yml`.
- `EXVIUS_VORTEX_ORDER` is back to `"1"`: story and limited-time events first, farming chambers last.

## 2026-11-30: Vortex tile order switched off

*Local change on this install, not yet in upstream.*

- `EXVIUS_VORTEX_ORDER: "0"` in `ios-server/docker-compose.yml`: the Vortex keeps the game's own tile order. Switching it off now reaches a phone that already had the sorted order: the area table is sent with the shipped numbers at a higher version (`source/server/ios_tables.py`).

## 2026-11-30: SeeD Elite Squall, ported from the Exvius Offline fork

*Local change on this install, not yet in upstream.*

- SeeD Elite Squall (FFVIII, NV) is now a playable unit, with a SeeD Elite Squall Featured Summon on the Limited Time tab using the fork's English banner art. His unit data, abilities, limit burst, Overdrive, NV EX, awakening, fusion and English text come from the fork's newer game data (github.com/Elvlin/exvius-offline, data r36/r39); his sprites come from the fork's rebuilt `unit6_common.cpk`, which the phone downloads again as version 1020. Item icons (his ring, fragment, pearl) come from the fork's newer `item1_common.cpk` and `item2_common.cpk`, served as versions 1167 and 1026.
- Fixed the same day: fully awakening him (NV+3) failed with "unknown vision card". His reward card, the fork's "Acting Debut!" (883000043), is now ported with its abilities and text, using the picture of the shipped card of the same name. The builder now brings in the Vision Cards any ported unit's awakening gives.
- Also ported on its own: the materia United Souls (KOG's TMR), via the builder's new `--by-id` option.
- Files: `source/server/fork_units.py` (new), `source/server/content/fork_units/` (new), `source/server/ios_tables.py`, `source/server/ios_texts.py`, `source/server/content/late_banners.json`, `ios-server/serve.py`, `ios-server/devtools/fork_units_build.py` (new). Data folder: `data/fork-units/unit6_common.cpk`, `data/native/en/sd/static_banner/gacha/{main,sub}/ffbe-20241130-ffviii-squall-pickup-english.png`.
- `EXVIUS_FORK_UNITS=0` turns it off. Details are in the README under "Local changes (this install)".

## 2026-11-28: Event Points (Land Swarming with Omega Spawn), Blade Breaker Esther banner

*Local change on this install, not yet in upstream.*

- Clearing Land Swarming with Omega Spawn quests now earns event points, and each point target's reward (e.g. Bunny Battle Cloak at 600,000) is credited, with a mail listing them. Points for Lvl 2–5 are estimated. Files: `source/server/event_points.py`, `source/server/content/event_points.json`, `source/server/ffbe_pipeline.py`.
- New Blade Breaker Esther Featured Summon on the Limited Time tab. File: `source/server/content/late_banners.json`.
- Details are in the README under "Local changes (this install)".

## 2026-11-27: Turn-limit challenges count on rebuilt quests

*Local change on this install, not yet in upstream.*

- "Defeat … within N turns" challenges now give credit on single-battle quests the server rebuilt from the wiki, such as Safer-Sephiroth - EXT and The Empress's Vengeance - PRO. Clear the quest again to earn them. File: `source/server/exvius_challenges.py`.

## 2026-11-24: Unit-specific Master's Crowns work for ability awakening

*Local change on this install, not yet in upstream.*

- Awakening an ability with a unit's own Master's Crown (for example Legendary Hero Sephiroth's) used to play the animation but not save, and the crowns weren't spent. The unit's own crown is now accepted and spent first. The generic crown is used only when you don't have enough unit crowns. File: `source/server/exvius_actions_shops.py`.

## 2026-11-24: Your own units as companions

*Local change on this install, not yet in upstream.*

- The Companion list now also offers copies of your 5 strongest units, with their gear, abilities and stat boosts. `EXVIUS_MIRROR_COMPANIONS` sets how many (0 turns it off). Files: `source/server/mirror_companions.py` (new), `source/server/ffbe_friends.py`, `source/server/exvius_actions_arena.py`.

## 2026-11-23: Thunder Summit gives Ramuh, Carbuncle Forest gives Carbuncle

*Local change on this install, not yet in upstream.*

- Ramuh's and Carbuncle's story missions and trials were giving each other's esper. The server now corrects the esper for those two only. The game data is unchanged. File: `source/server/player_state.py`.

## 2026-11-22: Party gear no longer looks missing after switching parties

*Local change on this install, not yet in upstream.*

- The equipment reply now covers party 0, the active party and every saved party's members, not just the active party. Gear no longer looks unequipped after switching parties or restarting the game. `EXVIUS_EQUIP_ALL_PARTIES=0` turns it off. File: `source/server/player_state.py`.

## 2026-11-22: Friend units at NV+3

*Local change on this install, not yet in upstream.*

- `friends.yaml` units can set `nv_ex_level` (1 to 3) for NV+ friends, with the matching stat bonuses. CloudMain is now Cloud Strife NV+3. Files: `source/server/ffbe_friends.py`, `source/server/friends.yaml`.

## 2026-11-22: Raid Rewards page, merged raids, single Clash of Wills / Dark Visions tile

*Local change on this install, not yet in upstream.*

- **Raid Rewards:** the Rewards button inside a raid gave "Network Error … unable to load the page". It now opens the reward page of the raid you're in. Raids without point milestones show their box summon instead: coin, balance, cost and current box.
- **Web links:** `<WEB>` and `127.0.0.1` links in the URL and banner tables now point at the server.
- **Raids:** 14 raids merged from Elvlin's exvius-offline into `raid_archive.json`.
- **Vortex:** new setting `EXVIUS_VORTEX_RANKED_ROTATION`, on in `docker-compose.yml`. With the rotation off, it shows one Clash of Wills and one Dark Visions tile, cycling weekly, instead of dozens of duplicates.
- **Still broken:** these tiles, World of Visions and Event Point Rewards buttons still do nothing when tapped. The game sends no request, so this isn't fixable by a simple server change. Tabled.
- Files: `source/server/ios_tables.py`, `exvius_raid_progress.py`, `capture_server.py`, `event_archive.py`, `raid_archive.json`, `ios-server/docker-compose.yml`. Details are in the README under "Local changes (this install)".
- Run `docker compose build` and `docker compose up -d`, then close the game fully and open it twice.

## 2026-11-22: Over-Level (Emperor Gigantuar) fusion

*Local change on this install, not yet in upstream.*

- Fusing an Emperor Gigantuar into a unit from Enhance → Awaken Unit/Obtain → Over-Level used the Gigantuar up as ordinary fusion fodder (about 1,500 exp) and left the unit's **EX Lvl.** at 0/10. The green +1 appeared before the fuse and vanished after the loading screen.
- It now raises EX Lvl. by 1 per Gigantuar (up to 10) and gives no exp, and the stat bonuses show on the unit. Checked on Gabranth -Neo Version- (EX Lvl. 4) and Young Hero Zack (two Gigantuars), including after fully restarting the game.
- The cause: the server kept no over-level on the unit and never sent the game's "added level" group (`UserUnitAddLvInfoResponse`, tags `4ixEZ1Pt` and `IJwN0yW3`). The fusion reply's level field and a per-unit token in the unit row were tried first and did nothing on their own.
- Files: `source/server/player_state.py` (fusion handling, the unit row and the new group), `source/server/ffbe_battle.py` and `source/server/ffbe_player.py` (the fusion reply). Details are in the README under "Local changes (this install)".
- Not handled: selling or fusing an over-leveled unit, and the Over-Lvl Reset units. The used Gigantuars are not refunded. The field names inside the new group are a guess that worked; the game's own list isn't documented.
- No new download: `fetch-data` has nothing to fetch for this. Run `docker compose build` and `docker compose up -d`, then close the game fully and reopen it.

## 2026-11-13 update: read this first

**This update downloads new data. Follow these steps exactly.** In your `ios-server` folder, run each line on its own:

```
git pull
docker compose build
docker compose run --rm server fetch-data
docker compose up -d
```

`fetch-data` downloads about 0.3 GB of summon art this time and should end with `installed summon-art`. Then close the game fully and open it twice.

**Convert to Prism / Fragments** work from the second time you open the game after updating. In the first session, go to Menu → return to the title screen → start again, and they'll show your units.

**New to this?**
- **Docker Desktop is required:** [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/). On Windows, if it won't start, hardware virtualization may be off in your BIOS. Keep Docker Desktop open while the server runs.
- **Git is optional.** Without it, update by ZIP: on GitHub, use Code → Download ZIP, replace your `exvius/repo` folder with the new files, and copy your old `ios-server/.env` into the new `ios-server` folder. Your save and game data are outside `repo`, so they're kept. Then run the last three lines above.
- **Want git?** Windows: [git-scm.com/download/win](https://git-scm.com/download/win), default options, then open a new PowerShell. Mac: type `git --version` in Terminal and click Install when asked.

The entries below, from here down to "5★ Select list, summon pools…", are all part of this update.

## 2026-11-13: Summon buttons and the moogle's line on the large detail screen

- On the larger summon detail screen (step-ups, free and ticket summons, and paid summons with full-size art such as Dark Fina Revealed) the Summon and 11 Summons buttons had an empty Lapis bar with the price underneath. That screen now uses the game's large buttons, with the price inside the bar. The paid summons' own screen keeps its gold buttons.
- The moogle on that screen said "Summon 1 reward(s). The button shows the cost..." for almost every summon. It now says what the summon does, for example "Summon 11 for at least one 4★ or higher unit, kupo!". Summons that have the game's own text keep it.
- New setting `EXVIUS_SUMMON_SCREEN_BUTTONS` (see the README).

## 2026-11-13: Convert lists from a fresh start

- The Nov 11 and Nov 12 entries that said the Convert lists were fixed were wrong. Convert to Prism and Convert to Fragments stayed empty every time the game was opened fresh; they only filled after Menu → return to the title screen → start again.
- The cause: the game only takes the Convert table into its list of tables if another of its tables is already loaded when the title screen opens, and the server sent that table's version too late. The server now names it just before the title screen.
- It does this only once it knows your phone has that table: from the second time you open the game after this update (and after a new install or a new game). In the first session the lists are still empty; the manual way above still works.
- New setting `EXVIUS_CONVERT_EARLY_TABLE` (see the README). `docker compose logs server | grep CONVERT-TABLE` shows what the server did at each launch.

## 2026-11-13: Summon list: the game's own banners are whole again

- After the last update the summon list showed only a strip from the bottom of 39 banners from 2016 and 2017 (Dark Fina Revealed, Final Fantasy Type-0 and others): the names and the title, with the units cut off. The game's own list banners are shown whole again.
- Those summons still open the larger detail screen with the whole art. Strips are only cut from news images and Japanese banners, where no list banner survives.
- No new download: `fetch-data` has nothing to fetch for this.

## 2026-11-13: Summon art comes with the game data

- Run `docker compose run --rm server fetch-data` once after this update. It downloads one new pack (about 310 MB) with the summon banner art.
- The server no longer downloads banner art from the internet while it runs, and no longer draws or pads banners on the fly. Every summon image is a finished file, so the summon screen opens the same way with or without an internet connection.
- With the default settings the game server downloads nothing from the internet. The only download is `fetch-data`, from this project's data releases.
- 151 more summons have real art in place of a plain titled banner: 101 with a news image from Global's archived announcements, and 50 with the Japanese banner of the same summon where no English one survives (2023 featured summons and raid summons).
- Summons whose art is lost show a plain titled banner sized for their screen, instead of a small one between blurred sides.
- New settings `EXVIUS_SUMMON_ART_PACK` and `EXVIUS_EVENT_ART_FETCH`; `EXVIUS_DEAL_ART_FETCH` is now off unless you turn it on (see the README).

## 2026-11-13: Brave Shift forms from summons

- Summons could give a unit's Brave Shift form as a unit of its own: a copy that can't be awakened. Eight summons did this, among them Royal Puppeteer Aphmau, Curse of Immunity Melissa, Lunar Festival Cleome and World's Hero Gilgamesh. No summon gives a form any more; these summons give the unit itself.
- If you already have such a copy, it turns into the real unit the next time you open the game. It keeps its place in your box and parties, its equipment, materia and Vision Card, and its level up to the unit's maximum. A copy of an awakened 5★ unit's Neo Vision form becomes the 5★ unit (or the 3★ unit for Gau), which you can then awaken normally.
- The featured Neo Vision units of those eight summons are at 1% each, as on Global. Before, a unit and its form shared the chance or doubled it.
- Drop Rates pages no longer list the same unit twice.
- New setting `EXVIUS_SUMMON_NO_SHIFT_FORMS` (see the README).

## 2026-11-13: Summon art on the right screen

- Summon pages that showed small art between blurred sides (step-ups, free and ticket summons, 10+1 deals) now show the art across the frame.
- 59 paid summons whose art is the tall kind open the screen that fits it. Their prices are the same.
- The summon list no longer has giant square tiles: a news or Japanese picture that isn't a strip gets a strip cut from it.
- New setting `EXVIUS_SUMMON_SCREENS` (see the README).

## 2026-11-13: Battle item set

- The battle item set went back up to its old count after a Vortex battle such as the Chamber of the Fallen, and stayed there after a restart, even when you had no spare items. The game refills the set from your bag by itself after those battles, and the server was counting the items in the set as still in the bag. It no longer does: the set only refills from items you really have left.
- The Items tab now shows the items that are not in the set, as the game counts them. If you own 25 Potions and carry 10, it shows 15.
- A set that was filled from items you didn't have is lowered to what you own the next time you open the game.
- New setting `EXVIUS_ITEM_SET_BAG` (see the README).

## 2026-11-13: Kilika Woods, random battles in three events

- Kilika Woods - Exploration: after the Opening no further quest was offered. Its explorations are listed now, also for a save that already cleared the Opening. The same fault kept 29 quests of three other events from being offered, among them Shinra Building, 69th Floor - Exploration.
- The Dreadnought (INT to ELT) and the Realm of the Dragon King's explorations had no random battles, and The Crystal Tower's 2022 reruns had none on their upper floors. Their maps mark those tiles with encounter zones the server sent no battles for. They have them now.
- Pandemonium - Exploration does have random battles. Its map gives a 5% chance per step, and none for the first 20 steps on each floor, so a short walk can meet none.
- New settings `EXVIUS_CLEAR_SWITCHES` and `EXVIUS_ENCOUNTER_MAP_FIELDS` (see the README).

## 2026-11-13: Convert lists: the cause, and a way to get them

- Convert to Prism and Convert to Fragments are empty because the game never downloads the unit conversion table when it is opened fresh. The game only fetches that table if one of its own tables is already loaded when it builds its download list, and on a fresh start it isn't yet.
- Until this is automatic: after opening the game, go to Menu, choose to return to the title screen, and start again. The game then fetches the table and both lists work until the app is fully closed.
- The earlier updates that made the game "fetch the table once more" did nothing and are removed, with the `EXVIUS_REFETCH_TABLES` setting.
- With `EXVIUS_CLIENT_REPORTS` set to `1`, the server log says what the game's own log reports about that table (`docker compose logs server | grep CONVERT-TABLE`). The game uploads its log without asking or showing anything; a log it sends again is now saved only once.

## 2026-11-13: Step-up summon art

- A step-up summon showed its art on the first step and an empty frame on every later step. The art now stays on every step.
- New setting `EXVIUS_STEP_ART` (see the README).

## 2026-11-13: The Enchanted Maze, exploration fights

- The Enchanted Maze - INT and ADV: many of their fights had no enemies for the game to load, ADV's first room among them, which could close the game. They have their enemies now.
- The same is fixed in 85 other explorations (149 fights), such as Isaaru's Aeons, The Crystal Tower, Siren's Tower, Kilika Woods, Pandæmonium and Big Bridge - Exploration: the boss and set fights their maps start now have enemies.
- Two ADV fights ("EXP Lv4" and "GIL Lv4") have no surviving record. They use the quest's Lv5 fights as stand-ins.
- New setting `EXVIUS_SCENARIO_STAND_INS` (see the README).

## 2026-11-13: Bulk Fusion

- Bulk Fusion now fuses every unit you picked. Before, only the first unit's copies were fused and the rest came back.

## 2026-11-13: Summon screen download with all banners shown

- With `EXVIUS_SUMMON_ROTATION` set to `0`, opening the summon screen downloads the art of every banner, and the download stopped just before the end with "A connection error has occurred". One banner's art (the Hyoh / Veritas of the Frost featured summon) is a very tall picture, and the server failed every time it prepared it. While failing it asked for a very large amount of memory, which is the likely reason some servers restarted. Oversized art is now scaled down first, and a picture the server can't prepare is sent as it is instead of failing the download. Update, then open the summon screen again; what was already downloaded is kept.
- Twelve images with a ★ in their file name now go out under plain names. An earlier version of this entry gave them as the cause of the failed download. They weren't.
- If a download still fails, the server log says why: `docker compose logs server | grep -E "Traceback|BANNER-FIT|HTTP REFUSED"`.

## 2026-11-12: 5★ Select list, summon pools, drops, back-pay and exchange fixes

Every fix since the first release was tested again from end to end. These are the ones that didn't fully work, or broke something else, and are fixed now. Open the game twice after updating.

- The 5★ Select Summon's list now has the 80 limited and collaboration units added on 2026-11-10. That update never reached the game: the list stayed at 234 units.
- Weekly featured summons no longer give limited, collaboration or seasonal units they don't feature, and Gilgamesh (FFV) is in them. All of Global's launch units can be summoned from the start: Xiao, Cerius, Terra, Kuja, Garland, Zidane and Vivi were missing.
- The later summons of the replay (Global's 2022-24 banners) no longer give a unit's Brave Shift or awakened form as a separate unit.
- Raid box summons: "next box" no longer lists every summon in the game. The Drop Rates pages of box summons and of the 5★ Select Summon list what is really drawn. "Raid Summon: Destroy the Machine Lifeform" shows once.
- The esper Tests give 10 Supercite a clear (15 and 15 in each third test) and the Chamber of Enlightenment its Enlightenment Points (300 to 10,000), as on Global. They gave 1.
- Enemies in 15 quests that never dropped anything now drop, among them Grandshelt Castle - Throne Room, Lanzelt Ruins - Basement Lv. 1 and Zadehl Southersands - Lost City.
- Vow of the Revived Legend's "Lv. 7 - Burst Pots" stage gives its Burst Pot.
- If you leave a battle and start the same quest again, event currency and the Guide count the battle you fought, not the one you left.
- Town quests that finish at the end of a battle, or are given inside an exploration, are saved and paid.
- Missed first-clear rewards: a Trust Moogle, cactuar or pot is no longer left out because you already hold one of the same kind. One left out since 2026-11-11 can't be sent again.
- Treasure chest mail: a New Game no longer gets the previous save's chests, and the mail no longer includes a chest you never opened.
- Shop exchanges: the events' own ability materia and Guaranteed Tickets (160 items in 33 events) are in the Shop's exchange list again. Those events drop a little more currency per clear to match. Battle at the Borders' exchange can be bought with Hairpins. The Super Trust Moogle and Red Star Quartz exchanges no longer show before the replay reaches them.
- Awakening a 6★ Kevin with an Omniprism is refused: the game has no 7★ Kevin, and it added a broken unit.
- A saved party still loads after one of its units has been awakened. A party saved before such an awakening has to be saved again.
- The Guide no longer checks off a unit's Neo Vision form when you only hold its 7★ form.
- Kira: the abilities of his Trust reward and Vision Card have English names.
- Short Stories, Twelve Types Takedown and Advent of Purgatory get their later quests when the replay reaches them.
- Mana Mystery is open in the replay week of its Global dates (3 to 16 February 2017), not the week before as well. If it was in your Vortex and left with the "Replay runs" update, it comes back when your replay reaches that week.
- `convert-test --undo` goes back one run each time.
- New setting `EXVIUS_EVENT_RUN_QUESTS_TABLE` (see the README).

## 2026-11-12: Town quests stay done; Quest Report

- Town quests you've completed (in Mitra and every other town) are no longer offered again after you restart the game. Quests you completed before this update are fixed the first time you log in. Quests you're still on stay as they are.
- The Quest Report now lists your ongoing and cleared quests, and the Episode tab its quests.

## 2026-11-12: Summon screen download error

- Fixed the summon screen starting a data download that failed and sent the game back to the title. Summons whose art the server hadn't finished preparing now show a picture with the summon's name until the art is ready.
- If your game asked to re-download all data: update the server, then let the game re-download when it asks. Your save is on the server and isn't affected.
- Convert to Prism and Fragments: the server now logs whether the game asks for the conversion table. The game also fetches that table once more.

## 2026-11-12: Items used in battle stay used

- Potions and other items you use in a battle (won, lost or retired) now leave your item set and your bag for good. Before, the item set refilled after you restarted the game.
- If a battle uses up every item in your set, the server keeps your previous set rather than risk emptying it by mistake.

## 2026-11-12: Results EXP, item set, chests, Big Bridge

- The results screen no longer shows level-ups that didn't happen. It now counts up only the EXP each unit earned.
- Your battle item set (Potions, Antidotes and so on) is still there after you restart the game.
- Treasure chests holding equipment, materia or key items (the Green Beret in Lanzelt Highlands and others) now give their item. Chests like these you opened in the last few days arrive once by mail, if the server still has the record. Other unpaid chests should be closed again and pay when you open them now.
- The Big Bridge (Final Fantasy V event): five of its fixed fights, Gilgamesh included, had no enemy data, which could close the game. It now plays its 13 fixed battles, as on Global, with no extra random battles.
- Other explorations whose fixed fights or bosses had no enemy data now have it.
- New setting `EXVIUS_CHEST_BACKPAY` (see the README).

## 2026-11-12: Convert to Prism and Fragments

- NV units you got by NV awakening (Dark Fina, Lightning and the like) now show in Convert to Fragments.
- Convert to Prism now gives only the prism, and Convert to Fragments only the fragments. Before, both gave both.
- Which units each list shows, as on Global:
  - Convert to Prism lists units at 5★ or 6★ that have a prism. That's nearly every unit that starts at 5★, but only 10 units that start at 3★ or 4★, and those only once they reach 5★. A 4★ unit at 4★ and any 7★ unit are never listed.
  - Convert to Fragments lists units with NV fragments, and NV units.
  - Trust Coin and Gil conversion never list NV units.
- New setting `EXVIUS_NV_AWAKENED_FLAG` (see the README).
- Open the game twice after updating.

## 2026-11-12: Game data download location

- The game data is now downloaded from a copy hosted with this project. Rebuild to pick up the change (`docker compose build && docker compose up -d`); nothing downloads again, your installed data is unchanged.

## 2026-11-12: Yuffie, Ayaka and Elly banners

- Added three featured summons the replay was missing: Materia Hunter Yuffie (January 2023), Christmas 2022 Cheerful Caroler Ayaka, and Xenogears' Holy Mother Reborn Elly (December 2022). The 2017 Halloween summon now features its units.
- The Embracer of Duty Edgar summon (November 2022) shows once instead of twice.

## 2026-11-12: Replay runs, late banners

- With the historic replay, banners and events now stay up for their whole Global run, so long ones (weekly free summons, anniversary campaigns) last several weeks. Some weeks are busier than others.
- Added Global's banners from September 2023 to the end of service (about 200 new summons, many with estimated dates), and three missing earlier ones: Cloud Strife & Avalanche's Barret, Silent Knight Charlotte, and the FINAL FANTASY XI banner with Lady Shantotto.
- Units Global released later than we had dated them (such as Silent Knight Charlotte) now wait for their Global date in summon pools.
- New settings `EXVIUS_REPLAY_FULL_RUNS`, `EXVIUS_LATE_BANNERS` and `EXVIUS_LATE_UNCONFIRMED` (see the README).

## 2026-11-12: Friend 10x, LB EXP, Kira, Metal Gigantuar card, all banners

- The friend point Standard Summon has a 10x button: 10 units for 2,000 friend points.
- Clearing a quest now gives LB EXP to every unit in your party, as on Global: 100 per stamina, 250 per raid orb, 100 per weapon-enhancement orb. Losing or retiring gives none.
- Kira's abilities that showed no name in battle now have English names and descriptions.
- Fixed the game crashing when you view the Metal Gigantuar's Here! vision card in the VIP Shop (and other vision cards sold or won the same way).
- `EXVIUS_SUMMON_ROTATION` set to `0` now shows every banner at once and also turns the historic replay off. Change it in `docker-compose.yml`, then run `docker compose up -d` (see the README).
- Open the game twice after updating.

## 2026-11-11: Omniprism

- Awakening a 6★ unit to 7★ with an Omniprism now works. Before, the server only accepted the unit's own prism and refused the awakening.

## 2026-11-11: NV awakening

- NV awakening no longer needs level 120 or 100% Super Trust, as on Global since Version 7.0.0 (March 2022). It still costs its materials and Gil.
- If an awakening can't be completed, the game now shows a message saying why instead of crashing in the awakening animation. Nothing is used.

## 2026-11-11: Convert table, Chamber of Riches Gil

- Correction to the previous entry: the Convert to Prism and Convert to Fragments lists also need a game table the game never loaded on iPhone. The game now downloads it again; open the game twice after updating.
- Quests now pay their own clear Gil. The Chamber of Riches pays almost all its Gil this way (1,500 to 85,000 per run), so it paid nothing before. Runs before this update aren't paid back.

## 2026-11-11: Farplane intro, Convert screen

- Fixed every way into the Farplane (the monuments, or walking from King Mog's area to the Tower of Earth) replaying the first Farplane scene and sending you back to Mitra. Open the game twice after updating. Two lost Farplane scenes (the Crest scene and the end of the Moogle quests) stay left out.
- Convert to Prism, Convert to Fragments and Trust Coin conversion list your units again, NV units included. This was fixed by the Guide update earlier today.

## 2026-11-11: Missed first-clear rewards

- First-clear rewards (Lapis, items, units) for quests you cleared but were never paid for now arrive by mail the next time you start the game, once per quest. Rewards you already got aren't sent again. To turn this off, set `EXVIUS_FIRST_CLEAR_MISSED` to `0` (see the README).

## 2026-11-11: Chamber drops

- The always-open chambers now drop what they dropped on Global: Holy Crystal and Sacred Crystal in the Chamber of Awakening, and the missing items in the Chambers of Crystals, Crysts, Forticite, Enlightenment and Creation and the esper Tests. The 5★ Chamber of Awakening also has its rare drops (Calamity Gem and others) at a low rate.

## 2026-11-11: Unit search, NV summons, pots

- Fixed the unit search finding nothing ("No displayable units"). It only lists units the Guide knows about, and the Guide was empty until the previous update; with that update, searching for a unit's name works. The Vision Card search now also finds cards by their English names.
- Pulling a Neo Vision unit now plays the Neo Vision summon animation instead of the treasure-chest one.
- Fixed unit pots from battles (for example Reno's pots in The Youngest Turk in History) never arriving. They now go to the unit's enhancement points.

## 2026-11-11: Farplane Tower of Earth gifts

- If you beat a Tower of Earth boss in the Farplane (White Dragon, Demon Chimera, Brachiosaur, Erinyes) but never got its gift (Murasame, Force Armor, Killer Bow, Apollo Harp), it now arrives by mail the next time you start the game. Gifts you already have aren't sent again.

## 2026-11-11: Story recipes, the Guide

- Fixed recipes the story gives never unlocking: the crafting tutorial's Bronze Knife recipe (with 3 Copper Ore) now comes after Earth Shrine - Exit, and the Magic Key recipe with the first clear of Grandshelt Castle - Throne Room. If you're already past those points, they arrive by mail the next time you start the game.
- The Guide now checks off units, items, equipment, materia and Vision Cards you have, including the lower forms of units you've awakened (for example 2★ Rain and Lasswell). Monsters are checked off from battles you fight from now on, with their knockdown counts and Libra scans. Units and items you sold or used up before this update can't be recovered.

## 2026-11-11: Daily summons, Mana Mystery shop

- Fixed once-a-day summons (such as the Lunar New Year free summon) showing a pull available again in the evening after you'd used it. The day now resets at 04:00 UTC (11 pm New York time in winter), like the server's other daily resets, and the summon screen shows it the same way.
- Fixed "A connection error has occurred" when buying Aura Glove or Ninja's Trump in the Mana Mystery (Secret of Mana) shop. Both can be bought now, and they also show in the Shop's exchange list. Every other exchange item was checked and buys fine.

## 2026-11-10: Free summons after ticket summons, extra ticket banners

- Fixed a free daily summon (such as Celebrating Lunar New Year) showing a white crystal and giving nothing after you'd used a ticket summon. The game was still naming the last ticket you used; the server now ignores a ticket the summon doesn't take, and a free summon never uses up a ticket.
- A summon that fails no longer shows "Already Summoned" when it wasn't counted.
- Holding a ticket now only adds that ticket's own summon. The 2019 "5★ Select Ticket Lapis Summon" no longer appears in Limited Time, and summons that were listed twice (NV Guaranteed EX Summon, Bonus Present Ticket Summon) show once.

## 2026-11-10: More units in the 5★ Select Summon

- The 5★ Select Summon now also offers Global's limited and collaboration 5★ units (80 more, such as 2B, Sora, Edward Elric and Lilith), at the same 10 tickets. Open the game twice so it picks up the new list.

## 2026-11-10: 5★ Select Summon works

- Fixed the 5★ Select Summon's "Ticket Summon" button doing nothing. It now opens the unit list; pick a unit and 10 5★ Select tickets are spent on it.
- The 5★ Select Summon shows its animated field again.

## 2026-11-10: Ticket summons show up

- Fixed bought summon tickets with no summon to use them on, such as the 1/10 NV Summon Tickets from the VIP Shop. While you hold them, NV Guaranteed EX Summon shows on the summon screen; one summon takes 10 tickets. The same fix covers the 5★ Select, Arena and 5+1 ticket summons.
- Summon tickets aren't listed under Items. They show on the summon that uses them, with how many you have.

## 2026-11-10: Mana Mystery listed once

- Mana Mystery now lists its five quests once instead of twice. The second set (same stages, double mission Lapis) is gone. Producer of the Crystal is now a single quest.
- If you cleared quests in Mana Mystery's second set, the matching quests in the remaining set pay their first-clear rewards again.

## 2026-11-10: Copied quests removed

- Events that listed the same quest several times now list it once: Chamber of Challenges (each area went from up to 110 quests to 20), Elemental Turn Challenge and Producer of the Crystal. Only exact copies were removed: same battle, missions and rewards.

## 2026-11-10: Event currency on every event quest

- Fixed event currency never dropping in some event quests, such as Mana Mystery's second set of quests (its ELT included). 103 quests in 18 events had no currency drops; their monsters now drop it, about as much as the event's other quests of the same level.

## 2026-11-10: Event currency from battles

- Fixed event currency from enemies (such as Candy in Mana Mystery) not arriving. If the game doesn't count the currency the enemies dropped, the server now adds it at the end of the battle, so every clear pays it.

## 2026-11-10: Vision Cards, Aquapolis hidden

- Vision Cards equipped on Neo Vision units (such as Blade of Vengeance Ibara) now stay equipped; before, the slot looked empty. Loading a saved party no longer takes units' Vision Cards off.
- Memories from the Aquapolis is hidden from the Vortex for now: its stage files were lost, so it had no treasure chests and no proper ending.
- A summoned Neo Vision unit now comes with a random Vision Card from the cards Global had in its summon pool at that point in the replay, like in Global. A unit's own card comes from EX awakening (EX+1 and EX+3), as before.

## 2026-11-10: Faster loading

- The game loads faster: the server no longer asks it to upload its error log over and over (about 22 MB every 15 seconds). Uploads are now off by default; when you turn them on to get a log, the game sends it once per launch. See the README ("Logs from the game itself").

## 2026-11-10: Exchanges follow the replay, unit dates, the Captain

- King Mog and the Mog Minister now trade for the event that is on this week, like in Global (for example Candy during Mana Mystery), instead of always Star Quartz and Auracite Shards. Between events they keep the exchange of an event currency you still have.
- Exchanges on the Shop's summon coin screen show up while their event is on or while you hold their currency. The Star Quartz unit exchanges appear when the replay reaches January 2023, when Global added them.
- Events only show the quests they had at that point in the replay. Trials and stages a later run added (for example Chamber of the Vengeful's later trials) appear when the replay reaches them, so their rewards and exchanges no longer show up early.
- Orbonne Monastery Vaults' enemies drop Auracite Shards while the event is on, for the Mog Minister's exchange.
- The Vortex lists story and limited-time events at the top and the farming chambers at the bottom.
- Fixed units showing up in summons later than they came out on Global, such as Gilgamesh (FFV), who now appears from the start. 187 units' release dates were checked against Global's own history and moved earlier.
- The units Global launched with can be summoned from the start, including Roselia, Miyuki, Gilbert, Xiao, Firion, Maria, Vaan, Penelo, Shantotto and Fran.
- Limited-time, collaboration and seasonal units no longer show up in regular summons. Like in Global, they only come from the summons that feature them.
- The Moogle Guard Captain in the Vortex town now trades for leftover event currency: his menu lists the exchanges for currency you still hold that King Mog and the Mog Minister aren't showing this week, plus his own Super Trust Moogle and Dark Visions exchanges once the replay reaches them. Future and empty exchanges are gone. His menu updates each time you start the game.
- Exchanges now show the name of the merchant you opened them from: the Mog Minister no longer says he's King Mog, and the Captain's exchanges show the Captain.
- The Vortex town is no longer downloaded again every time you enter it.
- The Captain's exchanges show the right currency icon instead of a Star Quartz-like crystal.
- The Shop's exchange list and King Mog, the Mog Minister and the Captain now share one stock: an item limited to 2 can be bought twice in total, like in Global, not twice in each place.
- Unit pictures on the News notices and the summon Drop Rates pages now come from the game's own files instead of the Brave Exvius wiki, so Neo Vision and other 7★ units (Sol -Neo Vision-, Summoner Yuna, Sora (KHIII) and more) show a picture instead of a grey box.

## 2026-11-10: Collection points

- Collection points in explorations now show up (the sparkling spots; Dalnakya Cavern has three) and give what they gave in Global: ore, Lumber, crysts or magicite, or the event's own items in event explorations.
- What you collect shows on the result screen and lands in your bag when you leave the exploration.

## 2026-11-10: Story units

- Story units (Rain, Lasswell, Fina, Lid, Nichol, Sakura, Jake) and event reward units no longer show up in normal summons.
- Story units now join as you reach them in the story. Saves already past that point get them at the next login.
- Extra copies of story units you already pulled can be sold now.

## 2026-11-10: Random battles, drops, first-clear rewards

- Random battles are actually random now. Chamber of Awakening 5★ was only ever dropping Hard Rocks and Fury Seeds because of this, along with about 1,300 other quests.
- Enemy drop tables filled in from Global's records, so some quests that dropped nothing now drop stuff.
- Event currency (Candy etc.) drops in battle like it used to, boosted since there are no packs to buy.
- King Mog exchange shops are back.
- First clear rewards actually pay out now. If you've already cleared quests, check your gift box for a "First-Clear Rewards" mail.
- Some event rewards corrected to match Global's original runs, and missing challenges restored.
- Raid summons and box summons added. They show up when the replay reaches each raid.
- Fixed the Windows / Docker Desktop `exec /app/entrypoint.sh: no such file or directory` error.
