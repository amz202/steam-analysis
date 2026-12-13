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

Tables loaded for the six pages (7): games, game_genre, game_tag, review_velocity, calendar, funnel_stage,
indie_group. The files pareto_curve, rec_summary and long_tail stay in the folder but are not loaded: the Pareto
visual was removed in the step 7 redesign and no page uses the other two.

Rows to expect: games 114,003; game_genre 328,415; game_tag 1,178,643; review_velocity 362,832; calendar 7,670;
funnel_stage 3; indie_group 196,622 (86,160 + 27,208 self-published definition, 48,532 + 34,722 Indie tag definition).

What the two new tables are (both written by scripts/06_powerbi_prep.py, nothing is typed in Power BI):
`funnel_stage` (stage, stage_sort) is a disconnected 3-row table: the stage names for the Overview funnel.
`indie_group` (app_id, definition, group_label) has one row per game and indie definition; games with a blank
is_self_published or blank has_indie_tag are not in it for that definition, so no blank group can appear.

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

Repeat for each of the seven tables, using the Parquet block from `m_queries.md`:

1. In Power Query Editor: Home > New Source > Blank Query.
2. Home > Advanced Editor. Delete all text, paste the Parquet block for the table, click Done.
3. In the Queries pane on the left, rename the query (right-click > Rename) to exactly the table name: `games`,
   `game_genre`, `game_tag`, `review_velocity`, `calendar`, `funnel_stage`, `indie_group`.
4. Check that no yellow warning or error bar appears. If Power BI asks for credentials or privacy levels, choose
   Ignore privacy levels / Anonymous, File access.
5. After the seventh table: Home > Close & Apply. Loading takes 1 to 3 minutes (game_tag has 1.18 million rows).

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
| 5 | games[app_id] | indie_group[app_id] | one to many (1:*) | Both | yes |
| - | funnel_stage | none | | | no relationship on purpose |

Why Both on 3, 4 and 5 only: the genre scatter, the tag bar and the two indie column charts put `game_genre[genre]`,
`game_tag[tag]` or `indie_group[definition]` and `indie_group[group_label]` on the axis or legend while counting games.
The filter must run from the bridge table back to games, which needs Both. Every other relationship stays Single from
games (filters flow games to the other table). All three bridges are leaf tables, so no cycle exists and Power BI will
not complain about ambiguity.

Why indie_group is safe with Both: each game has at most one row per definition, so a game is counted once in every
(definition, group) cell. The two definitions are never combined in one cell because `definition` is always on the
axis.

Why no relationship for funnel_stage: the funnel needs a category field with three stage names, and the measure
[Funnel value] picks the count for the stage on the axis with SWITCH. A relationship would filter games by the stage
name and make every stage show the same count.

pareto_curve is no longer loaded. If it was loaded earlier, delete the table (Model view > right-click > Delete from
model) so it does not sit unrelated in the model.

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
| games | review_bucket | review_bucket_sort |

Result: Free is first and $40+ last; 2005-09 before 2020-25; 1, 2-5, 6-10, 11+; review buckets 0, 1-9, 10-99, 100-999,
1k-9.9k, 10k-99.9k, 100k-999k, 1M+ (without this the legend and axis sort alphabetically and "1M+" lands second).

## H. Summarization (stops Power BI summing identifiers)

Select each column below, Column tools > Summarization > Don't summarize:

- games: app_id, release_year, platform_count, language_count, metacritic, all `*_sort` columns (including review_bucket_sort), review_sort_key
- game_genre, game_tag, review_velocity, indie_group: app_id; review_velocity: month, window_reviews
- calendar: year, quarter, month
- funnel_stage: stage_sort

## I. Hide columns (right-click > Hide in report view)

| table | hide |
|---|---|
| games | review_sort_key, price_band_sort, release_era_sort, language_band_sort, review_bucket_sort, owners_boxleiter_low, owners_boxleiter_high |
| game_genre | app_id |
| game_tag | app_id, is_opinion_tag (only the measure [Success rate (500+ games)] uses it) |
| review_velocity | app_id, window_reviews, recommended, pct_recommended, month_share (keep month, reviews, cum_month_share visible) |
| calendar | quarter, month, year_month (keep date, year, month_name) |
| indie_group | app_id |
| funnel_stage | stage_sort |
| _Measures | Dummy (hidden by the script) |

Keep visible: all genre flags, ki_population, is_success, is_self_published, has_indie_tag, platform_count, language_band,
release_era, price_band, review_bucket, publishing_type (the fields Key Influencers and the visuals use).

## J. Data types to check after load

For each table, `m_queries.md` lists every column and the type it must show (Column tools > Data type). The ones that
matter most:

| column | must be |
|---|---|
| games[release_date], calendar[date] | Date (not Date/time) |
| games[app_id], game_genre[app_id], game_tag[app_id], review_velocity[app_id] | Whole number |
| games[price], pct_positive, owners_midpoint | Decimal number |
| games[is_self_published], has_indie_tag, is_success, is_invisible, ki_population, genre_*; game_tag[is_opinion_tag] | True/False |
| games[release_year], platform_count, review_velocity[month] | Whole number |
| games[release_era], language_band, price_band, review_bucket, publishing_type | Text |
| games[review_bucket_sort], funnel_stage[stage_sort] | Whole number |
| indie_group[definition], indie_group[group_label], funnel_stage[stage] | Text |
| review_velocity[month_share], review_velocity[cum_month_share] | Decimal number |

If a True/False column shows as Text after a CSV load, set the type manually in Power Query (Transform > Data Type >
True/False) and Close & Apply.

## K. Add the measures

See build_guide.md, step 6 (TMDL) or measures.dax. All measures live in the table `_Measures`.
