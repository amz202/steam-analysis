
# Step 3b: finalize games (is_self_published and is_success)

Generated 2026-12-12 18:50. interim/games_before_3b.parquet already exists and output/games.parquet is already finalized; the existing copy is used as the base.

Rules applied (all decided by the user): is_self_published = L5 normalization plus L6 (spaces ignored; underscores and hyphens are already removed at L2), variant (b) every publisher is also a developer, plus the own-label exception for whole-word containment pairs (true only if at least 75% of the publisher's games also list that developer, compared at L6); NULL when the game has no developer or no publisher. is_success = owners bracket lower bound >= SUCCESS_MIN_OWNERS (200000) and pct_positive >= 0.80; false when pct_positive is null.


## 1. is_self_published


**Games without a developer or without a publisher get NULL**

| kept_games | no_developer | no_publisher | null_expected | games_evaluated |
|---|---|---|---|---|
| 114,003 | 70 | 565 | 635 | 113,368 |


### 1a. Gain of L6 over L5 (variant b, before the own-label exception)


**L5 against L6**

| matched_at_L5 | matched_at_L6 | gain | new_name_pairs | games_with_a_new_pair |
|---|---|---|---|---|
| 84,941 | 84,988 | 47 | 40 | 51 |

15 random newly matching (developer, publisher) pairs (seed 42):

| developer_name | publisher_name | l6_key | games |
|---|---|---|---|
| Del_Player | DEL PLAYER | delplayer | 4 |
| FishPond | Fish Pond Studio | fishpond | 2 |
| Constant Art | Constant_Art | constantart | 2 |
| jafet egill | jafetegill | jafetegill | 1 |
| FareedBhagwansingh | Fareed Bhagwansingh | fareedbhagwansingh | 1 |
| Clockwork Wolf | ClockWorkWolf | clockworkwolf | 1 |
| Kingdompots | Kingdom Pots | kingdompots | 1 |
| BoneApps | Bone Apps | boneapps | 1 |
| Mega Sloth Studios | MegaSloth | megasloth | 1 |
| WitheredSky | Withered Sky | witheredsky | 1 |
| June Strings | junestrings | junestrings | 1 |
| Team 17 Digital Ltd | Team17 Digital Ltd | team17digital | 1 |
| Oranje 44 | Oranje44 | oranje44 | 1 |
| Piglet_Sandwich | Piglet Sandwich Studios | pigletsandwich | 1 |
| CitizenZ | Citizen Z | citizenz | 1 |


### 1b. Own-label exception: coverage of containment pairs

Population: (publisher, developer) name pairs that appear together in a game, are not equal at L6, and are whole-word containment at L5 (either direction; "ubisoft montreal" contains "ubisoft"). Coverage = games that list the publisher and also list the developer, divided by all games that list the publisher (both at L6 keys, over all 114,015 kept games).

Containment pairs found: 746. Passing the 75% test: 514; failing: 232.


**Histogram of coverage over all containment pairs (10% bins; games_in_pairs counts a game once per pair it contributes to)**

| coverage_bin | pairs | games_in_pairs |
|---|---|---|
| 0% to <10% | 100 | 216 |
| 10% to <20% | 21 | 36 |
| 20% to <30% | 25 | 102 |
| 30% to <40% | 27 | 43 |
| 40% to <50% | 3 | 9 |
| 50% to <60% | 38 | 58 |
| 60% to <70% | 18 | 56 |
| 70% to <80% | 6 | 25 |
| 80% to <90% | 7 | 271 |
| 90% to <100% | 3 | 155 |
| exactly 100% | 498 | 793 |

Every pair with coverage from 50% to 90% inclusive: 69 pairs.

| publisher_example | developer_example | publisher_games | games_with_developer | coverage_pct | passes_75 |
|---|---|---|---|---|---|
| NipoBox Publishing | NipoBox | 9 | 8 | 88.889 | True |
| Polygon Art Publishing | Polygon Art | 8 | 7 | 87.500 | True |
| Laush Studio | Laush Dmitriy Sergeevich | 172 | 149 | 86.628 | True |
| Ghost_RUS Games | Nikita "Ghost_RUS" | 64 | 54 | 84.375 | True |
| Soltanian Games | Ali Soltanian Fard Jahromi | 6 | 5 | 83.333 | True |
| Frontwing USA | Frontwing | 39 | 32 | 82.051 | True |
| Byking Inc. | Byking RooKIES | 20 | 16 | 80 | True |
| Mojo Games | Recoil Mojo | 9 | 7 | 77.778 | True |
| Softwaves Dist. | Softwaves | 8 | 6 | 75 | True |
| Carlos Martins - Blue Crab | Carlos Martins | 4 | 3 | 75 | True |
| Croteam | Croteam VR | 4 | 3 | 75 | True |
| Metthink Universe | Metthink | 4 | 3 | 75 | True |
| Other Ocean Group | Other Ocean Interactive | 4 | 3 | 75 | True |
| Techland Publishing | Techland | 6 | 4 | 66.667 | False |
| Young Horses | Young Horses: Free Range | 6 | 4 | 66.667 | False |
| Anomalybyte Studio | Anomalybyte Studio, Sunset Disco | 3 | 2 | 66.667 | False |
| Ares World Entertainment | Zios, Ares World Entertainment | 3 | 2 | 66.667 | False |
| BigGame Publishing | BigGame Studio | 3 | 2 | 66.667 | False |
| Curse Box Studios | Curse Box Alt | 3 | 2 | 66.667 | False |
| Dragonis Games | Ares Dragonis | 3 | 2 | 66.667 | False |
| MANGA GAMES STUDIO | Marcinho Manga | 3 | 2 | 66.667 | False |
| Netmarble | Netmarble Neo | 3 | 2 | 66.667 | False |
| NEXION X INC. | NEXION | 3 | 2 | 66.667 | False |
| Rashidi Interactive | Danial Rashidi | 3 | 2 | 66.667 | False |
| Solidplasma Studios LLC | Evan (Solidplasma) Peiperl | 3 | 2 | 66.667 | False |
| Studio Klondike | Studio Klondike Australia | 3 | 2 | 66.667 | False |
| TIFON STUDIO | TIFON STUDIO EIROS | 3 | 2 | 66.667 | False |
| Vander | Vander & his Discord server | 3 | 2 | 66.667 | False |
| VANDERMAESEN GAMES | Pierre Vandermaesen | 3 | 2 | 66.667 | False |
| Marvelous Europe | Marvelous Inc. | 26 | 17 | 65.385 | False |
| socah | socah development | 5 | 3 | 60 | False |
| TopHouse Publishing | TopHouse Studio | 11 | 6 | 54.545 | False |
| Eidos Interactive Corp. | Eidos Montreal | 12 | 6 | 50 | False |
| SimBin | SimBin Studios AB | 8 | 4 | 50 | False |
| CHARON | STUDIO CHARON | 6 | 3 | 50 | False |
| Nifty Productions | Nifty Visuals | 6 | 3 | 50 | False |
| Hermes | Hermes Game | 4 | 2 | 50 | False |
| Pixelsplit | Pixelsplit Simulations | 4 | 2 | 50 | False |
| Psychronic Games | Psychronic Game Studios | 4 | 2 | 50 | False |
| Augusta | Augusta Hitech | 2 | 1 | 50 | False |
| BluePlanetGames | BluePlanetGames Sounds | 2 | 1 | 50 | False |
| Certeis Lirre | Certeis Lirre (Be Games Do Crimes) | 2 | 1 | 50 | False |
| CN Entertainment | CN Entertainment Germany | 2 | 1 | 50 | False |
| Cosnow Company | Cosnow | 2 | 1 | 50 | False |
| DeWolfe Studios | Noah DeWolfe | 2 | 1 | 50 | False |
| Dreadlocks Ltd. | Dreadlocks Mobile | 2 | 1 | 50 | False |
| Dreamworld | Dreamworld Community | 2 | 1 | 50 | False |
| Escape Hatch Entertainment, LLC | Escape Hatch Entertainment,LLC | 2 | 1 | 50 | False |
| Expedia | Expedia Labs | 2 | 1 | 50 | False |
| Fahrenwald Games | Connor Fahrenwald | 2 | 1 | 50 | False |
| Fahrenwald Games | Connor William Fahrenwald | 2 | 1 | 50 | False |
| Fantasy Flight Publishing, Inc. | Fantasy Flight Games | 2 | 1 | 50 | False |
| Frosted Brain | Frosted Brain: After Dark | 2 | 1 | 50 | False |
| Gemini Games Studios | Gemini Games Stuidos | 2 | 1 | 50 | False |
| Husky Entertainment LLC | Husky Operations | 2 | 1 | 50 | False |
| Legion Studios | Legion Arcadia | 2 | 1 | 50 | False |
| Lemonhaze Game Studio | Lemonhaze Studio | 2 | 1 | 50 | False |
| Luckshot Games | Luckshot Shorts | 2 | 1 | 50 | False |
| Misterknobb | Misterknobb (MrKnobb) | 2 | 1 | 50 | False |
| MW Games | MW ArtS | 2 | 1 | 50 | False |
| Nekod team | Nekod | 2 | 1 | 50 | False |
| outcast digital media | Outcast digital media developpement departe | 2 | 1 | 50 | False |
| Raphael Chaoui | Raphael | 2 | 1 | 50 | False |
| Saturn VR , NipsApp Gaming Software Pvt Ltd | NipsApp Gaming Studio | 2 | 1 | 50 | False |
| Solus Games, Inc. | Richard Stenson, Solus Games | 2 | 1 | 50 | False |
| WEBZEN | WEBZEN ONNET | 2 | 1 | 50 | False |
| White Clover Inc. | White Clover Worlds | 2 | 1 | 50 | False |
| Worldgame entertainment | Worldgame entertainement | 2 | 1 | 50 | False |
| XAC | XAC MAN | 2 | 1 | 50 | False |


### 1c. Counts


**Games true at each stage**

| stage | true |
|---|---|
| L5, variant b | 84,941 |
| L6, variant b | 84,988 |
| L6, variant b + own-label exception (final) | 86,160 |


**Final is_self_published**

| true | false | null | true_share_of_evaluated_pct | games_true_at_L6_but_false_in_final |
|---|---|---|---|---|
| 86,160 | 27,208 | 635 | 76 | 0 |


### 1d. Games added by the own-label exception

Games added by the exception: 1,172.


**Top 20 publisher / developer pairs by games added**

| publisher_example | developer_example | publisher_games | games_with_developer | coverage_pct | games_added |
|---|---|---|---|---|---|
| Laush Studio | Laush Dmitriy Sergeevich | 172 | 149 | 86.628 | 149 |
| Archor Games | Archor Wright | 100 | 99 | 99 | 93 |
| King Kong Gaming | King Kong | 92 | 92 | 100 | 92 |
| Ghost_RUS Games | Nikita "Ghost_RUS" | 64 | 54 | 84.375 | 54 |
| Idea Factory International | Idea Factory | 40 | 37 | 92.500 | 37 |
| Frontwing USA | Frontwing | 39 | 32 | 82.051 | 28 |
| Lovely Games Hentai Club | Lovely Games | 20 | 19 | 95 | 19 |
| Byking Inc. | Byking RooKIES | 20 | 16 | 80 | 16 |
| OG Games | Schwan OG | 15 | 15 | 100 | 15 |
| eSolutions Nordic AB | eSolutions | 14 | 14 | 100 | 14 |
| Doesn't Matter Games | Daniele Doesn't Matter | 11 | 11 | 100 | 11 |
| NipoBox Publishing | NipoBox | 9 | 8 | 88.889 | 8 |
| Furlough Games PBS | Furlough Games | 7 | 7 | 100 | 7 |
| KamaGames Ltd. | KamaGames Entertainment Group Limited | 7 | 7 | 100 | 7 |
| Mojo Games | Recoil Mojo | 9 | 7 | 77.778 | 7 |
| Polygon Art Publishing | Polygon Art | 8 | 7 | 87.500 | 7 |
| Dovetail Games - TSW | Dovetail Games | 6 | 6 | 100 | 6 |
| Dovetail Games - Trains | Dovetail Games | 6 | 6 | 100 | 6 |
| Kenningsly Production | Kenningsly | 6 | 6 | 100 | 6 |
| PolarityFlow | PolarityFlow, Adrian Zingg | 6 | 6 | 100 | 6 |


**Passing pairs whose publisher has only one game (these pass trivially: 1 of 1)**

| passing_pairs_with_a_one_game_publisher | passing_pairs_total |
|---|---|
| 405 | 514 |


### 1e. Subsidiary pairs stay false


**10 failing containment pairs with the most publisher games (these do not count as self-published)**

| publisher_example | developer_example | publisher_games | games_with_developer | coverage_pct |
|---|---|---|---|---|
| Hede | HEDE Game Engine | 189 | 12 | 6.349 |
| Laush Studio | Laush Dmitriy Segeevich | 172 | 1 | 0.581 |
| THQ Nordic | THQ Nordic Barcelona | 163 | 1 | 0.613 |
| Ubisoft | Ubisoft Montreal | 156 | 33 | 21.154 |
| Ubisoft | Ubisoft Montpellier | 156 | 13 | 8.333 |
| Ubisoft | Ubisoft Shanghai | 156 | 9 | 5.769 |
| Ubisoft | Ubisoft Toronto | 156 | 7 | 4.487 |
| Ubisoft | Ubisoft Kiev | 156 | 6 | 3.846 |
| Ubisoft | Ubisoft Mainz | 156 | 6 | 3.846 |
| Ubisoft | Ubisoft Paris | 156 | 4 | 2.564 |


**All containment pairs whose publisher is Ubisoft**

| publisher_example | developer_example | publisher_games | games_with_developer | coverage_pct | passes_exception |
|---|---|---|---|---|---|
| Ubisoft | Ubisoft Montreal | 156 | 33 | 21.154 | False |
| Ubisoft | Ubisoft Montpellier | 156 | 13 | 8.333 | False |
| Ubisoft | Ubisoft Shanghai | 156 | 9 | 5.769 | False |
| Ubisoft | Ubisoft Toronto | 156 | 7 | 4.487 | False |
| Ubisoft | Ubisoft Kiev | 156 | 6 | 3.846 | False |
| Ubisoft | Ubisoft Mainz | 156 | 6 | 3.846 | False |
| Ubisoft | Ubisoft Paris | 156 | 4 | 2.564 | False |
| Ubisoft | Ubisoft Annecy | 156 | 3 | 1.923 | False |
| Ubisoft | Ubisoft Belgrade | 156 | 3 | 1.923 | False |
| Ubisoft | Ubisoft Blue Byte | 156 | 3 | 1.923 | False |
| Ubisoft | Ubisoft Bordeaux | 156 | 3 | 1.923 | False |
| Ubisoft | Ubisoft Bucharest | 156 | 3 | 1.923 | False |
| Ubisoft | Ubisoft Osaka | 156 | 3 | 1.923 | False |
| Ubisoft | Ubisoft Quebec | 156 | 3 | 1.923 | False |
| Ubisoft | Ubisoft Romania | 156 | 3 | 1.923 | False |
| Ubisoft | Ubisoft San Francisco | 156 | 3 | 1.923 | False |
| Ubisoft | Ubisoft Singapore | 156 | 3 | 1.923 | False |
| Ubisoft | Ubisoft Sofia | 156 | 3 | 1.923 | False |
| Ubisoft | Massive Entertainment – A Ubisoft Studio | 156 | 2 | 1.282 | False |
| Ubisoft | Ubisoft Chengdu | 156 | 2 | 1.282 | False |
| Ubisoft | Ubisoft Düsseldorf | 156 | 2 | 1.282 | False |
| Ubisoft Entertainment | Ubisoft Kyiv | 156 | 2 | 1.282 | False |
| Ubisoft | Ubisoft Pune | 156 | 2 | 1.282 | False |
| Ubisoft | Engine Software, Ubisoft | 156 | 1 | 0.641 | False |
| Ubisoft | RedLynx, in collaboration with  Ubisoft Shanghai, Ubisoft Kiev | 156 | 1 | 0.641 | False |
| Ubisoft | Reflections, a Ubisoft Studio | 156 | 1 | 0.641 | False |
| Ubisoft | Ubisoft Abu Dhabi | 156 | 1 | 0.641 | False |
| Ubisoft | Ubisoft Berlin | 156 | 1 | 0.641 | False |
| Ubisoft | Ubisoft Bucharest & Craiova | 156 | 1 | 0.641 | False |
| Ubisoft | Ubisoft Bulgaria | 156 | 1 | 0.641 | False |
| Ubisoft | Ubisoft Da Nang | 156 | 1 | 0.641 | False |
| Ubisoft | Ubisoft Ivory Tower | 156 | 1 | 0.641 | False |
| Ubisoft | Ubisoft Milan | 156 | 1 | 0.641 | False |
| Ubisoft | Ubisoft Montreal, Massive Entertainment, and Ubisoft Shanghai | 156 | 1 | 0.641 | False |
| Ubisoft | Ubisoft Montreal, Red Storm, Shanghai, Toronto, Kiev | 156 | 1 | 0.641 | False |
| Ubisoft Entertainment | Ubisoft Odesa | 156 | 1 | 0.641 | False |
| Ubisoft | Ubisoft Philippines | 156 | 1 | 0.641 | False |
| Ubisoft | Ubisoft Pune Production | 156 | 1 | 0.641 | False |
| Ubisoft | Ubisoft Quebec, in collaboration with Ubisoft Annecy, Bucharest, Kiev, Montreal, Montpellier, Shanghai, Singapore, Sofia, Toronto studios | 156 | 1 | 0.641 | False |
| Ubisoft | Ubisoft Reflections | 156 | 1 | 0.641 | False |
| Ubisoft | Ubisoft Ukraine | 156 | 1 | 0.641 | False |

Ubisoft check: all containment pairs with Ubisoft as publisher fail the exception.


## 2. is_success


**Success count**

| SUCCESS_MIN_OWNERS | min_pct_positive | is_success_true | games_with_10plus_reviews | share_of_10plus_reviews_pct | share_of_all_games_pct | old_column_true | rows_differing_from_old_column |
|---|---|---|---|---|---|---|---|
| 200,000 | 0.800 | 3,320 | 56,427 | 5.884 | 2.912 | 3,320 | 0 |

The recomputed is_success equals the old column.


## 3. Sanity: self-published against the rest

Games with a NULL is_self_published (635) are left out of every comparison below. The medians table shows three versions side by side: no exclusion, excluding the 50 publishers with the largest total owners_midpoint (tests in-house AAA studios), and excluding the 50 publishers with the most distinct developers (tests publishing houses).


**Overall**

| self_published | not_self_published | null_games | self_published_share_pct |
|---|---|---|---|
| 86,160 | 27,208 | 635 | 76 |


**By release_year**

| release_year | games_evaluated | self_published | share_pct |
|---|---|---|---|
| 2005 | 7 | 4 | 57.143 |
| 2006 | 61 | 27 | 44.262 |
| 2007 | 81 | 21 | 25.926 |
| 2008 | 130 | 33 | 25.385 |
| 2009 | 275 | 115 | 41.818 |
| 2010 | 218 | 84 | 38.532 |
| 2011 | 242 | 114 | 47.107 |
| 2012 | 316 | 169 | 53.481 |
| 2013 | 435 | 236 | 54.253 |
| 2014 | 1,504 | 814 | 54.122 |
| 2015 | 2,454 | 1,630 | 66.422 |
| 2016 | 4,088 | 2,767 | 67.686 |
| 2017 | 5,862 | 4,281 | 73.030 |
| 2018 | 7,354 | 5,594 | 76.067 |
| 2019 | 7,183 | 5,393 | 75.080 |
| 2020 | 8,712 | 6,528 | 74.931 |
| 2021 | 10,340 | 7,878 | 76.190 |
| 2022 | 11,292 | 8,587 | 76.045 |
| 2023 | 13,221 | 10,203 | 77.173 |
| 2024 | 18,007 | 14,373 | 79.819 |
| 2025 | 21,586 | 17,309 | 80.186 |


**Self-published vs Indie tag (tagged games only)**

| has_indie_tag | is_self_published | games |
|---|---|---|
| True | True | 37,552 |
| True | False | 10,654 |
| False | True | 23,935 |
| False | False | 10,601 |


**Agreement**

| tagged_games_evaluated | agree | agreement_pct | indie_tag_not_self_published | self_published_not_indie_tag |
|---|---|---|---|---|
| 82,742 | 48,153 | 58.197 | 10,654 | 23,935 |


**Medians and success rate, self-published vs not, three versions side by side (median_pct_positive is over games that have a value)**

| version | population | self_published | games | median_owners_midpoint | median_total_reviews | median_pct_positive | success_rate_pct |
|---|---|---|---|---|---|---|---|
| no exclusion | all evaluated games | True | 86,160 | 10,000 | 7 | 0.818 | 2.024 |
| no exclusion | all evaluated games | False | 27,208 | 10,000 | 25 | 0.806 | 5.715 |
| no exclusion | games with >= 10 reviews | True | 39,101 | 10,000 | 46 | 0.818 | 4.460 |
| no exclusion | games with >= 10 reviews | False | 16,898 | 35,000 | 129 | 0.806 | 9.202 |
| excluding top 50 by owners (in-house AAA test) | all evaluated games | True | 85,780 | 10,000 | 7 | 0.818 | 1.871 |
| excluding top 50 by owners (in-house AAA test) | all evaluated games | False | 25,583 | 10,000 | 21 | 0.803 | 3.725 |
| excluding top 50 by owners (in-house AAA test) | games with >= 10 reviews | True | 38,748 | 10,000 | 45 | 0.818 | 4.142 |
| excluding top 50 by owners (in-house AAA test) | games with >= 10 reviews | False | 15,390 | 10,000 | 102 | 0.803 | 6.192 |
| excluding top 50 by distinct developers (publishing-house test) | all evaluated games | True | 85,887 | 10,000 | 7 | 0.818 | 1.939 |
| excluding top 50 by distinct developers (publishing-house test) | all evaluated games | False | 22,492 | 10,000 | 18 | 0.807 | 4.677 |
| excluding top 50 by distinct developers (publishing-house test) | games with >= 10 reviews | True | 38,843 | 10,000 | 45 | 0.818 | 4.286 |
| excluding top 50 by distinct developers (publishing-house test) | games with >= 10 reviews | False | 13,139 | 10,000 | 103 | 0.807 | 8.007 |


**Games removed by each exclusion**

| exclusion | games_excluded | self_published | not_self_published | null_games |
|---|---|---|---|---|
| top 50 by owners | 2,008 | 380 | 1,625 | 3 |
| top 50 by distinct developers | 4,994 | 273 | 4,716 | 5 |

Publishers in both top-50 lists: 9.


### Top 50 publishers by owners

Ranking by total owners_midpoint (summed over their games; a game with several publishers counts under each, so sums can double count). Excluding a ranking removes every game that lists any of its publishers.

| rank | publisher | distinct_developers | games | total_owners_midpoint | self_published_pct |
|---|---|---|---|---|---|
| 1 | Valve | 3 | 21 | 795,350,000 | 90.476 |
| 2 | Electronic Arts | 51 | 141 | 357,015,000 | 1.418 |
| 3 | Ubisoft | 73 | 156 | 202,055,000 | 15.484 |
| 4 | KRAFTON, Inc. | 12 | 21 | 158,725,000 | 4.762 |
| 5 | Bethesda Softworks | 22 | 73 | 148,060,000 | 5.479 |
| 6 | CAPCOM Co., Ltd. | 10 | 76 | 146,100,000 | 88.158 |
| 7 | Activision | 36 | 68 | 137,595,000 | 5.882 |
| 8 | SEGA | 42 | 139 | 133,075,000 | 12.230 |
| 9 | 2K | 37 | 81 | 130,395,000 | 0 |
| 10 | BANDAI NAMCO Entertainment | 63 | 124 | 129,690,000 | 15.323 |
| 11 | Rockstar Games | 9 | 18 | 127,375,000 | 50 |
| 12 | Square Enix | 64 | 152 | 110,395,000 | 64.667 |
| 13 | Xbox Game Studios | 55 | 64 | 106,805,000 | 0 |
| 14 | Feral Interactive (Mac) | 21 | 39 | 104,955,000 | 23.077 |
| 15 | Paradox Interactive | 38 | 79 | 92,450,000 | 0 |
| 16 | Warner Bros. Interactive Entertainment | 25 | 44 | 85,225,000 | 0 |
| 17 | Feral Interactive (Linux) | 12 | 25 | 81,955,000 | 32 |
| 18 | CD PROJEKT RED | 4 | 11 | 80,660,000 | 63.636 |
| 19 | Game Science | 1 | 3 | 80,000,000 | 100 |
| 20 | MY.GAMES | 3 | 9 | 78,010,000 | 77.778 |
| 21 | Pocketpair | 1 | 4 | 76,925,000 | 100 |
| 22 | Devolver Digital | 101 | 140 | 76,705,000 | 0 |
| 23 | Facepunch Studios | 1 | 4 | 75,170,000 | 100 |
| 24 | Amazon Game Studios | 4 | 3 | 75,010,000 | 0 |
| 25 | Amazon Games | 1 | 1 | 75,000,000 | 100 |
| 26 | Smartly Dressed Games | 1 | 1 | 75,000,000 | 100 |
| 27 | Grinding Gear Games | 1 | 2 | 70,000,000 | 100 |
| 28 | PlayStation Publishing LLC | 19 | 24 | 68,180,000 | 0 |
| 29 | THQ Nordic | 102 | 163 | 62,755,000 | 8.589 |
| 30 | Aspyr (Mac) | 10 | 12 | 57,600,000 | 16.667 |
| 31 | FromSoftware, Inc. | 2 | 7 | 57,250,000 | 0 |
| 32 | Coffee Stain Publishing | 12 | 16 | 56,125,000 | 0 |
| 33 | Deep Silver | 30 | 37 | 55,215,000 | 0 |
| 34 | Wargaming Group Limited | 1 | 4 | 53,000,000 | 100 |
| 35 | Gaijin Network Ltd | 7 | 7 | 51,500,000 | 0 |
| 36 | Larian Studios | 1 | 8 | 46,950,000 | 87.500 |
| 37 | Snail Games USA | 16 | 18 | 44,475,000 | 16.667 |
| 38 | Focus Entertainment | 37 | 67 | 44,015,000 | 2.985 |
| 39 | Aspyr (Linux) | 6 | 6 | 42,650,000 | 0 |
| 40 | Studio Wildcard | 5 | 3 | 42,000,000 | 33.333 |
| 41 | Bohemia Interactive | 6 | 26 | 39,650,000 | 65.385 |
| 42 | Daybreak Game Company | 5 | 10 | 38,360,000 | 30 |
| 43 | Innersloth | 4 | 4 | 36,725,000 | 75 |
| 44 | Behaviour Interactive Inc. | 5 | 9 | 36,270,000 | 55.556 |
| 45 | Digital Extremes | 2 | 3 | 36,100,000 | 66.667 |
| 46 | Team17 | 55 | 61 | 35,805,000 | 9.836 |
| 47 | tinyBuild | 71 | 98 | 35,260,000 | 7.143 |
| 48 | Re-Logic | 2 | 2 | 35,075,000 | 50 |
| 49 | Bungie | 1 | 1 | 35,000,000 | 100 |
| 50 | ConcernedApe | 1 | 1 | 35,000,000 | 100 |


### Top 50 publishers by devs

Ranking by number of distinct developers (L6 developer names across all games the publisher lists; ties broken by total owners_midpoint). Excluding a ranking removes every game that lists any of its publishers.

| rank | publisher | distinct_developers | games | total_owners_midpoint | self_published_pct |
|---|---|---|---|---|---|
| 1 | Plug In Digital | 126 | 162 | 5,615,000 | 0 |
| 2 | DigiPen Institute of Technology | 117 | 145 | 4,325,000 | 0.690 |
| 3 | PlayWay S.A. | 116 | 223 | 27,310,000 | 0.450 |
| 4 | Strategy First | 116 | 204 | 9,585,000 | 2.451 |
| 5 | indie.io | 114 | 124 | 6,265,000 | 2.419 |
| 6 | Kagura Games | 113 | 194 | 9,935,000 | 0.515 |
| 7 | THQ Nordic | 102 | 163 | 62,755,000 | 8.589 |
| 8 | PLAYISM | 102 | 129 | 16,815,000 | 0 |
| 9 | Devolver Digital | 101 | 140 | 76,705,000 | 0 |
| 10 | Conglomerate 5 | 101 | 197 | 9,930,000 | 1.015 |
| 11 | Gamirror Games | 93 | 96 | 14,200,000 | 0 |
| 12 | Sekai Project | 86 | 168 | 9,370,000 | 2.381 |
| 13 | Gamersky Games | 85 | 142 | 7,590,000 | 0 |
| 14 | Fulqrum Publishing | 79 | 125 | 17,130,000 | 11.200 |
| 15 | WhisperGames | 75 | 74 | 12,350,000 | 0 |
| 16 | Ubisoft | 73 | 156 | 202,055,000 | 15.484 |
| 17 | tinyBuild | 71 | 98 | 35,260,000 | 7.143 |
| 18 | Dear Villagers | 71 | 74 | 7,720,000 | 0 |
| 19 | Hogeschool West-Vlaanderen | 71 | 12 | 10,000 | 0 |
| 20 | Ziggurat | 70 | 126 | 8,635,000 | 0 |
| 21 | Mango Party | 66 | 80 | 825,000 | 0 |
| 22 | Square Enix | 64 | 152 | 110,395,000 | 64.667 |
| 23 | Atari | 64 | 110 | 11,065,000 | 0 |
| 24 | PQube | 64 | 79 | 4,660,000 | 1.266 |
| 25 | BANDAI NAMCO Entertainment | 63 | 124 | 129,690,000 | 15.323 |
| 26 | Daedalic Entertainment | 61 | 93 | 29,850,000 | 24.731 |
| 27 | OTAKU Plan | 61 | 85 | 2,025,000 | 0 |
| 28 | 2P Games | 60 | 60 | 6,990,000 | 1.667 |
| 29 | Neumont College of Computer Science | 60 | 12 | 90,000 | 0 |
| 30 | My Way Games | 59 | 145 | 5,655,000 | 0 |
| 31 | KOMODO | 58 | 108 | 4,930,000 | 0.926 |
| 32 | DreadXP | 58 | 26 | 2,155,000 | 15.385 |
| 33 | Mango Party News | 58 | 68 | 705,000 | 0 |
| 34 | Shiravune | 56 | 103 | 1,910,000 | 1.942 |
| 35 | USC Games | 56 | 43 | 810,000 | 2.326 |
| 36 | Xbox Game Studios | 55 | 64 | 106,805,000 | 0 |
| 37 | Team17 | 55 | 61 | 35,805,000 | 9.836 |
| 38 | MediaCube Games | 55 | 12 | 135,000 | 0 |
| 39 | IndieArk | 54 | 56 | 10,165,000 | 0 |
| 40 | Electronic Arts | 51 | 141 | 357,015,000 | 1.418 |
| 41 | Assemble Entertainment | 51 | 58 | 5,290,000 | 3.448 |
| 42 | Iceberg Interactive | 49 | 61 | 6,210,000 | 1.639 |
| 43 | Untold Tales | 49 | 49 | 3,380,000 | 0 |
| 44 | PsychoFlux Entertainment | 49 | 77 | 1,980,000 | 0 |
| 45 | 505 Games | 48 | 52 | 26,200,000 | 1.923 |
| 46 | Sometimes You | 48 | 48 | 14,880,000 | 12.500 |
| 47 | Microids | 48 | 122 | 13,470,000 | 12.295 |
| 48 | GrabTheGames | 48 | 110 | 10,745,000 | 0.909 |
| 49 | Nightdive Studios | 48 | 107 | 7,095,000 | 13.084 |
| 50 | Playmeow | 48 | 70 | 725,000 | 0 |


## 4. Integrity (read back from the written file)


**Checks (all old columns compared except is_success: 25 columns)**

| rows_before | rows_after | duplicate_app_ids | old_rows_missing_from_new | new_rows_missing_from_old | columns_with_changed_type | is_self_published_nulls | expected_nulls | is_success_rows_differing |
|---|---|---|---|---|---|---|---|---|
| 114,003 | 114,003 | 0 | 0 | 0 | 0 | 635 | 635 | 0 |

All integrity checks passed.


**Final games schema**

| position | column | type |
|---|---|---|
| 1 | app_id | BIGINT |
| 2 | name | VARCHAR |
| 3 | release_date | DATE |
| 4 | release_year | BIGINT |
| 5 | price | DOUBLE |
| 6 | price_band | VARCHAR |
| 7 | owners_midpoint | DOUBLE |
| 8 | positive | BIGINT |
| 9 | negative | BIGINT |
| 10 | total_reviews | BIGINT |
| 11 | pct_positive | DOUBLE |
| 12 | is_invisible | BOOLEAN |
| 13 | median_playtime | DOUBLE |
| 14 | metacritic | BIGINT |
| 15 | developer | VARCHAR |
| 16 | developer_count | BIGINT |
| 17 | publisher | VARCHAR |
| 18 | publisher_count | BIGINT |
| 19 | windows | BOOLEAN |
| 20 | mac | BOOLEAN |
| 21 | linux | BOOLEAN |
| 22 | language_count | BIGINT |
| 23 | is_self_published | BOOLEAN |
| 24 | has_indie_tag | BOOLEAN |
| 25 | is_success | BOOLEAN |
| 26 | owners_boxleiter_low | BIGINT |
| 27 | owners_boxleiter_high | BIGINT |


## Runtime

1.8 s
