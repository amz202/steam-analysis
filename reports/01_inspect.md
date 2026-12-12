
# Step 1: Raw data inspection

Generated 2026-12-12 16:32. Inspection only, nothing transformed. Runtime is given at the end of the report.


## A. FronkonGames games.json


### A1. Structure

- Top-level type: JSON object. Entries read with ijson.kvitems (streaming, constant memory): 154,221.

- Entries whose value is not an object: 0. Keys that are not all digits: 0.

- File size: 1.07 GB. Slim cache rows: 154,221.


**Every field of one record, with type consistency across all records**

| field | type (first record) | example (first record) | type counts (all records) | missing key | empty/null value |
|---|---|---|---|---|---|
| name | str | 'Black Dragon Mage Playtest' | str:154,221 | 0 | 2 |
| release_date | str | 'Aug 1, 2023' | str:154,221 | 0 | 0 |
| required_age | int | 0 | int:154,221 | 0 | 0 |
| price | float | 0.0 | float:154,221 | 0 | 0 |
| initial_price | float | 0.0 | float:10,466 | 143,755 | 0 |
| discount_percent | int | 0 | int:10,466 | 143,755 | 0 |
| dlc_count | int | 0 | int:154,221 | 0 | 0 |
| detailed_description | str | '' | str:154,221 | 0 | 8,518 |
| about_the_game | str | '' | str:154,221 | 0 | 8,552 |
| short_description | str | '' | str:154,221 | 0 | 8,335 |
| reviews | str | '' | str:154,221 | 0 | 141,387 |
| header_image | str | 'https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/25 | str:154,221 | 0 | 85 |
| website | str | '' | str:154,221 | 0 | 95,597 |
| support_url | str | '' | str:154,221 | 0 | 88,701 |
| support_email | str | '' | str:154,221 | 0 | 25,670 |
| windows | bool | True | bool:154,221 | 0 | 0 |
| mac | bool | False | bool:154,221 | 0 | 0 |
| linux | bool | False | bool:154,221 | 0 | 0 |
| metacritic_score | int | 0 | int:154,221 | 0 | 0 |
| metacritic_url | str | '' | str:154,221 | 0 | 149,930 |
| achievements | int | 0 | int:154,221 | 0 | 0 |
| recommendations | int | 0 | int:154,221 | 0 | 0 |
| notes | str | '' | str:154,221 | 0 | 124,809 |
| content_descriptors | list | [] | list:10,466 | 143,755 | 8,305 |
| supported_languages | list | [] | list:154,221 | 0 | 8,403 |
| full_audio_languages | list | [] | list:154,221 | 0 | 93,021 |
| packages | list | [] | list:154,221 | 0 | 29,433 |
| developers | list | [] | list:154,221 | 0 | 8,457 |
| publishers | list | [] | list:154,221 | 0 | 8,857 |
| categories | list | [] | list:154,221 | 0 | 8,977 |
| genres | list | [] | list:154,221 | 0 | 8,438 |
| screenshots | list | ['https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2 | list:154,221 | 0 | 6,039 |
| movies | list | [] | list:154,221 | 0 | 144,670 |
| user_score | int | 0 | int:154,221 | 0 | 0 |
| score_rank | str | '' | str:151,461, int:2,760 | 0 | 151,461 |
| positive | int | 0 | int:154,221 | 0 | 0 |
| negative | int | 0 | int:154,221 | 0 | 0 |
| estimated_owners | str | '0 - 0' | str:154,221 | 0 | 0 |
| average_playtime_forever | int | 0 | int:154,221 | 0 | 0 |
| average_playtime_2weeks | int | 0 | int:154,221 | 0 | 0 |
| median_playtime_forever | int | 0 | int:154,221 | 0 | 0 |
| median_playtime_2weeks | int | 0 | int:154,221 | 0 | 0 |
| discount | int | 0 | str:105,267, int:45,879, NoneType:3,075 | 0 | 3,075 |
| peak_ccu | int | 0 | int:154,221 | 0 | 0 |
| tags | list | [] | dict:83,677, list:70,544 | 0 | 70,544 |
| last_updated | str | '2026-12-06T10:28:44Z' | str:10,466 | 143,755 | 0 |
| last_checked | str | '2026-12-06T10:28:44Z' | str:10,503 | 143,718 | 0 |
| uses_ai | bool | False | bool:153,869 | 352 | 0 |
| ai_disclosure | str | '' | str:153,869 | 352 | 132,403 |

No coercion failures while slimming (all kept fields had the expected type).


### A2. Totals, missing name, release date formats, drop rule

- Total games (entries): **154,221**

- Missing name (null, empty or whitespace): **2**


**Release date, parse outcome (full = day known; month_year / year_only = partial; unparseable = text I cannot read)**

| date_kind | n | pct |
|---|---|---|
| full | 154,221 | 100 |


**Raw release_date formats found (regex classification) and parse outcome**

| raw_format | parse_outcome | n | examples |
|---|---|---|---|
| Mon D, YYYY | full | 154,221 | ['Mar 31, 2026' 'Feb 4, 2026' 'Oct 30, 2023'] |


**Most common unparseable raw values**

_(no rows)_


**Most common month-year / year-only raw values**

_(no rows)_


**Drop rule building blocks (no name OR no release date)**

| no_name | date_empty | date_unparseable | date_partial_only | no_name_and_no_date |
|---|---|---|---|---|
| 2 | 0 | 0 | 0 | 0 |


**Rows the drop rule would remove under two readings of 'parseable' (not decided)**

| variant | rows_dropped | rows_kept |
|---|---|---|
| A: drop if no name OR no full date (month-year and year-only also dropped) | 2 | 154,219 |
| B: drop if no name OR date empty/unparseable (month-year and year-only kept) | 2 | 154,219 |


### A3. Release year distribution


**Games per release year (all years present)**

| year | full_date | month_year | year_only | total |
|---|---|---|---|---|
| 1,997 | 2 | 0 | 0 | 2 |
| 1,998 | 1 | 0 | 0 | 1 |
| 1,999 | 2 | 0 | 0 | 2 |
| 2,000 | 2 | 0 | 0 | 2 |
| 2,001 | 4 | 0 | 0 | 4 |
| 2,002 | 1 | 0 | 0 | 1 |
| 2,003 | 3 | 0 | 0 | 3 |
| 2,004 | 6 | 0 | 0 | 6 |
| 2,005 | 7 | 0 | 0 | 7 |
| 2,006 | 69 | 0 | 0 | 69 |
| 2,007 | 90 | 0 | 0 | 90 |
| 2,008 | 158 | 0 | 0 | 158 |
| 2,009 | 321 | 0 | 0 | 321 |
| 2,010 | 255 | 0 | 0 | 255 |
| 2,011 | 260 | 0 | 0 | 260 |
| 2,012 | 322 | 0 | 0 | 322 |
| 2,013 | 468 | 0 | 0 | 468 |
| 2,014 | 1,524 | 0 | 0 | 1,524 |
| 2,015 | 2,518 | 0 | 0 | 2,518 |
| 2,016 | 4,143 | 0 | 0 | 4,143 |
| 2,017 | 5,927 | 0 | 0 | 5,927 |
| 2,018 | 7,460 | 0 | 0 | 7,460 |
| 2,019 | 7,243 | 0 | 0 | 7,243 |
| 2,020 | 8,810 | 0 | 0 | 8,810 |
| 2,021 | 11,068 | 0 | 0 | 11,068 |
| 2,022 | 12,286 | 0 | 0 | 12,286 |
| 2,023 | 14,593 | 0 | 0 | 14,593 |
| 2,024 | 20,032 | 0 | 0 | 20,032 |
| 2,025 | 24,899 | 0 | 0 | 24,899 |
| 2,026 | 31,747 | 0 | 0 | 31,747 |


**Range summary (2026 and later are counted only, no filtering)**

| before_2005 | in_2005_2025 | after_2025 | in_2026 | no_year |
|---|---|---|---|---|
| 21 | 122,453 | 31,747 | 31,747 | 0 |


**Releases per month, 2024 and 2025 (to judge whether 2025 is complete)**

| month | full_date | month_year_only | total |
|---|---|---|---|
| 2024-01 | 1,299 | 0 | 1,299 |
| 2024-02 | 1,549 | 0 | 1,549 |
| 2024-03 | 1,507 | 0 | 1,507 |
| 2024-04 | 1,497 | 0 | 1,497 |
| 2024-05 | 1,730 | 0 | 1,730 |
| 2024-06 | 1,538 | 0 | 1,538 |
| 2024-07 | 1,703 | 0 | 1,703 |
| 2024-08 | 1,766 | 0 | 1,766 |
| 2024-09 | 1,635 | 0 | 1,635 |
| 2024-10 | 2,010 | 0 | 2,010 |
| 2024-11 | 1,978 | 0 | 1,978 |
| 2024-12 | 1,820 | 0 | 1,820 |
| 2025-01 | 1,677 | 0 | 1,677 |
| 2025-02 | 1,624 | 0 | 1,624 |
| 2025-03 | 2,085 | 0 | 2,085 |
| 2025-04 | 2,092 | 0 | 2,092 |
| 2025-05 | 2,036 | 0 | 2,036 |
| 2025-06 | 1,992 | 0 | 1,992 |
| 2025-07 | 2,257 | 0 | 2,257 |
| 2025-08 | 2,178 | 0 | 2,178 |
| 2025-09 | 2,097 | 0 | 2,097 |
| 2025-10 | 2,554 | 0 | 2,554 |
| 2025-11 | 2,400 | 0 | 2,400 |
| 2025-12 | 1,907 | 0 | 1,907 |


### A4. Null / empty rate per needed field


**Null / empty / zero counts (zero is not necessarily missing; shown for judgement). n_languages = length of supported_languages**

| field | nulls | empty_string_or_list | zero_or_false | total | missing_pct (null + empty) |
|---|---|---|---|---|---|
| name | 0 | 2 | <NA> | 154,221 | 0 |
| release_date | 0 | 0 | <NA> | 154,221 | 0 |
| price | 0 | <NA> | 29833 | 154,221 | 0 |
| estimated_owners | 0 | 0 | <NA> | 154,221 | 0 |
| positive | 0 | <NA> | 73647 | 154,221 | 0 |
| negative | 0 | <NA> | 86731 | 154,221 | 0 |
| median_playtime_forever | 0 | <NA> | 128607 | 154,221 | 0 |
| metacritic_score | 0 | <NA> | 149930 | 154,221 | 0 |
| developers | 0 | 8457 | <NA> | 154,221 | 5.480 |
| publishers | 0 | 8857 | <NA> | 154,221 | 5.740 |
| genres | 0 | 8438 | <NA> | 154,221 | 5.470 |
| tags | 0 | 70544 | <NA> | 154,221 | 45.740 |
| windows | 0 | <NA> | 67 | 154,221 | 0 |
| mac | 0 | <NA> | 127938 | 154,221 | 0 |
| linux | 0 | <NA> | 134172 | 154,221 | 0 |
| n_languages | 0 | <NA> | 8403 | 154,221 | 0 |


### A5. Owner brackets


**Bracket values and counts**

| bracket | n | pct | lower_bound |
|---|---|---|---|
| 0 - 20000 | 82,741 | 53.650 | 0 |
| 0 - 0 | 45,879 | 29.750 | 0 |
| 20000 - 50000 | 11,437 | 7.420 | 20,000 |
| 50000 - 100000 | 5,354 | 3.470 | 50,000 |
| 100000 - 200000 | 3,457 | 2.240 | 100,000 |
| 200000 - 500000 | 2,838 | 1.840 | 200,000 |
| 500000 - 1000000 | 1,155 | 0.750 | 500,000 |
| 1000000 - 2000000 | 727 | 0.470 | 1,000,000 |
| 2000000 - 5000000 | 415 | 0.270 | 2,000,000 |
| 5000000 - 10000000 | 124 | 0.080 | 5,000,000 |
| 10000000 - 20000000 | 51 | 0.030 | 10,000,000 |
| 20000000 - 50000000 | 29 | 0.020 | 20,000,000 |
| 50000000 - 100000000 | 10 | 0.010 | 50,000,000 |
| 100000000 - 200000000 | 3 | 0 | 100,000,000 |
| 200000000 - 500000000 | 1 | 0 | 200,000,000 |

- Brackets not matching 'A - B' with numeric A: **0**


**Games in the "0 - 0" bracket, cross-tabbed with review count**

| in_0_0_bracket | pct_of_all | with_0_reviews | with_1_to_9_reviews | with_10_plus_reviews |
|---|---|---|---|---|
| 45,879 | 29.750 | 45,879 | 0 | 0 |


### A6. Genres and tags


**All distinct genres, games per genre**

| genre | games |
|---|---|
| Indie | 103,666 |
| Casual | 65,861 |
| Action | 56,396 |
| Adventure | 54,713 |
| Simulation | 32,948 |
| Strategy | 30,225 |
| RPG | 26,323 |
| Free To Play | 15,682 |
| Early Access | 15,648 |
| Sports | 5,963 |
| Racing | 4,856 |
| Massively Multiplayer | 3,129 |
| Utilities | 1,135 |
| Design & Illustration | 600 |
| Animation & Modeling | 499 |
| Education | 470 |
| Violent | 413 |
| Video Production | 347 |
| Game Development | 331 |
| Gore | 257 |
| Audio Production | 234 |
| Software Training | 227 |
| Photo Editing | 189 |
| Web Publishing | 114 |
| Nudity | 94 |
| Sexual Content | 88 |
| Accounting | 32 |
| Movie | 2 |
| Tutorial | 1 |
| Short | 1 |
| Episodic | 1 |
| 360 Video | 1 |
| Documentary | 1 |

- Games with no genre: **8,438**

- Distinct tags: **476**. Tags field type counts: dict:83,677, list:70,544 (a dict would mean vote counts are available; a list means they are not).

- Games with no tags: **70,544**


**Top 30 tags by game count**

| tag | games |
|---|---|
| Singleplayer | 50,607 |
| Indie | 48,725 |
| Action | 36,918 |
| Casual | 36,723 |
| Adventure | 35,302 |
| 2D | 26,938 |
| 3D | 18,108 |
| Simulation | 17,993 |
| Strategy | 17,949 |
| Puzzle | 16,417 |
| Atmospheric | 16,373 |
| RPG | 15,807 |
| Colorful | 14,356 |
| Pixel Graphics | 13,951 |
| Story Rich | 13,421 |
| Exploration | 13,323 |
| Cute | 12,738 |
| First-Person | 12,373 |
| Fantasy | 11,572 |
| Arcade | 11,538 |
| Early Access | 10,272 |
| Multiplayer | 10,211 |
| Funny | 9,912 |
| Horror | 9,711 |
| Action-Adventure | 9,651 |
| Retro | 9,300 |
| Shooter | 9,245 |
| Relaxing | 9,200 |
| Family Friendly | 8,941 |
| Platformer | 8,822 |


### A7. Price


**Price summary (USD per CLAUDE.md; the file has no currency field)**

| games | null_price | free | negative | min_price | min_paid | max_price | median_paid |
|---|---|---|---|---|---|---|---|
| 154,221 | 0 | 29,833 | 0 | 0 | 0.490 | 999.990 | 3.990 |


**10 highest prices**

| app_id | name | price | initial_price |
|---|---|---|---|
| 4693030 | Congratulations On Your Purchase | 999.990 | NULL |
| 1782200 | You Are Rich: Art you can buy the author's right to | 999.990 | 999.990 |
| 2504210 | The Leverage Game Business Edition | 999.980 | NULL |
| 2499620 | The Leverage Game | 999.980 | NULL |
| 1200520 | Ascent Free-Roaming VR Experience | 999 | NULL |
| 3013840 | True Love | 500 | NULL |
| 1105450 | Aartform Curvy 3D 4.0 | 299.990 | NULL |
| 253670 | Aartform Curvy 3D 3.0 | 299.900 | NULL |
| 502570 | Houdini Indie | 269.990 | NULL |
| 2898840 | A Diamond Display | 199.990 | NULL |


**15 most common non-zero prices**

| price | n |
|---|---|
| 4.990 | 9,794 |
| 0.990 | 9,511 |
| 2.990 | 7,820 |
| 1.990 | 7,339 |
| 3.990 | 6,136 |
| 9.990 | 5,804 |
| 5.990 | 3,919 |
| 0.490 | 3,451 |
| 7.990 | 3,214 |
| 6.990 | 2,761 |
| 14.990 | 2,675 |
| 8.990 | 2,366 |
| 2.490 | 2,184 |
| 1.490 | 2,098 |
| 4.490 | 1,943 |


**Heuristic checks for non-USD or odd values (descriptive thresholds only)**

| price_above_initial | price_below_initial_discounted | more_than_2_decimals | price_100_plus | price_1000_plus |
|---|---|---|---|---|
| 0 | 1,120 | 0 | 348 | 0 |


### A8. Reviews (positive + negative)


**Games by review count bucket**

| bucket | games | pct |
|---|---|---|
| 0 | 71,004 | 46.040 |
| 1-9 | 26,573 | 17.230 |
| >=10 | 56,644 | 36.730 |

- Games with null positive or negative: **0**; negative values: **0**


### A9. Developer / publisher storage and equality (measured only, no rule chosen)

- Field type counts. developers: list:154,221. publishers: list:154,221.


**Games by number of developers x number of publishers**

| developers | publishers | games |
|---|---|---|
| 0 | 0 | 8,381 |
| 0 | 1 | 73 |
| 0 | 2+ | 3 |
| 1 | 0 | 445 |
| 1 | 1 | 132,343 |
| 1 | 2+ | 3,791 |
| 2+ | 0 | 31 |
| 2+ | 1 | 7,442 |
| 2+ | 2+ | 1,712 |


**Games with multiple developers or publishers**

| multi_developer_games | multi_publisher_games | either_multi |
|---|---|---|
| 9,185 | 5,506 | 12,979 |


**Single developer and single publisher: dev == publisher**

| single_dev_and_single_pub | exact_equal | equal_after_lower_trim | gained_by_normalization |
|---|---|---|---|
| 132,343 | 105,012 | 105,179 | 167 |


**Multi-valued games (either side has 2+ names): how often the sets match**

| multi_valued_with_both_nonempty | same_set_after_lower_trim | at_least_one_name_in_common | collapse_to_equal_single |
|---|---|---|---|
| 12,945 | 1,039 | 7,802 | 117 |


**A few multi-valued examples (hash-ordered sample)**

| app_id | name | developers | publishers |
|---|---|---|---|
| 3111930 | Fallen Priestess: My Sister's Demonic Bloodline | ['BBQ大好き'] | ['Saikey Studios' 'BBQ大好き'] |
| 1029110 | Trash Time | ['Dalibor Bartoš'] | ['Dalibor Bartoš' 'TEDI Games'] |
| 1788500 | Princess Defender Episode 1 | ['Bruno Queiroz' 'Gabriel Jesus' 'Matheus Milani'] | ['Boss Studio'] |
| 1519650 | Haunted Nightmares | ['Frank Gallinsky' 'Yuri Bechthold'] | ['f.y.g.b. Studios'] |
| 1781710 | Hentai Detective | ['KuKo' 'Mustella Games'] | ['KuKo'] |
| 1636700 | Wirewalk()↳ | ['debugChicken' 'daniserranu'] | ['debugChicken'] |
| 1361840 | Tunnel of Doom | ['Antti Vaihia'] | ['Digerati' 'Doyoyo Games'] |
| 4531090 | Hexa Vanguard | ['Hexa Devs'] | ['Hexa Marketing' 'Rusalka Unreal Labs'] |


### A10. Duplicates


**Duplicate app_ids in games.json (duplicate JSON keys are kept by the streaming read)**

| app_ids_appearing_more_than_once | rows_involved | extra_rows |
|---|---|---|
| 0 | 0 | 0 |


**Duplicate (name, release_date) pairs, name compared lower-cased and trimmed, only rows with a name and a date**

| name_date_groups_with_dups | rows_involved | extra_rows |
|---|---|---|
| 71 | 182 | 111 |


**Largest duplicate (name, date) groups**

| name | release_date | n | app_ids |
|---|---|---|---|
| shadow of the tomb raider: definitive edition | Sep 14, 2018 | 20 | ['849178' '849165' '750920' '849163' '890030'] |
| train simulator classic | Sep 17, 2015 | 5 | ['24049' '24058' '24010' '24043' '24085'] |
| ea sports fc™ 24 | Sep 28, 2023 | 4 | ['2195250' '2380512' '2380513' '2380511'] |
| ea sports fc™ 25 | Sep 26, 2024 | 4 | ['2898350' '2898360' '2669320' '2898330'] |
| ea sports fc™ 26 | Sep 25, 2025 | 4 | ['3484530' '3484440' '3405690' '3484390'] |
| jewel quest pack | Aug 24, 2009 | 4 | ['37990' '37980' '37970' '37960'] |
| tom clancy's rainbow six® siege x | Dec 1, 2015 | 4 | ['488822' '488823' '359550' '488824'] |
| brink | May 9, 2011 | 3 | ['22350' '22360' '22362'] |
| call of duty®: black ops iii | Nov 5, 2015 | 3 | ['388520' '311210' '366842'] |
| crazy machines 1.5 | Dec 12, 2008 | 3 | ['18460' '18450' '18430'] |
| f.e.a.r. | May 21, 2010 | 3 | ['21120' '21090' '21110'] |
| gear up | Jan 28, 2015 | 3 | ['234040' '300600' '214420'] |
| jagged alliance 2 gold | Jul 6, 2006 | 3 | ['12380' '1620' '12370'] |
| mahjong quest collection | Aug 24, 2009 | 3 | ['38020' '38000' '38010'] |
| rip - trilogy™ | Jun 1, 2007 | 3 | ['2545' '2550' '2540'] |


**How many duplicate (name, date) groups consist only of games with fewer than 10 reviews (descriptive)**

| dup_groups_where_all_rows_have_reviews_below_10 |
|---|
| 8 |


## B. Kozyriev


### B1. recommendations.csv

- Rows: **41,154,794**. File size 2.02 GB.


**Columns and detected types**

| column_name | column_type |
|---|---|
| app_id | BIGINT |
| helpful | BIGINT |
| funny | BIGINT |
| date | DATE |
| is_recommended | BOOLEAN |
| hours | DOUBLE |
| user_id | BIGINT |
| review_id | BIGINT |


**Null counts per column**

| app_id | helpful | funny | date | is_recommended | hours | user_id | review_id |
|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |


**Date range and distinct ids**

| min_date | max_date | distinct_app_ids | distinct_user_ids |
|---|---|---|---|
| 2010-10-15 00:00:00 | 2022-12-31 00:00:00 | 37,610 | 13,781,059 |


**is_recommended split**

| is_recommended | n | pct |
|---|---|---|
| False | 5,850,396 | 14.220 |
| True | 35,304,398 | 85.780 |


**hours distribution**

| min_hours | median_hours | p99_hours | max_hours | zero_hours | negative_hours |
|---|---|---|---|---|---|
| 0 | 27.300 | 864.500 | 1,000 | 176,329 | 0 |


**Reviews per year**

| year | reviews |
|---|---|
| 2,010 | 12,201 |
| 2,011 | 71,546 |
| 2,012 | 101,726 |
| 2,013 | 335,335 |
| 2,014 | 1,143,156 |
| 2,015 | 1,477,099 |
| 2,016 | 2,226,413 |
| 2,017 | 2,834,442 |
| 2,018 | 2,845,219 |
| 2,019 | 4,226,834 |
| 2,020 | 7,488,439 |
| 2,021 | 8,802,857 |
| 2,022 | 9,589,527 |


**Reviews per month, last 12 months of the data (check for a partial final month)**

| month | reviews |
|---|---|
| 2022-12 | 1,002,583 |
| 2022-11 | 1,282,247 |
| 2022-10 | 729,496 |
| 2022-09 | 669,102 |
| 2022-08 | 716,011 |
| 2022-07 | 807,512 |
| 2022-06 | 697,578 |
| 2022-05 | 656,863 |
| 2022-04 | 652,936 |
| 2022-03 | 679,063 |
| 2022-02 | 820,793 |
| 2022-01 | 875,343 |


### B2. games.csv and games_metadata.json (columns and row counts only)

- games.csv rows: **50,872**; distinct app_id: **50,872**


**games.csv columns**

| column_name | column_type |
|---|---|
| app_id | BIGINT |
| title | VARCHAR |
| date_release | DATE |
| win | BOOLEAN |
| mac | BOOLEAN |
| linux | BOOLEAN |
| rating | VARCHAR |
| positive_ratio | BIGINT |
| user_reviews | BIGINT |
| price_final | DOUBLE |
| price_original | DOUBLE |
| discount | DOUBLE |
| steam_deck | BOOLEAN |

- games_metadata.json rows: **50,872**; distinct app_id: **50,872**


**games_metadata.json columns**

| column_name | column_type |
|---|---|
| app_id | BIGINT |
| description | VARCHAR |
| tags | VARCHAR[] |


## C. Overlap between the datasets

- Distinct FronkonGames app_ids: **154,221** (duplicates collapsed to one row for the overlap work).


**app_id overlap**

| kozyriev_source | in_both | only_fronkongames | only_kozyriev |
|---|---|---|---|
| recommendations.csv | 36,269 | 117,952 | 1,341 |
| games.csv | 39,452 | 114,769 | 11,420 |


**Kozyriev internal consistency**

| recommendation_ids_also_in_games_csv | recommendation_ids_not_in_games_csv |
|---|---|
| 37,610 | 0 |


**Share of the recommendation rows that belong to overlapping app_ids**

| total_reviews | reviews_on_fg_ids | pct_on_fg_ids | pct_on_fg_ids_with_name_and_full_date | pct_on_fg_ids_with_name_and_any_parseable_date |
|---|---|---|---|---|
| 41,154,794 | 40,236,877 | 97.770 | 97.770 | 97.770 |


### C1. Reviews dated before the FronkonGames release date (Early Access signal)

- Overlapping games: **36,269**; of these with a full FronkonGames release date: **36,269** (the rest cannot be tested here).


**Games whose first review precedes the release date**

| games_with_full_date | first_review_before_release | pct | of_which_early_access_genre |
|---|---|---|---|
| 36,269 | 4,972 | 13.710 | 22 |


**Size of the gap (descriptive buckets only, not a threshold)**

| first_review_before_release_by | games |
|---|---|
| 1-7 days | 215 |
| 8-30 days | 252 |
| 31-365 days | 2,329 |
| >365 days | 2,176 |


**Review rows dated before release**

| reviews_before_release | pct_of_all_reviews |
|---|---|
| 3,866,551 | 9.395 |


### C2. Release date side note: FronkonGames vs games.csv date_release


**Agreement of the two release dates**

| games_in_both_sources | fg_date_not_full | kz_date_null | comparable | identical | differ_1_7_days | differ_8_30_days | differ_31_365_days | differ_over_365_days |
|---|---|---|---|---|---|---|---|---|
| 39,452 | 0 | 0 | 39,452 | 38,107 | 47 | 63 | 283 | 952 |


**Largest disagreements**

| app_id | name | fg_date | kz_date | kz_minus_fg_days |
|---|---|---|---|---|
| 729,040 | Borderlands Game of the Year Enhanced | 2023-08-31 00:00:00 | 2009-10-26 00:00:00 | -5,057 |
| 8,980 | Borderlands Game of the Year | 2023-08-31 00:00:00 | 2009-10-26 00:00:00 | -5,057 |
| 251,570 | 7 Days to Die | 2024-07-25 00:00:00 | 2013-12-13 00:00:00 | -3,877 |
| 347,940 | Forsaken Isle | 2025-07-18 00:00:00 | 2015-02-06 00:00:00 | -3,815 |
| 282,880 | FaeVerse Alchemy | 2024-09-11 00:00:00 | 2014-04-02 00:00:00 | -3,815 |
| 264,240 | CONSORTIUM | 2024-05-21 00:00:00 | 2014-01-08 00:00:00 | -3,786 |
| 325,470 | 1953: NATO vs Warsaw Pact | 2025-03-02 00:00:00 | 2014-12-04 00:00:00 | -3,741 |
| 324,470 | SinaRun | 2025-11-03 00:00:00 | 2015-10-26 00:00:00 | -3,661 |
| 200,960 | Geneforge 1 | 2001-12-01 00:00:00 | 2011-11-02 00:00:00 | 3,623 |
| 65,540 | Gothic 1 | 2001-03-15 00:00:00 | 2010-11-05 00:00:00 | 3,522 |


**Same early-review check using games.csv date_release**

| games_with_reviews_before_kozyriev_date_release |
|---|
| 4,162 |


### C3. Full 12-month velocity window inside the review date range

- Review date range: **2010-10-15** to **2022-12-31**.

- A window counts as inside when anchor >= min review date AND anchor + 12 months <= max review date. Window membership for the review counts is anchor <= date < anchor + 12 months (half-open). These are inspection conventions only; the final window (months 0 to 12 may mean 12 or 13 calendar months) is a later decision.

- Base: overlapping games with a full FronkonGames release date. Anchors: A = release date, B = first review date, Rule = CLAUDE.md rule (first review date if reviews exist before release, otherwise release date; equivalent to the earlier of the two).


**Games with a full 12-month window inside the review data, by anchor rule**

| anchor | base_games | anchor_before_data_start | window_runs_past_data_end | full_window_inside | inside_with_1+_review_in_window | inside_with_10+_reviews_in_window |
|---|---|---|---|---|---|---|
| A: release date | 36,269 | 756 | 6,176 | 29,337 | 28,952 | 20,426 |
| B: first review date | 36,269 | 0 | 5,324 | 30,945 | 30,945 | 22,001 |
| Rule: earlier of release and first review | 36,269 | 756 | 5,237 | 30,276 | 29,955 | 21,540 |

- Overlapping games without a full FronkonGames release date (not in the base above): **0**.


## Runtime

Total runtime: **57.1 s** (1.0 min).
