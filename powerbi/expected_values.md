# Expected values for the Power BI measures

Generated 2026-12-13 00:34 by scripts/06_powerbi_prep.py from powerbi/data/*.parquet with DuckDB. Compare each Power BI value with the Display column (Power BI rounds with the measure format; the Raw column is the unrounded value). Percent columns ending in _pct are shown as percent numbers, so 4.460 means 4.460%.


## 1. No filters, every measure


**Measure values with no filter and no slicer (18 measures; Funnel value, the two bucket measures and the tag measure by category are in sections 1b, 1c and 6)**

| measure | display | raw |
|---|---|---|
| Game count | 114,003 | 114,003 |
| Total reviews | 145,319,802 | 145,319,802 |
| Share invisible | 50.5% | 0.505 |
| Successful games | 3,320 | 3,320 |
| KI population games | 56,427 | 56,427 |
| Release multiple 2015 to 2025 (static) | 8.66x | 8.658 |
| Success rate | 5.9% | 0.059 |
| Median reviews (10+ reviews) | 59 | 59 |
| Share self-published | 76.0% | 0.760 |
| Success rate gap (pp) | 4.7 pp | 4.742 |
| Top 1% review share | 79.4% | 0.794 |
| Top 10% review share | 97.5% | 0.975 |
| Gini (static) | 0.976 | 0.976 |
| Cumulative month share, no month on the axis (median over all game-months; check month by month in section 3) | 78.9% | 0.789 |
| Success rate (500+ games), no tag on the axis (equals Success rate) | 5.9% | 0.059 |


**Text only (no measure): numbers quoted in takeaways**

| item | display | raw |
|---|---|---|
| Median price | $2.99 | 2.990 |
| Share free | 15.8% | 0.158 |
| Median pct positive (games with 10+ reviews) | 81.2% | 0.812 |

Success rate gap (pp) = success rate of not self-published minus self-published games, in percentage points, games with 10+ reviews. It uses games[publishing_type], not a TRUE/FALSE test, because in DAX a blank is_self_published equals FALSE() and would pull the 635 blank games into the not-self-published group.


### 1b. Funnel value (Overview funnel)


**Funnel value by stage (disconnected funnel_stage table)**

| stage | funnel_value | percent_of_first_stage |
|---|---|---|
| All games | 114,003 | 100 |
| Games with 10+ reviews | 56,427 | 49.496 |
| Successful games | 3,320 | 2.912 |


### 1c. Games and reviews by review bucket (all games, no slicer)


**Share of games (bucket) and Share of reviews (bucket); shares are in percent**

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

**ATTENTION: buckets with fewer than 20 games (not merged, to be decided by the user): 1M+ (12).**

Decision for 1M+: kept as its own bucket (user decision, 2026-12-13); state n in the report.


## 2. Blank groups: games left out

Games with a blank is_self_published or a blank has_indie_tag are not in the helper table indie_group, so no blank group appears on the Indie vs Studio charts. The cumulative line still carries a visual-level filter on games[publishing_type] (blank unticked).


**Games left out**

| item | games_left_out | of_games |
|---|---|---|
| Self-published definition: is_self_published blank (not in indie_group) | 635 | 114,003 |
| Indie tag definition: has_indie_tag blank, untagged games (not in indie_group) | 30,749 | 114,003 |
| Cumulative line, all full-window games (is_self_published blank) | 253 | 30,236 |
| Cumulative line, headline population (10+ reviews in the 12 months; blank removed) | 193 | 21,512 |

Cumulative line population after the filter: 14,154 self-published and 7,165 not self-published games (step 4 reports 14,154 and 7,165).


## 3. Indie vs Studio: both definitions side by side


**Clustered columns: success rate and median reviews (10+ reviews) by definition and group (success_rate_pct is the first chart, median_reviews_10plus the second)**

| definition | group | games | ki_population_games | successful_games | success_rate_pct | median_reviews_10plus |
|---|---|---|---|---|---|---|
| Self-published definition | Indie | 86,160 | 39,101 | 1,744 | 4.460 | 46 |
| Self-published definition | Not indie | 27,208 | 16,898 | 1,555 | 9.202 | 129 |
| Indie tag definition | Indie | 48,532 | 33,229 | 1,659 | 4.993 | 55 |
| Indie tag definition | Not indie | 34,722 | 23,197 | 1,661 | 7.160 | 68 |


**Reference: is_self_published groups including the blank row (not charted)**

| group | games | median_reviews_10plus | successful_games | ki_population_games | success_rate_pct |
|---|---|---|---|---|---|
| blank | 635 | 53.500 | 21 | 428 | 4.907 |
| false | 27,208 | 129 | 1,555 | 16,898 | 9.202 |
| true | 86,160 | 46 | 1,744 | 39,101 | 4.460 |


**Cumulative month share: median per-game cumulative share of first-year reviews, games with 10+ reviews in the 12 months (the line chart; month 11 is 100% by construction)**

| month | all_games_reference | self_published | not_self_published |
|---|---|---|---|
| 0 | 0.385 | 0.382 | 0.394 |
| 1 | 0.493 | 0.496 | 0.490 |
| 2 | 0.571 | 0.574 | 0.567 |
| 3 | 0.635 | 0.636 | 0.631 |
| 4 | 0.692 | 0.696 | 0.688 |
| 5 | 0.746 | 0.750 | 0.738 |
| 6 | 0.799 | 0.800 | 0.790 |
| 7 | 0.843 | 0.846 | 0.839 |
| 8 | 0.889 | 0.893 | 0.886 |
| 9 | 0.930 | 0.932 | 0.928 |
| 10 | 0.970 | 0.971 | 0.969 |
| 11 | 1 | 1 | 1 |


**Reference: non-cumulative month share (step 4 curve; the old line, no longer charted)**

| month | all_games_reference | self_published | not_self_published |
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


## 4. Success rate by price band


**Overview column (games, all games) and What predicts success column (success_rate_pct)**

| price_band | games | ki_population_games | successful_games | success_rate_pct | highlight |
|---|---|---|---|---|---|
| Free | 17,958 | 7,425 | 468 | 6.303 |  |
| <$5 | 63,998 | 31,726 | 1,393 | 4.391 |  |
| $5-10 | 19,589 | 10,135 | 740 | 7.301 |  |
| $10-20 | 9,815 | 5,770 | 541 | 9.376 |  |
| $20-40 | 1,866 | 1,068 | 157 | 14.700 | teal |
| $40+ | 777 | 303 | 21 | 6.931 |  |

Highest success rate: **$20-40** (14.7%). This is the one bar to colour teal on the success-rate chart; all other bars are navy.


## 5. Success rate by release era (ki_population only)


**Success rate by release era (table under the price band column)**

| release_era | ki_population_games | successful_games | success_rate_pct |
|---|---|---|---|
| 2005-09 | 590 | 194 | 32.881 |
| 2010-14 | 2,734 | 565 | 20.666 |
| 2015-19 | 20,729 | 1,215 | 5.861 |
| 2020-25 | 32,374 | 1,346 | 4.158 |

release_era is not a Key Influencers explain-by field (owners are cumulative, the pre-2012 catalogue was curated and only surviving old games reach 10 or more reviews); it is shown as a table with the note: Older games have had more time to gather owners and were released into a curated store.


## 6. Genres and tags


**Scatter: top 15 genres by game count (x = games, y = success_rate_pct; a game counts under each of its genres)**

| genre | games | ki_population_games | successful_games | success_rate_pct |
|---|---|---|---|---|
| Indie | 80,457 | 40,438 | 1,967 | 4.864 |
| Casual | 50,099 | 21,752 | 731 | 3.361 |
| Action | 46,066 | 23,762 | 1,647 | 6.931 |
| Adventure | 45,037 | 23,875 | 1,402 | 5.872 |
| Simulation | 24,033 | 12,636 | 771 | 6.102 |
| Strategy | 22,323 | 11,574 | 797 | 6.886 |
| RPG | 20,948 | 10,929 | 804 | 7.357 |
| Free To Play | 12,170 | 4,253 | 331 | 7.783 |
| Early Access | 10,981 | 4,629 | 151 | 3.262 |
| Sports | 4,859 | 2,542 | 111 | 4.367 |
| Racing | 4,064 | 2,048 | 102 | 4.980 |
| Massively Multiplayer | 2,513 | 1,397 | 89 | 6.371 |
| Utilities | 1,076 | 525 | 25 | 4.762 |
| Design & Illustration | 580 | 335 | 15 | 4.478 |
| Animation & Modeling | 476 | 274 | 14 | 5.109 |


**Tag bar: top 15 tags by success rate among tags with 500+ games in ki_population, opinion tags excluded (tooltip: ki_population_games and games; rank_with_opinion_tags is the rank before the exclusion)**

| rank | tag | games | ki_population_games | successful_games | success_rate_pct | rank_with_opinion_tags |
|---|---|---|---|---|---|---|
| 1 | Moddable | 941 | 809 | 262 | 32.386 | 1 |
| 2 | Co-op | 5,229 | 4,261 | 800 | 18.775 | 4 |
| 3 | Online Co-Op | 3,193 | 2,630 | 468 | 17.795 | 5 |
| 4 | Multiplayer | 10,103 | 8,022 | 1,326 | 16.530 | 6 |
| 5 | Open World | 5,955 | 4,576 | 719 | 15.712 | 7 |
| 6 | Competitive | 1,038 | 875 | 129 | 14.743 | 8 |
| 7 | Turn-Based | 2,064 | 1,866 | 266 | 14.255 | 10 |
| 8 | Sandbox | 4,659 | 3,704 | 527 | 14.228 | 11 |
| 9 | Local Co-Op | 2,665 | 2,001 | 274 | 13.693 | 12 |
| 10 | Split Screen | 755 | 548 | 73 | 13.321 | 13 |
| 11 | RTS | 1,979 | 1,510 | 200 | 13.245 | 14 |
| 12 | Stealth | 2,273 | 1,673 | 218 | 13.030 | 15 |
| 13 | Gore | 4,217 | 3,262 | 417 | 12.784 | 16 |
| 14 | Fighting | 1,134 | 889 | 113 | 12.711 | 17 |
| 15 | Team-Based | 1,190 | 887 | 112 | 12.627 | 18 |

Tags with 500+ games in ki_population: 240 of 469 tags; 6 of them are opinion tags, leaving 234.


**Opinion tags flagged in game_tag[is_opinion_tag] (players apply them to games that already succeeded; decided). rank_among_500plus_tags is blank for tags below the 500-game threshold, which cannot reach the bar anyway**

| tag | games | ki_population_games | successful_games | success_rate_pct | rank_among_500plus_tags |
|---|---|---|---|---|---|
| Epic | 118 | 111 | 44 | 39.640 | n/a |
| Cult Classic | 290 | 279 | 85 | 30.466 | n/a |
| Classic | 1,375 | 1,311 | 377 | 28.757 | 2 |
| Great Soundtrack | 4,180 | 3,968 | 1,005 | 25.328 | 3 |
| Addictive | 410 | 345 | 68 | 19.710 | n/a |
| Beautiful | 670 | 580 | 84 | 14.483 | 9 |
| Replay Value | 2,370 | 2,041 | 246 | 12.053 | 27 |
| Memes | 1,682 | 1,438 | 173 | 12.031 | 28 |
| Funny | 9,856 | 7,230 | 797 | 11.024 | 46 |
| Masterpiece | 5 | 5 | 0 | 0 | n/a |

Moddable stays on the bar (decided) but partly reflects popularity, since mod communities form around successful games.


## 7. By release year


**Per release year (combo chart: releases and share_invisible_pct; top 1% line; median_pct_positive_pct is takeaway text only); matches reports/05_key_numbers.md**

| release_year | releases | median_pct_positive_pct | share_invisible_pct | success_rate_pct | top_1pct_share_pct | top_10pct_share_pct |
|---|---|---|---|---|---|---|
| 2005 | 7 | 85.185 | 0 | 42.857 | 38.748 | 38.748 |
| 2006 | 63 | 87.442 | 1.587 | 35.484 | 84.266 | 93.674 |
| 2007 | 85 | 85.894 | 0 | 50.588 | 66.028 | 87.547 |
| 2008 | 153 | 83.801 | 3.922 | 34.694 | 22.838 | 74.073 |
| 2009 | 308 | 82.353 | 6.169 | 25.952 | 57.693 | 87.509 |
| 2010 | 242 | 80.439 | 4.959 | 23.043 | 40.341 | 83.091 |
| 2011 | 252 | 77.401 | 1.190 | 29.317 | 62.627 | 86.782 |
| 2012 | 319 | 80.112 | 0.313 | 31.447 | 81.941 | 94.972 |
| 2013 | 458 | 79.133 | 3.493 | 30.769 | 58.108 | 88.997 |
| 2014 | 1,516 | 74.135 | 1.385 | 13.579 | 38.980 | 84.375 |
| 2015 | 2,497 | 73.554 | 4.485 | 8.889 | 72.085 | 93.870 |
| 2016 | 4,135 | 75.584 | 9.940 | 7.492 | 68.014 | 93.477 |
| 2017 | 5,915 | 75.212 | 21.792 | 5.015 | 77.286 | 96.171 |
| 2018 | 7,424 | 75.472 | 28.543 | 4.505 | 79.325 | 96.726 |
| 2019 | 7,235 | 79.645 | 35.190 | 5.396 | 71.394 | 95.813 |
| 2020 | 8,741 | 81.395 | 36.186 | 5.450 | 76.441 | 96.997 |
| 2021 | 10,376 | 82.521 | 45.981 | 4.996 | 72.576 | 96.723 |
| 2022 | 11,346 | 83.333 | 52.018 | 4.206 | 78.441 | 97.389 |
| 2023 | 13,272 | 85.185 | 57.022 | 3.945 | 76.384 | 97.223 |
| 2024 | 18,041 | 87.500 | 61.809 | 3.077 | 82.165 | 97.744 |
| 2025 | 21,618 | 89.855 | 85.415 | 3.045 | 87.823 | 99.276 |


**100% stacked column: share of each release year's games by review bucket (percent)**

| release_year | 0 | 1-9 | 10-99 | 100-999 | 1k-9.9k | 10k-99.9k | 100k-999k | 1M+ |
|---|---|---|---|---|---|---|---|---|
| 2005 | 0 | 0 | 14.286 | 14.286 | 42.857 | 28.571 | 0 | 0 |
| 2006 | 1.587 | 0 | 9.524 | 44.444 | 31.746 | 11.111 | 0 | 1.587 |
| 2007 | 0 | 0 | 8.235 | 29.412 | 45.882 | 14.118 | 1.176 | 1.176 |
| 2008 | 0.654 | 3.268 | 16.993 | 38.562 | 30.065 | 10.458 | 0 | 0 |
| 2009 | 4.545 | 1.623 | 16.234 | 44.156 | 24.675 | 8.117 | 0.649 | 0 |
| 2010 | 1.240 | 3.719 | 19.835 | 42.562 | 21.488 | 9.917 | 1.240 | 0 |
| 2011 | 0 | 1.190 | 11.508 | 40.873 | 30.952 | 14.286 | 0.794 | 0.397 |
| 2012 | 0 | 0.313 | 9.718 | 39.812 | 36.050 | 11.912 | 1.881 | 0.313 |
| 2013 | 3.275 | 0.218 | 6.114 | 37.991 | 37.118 | 12.227 | 2.838 | 0.218 |
| 2014 | 0.396 | 0.989 | 22.757 | 50.396 | 19.195 | 5.871 | 0.396 | 0 |
| 2015 | 0.481 | 4.005 | 36.524 | 41.049 | 13.616 | 3.604 | 0.641 | 0.080 |
| 2016 | 0.387 | 9.553 | 43.337 | 34.317 | 9.504 | 2.443 | 0.459 | 0 |
| 2017 | 1.606 | 20.186 | 45.917 | 23.652 | 6.661 | 1.606 | 0.355 | 0.017 |
| 2018 | 3.772 | 24.771 | 46.202 | 18.090 | 5.442 | 1.455 | 0.256 | 0.013 |
| 2019 | 7.892 | 27.298 | 40.539 | 16.282 | 6.303 | 1.410 | 0.276 | 0 |
| 2020 | 8.191 | 27.995 | 40.922 | 15.559 | 5.606 | 1.419 | 0.309 | 0 |
| 2021 | 17.733 | 28.248 | 36.054 | 12.153 | 4.481 | 1.185 | 0.145 | 0 |
| 2022 | 23.638 | 28.380 | 32.575 | 10.559 | 3.887 | 0.802 | 0.150 | 0.009 |
| 2023 | 26.989 | 30.033 | 28.504 | 10.044 | 3.466 | 0.889 | 0.075 | 0 |
| 2024 | 31.035 | 30.774 | 25.547 | 9.235 | 2.727 | 0.593 | 0.078 | 0.011 |
| 2025 | 72.851 | 12.564 | 9.515 | 3.756 | 1.082 | 0.199 | 0.032 | 0 |


## 8. Slicer spot checks (release-year range, pooled over the selected years)


**Release years 2015 to 2019**

| measure | display | raw |
|---|---|---|
| Game count | 27,206 | 27,206 |
| Total reviews | 55,778,091 | 55,778,091 |
| Share invisible | 23.8% | 0.238 |
| Successful games | 1,215 | 1,215 |
| KI population games | 20,729 | 20,729 |
| Success rate | 5.9% | 0.059 |
| Median reviews (10+ reviews) | 72 | 72 |
| Share self-published | 73.0% | 0.730 |
| Success rate gap (pp) | 3.2 pp | 3.201 |
| Top 1% review share | 74.9% | 0.749 |
| Top 10% review share | 95.7% | 0.957 |


**Text only, release years 2015 to 2019**

| item | display | raw |
|---|---|---|
| Median price | $2.24 | 2.240 |
| Share free | 15.1% | 0.151 |
| Median pct positive (games with 10+ reviews) | 76.2% | 0.762 |


**Share of games (bucket) and Share of reviews (bucket), release years 2015 to 2019**

| bucket | games | share_of_games_pct | total_reviews | share_of_reviews_pct | min_reviews | max_reviews |
|---|---|---|---|---|---|---|
| 0 | 974 | 3.580 | 0 | 0 | 0 | 0 |
| 1-9 | 5,503 | 20.227 | 24,967 | 0.045 | 1 | 9 |
| 10-99 | 11,783 | 43.310 | 440,012 | 0.789 | 10 | 99 |
| 100-999 | 6,364 | 23.392 | 2,067,683 | 3.707 | 100 | 999 |
| 1k-9.9k | 1,987 | 7.304 | 6,265,123 | 11.232 | 1,003 | 9,990 |
| 10k-99.9k | 496 | 1.823 | 14,454,682 | 25.915 | 10,001 | 99,922 |
| 100k-999k | 95 | 0.349 | 25,207,471 | 45.192 | 100,024 | 894,458 |
| 1M+ | 4 | 0.015 | 7,318,153 | 13.120 | 1,187,798 | 2,741,215 |


**Release years 2020 to 2025**

| measure | display | raw |
|---|---|---|
| Game count | 83,394 | 83,394 |
| Total reviews | 52,528,097 | 52,528,097 |
| Share invisible | 61.2% | 0.612 |
| Successful games | 1,346 | 1,346 |
| KI population games | 32,374 | 32,374 |
| Success rate | 4.2% | 0.042 |
| Median reviews (10+ reviews) | 43 | 43 |
| Share self-published | 78.0% | 0.780 |
| Success rate gap (pp) | 4.5 pp | 4.534 |
| Top 1% review share | 80.7% | 0.807 |
| Top 10% review share | 97.9% | 0.979 |


**Text only, release years 2020 to 2025**

| item | display | raw |
|---|---|---|
| Median price | $2.99 | 2.990 |
| Share free | 16.2% | 0.162 |
| Median pct positive (games with 10+ reviews) | 84.6% | 0.846 |


**Share of games (bucket) and Share of reviews (bucket), release years 2020 to 2025**

| bucket | games | share_of_games_pct | total_reviews | share_of_reviews_pct | min_reviews | max_reviews |
|---|---|---|---|---|---|---|
| 0 | 30,168 | 36.175 | 0 | 0 | 0 | 0 |
| 1-9 | 20,852 | 25.004 | 81,829 | 0.156 | 1 | 9 |
| 10-99 | 21,463 | 25.737 | 688,788 | 1.311 | 10 | 99 |
| 100-999 | 7,630 | 9.149 | 2,488,218 | 4.737 | 100 | 999 |
| 1k-9.9k | 2,582 | 3.096 | 8,082,109 | 15.386 | 1,001 | 9,985 |
| 10k-99.9k | 606 | 0.727 | 17,415,759 | 33.155 | 10,001 | 99,497 |
| 100k-999k | 90 | 0.108 | 20,546,984 | 39.116 | 102,337 | 994,979 |
| 1M+ | 3 | 0.004 | 3,224,410 | 6.138 | 1,017,635 | 1,150,098 |

Top 1% and top 10% review share are computed within the selected games (n = games in the selected range), not per year. They equal the per-year values in section 7 when one year is selected. The 500-game threshold of the tag bar is evaluated inside the selected years, so the tag list changes with the slicer.


## 9. Static visuals (do not follow the slicer; label: all games, 2005 to 2025)

| visual | expected |
|---|---|
| Gini card | 0.976 |
| Release multiple card (2025 / 2015) | 8.66x (21,618 / 2,497) |
| Overview funnel and price band column (no slicer on the page) | 114,003 > 56,427 > 3,320 |
