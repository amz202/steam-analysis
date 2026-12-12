# Model setup

Folder layout on the USB stick (copy the whole `powerbi` folder):

```
powerbi/
  data/            Parquet and CSV files (one pair per table)
  m_queries.md     Power Query code for every table, Parquet and CSV variants, plus the expected column types
  measures.tmdl    all measures for the TMDL view
  measures.dax     the same measures for manual entry
  theme.json       report theme
  expected_values.md   values to check against
  build_guide.md   click-by-click guide
```

Tables loaded for the six pages: games, game_genre, game_tag, review_velocity, calendar, pareto_curve. The files
rec_summary and long_tail are optional: no planned page uses them, do not load them.

Rows to expect: games 114,003; game_genre 328,415; game_tag 1,178,643; review_velocity 362,832; calendar 7,670;
pareto_curve 1,001.

## A. Options to set before loading (once)

1. File > Options and settings > Options > Current File > Data Load > Time intelligence: untick "Auto date/time".
2. Same page > Relationships: untick "Autodetect new relationships after data is loaded" (Current File section). All
   relationships are made by hand below.
3. Click OK.

## B. Parameter DataFolder (one path for everything)

1. Home > Transform data (opens Power Query Editor).
2. Home > Manage Parameters > New Parameter.
3. Name: `DataFolder`. Type: Text. Suggested values: Any value. Current value: the Windows path of the data folder,
   for example `D:\powerbi\data`. No trailing backslash, no quotes.
4. OK. When the path changes (another drive letter), change only this value: Home > Manage Parameters > Edit
   Parameters.

## C. Load the tables from Parquet (default)

Repeat for each of the six tables, using the Parquet block from `m_queries.md`:

1. In Power Query Editor: Home > New Source > Blank Query.
2. Home > Advanced Editor. Delete all text, paste the Parquet block for the table, click Done.
3. In the Queries pane on the left, rename the query (right-click > Rename) to exactly the table name: `games`,
   `game_genre`, `game_tag`, `review_velocity`, `calendar`, `pareto_curve`.
4. Check that no yellow warning or error bar appears. If Power BI asks for credentials or privacy levels, choose
   Ignore privacy levels / Anonymous, File access.
5. After the sixth table: Home > Close & Apply. Loading takes 1 to 3 minutes (game_tag has 1.18 million rows).

Each Parquet block is two lines: `Source = Parquet.Document(File.Contents(DataFolder & "\games.parquet"))`.

## D. Fallback: load from CSV

Use this if the Parquet connector fails (error text such as "DataFormat.Error" or "Parquet ... not supported").

1. Same steps as C, but paste the CSV block from `m_queries.md`. These blocks read UTF-8 with commas, promote the
   first row to headers and set every column type with the culture `en-US`, so a German or other Windows locale
   cannot turn 0.818 or ISO dates into text.
2. If you already loaded some tables from Parquet, open each query in the Advanced Editor and replace its text with the
   CSV block; keep the query name.
3. Mixed use is fine (one table CSV, others Parquet) because both variants give identical column names and types.

## E. Relationships

Open Model view (third icon on the left bar). Create each relationship by dragging the column from the first table onto
the column of the second table, then double-click the line to check the settings. Cardinality is "One to many" with the
"one" side on the first table.

| # | from (one side) | to (many side) | cardinality | cross-filter direction | active |
|---|---|---|---|---|---|
| 1 | calendar[date] | games[release_date] | one to many (1:*) | Single | yes |
| 2 | games[app_id] | review_velocity[app_id] | one to many (1:*) | Single | yes |
| 3 | games[app_id] | game_genre[app_id] | one to many (1:*) | Both | yes |
| 4 | games[app_id] | game_tag[app_id] | one to many (1:*) | Both | yes |
| - | pareto_curve | none | | | no relationship on purpose |

Why Both on 3 and 4 only: the genre bar, the genre matrix and the tag bar put `game_genre[genre]` or `game_tag[tag]`
on the axis while counting games. The filter must run from the bridge table back to games, which needs Both. Every other
relationship stays Single from games (filters flow games to the other table). No cycle exists, so Power BI will not
complain about ambiguity.

Why no relationship for pareto_curve: it is a precomputed curve for all games. Unrelated, the release-year slicer
cannot change it. Label it "all games, 2005 to 2025".

If relationship 1 shows "Many to many" or a warning: calendar[date] must be unique (7,670 rows, no duplicates) and the
games[release_date] column must have type Date, not Date/time or Text (see section G).

Optional tables (only if loaded): rec_summary[app_id] would be one to one with games (Power BI forces Both), and
long_tail[app_id] one to one with games. Leave both out.

## F. Mark the calendar as the date table

1. Select the `calendar` table in the Data pane (right side).
2. Table tools > Mark as date table > Date column: `date` > OK.
3. Select calendar[month_name] > Column tools > Sort by column > `month`.

No visual in the guide uses the calendar fields (all pages use `games[release_year]`), but the table is related and marked
as required.

## G. Sort by column

In Data view or with the table selected, select a column, then Column tools > Sort by column:

| table | column | sort by |
|---|---|---|
| games | price_band | price_band_sort |
| games | release_era | release_era_sort |
| games | language_band | language_band_sort |
| calendar | month_name | month |

Result: Free is first and $40+ last; 2005-09 before 2020-25; 1, 2-5, 6-10, 11+.

## H. Summarization (stops Power BI summing identifiers)

Select each column below, Column tools > Summarization > Don't summarize:

- games: app_id, release_year, platform_count, language_count, metacritic, all `*_sort` columns, review_sort_key
- game_genre, game_tag, review_velocity: app_id; review_velocity: month, window_reviews
- calendar: year, quarter, month
- pareto_curve: game_permille

## I. Hide columns (right-click > Hide in report view)

| table | hide |
|---|---|
| games | review_sort_key, price_band_sort, release_era_sort, language_band_sort, owners_boxleiter_low, owners_boxleiter_high |
| game_genre | app_id |
| game_tag | app_id |
| review_velocity | app_id, window_reviews, recommended, pct_recommended (keep month, reviews, month_share visible) |
| calendar | quarter, month, year_month (keep date, year, month_name) |
| pareto_curve | game_permille |
| _Measures | Dummy (hidden by the script) |

Keep visible: all genre flags, ki_population, is_success, is_self_published, has_indie_tag, platform_count, language_band,
release_era, price_band, publishing_type (the fields Key Influencers and the visuals use).

## J. Data types to check after load

For each table, `m_queries.md` lists every column and the type it must show (Column tools > Data type). The ones that
matter most:

| column | must be |
|---|---|
| games[release_date], calendar[date] | Date (not Date/time) |
| games[app_id], game_genre[app_id], game_tag[app_id], review_velocity[app_id] | Whole number |
| games[price], pct_positive, owners_midpoint | Decimal number |
| games[is_self_published], has_indie_tag, is_success, is_invisible, ki_population, genre_* | True/False |
| games[release_year], platform_count, review_velocity[month] | Whole number |
| games[release_era], language_band, price_band, publishing_type | Text |
| review_velocity[month_share], pareto_curve[cum_review_share], pareto_curve[game_percentile] | Decimal number |

If a True/False column shows as Text after a CSV load, set the type manually in Power Query (Transform > Data Type >
True/False) and Close & Apply.

## K. Add the measures

See build_guide.md, step 6 (TMDL) or measures.dax. All measures live in the table `_Measures`.
