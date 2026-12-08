# Fork sync backlog: what the JP Offline update has, and what to pull here

Started 2026-11-30. This is a parking lot for later. Nothing here is decided or scheduled.

Source: the r/FFBraveExvius post "Update FFBE JP Offline: 1,250 JP + Global units, 747 events, story playable to
Season 5…". It's page 2 of 3 of the JP megathread, and the user pasted the main post. Reddit is blocked for Claude (both
web fetch and the Chrome extension), so to bring in the comments, paste them or save the page as a PDF.

**Open question 1: is this the fork we already pull from?** The post doesn't name its repo. We pull from
github.com/Elvlin/exvius-offline (data r36/r39, releases up to v0.1.92). That fork has the JP units we've ported
(SeeD Elite Squall) and a patched Android `libgame.so`, see memory `fork-android-client-patched`. The post says it
is "based on the last JP client" and "there is no iOS version". Confirm from the comments or the fork's README
before acting on anything below.

**Correction (later 2026-11-30): it is the Elvlin fork's Season 5 work, not released yet.** The fork's source has a set of Season 5 scripts (`source/exvius/*season5*`, `apply_jp_unit_tables.py`, `recover_jp_unit_content.py`, `recover_season5_artwork.py`). They read a JP app dump and a `Japan content/Season 5/` folder that aren't in the repo, and their output isn't in any released data pack yet: data r39 (v0.1.93, the latest) has no Rain & Lasswell. When a newer `data/latest.json` revision ships, re-download the unit tables and run the builder. The note below is superseded.

~~Answered 2026-11-30: no, it's a different project.~~ Elvlin/exvius-offline's latest release (v0.1.93, data r39,
2026-11-29) is what we already have. Its README covers Seasons 1-4 only, and its data has no "Rain & Lasswell"
unit. The Season 5 units the user wants (e.g. **Rain & Lasswell, Neo Vision+**, No. 1134: TMR "Azure and Crimson
Soul…", STMR "Crimson Saber & Shiden", Overdrive "Knights' Adventure") come from the Reddit project. To port them we
need that project's data (download link likely in the thread's comments). Its tables come from the **JP client**, so
the column tokens and encryption keys may differ from the Global client the stock iPhone app uses. Check that
before assuming the unit builder works on it.

## What the post claims (condensed)

| Area | Claim |
|---|---|
| Client | Last **JP** client, standalone Android APK with the server inside the app; MuMu Player is the main test platform. No iOS. 32 GB+ of data. |
| Units | 1,250 units: 1,083 JP + 167 Global. 1,144 are summonable; the rest come from events, quests and shops. Option: JP only / JP+Global mixed / JP+Global on separate banners. "Fully featured": 7★ awakening, NV/NV+, EX levels, TMR/STMR, Trust Moogles, Vision Cards, LB movies. |
| Banners | ~900 lapis and step-up banners (JP, Global, early-era rebuilt from community data), unit preview on banner details, a Filter (category/year/sort), and a Special tab for Global and collab banners. |
| Story | Playable through Season 5 with no crashes or loops; ~90% English (menus, units, abilities, items, enemy skills, dialogue, speakers, banners). |
| Events | 747 Vortex events / 5,450 missions, with tabs Series/Boss/Explore/Story/Other/Growth. Raids 112 (rewards, ranking, raid summon box plus an endless stage), Dark Visions 54 (point ladder, weekly ranking and reset), Winds of Vengeance 11, Series 64 (achievements, series box, weekly reset), Exchange 48 (coins and shops, Moogle King), Boss 236, Exploration 75, Story 13 (plus Story Digest S1–3). |
| Gear Enhancement (Item World) | Floors add abilities to equipment; choice of the JP pool or a modified pool with rare enhancements (LB fill/damage, chain cap, fixed stat +1000, boosts III, Super Ribbon, evasion, killers); rare chance x1–x20. |
| Lapis | Gil to lapis shop (1,000 lapis for 10M gil on Original, 1M on Easy, 20M on Hard, or set by Custom). Raids, DV, series and Gear Enhancement reset weekly (Mon 05:00 JST) so lapis can be re-earned. No paid banners. |
| Companions | Your own units, picked by criteria: Favorite (the last event's bonus units), Event 1/2 and Nemesis 1/2 (top 10 by ATK/MAG/DEF/SPR, outside the party). |
| Settings | 58 options in 13 groups, per account, changeable in play. Presets Easy/Original/Hard/Custom. Examples: summon cost, NV rate, raid damage, trial boss stats up to 150%, drop rates, unlimited NRG/orbs, max level 250, remove stat/LB caps, XP/gil rates, Fragment Shop limits. |
| Historical Mode | Beta. Play season by season (S1 6★ max … S5 NV+); banners and events follow the real dates. |
| Other | Clash of Wills (6 bosses), Chocobo Exploration, Colosseum, Arena, Chamber of Challenges, Fragment Trial, Chronicle Battle, 274 NPC quests, wiki-placed chests, espers to 5★ with an extra board, Trust/Prism Moogle enhancement, monthly SP tickets, pity shops, "all coins" raid box pulls, save transfer. |
| Known issues | Some devices stall at the title screen; Historical Mode season locks may be wrong; no iOS. |

## Against this install (first pass, from memory, not re-checked)

This install is the **stock iPhone app** against our own server. Anything that needs the fork's patched
client can't come over; only server and data changes can.

| Area | Here today | Pull? |
|---|---|---|
| New units | SeeD Elite Squall ported 2026-11-30 (`fork_units.py`, builder `ios-server/devtools/fork_units_build.py`; it now follows NV reward Vision Cards). Next candidates: Laguna, Rinoa, Val, Careena, Lost Nation, Star Ocean (sprites are already in `unit6_common.cpk`). | **Yes, per unit** with the builder. Main cost: a banner each, art packs, and checking awakening/NV rewards. |
| Raids | 14 merged 2026-11-22. Raid Rewards page. | Maybe more; check against the fork's 112. |
| Dark Visions / Clash of Wills / World of Visions / Event Point Rewards | One CoW and one DV tile; the screens fail on the phone with no request sent. Tabled. | Probably client-side (the fork's patched client), so likely **no**. |
| Series events / event points | Server-side points per clear, Omega Spawn only (`event_points.py`). | Their event data and point tables could fill `content/event_points.json`. |
| Companions | `mirror_companions.py`: top 5 own units as "Rain (You)". | Could add their criteria (event bonus units, top-10 per stat). Small server change. |
| Gil to lapis shop, weekly resets | Not here. | Server-side; could be done. |
| Gear Enhancement (Item World) | Unknown here. | Check whether the stock client has the screens. |
| Settings presets / Historical Mode | Env vars in docker-compose (`EXVIUS_*`). | Ideas only. Historical Mode is a big change. |
| Translation (~90%) | Our text is Global English plus `ios_texts` additions. | Their English text for JP-only content is useful for every unit/event we port (the builder already takes it). |
| Story to Season 5 | Global story. | Depends on the JP client. Probably **no**. |

## Pull piecemeal, or rebase?

Leaning **piecemeal**:

- A rebase onto a JP-client project doesn't fit an iOS install: the stock iPhone app is the Global client. Their
  APK carries the server inside a patched client we can't install on iOS.
- Our local changes (README "Local changes (this install)" and CHANGELOG) are all server and data changes for the
  iOS app (encrypted tables, version bumps, the `ios_*` modules). A rebase would mean re-doing all of them.
- The unit builder already pulls rows, text and art packs from the fork's data, so most "content" updates
  (units, raids, events, text) can come over the same way.

A rebase would only make sense if the fork's **server** turns out to be the same codebase as ours, with
our changes on a branch.

## To do when we come back to it

- [ ] Confirm which project the post is (comments / fork README) and whether its data is the same r36/r39 release.
- [ ] Pick the next units (list above) and run the builder; for each, check the NV/awakening rewards (Vision Cards, TMR, items).
- [ ] Diff the fork's event list against ours (raids first) to size an event pull.
- [ ] Decide on small server features: gil to lapis shop, weekly resets, companion criteria.

## Art source: github.com/DaddyRaegen/ffbe_asset_dump (checked 2026-11-30)

- **Images only, no game data.** It has unit sprite sheets, animation CSVs, icons, illustrations, equipment/materia
  icons and vision card art. It has no unit stats, abilities, LB, Overdrive, TMR or awakening rows.
- **Has Rain & Lasswell art:** JP unit `100047707` (7★) and `100047727` (NV form). Each has a main and an Overdrive
  (`_OD`) sprite sheet, all animation CSVs, an icon and an illustration. The catalog is in `catalog/unit_master.json`.
- **No art for the Vision Card 883000043** (or any 8830000xx card).
- To use it we'd need to **write** a .cpk pack (so far we only read them); the same work gives real vision card art.
- The unit's game data still has to come from somewhere: the Elvlin fork's Season 5 release when it ships, or a
  JP data dump.

## Unit survey (2026-11-30)

See `fork-unit-survey.md`: every unit in the fork's data r39 that this install lacks, with data completeness, sprites, awakening cards and how the fork hands it out. 46 new obtainable units, 65 units gaining NV/NV+ forms (34 of them you own), the rest NPC or enemy copies.
