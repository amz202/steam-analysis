
# Step 3: developer / publisher matching (measured, no rule chosen)

Generated 2026-12-12 17:31. Nothing in this report is applied to output/games.parquet. Runtime is given at the end.

Names are read from the developer and publisher lists in interim/games_step2.parquet (blank strings dropped), restricted to the app_ids in output/games.parquet. Level definitions: L0 exact string; L1 lowercase, trim, collapse whitespace; L2 plus accent and punctuation removal (letters and digits of all scripts kept); L3 plus trailing legal suffixes (inc, ltd, llc, co, corp, gmbh, sa, sro, pty, plc, limited, corporation; "s.a." and "s.r.o." become sa and sro after L2); L4 plus studio and studios; L5 plus games, entertainment, interactive, software, productions. Suffixes are removed from the end of the name only, repeatedly. If removal would leave nothing, the previous level's form is kept. Variants for several names: (a) identical sets, (b) every publisher is also a developer, (c) at least one name in common; for games with one developer and one publisher all three coincide.


## 0. Inputs and checks


**Games with no developer or no publisher get NULL in every candidate column**

| kept_games | no_developer | no_publisher | null_candidates_total | games_evaluated | list_length_differs_from_count_column |
|---|---|---|---|---|---|
| 114,003 | 70 | 565 | 635 | 113,368 | 0 |


**Normalization diagnostics over 83,588 distinct names (developer and publisher together)**

| level | distinct_keys | names_where_fallback_to_previous_form_was_used |
|---|---|---|
| L0 | 83,588 | 0 |
| L1 | 82,679 | 0 |
| L2 | 82,388 | 12 |
| L3 | 81,775 | 1 |
| L4 | 81,157 | 4 |
| L5 | 79,503 | 14 |


## 1. Normalization levels (cumulative)

Games evaluated: 113,368 (of 114,003; 635 NULL). Gain = games matched at this level minus the previous level.


**Games matched per level and variant (a: identical sets; b: every publisher is also a developer; c: at least one name in common)**

| level | (a) matched | (a) gain | (b) matched | (b) gain | (c) matched | (c) gain |
|---|---|---|---|---|---|---|
| L0 | 80,619 | n/a | 84,127 | n/a | 86,211 | n/a |
| L1 | 80,760 | 141 | 84,282 | 155 | 86,370 | 159 |
| L2 | 80,823 | 63 | 84,349 | 67 | 86,430 | 60 |
| L3 | 80,949 | 126 | 84,488 | 139 | 86,574 | 144 |
| L4 | 81,080 | 131 | 84,625 | 137 | 86,717 | 143 |
| L5 | 81,384 | 304 | 84,941 | 316 | 87,041 | 324 |


**Same, as a share of evaluated games (percent)**

| level | (a) share_pct | (b) share_pct | (c) share_pct |
|---|---|---|---|
| L0 | 71.113 | 74.207 | 76.045 |
| L1 | 71.237 | 74.344 | 76.186 |
| L2 | 71.293 | 74.403 | 76.238 |
| L3 | 71.404 | 74.525 | 76.365 |
| L4 | 71.519 | 74.646 | 76.492 |
| L5 | 71.787 | 74.925 | 76.777 |


### 1.1. Pairs that newly match at L2

Distinct (developer, publisher) name pairs newly matching: 50, in 71 games (a game with several names may already match through another pair). 15 random pairs (seed 42):

| developer_name | publisher_name | normalized_name | games |
|---|---|---|---|
| Ignis Sanat | Ignis Sanat 🔥 | ignis sanat | 2 |
| A Rocket's Intensity | A Rocket’s Intensity | a rockets intensity | 1 |
| The Amazing T,K LLC | The Amazing T.K LLC | the amazing tk llc | 1 |
| Studio Elan | Studio Élan | studio elan | 1 |
| Super Andersen Bros, | Super Andersen Bros | super andersen bros | 1 |
| Cyan Worlds Inc. | Cyan Worlds Inc | cyan worlds inc | 1 |
| DM Games Pty Ltd | DM Games Pty Ltd, | dm games pty ltd | 1 |
| 2Pi Interactivee Pvt. Ltd | 2Pi Interactivee Pvt. Ltd. | 2pi interactivee pvt ltd | 1 |
| Babaroga LLC | Babaroga, LLC | babaroga llc | 1 |
| 个人工作室（Two friends） | 个人工作室（Two friends ） | 个人工作室two friends | 1 |
| Raytrace Interactive | Ray-trace Interactive | raytrace interactive | 1 |
| whitelioncubua | whitelioncubua. | whitelioncubua | 1 |
| Subaltern Games, LLC, | Subaltern Games, LLC | subaltern games llc | 1 |
| FAS3 Estudios S.L. | FAS3 Estudios S.L | fas3 estudios sl | 1 |
| Devs United Games, Inc | Devs United Games, Inc. | devs united games inc | 1 |


### 1.2. Pairs that newly match at L3

Distinct (developer, publisher) name pairs newly matching: 110, in 146 games (a game with several names may already match through another pair). 15 random pairs (seed 42):

| developer_name | publisher_name | normalized_name | games |
|---|---|---|---|
| Cosmo Machia | Cosmo Machia inc. | cosmo machia | 4 |
| Homph | Homph LLC | homph | 2 |
| CAPCOM CO., LTD. | Capcom | capcom | 2 |
| Koltiro Games | Koltiro Games LLC | koltiro games | 1 |
| Minority Media Inc. | Minority Media | minority media | 1 |
| Real Maxwell | Real Maxwell LLC | real maxwell | 1 |
| Cosmo Machia inc. | Cosmo Machia | cosmo machia | 1 |
| House.PNG | House.PNG, LLC | housepng | 1 |
| Bloober Team SA | Bloober Team | bloober team | 1 |
| Kanda Technologies | Kanda Technologies Inc. | kanda technologies | 1 |
| Wither Studios | Wither Studios, LLC | wither studios | 1 |
| Holistic Design | Holistic Design, Inc. | holistic design | 1 |
| Beyond Technical Inc. | Beyond Technical | beyond technical | 1 |
| 562 Interactive | 562 Interactive LLC. | 562 interactive | 1 |
| Folkvang Studios, Inc | Folkvang Studios | folkvang studios | 1 |


### 1.3. Pairs that newly match at L4

Distinct (developer, publisher) name pairs newly matching: 109, in 146 games (a game with several names may already match through another pair). 15 random pairs (seed 42):

| developer_name | publisher_name | normalized_name | games |
|---|---|---|---|
| yayapipi | Yayapipi Studio | yayapipi | 3 |
| Nutria Gold | Nutria Gold Studio | nutria gold | 2 |
| Stoic | Stoic Studio | stoic | 2 |
| Lost Pilgrims Studio | Lost Pilgrims Studios | lost pilgrims | 2 |
| V-Nova | V-Nova Studios | vnova | 1 |
| Vyrulent Studios | Vyrulent | vyrulent | 1 |
| Ottercopter | Ottercopter Studios, LLC | ottercopter | 1 |
| Chiodo | Chiodo Studios LLC | chiodo | 1 |
| ShenWishes | ShenWishes Studio | shenwishes | 1 |
| RedEeyore | RedEeyore Studios | redeeyore | 1 |
| Dragofinder | Dragofinder Studio | dragofinder | 1 |
| IT-Fun | IT-Fun Studios | itfun | 1 |
| BladezGaming | BladezGaming Studios | bladezgaming | 1 |
| Dio | Dio Studio | dio | 1 |
| Nuclear Mages Studio | Nuclear Mages | nuclear mages | 1 |


### 1.4. Pairs that newly match at L5

Distinct (developer, publisher) name pairs newly matching: 243, in 340 games (a game with several names may already match through another pair). 15 random pairs (seed 42):

| developer_name | publisher_name | normalized_name | games |
|---|---|---|---|
| Apogee Software | Apogee Entertainment | apogee | 5 |
| Shmurdik | Shmurdik Games | shmurdik | 3 |
| Xaviant | Xaviant Games | xaviant | 3 |
| Waz | Waz Games | waz | 2 |
| Volrest | Volrest Games | volrest | 2 |
| Lazy Monday Games | Lazy Monday Ltd | lazy monday | 2 |
| Lucasfilm Games | Lucasfilm | lucasfilm | 2 |
| Retromind | Retromind Interactive | retromind | 2 |
| HomeStudio Games | HomeStudio Entertainment | homestudio | 1 |
| Crimson | Crimson Games | crimson | 1 |
| Matt Worden | Matt Worden Games | matt worden | 1 |
| Bushiroad Games | Bushiroad Inc. | bushiroad | 1 |
| Brainyplanet | Brainyplanet Productions | brainyplanet | 1 |
| Bomb Sequitur Games | Bomb Sequitur | bomb sequitur | 1 |
| Monky | Monky Games | monky | 1 |


## 2. Games with several developers or publishers (L3 names)


**Counts among games with developer_count > 1 or publisher_count > 1 (variants are nested: a within b within c)**

| variant | games |
|---|---|
| (a) identical sets | 797 |
| (b) every publisher is also a developer | 4,336 |
| (c) at least one name in common | 6,422 |
| (b) but not (a) | 3,539 |
| (c) but not (b) | 2,086 |
| none of the variants | 4,321 |
| all multi-valued games evaluated | 10,743 |


### 2a. Examples: (a) identical sets

797 games; 10 random examples (seed 42):

| app_id | name | developers | publishers |
|---|---|---|---|
| 1622980 | Fire Sale | Neal Schweighart ; Evan Schweighart | Neal Schweighart ; Evan Schweighart |
| 2508210 | Lair of Torment | Admia ; a1esska ; Notex | Admia ; a1esska ; Notex |
| 1410740 | IDIOT | Andreev Worlds ; Gamesforgames | Gamesforgames ; Andreev Worlds |
| 1737170 | Among Dots | Octane ; JKK_WORKS | Octane ; JKK_WORKS |
| 4077800 | Silly Survivors | DenaZ ; SillyWorks | DenaZ ; SillyWorks |
| 872990 | Stream Games | Lipe Pereira(bro) ; IceMakerZero | Lipe Pereira(bro) ; IceMakerZero |
| 2521400 | 愚人船 NARRENSCHIFF | Anonymous ; Anonymous | Anonymous ; Anonymous |
| 1657170 | Suspicious Downpour | Sugoi Yellow ; fatherbeno | Sugoi Yellow ; fatherbeno |
| 1111300 | Aim FTW | NetPlay, Inc. ; Retrocausal Studios | NetPlay, Inc. ; Retrocausal Studios |
| 3645640 | Dumpster Baby | Josef Arnold ; Sam Bowsher ; Tommy Bozzelli ; Angel Hardy ; Leah Stewart | Josef Arnold ; Sam Bowsher ; Tommy Bozzelli ; Angel Hardy ; Leah Stewart |


### 2b. Examples: (b) every publisher is also a developer, but not identical (b not a)

3,539 games; 10 random examples (seed 42):

| app_id | name | developers | publishers |
|---|---|---|---|
| 2383860 | Octodad (Student Edition) | Young Horses: Free Range ; Young Horses | Young Horses |
| 1757470 | Slide Stories: Bucky's Quest | Remix Games ; Gregory Oliveira | Remix Games |
| 1158660 | I (DON'T) HATE HENTAI PUZZLES | PixelGreeds ; HarDDeer | PixelGreeds |
| 2593450 | Furi Demake - The Chain | Sylph ; The Game Bakers | The Game Bakers |
| 1847610 | Return of the Host | David Kviloria ; SKYSTAR GAMES | SKYSTAR GAMES |
| 2370110 | 定時制の人妻JK - Married Girls' Night School - | CyberStep, Inc. ; Rideon Works Co. Ltd, | CyberStep, Inc. |
| 529670 | The Bellows | BOT Jungle Productions ; Evan Davis ; Bryce Davis ; Gehrig Gosslin | BOT Jungle Productions |
| 2600620 | Lost Princess | Tero Lunkka ; Valkeala Software | Tero Lunkka |
| 1174980 | Mazetools Mutant | Stephan Kloss ; Ectoplastic UG | Ectoplastic UG |
| 1215930 | Ramiwo | Bil Deerbuch ; Matto | Bil Deerbuch |


### 2c. Examples: (c) at least one name in common, but not every publisher is a developer (c not b)

2,086 games; 10 random examples (seed 42):

| app_id | name | developers | publishers |
|---|---|---|---|
| 3963950 | Your Cock | CrowZ Games | FHNBHJ ; CrowZ Games |
| 1844260 | My Cute Girls | Kotovodk Studio | Kotovodk Studio ; firstgamedev |
| 3207510 | The Tunnel | Razero | Razero ; Kahrahka |
| 1140440 | OMON Simulator | Ukrainian Bears ; Hideo Milos | United Nations ; Putin The Best ; Ukrainian Bears |
| 1710870 | Super Drag Race | Raciebug ; Tero Lunkka | Tero Lunkka ; Valkeala Software |
| 409320 | Syndrome | Camel 101 | Camel 101 ; WhisperGames |
| 1193760 | WarriOrb: Prologue | Not Yet | Not Yet ; Maple Whispering Limited |
| 1745260 | Girls Cairo Papyrus | Madsug | RMAsia ; Madsug |
| 1254670 | Night Reverie | Somber Pixel | Somber Pixel ; indienova |
| 1387590 | 列传：革新战争 | Ash Game Studio | Ash Game Studio ; DreamStep |


## 3. Near-misses not matched at L5 (shown only, not applied)

Population: (developer, publisher) name pairs that appear together in the same game and are not equal at L5. Similarity: difflib.SequenceMatcher on token-sorted strings (rapidfuzz not importable) on the L5 names, threshold 85. Distinct L5 pairs scored: 29,888.


**Near-miss counts**

| distinct_pairs_at_or_above_threshold | games_with_such_a_pair | of_which_not_matched_at_L5_variant_c |
|---|---|---|
| 144 | 204 | 190 |


**Top 40 near-miss pairs by similarity**

| developer_example | publisher_example | dev_l5 | pub_l5 | similarity | games |
|---|---|---|---|---|---|
| Kira Gladkova, Mark Shumarov | Mark Shumarov, Kira Gladkova | kira gladkova mark shumarov | mark shumarov kira gladkova | 100 | 1 |
| Denis Kadykov | Kadykov Denis | denis kadykov | kadykov denis | 100 | 1 |
| LYU YANNAN | YANNAN LYU | lyu yannan | yannan lyu | 100 | 1 |
| Sean Lally Architecture Sarl | Sean Lally Architecure sarl | sean lally architecture sarl | sean lally architecure sarl | 98.182 | 1 |
| Ferran GD QuickGames | Ferran GD QuickGgames | ferran gd quickgames | ferran gd quickggames | 97.561 | 1 |
| Phun Peeticharoethum | Phun Peeticharoenthum | phun peeticharoethum | phun peeticharoenthum | 97.561 | 1 |
| Festival of Delusion | Festival of Dellusion | festival of delusion | festival of dellusion | 97.561 | 1 |
| Aidan "AJ" James Ramsey | Aidan "AJ"James Ramsey | aidan aj james ramsey | aidan ajjames ramsey | 97.561 | 1 |
| LingoGamesProduction | LingoGamesProductions | lingogamesproduction | lingogamesproductions | 97.561 | 1 |
| Mikhail Ramanouski | Mikhail Ramanousk | mikhail ramanouski | mikhail ramanousk | 97.143 | 1 |
| Pirate goup media | Pirate group media | pirate goup media | pirate group media | 97.143 | 1 |
| Sahuaro Estudio | Sahuario Estudio | sahuaro estudio | sahuario estudio | 96.774 | 1 |
| HAIBOKU Workshop | HAIBOKUWorkshop | haiboku workshop | haibokuworkshop | 96.774 | 1 |
| GamerSolitario | Gamer Solitario | gamersolitario | gamer solitario | 96.552 | 1 |
| Erik Brunnström | Erik Brunström | erik brunnstrom | erik brunstrom | 96.552 | 1 |
| Piglet_Sandwich | Piglet Sandwich Studios | pigletsandwich | piglet sandwich | 96.552 | 1 |
| Spooky House Studios UG haftungsbeschraenkt | Spooky House Studios UG haftungschraenkt | spooky house studios ug haftungsbeschraenkt | spooky house studios ug haftungschraenkt | 96.386 | 1 |
| Clockwork Wolf | ClockWorkWolf | clockwork wolf | clockworkwolf | 96.296 | 2 |
| Sons of Welder | Sons of Welde | sons of welder | sons of welde | 96.296 | 1 |
| Spacefarer RAD Ltd. | Spacefarer R&D Ltd. | spacefarer rad | spacefarer rd | 96.296 | 1 |
| Quacky Vhalee LTD | Quackyy Vhalee LTD | quacky vhalee | quackyy vhalee | 96.296 | 1 |
| Vacantknight5 | Vacantknight Studios | vacantknight5 | vacantknight | 96 | 4 |
| Jakeercgames | Jakeerrcgames | jakeercgames | jakeerrcgames | 96 | 1 |
| Kingdompots | Kingdom Pots | kingdompots | kingdom pots | 95.652 | 1 |
| June Strings | junestrings | june strings | junestrings | 95.652 | 1 |
| xingchunfang | xinghunfang | xingchunfang | xinghunfang | 95.652 | 1 |
| Andrealphus Games | Andreaphus Games | andrealphus | andreaphus | 95.238 | 1 |
| Dodo Novels | Dodonovels | dodo novels | dodonovels | 95.238 | 1 |
| Mirrorsoft | MIRROR Soft | mirrorsoft | mirror soft | 95.238 | 1 |
| herron_wask | Herron Wask | herronwask | herron wask | 95.238 | 1 |
| Mesa World | Mensa World | mesa world | mensa world | 95.238 | 1 |
| Thucyidides Games | Thucydides Games | thucyidides | thucydides | 95.238 | 1 |
| Del_Player | DEL PLAYER | delplayer | del player | 94.737 | 4 |
| Mega Sloth Studios | MegaSloth | mega sloth | megasloth | 94.737 | 1 |
| JIMIJMI19 | JIMIJIMI19 | jimijmi19 | jimijimi19 | 94.737 | 1 |
| Oli Taylor | Oli Tayor | oli taylor | oli tayor | 94.737 | 1 |
| BazKreyol | Baz Kreyol Games | bazkreyol | baz kreyol | 94.737 | 1 |
| Kilin Aleksandr Evgenyevich | IE Kilin Aleksandr Evgenyevich | kilin aleksandr evgenyevich | ie kilin aleksandr evgenyevich | 94.737 | 1 |
| FishPond | Fish Pond Studio | fishpond | fish pond | 94.118 | 2 |
| Alienguy | Alienguy's Games | alienguy | alienguys | 94.118 | 2 |


## 4. Subsidiary / containment pairs (shown only, NOT self-published under our rule)

Population as in section 3. A pair counts when one L5 name is a whole-word contiguous part of the other ("ubisoft montreal" contains "ubisoft"; "art" does not match "smart").


**Containment counts**

| distinct_pairs | games_with_such_a_pair | pairs_also_in_section_3 |
|---|---|---|
| 747 | 1,653 | 22 |


**20 containment pairs with the most games**

| developer_example | publisher_example | containment | games |
|---|---|---|---|
| Laush Dmitriy Sergeevich | Laush Studio | publisher inside developer name | 149 |
| Archor Wright | Archor Games | publisher inside developer name | 99 |
| King Kong | King Kong Gaming | developer inside publisher name | 92 |
| Nikita "Ghost_RUS" | Ghost_RUS Games | publisher inside developer name | 54 |
| IDEA FACTORY Co., Ltd. | Idea Factory International, Inc. | developer inside publisher name | 37 |
| Ubisoft Montréal | Ubisoft | publisher inside developer name | 33 |
| Frontwing | Frontwing USA | developer inside publisher name | 32 |
| Lovely Games | Lovely Games Hentai Club | developer inside publisher name | 19 |
| Paradox Development Studio | Paradox Interactive | publisher inside developer name | 18 |
| Marvelous Inc. | Marvelous Europe | developer inside publisher name | 17 |
| Marvelous Inc. | Marvelous USA, Inc. | developer inside publisher name | 17 |
| Byking RooKIES | Byking Inc. | publisher inside developer name | 16 |
| Schwan OG | OG Games | publisher inside developer name | 15 |
| eSolutions | eSolutions Nordic AB | developer inside publisher name | 14 |
| Ubisoft Montpellier | Ubisoft | publisher inside developer name | 13 |
| HEDE Game Engine | Hede | publisher inside developer name | 12 |
| Daniele Doesn't Matter | Doesn't Matter Games | publisher inside developer name | 11 |
| Ubisoft  Shanghaï | Ubisoft | publisher inside developer name | 9 |
| Goblinz Studio | Goblinz Publishing | developer inside publisher name | 8 |
| NipoBox | NipoBox Publishing | developer inside publisher name | 8 |


## 5. Sanity check for L3 + variant (b)

This candidate (sp_L3_b) is used here only to check plausibility; no rule is chosen.


**Overall (share over evaluated games)**

| games | null_games | self_published | share_pct |
|---|---|---|---|
| 114,003 | 635 | 84,488 | 74.525 |


**By release_year**

| release_year | games_evaluated | self_published | share_pct |
|---|---|---|---|
| 2005 | 7 | 4 | 57.143 |
| 2006 | 61 | 27 | 44.262 |
| 2007 | 81 | 21 | 25.926 |
| 2008 | 130 | 33 | 25.385 |
| 2009 | 275 | 114 | 41.455 |
| 2010 | 218 | 80 | 36.697 |
| 2011 | 242 | 111 | 45.868 |
| 2012 | 316 | 164 | 51.899 |
| 2013 | 435 | 228 | 52.414 |
| 2014 | 1,504 | 794 | 52.793 |
| 2015 | 2,454 | 1,598 | 65.118 |
| 2016 | 4,088 | 2,706 | 66.194 |
| 2017 | 5,862 | 4,216 | 71.921 |
| 2018 | 7,354 | 5,428 | 73.810 |
| 2019 | 7,183 | 5,298 | 73.757 |
| 2020 | 8,712 | 6,418 | 73.669 |
| 2021 | 10,340 | 7,726 | 74.720 |
| 2022 | 11,292 | 8,398 | 74.371 |
| 2023 | 13,221 | 10,017 | 75.766 |
| 2024 | 18,007 | 14,091 | 78.253 |
| 2025 | 21,586 | 17,016 | 78.829 |


**Self-published vs Indie tag (tagged games only)**

| has_indie_tag | self_published | games |
|---|---|---|
| True | True | 36,868 |
| True | False | 11,338 |
| False | True | 23,443 |
| False | False | 11,093 |


**Agreement**

| tagged_games_evaluated | agree | agreement_pct | indie_tag_not_self_published | self_published_not_indie_tag |
|---|---|---|---|---|
| 82,742 | 47,961 | 57.965 | 11,338 | 23,443 |

Excluded from the 2x2: untagged games 30,749; games with NULL self-published flag 635 (some overlap).


**Top 20 publishers by game count (grouped on the L3 name, most common spelling shown; a game with several publishers counts under each)**

| publisher | games | games_evaluated | self_published | self_published_pct |
|---|---|---|---|---|
| BFG Entertainment | 554 | 554 | 0 | 0 |
| 8floor | 344 | 344 | 60 | 17.442 |
| EroticGamesClub | 231 | 231 | 231 | 100 |
| PlayWay S.A. | 223 | 222 | 1 | 0.450 |
| Strategy First | 204 | 204 | 5 | 2.451 |
| Conglomerate 5 | 197 | 197 | 2 | 1.015 |
| Kagura Games | 194 | 194 | 1 | 0.515 |
| Hede | 185 | 185 | 98 | 52.973 |
| HH-Games | 184 | 184 | 2 | 1.087 |
| Choice of Games | 179 | 179 | 179 | 100 |
| Laush Studio | 172 | 172 | 2 | 1.163 |
| Sekai Project | 168 | 168 | 4 | 2.381 |
| THQ Nordic | 163 | 163 | 14 | 8.589 |
| Plug In Digital | 162 | 162 | 0 | 0 |
| Square Enix | 152 | 150 | 97 | 64.667 |
| Ubisoft | 149 | 148 | 22 | 14.865 |
| DigiPen Institute of Technology | 145 | 145 | 1 | 0.690 |
| My Way Games | 145 | 145 | 0 | 0 |
| Gamersky Games | 142 | 142 | 0 | 0 |
| Boogygames Studios | 141 | 141 | 141 | 100 |


## 6. Checks (candidate file read back)


**Integrity (expected null count per column: 635)**

| candidate_rows | games_rows | duplicate_app_ids | candidate_columns | columns_whose_null_count_differs_from_expected | games_true_at_a_level_but_false_at_the_next |
|---|---|---|---|---|---|
| 114,003 | 114,003 | 0 | 18 | 0 | 0 |

All checks passed.


## Runtime

2.2 s
