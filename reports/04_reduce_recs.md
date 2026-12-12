
# Step 4: rec_summary and review_velocity

Generated 2026-12-12 17:40. Runtime and memory are given at the end of the report.

Rules applied (decided by the user): scope = app_ids in output/games.parquet; anchor_date = earlier of games.release_date and the first review date (a tie counts as 'release'); has_full_window = anchor_date >= first review date in the file and anchor_date + 12 months <= last review date in the file + 1 day; velocity month k covers [anchor + k months, anchor + k+1 months), half-open, months 0 to 11, dense (12 rows per game, empty months have reviews = 0); pct_recommended is null when the denominator is below 10 in rec_summary and when reviews = 0 in review_velocity. Columns of rec_summary are named rec_total_reviews and rec_recommended so they do not collide with games.total_reviews in Power BI. median_hours includes zero-hour reviews.


## A. Input and data range

Source: ../data/kozyriev/recommendations.csv (parsed in this run: interim/recs_clean.parquet). Rows: **41,154,794**. Rows with a null in any kept column: 0. Distinct app_ids: 37,610.

Review dates in the data: **2010-10-15** to **2022-12-31** (taken from the data). A window is inside the data when anchor_date >= 2010-10-15 and anchor_date + 12 months <= 2023-01-01 (exclusive end).


## B. Scope: recommendations restricted to app_ids in games.parquet

games.parquet rows: 114,003 (duplicate app_ids: 0). Recommendation rows kept: **39,831,574** (96.78%) on 36,196 app_ids. Dropped: **1,323,220** rows (3.22%) on 1,414 app_ids. Of these, never in FronkonGames: 1,341 app_ids (917,917 rows); in FronkonGames but excluded by our filters: 73 app_ids (405,303 rows).


**All recommendation app_ids by scope outcome (each excluded app_id gets its first matching filter, in the order of the step 2 funnel)**

| reason | app_ids | review_rows |
|---|---|---|
| in games (kept) | 36196 | 39,831,574 |
| never in FronkonGames | 1341 | 917,917 |
| excluded by our filters: no developer and no publisher | 35 | 2,456 |
| excluded by our filters: release before 2005 | 20 | 344,065 |
| excluded by our filters: release in 2026 | 14 | 17,379 |
| excluded by our filters: duplicate name + release date | 4 | 41,403 |


## C. rec_summary

Rows: **36,196** (one per app_id with >= 1 review). games.parquet rows without any review in the recommendations table: 77,807. Games with a full 12-month window (has_full_window): **30,236** (83.53%).


**anchor_source split (all rec_summary games, and those with a full window)**

| anchor_source | games | full_window_games | pct_of_games |
|---|---|---|---|
| first_review | 4,955 | 4,347 | 13.689 |
| release | 31,241 | 25,889 | 86.311 |


**Games outside the full-window rule, by reason**

| anchor_before_data_start | window_runs_past_data_end | full_window | total |
|---|---|---|---|
| 736 | 5,224 | 30,236 | 36,196 |

Games released before the first review date in the file get anchor = release date, so they cannot have a full window even though their first reviews exist. Launch decay is therefore not measured for the earliest Steam games.


**Games anchored on first_review (first review precedes the release date), by size of the gap**

| first_review_before_release_by | games | full_window_games |
|---|---|---|
| 1-7 days | 214 | 202 |
| 8-30 days | 252 | 232 |
| 31-365 days | 2,328 | 2,051 |
| >365 days | 2,161 | 1,862 |


**Games whose first review falls within 90 days of the data start (2010-10-15); for those anchored on first_review the 'launch' may be the start of the data. Reported only, nothing excluded**

| first_review_within_90d_of_data_start | anchored_on_first_review | anchored_on_first_review_and_full_window |
|---|---|---|
| 517 | 22 | 22 |


### median_hours distribution (hours are capped at 1,000 in the source)


**Per-game median hours (rec_summary.median_hours), all games**

| games | min | p10 | p25 | median | p75 | p90 | p99 | max | games_with_median_0 | games_with_median_at_cap |
|---|---|---|---|---|---|---|---|---|---|---|
| 36,196 | 0 | 0.450 | 1 | 3 | 7 | 16.400 | 81.053 | 511.500 | 472 | 0 |


**Review-level hours, in-scope rows**

| review_rows | zero_hours | at_cap_1000 | pct_at_cap | median_hours_all_rows |
|---|---|---|---|---|
| 39,831,574 | 165,722 | 25 | 0 | 27.700 |


**pct_recommended coverage (null when rec_total_reviews < 10)**

| games | games_with_pct_recommended | null_pct_recommended_under_10_reviews | median_pct_recommended |
|---|---|---|---|
| 36,196 | 30,057 | 6,139 | 0.814 |


## D. Duplicate (app_id, user_id) pairs

In-scope rows only. Reported only: nothing is removed, all rows count in both tables.

| duplicated_pairs | rows_in_duplicated_pairs | extra_rows | max_rows_per_pair | app_ids_affected |
|---|---|---|---|---|
| 19 | 38 | 19 | 2 | 19 |


## E. review_velocity

Rows: **362,832** = 30,236 games x 12 months. Review rows inside the windows: 10,659,129. Reviews dated before anchor_date among full-window games: 0 (asserted 0). Reviews whose month index falls outside its [anchor + k months, anchor + k+1 months) boundaries: 0 (asserted 0). Anchors on day 29 to 31 clamp to the end of shorter months.


## F. Launch-decay curve (reviews per month index, month 0 = first month after the anchor)

Full-window games with null is_self_published (left out of the split, kept in 'all games'): 253. The dense table counts months without reviews as 0, so medians for small games are 0. The curves for all full-window games are dominated by games with few reviews; the >= 10 block restricts to games with at least 10 reviews inside their 12-month window.


### all full-window games


**Games in population**

| all games | self-published | not self-published |
|---|---|---|
| 30,236 | 20,494 | 9,489 |


**Median reviews per month index**

| month | all games | self-published | not self-published |
|---|---|---|---|
| 0 | 8 | 7 | 11 |
| 1 | 2 | 2 | 2 |
| 2 | 1 | 1 | 2 |
| 3 | 1 | 1 | 2 |
| 4 | 1 | 1 | 1 |
| 5 | 1 | 1 | 1 |
| 6 | 1 | 1 | 1 |
| 7 | 1 | 1 | 1 |
| 8 | 1 | 1 | 1 |
| 9 | 1 | 1 | 1 |
| 10 | 1 | 1 | 1 |
| 11 | 1 | 1 | 1 |


**Mean reviews per month index**

| month | all games | self-published | not self-published |
|---|---|---|---|
| 0 | 128.273 | 95.652 | 201.176 |
| 1 | 32.845 | 26.270 | 47.695 |
| 2 | 24.612 | 18.940 | 37.257 |
| 3 | 19.473 | 14.717 | 30.102 |
| 4 | 17.289 | 13.210 | 26.368 |
| 5 | 18.475 | 14.200 | 28.027 |
| 6 | 17.534 | 13.847 | 25.817 |
| 7 | 17.912 | 13.353 | 28.062 |
| 8 | 21.533 | 12.997 | 40.414 |
| 9 | 17.979 | 13.162 | 28.734 |
| 10 | 16.872 | 12.489 | 26.650 |
| 11 | 19.734 | 16.719 | 26.652 |


**Normalized curve: median per-game share of window reviews in each month index (games with >= 1 review in the window; the 12 medians need not sum to 1)**

| month | all games | self-published | not self-published |
|---|---|---|---|
| 0 | 0.400 | 0.400 | 0.391 |
| 1 | 0.067 | 0.067 | 0.063 |
| 2 | 0.048 | 0.048 | 0.048 |
| 3 | 0.034 | 0.032 | 0.038 |
| 4 | 0.029 | 0.027 | 0.032 |
| 5 | 0.024 | 0.022 | 0.028 |
| 6 | 0.023 | 0.019 | 0.029 |
| 7 | 0.021 | 0.017 | 0.027 |
| 8 | 0.020 | 0.016 | 0.026 |
| 9 | 0.019 | 0.014 | 0.025 |
| 10 | 0.017 | 0.010 | 0.024 |
| 11 | 0.016 | 0.011 | 0.023 |


### games with >= 10 reviews in the window


**Games in population**

| all games | self-published | not self-published |
|---|---|---|
| 21,512 | 14,154 | 7,165 |


**Median reviews per month index**

| month | all games | self-published | not self-published |
|---|---|---|---|
| 0 | 15 | 13 | 20 |
| 1 | 3 | 3 | 4 |
| 2 | 3 | 2 | 4 |
| 3 | 2 | 2 | 3 |
| 4 | 2 | 2 | 3 |
| 5 | 2 | 2 | 3 |
| 6 | 2 | 2 | 3 |
| 7 | 2 | 2 | 2 |
| 8 | 2 | 1 | 2 |
| 9 | 2 | 1 | 2 |
| 10 | 2 | 1 | 2 |
| 11 | 2 | 1 | 2 |


**Mean reviews per month index**

| month | all games | self-published | not self-published |
|---|---|---|---|
| 0 | 179.403 | 137.456 | 265.831 |
| 1 | 45.982 | 37.827 | 63.035 |
| 2 | 34.451 | 27.264 | 49.231 |
| 3 | 27.258 | 21.185 | 39.773 |
| 4 | 24.203 | 19.022 | 34.836 |
| 5 | 25.880 | 20.462 | 37.049 |
| 6 | 24.558 | 19.957 | 34.115 |
| 7 | 25.090 | 19.244 | 37.086 |
| 8 | 30.182 | 18.730 | 53.450 |
| 9 | 25.190 | 18.973 | 37.985 |
| 10 | 23.638 | 18.000 | 35.231 |
| 11 | 27.656 | 24.122 | 35.230 |


**Normalized curve: median per-game share of window reviews in each month index (games with >= 1 review in the window; the 12 medians need not sum to 1)**

| month | all games | self-published | not self-published |
|---|---|---|---|
| 0 | 0.385 | 0.382 | 0.394 |
| 1 | 0.075 | 0.077 | 0.071 |
| 2 | 0.059 | 0.059 | 0.056 |
| 3 | 0.045 | 0.045 | 0.047 |
| 4 | 0.041 | 0.042 | 0.040 |
| 5 | 0.037 | 0.038 | 0.037 |
| 6 | 0.036 | 0.036 | 0.037 |
| 7 | 0.035 | 0.034 | 0.036 |
| 8 | 0.033 | 0.033 | 0.034 |
| 9 | 0.033 | 0.032 | 0.034 |
| 10 | 0.030 | 0.029 | 0.032 |
| 11 | 0.030 | 0.029 | 0.031 |


### Share of first-year reviews landing in month 0


**Pooled share = sum of month 0 reviews / sum of all window reviews; per-game share = median over games with >= 1 review in the window**

| scope | population | games_with_1plus_review | month0_reviews | window_reviews | pooled_share_in_month_0 | median_per_game_share_in_month_0 |
|---|---|---|---|---|---|---|
| all full-window games | all games | 29,916 | 3,878,464 | 10,659,129 | 0.364 | 0.400 |
| all full-window games | self-published | 20,330 | 1,960,286 | 5,442,299 | 0.360 | 0.400 |
| all full-window games | not self-published | 9,338 | 1,908,961 | 5,190,046 | 0.368 | 0.391 |
| games with >= 10 reviews in the window | all games | 21,512 | 3,859,318 | 10,615,986 | 0.364 | 0.385 |
| games with >= 10 reviews in the window | self-published | 14,154 | 1,945,549 | 5,410,243 | 0.360 | 0.382 |
| games with >= 10 reviews in the window | not self-published | 7,165 | 1,904,678 | 5,179,254 | 0.368 | 0.394 |


## G. Integrity checks

| check | result |
|---|---|
| review_velocity has exactly 12 rows per app_id | pass |
| review_velocity row count = full-window games x 12 | pass |
| review_velocity months are 0 to 11 only | pass |
| review_velocity app_ids are a subset of rec_summary (has_full_window) | pass |
| sum of velocity reviews per game <= rec_summary rec_total_reviews | pass |
| recommended <= reviews in review_velocity | pass |
| rec_recommended <= rec_total_reviews in rec_summary | pass |
| all app_ids in both tables exist in games.parquet | pass |
| app_id is unique in rec_summary | pass |
| rec_summary rows = distinct in-scope app_ids with a review | pass |
| rec_summary rec_total_reviews sums to the in-scope review rows | pass |
| kept + dropped rows = CSV rows | pass |
| no review dated before anchor_date (full-window games) | pass |
| games.parquet app_id unique | pass |

Games whose velocity reviews equal rec_total_reviews (all reviews fall in the first 12 months): 2,132 of 30,236.


## Runtime and memory

Total runtime: **6.2 s** (0.1 min). Peak resident memory of the process (ru_maxrss): 2.03 GB. DuckDB memory in use at the end of the run: 0.35 GB (DuckDB does not expose its peak). memory_limit = 12GB.
