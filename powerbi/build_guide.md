# Build guide: Steam dashboard in Power BI Desktop

Assumes no Power BI knowledge. Work in order. Everything that needs thinking is already prepared: data, measures, theme,
expected values. On the laptop you load, paste, place visuals and format them.

Open these files next to Power BI: this guide, `model_setup.md`, `m_queries.md`, `expected_values.md`. The mockups in
`mockups/` show what each page should look like.

## 0. Time budget (180 minutes)

| section | minutes |
|---|---|
| 1 Install check, 2 theme | 10 |
| 3 Load data (parameter, 6 tables) | 20 |
| 4 Relationships and model settings | 15 |
| 5 Paste measures, 6 verify against expected values | 20 |
| 7.1 Overview | 10 |
| 7.2 Market over time | 12 |
| 7.3 Genres and tags (includes the slicer) | 20 |
| 7.4 Indie vs Studio | 25 |
| 7.5 What predicts success | 20 |
| 7.6 Long tail | 15 |
| 8 Sync the slicer | 8 |
| 9 Final check and save | 5 |
| Total | 180 |

Time left over (the laptop session is 3 to 4 hours): polish, extra checks, export of page images. If a section runs
over, skip optional items marked "optional" and move on; the page order is the priority order.

Rules used on every page (decided):

- One main colour (navy #1F3A5F) for all bars, lines and columns. Grey (#9AA0A6) for the comparison series. Teal
  (#3F8F8A) only to highlight one bar or one point. No other colours.
- A visual that uses a (10+ reviews) measure says "games with 10+ reviews" in its title or subtitle.
- A visual the slicer cannot change says "all games, 2005 to 2025" in its title or subtitle.
- The title and subtitle texts below are exact. Type them as written.

## 1. Install check (3 min)

1. Open Power BI Desktop. File > Account (or Help > About): note the version. It should be from 2025 or later.
2. Needed: the TMDL view (left bar, a `{ }`-like icon, below Model view). If it is missing: File > Options and settings
   > Options > Preview features > tick "TMDL view" > OK > restart Power BI. If it is still missing, skip it and use
   `measures.dax` (section 5, option B).
3. Needed: the visuals Card, Clustered column chart, Clustered bar chart, Line chart, Matrix, Slicer, Key influencers.
   All are in the Visualizations pane by default.
4. Windows display scaling can make the canvas look different; sizes in this guide are canvas pixels, not screen pixels.

## 2. Import the theme (2 min)

1. Open a new blank report. View tab > Themes dropdown (arrow) > Browse for themes > select `powerbi/theme.json` > Open.
2. Expected: "Theme imported". Colours in any visual's colour picker should start with navy and grey.
3. If an error such as "The file is not a valid theme" appears: open the file in Notepad and check that it is the original
   (starts with `{ "name": "Steam Minimal Navy"`). Re-copy it from the USB stick. As a last resort skip the theme and set
   colours by hand using the values in the rules above; the guide gives explicit colours where it matters.
4. Page size: View > Page view stays "Fit to page". Format the page (click empty canvas > Format > Canvas settings): Type
   16:9, so the canvas is 1280 x 720. Keep it for every page.

## 3. Load the data (20 min)

Follow `model_setup.md` sections A to D: options, the parameter DataFolder, one Blank Query per table with the code from
`m_queries.md`, Close & Apply. Default is Parquet; use CSV if Parquet gives an error.

Check: the Data pane (right side) lists games, game_genre, game_tag, review_velocity, calendar, pareto_curve. Open Table view
(second icon on the left) and check the row counts at the bottom: games 114,003, game_genre 328,415, game_tag 1,178,643,
review_velocity 362,832, calendar 7,670, pareto_curve 1,001.

## 4. Relationships and model settings (15 min)

Follow `model_setup.md` sections E to J: four relationships (two of them with cross-filter direction Both), mark the
calendar as date table, sort-by-column, "Don't summarize", hide helper columns, check data types. pareto_curve stays
without any relationship.

Check in Model view: games sits in the middle with lines to calendar, review_velocity, game_genre and game_tag;
pareto_curve is alone.

## 5. Paste the measures (10 min)

### Option A: TMDL view

1. Click the TMDL view icon (left bar).
2. Open `measures.tmdl` in Notepad, select all, copy.
3. In the TMDL view: Ctrl+A in the script pane, paste, click Apply (top left, or Ctrl+Enter).
4. Expected: the table `_Measures` with 19 measures appears in the Data pane with a calculator icon. If an error appears
   ("Unexpected token", "Cannot find table"), read the line number, fix the obvious indentation (TMDL uses tabs) or use
   option B. A "table games not found" error means a table is named differently: the six table names must be exact.
5. Back in Report view: the measures sit in display folders "1 Overview" to "6 Long tail".

### Option B: manual entry (measures.dax)

1. Home > Enter data > name the table `_Measures` > Load (the empty table is fine).
2. For every block in `measures.dax`: Home > New measure, paste the DAX, Enter. Set Measure tools > Home table `_Measures`,
   the Format and (Model view > Properties) the Display folder as given in the comments.

Measures (19): Game count, Total reviews, Median price, Share free, Share invisible, Successful games, Median pct positive,
Release multiple 2015 to 2025, Median owners, Median reviews, Median owners (10+ reviews), Median reviews (10+ reviews),
Share self-published, Velocity month share, KI population games, Success rate, Top 1% review share, Top 10% review share,
Gini (static).

## 6. Verify against expected values (10 min)

1. Add a page named `Check` (the + at the bottom). Add a Table visual (Visualizations > Table).
2. In the Data pane, expand `_Measures` and tick all 19 measures: they go into Columns/Values and the table shows one row.
3. Compare each value with `expected_values.md`, section 1 "No filters, every measure" (Display column). Examples:
   Game count 114,003; Total reviews 145,319,802; Median price $2.99; Share free 15.8%; Share invisible 50.5%;
   Successful games 3,320; Success rate 5.9%; Release multiple 8.66x; Gini 0.976; Top 1% review share 79.4%;
   Top 10% review share 97.5%.
4. Velocity month share shows the median over all months together, not a month curve; it is checked in section 7.4.
5. All values equal: continue. A mismatch: see Troubleshooting before building pages (a wrong model gives wrong visuals).
6. Keep this page until the end, then delete it or hide it (right-click the page tab > Hide page).

## 7. Pages

How to place a visual: click it, then Format visual (paint roller) > General > Properties: Size (Width, Height) and
Position (Horizontal, Vertical). Position is the pixel distance from the top-left corner of the canvas. The tables
below give x (Horizontal), y (Vertical), width, height.

How to set a title: Format visual > General > Title: On, Text = the given title. Subtitle: General > Title > Subtitle: On,
text as given. If there is no Subtitle option in your version, append the subtitle to the title after a line break.

Page title and takeaway on every page: Insert > Text box, two of them.

| text box | x | y | width | height | format |
|---|---|---|---|---|---|
| page title | 20 | 10 | 1240 | 36 | Segoe UI Semibold 16, navy #1F3A5F |
| takeaway | 20 | 48 | 1240 | 44 | Segoe UI 10, dark grey #1F2937 |

Rename each page: right-click the tab > Rename.

Common visual formatting (the theme sets it; check once): no border, no shadow, white background, light grey gridlines,
Segoe UI. Card titles are 10 pt, all other visual titles 12 pt. For cards, the background is light grey #F5F7FA (theme); turn off the category label or "Label" under the value,
because the title carries the name.

Clicking an element in one visual filters or highlights the others on the page. That is normal; click empty space to
clear. Do not use it while checking values.

### 7.1 Page "Overview" (10 min)

Question: How large is the Steam catalogue and how much of it is visible?

Takeaway (draft, edit): "114,003 games released 2005 to 2025 hold 145,319,802 reviews. The median price is $2.99, 15.8%
of games are free and 50.5% have fewer than 10 reviews. 3,320 games meet the success definition."

No slicer on this page.

| # | visual | field | title / subtitle | x | y | w | h |
|---|---|---|---|---|---|---|---|
| 1 | Card | [Game count] | Games / released 2005 to 2025 | 20 | 108 | 196 | 120 |
| 2 | Card | [Total reviews] | Total reviews / positive and negative | 228 | 108 | 196 | 120 |
| 3 | Card | [Median price] | Median price / USD at collection time | 436 | 108 | 196 | 120 |
| 4 | Card | [Share free] | Share free / of all games | 644 | 108 | 196 | 120 |
| 5 | Card | [Share invisible] | Share invisible / fewer than 10 reviews | 852 | 108 | 196 | 120 |
| 6 | Card | [Successful games] | Successful games / 200,000+ owners, 80% positive | 1060 | 108 | 196 | 120 |
| 7 | Line chart | X-axis: games[release_year]; Y-axis: [Game count] | Releases per year / Games by release year | 20 | 250 | 840 | 450 |
| 8 | Text box | free text | Notes / Prices are USD at dataset collection time. Owners are estimated brackets. Review counts are a December 2026 snapshot. | 880 | 250 | 380 | 150 |

Steps: build card 1 (Visualizations > Card, tick [Game count] in `_Measures`), set title, size and position, then copy and
paste it five times (Ctrl+C, Ctrl+V), change the field of each copy (drag a new measure onto the Fields well, remove the old)
and the title. For the line chart: X-axis = games[release_year] (not the date hierarchy: the field has no hierarchy), Y-axis =
[Game count]. Format > X axis > Type: Categorical; turn on both axis titles: X "Release year", Y "Games released". Line
colour navy (theme). No legend.

Check: card values equal expected_values.md section 1. The line chart ends at 21,618 in 2025.

### 7.2 Page "Market over time" (12 min)

Question: How has the catalogue changed since 2005?

Takeaway (draft, edit): "Releases grew from 2,497 in 2015 to 21,618 in 2025. The median share positive stayed between 0.74
and 0.90, while the share of games with fewer than 10 reviews rose from 4.5% (2015) to 85.4% (2025). Part of the rise in share invisible is an age effect: recent games have had less time
to collect reviews."

No slicer on this page.

| # | visual | fields | title / subtitle | x | y | w | h |
|---|---|---|---|---|---|---|---|
| 1 | Card | [Release multiple 2015 to 2025] | Releases, 2025 divided by 2015 / all games, 2005 to 2025 | 20 | 104 | 300 | 100 |
| 2 | Clustered column chart | X-axis: games[release_year]; Y-axis: [Game count] | Releases per year / Games by release year | 20 | 224 | 610 | 440 |
| 3 | Line chart | X-axis: games[release_year]; Y-axis: [Median pct positive], [Share invisible] | Median share positive and share invisible by release year / Median share positive: games with 10+ reviews. Share invisible: games with fewer than 10 reviews. | 650 | 224 | 610 | 440 |

Formatting visual 3: Y-axis range Minimum 0, Maximum 1 (Format > Y axis > Range), display units None; legend on, top;
colours: Format > Lines (or Colors) > Series > "Median pct positive" navy #1F3A5F, "Share invisible" grey #9AA0A6.
Axis titles: X "Release year", Y "Share of games". Visual 2: X axis Type Categorical, axis titles X "Release year",
Y "Games released", data labels off, bars navy.

Check: 2015 releases 2,497; 2025: 21,618 and share invisible 85.4%; card shows 8.66x. The slicer cannot change the card
(it is static); its subtitle says so.

### 7.3 Page "Genres and tags" (20 min)

Question: Which genres and tags dominate, and which succeed?

Takeaway (draft, edit): "Indie (80,457 games), Casual (50,099) and Action (46,066) are the largest genres. Among games with
10+ reviews, success rates in the top 15 genres range from 3.3% (Early Access) to 7.8% (Free To Play). Singleplayer is
the most common tag (44.1% of games)."

First build the release-year slicer here (it is copied to three other pages later):

| # | visual | field | x | y | w | h |
|---|---|---|---|---|---|---|
| S | Slicer | games[release_year] | 20 | 98 | 420 | 52 |

Slicer steps: Visualizations > Slicer, drag games[release_year] into Field. Format > Slicer settings > Options > Style:
Between (a range slider with two handles; if the Style list is missing, click the small arrow on the slicer's top right
corner and choose Between). Format > General > Title: On, "Release year". Check that it spans 2005 to 2025.

| # | visual | fields | title / subtitle | x | y | w | h |
|---|---|---|---|---|---|---|---|
| 1 | Clustered bar chart | Y-axis: game_genre[genre]; X-axis: [Game count] | Top 15 genres by game count / A game counts under each of its genres | 20 | 160 | 380 | 540 |
| 2 | Matrix | Rows: game_genre[genre]; Values: [Game count], [Median reviews (10+ reviews)], [Median pct positive], [Success rate] | Reviews, share positive and success rate by genre / Median reviews, median share positive and success rate: games with 10+ reviews | 420 | 160 | 480 | 540 |
| 3 | Clustered bar chart | Y-axis: game_tag[tag]; X-axis: [Game count] | Top 20 tags by game count / A game counts under each of its tags | 920 | 160 | 340 | 540 |

Visual 1: open the Filters pane (View > Filters, right side). Under "Filters on this visual" expand `genre`: Filter type Top N,
Show items: Top 15, By value: drag [Game count] into the box, click Apply filter. Sort: the "..." menu of the visual > Sort axis
> Game count; "..." > Sort descending. Data labels On (Format > Data labels). X-axis title "Games", Y-axis title off. Bars navy.

Visual 2: same Top N filter on genre (Top 15 by [Game count]). Click the Game count column header to sort descending. Rename the
value columns (double-click the field name in the Values well): Games, Median reviews, Median share positive, Success rate.
Format > Cell elements: no background colour, no data bars; Format > Grid: horizontal gridlines light grey. Matrix subtotals
off (Format > Row subtotals: Off).

Visual 3: Top N filter on tag: Top 20 by [Game count]. Sort descending by Game count. Data labels On. Bars navy.

Check against `expected_values.md` section 6: Indie 80,457, Casual 50,099, Action 46,066; Singleplayer 50,288. A genre
bar sum exceeds 114,003 because a game counts under each genre; this is by design.

If a genre or tag shows the same value for every row (e.g. 114,003), the relationship direction is Single: set it to Both
(model_setup.md, section E).

### 7.4 Page "Indie vs Studio" (25 min)

Question: Do self-published games perform differently from the rest?

Takeaway (draft, edit): "76.0% of games with a value are self-published. Among games with 10+ reviews, median owners are
10,000 (self-published) against 35,000 (not), and the success rate is 4.5% against 9.2%. Under the Indie tag the success
rate is 5.0% against 7.2%. Month 0 holds a median 38.2% (self-published) and 39.4% (not) of first-year reviews."

Slicer: paste the slicer from page 3 later (section 8), position x 20, y 98, w 420, h 52.

Block headings (two text boxes, Segoe UI Semibold 11, dark grey):

| text box | text | x | y | w | h |
|---|---|---|---|---|---|
| left | Self-published vs not self-published | 20 | 160 | 610 | 26 |
| right | Indie tag vs no Indie tag (untagged games excluded) | 650 | 160 | 610 | 26 |

Twelve cards (all type Card; every card has a visual-level filter, see below). Each card has its own title, subtitle is the
group label:

| card | field | title | subtitle | x | y |
|---|---|---|---|---|---|
| A1 | [Median owners (10+ reviews)] | Median owners, games with 10+ reviews | Self-published | 20 | 190 |
| A2 | [Median reviews (10+ reviews)] | Median reviews, games with 10+ reviews | Self-published | 230 | 190 |
| A3 | [Success rate] | Success rate, games with 10+ reviews | Self-published | 440 | 190 |
| A4 | [Median owners (10+ reviews)] | Median owners, games with 10+ reviews | Not self-published | 20 | 314 |
| A5 | [Median reviews (10+ reviews)] | Median reviews, games with 10+ reviews | Not self-published | 230 | 314 |
| A6 | [Success rate] | Success rate, games with 10+ reviews | Not self-published | 440 | 314 |
| B1 | [Median owners (10+ reviews)] | Median owners, games with 10+ reviews | Indie tag | 650 | 190 |
| B2 | [Median reviews (10+ reviews)] | Median reviews, games with 10+ reviews | Indie tag | 860 | 190 |
| B3 | [Success rate] | Success rate, games with 10+ reviews | Indie tag | 1070 | 190 |
| B4 | [Median owners (10+ reviews)] | Median owners, games with 10+ reviews | No Indie tag | 650 | 314 |
| B5 | [Median reviews (10+ reviews)] | Median reviews, games with 10+ reviews | No Indie tag | 860 | 314 |
| B6 | [Success rate] | Success rate, games with 10+ reviews | No Indie tag | 1070 | 314 |

All cards: width 190, height 116; card title font size 10 (Format > General > Title > Text size 10) so the three-line titles fit. Value colour: A1 to A3 and B1 to B3 navy (#1F3A5F); A4 to A6 and B4 to B6 dark grey
#6B7280 (Format > Callout value / Values > Color).

Visual-level filters (no blank groups): select the card, Filters pane, "Filters on this visual":

- A1 to A3: drag games[is_self_published] into the pane > Filter type Basic filtering > tick only `True`.
- A4 to A6: same field > tick only `False`.
- B1 to B3: drag games[has_indie_tag] > Basic filtering > tick only `True`.
- B4 to B6: same field > tick only `False`.

Selecting a single value removes the blank group, so no blank card appears. Build A1 completely (title, subtitle, size,
colour, filter), copy it, paste, and change field, filter value, title and position for the other eleven.

Games removed by the blank filters (from `expected_values.md` section 2): is_self_published blank 635 games; has_indie_tag
blank 30,749 games (untagged).

Velocity line:

| visual | fields | title / subtitle | x | y | w | h |
|---|---|---|---|---|---|---|
| Line chart | X-axis: review_velocity[month]; Y-axis: [Velocity month share]; Legend: games[publishing_type] | Share of first-year reviews by month since launch / Median per game; games with 10+ reviews in their first 12 months | 20 | 438 | 1240 | 262 |

Steps: X-axis field month, Type Categorical (values 0 to 11, not summarised). Legend: games[publishing_type]. Filters on
this visual: games[publishing_type] > Basic filtering > tick `Self-published` and `Not self-published`, untick
`(Blank)`. Colours: Format > Lines > Colors > Series: `Self-published` navy #1F3A5F, `Not self-published` grey #9AA0A6.
Axis titles: X "Month since launch (0 to 11)", Y "Median share of reviews". Y-axis format percent.
Legend position top. Line markers off (theme).

Games in the velocity population after the filter: 14,154 self-published and 7,165 not (expected_values.md section 2).
Games removed by the blank filter: see section 2 of expected_values.md.

Check: month 0 shows 38.2% (self-published) and 39.4% (not); month 11 shows 2.9% and 3.1%. Compare all twelve values with
`expected_values.md` section 3. The card values: self-published 10,000 / 46 / 4.5%; not self-published 35,000 / 129 /
9.2% (section 3); Indie tag 10,000 / 55 / 5.0%; no Indie tag 10,000 / 68 / 7.2% (section 4).

Slicer: nothing on this page is static; all twelve cards and the line follow the release-year slicer. The values above
are for the full range 2005 to 2025.

### 7.5 Page "What predicts success" (20 min)

Question: Which features go with a successful game?

Takeaway (draft, edit): "Among games with 10+ reviews, the success rate rises with platform count (4.7% on one platform,
10.8% on three) and language count (2.7% with one language, 15.9% with 11 or more). By price band the highest rate is $20-40
(14.7%). Self-published games: 4.5%; not self-published: 9.2%."

Slicer: pasted from page 3 (section 8), same position.

| # | visual | fields | title / subtitle | x | y | w | h |
|---|---|---|---|---|---|---|---|
| 1 | Key influencers | see below | Key influencers on success / games with 10+ reviews; success = 200,000+ owners and 80% positive | 20 | 160 | 760 | 540 |
| 2 | Clustered bar chart | Y-axis: games[price_band]; X-axis: [Success rate] | Success rate by price band / Success rate among games with 10+ reviews | 800 | 160 | 460 | 310 |
| 3 | Table | Columns: games[release_era], [Success rate] | Release era: a large factor, but not a key influencer / Success rate among games with 10+ reviews | 800 | 480 | 460 | 180 |
| 4 | Text box | free text | (no title) Older games have had more time to gather owners and were released into a curated store. | 800 | 664 | 460 | 36 |

Key influencers steps:

1. Visualizations > Key influencers.
2. Analyze: drag games[is_success]. In the visual, "What influences is_success to be" > choose `True`.
3. Explain by: drag exactly these 15 fields from `games` (5 plus the 10 genre flags): price_band,
   platform_count, language_band, is_self_published, has_indie_tag, genre_indie, genre_casual, genre_action,
   genre_adventure, genre_simulation, genre_strategy, genre_rpg, genre_free_to_play, genre_early_access, genre_sports.
   Never add owners_midpoint, total_reviews, positive, negative, pct_positive, metacritic or any `owners_boxleiter_*`
   column: success is defined from owners and pct_positive, so they would explain the target by construction.
   Do not add release_era either (decided): owners are cumulative, the pre-2012 catalogue was curated and only surviving
   old games reach 10+ reviews, so era reflects time on market, not a driver. The column stays in the model and is shown
   in the era table below the price band bar.
4. Filters on this visual: games[ki_population] > Basic filtering > tick `True`. This restricts the analysis to games with
   10 or more reviews (56,427 games).
5. Format: there is nothing to colour in the influencer bars (theme navy). Format > Title as above.

The influencers panel can take 10 to 30 seconds to compute. Click "Top segments" (second tab) to see which combinations
have the highest success rate.

Price band bar steps: Sort axis > price_band, ascending (Free at the top; if Free appears at the bottom, set sort
descending). Data labels On (percent, 1 decimal). X-axis title "Success rate (games with 10+ reviews)". All bars navy except
one. The bar to colour teal (#3F8F8A) is the price band with the highest success rate in `expected_values.md` section 5:
**$20-40** (14.7%). Colour it: Format > Bars > Colors > Show all (or Data colors) > select `$20-40` > teal. Verify the
band named in section 5 of the generated `expected_values.md` is still $20-40 before colouring; if it names another band,
colour that band instead.

Check (`expected_values.md` section 5): Free 6.3%, <$5 4.4%, $5-10 7.3%, $10-20 9.4%, $20-40 14.7%, $40+ 6.9%.

Release era table (visual 3): Visualizations > Table; Columns: games[release_era] and [Success rate] (rename the second
column header to "Success rate"). Filters on this visual: games[ki_population] > Basic filtering > tick `True` (the
measure already uses games with 10+ reviews; the filter makes the table say so). Sort: click the release_era header
ascending (2005-09 first; the column is sorted by release_era_sort). Format: Style "None" or minimal, no vertical grid
lines, text navy/dark grey, no colours, row padding small so the table fits 180 px. Visual 4 is a Text box with the one
line: "Older games have had more time to gather owners and were released into a curated store." in Segoe UI 9, grey #6B7280.
Check against `expected_values.md` section 5b (four values, one per era).

### 7.6 Page "Long tail" (15 min)

Question: How concentrated are reviews?

Takeaway (draft, edit): "The top 1% of games hold 79.4% of all reviews and the top 10% hold 97.5%. The Gini coefficient is
0.976. Part of the rise in concentration by release year is an age effect: newer games have had less time to collect
reviews."

Slicer: pasted from page 3 (section 8).

| # | visual | fields | title / subtitle | x | y | w | h |
|---|---|---|---|---|---|---|---|
| 1 | Line chart | X-axis: pareto_curve[game_percentile]; Y-axis: pareto_curve[cum_review_share] (Maximum) | Cumulative share of reviews by game percentile / Top 20% of games shown; all games, 2005 to 2025 | 20 | 160 | 600 | 540 |
| 2 | Card | [Top 1% review share] | Top 1% of games, share of reviews / selected release years | 640 | 160 | 190 | 104 |
| 3 | Card | [Top 10% review share] | Top 10% of games, share of reviews / selected release years | 850 | 160 | 190 | 104 |
| 4 | Card | [Gini (static)] | Gini coefficient / all games, 2005 to 2025 | 1060 | 160 | 190 | 104 |
| 5 | Line chart | X-axis: games[release_year]; Y-axis: [Top 1% review share] | Top 1% share of reviews by release year / Within each release year, from 2014 (first year with 1,000+ releases); newer games have had less time to collect reviews | 640 | 284 | 620 | 416 |

Visual 1: first select the columns pareto_curve[game_percentile] and pareto_curve[cum_review_share] in the Data pane and set
Column tools > Format > Percentage, 0 decimals. Put game_percentile in X-axis, cum_review_share in Y-axis and change its
aggregation to Maximum (click the arrow on the field in the well). Format > X axis > Type: Continuous (if the option is
missing, use pareto_curve[game_permille] as the X-axis field with Type Categorical). Y axis range 0 to 1.
X axis limited to 0 to 20% of games: Format visual > Visual > X axis > Range > Minimum 0, Maximum 0.2 (the field is
stored as 0 to 1, so 20% is 0.2; type it with the decimal point). If Range is greyed out (axis Type is Categorical), use a
visual-level filter instead: Filters on this visual > pareto_curve[game_permille] > Advanced filtering > "is less than or
equal to" 200 > Apply filter. Set Format > X axis > Values > Display units None. If tick labels read 2%, 5%, 8% (rounded
from 2.5% and 7.5%), set the Y/X axis label decimals to 1 or set the interval to 0.05 so the labels read 5%, 10%, 15%, 20%.
Axis titles: X
"Share of games, ranked from most to least reviewed", Y "Cumulative share of all reviews". Line navy, no markers. Optional:
a text box "Top 1% of games hold 79.4% of reviews" near the steep part, and one teal marker at 1% (x 1%, y 79.4%) if time
allows.

Visuals 2 and 3 follow the slicer: they show the top 1% (10%) of the games in the selected years, pooled. With the full
range (2005 to 2025) they show 79.4% and 97.5%.

Visual 5: start the axis at 2014, the first year with 1,000+ releases (1,516 in 2014, 458 in 2013). Filters on this visual >
games[release_year] > Advanced filtering > "is greater than or equal to" 2014 > Apply filter. The slicer can cut the range
further; the value for each year is always within that year. Y axis 0 to 1, axis
titles X "Release year", Y "Top 1% share of reviews".

Not changed by the slicer (labelled "all games, 2005 to 2025"): the Pareto curve and the Gini card. The Release multiple card
on page 2 is static as well.

Check: Top 1% 79.4%, Top 10% 97.5%, Gini 0.976, 2025 top 1% 87.8%.

## 8. Sync the slicer (8 min)

The slicer on page "Genres and tags" must also filter Indie vs Studio, What predicts success and Long tail, and must not
exist on Overview or Market over time.

1. Go to page "Genres and tags", click the slicer.
2. View tab > Sync slicers. A pane opens on the right.
3. In the pane, for the rows (pages): tick the Sync column (the circular arrows icon) and the Visible column (the eye icon)
   for Genres and tags, Indie vs Studio, What predicts success, Long tail. Leave Overview and Market over time unticked in
   both columns.
4. Go to each of the three other pages: the slicer should already be there (Power BI adds it where "Visible" is ticked) at
   the same position. If not, copy the slicer (Ctrl+C), paste (Ctrl+V) on that page and place it at x 20, y 98, w 420, h 52.
5. Test: on any of the four pages move the left handle to 2015. Go to another one of the four pages: the slicer shows 2015
   to 2025 and the visuals change (Game count on a genre bar drops). Reset to 2005 to 2025 afterwards.

What the slicer does not change (each says "all games, 2005 to 2025"): the Pareto curve, the Gini card (static
measure) and the Release multiple card. Overview and Market over time have no slicer, so none of their visuals change.

Slicer-aware check (`expected_values.md` section 8): set the slider to 2015 to 2019. On any of the four pages add a
temporary Card with [Game count], read the value and compare it with the table "Release years 2015 to 2019" in section 8
(also Success rate and Share invisible if time allows), then delete the card. On the Long tail page compare Top 1% and
Top 10% review share with the same table. Repeat once for 2020 to 2025. Reset the slider to 2005 to 2025.

## 9. Final check and save (5 min)

1. Walk through the six pages with the slicer at 2005 to 2025: values equal the checks above.
2. Delete (or hide) the Check page and any temporary card.
3. Confirm titles and subtitles contain "games with 10+ reviews" on every visual using a (10+ reviews) measure, median pct
   positive, success rate or the velocity curve, and "all games, 2005 to 2025" on the Pareto curve, the Gini card and the
   Release multiple card.
4. File > Save as > `steam_dashboard.pbix` (on the USB stick as well). File > Export > Export to PDF if a PDF is wanted.

## Troubleshooting

**Relationship errors**

- "A relationship cannot be created because the columns do not match": data types differ (one is Text). Fix both columns to
  Whole number (app_id) or Date (release_date, date) in Power Query, then Close & Apply.
- "Many-to-many" appears instead of one to many: the column on the "one" side has duplicates or blanks. In games and
  calendar the key columns are unique; a duplicate means the wrong file or a double load (the query ran twice). Delete the
  table and reload.
- "Ambiguity in relationship paths" or a warning after setting Both: change only relationships 3 and 4 to Both and nothing
  else; check Model view for any extra relationship Power BI created by itself (delete it) and make sure Autodetect is off.
- Relationship is greyed or dashed: it is inactive; double-click and tick "Make this relationship active".

**Wrong sort order**

- price_band shows $10-20 before $5-10 or Free in the middle: Column tools > Sort by column was not set (model_setup.md,
  section G). Set price_band by price_band_sort (and the other two columns) and reload the page.
- Sort by column error "cannot be sorted by": the sort column has a different number of distinct values (null in
  language_band_sort is fine; a duplicate mapping is not). Reload from the original files.
- A bar chart shows Free at the bottom: use the visual's "..." menu > Sort axis > price_band > Sort ascending/descending.

**Blank measures or all-blank visuals**

- A measure shows (Blank) or the same value for every row: check the relationship of the field you put on the axis to
  games. Fields from game_genre and game_tag need relationships 3 and 4 with direction Both. Fields from review_velocity
  with a games field in the legend need relationship 2.
- Velocity month share is blank: the legend field must come from games (publishing_type) and the X field from
  review_velocity; if both come from games, the median is taken over the whole table.
- A card shows (Blank): a visual-level filter excludes everything. Check that the filter value matches the data: True/False for
  Boolean columns, the exact text "Self-published" for publishing_type.
- A measure shows 0 or an error such as "A single value ... cannot be determined": a column was dragged into a card
  instead of a measure. Use only fields from `_Measures` in cards.
- Values differ from expected_values.md after a slicer change: expected_values.md section 1 is for no filter; reset the slicer
  to 2005 to 2025 and clear all cross-filters (click empty canvas).

**Key Influencers "not enough data" or no influencers**

- Check Analyze is games[is_success] and not summarised, and the target value is `True`.
- Check the visual-level filter ki_population = True exists and the slicer range is wide (a range of one or two years leaves
  too few successful games; widen it to 2005 to 2025).
- Check Explain by contains no summed numeric field: platform_count must be treated as a category (right-click the field
  in the well > "Don't summarize"; if it is still numeric, set Format > Analysis > "Continuous analysis" off).
- The visual may stay blank for up to a minute on a small laptop; wait for the spinner to stop.
- If it still fails: remove all genre flags, add them back one at a time; a field with only one value in the filtered
  population (for example a flag that is always False after the slicer) produces the message.

**Data loading problems**

- Parquet error or "We couldn't parse the Parquet file": use the CSV blocks (model_setup.md, section D).
- CSV shows all columns as text or numbers with commas: the `TransformColumnTypes` step with "en-US" was not pasted; use the
  CSV block from `m_queries.md`.
- DataFolder does not work after copying to a new computer: Home > Transform data > Manage Parameters > Edit Parameters >
  new path (no trailing backslash).
- "Evaluation ran out of memory": close other programs, then Home > Refresh.

**TMDL errors**

- Apply fails with an indentation error: TMDL needs tab indentation. Copy the file again from the stick (not from a chat or
  editor that converted tabs to spaces). If it still fails, use measures.dax (section 5, option B).
- "Table '_Measures' already exists": the script uses createOrReplace; if a table of the same name exists with different
  columns, delete it in Model view first, then apply again.
