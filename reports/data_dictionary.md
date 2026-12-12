
# Data dictionary

Generated 2026-12-12 18:53. All tables are Parquet files in output/ and load as is in Power BI. app_id is a whole number everywhere.


## Tables

| table | rows | columns |
|---|---|---|
| games | 114,003 | 27 |
| game_genre | 328,415 | 2 |
| game_tag | 1,178,643 | 3 |
| rec_summary | 36,196 | 10 |
| review_velocity | 362,832 | 5 |
| calendar | 7,670 | 6 |
| long_tail | 114,003 | 4 |


## games

Rows: 114,003.

| position | column | type | meaning |
|---|---|---|---|
| 1 | app_id | BIGINT | Steam app id (join key between all tables) |
| 2 | name | VARCHAR | Game title |
| 3 | release_date | DATE | Release date (FronkonGames) |
| 4 | release_year | BIGINT | Year of release_date |
| 5 | price | DOUBLE | Price in USD at dataset collection time (0 = free) |
| 6 | price_band | VARCHAR | Free, <$5, $5-10, $10-20, $20-40 or $40+ (lower bound inclusive) |
| 7 | owners_midpoint | DOUBLE | Midpoint of the estimated owners bracket (main owners metric) |
| 8 | positive | BIGINT | Positive Steam reviews |
| 9 | negative | BIGINT | Negative Steam reviews |
| 10 | total_reviews | BIGINT | positive + negative |
| 11 | pct_positive | DOUBLE | positive / total_reviews as a fraction; null when total_reviews < 10 |
| 12 | is_invisible | BOOLEAN | True when total_reviews < 10 |
| 13 | median_playtime | DOUBLE | Median playtime in hours; null when the source has no value (about 25k games have one) |
| 14 | metacritic | BIGINT | Metacritic score; null when missing (source 0) |
| 15 | developer | VARCHAR | Developer names joined with ' \| '; null when none (placeholders removed) |
| 16 | developer_count | BIGINT | Number of developer names |
| 17 | publisher | VARCHAR | Publisher names joined with ' \| '; null when none (placeholders removed) |
| 18 | publisher_count | BIGINT | Number of publisher names |
| 19 | windows | BOOLEAN | Runs on Windows |
| 20 | mac | BOOLEAN | Runs on macOS |
| 21 | linux | BOOLEAN | Runs on Linux |
| 22 | language_count | BIGINT | Number of supported languages; 0 when the list is empty |
| 23 | is_self_published | BOOLEAN | Every publisher is also a developer (indie headline definition); null when no developer or no publisher |
| 24 | has_indie_tag | BOOLEAN | Carries the Indie tag; null for games without tags (comparison definition) |
| 25 | is_success | BOOLEAN | Owners bracket lower bound >= 200000 and pct_positive >= 0.80 (Key Influencers target) |
| 26 | owners_boxleiter_low | BIGINT | total_reviews x 30 (robustness check only) |
| 27 | owners_boxleiter_high | BIGINT | total_reviews x 50 (robustness check only) |


## game_genre

Rows: 328,415.

| position | column | type | meaning |
|---|---|---|---|
| 1 | app_id | BIGINT | Steam app id (many-to-one to games) |
| 2 | genre | VARCHAR | Genre name as in the source (Indie, Free To Play and Early Access kept) |


## game_tag

Rows: 1,178,643.

| position | column | type | meaning |
|---|---|---|---|
| 1 | app_id | BIGINT | Steam app id (many-to-one to games) |
| 2 | tag | VARCHAR | User tag name |
| 3 | votes | BIGINT | Votes for the tag on this game |


## rec_summary

Rows: 36,196.

| position | column | type | meaning |
|---|---|---|---|
| 1 | app_id | BIGINT | Steam app id (at most one row per games row) |
| 2 | rec_total_reviews | BIGINT | Reviews of the game in recommendations.csv (a sample; differs from games.total_reviews) |
| 3 | rec_recommended | DOUBLE | Of those, reviews with is_recommended = true |
| 4 | pct_recommended | DOUBLE | rec_recommended / rec_total_reviews; null when rec_total_reviews < 10 |
| 5 | median_hours | DOUBLE | Median review hours (capped at 1,000 in the source; zero-hour reviews included) |
| 6 | first_review_date | DATE | Date of the first review in recommendations.csv |
| 7 | last_review_date | DATE | Date of the last review in recommendations.csv |
| 8 | anchor_date | DATE | Earlier of games.release_date and first_review_date (start of the velocity window) |
| 9 | anchor_source | VARCHAR | 'release' or 'first_review' (which date gave anchor_date; a tie counts as release) |
| 10 | has_full_window | BOOLEAN | anchor_date >= 2010-10-15 and anchor_date + 12 months <= 2023-01-01 |


## review_velocity

Rows: 362,832.

| position | column | type | meaning |
|---|---|---|---|
| 1 | app_id | BIGINT | Steam app id (many-to-one to games) |
| 2 | month | INTEGER | Month index 0 to 11 from anchor_date; month k covers [anchor + k months, anchor + k+1 months) |
| 3 | reviews | BIGINT | Reviews in that month (0 when none; table is dense, 12 rows per game) |
| 4 | recommended | BIGINT | Of those, reviews with is_recommended = true |
| 5 | pct_recommended | DOUBLE | recommended / reviews; null when reviews = 0 |


## calendar

Rows: 7,670.

| position | column | type | meaning |
|---|---|---|---|
| 1 | date | DATE | Calendar date, 2005-01-01 to 2025-12-31 (join to games.release_date) |
| 2 | year | INTEGER | Calendar year |
| 3 | quarter | INTEGER | Quarter number 1 to 4 |
| 4 | month | INTEGER | Month number 1 to 12 |
| 5 | month_name | VARCHAR | Month name (sort by month) |
| 6 | year_month | VARCHAR | YYYY-MM |


## long_tail

Rows: 114,003.

| position | column | type | meaning |
|---|---|---|---|
| 1 | app_id | BIGINT | Steam app id (one row per game; one-to-one with games) |
| 2 | review_rank | INTEGER | 1 = most reviewed game by games.total_reviews; ties broken by app_id; unique 1..N |
| 3 | cum_review_share | DOUBLE | Share of all reviews held by games ranked 1 up to this rank (Pareto curve) |
| 4 | game_percentile | DOUBLE | review_rank / N (0 to 1; small = most reviewed) |


## Power BI relationships

| from | to | cardinality | note |
|---|---|---|---|
| games[app_id] | game_genre[app_id] | 1:* | bridge; a game has one row per genre |
| games[app_id] | game_tag[app_id] | 1:* | bridge; a game has one row per tag |
| games[app_id] | review_velocity[app_id] | 1:* | 12 rows per game with a full window |
| games[app_id] | rec_summary[app_id] | 1:1 | rec_summary covers 36,196 of 114,003 games, so strictly 1:0..1; games without reviews in recommendations.csv show blanks |
| games[app_id] | long_tail[app_id] | 1:1 | all games |
| calendar[date] | games[release_date] | 1:* | calendar covers every release date |

Notes: sort month_name by month in Power BI. Genres and tags are bridges, so filtering by a genre and summing a games measure counts a game once per selected genre. rec_summary.rec_total_reviews is a sample count and is not comparable with games.total_reviews. review_velocity and rec_summary cover review dates 2010-10-15 to 2022-12-31 only.
