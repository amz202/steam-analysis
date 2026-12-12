
# Key numbers

Generated 2026-12-12 18:53. Numbers only, one neutral sentence per section. Source: output/*.parquet. Success rates are given twice: among games with >= 10 reviews, and among all games (is_success is false for games below the review threshold; this is the population Key Influencers sees).


## Overview

| games | total_reviews | median_price_all | median_price_paid | pct_free | pct_invisible | success_count | success_pct_of_10plus |
|---|---|---|---|---|---|---|---|
| 114,003 | 145,319,802 | 2.990 | 3.890 | 15.752 | 50.504 | 3,320 | 5.884 |

The games table holds 114,003 games released 2005 to 2025 and 145,319,802 reviews.


## Market over time


**Releases, median pct_positive (games with a value) and share invisible per release year**

| release_year | releases | median_pct_positive | pct_invisible |
|---|---|---|---|
| 2005 | 7 | 0.852 | 0 |
| 2006 | 63 | 0.874 | 1.587 |
| 2007 | 85 | 0.859 | 0 |
| 2008 | 153 | 0.838 | 3.922 |
| 2009 | 308 | 0.824 | 6.169 |
| 2010 | 242 | 0.804 | 4.959 |
| 2011 | 252 | 0.774 | 1.190 |
| 2012 | 319 | 0.801 | 0.313 |
| 2013 | 458 | 0.791 | 3.493 |
| 2014 | 1,516 | 0.741 | 1.385 |
| 2015 | 2,497 | 0.736 | 4.485 |
| 2016 | 4,135 | 0.756 | 9.940 |
| 2017 | 5,915 | 0.752 | 21.792 |
| 2018 | 7,424 | 0.755 | 28.543 |
| 2019 | 7,235 | 0.796 | 35.190 |
| 2020 | 8,741 | 0.814 | 36.186 |
| 2021 | 10,376 | 0.825 | 45.981 |
| 2022 | 11,346 | 0.833 | 52.018 |
| 2023 | 13,272 | 0.852 | 57.022 |
| 2024 | 18,041 | 0.875 | 61.809 |
| 2025 | 21,618 | 0.899 | 85.415 |

Releases grew from 2,497 in 2015 to 21,618 in 2025, a multiple of 8.66.


## Genres and tags


**Top 15 genres by game count (a game counts under each of its genres)**

| genre | games | median_owners_midpoint | median_pct_positive | success_rate_pct_10plus | success_rate_pct_all |
|---|---|---|---|---|---|
| Indie | 80,457 | 10,000 | 0.818 | 4.864 | 2.445 |
| Casual | 50,099 | 10,000 | 0.824 | 3.361 | 1.459 |
| Action | 46,066 | 10,000 | 0.800 | 6.931 | 3.575 |
| Adventure | 45,037 | 10,000 | 0.812 | 5.872 | 3.113 |
| Simulation | 24,033 | 10,000 | 0.773 | 6.102 | 3.208 |
| Strategy | 22,323 | 10,000 | 0.790 | 6.886 | 3.570 |
| RPG | 20,948 | 10,000 | 0.800 | 7.357 | 3.838 |
| Free To Play | 12,170 | 10,000 | 0.784 | 7.783 | 2.720 |
| Early Access | 10,981 | 10,000 | 0.769 | 3.262 | 1.375 |
| Sports | 4,859 | 10,000 | 0.775 | 4.367 | 2.284 |
| Racing | 4,064 | 10,000 | 0.781 | 4.980 | 2.510 |
| Massively Multiplayer | 2,513 | 10,000 | 0.667 | 6.371 | 3.542 |
| Utilities | 1,076 | 10,000 | 0.750 | 4.762 | 2.323 |
| Design & Illustration | 580 | 10,000 | 0.773 | 4.478 | 2.586 |
| Animation & Modeling | 476 | 10,000 | 0.760 | 5.109 | 2.941 |


**Top 20 tags by game count**

| tag | games | pct_of_all_games |
|---|---|---|
| Singleplayer | 50,288 | 44.111 |
| Indie | 48,532 | 42.571 |
| Action | 36,746 | 32.232 |
| Casual | 36,550 | 32.061 |
| Adventure | 35,144 | 30.827 |
| 2D | 26,802 | 23.510 |
| 3D | 17,999 | 15.788 |
| Simulation | 17,869 | 15.674 |
| Strategy | 17,819 | 15.630 |
| Puzzle | 16,349 | 14.341 |
| Atmospheric | 16,234 | 14.240 |
| RPG | 15,736 | 13.803 |
| Colorful | 14,276 | 12.522 |
| Pixel Graphics | 13,878 | 12.173 |
| Story Rich | 13,325 | 11.688 |
| Exploration | 13,224 | 11.600 |
| Cute | 12,682 | 11.124 |
| First-Person | 12,267 | 10.760 |
| Fantasy | 11,506 | 10.093 |
| Arcade | 11,493 | 10.081 |

33 distinct genres and 469 distinct tags are present.


## Indie vs studio


**Shares under each definition (null games are left out of the comparisons)**

| definition | true_games | false_games | null_games | true_share_pct_of_evaluated |
|---|---|---|---|---|
| is_self_published | 86,160 | 27,208 | 635 | 76 |
| has_indie_tag | 48,532 | 34,722 | 30,749 | 58.294 |


**Headline definition: self-published (true) vs not (false)**

| population | is_self_published | games | median_owners_midpoint | median_total_reviews | median_pct_positive | successes | success_rate_pct_10plus | success_rate_pct_all |
|---|---|---|---|---|---|---|---|---|
| all games with a value | true | 86,160 | 10,000 | 7 | 0.818 | 1,744 | 4.460 | 2.024 |
| all games with a value | false | 27,208 | 10,000 | 25 | 0.806 | 1,555 | 9.202 | 5.715 |
| games with >= 10 reviews | true | 39,101 | 10,000 | 46 | 0.818 | 1,744 | 4.460 | 4.460 |
| games with >= 10 reviews | false | 16,898 | 35,000 | 129 | 0.806 | 1,555 | 9.202 | 9.202 |


**Comparison definition: Indie tag (true) vs no Indie tag (false); untagged games left out**

| population | has_indie_tag | games | median_owners_midpoint | median_total_reviews | median_pct_positive | successes | success_rate_pct_10plus | success_rate_pct_all |
|---|---|---|---|---|---|---|---|---|
| all games with a value | true | 48,532 | 10,000 | 23 | 0.808 | 1,659 | 4.993 | 3.418 |
| all games with a value | false | 34,722 | 10,000 | 22 | 0.818 | 1,661 | 7.160 | 4.784 |
| games with >= 10 reviews | true | 33,229 | 10,000 | 55 | 0.808 | 1,659 | 4.993 | 4.993 |
| games with >= 10 reviews | false | 23,197 | 10,000 | 68 | 0.818 | 1,661 | 7.160 | 7.160 |


**2x2: Indie tag vs self-published (tagged games with a self-published value)**

| has_indie_tag | is_self_published | games |
|---|---|---|
| True | True | 37,552 |
| True | False | 10,654 |
| False | True | 23,935 |
| False | False | 10,601 |


**Agreement of the two definitions**

| games | agree | agreement_pct | indie_tag_not_self_published | self_published_not_indie_tag |
|---|---|---|---|---|
| 82,742 | 48,153 | 58.197 | 10,654 | 23,935 |


**Three versions side by side (recomputed from games.parquet and interim/top50_excluded_games.parquet)**

| version | population | is_self_published | games | median_owners_midpoint | median_total_reviews | median_pct_positive | successes | success_rate_pct_10plus | success_rate_pct_all |
|---|---|---|---|---|---|---|---|---|---|
| no exclusion | all games with a value | true | 86,160 | 10,000 | 7 | 0.818 | 1,744 | 4.460 | 2.024 |
| no exclusion | all games with a value | false | 27,208 | 10,000 | 25 | 0.806 | 1,555 | 9.202 | 5.715 |
| no exclusion | games with >= 10 reviews | true | 39,101 | 10,000 | 46 | 0.818 | 1,744 | 4.460 | 4.460 |
| no exclusion | games with >= 10 reviews | false | 16,898 | 35,000 | 129 | 0.806 | 1,555 | 9.202 | 9.202 |
| excluding top 50 publishers by owners (in-house AAA test) | all games with a value | true | 85,780 | 10,000 | 7 | 0.818 | 1,605 | 4.142 | 1.871 |
| excluding top 50 publishers by owners (in-house AAA test) | all games with a value | false | 25,583 | 10,000 | 21 | 0.803 | 953 | 6.192 | 3.725 |
| excluding top 50 publishers by owners (in-house AAA test) | games with >= 10 reviews | true | 38,748 | 10,000 | 45 | 0.818 | 1,605 | 4.142 | 4.142 |
| excluding top 50 publishers by owners (in-house AAA test) | games with >= 10 reviews | false | 15,390 | 10,000 | 102 | 0.803 | 953 | 6.192 | 6.192 |
| excluding top 50 publishers by distinct developers (publishing-house test) | all games with a value | true | 85,887 | 10,000 | 7 | 0.818 | 1,665 | 4.286 | 1.939 |
| excluding top 50 publishers by distinct developers (publishing-house test) | all games with a value | false | 22,492 | 10,000 | 18 | 0.807 | 1,052 | 8.007 | 4.677 |
| excluding top 50 publishers by distinct developers (publishing-house test) | games with >= 10 reviews | true | 38,843 | 10,000 | 45 | 0.818 | 1,665 | 4.286 | 4.286 |
| excluding top 50 publishers by distinct developers (publishing-house test) | games with >= 10 reviews | false | 13,139 | 10,000 | 103 | 0.807 | 1,052 | 8.007 | 8.007 |


**Games removed by each exclusion**

| exclusion | games_excluded | games_excluded_in_3b_report |
|---|---|---|
| owners | 2,008 | 2,008 |
| devs | 4,994 | 4,994 |

The recomputed three versions equal the step 3b report (games and success rates, games with >= 10 reviews).


## What predicts success

Univariate success rates only, to cross-check Key Influencers. Not a model; groups are not independent (a game counts once per genre).


**By price_band**

| price_band | games | games_10plus | successes | success_rate_pct_10plus | success_rate_pct_all |
|---|---|---|---|---|---|
| Free | 17,958 | 7,425 | 468 | 6.303 | 2.606 |
| <$5 | 63,998 | 31,726 | 1,393 | 4.391 | 2.177 |
| $5-10 | 19,589 | 10,135 | 740 | 7.301 | 3.778 |
| $10-20 | 9,815 | 5,770 | 541 | 9.376 | 5.512 |
| $20-40 | 1,866 | 1,068 | 157 | 14.700 | 8.414 |
| $40+ | 777 | 303 | 21 | 6.931 | 2.703 |


**By genre (top 15 by game count)**

| genre | games | games_10plus | successes | success_rate_pct_10plus | success_rate_pct_all |
|---|---|---|---|---|---|
| Indie | 80,457 | 40,438 | 1,967 | 4.864 | 2.445 |
| Casual | 50,099 | 21,752 | 731 | 3.361 | 1.459 |
| Action | 46,066 | 23,762 | 1,647 | 6.931 | 3.575 |
| Adventure | 45,037 | 23,875 | 1,402 | 5.872 | 3.113 |
| Simulation | 24,033 | 12,636 | 771 | 6.102 | 3.208 |
| Strategy | 22,323 | 11,574 | 797 | 6.886 | 3.570 |
| RPG | 20,948 | 10,929 | 804 | 7.357 | 3.838 |
| Free To Play | 12,170 | 4,253 | 331 | 7.783 | 2.720 |
| Early Access | 10,981 | 4,629 | 151 | 3.262 | 1.375 |
| Sports | 4,859 | 2,542 | 111 | 4.367 | 2.284 |
| Racing | 4,064 | 2,048 | 102 | 4.980 | 2.510 |
| Massively Multiplayer | 2,513 | 1,397 | 89 | 6.371 | 3.542 |
| Utilities | 1,076 | 525 | 25 | 4.762 | 2.323 |
| Design & Illustration | 580 | 335 | 15 | 4.478 | 2.586 |
| Animation & Modeling | 476 | 274 | 14 | 5.109 | 2.941 |


**By platform count (windows + mac + linux)**

| platform_count | games | games_10plus | successes | success_rate_pct_10plus | success_rate_pct_all |
|---|---|---|---|---|---|
| 1 | 88,394 | 41,342 | 1,936 | 4.683 | 2.190 |
| 2 | 14,347 | 8,005 | 622 | 7.770 | 4.335 |
| 3 | 11,262 | 7,080 | 762 | 10.763 | 6.766 |


**By language_count band**

| language_count_band | games | games_10plus | successes | success_rate_pct_10plus | success_rate_pct_all |
|---|---|---|---|---|---|
| 0 (none listed) | 100 | 43 | 0 | 0 | 0 |
| 1 | 59,679 | 25,287 | 687 | 2.717 | 1.151 |
| 2-5 | 27,888 | 15,033 | 573 | 3.812 | 2.055 |
| 6-10 | 12,956 | 8,762 | 900 | 10.272 | 6.947 |
| 11+ | 13,380 | 7,302 | 1,160 | 15.886 | 8.670 |


**By is_self_published**

| is_self_published | games | games_10plus | successes | success_rate_pct_10plus | success_rate_pct_all |
|---|---|---|---|---|---|
| false | 27,208 | 16,898 | 1,555 | 9.202 | 5.715 |
| true | 86,160 | 39,101 | 1,744 | 4.460 | 2.024 |
| n/a | 635 | 428 | 21 | 4.907 | 3.307 |


**By has_indie_tag**

| has_indie_tag | games | games_10plus | successes | success_rate_pct_10plus | success_rate_pct_all |
|---|---|---|---|---|---|
| false | 34,722 | 23,197 | 1,661 | 7.160 | 4.784 |
| true | 48,532 | 33,229 | 1,659 | 4.993 | 3.418 |
| n/a | 30,749 | 1 | 0 | 0 | 0 |


**By release_year**

| release_year | games | games_10plus | successes | success_rate_pct_10plus | success_rate_pct_all |
|---|---|---|---|---|---|
| 2005 | 7 | 7 | 3 | 42.857 | 42.857 |
| 2006 | 63 | 62 | 22 | 35.484 | 34.921 |
| 2007 | 85 | 85 | 43 | 50.588 | 50.588 |
| 2008 | 153 | 147 | 51 | 34.694 | 33.333 |
| 2009 | 308 | 289 | 75 | 25.952 | 24.351 |
| 2010 | 242 | 230 | 53 | 23.043 | 21.901 |
| 2011 | 252 | 249 | 73 | 29.317 | 28.968 |
| 2012 | 319 | 318 | 100 | 31.447 | 31.348 |
| 2013 | 458 | 442 | 136 | 30.769 | 29.694 |
| 2014 | 1,516 | 1,495 | 203 | 13.579 | 13.391 |
| 2015 | 2,497 | 2,385 | 212 | 8.889 | 8.490 |
| 2016 | 4,135 | 3,724 | 279 | 7.492 | 6.747 |
| 2017 | 5,915 | 4,626 | 232 | 5.015 | 3.922 |
| 2018 | 7,424 | 5,305 | 239 | 4.505 | 3.219 |
| 2019 | 7,235 | 4,689 | 253 | 5.396 | 3.497 |
| 2020 | 8,741 | 5,578 | 304 | 5.450 | 3.478 |
| 2021 | 10,376 | 5,605 | 280 | 4.996 | 2.699 |
| 2022 | 11,346 | 5,444 | 229 | 4.206 | 2.018 |
| 2023 | 13,272 | 5,704 | 225 | 3.945 | 1.695 |
| 2024 | 18,041 | 6,890 | 212 | 3.077 | 1.175 |
| 2025 | 21,618 | 3,153 | 96 | 3.045 | 0.444 |


## Long tail


**Share of all reviews held by the top share of games (ranked by games.total_reviews, all games)**

| top_share_of_games | games | share_of_all_reviews |
|---|---|---|
| 1% | 1,141 | 0.794 |
| 5% | 5,701 | 0.944 |
| 10% | 11,401 | 0.975 |
| 20% | 22,801 | 0.991 |


**Concentration**

| games | games_below_10_reviews | pct_below_10_reviews | games_with_0_reviews | pct_with_0_reviews | gini_all_games | gini_games_10plus_reviews |
|---|---|---|---|---|---|---|
| 114,003 | 57,576 | 50.504 | 31,182 | 27.352 | 0.976 | 0.953 |


**Concentration within each release year (top share = ceil(share x games that year))**

| release_year | games | reviews | top_1pct_share | top_10pct_share |
|---|---|---|---|---|
| 2005 | 7 | 40,020 | 0.387 | 0.387 |
| 2006 | 63 | 1,376,252 | 0.843 | 0.937 |
| 2007 | 85 | 1,759,064 | 0.660 | 0.875 |
| 2008 | 153 | 651,650 | 0.228 | 0.741 |
| 2009 | 308 | 2,106,528 | 0.577 | 0.875 |
| 2010 | 242 | 1,483,269 | 0.403 | 0.831 |
| 2011 | 252 | 3,449,401 | 0.626 | 0.868 |
| 2012 | 319 | 12,214,265 | 0.819 | 0.950 |
| 2013 | 458 | 8,695,804 | 0.581 | 0.890 |
| 2014 | 1,516 | 5,237,361 | 0.390 | 0.844 |
| 2015 | 2,497 | 11,917,834 | 0.721 | 0.939 |
| 2016 | 4,135 | 10,272,714 | 0.680 | 0.935 |
| 2017 | 5,915 | 12,564,782 | 0.773 | 0.962 |
| 2018 | 7,424 | 12,076,572 | 0.793 | 0.967 |
| 2019 | 7,235 | 8,946,189 | 0.714 | 0.958 |
| 2020 | 8,741 | 13,545,330 | 0.764 | 0.970 |
| 2021 | 10,376 | 8,742,078 | 0.726 | 0.967 |
| 2022 | 11,346 | 8,594,240 | 0.784 | 0.974 |
| 2023 | 13,272 | 8,128,902 | 0.764 | 0.972 |
| 2024 | 18,041 | 10,081,225 | 0.822 | 0.977 |
| 2025 | 21,618 | 3,436,322 | 0.878 | 0.993 |

Newer games have had less time to collect reviews, so part of the rise in concentration by release year reflects game age, not only a market shift.

The top 1% of games hold 79.4% and the top 10% hold 97.5% of all reviews; the Gini coefficient is 0.976.


## Launch decay


### Games with >= 10 reviews in the 12-month window (headline)


**Games in population**

| all games | self-published | not self-published |
|---|---|---|
| 21,512 | 14,154 | 7,165 |


**Normalized curve: median per-game share of window reviews in each month index**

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


### All full-window games


**Games in population**

| all games | self-published | not self-published |
|---|---|---|
| 30,236 | 20,494 | 9,489 |


**Normalized curve: median per-game share of window reviews in each month index**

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


**Share of first-year reviews landing in month 0**

| scope | population | month0_reviews | window_reviews | pooled_share_in_month_0 | median_per_game_share_in_month_0 |
|---|---|---|---|---|---|
| Games with >= 10 reviews in the 12-month window | all games | 3,859,318 | 10,615,986 | 0.364 | 0.385 |
| Games with >= 10 reviews in the 12-month window | self-published | 1,945,549 | 5,410,243 | 0.360 | 0.382 |
| Games with >= 10 reviews in the 12-month window | not self-published | 1,904,678 | 5,179,254 | 0.368 | 0.394 |
| All full-window games | all games | 3,878,464 | 10,659,129 | 0.364 | 0.400 |
| All full-window games | self-published | 1,960,286 | 5,442,299 | 0.360 | 0.400 |
| All full-window games | not self-published | 1,908,961 | 5,190,046 | 0.368 | 0.391 |

Month 0 holds 36.4% of first-year reviews pooled and a median of 38.5% per game (games with >= 10 reviews in the 12-month window).


**Not self-published games with the most reviews in month 8 of their window**

| app_id | name | reviews_in_month_8 |
|---|---|---|
| 1599340 | Lost Ark | 91,989 |
| 578080 | PUBG: BATTLEGROUNDS | 9,364 |
| 782330 | DOOM Eternal | 8,063 |
| 397540 | Borderlands 3 | 7,839 |
| 1426210 | It Takes Two | 7,384 |

Mean month 8 reviews, not self-published full-window games (9,489 games): 40.414 with and 30.723 without Lost Ark (app_id 1599340, 91,989 reviews in month 8).


## Boxleiter robustness checks

Check only, not truth. Boxleiter owners are total_reviews x 30 (low) and x 50 (high), so a Boxleiter ranking is a review-count ranking. Cut-offs for the verdicts: Jaccard >= 0.7 (borderline when within 0.01 below it), Spearman >= 0.9; for the indie gap the direction must be the same under all three measures (equal medians count as inconclusive).


### 3a. Indie gap, games with >= 10 reviews


**Median owners, self-published vs not**

| version | measure | median_self_published | median_not_self_published | difference_not_minus_self | ratio_not_over_self | direction |
|---|---|---|---|---|---|---|
| no exclusion | midpoint | 10,000 | 35,000 | 25,000 | 3.500 | not self-published higher |
| no exclusion | Boxleiter low (x30) | 1,380 | 3,870 | 2,490 | 2.804 | not self-published higher |
| no exclusion | Boxleiter high (x50) | 2,300 | 6,450 | 4,150 | 2.804 | not self-published higher |
| excluding top 50 publishers by owners (in-house AAA test) | midpoint | 10,000 | 10,000 | 0 | 1 | equal |
| excluding top 50 publishers by owners (in-house AAA test) | Boxleiter low (x30) | 1,350 | 3,060 | 1,710 | 2.267 | not self-published higher |
| excluding top 50 publishers by owners (in-house AAA test) | Boxleiter high (x50) | 2,250 | 5,100 | 2,850 | 2.267 | not self-published higher |
| excluding top 50 publishers by distinct developers (publishing-house test) | midpoint | 10,000 | 10,000 | 0 | 1 | equal |
| excluding top 50 publishers by distinct developers (publishing-house test) | Boxleiter low (x30) | 1,350 | 3,090 | 1,740 | 2.289 | not self-published higher |
| excluding top 50 publishers by distinct developers (publishing-house test) | Boxleiter high (x50) | 2,250 | 5,150 | 2,900 | 2.289 | not self-published higher |

In the two exclusion versions the midpoint medians tie because of bracket coarseness (both medians sit in the 0 - 20000 bracket, midpoint 10,000), while Boxleiter and success rates still show the gap (Boxleiter low ratios 2.27, 2.29; success rate self-published vs not, games with >= 10 reviews: 4.14% vs 6.19%; 4.29% vs 8.01%).


### 3b. Success set

Bracket set size N = 5,228 games with >= 10 reviews and bracket lower bound >= 200,000 (9.265% of 56,427). Boxleiter set = games with >= 10 reviews with owners_boxleiter_low >= 51,810 (the N-th largest value). 1 games are tied at that value and all are included, so the Boxleiter set has 5,228 games (9.265%). Low and high rank identically, so one set is shown for both.


**Overlap with the bracket-based set**

| set | bracket_set_size | boxleiter_set_size | both | only_bracket | only_boxleiter | jaccard |
|---|---|---|---|---|---|---|
| top owners set (before pct_positive) | 5,228 | 5,228 | 4,028 | 1,200 | 1,200 | 0.627 |
| success set (with pct_positive >= 0.80) | 3,320 | 3,758 | 2,908 | 412 | 850 | 0.697 |

2,908 of 3,320 bracket successes (87.6%) are also successes under Boxleiter.


### 3c. Genre ranking by total owners


**Spearman rank correlation, midpoint vs Boxleiter low**

| population | genres | spearman |
|---|---|---|
| all genres, all games | 33 | 0.996 |
| top 15 genres by game count, all games | 15 | 0.989 |
| all genres, games with >= 10 reviews | 28 | 0.994 |


**Top 10 genres by total owners, all games**

| rank | genre_by_midpoint | owners_midpoint_total | genre_by_boxleiter_low | owners_boxleiter_low_total |
|---|---|---|---|---|
| 1 | Action | 6,755,310,000 | Action | 2,972,528,130 |
| 2 | Indie | 4,726,515,000 | Adventure | 1,790,379,060 |
| 3 | Adventure | 4,496,845,000 | Indie | 1,721,003,250 |
| 4 | RPG | 2,835,810,000 | RPG | 1,156,441,020 |
| 5 | Free To Play | 2,496,410,000 | Free To Play | 969,948,750 |
| 6 | Strategy | 2,246,525,000 | Simulation | 884,728,500 |
| 7 | Simulation | 2,062,125,000 | Strategy | 754,890,180 |
| 8 | Casual | 2,049,625,000 | Casual | 596,948,670 |
| 9 | Massively Multiplayer | 1,271,325,000 | Massively Multiplayer | 437,188,290 |
| 10 | Early Access | 637,750,000 | Early Access | 231,799,380 |


### Verdicts

| check | version | measure | verdict |
|---|---|---|---|
| 3a indie gap (games >= 10 reviews) | no exclusion | direction under midpoint, Boxleiter low, Boxleiter high | robust |
| 3a indie gap (games >= 10 reviews) | excluding top 50 publishers by owners (in-house AAA test) | direction under midpoint, Boxleiter low, Boxleiter high | inconclusive |
| 3a indie gap (games >= 10 reviews) | excluding top 50 publishers by distinct developers (publishing-house test) | direction under midpoint, Boxleiter low, Boxleiter high | inconclusive |
| 3b success set | success set vs is_success | Jaccard vs cut-off 0.7 | borderline (Jaccard 0.697) |
| 3c genre ranking | all genres, all games | Spearman 0.996 | robust |
| 3c genre ranking | top 15 genres by game count, all games | Spearman 0.989 | robust |
| 3c genre ranking | all genres, games with >= 10 reviews | Spearman 0.994 | robust |


## Integrity checks

| check | result |
|---|---|
| calendar has 7,670 rows (2005-01-01 to 2025-12-31) | pass |
| calendar covers every games.release_date | pass |
| calendar.date is unique | pass |
| long_tail rows = games rows | pass |
| long_tail app_id exists in games and is unique | pass |
| long_tail review_rank is exactly 1..N | pass |
| long_tail cum_review_share is non-decreasing and ends at 1 | pass |
| games.app_id is unique | pass |
| game_genre app_ids exist in games | pass |
| game_tag app_ids exist in games | pass |
| rec_summary app_ids exist in games | pass |
| review_velocity app_ids exist in games | pass |
| rec_summary.app_id is unique | pass |
| top-50 exclusion sets reproduce the 3b game counts | pass |
| recomputed 3b versions equal the 3b report | pass |


## Runtime

0.8 s; peak resident memory 0.31 GB.
