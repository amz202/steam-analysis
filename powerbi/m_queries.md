# Power Query (M) code for every table

Generated 2026-12-13 00:34 by scripts/06_powerbi_prep.py from the written files, so column names and types match the data exactly. Use one variant for all tables: Parquet (default) or CSV (fallback). The parameter DataFolder (Text) holds the folder, with no trailing backslash, for example D:\powerbi\data. Paste each block into a Blank Query (Advanced Editor) and name the query exactly as the table name in the heading.

Parameter DataFolder, as it appears in the Advanced Editor if created as a query instead of through Manage Parameters:

```
"D:\powerbi\data" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]
```


## games

Parquet:

```
let
    Source = Parquet.Document(File.Contents(DataFolder & "\games.parquet"))
in
    Source
```

CSV:

```
let
    Source = Csv.Document(File.Contents(DataFolder & "\games.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"app_id", Int64.Type}, {"name", type text}, {"release_date", type date}, {"release_year", Int64.Type}, {"price", type number}, {"price_band", type text}, {"owners_midpoint", type number}, {"positive", Int64.Type}, {"negative", Int64.Type}, {"total_reviews", Int64.Type}, {"pct_positive", type number}, {"is_invisible", type logical}, {"median_playtime", type number}, {"metacritic", Int64.Type}, {"developer", type text}, {"developer_count", Int64.Type}, {"publisher", type text}, {"publisher_count", Int64.Type}, {"windows", type logical}, {"mac", type logical}, {"linux", type logical}, {"language_count", Int64.Type}, {"is_self_published", type logical}, {"has_indie_tag", type logical}, {"is_success", type logical}, {"owners_boxleiter_low", Int64.Type}, {"owners_boxleiter_high", Int64.Type}, {"release_era", type text}, {"release_era_sort", Int64.Type}, {"platform_count", Int64.Type}, {"language_band", type text}, {"language_band_sort", Int64.Type}, {"price_band_sort", Int64.Type}, {"ki_population", type logical}, {"genre_indie", type logical}, {"genre_casual", type logical}, {"genre_action", type logical}, {"genre_adventure", type logical}, {"genre_simulation", type logical}, {"genre_strategy", type logical}, {"genre_rpg", type logical}, {"genre_free_to_play", type logical}, {"genre_early_access", type logical}, {"genre_sports", type logical}, {"publishing_type", type text}, {"review_sort_key", Int64.Type}, {"review_bucket", type text}, {"review_bucket_sort", Int64.Type}}, "en-US")
in
    Typed
```


**Column types to check after load: games**

| column | type_in_power_bi |
|---|---|
| app_id | Whole number |
| name | Text |
| release_date | Date |
| release_year | Whole number |
| price | Decimal number |
| price_band | Text |
| owners_midpoint | Decimal number |
| positive | Whole number |
| negative | Whole number |
| total_reviews | Whole number |
| pct_positive | Decimal number |
| is_invisible | True/False |
| median_playtime | Decimal number |
| metacritic | Whole number |
| developer | Text |
| developer_count | Whole number |
| publisher | Text |
| publisher_count | Whole number |
| windows | True/False |
| mac | True/False |
| linux | True/False |
| language_count | Whole number |
| is_self_published | True/False |
| has_indie_tag | True/False |
| is_success | True/False |
| owners_boxleiter_low | Whole number |
| owners_boxleiter_high | Whole number |
| release_era | Text |
| release_era_sort | Whole number |
| platform_count | Whole number |
| language_band | Text |
| language_band_sort | Whole number |
| price_band_sort | Whole number |
| ki_population | True/False |
| genre_indie | True/False |
| genre_casual | True/False |
| genre_action | True/False |
| genre_adventure | True/False |
| genre_simulation | True/False |
| genre_strategy | True/False |
| genre_rpg | True/False |
| genre_free_to_play | True/False |
| genre_early_access | True/False |
| genre_sports | True/False |
| publishing_type | Text |
| review_sort_key | Whole number |
| review_bucket | Text |
| review_bucket_sort | Whole number |


## game_genre

Parquet:

```
let
    Source = Parquet.Document(File.Contents(DataFolder & "\game_genre.parquet"))
in
    Source
```

CSV:

```
let
    Source = Csv.Document(File.Contents(DataFolder & "\game_genre.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"app_id", Int64.Type}, {"genre", type text}}, "en-US")
in
    Typed
```


**Column types to check after load: game_genre**

| column | type_in_power_bi |
|---|---|
| app_id | Whole number |
| genre | Text |


## game_tag

Parquet:

```
let
    Source = Parquet.Document(File.Contents(DataFolder & "\game_tag.parquet"))
in
    Source
```

CSV:

```
let
    Source = Csv.Document(File.Contents(DataFolder & "\game_tag.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"app_id", Int64.Type}, {"tag", type text}, {"votes", Int64.Type}, {"is_opinion_tag", type logical}}, "en-US")
in
    Typed
```


**Column types to check after load: game_tag**

| column | type_in_power_bi |
|---|---|
| app_id | Whole number |
| tag | Text |
| votes | Whole number |
| is_opinion_tag | True/False |


## review_velocity

Parquet:

```
let
    Source = Parquet.Document(File.Contents(DataFolder & "\review_velocity.parquet"))
in
    Source
```

CSV:

```
let
    Source = Csv.Document(File.Contents(DataFolder & "\review_velocity.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"app_id", Int64.Type}, {"month", Int64.Type}, {"reviews", Int64.Type}, {"recommended", Int64.Type}, {"pct_recommended", type number}, {"window_reviews", Int64.Type}, {"month_share", type number}, {"cum_month_share", type number}}, "en-US")
in
    Typed
```


**Column types to check after load: review_velocity**

| column | type_in_power_bi |
|---|---|
| app_id | Whole number |
| month | Whole number |
| reviews | Whole number |
| recommended | Whole number |
| pct_recommended | Decimal number |
| window_reviews | Whole number |
| month_share | Decimal number |
| cum_month_share | Decimal number |


## calendar

Parquet:

```
let
    Source = Parquet.Document(File.Contents(DataFolder & "\calendar.parquet"))
in
    Source
```

CSV:

```
let
    Source = Csv.Document(File.Contents(DataFolder & "\calendar.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"date", type date}, {"year", Int64.Type}, {"quarter", Int64.Type}, {"month", Int64.Type}, {"month_name", type text}, {"year_month", type text}}, "en-US")
in
    Typed
```


**Column types to check after load: calendar**

| column | type_in_power_bi |
|---|---|
| date | Date |
| year | Whole number |
| quarter | Whole number |
| month | Whole number |
| month_name | Text |
| year_month | Text |


## funnel_stage

Parquet:

```
let
    Source = Parquet.Document(File.Contents(DataFolder & "\funnel_stage.parquet"))
in
    Source
```

CSV:

```
let
    Source = Csv.Document(File.Contents(DataFolder & "\funnel_stage.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"stage", type text}, {"stage_sort", Int64.Type}}, "en-US")
in
    Typed
```


**Column types to check after load: funnel_stage**

| column | type_in_power_bi |
|---|---|
| stage | Text |
| stage_sort | Whole number |


## indie_group

Parquet:

```
let
    Source = Parquet.Document(File.Contents(DataFolder & "\indie_group.parquet"))
in
    Source
```

CSV:

```
let
    Source = Csv.Document(File.Contents(DataFolder & "\indie_group.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"app_id", Int64.Type}, {"definition", type text}, {"group_label", type text}}, "en-US")
in
    Typed
```


**Column types to check after load: indie_group**

| column | type_in_power_bi |
|---|---|
| app_id | Whole number |
| definition | Text |
| group_label | Text |


## pareto_curve (optional, not loaded by default)

Parquet:

```
let
    Source = Parquet.Document(File.Contents(DataFolder & "\pareto_curve.parquet"))
in
    Source
```

CSV:

```
let
    Source = Csv.Document(File.Contents(DataFolder & "\pareto_curve.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"game_percentile", type number}, {"cum_review_share", type number}, {"game_permille", Int64.Type}}, "en-US")
in
    Typed
```


**Column types to check after load: pareto_curve**

| column | type_in_power_bi |
|---|---|
| game_percentile | Decimal number |
| cum_review_share | Decimal number |
| game_permille | Whole number |


## rec_summary (optional, not loaded by default)

Parquet:

```
let
    Source = Parquet.Document(File.Contents(DataFolder & "\rec_summary.parquet"))
in
    Source
```

CSV:

```
let
    Source = Csv.Document(File.Contents(DataFolder & "\rec_summary.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"app_id", Int64.Type}, {"rec_total_reviews", Int64.Type}, {"rec_recommended", type number}, {"pct_recommended", type number}, {"median_hours", type number}, {"first_review_date", type date}, {"last_review_date", type date}, {"anchor_date", type date}, {"anchor_source", type text}, {"has_full_window", type logical}}, "en-US")
in
    Typed
```


**Column types to check after load: rec_summary**

| column | type_in_power_bi |
|---|---|
| app_id | Whole number |
| rec_total_reviews | Whole number |
| rec_recommended | Decimal number |
| pct_recommended | Decimal number |
| median_hours | Decimal number |
| first_review_date | Date |
| last_review_date | Date |
| anchor_date | Date |
| anchor_source | Text |
| has_full_window | True/False |


## long_tail (optional, not loaded by default)

Parquet:

```
let
    Source = Parquet.Document(File.Contents(DataFolder & "\long_tail.parquet"))
in
    Source
```

CSV:

```
let
    Source = Csv.Document(File.Contents(DataFolder & "\long_tail.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"app_id", Int64.Type}, {"review_rank", Int64.Type}, {"cum_review_share", type number}, {"game_percentile", type number}}, "en-US")
in
    Typed
```


**Column types to check after load: long_tail**

| column | type_in_power_bi |
|---|---|
| app_id | Whole number |
| review_rank | Whole number |
| cum_review_share | Decimal number |
| game_percentile | Decimal number |
