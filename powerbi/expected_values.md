# Expected values for the Power BI measures

Generated 2026-12-12 22:17 by scripts/06_powerbi_prep.py from powerbi/data/*.parquet with DuckDB. Compare each Power BI value with the Display column (Power BI rounds with the measure format; the Raw column is the unrounded value). Percent columns ending in _pct are shown as percent numbers, so 4.460 means 4.460%.


## 1. No filters, every measure


**Measure values with no filter and no slicer**

| measure | display | raw |
|---|---|---|
| Game count | 114,003 | 114,003 |
| Total reviews | 145,319,802 | 145,319,802 |
| Median price | $2.99 | 2.990 |
| Share free | 15.8% | 0.158 |
| Share invisible | 50.5% | 0.505 |
| Successful games | 3,320 | 3,320 |
| KI population games | 56,427 | 56,427 |
| Success rate | 5.9% | 0.059 |
| Release multiple 2015 to 2025 (static) | 8.66x | 8.658 |
| Median pct positive | 81.2% | 0.812 |
| Median owners | 10,000 | 10,000 |
| Median reviews | 9 | 9 |
| Median owners (10+ reviews) | 10,000 | 10,000 |
| Median reviews (10+ reviews) | 59 | 59 |
| Share self-published | 76.0% | 0.760 |
| Top 1% review share | 79.4% | 0.794 |
| Top 10% review share | 97.5% | 0.975 |
| Gini (static) | 0.976 | 0.976 |
| Velocity month share, month 0, all games reference (incl. blank is_self_published) | 38.5% | 0.385 |

Median owners (all games) is 10,000 for every group because half of all games sit in the 0 - 20000 owners bracket; this is not an error. The (10+ reviews) variants restrict to games with 10 or more reviews.


## 2. Blank filters: games removed

The Indie comparison cards and the velocity line carry a visual-level filter that drops blank values, so no blank series or card appears. Games removed by those filters:


**Games removed by the blank filters**

| visual | games_removed | of_games |
|---|---|---|
| Self-published comparison cards (is_self_published blank) | 635 | 114,003 |
| Indie tag comparison cards (has_indie_tag blank, untagged games) | 30,749 | 114,003 |
| Velocity line, all full-window games (is_self_published blank) | 253 | 30,236 |
| Velocity line, headline population (10+ reviews in the 12 months; blank removed) | 193 | 21,512 |

Velocity line population after the filter: 14,154 self-published and 7,165 not self-published games (step 4 reports 14,154 and 7,165).


## 3. Self-published (visual-level filter keeps True and False; the blank row is shown for reference only)


**Comparison cards, self-published vs not**

| group | games | median_owners | median_reviews | median_owners_10plus | median_reviews_10plus | median_pct_positive_pct | successful_games | ki_population_games | success_rate_pct |
|---|---|---|---|---|---|---|---|---|---|
| blank | 635 | 10,000 | 25 | 10,000 | 53.500 | 71.429 | 21 | 428 | 4.907 |
| false | 27,208 | 10,000 | 25 | 35,000 | 129 | 80.556 | 1,555 | 16,898 | 9.202 |
| true | 86,160 | 10,000 | 7 | 10,000 | 46 | 81.818 | 1,744 | 39,101 | 4.460 |

Cards on the page use the (10+ reviews) medians (median_owners_10plus, median_reviews_10plus) and the success rate (ki_population_games is its denominator).


**Velocity month share (median per-game share of window reviews), games with 10+ reviews in the 12 months**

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


## 4. Indie tag (visual-level filter keeps True and False; untagged games are blank)


**Comparison cards, Indie tag vs no Indie tag**

| group | games | median_owners | median_reviews | median_owners_10plus | median_reviews_10plus | median_pct_positive_pct | successful_games | ki_population_games | success_rate_pct |
|---|---|---|---|---|---|---|---|---|---|
| blank | 30,749 | 10,000 | 0 | 350,000 | 1,591 | 64.425 | 0 | 1 | 0 |
| false | 34,722 | 10,000 | 22 | 10,000 | 68 | 81.818 | 1,661 | 23,197 | 7.160 |
| true | 48,532 | 10,000 | 23 | 10,000 | 55 | 80.802 | 1,659 | 33,229 | 4.993 |


## 5. Success rate by price band


**Success rate by price band (bar chart)**

| price_band | games | ki_population_games | successful_games | success_rate_pct | highlight |
|---|---|---|---|---|---|
| Free | 17,958 | 7,425 | 468 | 6.303 |  |
| <$5 | 63,998 | 31,726 | 1,393 | 4.391 |  |
| $5-10 | 19,589 | 10,135 | 740 | 7.301 |  |
| $10-20 | 9,815 | 5,770 | 541 | 9.376 |  |
| $20-40 | 1,866 | 1,068 | 157 | 14.700 | teal |
| $40+ | 777 | 303 | 21 | 6.931 |  |

Highest success rate: **$20-40** (14.7%). This is the one bar to colour teal; all other bars are navy.


## 5b. Success rate by release era (ki_population only)


**Success rate by release era (table under the price band bar)**

| release_era | ki_population_games | successful_games | success_rate_pct |
|---|---|---|---|
| 2005-09 | 590 | 194 | 32.881 |
| 2010-14 | 2,734 | 565 | 20.666 |
| 2015-19 | 20,729 | 1,215 | 5.861 |
| 2020-25 | 32,374 | 1,346 | 4.158 |

release_era is not a Key Influencers explain-by field (owners are cumulative, the pre-2012 catalogue was curated and only surviving old games reach 10 or more reviews); it is shown as a table with the note: Older games have had more time to gather owners and were released into a curated store.


## 6. Genres and tags


**Top 15 genres by game count (bar and matrix; a game counts under each of its genres)**

| genre | games | median_owners | median_owners_10plus | median_pct_positive_pct | success_rate_pct |
|---|---|---|---|---|---|
| Indie | 80,457 | 10,000 | 10,000 | 81.818 | 4.864 |
| Casual | 50,099 | 10,000 | 10,000 | 82.353 | 3.361 |
| Action | 46,066 | 10,000 | 10,000 | 80 | 6.931 |
| Adventure | 45,037 | 10,000 | 10,000 | 81.250 | 5.872 |
| Simulation | 24,033 | 10,000 | 10,000 | 77.306 | 6.102 |
| Strategy | 22,323 | 10,000 | 10,000 | 79.048 | 6.886 |
| RPG | 20,948 | 10,000 | 10,000 | 80 | 7.357 |
| Free To Play | 12,170 | 10,000 | 35,000 | 78.355 | 7.783 |
| Early Access | 10,981 | 10,000 | 10,000 | 76.923 | 3.262 |
| Sports | 4,859 | 10,000 | 10,000 | 77.495 | 4.367 |
| Racing | 4,064 | 10,000 | 10,000 | 78.125 | 4.980 |
| Massively Multiplayer | 2,513 | 10,000 | 35,000 | 66.667 | 6.371 |
| Utilities | 1,076 | 10,000 | 10,000 | 75 | 4.762 |
| Design & Illustration | 580 | 10,000 | 10,000 | 77.273 | 4.478 |
| Animation & Modeling | 476 | 10,000 | 10,000 | 76.007 | 5.109 |


**Top 20 tags by game count**

| tag | games |
|---|---|
| Singleplayer | 50,288 |
| Indie | 48,532 |
| Action | 36,746 |
| Casual | 36,550 |
| Adventure | 35,144 |
| 2D | 26,802 |
| 3D | 17,999 |
| Simulation | 17,869 |
| Strategy | 17,819 |
| Puzzle | 16,349 |
| Atmospheric | 16,234 |
| RPG | 15,736 |
| Colorful | 14,276 |
| Pixel Graphics | 13,878 |
| Story Rich | 13,325 |
| Exploration | 13,224 |
| Cute | 12,682 |
| First-Person | 12,267 |
| Fantasy | 11,506 |
| Arcade | 11,493 |


## 7. By release year


**Per release year (releases chart, market line, top 1% line); matches reports/05_key_numbers.md**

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


## 8. Slicer spot checks (release-year range, pooled over the selected years)


**Release years 2015 to 2019**

| measure | display | raw |
|---|---|---|
| Game count | 27,206 | 27,206 |
| Total reviews | 55,778,091 | 55,778,091 |
| Median price | $2.24 | 2.240 |
| Share free | 15.1% | 0.151 |
| Share invisible | 23.8% | 0.238 |
| Successful games | 1,215 | 1,215 |
| KI population games | 20,729 | 20,729 |
| Success rate | 5.9% | 0.059 |
| Median pct positive | 76.2% | 0.762 |
| Median owners | 10,000 | 10,000 |
| Median reviews | 37 | 37 |
| Median owners (10+ reviews) | 10,000 | 10,000 |
| Median reviews (10+ reviews) | 72 | 72 |
| Share self-published | 73.0% | 0.730 |
| Top 1% review share | 74.9% | 0.749 |
| Top 10% review share | 95.7% | 0.957 |


**Release years 2020 to 2025**

| measure | display | raw |
|---|---|---|
| Game count | 83,394 | 83,394 |
| Total reviews | 52,528,097 | 52,528,097 |
| Median price | $2.99 | 2.990 |
| Share free | 16.2% | 0.162 |
| Share invisible | 61.2% | 0.612 |
| Successful games | 1,346 | 1,346 |
| KI population games | 32,374 | 32,374 |
| Success rate | 4.2% | 0.042 |
| Median pct positive | 84.6% | 0.846 |
| Median owners | 10,000 | 10,000 |
| Median reviews | 4 | 4 |
| Median owners (10+ reviews) | 10,000 | 10,000 |
| Median reviews (10+ reviews) | 43 | 43 |
| Share self-published | 78.0% | 0.780 |
| Top 1% review share | 80.7% | 0.807 |
| Top 10% review share | 97.9% | 0.979 |

Top 1% and top 10% review share are computed within the selected games (n = games in the selected range), not per year. They equal the per-year values in section 7 when one year is selected.


## 9. Static visuals (do not follow the slicer; label: all games, 2005 to 2025)

| visual | expected |
|---|---|
| Gini card | 0.976 |
| Release multiple card (2025 / 2015) | 8.66x (21,618 / 2,497) |
| Pareto curve, top 1% of games | 79.4% |
| Pareto curve, top 10% of games | 97.5% |
