
# Step 2: games, game_genre and game_tag

Generated 2026-12-12 17:31. Runtime is given at the end of the report.

Decisions applied: duplicate key is lower-cased, trimmed name plus release date; blank strings in developer, publisher, genre and tag lists count as missing; developer and publisher names that are a placeholder (none, n/a, na, -, unknown, tba, tbd, null; compared lower-cased and trimmed) also count as missing and are removed from the lists before the drop rule and the games columns; median_playtime is in hours (minutes / 60) with 0 treated as missing; has_indie_tag is null for games without tags; language_count is 0 for an empty language list; owners_midpoint is the midpoint of the stated bracket bounds ("0 - 0" = 0); Boxleiter columns are 0 for zero-review games; pct_positive is a fraction (0 to 1).


## A. Filters

Entries read from games.json: 154,221 (top-level entries: 154,221, non-object entries skipped: 0). Release dates that did not parse as "Mon D, YYYY": 0. Owner brackets that did not parse: 0.

No coercion failures while building the cache.


**Filter funnel (in the order applied)**

| step | rows_before | rows_removed | rows_after |
|---|---|---|---|
| 1. No name | 154,221 | 2 | 154,219 |
| 2. No developer and no publisher | 154,219 | 8,395 | 145,824 |
| 3. Release date outside 2005-01-01 to 2025-12-31 | 145,824 | 31,711 | 114,113 |
| 4. Duplicate name + release date (kept: most reviews, tie: lowest app_id) | 114,113 | 110 | 114,003 |

Final games rows: 114,003. Total removed: 40,218.


### A2. Step 2 detail: records with no developer and no publisher


**Counted among rows that passed filter 1 (the last column counts rows that would have been kept had placeholder names not been treated as missing)**

| dropped_records | also_lack_genres | in_0_0_bracket | lack_genres_and_in_0_0 | with_at_least_1_review | dropped_only_because_of_placeholders |
|---|---|---|---|---|---|
| 8,395 | 8,301 | 8,382 | 8,301 | 11 | 13 |


### A3. Step 3 detail: release date outside the scope


**Counted among rows that passed filter 2**

| before_2005 | in_2026 | after_2026 | no_parseable_date |
|---|---|---|---|
| 21 | 31,690 | 0 | 0 |


### A4. Step 4 detail: duplicate name + release date groups


**Duplicate groups (after filters 1 to 3)**

| duplicate_groups | rows_in_groups | rows_removed |
|---|---|---|
| 70 | 180 | 110 |

Groups where the top two rows have the same review count (tie broken by lowest app_id): 7.


**10 largest duplicate groups**

| name | release_date | group_size | kept_app_id | kept_reviews | dropped_app_ids |
|---|---|---|---|---|---|
| Shadow of the Tomb Raider: Definitive Edition | 2018-09-14 | 20 | 750920 | 73,304 | 905320 849178 849160 890032 890030 849167 849177 849200 (+11 more) |
| Train Simulator Classic | 2015-09-17 | 5 | 24010 | 28,187 | 24043 24049 24058 24085 |
| EA SPORTS FC™ 24 | 2023-09-28 | 4 | 2195250 | 109,574 | 2380511 2380512 2380513 |
| EA SPORTS FC™ 25 | 2024-09-26 | 4 | 2669320 | 74,796 | 2898330 2898350 2898360 |
| EA SPORTS FC™ 26 | 2025-09-25 | 4 | 3405690 | 0 | 3484390 3484440 3484530 |
| Jewel Quest Pack | 2009-08-24 | 4 | 37960 | 0 | 37970 37980 37990 |
| Tom Clancy's Rainbow Six® Siege X | 2015-12-01 | 4 | 359550 | 1,398,584 | 488824 488823 488822 |
| BRINK | 2011-05-09 | 3 | 22350 | 7,953 | 22360 22362 |
| Call of Duty®: Black Ops III | 2015-11-05 | 3 | 311210 | 215,026 | 388520 366842 |
| Crazy Machines 1.5 | 2008-12-12 | 3 | 18430 | 3 | 18450 18460 |


### A5. Placeholder developer and publisher names

Names treated as missing (compared lower-cased and trimmed): none, n/a, na, -, unknown, tba, tbd, null. They are removed from the developer and publisher lists in the cache-derived tables before filter 2 and before the games columns are built.


**Placeholder entries by field and value, over all games in games.json**

| field | placeholder | entries | games |
|---|---|---|---|
| developer | none | 7 | 7 |
| developer | null | 2 | 2 |
| developer | unknown | 2 | 2 |
| developer | - | 1 | 1 |
| developer | n/a | 1 | 1 |
| developer | na | 1 | 1 |
| developer | tbd | 1 | 1 |
| publisher | none | 52 | 52 |
| publisher | n/a | 38 | 38 |
| publisher | - | 10 | 10 |
| publisher | na | 5 | 5 |
| publisher | tbd | 5 | 5 |
| publisher | null | 2 | 2 |
| publisher | tba | 2 | 2 |
| publisher | unknown | 1 | 1 |


**Placeholder entries in total, and the games affected (developer_list_now_empty: the only listed developer name was a placeholder)**

| population | placeholder_entries | games_with_a_placeholder | developer_list_now_empty | publisher_list_now_empty |
|---|---|---|---|---|
| all games in games.json | 130 | 117 | 14 | 115 |
| final games table | 93 | 92 | 0 | 92 |


## B. is_success cutoff (PENDING USER APPROVAL)

Rule from CLAUDE.md: top 10% by owners_midpoint AND pct_positive >= 80%. Owners are brackets, so the 10% line lands on a bracket boundary. "At or above" below means every game whose bracket is the stated one or higher. Population A = all kept games, population B = kept games with at least 10 reviews. Games with fewer than 10 reviews have no pct_positive and are never successes.

Population sizes: A = 114,003, B = 56,427.


**Owner brackets with the share of games at or above each bracket**

| bracket | games_A | pct_at_or_above_A | games_B | pct_at_or_above_B |
|---|---|---|---|---|
| 0 - 0 | 12,167 | 100 | 0 | 100 |
| 0 - 20000 | 76,321 | 89.327 | 34,020 | 100 |
| 20000 - 50000 | 11,423 | 22.381 | 9,205 | 39.710 |
| 50000 - 100000 | 5,336 | 12.361 | 4,714 | 23.397 |
| 100000 - 200000 | 3,446 | 7.680 | 3,260 | 15.042 |
| 200000 - 500000 | 2,830 | 4.658 | 2,760 | 9.265 |
| 500000 - 1000000 | 1,151 | 2.175 | 1,142 | 4.374 |
| 1000000 - 2000000 | 713 | 1.166 | 711 | 2.350 |
| 2000000 - 5000000 | 408 | 0.540 | 407 | 1.090 |
| 5000000 - 10000000 | 120 | 0.182 | 120 | 0.369 |
| 10000000 - 20000000 | 45 | 0.077 | 45 | 0.156 |
| 20000000 - 50000000 | 29 | 0.038 | 29 | 0.076 |
| 50000000 - 100000000 | 10 | 0.012 | 10 | 0.025 |
| 100000000 - 200000000 | 3 | 0.004 | 3 | 0.007 |
| 200000000 - 500000000 | 1 | 0.001 | 1 | 0.002 |


**Candidate cutoffs and the number of is_success games each would give (pct_positive >= 80% applied)**

| candidate | cutoff_bracket | pct_at_or_above_A | pct_at_or_above_B | is_success_games |
|---|---|---|---|---|
| A: all kept games, 90th percentile bracket | 50000 - 100000 | 12.361 | 23.397 | 7,364 |
| A: next bracket up | 100000 - 200000 | 7.680 | 15.042 | 5,012 |
| B: games with >= 10 reviews, 90th percentile bracket | 100000 - 200000 | 7.680 | 15.042 | 5,012 |
| B: next bracket up | 200000 - 500000 | 4.658 | 9.265 | 3,320 |
| PROPOSAL (B, at-or-above share closest to 10%) | 200000 - 500000 | 4.658 | 9.265 | 3,320 |

**Proposal, PENDING USER APPROVAL:** population B, cutoff bracket "200000 - 500000" (midpoint 350,000) and above, because its share at or above (9.265% of B) is closest to 10%. games.is_success is currently computed with this cutoff: 3,320 games (2.912% of all kept games). To change it, say which population and cutoff bracket to use; only that one expression changes.


## C. Column notes


**median_playtime (hours = minutes / 60, 0 becomes null)**

| zero_minutes_now_null | null_in_source | with_playtime |
|---|---|---|
| 88,649 | 0 | 25,354 |


**metacritic (0 becomes null)**

| zero_now_null | with_metacritic |
|---|---|
| 109,817 | 4,186 |


**Developer or publisher names that themselves contain " | " (would make the joined string ambiguous)**

| developer_names_with_delimiter | publisher_names_with_delimiter |
|---|---|
| 9 | 8 |


**Developer and publisher counts**

| games_with_several_developers | games_with_several_publishers | no_developer | no_publisher |
|---|---|---|---|
| 7,756 | 4,373 | 70 | 565 |


**price_band**

| price_band | games |
|---|---|
| Free | 17,958 |
| <$5 | 63,998 |
| $5-10 | 19,589 |
| $10-20 | 9,815 |
| $20-40 | 1,866 |
| $40+ | 777 |


**Review visibility**

| invisible_games | zero_review_games | with_pct_positive |
|---|---|---|
| 57,576 | 31,182 | 56,427 |


## D. has_indie_tag against the Indie genre

has_indie_tag is null for games without tags (unknown), so agreement is measured only over tagged games.


**Tagged games: Indie tag vs Indie genre**

| has_indie_tag | indie_genre | games |
|---|---|---|
| True | True | 46,081 |
| True | False | 2,451 |
| False | True | 13,580 |
| False | False | 21,142 |


**Agreement**

| population | games | agree | tag_only | genre_only | agreement_pct |
|---|---|---|---|---|---|
| tagged games | 83,254 | 67,223 | 2,451 | 13,580 | 80.744 |
| tagged games with at least one genre | 83,142 | 67,146 | 2,416 | 13,580 | 80.761 |

Games with no tags (has_indie_tag null): 30,749.


## E. Bridge tables


**game_genre**

| rows | distinct_genres | games_with_a_genre | games_without_genre | duplicate_pairs_removed |
|---|---|---|---|---|
| 328,415 | 33 | 113,869 | 134 | 0 |


**Games per genre**

| genre | games |
|---|---|
| Indie | 80,457 |
| Casual | 50,099 |
| Action | 46,066 |
| Adventure | 45,037 |
| Simulation | 24,033 |
| Strategy | 22,323 |
| RPG | 20,948 |
| Free To Play | 12,170 |
| Early Access | 10,981 |
| Sports | 4,859 |
| Racing | 4,064 |
| Massively Multiplayer | 2,513 |
| Utilities | 1,076 |
| Design & Illustration | 580 |
| Animation & Modeling | 476 |
| Education | 461 |
| Violent | 409 |
| Video Production | 337 |
| Game Development | 320 |
| Gore | 254 |
| Audio Production | 224 |
| Software Training | 218 |
| Photo Editing | 180 |
| Web Publishing | 112 |
| Nudity | 94 |
| Sexual Content | 87 |
| Accounting | 30 |
| Movie | 2 |
| 360 Video | 1 |
| Documentary | 1 |
| Episodic | 1 |
| Short | 1 |
| Tutorial | 1 |


**game_tag**

| rows | distinct_tags | games_with_a_tag | pct_of_kept_games_with_a_tag | avg_tags_per_tagged_game | rows_with_null_votes |
|---|---|---|---|---|---|
| 1,178,643 | 469 | 83,254 | 73.028 | 14.157 | 0 |


**Top 30 tags by game count**

| tag | games | total_votes |
|---|---|---|
| Singleplayer | 50,288 | 4,433,319 |
| Indie | 48,532 | 3,258,151 |
| Action | 36,746 | 5,036,843 |
| Casual | 36,550 | 3,898,646 |
| Adventure | 35,144 | 4,553,200 |
| 2D | 26,802 | 3,034,139 |
| 3D | 17,999 | 2,485,582 |
| Simulation | 17,869 | 2,522,897 |
| Strategy | 17,819 | 2,662,240 |
| Puzzle | 16,349 | 1,972,054 |
| Atmospheric | 16,234 | 2,207,203 |
| RPG | 15,736 | 2,644,004 |
| Colorful | 14,276 | 1,879,917 |
| Pixel Graphics | 13,878 | 1,740,918 |
| Story Rich | 13,325 | 1,941,206 |
| Exploration | 13,224 | 2,379,966 |
| Cute | 12,682 | 1,667,414 |
| First-Person | 12,267 | 1,884,977 |
| Fantasy | 11,506 | 1,426,302 |
| Arcade | 11,493 | 1,463,152 |
| Early Access | 10,194 | 1,330,667 |
| Multiplayer | 10,103 | 1,845,770 |
| Funny | 9,856 | 1,327,272 |
| Horror | 9,672 | 1,455,180 |
| Action-Adventure | 9,600 | 1,697,769 |
| Retro | 9,261 | 867,500 |
| Shooter | 9,167 | 1,726,137 |
| Relaxing | 9,121 | 1,104,344 |
| Family Friendly | 8,911 | 996,439 |
| Platformer | 8,798 | 1,090,249 |


## F. Checks (read back from the written Parquet files)


**Row counts**

| table_name | rows |
|---|---|
| games | 114,003 |
| game_genre | 328,415 |
| game_tag | 1,178,643 |


**Integrity (all should be 0)**

| duplicate_game_app_ids | genre_app_ids_missing_in_games | tag_app_ids_missing_in_games | duplicate_genre_pairs | duplicate_tag_pairs |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 |

Bridge confirmation: every app_id in game_genre and game_tag exists in games.


**Null rate per games column**

| column_name | null_rows | null_pct |
|---|---|---|
| app_id | 0 | 0 |
| name | 0 | 0 |
| release_date | 0 | 0 |
| release_year | 0 | 0 |
| price | 0 | 0 |
| price_band | 0 | 0 |
| owners_midpoint | 0 | 0 |
| positive | 0 | 0 |
| negative | 0 | 0 |
| total_reviews | 0 | 0 |
| pct_positive | 57,576 | 50.504 |
| is_invisible | 0 | 0 |
| median_playtime | 88,649 | 77.760 |
| metacritic | 109,817 | 96.328 |
| developer | 70 | 0.061 |
| developer_count | 0 | 0 |
| publisher | 565 | 0.496 |
| publisher_count | 0 | 0 |
| windows | 0 | 0 |
| mac | 0 | 0 |
| linux | 0 | 0 |
| language_count | 0 | 0 |
| has_indie_tag | 30,749 | 26.972 |
| is_success | 0 | 0 |
| owners_boxleiter_low | 0 | 0 |
| owners_boxleiter_high | 0 | 0 |


**Games per release_year**

| release_year | games |
|---|---|
| 2005 | 7 |
| 2006 | 63 |
| 2007 | 85 |
| 2008 | 153 |
| 2009 | 308 |
| 2010 | 242 |
| 2011 | 252 |
| 2012 | 319 |
| 2013 | 458 |
| 2014 | 1,516 |
| 2015 | 2,497 |
| 2016 | 4,135 |
| 2017 | 5,915 |
| 2018 | 7,424 |
| 2019 | 7,235 |
| 2020 | 8,741 |
| 2021 | 10,376 |
| 2022 | 11,346 |
| 2023 | 13,272 |
| 2024 | 18,041 |
| 2025 | 21,618 |

Release year range in games: 2005 to 2025.


**Sample of 5 games rows (chosen by hash of app_id)**

| field | row 1 | row 2 | row 3 | row 4 | row 5 |
|---|---|---|---|---|---|
| app_id | 3339200 | 3661930 | 3713850 | 1048530 | 99100 |
| name | Kinky Cats 🔞 | Vaccine Case | Somnum | Rise of Humanity | Dungeons and Dragons: Daggerdale |
| release_date | 2025-07-25 | 2025-05-13 | 2025-05-27 | 2021-10-21 | 2011-06-24 |
| release_year | 2025 | 2025 | 2025 | 2021 | 2011 |
| price | 0.0 | 6.99 | 7.99 | 19.99 | 14.99 |
| price_band | Free | $5-10 | $5-10 | $10-20 | $10-20 |
| owners_midpoint | 0.0 | 10000.0 | 10000.0 | 10000.0 | 75000.0 |
| positive | 0 | 1 | 0 | 17 | 148 |
| negative | 0 | 0 | 0 | 10 | 342 |
| total_reviews | 0 | 1 | 0 | 27 | 490 |
| pct_positive | n/a | n/a | n/a | 0.6296 | 0.302 |
| is_invisible | True | True | True | False | False |
| median_playtime | n/a | n/a | n/a | n/a | 10.5167 |
| metacritic | n/a | n/a | n/a | n/a | 49 |
| developer | Bulka Games | Wataru Nakano | CryDream | Cybernetic Walrus | Bedlam Games |
| developer_count | 1 | 1 | 1 | 1 | 1 |
| publisher | Flushee 💘 | Wataru Nakano | CryDream | Cybernetic Walrus | Atari |
| publisher_count | 1 | 1 | 1 | 1 | 1 |
| windows | True | True | True | True | True |
| mac | False | True | False | False | False |
| linux | False | False | False | False | False |
| language_count | 17 | 1 | 1 | 14 | 5 |
| has_indie_tag | n/a | True | n/a | False | False |
| is_success | False | False | False | False | False |
| owners_boxleiter_low | 0 | 30 | 0 | 810 | 14700 |
| owners_boxleiter_high | 0 | 50 | 0 | 1350 | 24500 |


## Runtime

8.8 s
