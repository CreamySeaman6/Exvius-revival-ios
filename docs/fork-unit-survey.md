# Fork unit survey: every unit the fork has that this install doesn't

Run 2026-11-30, read-only. Compares the Elvlin fork's game data (data r36/r39, `F_UNIT_MST` and the tables the unit builder follows) with this install's shipped data **before** the Squall port, so Squall is listed as a reference row. Nothing on the server or in the save was changed; the save was only read to see which base units you own.

Script and raw output: the session scratchpad (`survey/run.py`, `survey/survey2.json`); the scratchpad can be lost, this file is the record. Re-run when the fork ships a new data revision (Season 5 isn't in r39).

## Summary

| Group | Units | Forms | What it means |
|---|---|---|---|
| **A. New units the fork hands out** | 46 | 145 | On the fork's banners, shops or rewards. Each needs the builder run plus a banner (or a shop/reward entry). |
| **B. New NV / NV+ forms of units this install already has** | 65 | 136 | Awakening targets for existing units (e.g. Legendary Hero Sephiroth 207002407 → 27 → 37). No banner needed: you awaken the base. You own the base of **34**. |
| C. NPC and story-guest copies | 13 | 45 | Not handed out anywhere in the fork (800xxxxxx story copies of Rain/Lasswell/Fina…, The Emperor (FFII), The Undying, Tegmine, Brave Shift "Knight" 891000017). Skip. |
| C. Enemy copies | 1 | 93 | 700000000–093: player units used as enemies in the fork's event battles. Skip. |
| C. Other | 3 | 7 | Kevin 312000307, Duran/Angela 3★–5★ forms: no fork source and no awakening link. Skip. |

**Headline findings**

- **Data is English and almost complete for every unit in A and B.** Every name, skill and description has English text. The few ids that neither data set has:
  - 16 units in group B (Sophie, Zack, Genesis, Kuja, Yuna, Shantotto, Ramza, Orlandeau, Agrias, Ace, Bart, Shiloh, Fledgling Warrior, Evoker, Envy, Greed) name a **unit-specific Master's Crown** (`Ew8e6BAc`, 3500xxxxx) that doesn't exist. Harmless: the crown swap from 2026-11-24 (`sublimation_skill`, `exvius_actions_shops.py`) only spends a unit's own crown when you hold enough of it, so these units use the generic crown (checked).
  - Celes, Nameless Shadow and Fang have ability-enhancement recipes that cost items 882000361/882000362, which don't exist anywhere, so those enhancements couldn't be paid for.
  - Rubicante and Barbariccia (10000361) and Ashal (100045507, its JP base unit) each have one stray reference; likely harmless.
- **Sprites are already served for almost all of them**, because the fork's `unit6_common.cpk` (served here since the Squall port) and the shipped packs carry them. Exceptions: 5 forms in group A (Black Flame Hyoh, Rubicante, Barbariccia) and 4 in group B (Devoted Summoner Yuna, Blade of Vengeance Ibara) have their sprite only in the DaddyRaegen dump (needs a pack builder), and 6 forms in group B (Eternal Radiance Elena, Richt, Hyoh & Panthera Ultimus NV forms) have no sprite anywhere.
- **Vision Card art is the gap.** 11 awakening cards (883000020, 021, 028, 037, 038, 042, 043, 057, 058, 066, 071) have no art in any pack we have or in the DaddyRaegen dump, the same as Squall's 883000043. They'd work like Squall's: borrowed art from a shipped card with the same name or stats, or no picture.
- **No LB movies** for any of these units, in our packs or the fork's release lists. Squall's LB plays without one, so this probably doesn't matter.
- **Shared rows**: most of group A replaces a handful of our rows (awakening/material rows that gained the unit). The SaGa/DQ units (346/348–351) replace 16–25 each; the 891/892 units replace almost none.

**Progress (2026-12-01):** group B ported and confirmed on the phone: Legendary Hero Sephiroth, Young Hero Zack. Then the other 27 owned, sprite-complete units (`docs/nv-batch-2026-12-01.md`), not yet checked on the phone. The builder now also takes a ported form's extra LB level rows and the NV-only learning rows keyed by its 7★ family. Group B blocked on sprites: Eternal Radiance Elena, Richt, Hyoh & Panthera Ultimus (none anywhere), Devoted Summoner Yuna, Blade of Vengeance Ibara (DaddyRaegen dump only).

**Suggested order**

1. **Group B for units you own** (34): smallest ports (often 2 unit rows + 1 awakening row, plus their abilities), no banner. They change units already in your box, so back up `server/state/campaign.json` first and do one first as a test.
2. **Group A, Lost Nation / FFVIII / Star Ocean batch** (810, 891, 892 ids): same shape as Squall, sprites served, English. Each needs a banner and borrowed card art.
3. **Group A, SaGa / Dragon Quest batch** (346, 348–351): complete data, sprites served, cards with art; most rows shared, so test one first.
4. Leave for a pack builder: units marked "dump" or "none" below.

Column notes: *Rows* is how many rows the builder would bring in; *Shared* is how many of those replace rows of ours; *Unresolved* counts ids in the unit's own rows (unit, awakening, LB, NV EX, abilities learned) that neither data set has; *Fork source* counts the fork's files that hand the unit out (its banners include big catch-all ones, so "banner ×10" doesn't mean ten featured banners); *Sprites* checks the battle sprite sheet (`unit_anime_<id>.png`) only, not icons or illustrations.

## A. New units the fork hands out

| Unit | Forms | Rows | Shared | Unresolved | LB / OD | Awakening card | Sprites | Fork source |
|---|---|---|---|---|---|---|---|---|
| Black Flame Hyoh (owned family) | 100041507, 100041527, 100041537 | 38 | 12 |  | LB / — | 900020101 (ours, art) | 1 served, 2 dump | banner ×14 |
| Paladin of Grandshelt | 100043907, 100043917, 100043927, 100043937 | 48 | 8 |  | LB / OD | 100009001 (ours, art) | all served | banner ×23, shop ×1 |
| Rubicante | 204001805, 204001806, 204001807, 204001817 | 9 | 0 | 1 (10000361) | LB / — | 900020101 (ours, art) | 2 served, 2 dump | banner ×4 |
| Barbariccia | 204001904 … 204001917 (5) | 11 | 0 | 1 (10000361) | LB / — | 900020101 (ours, art) | 4 served, 1 dump | banner ×2 |
| Ceodore | 204002705, 204002706, 204002707 | 3 | 0 |  | LB / — | — | all served | banner ×6 |
| Ursula | 204002805, 204002806, 204002807 | 3 | 0 |  | LB / — | — | all served | banner ×6 |
| Ellen | 309000507, 309000517 | 228 | 16 |  | LB / — | 309000101 (ours, art) | all served | banner ×11, reward ×1, shop ×1 |
| A2 (jp) | 310000505, 310000506, 310000507 | 5 | 0 |  | LB / — | — | all served | banner ×4 |
| Riesz | 312000105, 312000106, 312000107 | 248 | 3 |  | LB / — | — | all served | banner ×3 |
| Fenrir Knight Riesz | 312000705 … 312000727 (5) | 485 | 8 |  | LB / — | — | all served | banner ×2 |
| Poron | 346000407, 346000417 | 279 | 16 |  | LB / — | 346000201 (ours, art) | all served | banner ×24, reward ×1, shop ×1 |
| Hero Alan | 346000507, 346000517, 346000527, 346000537 | 263 | 21 |  | LB / — | 346000301 (ours, art) | all served | banner ×11, reward ×1, shop ×1 |
| Hero Asthea | 346000607, 346000617 | 281 | 16 |  | LB / — | 346000301 (ours, art) | all served | banner ×9, reward ×1, shop ×1 |
| Sea King II Caesarion | 346000707, 346000717, 346000727, 346000737 | 270 | 23 |  | LB / — | 346000101 (ours, art) | all served | banner ×9, reward ×1, shop ×1 |
| Imagine | 346000807, 346000817, 346000827, 346000837 | 328 | 25 |  | LB / — | 346000401 (ours, art) | all served | banner ×11, reward ×1, shop ×1 |
| Hero Arus | 346000907, 346000927 | 196 | 13 |  | LB / OD | 346000301 (ours, art) | all served | banner ×8, reward ×1, shop ×1 |
| Albert | 348000107, 348000117 | 231 | 16 |  | LB / — | 350000101 (ours, art) | all served | banner ×10, reward ×1, shop ×1 |
| Rocbouquet | 349000107, 349000117, 349000127, 349000137 | 289 | 21 |  | LB / — | 351000101 (ours, art) | all served | banner ×11, reward ×1, shop ×1 |
| Asellus | 350000107, 350000117, 350000127, 350000137 | 303 | 19 |  | LB / — | 352000101 (ours, art) | all served | banner ×6, reward ×1, shop ×1 |
| Gustave XIII | 351000107, 351000117 | 252 | 18 |  | LB / — | 353000101 (ours, art) | all served | banner ×7, reward ×1, shop ×1 |
| Careena | 810000607, 810000617, 810000627, 810000637 | 380 | 2 |  | LB / — | 883000071 (fork, NO ART) | all served | banner ×11, shop ×1 |
| Val | 810000707, 810000727 | 286 | 2 |  | LB / OD | 883000071 (fork, NO ART) | all served | banner ×10, shop ×1 |
| Natural Charisma Laguna | 810000907, 810000917, 810000927, 810000937 | 357 | 2 |  | LB / OD | 883000043 (fork, NO ART) | all served | banner ×8, shop ×1 |
| SeeD Elite Squall *(ported)* | 810001007, 810001027 | 273 | 7 |  | LB / OD | 883000043 (fork, NO ART) | all served | banner ×10, shop ×1 |
| Inherited Sorceress Power Rinoa | 810001107, 810001127 | 242 | 2 |  | LB / OD | 883000042 (fork, NO ART) | all served | banner ×9, shop ×1 |
| Duran JP | 820005505 … 820005527 (5) | 430 | 0 |  | LB / — | — | all served | banner ×2 |
| Angela JP | 820006605 … 820006627 (5) | 454 | 0 |  | LB / — | — | all served | banner ×2 |
| Rain -Revenge of the Lost Nation- | 891000000, 891000001 | 269 | 0 |  | LB / OD | 883000020 (fork, NO ART) | all served | banner ×12, shop ×1 |
| Lasswell -Revenge of the Lost Nation- | 891000002, 891000003 | 258 | 0 |  | LB / OD | 883000020 (fork, NO ART) | all served | banner ×13, shop ×1 |
| Fina -Revenge of the Lost Nation- | 891000004, 891000005 | 261 | 0 |  | LB / OD | 883000020 (fork, NO ART) | all served | banner ×11, shop ×1 |
| Ashal | 891000006, 891000007 | 280 | 2 | 1 (100045507) | LB / OD | 883000021 (fork, NO ART) | all served | banner ×1 |
| KOG -Revenge of the Lost Nation- | 891000008, 891000009, 891000010, 891000011 | 326 | 2 |  | LB / OD | 883000020 (fork, NO ART) | all served | banner ×11, shop ×1 |
| Light of Hope Onion Knight | 891000016, 891000018 | 286 | 0 |  | LB / — | 883000028 (fork, NO ART) | all served | banner ×7 |
| Esper's Hidden Power Terra | 891000024, 891000025 | 281 | 2 |  | LB / OD | 883000038 (fork, NO ART) | all served | banner ×11 |
| Star Traveller Tifa | 891000034, 891000035 | 49 | 0 |  | — / OD | 207001401 (ours, art) | all served | banner ×8 |
| Lightning - Defiers of Fate | 891000048, 891000049 | 271 | 4 |  | LB / OD | 883000057 (fork, NO ART) | all served | banner ×3 |
| Traveler from the Blue Planet Claude | 891000056, 891000057, 891000058, 891000059 | 319 | 0 |  | LB / — | 883000066 (fork, NO ART) | all served | banner ×13, shop ×1 |
| Girl with Healing Powers Rena | 891000060, 891000061, 891000062, 891000063 | 346 | 0 |  | LB / — | 883000066 (fork, NO ART) | all served | banner ×13, shop ×1 |
| Innocent Inventor Precis | 891000064, 891000065, 891000066, 891000067 | 291 | 0 |  | LB / — | 883000066 (fork, NO ART) | all served | banner ×8, shop ×1 |
| Traitor to the Empire Celes | 892000000, 892000001, 892000002, 892000003 | 290 | 0 | 1 (882000361) | LB / — | 883000037 (fork, NO ART) | all served | banner ×4 |
| Nameless Shadow | 892000004, 892000005, 892000006, 892000007 | 322 | 0 | 1 (882000361) | LB / — | 883000037 (fork, NO ART) | all served | banner ×8 |
| Truth's Journey Cloud | 892000008, 892000009 | 34 | 0 |  | — / OD | 207001401 (ours, art) | all served | banner ×3 |
| Brave Dragoon Fang | 892000024, 892000025, 892000026, 892000027 | 325 | 0 | 1 (882000362) | LB / — | 883000057 (fork, NO ART) | all served | banner ×4 |
| Chosen King's Guide Lunafreya | 892000030, 892000031, 892000032, 892000033 | 340 | 0 |  | LB / — | 883000058 (fork, NO ART) | all served | banner ×6 |
| Red XIII, Descendant of the Proud Tribe | 892000040, 892000041, 892000042, 892000043 | 45 | 0 |  | — / — | 207001401 (ours, art) | all served | banner ×3 |
| Neilikka -Esper of Destruction- | 892000044, 892000045 | 33 | 0 |  | — / — | 100009001 (ours, art) | all served | banner ×4 |

## B. New NV / NV+ forms of units this install already has

| Unit | New forms | Awakens from | You own | Rows | Shared | Awakening card | Sprites |
|---|---|---|---|---|---|---|---|
| Rain | 100000107, 100000117, 100000127 | 100000106 | **yes** | 293 | 0 | — | all served |
| Lasswell | 100000207, 100000217, 100000227 | 100000206 | **yes** | 322 | 0 | — | all served |
| Fina | 100000307, 100000367, 100000377 | 100000306 | **yes** | 293 | 0 | — | all served |
| Zile | 100015207, 100015217, 100015227 | 100015206 | **yes** | 136 | 0 | — | all served |
| Dressy Aileen | 100022017, 100022027 | 100022007 | **yes** | 112 | 0 | — | all served |
| Taivas | 100035927, 100035937 | 100035907 | **yes** | 446 | 0 | 100004401 (ours, art) | all served |
| Dark Rain | 100037827, 100037837 | 100037807 | **yes** | 568 | 0 | 100005001 (ours, art) | all served |
| Knights of Grandshelt | 100038627, 100038637 | 100038607 | **yes** | 571 | 0 | 100005501 (ours, art) | all served |
| Vanharma | 100040127, 100040137 | 100040107 | **yes** | 228 | 0 | 100006601 (ours, art) | all served |
| Dioxus | 100040627, 100040637 | 100040607 | **yes** | 568 | 0 | 100007001 (ours, art) | all served |
| Flaring Aether Rain | 100041227, 100041237 | 100041207 | **yes** | 718 | 0 | 100007401 (ours, art) | all served |
| Snovlinka | 100041927, 100041937 | 100041907 | **yes** | 229 | 0 | 100007901 (ours, art) | all served |
| Sophie | 100043827, 100043837 | 100043807 | **yes** | 10 | 0 | 100009301 (ours, art) | all served |
| Awakened Warrior of Light | 201000417, 201000427 | 201000407 | **yes** | 65 | 0 | — | all served |
| Fledgling Warrior | 201000627, 201000637 | 201000607 | **yes** | 12 | 0 | 201000101 (ours, art) | all served |
| Black Mage Arc | 203004317, 203004327 | 203004307 | **yes** | 97 | 0 | — | all served |
| Evoker | 203004527, 203004537 | 203004507 | **yes** | 14 | 0 | 203000301 (ours, art) | all served |
| Palom & Porom | 204002617, 204002627 | 204002607 | **yes** | 202 | 0 | — | all served |
| Magitek Warrior Terra | 206002117, 206002127 | 206002107 | **yes** | 481 | 0 | — | all served |
| Legendary Hero Sephiroth | 207002427, 207002437 | 207002407 | **yes** | 620 | 0 | 207000601 (ours, art) | all served |
| Young Hero Zack | 207002627, 207002637 | 207002607 | **yes** | 294 | 0 | 207000701 (ours, art) | all served |
| Genesis | 207002827, 207002837 | 207002807 | **yes** | 299 | 0 | 207000901 (ours, art) | all served |
| Sorceress's Knight Squall | 208002527, 208002537 | 208002507 | **yes** | 75 | 0 | 208000301 (ours, art) | all served |
| Planet Destroyer Kuja | 209003227, 209003237 | 209003207 | **yes** | 196 | 0 | 209000201 (ours, art) | all served |
| High Summoner Braska | 210001117, 210001127 | 210001107 | **yes** | 447 | 0 | — | all served |
| Devoted Summoner Yuna | 210002927, 210002937 | 210002907 | **yes** | 37 | 0 | 210000901 (ours, art) | 2 dump |
| Unsung Hero Ramza | 253001827, 253001837 | 253001807 | **yes** | 14 | 0 | 253000101 (ours, art) | all served |
| Sword Saint Orlandeau | 253001927, 253001937 | 253001907 | **yes** | 12 | 0 | 253000201 (ours, art) | all served |
| Steadfast Knight Agrias | 253002027, 253002037 | 253002007 | **yes** | 14 | 0 | 253000301 (ours, art) | all served |
| Dunefaring King Bart | 331001827, 331001837 | 331001807 | **yes** | 11 | 0 | 331000301 (ours, art) | all served |
| Blade of Vengeance Ibara | 401014427, 401014437 | 401014407 | **yes** | 496 | 0 | 401006101 (ours, art); 900020101 (ours, art) | 2 dump |
| Eternal Radiance Elena | 401014827, 401014837 | 401014807 | **yes** | 493 | 0 | 401006901 (ours, art); 401007501 (ours, art); 900020101 (ours, art) | 2 none |
| Richt | 401014927, 401014937 | 401014907 | **yes** | 493 | 0 | 401007001 (ours, art); 900020101 (ours, art) | 2 none |
| Hyoh & Panthera Ultimus | 401015627, 401015637 | 401015607 | **yes** | 491 | 0 | 401008701 (ours, art); 900020101 (ours, art) | 2 none |
| Nichol | 100000406, 100000407, 100000417, 100000427 | 100000405 |  | 34 | 0 | — | all served |
| Lid | 100000506, 100000507, 100000517, 100000527 | 100000505 |  | 32 | 0 | — | all served |
| Sakura | 100000606, 100000607, 100000617, 100000627 | 100000605 |  | 36 | 0 | — | all served |
| Jake | 100000706, 100000707, 100000717, 100000727 | 100000705 |  | 29 | 0 | — | all served |
| War Hero Raegen | 100027717, 100027727 | 100027707 |  | 650 | 0 | — | all served |
| Awakened Dragon Akstar | 100031527, 100031537 | 100031507 |  | 629 | 0 | 100000601 (ours, art) | all served |
| Taivas & Yshe | 100040327, 100040337 | 100040307 |  | 437 | 0 | 100006701 (ours, art) | all served |
| Dark Dragon Buffon | 100042127, 100042137 | 100042107 |  | 14 | 0 | 900020101 (ours, art) | all served |
| Hell Ice Emperor Vlad | 100044027, 100044037 | 100044007 |  | 12 | 0 | 900020101 (ours, art) | all served |
| Xezat | 205001517, 205001527 | 205001507 |  | 242 | 0 | — | all served |
| Embracer of Freedom Sabin | 206003327, 206003337 | 206003307 |  | 300 | 0 | 206000401 (ours, art) | all served |
| Lady Shantotto | 211001627, 211001637 | 211001607 |  | 52 | 0 | 211000201 (ours, art) | all served |
| Wondrous Flash Lightning | 213001427, 213001437 | 213001407 |  | 490 | 0 | 213000301 (ours, art) | all served |
| Y'shtola, the Sorceress | 214000617, 214000627 | 214000607 |  | 77 | 0 | — | all served |
| Vermilion Class Zero Ace | 254002327, 254002337 | 254002307 |  | 139 | 0 | 254000201 (ours, art) | all served |
| Primm | 304000207 | 304000206 |  | 24 | 0 | — | all served |
| Popoi | 304000307 | 304000306 |  | 24 | 0 | — | all served |
| Überkilling Machine | 306001107 | 306001106 |  | 133 | 0 | — | all served |
| Slime Knight | 306001207 | 306001206 |  | 133 | 0 | — | all served |
| Hero | 311000117, 311000127 | 311000107 |  | 39 | 0 | — | all served |
| Warlock Charlotte | 312000917, 312000927 | 312000907 |  | 313 | 3 | — | all served |
| Emeralda | 331000307 | 331000306 |  | 3 | 0 | — | all served |
| Billy | 331000907 | 331000906 |  | 3 | 0 | — | all served |
| Grahf | 331001127, 331001137 | 331001107 |  | 240 | 0 | 331000101 (ours, art) | all served |
| Holy Mother Reborn Elly | 331001327, 331001337 | 331001307 |  | 214 | 0 | 331000201 (ours, art) | all served |
| Alice | 336000117, 336000127 | 336000107 |  | 196 | 3 | — | all served |
| Snow White | 336000217, 336000227 | 336000207 |  | 190 | 3 | — | all served |
| Envy | 338000817, 338000827 | 338000807 |  | 187 | 0 | — | all served |
| Greed | 338000917, 338000927 | 338000907 |  | 194 | 0 | — | all served |
| Shiloh | 342000327, 342000337 | 342000307 |  | 14 | 0 | 342000201 (ours, art) | all served |
| Dark Knight Duane | 401014527, 401014537 | 401014507 |  | 491 | 0 | 401006201 (ours, art); 900020101 (ours, art) | all served |

## Caveats

- **Learning rows for units we already have (found 2026-11-30, Sephiroth).** The fork has 1,494 ability-learning rows (`F_UNIT_SERIES_LV_ACQUIRE_MST`) keyed by units this install already has, which the survey's per-unit count doesn't show: 221 NV awakening bonuses like Sephiroth's (flags `5Mgpv8hJ` 1 and `59kRbpKz` 1), ~440 other NV-form rows, ~230 EX-level rows and ~630 plain ones. The NV ones now come with each group-B port. The rest change units already in your box (JP-only additions) and would be a separate decision.

- *Rows* for group B can be large (Legendary Hero Sephiroth 620) because the NV forms bring their own new abilities; those come over with the builder as for Squall.
- "Fork source" only searches the fork's server files for the unit id. A unit with no source may still be reachable in the fork through the game data (e.g. an awakening), which is how group B was identified.
- The Squall row is the reference: it reads complete here and works on the phone, so similar rows should port the same way.

## Beta repo: Elvlin/exvius-offline-beta (checked 2026-12-02)

Season 5 shipped in the **beta** repo, not the main one. Beta app v0.2.0 (2026-11-30), data **r40** (`exvius-season5-data-r40.zip`, 1.2 GB) and **r41** (`exvius-reference-recovery-r41.zip`, abilities/recipes/text fixes). The manifest is `data/latest.json` in that repo, revision 41. The packs carry decoded tables (`static/mst_decoded`, `static/text_decoded`), so a survey only needs range reads of those plus `Ver20_unit6_common.cpk`, `Ver51_unit3_sg_common.cpk` and `Ver6_visioncard3_common.cpk`.

- `F_UNIT_MST`: 3,915 rows (r39: 3,739). **176 new forms, about 75 units**, none of them served here yet. All in English.
- **Every new form has a battle sprite** in the beta's `unit6`/`unit3_sg` packs.
- The beta's `unit3_sg` also has the sprites group B was blocked on: Eternal Radiance Elena (401014827/37), Richt (401014927/37), Hyoh & Panthera Ultimus (401015627/37). Still missing: Black Flame Hyoh 100041527/37, Rubicante/Barbariccia old forms, Devoted Summoner Yuna, Blade of Vengeance Ibara (DaddyRaegen dump only).
- **Vision Cards**: 32 new cards, 31 with real art in `visioncard3`. It also has real art for 8 of the 11 cards we had no art for: 883000020, 021, 037, 038, 057, 058, 066, 071. Still none: 028 (Onion Knight), 042, 043 (Squall), which keep their borrowed art.

New units (id = first form; most have an NV and an NV+ form, a second id usually is the Brave Shift/alternate form):
- **Season 5 / original**: Rain & Lasswell 810005107; Determined Crimson Blade Rain 810003507; Memories of Departure Rain 810003907; Azure Blade of Oath Lasswell 810003807; Destined Bloodline Lasswell 810004307; Faithful Scarlet Bow Fina 810003607; Fate Defying Dark Fina 810003707; Light that Weaves Bonds Fina 810004707; Sword of Conviction Veritas of the Dark 810004007; Hero of Paladia Raegen 810004407; Rising Star of Hope Roca 810004507; A Shield to Protect Friends Daisy 810004607; Origin of Awakening Taivas 810004807; Blades of Revolution Rhus 810004907; Legend of Origin Snovlinka 810005007; Ultimate Power Rain 810000407; -Ultimate Summon- Akstar/Raegen/Snovlinka/Rhus 810000107–517; Dark Fortress Vanharma 810000807/817 (Dark Visions Abyss reward); Chaos Bismarck 810005207/217; Ashen King Mont 810003307; Richt (JP) 810003407/417; Hyoh & Panthera Ultimus (JP) 810001307/317; Elena (JP) 892000034/035; Ibara (JP), Louise (JP), White Dragon Ling (JP) 891000070–075; Lucio, Light of Brilliance 891000068.
- **FF series**: Cloud & Zack 810001707; Final Cetra Aerith 810001807; Atoning Gunslinger Vincent 810001907; Onyx Wings Sephiroth 810002007; Dark Sorcerer Golbez 810002307; Moon-Guided Paladin Cecil 810002407; Noble Dragoon Kain 810002507/517; Zeromus 810002607/617; Thief Seeking Home Zidane 810002907; Innocent Black Mage Vivi 810003007; Noble Princess Garnet 810003207; Necron 810003107/117; Journey Seeker Bartz 810004107; Neo Exdeath 810004207/217; Ultimecia 810001207/217; Rebel Soldier Firion 891000012/013; Cloud of Darkness 891000020/021; Kefka 891000026/027; Secret Destiny Shinobi Yuffie 891000030/031; Blitz Ace Tidus 891000036; Braska's Final Aeon 891000038/039; Youth Longing for the Skies Vaan 891000042; Orphan 891000044/045; Ardyn 891000050/051; Chosen Future King Noctis 891000054; Item Master Rikku 892000010/011; Auron who Guides the Story 892000014/015; Unwavering Loyalty Basch 892000018/019; Indomitable Hero Snow 892000022; Ardyn the King's Avenger 892000028.
- **Collabs**: Elite Swordsman Citan 810002707, Power Beyond God Fei 810002807 (Xenogears); Papuwa 810001507, Shintaro 810001607; Kukuri 810002107, Nike 810002207.
- New 7★ forms: Rubicante 204001827, Barbariccia 204001927.
