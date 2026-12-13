# Build guide: Steam dashboard in Power BI Desktop

Assumes no Power BI knowledge. Work in order. Everything that needs thinking is already prepared: data, measures, theme,
expected values, takeaway texts. On the laptop you load, paste, place visuals and format them.

Open these files next to Power BI: this guide, `model_setup.md`, `m_queries.md`, `expected_values.md`, `takeaways.md`.
The mockups in `mockups/` show what each page should look like (1280 x 720).

## 0. Time budget (180 minutes)

| section | minutes |
|---|---|
| 1 Install check, 2 theme | 10 |
| 3 Load data (parameter, 7 tables) | 22 |
| 4 Relationships and model settings | 15 |
| 5 Paste measures, 6 verify against expected values | 20 |
| 7.1 Overview | 10 |
| 7.2 Market over time (includes 8 bucket colours by hand) | 15 |
| 7.3 Genres and tags (includes the slicer) | 18 |
| 7.4 Indie vs Studio | 25 |
| 7.5 What predicts success | 14 |
| 7.6 Long tail | 12 |
| 8 Sync the slicer | 8 |
| 9 Final check and save | 5 |
| Total | 174 |

Six minutes are spare. Time left over (the laptop session is 3 to 4 hours): polish, extra checks, export of page images.
If a section runs over, skip optional items marked "optional" and move on; the page order is the priority order.

Rules used on every page (decided):

- One main colour (navy #1F3A5F) for all bars, lines and columns. Grey (#9AA0A6) for the comparison series. Teal
  (#3F8F8A) only to highlight one bar. No other colours, except the 8-step navy ramp of the review buckets (section 7.2).
- About two charts per page (three where needed), a different chart type for each, at most four cards per page.
- A visual that uses a (10+ reviews) measure says "games with 10+ reviews" in its title or subtitle.
- A visual the slicer cannot change says "all games, 2005 to 2025" in its title or subtitle (pages with a slicer).
- The title and subtitle texts below are exact. Type them as written. The takeaway texts are in `takeaways.md`.

## 1. Install check (3 min)

1. Open Power BI Desktop. File > Account (or Help > About): note the version. It should be from 2025 or later.
2. Needed: the TMDL view (left bar, a `{ }`-like icon, below Model view). If it is missing: File > Options and settings
   > Options > Preview features > tick "TMDL view" > OK > restart Power BI. If it is still missing, skip it and use
   `measures.dax` (section 5, option B).
3. Needed: the visuals Card, Funnel, Clustered column chart, Line and clustered column chart, 100% stacked column chart,
   Clustered bar chart, Line chart, Scatter chart, Table, Slicer, Key influencers. All are in the Visualizations pane by
   default.
4. Windows display scaling can make the canvas look different; sizes in this guide are canvas pixels, not screen pixels.

## 2. Import the theme (2 min)

1. Open a new blank report. View tab > Themes dropdown (arrow) > Browse for themes > select `powerbi/theme.json` > Open.
2. Expected: "Theme imported". Colours in any visual's colour picker should start with navy and grey.
3. If an error such as "The file is not a valid theme" appears: open the file in Notepad and check that it is the original
   (starts with `{ "name": "Steam Minimal Navy"`). Re-copy it from the USB stick. As a last resort skip the theme and set
   colours by hand using the values in the rules above; the guide gives explicit colours where it matters.
4. Page size: View > Page view stays "Fit to page". Format the page (click empty canvas > Format > Canvas settings): Type
   16:9, so the canvas is 1280 x 720. Keep it for every page.

## 3. Load the data (22 min)

Follow `model_setup.md` sections A to D: options, the parameter DataFolder, one Blank Query per table with the code from
`m_queries.md`, Close & Apply. Default is Parquet; use CSV if Parquet gives an error. Seven tables are loaded:
games, game_genre, game_tag, review_velocity, calendar, funnel_stage, indie_group. Do not load pareto_curve (the Pareto
visual was removed in the redesign; the file stays in the folder), rec_summary or long_tail.

Check: the Data pane (right side) lists the seven tables. Open Table view (second icon on the left) and check the row
counts at the bottom: games 114,003, game_genre 328,415, game_tag 1,178,643, review_velocity 362,832, calendar 7,670,
funnel_stage 3, indie_group 196,622.

## 4. Relationships and model settings (15 min)

Follow `model_setup.md` sections E to J: five relationships (three of them with cross-filter direction Both: game_genre,
game_tag, indie_group), mark the calendar as date table, sort-by-column (now including review_bucket by
review_bucket_sort), "Don't summarize", hide helper columns, check data types. funnel_stage stays without any
relationship.

Check in Model view: games sits in the middle with lines to calendar, review_velocity, game_genre, game_tag and
indie_group; funnel_stage is alone.

## 5. Paste the measures (10 min)

### Option A: TMDL view

1. Click the TMDL view icon (left bar).
2. Open `measures.tmdl` in Notepad, select all, copy.
3. In the TMDL view: Ctrl+A in the script pane, paste, click Apply (top left, or Ctrl+Enter).
4. Expected: the table `_Measures` with 18 measures appears in the Data pane with a calculator icon. If an error appears
   ("Unexpected token", "Cannot find table"), read the line number, fix the obvious indentation (TMDL uses tabs) or use
   option B. A "table games not found" error means a table is named differently: the seven table names must be exact
   (the measures use games, review_velocity and funnel_stage).
5. Back in Report view: the measures sit in display folders "1 Overview" to "6 Long tail".

### Option B: manual entry (measures.dax)

1. Home > Enter data > name the table `_Measures` > Load (the empty table is fine).
2. For every block in `measures.dax`: Home > New measure, paste the DAX, Enter. Set Measure tools > Home table `_Measures`,
   the Format and (Model view > Properties) the Display folder as given in the comments.

Measures (18): Game count, Total reviews, Share invisible, Successful games, Funnel value, Release multiple 2015 to 2025,
Success rate (500+ games), Share self-published, Success rate gap (pp), Median reviews (10+ reviews), Cumulative month
share, KI population games, Success rate, Top 1% review share, Top 10% review share, Gini (static), Share of games
(bucket), Share of reviews (bucket).

Removed in the redesign (do not create): Median price, Share free, Median pct positive, Median owners, Median reviews,
Median owners (10+ reviews), Velocity month share.

## 6. Verify against expected values (10 min)

1. Add a page named `Check` (the + at the bottom). Add a Table visual (Visualizations > Table).
2. In the Data pane, expand `_Measures` and tick all 18 measures: they go into Values and the table shows one row.
3. Compare each value with `expected_values.md`, section 1 "No filters, every measure" (Display column). Examples:
   Game count 114,003; Total reviews 145,319,802; Share invisible 50.5%; Successful games 3,320; Success rate 5.9%;
   Success rate gap (pp) 4.7 pp; Release multiple 8.66x; Gini 0.976; Top 1% review share 79.4%; Top 10% review share 97.5%.
4. Funnel value is blank in this table (no stage on the axis); it is checked in section 7.1. Cumulative month share shows
   the median over all game-months here, not a month curve; it is checked in section 7.4. Share of games (bucket) and
   Share of reviews (bucket) show 100% here (no bucket on the axis); they are checked in section 7.6.
5. All values equal: continue. A mismatch: see Troubleshooting before building pages (a wrong model gives wrong visuals).
6. Keep this page until the end, then delete it or hide it (right-click the page tab > Hide page).

## 7. Pages

How to place a visual: click it, then Format visual (paint roller) > General > Properties: Size (Width, Height) and
Position (Horizontal, Vertical). Position is the pixel distance from the top-left corner of the canvas. The tables
below give x (Horizontal), y (Vertical), width, height. The grid is 1280 x 720 with 20 px margins and 20 px gutters.

How to set a title: Format visual > General > Title: On, Text = the given title. Subtitle: General > Title > Subtitle: On,
text as given. If there is no Subtitle option in your version, append the subtitle to the title after a line break.

Page title and takeaway on every page: Insert > Text box, two of them. The takeaway text is in `takeaways.md`.

| text box | x | y | width | height | format |
|---|---|---|---|---|---|
| page title | 20 | 10 | 1240 | 36 | Segoe UI Semibold 16, navy #1F3A5F |
| takeaway | 20 | 48 | 1240 | 44 | Segoe UI 10, dark grey #1F2937 |

Rename each page: right-click the tab > Rename.

Common visual formatting (the theme sets it; check once): no border, no shadow, white background, light grey gridlines,
Segoe UI. Card titles are 10 pt, all other visual titles 12 pt. For cards, the background is light grey #F5F7FA (theme);
turn off the category label or "Label" under the value, because the title carries the name.

Where a chart shows data labels, turn the value axis off (Format > Y axis, or X axis for bars: toggle Off) and gridlines
off, so the labels carry the values. Where a value axis stays (combo, 100% stacked, lines, scatter), gridlines are light
grey.

Clicking an element in one visual filters or highlights the others on the page. That is normal; click empty space to
clear. Do not use it while checking values.

### 7.1 Page "Overview" (10 min)

Question: How large is the Steam catalogue and how much of it is visible?

Takeaway: `takeaways.md`, Overview. No slicer on this page.

| # | visual | fields | title / subtitle | x | y | w | h |
|---|---|---|---|---|---|---|---|
| 1 | Card | [Game count] | Games / released 2005 to 2025 | 20 | 108 | 295 | 96 |
| 2 | Card | [Total reviews] | Total reviews / positive and negative | 335 | 108 | 295 | 96 |
| 3 | Card | [Share invisible] | Share invisible / fewer than 10 reviews | 650 | 108 | 295 | 96 |
| 4 | Card | [Successful games] | Successful games / 200,000+ owners, 80% positive | 965 | 108 | 295 | 96 |
| 5 | Funnel | Category: funnel_stage[stage]; Values: [Funnel value] | From all games to successful games / All games, 2005 to 2025. Success = 200,000+ owners and 80% positive, among games with 10+ reviews | 20 | 224 | 610 | 440 |
| 6 | Clustered column chart | X-axis: games[price_band]; Y-axis: [Game count] | Games by price band / Number of games in each price band, USD at collection time | 650 | 224 | 610 | 440 |
| 7 | Text box | free text | (no title) Prices are USD at dataset collection time. Owners are estimated brackets. Review counts are a December 2026 snapshot. | 20 | 676 | 1240 | 24 |

Cards: build card 1 (Visualizations > Card, tick [Game count] in `_Measures`), set title, size and position, then copy and
paste it three times (Ctrl+C, Ctrl+V), change the field of each copy (drag a new measure onto the Fields well, remove the
old one) and the title.

Funnel: Visualizations > Funnel. Category = funnel_stage[stage], Values = [Funnel value]. The three stages appear in
value order (All games, Games with 10+ reviews, Successful games). Format > Data labels On, Label contents "Data value,
percent of first" (if the option is named differently, choose the one showing both the value and a percentage of the
first stage). Colour navy (theme). Legend off. funnel_stage has no relationship to games: that is correct, the measure
[Funnel value] picks the count for each stage.

Price band column: Sort axis > price_band ascending (Free first, $40+ last; this relies on Sort by column, model_setup.md
section G). Format > Data labels On. Format > Y axis Off, gridlines Off. X-axis title "Price band (USD)", Y-axis title off.
Bars navy.

Text box 7: Segoe UI 9, grey #6B7280, no fill.

Check (`expected_values.md` sections 1, 1b and 4): cards 114,003; 145,319,802; 50.5%; 3,320. Funnel 114,003, 56,427 (49.5%
of first stage), 3,320 (2.9%). Price band counts in section 4 (games column).

### 7.2 Page "Market over time" (15 min)

Question: How has the catalogue changed since 2005?

Takeaway: `takeaways.md`, Market over time. No slicer on this page.

| # | visual | fields | title / subtitle | x | y | w | h |
|---|---|---|---|---|---|---|---|
| 1 | Card | [Release multiple 2015 to 2025] | Releases, 2025 divided by 2015 / all games, 2005 to 2025 | 20 | 108 | 300 | 96 |
| 2 | Line and clustered column chart | X-axis: games[release_year]; Column y-axis: [Game count]; Line y-axis: [Share invisible] | Releases per year and share invisible / Columns: games released. Line: share of games with fewer than 10 reviews (right axis) | 20 | 224 | 610 | 476 |
| 3 | 100% stacked column chart | X-axis: games[release_year]; Y-axis: [Game count]; Legend: games[review_bucket] | Games by number of reviews, per release year / Share of each year's games by total reviews received | 650 | 224 | 610 | 476 |

Visual 2: X-axis games[release_year], Type Categorical. Column y-axis [Game count], Line y-axis [Share invisible]; the line
goes to the secondary axis automatically. Format: columns navy, the line grey #9AA0A6 (Format > Lines > Colors). Secondary
Y axis range Minimum 0, Maximum 1, percent. Primary Y axis: gridlines light grey, Display units None. Legend on, top. Axis
titles: X "Release year", left Y "Games released", right Y "Share invisible". Data labels off (optional: label 2015 and 2025
only via Format > Data labels > Apply settings to > Series).

Visual 3: X-axis games[release_year] (Categorical), Y-axis [Game count] (100% stacked, so the axis shows 0 to 100%), Legend
games[review_bucket]. Sort the legend order by the sort column (done by model_setup.md section G; the legend must read 0,
1-9, 10-99, 100-999, 1k-9.9k, 10k-99.9k, 100k-999k, 1M+). Legend position top. Y axis percent, gridlines light grey, data
labels off. X-axis title "Release year", Y-axis title "Share of games in the year".

Bucket colours (set by hand, theme.json does not contain this ramp because it would change the default colours of every
other chart): Format > Columns (or Colors) > Show all > one colour per legend value. Click the colour box, "Custom
colour", type the hex code.

| legend value | colour |
|---|---|
| 0 | #C5CEDA |
| 1-9 | #ADB9C8 |
| 10-99 | #96A4B7 |
| 100-999 | #7E8FA5 |
| 1k-9.9k | #667994 |
| 10k-99.9k | #4E6482 |
| 100k-999k | #374F71 |
| 1M+ | #1F3A5F |

The ramp runs from light (no reviews) to dark (1M+ reviews) in equal RGB steps. Optional: Format > Columns > "Border" white,
1 px, if your version has it, so neighbouring segments separate cleanly.

Check (`expected_values.md` sections 1, 1c and 7): card 8.66x. 2015: 2,497 releases and 4.5% invisible; 2025: 21,618
releases and 85.4% invisible. The 1M+ segment is almost invisible (12 games in total, decided to keep it as its own
bucket). The segment shares per year are in section 7 (table "100% stacked column"); the all-games
bucket counts are in section 1c. The slicer cannot change anything on this page (there is none), and the card is static.

### 7.3 Page "Genres and tags" (18 min)

Question: Which genres and tags succeed?

Takeaway: `takeaways.md`, Genres and tags. No cards on this page.

First build the release-year slicer here (it is copied to three other pages later):

| # | visual | field | x | y | w | h |
|---|---|---|---|---|---|---|
| S | Slicer | games[release_year] | 20 | 98 | 420 | 52 |

Slicer steps: Visualizations > Slicer, drag games[release_year] into Field. Format > Slicer settings > Options > Style:
Between (a range slider with two handles; if the Style list is missing, click the small arrow on the slicer's top right
corner and choose Between). Format > General > Title: On, "Release year". Check that it spans 2005 to 2025.

| # | visual | fields | title / subtitle | x | y | w | h |
|---|---|---|---|---|---|---|---|
| 1 | Scatter chart | Values: game_genre[genre]; X-axis: [Game count]; Y-axis: [Success rate] | Genre size and success rate / Top 15 genres by game count; success rate among games with 10+ reviews; x axis on a log scale | 20 | 160 | 700 | 540 |
| 2 | Clustered bar chart | Y-axis: game_tag[tag]; X-axis: [Success rate (500+ games)]; Tooltips: [KI population games], [Game count] | Top 15 tags by success rate / Tags with 500+ games with 10+ reviews, opinion tags excluded; success rate among games with 10+ reviews | 740 | 160 | 520 | 540 |

Visual 1 (scatter): drag game_genre[genre] into Values (not into Legend), [Game count] into X-axis, [Success rate] into
Y-axis. No Size, no Legend. Filters pane > Filters on this visual > genre: Filter type Top N, Show items Top 15, By value
[Game count] (drag the measure into the box), Apply filter. Format: X axis > Scale type Log (if the option is missing the
axis is Categorical: re-check that [Game count] is in X-axis and is a measure), Y axis percent, 1 decimal; Category labels
On (Format > Category labels), font 9, colour dark grey; markers navy, size 8 (Format > Markers). Gridlines light grey on
both axes. Axis titles: X "Games (log scale)", Y "Success rate". If two labels overlap, drag nothing: reduce the label
font to 8 or the marker size to 6; the mockup shows the intended result.

Visual 2 (tag bar): Filters on this visual > tag: Filter type Top N, Show items Top 15, By value [Success rate (500+
games)], Apply filter. The measure is blank for tags with fewer than 500 games with 10+ reviews and for opinion tags
(game_tag[is_opinion_tag] = True), so neither reaches the top 15; no extra filter on is_opinion_tag is needed. Opinion tags
are evaluative tags that players apply to games that already succeeded (reverse causality): Classic, Great Soundtrack,
Beautiful, Replay Value, Funny, Memes, Addictive, Cult Classic, Epic, Masterpiece (the flag is built in the data, not in
Power BI). Moddable stays on the bar but partly reflects popularity, since mod communities form around successful games.
Sort: "..." > Sort axis > Success rate (500+ games) > Sort descending. Data labels On (percent, 1 decimal); X axis and
gridlines off; Y-axis title off. Bars navy. Tooltips: the two measures in the Tooltips well show on hover (the number the
500 threshold uses, [KI population games], and all games with the tag, [Game count]).

Check (`expected_values.md` section 6): the 15 genres with games and success rate (for example Indie 80,457 and 4.9%,
Free To Play 12,170 and 7.8%, Early Access 10,981 and 3.3%); the tag list with its 15 tags and rates, in the same order (opinion tags excluded; the excluded tags and their old ranks are
listed below it in section 6).
A game counts under each of its genres and tags; this is by design. If the tag bar shows 16 bars, rank 15 and rank 16
tie (expected_values.md notes it). With the slicer set to a narrow range the tag list changes, because the 500-game
threshold is evaluated inside the selected years.

If a genre or tag shows the same value for every row (e.g. 114,003), the relationship direction is Single: set it to Both
(model_setup.md, section E).

### 7.4 Page "Indie vs Studio" (25 min)

Question: Do self-published games perform differently from the rest?

Takeaway: `takeaways.md`, Indie vs Studio.

Slicer: paste the slicer from page 3 later (section 8), position x 20, y 98, w 420, h 52.

| # | visual | fields | title / subtitle | x | y | w | h |
|---|---|---|---|---|---|---|---|
| 1 | Card | [Share self-published] | Share self-published / of games with a value | 20 | 160 | 300 | 96 |
| 2 | Card | [Success rate gap (pp)] | Success rate gap: not self-published minus self-published / percentage points, games with 10+ reviews | 340 | 160 | 300 | 96 |
| 3 | Clustered column chart | X-axis: indie_group[definition]; Legend: indie_group[group_label]; Y-axis: [Success rate] | Success rate by indie definition / Success rate among games with 10+ reviews | 20 | 276 | 380 | 424 |
| 4 | Clustered column chart | X-axis: indie_group[definition]; Legend: indie_group[group_label]; Y-axis: [Median reviews (10+ reviews)] | Median reviews by indie definition / Median total reviews, games with 10+ reviews | 420 | 276 | 380 | 424 |
| 5 | Line chart | X-axis: review_velocity[month]; Legend: games[publishing_type]; Y-axis: [Cumulative month share] | Median cumulative share of first-year reviews, games with 10+ reviews / Curves overlap: both groups receive about 38-39% of first-year reviews in month 0 | 820 | 276 | 440 | 424 |

Cards: value navy. Card 2 shows percentage points (for example 4.7 pp): not self-published minus self-published, so a
positive value means the not self-published games succeed more often.

Visuals 3 and 4: the helper table indie_group gives both definitions on one axis: the two categories are
"Self-published definition" and "Indie tag definition", and each has two bars, "Indie" and "Not indie". Colours: Indie navy
#1F3A5F, Not indie grey #9AA0A6 (Format > Columns > Colors; the alphabetical legend order usually gives this already).
Data labels On (success rate: percent, 1 decimal; median reviews: whole number). Y axis and gridlines off. Legend top. Axis
titles off. Blank groups cannot appear: games with a blank is_self_published or has_indie_tag are not in indie_group, so
there is no blank bar and no visual-level filter is needed. Visual 4 is a separate chart because its scale (reviews) differs
from visual 3 (percent).

Visual 5: X-axis review_velocity[month], Type Categorical (values 0 to 11, not summarised). Legend games[publishing_type].
Filters on this visual: games[publishing_type] > Basic filtering > tick `Self-published` and `Not self-published`, untick
`(Blank)`. Colours: Format > Lines > Colors > Series: `Self-published` navy #1F3A5F, `Not self-published` grey #9AA0A6 (set by
hand: the alphabetical order would give navy to "Not self-published"). Y axis Minimum 0, Maximum 1, percent. Axis titles: X
"Month since launch (0 to 11)", Y "Median cumulative share of reviews". Legend top. Markers off (theme).

Check (`expected_values.md` sections 1, 2 and 3): Share self-published 76.0%; gap 4.7 pp. Success rate: self-published
definition 4.5% (Indie) and 9.2% (Not indie); Indie tag definition 5.0% and 7.2%. Median reviews: 46 and 129; 55 and 68.
Cumulative line: compare all twelve months of both series with the table in section 3 (month 0 about 38% and 39%, month
11 exactly 100%, because the shares of a 12-month window sum to 1; the subtitle says the curves overlap). The line population after the filter is 14,154 self-published and 7,165 not self-published games.

The slicer: nothing on this page is static; all visuals follow the release-year slicer. The values above are for the full
range 2005 to 2025.

### 7.5 Page "What predicts success" (14 min)

Question: Which features go with a successful game?

Takeaway: `takeaways.md`, What predicts success.

Slicer: pasted from page 3 (section 8), same position.

| # | visual | fields | title / subtitle | x | y | w | h |
|---|---|---|---|---|---|---|---|
| 1 | Card | [Success rate] | Success rate / games with 10+ reviews | 20 | 160 | 300 | 96 |
| 2 | Key influencers | see below | Key influencers on success / games with 10+ reviews; success = 200,000+ owners and 80% positive | 20 | 276 | 760 | 424 |
| 3 | Clustered column chart | X-axis: games[price_band]; Y-axis: [Success rate] | Success rate by price band / Success rate among games with 10+ reviews | 800 | 160 | 460 | 270 |
| 4 | Table | Columns: games[release_era], [Success rate] | Release era: a large factor, but not a key influencer / Success rate among games with 10+ reviews | 800 | 450 | 460 | 180 |
| 5 | Text box | free text | (no title) Older games have had more time to gather owners and were released into a curated store. | 800 | 640 | 460 | 40 |

Key influencers steps (unchanged):

1. Visualizations > Key influencers.
2. Analyze: drag games[is_success]. In the visual, "What influences is_success to be" > choose `True`.
3. Explain by: drag exactly these 15 fields from `games` (5 plus the 10 genre flags): price_band,
   platform_count, language_band, is_self_published, has_indie_tag, genre_indie, genre_casual, genre_action,
   genre_adventure, genre_simulation, genre_strategy, genre_rpg, genre_free_to_play, genre_early_access, genre_sports.
   Never add owners_midpoint, total_reviews, positive, negative, pct_positive, metacritic, review_bucket or any
   `owners_boxleiter_*` column: success is defined from owners and pct_positive, and review_bucket is built from
   total_reviews, so they would explain the target by construction.
   Do not add release_era either (decided): owners are cumulative, the pre-2012 catalogue was curated and only surviving
   old games reach 10+ reviews, so era reflects time on market, not a driver. The column stays in the model and is shown
   in the era table below the price band chart.
4. Filters on this visual: games[ki_population] > Basic filtering > tick `True`. This restricts the analysis to games with
   10 or more reviews (56,427 games).
5. Format: there is nothing to colour in the influencer bars (theme navy). Format > Title as above.

The influencers panel can take 10 to 30 seconds to compute. Click "Top segments" (second tab) to see which combinations
have the highest success rate.

Price band column: Sort axis > price_band, ascending (Free first). Data labels On (percent, 1 decimal). Y axis and
gridlines off. X-axis title "Price band (USD)". All columns navy except one. The column to colour teal (#3F8F8A) is the
price band with the highest success rate in `expected_values.md` section 4: **$20-40** (14.7%). Colour it: Format >
Columns > Colors > Show all (or Data colors) > select `$20-40` > teal. Verify the band named in section 4 of the generated
`expected_values.md` is still $20-40 before colouring; if it names another band, colour that band instead.

Check (`expected_values.md` section 4): Free 6.3%, <$5 4.4%, $5-10 7.3%, $10-20 9.4%, $20-40 14.7%, $40+ 6.9%. The card
shows 5.9%.

Release era table (visual 4): Visualizations > Table; Columns: games[release_era] and [Success rate] (rename the second
column header to "Success rate"). Filters on this visual: games[ki_population] > Basic filtering > tick `True`. Sort: click
the release_era header ascending (2005-09 first). Format: Style "None" or minimal, no vertical grid lines, text navy/dark
grey, no colours, row padding small so the table fits 180 px. Visual 5 is a Text box with the one line, Segoe UI 9, grey
#6B7280. Check against `expected_values.md` section 5 (four values, one per era).

### 7.6 Page "Long tail" (12 min)

Question: How concentrated are reviews?

Takeaway: `takeaways.md`, Long tail.

Slicer: pasted from page 3 (section 8).

| # | visual | fields | title / subtitle | x | y | w | h |
|---|---|---|---|---|---|---|---|
| 1 | Card | [Top 1% review share] | Top 1% of games, share of reviews / selected release years | 20 | 160 | 400 | 96 |
| 2 | Card | [Top 10% review share] | Top 10% of games, share of reviews / selected release years | 440 | 160 | 400 | 96 |
| 3 | Card | [Gini (static)] | Gini coefficient / all games, 2005 to 2025 | 860 | 160 | 400 | 96 |
| 4 | Clustered bar chart | Y-axis: games[review_bucket]; X-axis: [Share of reviews (bucket)], then [Share of games (bucket)]; Tooltips: [Game count] | Share of games and share of reviews by number of reviews / Selected release years; each series sums to 100%. 1M+ = 12 games. | 20 | 276 | 610 | 424 |
| 5 | Line chart | X-axis: games[release_year]; Y-axis: [Top 1% review share] | Top 1% share of reviews by release year / Within each release year, from 2014 (first year with 1,000+ releases); newer games have had less time to collect reviews | 650 | 276 | 610 | 424 |

Visual 4: Y-axis games[review_bucket]; the buckets read 0 at the top to 1M+ at the bottom (Sort axis > review_bucket
ascending). Put [Share of reviews (bucket)] first in the X-axis well and [Share of games (bucket)] second. Colours: share
of reviews navy #1F3A5F, share of games grey #9AA0A6 (Format > Bars > Colors, set by hand if needed). Data labels On
(percent, 1 decimal); X axis and gridlines off; legend top. Both measures divide by the total of all buckets in the
selected years, so each series sums to 100% and the slicer changes the shares but not the bucket order.

Visuals 1 and 2 follow the slicer: they show the top 1% (10%) of the games in the selected years, pooled. With the full
range (2005 to 2025) they show 79.4% and 97.5%.

Visual 5: start the axis at 2014, the first year with 1,000+ releases (1,516 in 2014, 458 in 2013). Filters on this visual >
games[release_year] > Advanced filtering > "is greater than or equal to" 2014 > Apply filter. The slicer can cut the range
further; the value for each year is always within that year. Y axis 0 to 1, percent; axis titles X "Release year",
Y "Top 1% share of reviews".

Not changed by the slicer (labelled "all games, 2005 to 2025"): the Gini card. The Release multiple card on page 2 is
static as well (page 2 has no slicer). The Pareto curve visual no longer exists; the pareto_curve table is not loaded.

Tooltips: drag [Game count] into the Tooltips well, so hovering any bar shows the number of games in that bucket (for 1M+
it shows 12). Note on the 1M+ bucket (decided: kept as its own bucket): it holds only 12 games (0.01% of games, 17.8% of
reviews over 2005 to 2025), so its games bar reads 0.0%; the mockup labels it "12 games" instead, and in Power BI the
tooltip carries the count (the subtitle states it as typed text, so it does not change with the slicer). State "1M+: 12 games" in the report text; the number shrinks further when the
slicer narrows the years.

Check: Top 1% 79.4%, Top 10% 97.5%, Gini 0.976, 2025 top 1% 87.8%. The bucket shares (games and reviews, per bucket) are
in `expected_values.md` section 1c; both series sum to 100%.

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
   to 2025 and the visuals change (the scatter points move). Reset to 2005 to 2025 afterwards.

What the slicer does not change (each says "all games, 2005 to 2025"): the Gini card (static measure) and the Release
multiple card. Overview and Market over time have no slicer, so none of their visuals change.

Slicer-aware check (`expected_values.md` section 8): set the slider to 2015 to 2019. On any of the four pages add a
temporary Card with [Game count], read the value and compare it with the table "Release years 2015 to 2019" in section 8
(also Success rate and Share invisible if time allows), then delete the card. On the Long tail page compare Top 1% and
Top 10% review share and the bucket shares with the same section. Repeat once for 2020 to 2025. Reset the slider to 2005
to 2025.

## 9. Final check and save (5 min)

1. Walk through the six pages with the slicer at 2005 to 2025: values equal the checks above.
2. Delete (or hide) the Check page and any temporary card.
3. Confirm titles and subtitles contain "games with 10+ reviews" on every visual using a (10+ reviews) measure, the success
   rate, the success-rate gap, the cumulative line and the tag bar, and "all games, 2005 to 2025" on the Gini card and the
   Release multiple card.
4. Count: at most four cards per page and about two charts per page (three on Indie vs Studio).
5. File > Save as > `steam_dashboard.pbix` (on the USB stick as well). File > Export > Export to PDF if a PDF is wanted.

## Troubleshooting

**Relationship errors**

- "A relationship cannot be created because the columns do not match": data types differ (one is Text). Fix both columns to
  Whole number (app_id) or Date (release_date, date) in Power Query, then Close & Apply.
- "Many-to-many" appears instead of one to many: the column on the "one" side has duplicates or blanks. In games and
  calendar the key columns are unique; a duplicate means the wrong file or a double load (the query ran twice). Delete the
  table and reload.
- "Ambiguity in relationship paths" or a warning after setting Both: change only relationships 3, 4 and 5 to Both and nothing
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
  games. Fields from game_genre, game_tag and indie_group need relationships 3, 4 and 5 with direction Both. Fields from
  review_velocity with a games field in the legend need relationship 2.
- Cumulative month share is blank or flat: the legend field must come from games (publishing_type) and the X field from
  review_velocity (month); if both come from games, the median is taken over the whole table.
- Funnel shows the same value for all three stages, or only one stage: funnel_stage must have no relationship (delete any
  line Power BI created) and the Values field must be [Funnel value], not a column.
- The two indie column charts show the same bars for both definitions, or an extra blank group: check relationship 5
  (games to indie_group, direction Both) and that the axis is indie_group[definition] and the legend
  indie_group[group_label], both from indie_group, not from games.
- Success rate gap (pp) differs from 4.7 pp by a small amount: the measure must filter on games[publishing_type], not on
  is_self_published = FALSE() (a blank equals FALSE() in DAX and adds the 635 blank games).
- The scatter has no log option: [Game count] must be in X-axis as a measure and the visual must be a Scatter chart.
- An opinion tag (for example Classic) is on the tag bar: [Success rate (500+ games)] was pasted from an older version
  without the is_opinion_tag test, or game_tag[is_opinion_tag] was not loaded (re-paste measures.tmdl and reload game_tag).
- The tag bar shows fewer or more than 15 bars: the Top N filter must use [Success rate (500+ games)] as the value
  (not Game count), and a tie at rank 15 adds a bar; see expected_values.md, section 6.
- A bucket is out of order (1M+ second): Sort by column for review_bucket was not set (model_setup.md, section G).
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
