# Step 6 (revised in step 7): Power BI data package

Generated 2026-12-13 00:34. Output folder: powerbi/data (output/ is untouched). Parquet is snappy-compressed; CSV is UTF-8, comma, ISO dates, TRUE/FALSE booleans, nulls empty.


**Files written (sizes in MB)**

| table | loaded_by_default | rows | columns | parquet_mb | csv_mb |
|---|---|---|---|---|---|
| games | yes | 114,003 | 48 | 8.126 | 31.764 |
| game_genre | yes | 328,415 | 2 | 0.923 | 5.189 |
| game_tag | yes | 1,178,643 | 4 | 4.071 | 32.061 |
| review_velocity | yes | 362,832 | 8 | 3.263 | 16.137 |
| calendar | yes | 7,670 | 6 | 0.034 | 0.272 |
| funnel_stage | yes | 3 | 2 | 0.000 | 0.000 |
| indie_group | yes | 196,622 | 3 | 0.669 | 7.639 |
| pareto_curve | no (optional) | 1,001 | 3 | 0.015 | 0.025 |
| rec_summary | no (optional) | 36,196 | 10 | 0.757 | 2.957 |
| long_tail | no (optional) | 114,003 | 4 | 2.538 | 5.454 |

Genre flags (top 10 by game count): genre_indie (Indie), genre_casual (Casual), genre_action (Action), genre_adventure (Adventure), genre_simulation (Simulation), genre_strategy (Strategy), genre_rpg (RPG), genre_free_to_play (Free To Play), genre_early_access (Early Access), genre_sports (Sports).

Columns added to games: release_era, release_era_sort, platform_count, language_band, language_band_sort, price_band_sort, ki_population, the ten genre flags, publishing_type (helper: legend and card labels), review_sort_key (helper: exact top 1% and top 10% shares) and, from step 7, review_bucket and review_bucket_sort. Added to review_velocity: window_reviews, month_share (null when window_reviews < 10) and, from step 7, cum_month_share (running share of the 12-month window reviews, same null rule). New tables (step 7): funnel_stage (stage, stage_sort; disconnected) and indie_group (app_id, definition, group_label; one row per game and definition, blank is_self_published and blank has_indie_tag left out). pareto_curve is still written (game_percentile, cum_review_share, game_permille) but no longer loaded: the Pareto visual was removed in step 7.


**Review buckets (all games): games, share of games, reviews, share of reviews, min and max total_reviews**

| bucket | games | share_of_games_pct | total_reviews | share_of_reviews_pct | min_reviews | max_reviews |
|---|---|---|---|---|---|---|
| 0 | 31,182 | 27.352 | 0 | 0 | 0 | 0 |
| 1-9 | 26,394 | 23.152 | 107,000 | 0.074 | 1 | 9 |
| 10-99 | 33,817 | 29.663 | 1,159,502 | 0.798 | 10 | 99 |
| 100-999 | 15,514 | 13.608 | 5,144,857 | 3.540 | 100 | 999 |
| 1k-9.9k | 5,459 | 4.788 | 17,238,124 | 11.862 | 1,000 | 9,990 |
| 10k-99.9k | 1,407 | 1.234 | 40,863,342 | 28.120 | 10,001 | 99,922 |
| 100k-999k | 218 | 0.191 | 54,873,764 | 37.761 | 100,024 | 994,979 |
| 1M+ | 12 | 0.011 | 25,933,213 | 17.846 | 1,017,635 | 8,815,087 |

**ATTENTION: buckets with fewer than 20 games, never merged: 1M+ (12).**

Decision for 1M+: kept as its own bucket (user decision, 2026-12-13); state n in the report.

Tag bar: 240 of 469 tags have 500+ games in ki_population; 6 of them are opinion tags (flagged in game_tag[is_opinion_tag], excluded from the bar: Classic, Great Soundtrack, Beautiful, Replay Value, Funny, Memes, Addictive, Cult Classic, Epic, Masterpiece). The top 15 of the remaining 234 by success rate are listed in powerbi/expected_values.md, section 6.


**Checks**

| check | result | detail |
|---|---|---|
| top 10 genres by game count equal the planned list | pass | ['Indie', 'Casual', 'Action', 'Adventure', 'Simulation', 'Strategy', 'RPG', 'Free To Play', 'Early Access', 'Sports'] |
| release_year within 2005 to 2025 | pass |  |
| windows, mac, linux have no nulls and every game has a platform | pass |  |
| app_id below 10,000,000 (review_sort_key is unique) | pass |  |
| price_band_sort has no null (all price bands known) | pass |  |
| games: rows equal output/games.parquet | pass |  |
| game_genre: rows equal output/game_genre.parquet | pass |  |
| game_tag: rows equal output/game_tag.parquet | pass |  |
| review_velocity: rows equal output/review_velocity.parquet | pass |  |
| calendar: rows equal output/calendar.parquet | pass |  |
| rec_summary: rows equal output/rec_summary.parquet | pass |  |
| long_tail: rows equal output/long_tail.parquet | pass |  |
| pareto_curve has 1,001 points | pass |  |
| pareto_curve starts at (0, 0) and ends at (1, 1) | pass |  |
| games.app_id unique | pass |  |
| review_sort_key unique | pass |  |
| platform_count only 1 to 3 | pass |  |
| genre_indie count equals game_genre count | pass | (80,457) |
| genre_casual count equals game_genre count | pass | (50,099) |
| genre_action count equals game_genre count | pass | (46,066) |
| genre_adventure count equals game_genre count | pass | (45,037) |
| genre_simulation count equals game_genre count | pass | (24,033) |
| genre_strategy count equals game_genre count | pass | (22,323) |
| genre_rpg count equals game_genre count | pass | (20,948) |
| genre_free_to_play count equals game_genre count | pass | (12,170) |
| genre_early_access count equals game_genre count | pass | (10,981) |
| genre_sports count equals game_genre count | pass | (4,859) |
| games.csv reads back with the same row count | pass |  |
| game_genre.csv reads back with the same row count | pass |  |
| game_tag.csv reads back with the same row count | pass |  |
| review_velocity.csv reads back with the same row count | pass |  |
| calendar.csv reads back with the same row count | pass |  |
| funnel_stage.csv reads back with the same row count | pass |  |
| indie_group.csv reads back with the same row count | pass |  |
| pareto_curve.csv reads back with the same row count | pass |  |
| rec_summary.csv reads back with the same row count | pass |  |
| long_tail.csv reads back with the same row count | pass |  |
| Game count 114,003 | pass |  |
| Total reviews 145,319,802 | pass |  |
| Successful games 3,320 | pass |  |
| KI population 56,427 | pass |  |
| Funnel is decreasing 114,003 > 56,427 > 3,320 | pass |  |
| Success rate 5.884% | pass |  |
| Share invisible 50.504% | pass |  |
| Top 1% share 0.794 and top 10% share 0.975 | pass |  |
| Release multiple 8.66 | pass | (21,618 / 2,497) |
| Gini equals the literal 0.976 | pass | (0.9761) |
| Success rate gap is 4.742 pp (9.202 minus 4.460) | pass | (4.742) |
| velocity curve 'all' equals reports/05_key_numbers.md | pass | [0.385, 0.075, 0.059, 0.045, 0.041, 0.037, 0.036, 0.035, 0.033, 0.033, 0.03, 0.03] |
| velocity curve 'self' equals reports/05_key_numbers.md | pass | [0.382, 0.077, 0.059, 0.045, 0.042, 0.038, 0.036, 0.034, 0.033, 0.032, 0.029, 0.029] |
| velocity curve 'not' equals reports/05_key_numbers.md | pass | [0.394, 0.071, 0.056, 0.047, 0.04, 0.037, 0.037, 0.036, 0.034, 0.034, 0.032, 0.031] |
| review_bucket: 8 buckets, counts sum to the game count | pass | [31182, 26394, 33817, 15514, 5459, 1407, 218, 12] |
| review_bucket: no game without a bucket | pass |  |
| review_bucket: min and max total_reviews of every bucket lie inside its edges | pass |  |
| review_bucket: labels and sort 1 to 8 are in the decided order | pass |  |
| review_bucket: share of reviews sums to 100% | pass |  |
| cum_month_share is non-decreasing within every game | pass |  |
| cum_month_share at month 11 is 1 for every game with 10+ window reviews | pass |  |
| cum_month_share is null exactly when window_reviews < 10 | pass |  |
| cum_month_share month 0 equals month_share month 0 | pass |  |
| indie_group: one row per (app_id, definition) | pass | (196,622 rows) |
| indie_group counts: self-published 86,160 / 27,208 and Indie tag 48,532 / 34,722 | pass | {('Indie tag definition', 'Indie'): 48532, ('Indie tag definition', 'Not indie'): 34722, ('Self-published definition', 'Indie'): 86160, ('Self-published definition', 'Not indie'): 27208} |
| funnel_stage has 3 stages sorted 1 to 3 | pass |  |
| velocity headline population is 14,154 self-published and 7,165 not | pass |  |
| indie comparison: success rates 4.460 / 9.202 (self-published) and 4.993 / 7.160 (Indie tag) | pass |  |
| indie comparison: median reviews 46 / 129 (self-published) and 55 / 68 (Indie tag) | pass |  |
| highest success-rate price band is $20-40 (named in the build guide) | pass | (found $20-40) |
| the 15 scatter genres equal the planned list | pass | ['Indie', 'Casual', 'Action', 'Adventure', 'Simulation', 'Strategy', 'RPG', 'Free To Play', 'Early Access', 'Sports', 'Racing', 'Massively Multiplayer', 'Utilities', 'Design & Illustration', 'Animation & Modeling'] |
| opinion tags: every listed tag exists in game_tag and is flagged | pass | (10 flagged; absent: none) |
| opinion tags: none is in the recomputed top 15 | pass |  |
| opinion tags: top 15 equals the list expected from the user decision | pass | ['Moddable', 'Co-op', 'Online Co-Op', 'Multiplayer', 'Open World', 'Competitive', 'Turn-Based', 'Sandbox', 'Local Co-Op', 'Split Screen', 'RTS', 'Stealth', 'Gore', 'Fighting', 'Team-Based'] |
| at least 15 non-opinion tags have 500+ games in ki_population | pass | (234 tags) |
| tag bar: rank 15 and rank 16 do not tie (a tie would show 16 bars in Power BI) | pass |  |
| 2025 top 1% share 87.8% and 2024 median pct_positive 87.5% | pass |  |

Runtime 2.3 s; peak resident memory 0.68 GB.
