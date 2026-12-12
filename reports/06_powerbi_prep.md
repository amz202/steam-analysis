# Step 6: Power BI data package

Generated 2026-12-12 22:17. Output folder: powerbi/data (output/ is untouched). Parquet is snappy-compressed; CSV is UTF-8, comma, ISO dates, TRUE/FALSE booleans, nulls empty.


**Files written (sizes in MB)**

| table | loaded_by_default | rows | columns | parquet_mb | csv_mb |
|---|---|---|---|---|---|
| games | yes | 114,003 | 46 | 8.044 | 30.981 |
| game_genre | yes | 328,415 | 2 | 0.923 | 5.189 |
| game_tag | yes | 1,178,643 | 3 | 4.024 | 25.010 |
| review_velocity | yes | 362,832 | 7 | 2.277 | 12.174 |
| calendar | yes | 7,670 | 6 | 0.034 | 0.272 |
| pareto_curve | yes | 1,001 | 3 | 0.015 | 0.025 |
| rec_summary | no (optional) | 36,196 | 10 | 0.757 | 2.957 |
| long_tail | no (optional) | 114,003 | 4 | 2.538 | 5.454 |

Genre flags (top 10 by game count): genre_indie (Indie), genre_casual (Casual), genre_action (Action), genre_adventure (Adventure), genre_simulation (Simulation), genre_strategy (Strategy), genre_rpg (RPG), genre_free_to_play (Free To Play), genre_early_access (Early Access), genre_sports (Sports).

Columns added to games: release_era, release_era_sort, platform_count, language_band, language_band_sort, price_band_sort, ki_population, the ten genre flags, publishing_type (helper: legend and card labels) and review_sort_key (helper: exact top 1% and top 10% shares). Added to review_velocity: window_reviews and month_share (null when window_reviews < 10). pareto_curve: game_percentile, cum_review_share, game_permille.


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
| pareto_curve.csv reads back with the same row count | pass |  |
| rec_summary.csv reads back with the same row count | pass |  |
| long_tail.csv reads back with the same row count | pass |  |
| Game count 114,003 | pass |  |
| Total reviews 145,319,802 | pass |  |
| Successful games 3,320 | pass |  |
| KI population 56,427 | pass |  |
| Success rate 5.884% | pass |  |
| Share free 15.752% | pass |  |
| Share invisible 50.504% | pass |  |
| Median price 2.99 | pass |  |
| Top 1% share 0.794 and top 10% share 0.975 | pass |  |
| Release multiple 8.66 | pass | (21,618 / 2,497) |
| Gini equals the literal 0.976 | pass | (0.9761) |
| velocity curve 'all' equals reports/05_key_numbers.md | pass | [0.385, 0.075, 0.059, 0.045, 0.041, 0.037, 0.036, 0.035, 0.033, 0.033, 0.03, 0.03] |
| velocity curve 'self' equals reports/05_key_numbers.md | pass | [0.382, 0.077, 0.059, 0.045, 0.042, 0.038, 0.036, 0.034, 0.033, 0.032, 0.029, 0.029] |
| velocity curve 'not' equals reports/05_key_numbers.md | pass | [0.394, 0.071, 0.056, 0.047, 0.04, 0.037, 0.037, 0.036, 0.034, 0.034, 0.032, 0.031] |
| velocity headline population is 14,154 self-published and 7,165 not | pass |  |
| highest success-rate price band is $20-40 (named in the build guide) | pass | (found $20-40) |
| 2025 top 1% share 87.8% and 2024 median pct_positive 87.5% | pass |  |

Runtime 1.7 s; peak resident memory 0.64 GB.
