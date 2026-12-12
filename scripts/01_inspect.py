#!/usr/bin/env python3
"""Step 1: inspect the raw data (no transformation, no output tables).

Reads ../data (read-only), writes reports/01_inspect.md and the rebuildable cache
interim/inspect_games_slim.parquet.

- games.json (1 GB, one JSON object keyed by app_id) is streamed with ijson.kvitems, so memory
  stays constant. Only a slim set of fields is kept and written to Parquet; all statistics are
  then DuckDB SQL over that Parquet.
- recommendations.csv (41M rows) is only ever touched by DuckDB.

Run from the project root: python scripts/01_inspect.py
"""
import time
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import duckdb
import ijson
import pyarrow as pa
import pyarrow.parquet as pq

T0 = time.perf_counter()

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT.parent / "data"
FG_JSON = DATA / "fronkongames" / "games.json"
REC_CSV = DATA / "kozyriev" / "recommendations.csv"
KZ_GAMES = DATA / "kozyriev" / "games.csv"
KZ_META = DATA / "kozyriev" / "games_metadata.json"
SLIM = ROOT / "interim" / "inspect_games_slim.parquet"
REPORT = ROOT / "reports" / "01_inspect.md"
DUCK_TMP = ROOT / "interim" / "duckdb_tmp"

BATCH = 20_000

# ---------------------------------------------------------------------------
# Report helpers
# ---------------------------------------------------------------------------
md = []


def fmt(v):
    if v is None:
        return "NULL"
    try:
        if v != v:  # NaN
            return "NULL"
    except Exception:
        pass
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, int):
        return f"{v:,}"
    if isinstance(v, float):
        return f"{int(v):,}" if v == int(v) and abs(v) < 1e15 else f"{v:,.3f}"
    return str(v).replace("|", "\\|").replace("\n", " ")


def table(df, caption=None):
    if caption:
        md.append(f"\n**{caption}**\n")
    if df is None or len(df) == 0:
        md.append("_(no rows)_\n")
        return
    cols = list(df.columns)
    md.append("| " + " | ".join(str(c) for c in cols) + " |")
    md.append("|" + "|".join("---" for _ in cols) + "|")
    for row in df.itertuples(index=False):
        md.append("| " + " | ".join(fmt(v) for v in row) + " |")
    md.append("")


def h(level, title):
    md.append("\n" + "#" * level + " " + title + "\n")


def p(text):
    md.append(text + "\n")


def stage(msg):
    print(f"[{time.perf_counter() - T0:7.1f}s] {msg}", flush=True)


# ---------------------------------------------------------------------------
# 1. Stream games.json into a slim Parquet
# ---------------------------------------------------------------------------
def is_empty(v):
    if v is None:
        return True
    if isinstance(v, str):
        return v.strip() == ""
    if isinstance(v, (list, dict)):
        return len(v) == 0
    return False


coerce_fail = Counter()


def to_str(v, f):
    if v is None:
        return None
    if isinstance(v, str):
        return v
    coerce_fail[f] += 1
    return None


def to_dbl(v, f):
    if v is None:
        return None
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v)
    coerce_fail[f] += 1
    return None


def to_int(v, f):
    if v is None:
        return None
    if isinstance(v, bool):
        coerce_fail[f] += 1
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, float) and v == int(v):
        return int(v)
    coerce_fail[f] += 1
    return None


def to_bool(v, f):
    if v is None:
        return None
    if isinstance(v, bool):
        return v
    coerce_fail[f] += 1
    return None


def to_strlist(v, f):
    if v is None:
        return None
    if isinstance(v, list):
        return [str(x) for x in v if x is not None]
    if isinstance(v, dict):  # e.g. tags with votes: keep names only
        return [str(k) for k in v]
    coerce_fail[f] += 1
    return None


SCHEMA = pa.schema([
    ("app_id", pa.string()),
    ("name", pa.string()),
    ("release_date", pa.string()),
    ("price", pa.float64()),
    ("initial_price", pa.float64()),
    ("windows", pa.bool_()),
    ("mac", pa.bool_()),
    ("linux", pa.bool_()),
    ("metacritic_score", pa.int64()),
    ("positive", pa.int64()),
    ("negative", pa.int64()),
    ("estimated_owners", pa.string()),
    ("median_playtime_forever", pa.int64()),
    ("developers", pa.list_(pa.string())),
    ("publishers", pa.list_(pa.string())),
    ("genres", pa.list_(pa.string())),
    ("tags", pa.list_(pa.string())),
    ("n_languages", pa.int64()),
    ("last_updated", pa.string()),
])


def slim_row(app_id, r):
    langs = r.get("supported_languages")
    return {
        "app_id": app_id,
        "name": to_str(r.get("name"), "name"),
        "release_date": to_str(r.get("release_date"), "release_date"),
        "price": to_dbl(r.get("price"), "price"),
        "initial_price": to_dbl(r.get("initial_price"), "initial_price"),
        "windows": to_bool(r.get("windows"), "windows"),
        "mac": to_bool(r.get("mac"), "mac"),
        "linux": to_bool(r.get("linux"), "linux"),
        "metacritic_score": to_int(r.get("metacritic_score"), "metacritic_score"),
        "positive": to_int(r.get("positive"), "positive"),
        "negative": to_int(r.get("negative"), "negative"),
        "estimated_owners": to_str(r.get("estimated_owners"), "estimated_owners"),
        "median_playtime_forever": to_int(r.get("median_playtime_forever"), "median_playtime_forever"),
        "developers": to_strlist(r.get("developers"), "developers"),
        "publishers": to_strlist(r.get("publishers"), "publishers"),
        "genres": to_strlist(r.get("genres"), "genres"),
        "tags": to_strlist(r.get("tags"), "tags"),
        "n_languages": len(langs) if isinstance(langs, list) else None,
        "last_updated": to_str(r.get("last_updated"), "last_updated"),
    }


def stream_games():
    SLIM.parent.mkdir(parents=True, exist_ok=True)
    with open(FG_JSON, "rb") as f:
        first = b""
        while True:
            c = f.read(1)
            if not c or not c.isspace():
                first = c
                break
        f.seek(0)

        types = defaultdict(Counter)
        empties = Counter()
        order = []
        first_rec = None
        n = 0
        non_dict = 0
        non_numeric_keys = 0
        writer = pq.ParquetWriter(SLIM, SCHEMA)
        buf = []
        for app_id, rec in ijson.kvitems(f, "", use_float=True):
            n += 1
            if not app_id.isdigit():
                non_numeric_keys += 1
            if not isinstance(rec, dict):
                non_dict += 1
                continue
            if first_rec is None:
                first_rec = {k: (type(v).__name__, repr(v)[:70]) for k, v in rec.items()}
            for k, v in rec.items():
                if k not in types:
                    order.append(k)
                types[k][type(v).__name__] += 1
                if is_empty(v):
                    empties[k] += 1
            buf.append(slim_row(app_id, rec))
            if len(buf) >= BATCH:
                writer.write_table(pa.Table.from_pylist(buf, schema=SCHEMA))
                buf = []
        if buf:
            writer.write_table(pa.Table.from_pylist(buf, schema=SCHEMA))
        writer.close()
    return dict(first_char=first.decode(), n=n, non_dict=non_dict, non_numeric_keys=non_numeric_keys,
                types=types, empties=empties, order=order, first_rec=first_rec)


def main():
    import pandas as pd  # small results only

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    DUCK_TMP.mkdir(parents=True, exist_ok=True)
    for pth in (FG_JSON, REC_CSV, KZ_GAMES, KZ_META):
        if not pth.exists():
            raise SystemExit(f"Missing input: {pth}")

    stage(f"Streaming {FG_JSON.name} (ijson backend: {ijson.backend})")
    st = stream_games()
    stage(f"Streamed {st['n']:,} top-level entries into {SLIM.relative_to(ROOT)}")

    con = duckdb.connect()
    con.execute("SET memory_limit='16GB'")
    con.execute(f"SET temp_directory='{DUCK_TMP}'")

    def q(sql):
        return con.execute(sql).df()

    def scalar(sql):
        return con.execute(sql).fetchone()[0]

    con.execute(f"CREATE TABLE gs AS SELECT * FROM read_parquet('{SLIM}')")
    con.execute(r"""
        CREATE VIEW g0 AS SELECT *,
          (name IS NOT NULL AND trim(name) <> '') AS has_name,
          CASE
            WHEN release_date IS NULL OR trim(release_date) = '' THEN 'empty'
            WHEN regexp_matches(trim(release_date), '^[A-Za-z]{3,9}\.? \d{1,2}, \d{4}$') THEN 'Mon D, YYYY'
            WHEN regexp_matches(trim(release_date), '^\d{1,2} [A-Za-z]{3,9},? \d{4}$') THEN 'D Mon, YYYY'
            WHEN regexp_matches(trim(release_date), '^[A-Za-z]{3,9}\.? \d{4}$') THEN 'Mon YYYY'
            WHEN regexp_matches(trim(release_date), '^\d{4}$') THEN 'YYYY'
            ELSE 'other'
          END AS date_class,
          CAST(COALESCE(
            try_strptime(trim(release_date), '%b %d, %Y'), try_strptime(trim(release_date), '%B %d, %Y'),
            try_strptime(trim(release_date), '%d %b, %Y'), try_strptime(trim(release_date), '%d %b %Y'),
            try_strptime(trim(release_date), '%d %B, %Y'), try_strptime(trim(release_date), '%d %B %Y')
          ) AS DATE) AS release_dt,
          CAST(COALESCE(try_strptime(trim(release_date), '%b %Y'),
                        try_strptime(trim(release_date), '%B %Y')) AS DATE) AS my_dt,
          try_cast(trim(release_date) AS INTEGER) AS yo_year
        FROM gs
    """)
    con.execute(r"""
        CREATE VIEW g AS SELECT *,
          CASE
            WHEN date_class = 'empty' THEN 'empty'
            WHEN release_dt IS NOT NULL THEN 'full'
            WHEN date_class = 'Mon YYYY' AND my_dt IS NOT NULL THEN 'month_year'
            WHEN date_class = 'YYYY' AND yo_year BETWEEN 1000 AND 3000 THEN 'year_only'
            ELSE 'unparseable'
          END AS date_kind,
          COALESCE(year(release_dt), year(my_dt),
                   CASE WHEN date_class = 'YYYY' AND yo_year BETWEEN 1000 AND 3000 THEN yo_year END) AS year_any,
          COALESCE(positive, 0) + COALESCE(negative, 0) AS n_reviews
        FROM g0
    """)

    total = scalar("SELECT count(*) FROM g")
    run_dt = datetime.now().strftime("%Y-%m-%d %H:%M")

    # ------------------------------------------------------------------
    # Section A: games.json
    # ------------------------------------------------------------------
    h(1, "Step 1: Raw data inspection")
    p(f"Generated {run_dt}. Inspection only, nothing transformed. Runtime is given at the end of the report.")

    h(2, "A. FronkonGames games.json")
    h(3, "A1. Structure")
    kind = {"{": "JSON object", "[": "JSON array"}.get(st["first_char"], f"unknown ({st['first_char']!r})")
    p(f"- Top-level type: {kind}. Entries read with ijson.kvitems (streaming, constant memory): {st['n']:,}.")
    p(f"- Entries whose value is not an object: {st['non_dict']:,}. Keys that are not all digits: {st['non_numeric_keys']:,}.")
    p(f"- File size: {FG_JSON.stat().st_size / 1e9:.2f} GB. Slim cache rows: {total:,}.")
    rows = []
    for k in st["order"]:
        tc = st["types"][k]
        present = sum(tc.values())
        rows.append({
            "field": k,
            "type (first record)": st["first_rec"].get(k, ("", ""))[0],
            "example (first record)": st["first_rec"].get(k, ("", ""))[1],
            "type counts (all records)": ", ".join(f"{t}:{c:,}" for t, c in tc.most_common()),
            "missing key": st["n"] - st["non_dict"] - present,
            "empty/null value": st["empties"][k],
        })
    table(pd.DataFrame(rows), "Every field of one record, with type consistency across all records")
    if coerce_fail:
        table(pd.DataFrame([{"field": k, "values that could not be coerced to the slim type": v}
                            for k, v in coerce_fail.items()]),
              "Coercion failures while slimming (value set to NULL)")
    else:
        p("No coercion failures while slimming (all kept fields had the expected type).")

    # ---- A2 counts and dates
    h(3, "A2. Totals, missing name, release date formats, drop rule")
    p(f"- Total games (entries): **{total:,}**")
    n_noname = scalar("SELECT count(*) FROM g WHERE NOT has_name")
    p(f"- Missing name (null, empty or whitespace): **{n_noname:,}**")
    table(q("""SELECT date_kind, count(*) AS n, round(100.0 * count(*) / (SELECT count(*) FROM g), 3) AS pct
               FROM g GROUP BY 1 ORDER BY n DESC"""),
          "Release date, parse outcome (full = day known; month_year / year_only = partial; unparseable = text I cannot read)")
    table(q("""SELECT date_class AS raw_format, date_kind AS parse_outcome, count(*) AS n,
                      list_slice(list(DISTINCT release_date), 1, 3) AS examples
               FROM g GROUP BY 1, 2 ORDER BY n DESC"""),
          "Raw release_date formats found (regex classification) and parse outcome")
    table(q("""SELECT release_date, count(*) AS n FROM g WHERE date_kind = 'unparseable'
               GROUP BY 1 ORDER BY n DESC LIMIT 15"""),
          "Most common unparseable raw values")
    table(q("""SELECT release_date, date_kind, count(*) AS n FROM g
               WHERE date_kind IN ('month_year', 'year_only') GROUP BY 1, 2 ORDER BY n DESC LIMIT 10"""),
          "Most common month-year / year-only raw values")
    table(q("""SELECT
        count(*) FILTER (WHERE NOT has_name) AS no_name,
        count(*) FILTER (WHERE date_kind = 'empty') AS date_empty,
        count(*) FILTER (WHERE date_kind = 'unparseable') AS date_unparseable,
        count(*) FILTER (WHERE date_kind IN ('month_year', 'year_only')) AS date_partial_only,
        count(*) FILTER (WHERE NOT has_name AND date_kind IN ('empty', 'unparseable')) AS no_name_and_no_date
        FROM g"""), "Drop rule building blocks (no name OR no release date)")
    table(q("""SELECT
        'A: drop if no name OR no full date (month-year and year-only also dropped)' AS variant,
        count(*) FILTER (WHERE NOT has_name OR date_kind <> 'full') AS rows_dropped,
        count(*) FILTER (WHERE has_name AND date_kind = 'full') AS rows_kept FROM g
        UNION ALL SELECT
        'B: drop if no name OR date empty/unparseable (month-year and year-only kept)',
        count(*) FILTER (WHERE NOT has_name OR date_kind IN ('empty', 'unparseable')),
        count(*) FILTER (WHERE has_name AND date_kind IN ('full', 'month_year', 'year_only')) FROM g"""),
          "Rows the drop rule would remove under two readings of 'parseable' (not decided)")

    # ---- A3 years
    h(3, "A3. Release year distribution")
    table(q("""SELECT year_any AS year,
        count(*) FILTER (WHERE date_kind = 'full') AS full_date,
        count(*) FILTER (WHERE date_kind = 'month_year') AS month_year,
        count(*) FILTER (WHERE date_kind = 'year_only') AS year_only,
        count(*) AS total
        FROM g WHERE year_any IS NOT NULL GROUP BY 1 ORDER BY 1"""), "Games per release year (all years present)")
    table(q("""SELECT
        count(*) FILTER (WHERE year_any < 2005) AS before_2005,
        count(*) FILTER (WHERE year_any BETWEEN 2005 AND 2025) AS in_2005_2025,
        count(*) FILTER (WHERE year_any > 2025) AS after_2025,
        count(*) FILTER (WHERE year_any = 2026) AS in_2026,
        count(*) FILTER (WHERE year_any IS NULL) AS no_year
        FROM g"""), "Range summary (2026 and later are counted only, no filtering)")
    table(q("""SELECT strftime(ym, '%Y-%m') AS month,
        count(*) FILTER (WHERE date_kind = 'full') AS full_date,
        count(*) FILTER (WHERE date_kind = 'month_year') AS month_year_only,
        count(*) AS total
        FROM (SELECT *, date_trunc('month', COALESCE(release_dt, my_dt)) AS ym FROM g)
        WHERE year(ym) IN (2024, 2025) GROUP BY ym ORDER BY ym"""),
          "Releases per month, 2024 and 2025 (to judge whether 2025 is complete)")

    # ---- A4 null rates
    h(3, "A4. Null / empty rate per needed field")
    specs = [("name", "str"), ("release_date", "str"), ("price", "num"), ("estimated_owners", "str"),
             ("positive", "num"), ("negative", "num"), ("median_playtime_forever", "num"),
             ("metacritic_score", "num"), ("developers", "list"), ("publishers", "list"),
             ("genres", "list"), ("tags", "list"), ("windows", "bool"), ("mac", "bool"), ("linux", "bool"),
             ("n_languages", "num")]
    parts = []
    for col, kd in specs:
        if kd == "str":
            e, z = f"count(*) FILTER (WHERE {col} IS NOT NULL AND trim({col}) = '')", "NULL"
        elif kd == "list":
            e, z = f"count(*) FILTER (WHERE {col} IS NOT NULL AND len({col}) = 0)", "NULL"
        elif kd == "num":
            e, z = "NULL", f"count(*) FILTER (WHERE {col} = 0)"
        else:
            e, z = "NULL", f"count(*) FILTER (WHERE {col} = false)"
        parts.append(f"SELECT '{col}' AS field, count(*) FILTER (WHERE {col} IS NULL) AS nulls, "
                     f"{e} AS empty_string_or_list, {z} AS zero_or_false, count(*) AS total FROM g")
    df = q(" UNION ALL ".join(parts))
    df["missing_pct (null + empty)"] = ((df["nulls"] + df["empty_string_or_list"].fillna(0)) / df["total"] * 100).round(2)
    table(df, "Null / empty / zero counts (zero is not necessarily missing; shown for judgement). n_languages = length of supported_languages")

    # ---- A5 owners
    h(3, "A5. Owner brackets")
    table(q("""SELECT estimated_owners AS bracket, count(*) AS n,
        round(100.0 * count(*) / (SELECT count(*) FROM g), 2) AS pct,
        try_cast(split_part(estimated_owners, ' - ', 1) AS BIGINT) AS lower_bound
        FROM g GROUP BY 1 ORDER BY lower_bound NULLS FIRST"""), "Bracket values and counts")
    bad_br = scalar("SELECT count(*) FROM g WHERE try_cast(split_part(estimated_owners, ' - ', 1) AS BIGINT) IS NULL")
    p(f"- Brackets not matching 'A - B' with numeric A: **{bad_br:,}**")
    table(q("""SELECT
        count(*) FILTER (WHERE estimated_owners = '0 - 0') AS in_0_0_bracket,
        round(100.0 * count(*) FILTER (WHERE estimated_owners = '0 - 0') / count(*), 2) AS pct_of_all,
        count(*) FILTER (WHERE estimated_owners = '0 - 0' AND n_reviews = 0) AS with_0_reviews,
        count(*) FILTER (WHERE estimated_owners = '0 - 0' AND n_reviews BETWEEN 1 AND 9) AS with_1_to_9_reviews,
        count(*) FILTER (WHERE estimated_owners = '0 - 0' AND n_reviews >= 10) AS with_10_plus_reviews
        FROM g"""), 'Games in the "0 - 0" bracket, cross-tabbed with review count')

    # ---- A6 genres / tags
    h(3, "A6. Genres and tags")
    table(q("""SELECT genre, count(*) AS games FROM
        (SELECT unnest(list_distinct(genres)) AS genre FROM g) GROUP BY 1 ORDER BY games DESC"""),
          "All distinct genres, games per genre")
    p(f"- Games with no genre: **{scalar('SELECT count(*) FROM g WHERE genres IS NULL OR len(genres) = 0'):,}**")
    ntag = scalar("SELECT count(DISTINCT t) FROM (SELECT unnest(tags) AS t FROM g)")
    p(f"- Distinct tags: **{ntag:,}**. Tags field type counts: "
      f"{', '.join(f'{t}:{c:,}' for t, c in st['types']['tags'].most_common())} "
      f"(a dict would mean vote counts are available; a list means they are not).")
    p(f"- Games with no tags: **{scalar('SELECT count(*) FROM g WHERE tags IS NULL OR len(tags) = 0'):,}**")
    table(q("""SELECT tag, count(*) AS games FROM
        (SELECT unnest(list_distinct(tags)) AS tag FROM g) GROUP BY 1 ORDER BY games DESC, tag LIMIT 30"""),
          "Top 30 tags by game count")

    # ---- A7 price
    h(3, "A7. Price")
    table(q("""SELECT count(*) AS games, count(*) FILTER (WHERE price IS NULL) AS null_price,
        count(*) FILTER (WHERE price = 0) AS free,
        count(*) FILTER (WHERE price < 0) AS negative,
        min(price) AS min_price, min(price) FILTER (WHERE price > 0) AS min_paid, max(price) AS max_price,
        median(price) FILTER (WHERE price > 0) AS median_paid
        FROM g"""), "Price summary (USD per CLAUDE.md; the file has no currency field)")
    table(q("""SELECT app_id, name, price, initial_price FROM g ORDER BY price DESC NULLS LAST LIMIT 10"""),
          "10 highest prices")
    table(q("""SELECT price, count(*) AS n FROM g WHERE price > 0 GROUP BY 1 ORDER BY n DESC LIMIT 15"""),
          "15 most common non-zero prices")
    table(q("""SELECT
        count(*) FILTER (WHERE price > initial_price) AS price_above_initial,
        count(*) FILTER (WHERE price < initial_price) AS price_below_initial_discounted,
        count(*) FILTER (WHERE abs(price * 100 - round(price * 100)) > 1e-6) AS more_than_2_decimals,
        count(*) FILTER (WHERE price >= 100) AS price_100_plus,
        count(*) FILTER (WHERE price >= 1000) AS price_1000_plus
        FROM g"""), "Heuristic checks for non-USD or odd values (descriptive thresholds only)")

    # ---- A8 reviews
    h(3, "A8. Reviews (positive + negative)")
    table(q("""SELECT CASE WHEN n_reviews = 0 THEN '0' WHEN n_reviews BETWEEN 1 AND 9 THEN '1-9' ELSE '>=10' END AS bucket,
        count(*) AS games, round(100.0 * count(*) / (SELECT count(*) FROM g), 2) AS pct
        FROM g GROUP BY 1 ORDER BY min(n_reviews)"""), "Games by review count bucket")
    p(f"- Games with null positive or negative: **{scalar('SELECT count(*) FROM g WHERE positive IS NULL OR negative IS NULL'):,}**; "
      f"negative values: **{scalar('SELECT count(*) FROM g WHERE positive < 0 OR negative < 0'):,}**")

    # ---- A9 dev / pub
    h(3, "A9. Developer / publisher storage and equality (measured only, no rule chosen)")
    p("- Field type counts. developers: " + ", ".join(f"{t}:{c:,}" for t, c in st["types"]["developers"].most_common())
      + ". publishers: " + ", ".join(f"{t}:{c:,}" for t, c in st["types"]["publishers"].most_common()) + ".")
    con.execute("""CREATE VIEW dp AS SELECT app_id, name, developers, publishers,
        COALESCE(len(developers), 0) AS nd, COALESCE(len(publishers), 0) AS np,
        list_transform(COALESCE(developers, []), lambda x: lower(trim(x))) AS dn,
        list_transform(COALESCE(publishers, []), lambda x: lower(trim(x))) AS pn FROM g""")
    table(q("""SELECT CASE WHEN nd = 0 THEN '0' WHEN nd = 1 THEN '1' ELSE '2+' END AS developers,
        CASE WHEN np = 0 THEN '0' WHEN np = 1 THEN '1' ELSE '2+' END AS publishers, count(*) AS games
        FROM dp GROUP BY 1, 2 ORDER BY 1, 2"""), "Games by number of developers x number of publishers")
    table(q("""SELECT
        count(*) FILTER (WHERE nd >= 2) AS multi_developer_games,
        count(*) FILTER (WHERE np >= 2) AS multi_publisher_games,
        count(*) FILTER (WHERE nd >= 2 OR np >= 2) AS either_multi
        FROM dp"""), "Games with multiple developers or publishers")
    table(q("""SELECT
        count(*) AS single_dev_and_single_pub,
        count(*) FILTER (WHERE developers[1] = publishers[1]) AS exact_equal,
        count(*) FILTER (WHERE dn[1] = pn[1]) AS equal_after_lower_trim,
        count(*) FILTER (WHERE dn[1] = pn[1] AND developers[1] <> publishers[1]) AS gained_by_normalization
        FROM dp WHERE nd = 1 AND np = 1"""), "Single developer and single publisher: dev == publisher")
    table(q("""SELECT
        count(*) AS multi_valued_with_both_nonempty,
        count(*) FILTER (WHERE list_sort(list_distinct(dn)) = list_sort(list_distinct(pn))) AS same_set_after_lower_trim,
        count(*) FILTER (WHERE len(list_intersect(dn, pn)) > 0) AS at_least_one_name_in_common,
        count(*) FILTER (WHERE len(list_distinct(dn)) = 1 AND len(list_distinct(pn)) = 1 AND dn[1] = pn[1]) AS collapse_to_equal_single
        FROM dp WHERE (nd >= 2 OR np >= 2) AND nd >= 1 AND np >= 1"""),
          "Multi-valued games (either side has 2+ names): how often the sets match")
    table(q("""SELECT app_id, name, developers, publishers FROM dp WHERE nd >= 2 OR np >= 2
        ORDER BY hash(app_id) LIMIT 8"""), "A few multi-valued examples (hash-ordered sample)")

    # ---- A10 duplicates
    h(3, "A10. Duplicates")
    table(q("""SELECT count(*) AS app_ids_appearing_more_than_once, COALESCE(sum(c), 0) AS rows_involved,
        COALESCE(sum(c - 1), 0) AS extra_rows FROM (SELECT app_id, count(*) AS c FROM g GROUP BY 1 HAVING c > 1)"""),
          "Duplicate app_ids in games.json (duplicate JSON keys are kept by the streaming read)")
    table(q("""SELECT count(*) AS name_date_groups_with_dups, COALESCE(sum(c), 0) AS rows_involved,
        COALESCE(sum(c - 1), 0) AS extra_rows
        FROM (SELECT lower(trim(name)) AS nm, trim(release_date) AS rd, count(*) AS c FROM g
              WHERE has_name AND date_kind <> 'empty' GROUP BY 1, 2 HAVING c > 1)"""),
          "Duplicate (name, release_date) pairs, name compared lower-cased and trimmed, only rows with a name and a date")
    table(q("""SELECT lower(trim(name)) AS name, trim(release_date) AS release_date, count(*) AS n,
        list_slice(list(app_id), 1, 5) AS app_ids FROM g WHERE has_name AND date_kind <> 'empty'
        GROUP BY 1, 2 HAVING n > 1 ORDER BY n DESC, 1 LIMIT 15"""), "Largest duplicate (name, date) groups")
    table(q("""SELECT count(*) AS dup_groups_where_all_rows_have_reviews_below_10 FROM
        (SELECT lower(trim(name)) AS nm, trim(release_date) AS rd, max(n_reviews) AS mx FROM g
         WHERE has_name AND date_kind <> 'empty' GROUP BY 1, 2 HAVING count(*) > 1) WHERE mx < 10"""),
          "How many duplicate (name, date) groups consist only of games with fewer than 10 reviews (descriptive)")

    stage("games.json sections done")

    # ------------------------------------------------------------------
    # Section B: Kozyriev
    # ------------------------------------------------------------------
    h(2, "B. Kozyriev")
    stage("Loading recommendations.csv into DuckDB (full type sniff, then one scan)")
    con.execute(f"CREATE TABLE rec AS SELECT * FROM read_csv('{REC_CSV}', header=true, sample_size=-1)")
    desc = q("DESCRIBE rec")[["column_name", "column_type"]]
    if dict(zip(desc.column_name, desc.column_type)).get("date") != "DATE":
        con.execute("ALTER TABLE rec ALTER date TYPE DATE USING try_cast(date AS DATE)")
        p("Note: the date column was not auto-detected as DATE; it was cast with try_cast (invalid values become NULL).")
        desc = q("DESCRIBE rec")[["column_name", "column_type"]]
    h(3, "B1. recommendations.csv")
    stage("recommendations.csv loaded")
    nrec = scalar("SELECT count(*) FROM rec")
    p(f"- Rows: **{nrec:,}**. File size {REC_CSV.stat().st_size / 1e9:.2f} GB.")
    table(desc, "Columns and detected types")
    nulls = ", ".join(f'count(*) FILTER (WHERE "{c}" IS NULL) AS "{c}"' for c in desc.column_name)
    table(q(f"SELECT {nulls} FROM rec"), "Null counts per column")
    table(q("""SELECT min(date) AS min_date, max(date) AS max_date, count(DISTINCT app_id) AS distinct_app_ids,
        count(DISTINCT user_id) AS distinct_user_ids FROM rec"""), "Date range and distinct ids")
    table(q("""SELECT is_recommended, count(*) AS n, round(100.0 * count(*) / (SELECT count(*) FROM rec), 2) AS pct
        FROM rec GROUP BY 1 ORDER BY 1"""), "is_recommended split")
    table(q("""SELECT min(hours) AS min_hours, quantile_cont(hours, 0.5) AS median_hours,
        quantile_cont(hours, 0.99) AS p99_hours, max(hours) AS max_hours,
        count(*) FILTER (WHERE hours = 0) AS zero_hours, count(*) FILTER (WHERE hours < 0) AS negative_hours
        FROM rec"""), "hours distribution")
    table(q("""SELECT year(date) AS year, count(*) AS reviews FROM rec GROUP BY 1 ORDER BY 1"""), "Reviews per year")
    table(q("""SELECT strftime(date_trunc('month', date), '%Y-%m') AS month, count(*) AS reviews FROM rec
        GROUP BY date_trunc('month', date) ORDER BY date_trunc('month', date) DESC LIMIT 12"""),
          "Reviews per month, last 12 months of the data (check for a partial final month)")
    con.execute("""CREATE TABLE rec_app AS SELECT app_id, count(*) AS n, min(date) AS first_date, max(date) AS last_date
        FROM rec GROUP BY app_id""")
    rmin, rmax = con.execute("SELECT min(date), max(date) FROM rec").fetchone()

    h(3, "B2. games.csv and games_metadata.json (columns and row counts only)")
    con.execute(f"CREATE TABLE kzg AS SELECT * FROM read_csv('{KZ_GAMES}', header=true, sample_size=-1)")
    p(f"- games.csv rows: **{scalar('SELECT count(*) FROM kzg'):,}**; distinct app_id: "
      f"**{scalar('SELECT count(DISTINCT app_id) FROM kzg'):,}**")
    table(q("DESCRIBE kzg")[["column_name", "column_type"]], "games.csv columns")
    con.execute(f"CREATE TABLE kzm AS SELECT * FROM read_json('{KZ_META}', format='auto')")
    p(f"- games_metadata.json rows: **{scalar('SELECT count(*) FROM kzm'):,}**; distinct app_id: "
      f"**{scalar('SELECT count(DISTINCT app_id) FROM kzm'):,}**")
    table(q("DESCRIBE kzm")[["column_name", "column_type"]], "games_metadata.json columns")
    stage("Kozyriev sections done")

    # ------------------------------------------------------------------
    # Section C: overlap
    # ------------------------------------------------------------------
    h(2, "C. Overlap between the datasets")
    con.execute("""CREATE TABLE fgid AS SELECT try_cast(app_id AS BIGINT) AS id, name, has_name, date_kind, release_dt,
        genres, n_reviews FROM g WHERE try_cast(app_id AS BIGINT) IS NOT NULL
        QUALIFY row_number() OVER (PARTITION BY try_cast(app_id AS BIGINT)) = 1""")
    con.execute("CREATE TABLE kzgid AS SELECT DISTINCT app_id AS id FROM kzg")
    p(f"- Distinct FronkonGames app_ids: **{scalar('SELECT count(*) FROM fgid'):,}** (duplicates collapsed to one row for the overlap work).")
    table(q("""SELECT 'recommendations.csv' AS kozyriev_source,
        count(*) FILTER (WHERE f.id IS NOT NULL AND k.app_id IS NOT NULL) AS in_both,
        count(*) FILTER (WHERE k.app_id IS NULL) AS only_fronkongames,
        count(*) FILTER (WHERE f.id IS NULL) AS only_kozyriev
        FROM fgid f FULL JOIN rec_app k ON f.id = k.app_id
        UNION ALL SELECT 'games.csv',
        count(*) FILTER (WHERE f.id IS NOT NULL AND k.id IS NOT NULL),
        count(*) FILTER (WHERE k.id IS NULL), count(*) FILTER (WHERE f.id IS NULL)
        FROM fgid f FULL JOIN kzgid k ON f.id = k.id"""), "app_id overlap")
    table(q("""SELECT
        (SELECT count(*) FROM rec_app WHERE app_id IN (SELECT id FROM kzgid)) AS recommendation_ids_also_in_games_csv,
        (SELECT count(*) FROM rec_app WHERE app_id NOT IN (SELECT id FROM kzgid)) AS recommendation_ids_not_in_games_csv"""),
          "Kozyriev internal consistency")
    table(q("""SELECT sum(k.n) AS total_reviews,
        sum(k.n) FILTER (WHERE f.id IS NOT NULL) AS reviews_on_fg_ids,
        round(100.0 * sum(k.n) FILTER (WHERE f.id IS NOT NULL) / sum(k.n), 3) AS pct_on_fg_ids,
        round(100.0 * sum(k.n) FILTER (WHERE f.has_name AND f.date_kind = 'full') / sum(k.n), 3) AS pct_on_fg_ids_with_name_and_full_date,
        round(100.0 * sum(k.n) FILTER (WHERE f.has_name AND f.date_kind IN ('full', 'month_year', 'year_only')) / sum(k.n), 3)
          AS pct_on_fg_ids_with_name_and_any_parseable_date
        FROM rec_app k LEFT JOIN fgid f ON f.id = k.app_id"""), "Share of the recommendation rows that belong to overlapping app_ids")

    h(3, "C1. Reviews dated before the FronkonGames release date (Early Access signal)")
    con.execute("""CREATE TABLE ov AS SELECT f.id AS app_id, f.name, f.release_dt, f.genres, k.n, k.first_date, k.last_date
        FROM fgid f JOIN rec_app k ON k.app_id = f.id""")
    p(f"- Overlapping games: **{scalar('SELECT count(*) FROM ov'):,}**; of these with a full FronkonGames release date: "
      f"**{scalar('SELECT count(*) FROM ov WHERE release_dt IS NOT NULL'):,}** (the rest cannot be tested here).")
    table(q("""SELECT count(*) AS games_with_full_date,
        count(*) FILTER (WHERE first_date < release_dt) AS first_review_before_release,
        round(100.0 * count(*) FILTER (WHERE first_date < release_dt) / count(*), 2) AS pct,
        count(*) FILTER (WHERE first_date < release_dt AND list_contains(genres, 'Early Access')) AS of_which_early_access_genre
        FROM ov WHERE release_dt IS NOT NULL"""), "Games whose first review precedes the release date")
    table(q("""SELECT CASE WHEN d BETWEEN 1 AND 7 THEN '1-7 days' WHEN d BETWEEN 8 AND 30 THEN '8-30 days'
                       WHEN d BETWEEN 31 AND 365 THEN '31-365 days' ELSE '>365 days' END AS first_review_before_release_by,
        count(*) AS games FROM (SELECT date_diff('day', first_date, release_dt) AS d FROM ov
        WHERE release_dt IS NOT NULL AND first_date < release_dt) GROUP BY 1 ORDER BY min(d)"""),
          "Size of the gap (descriptive buckets only, not a threshold)")
    table(q("""SELECT count(*) AS reviews_before_release, round(100.0 * count(*) / (SELECT count(*) FROM rec), 3) AS pct_of_all_reviews
        FROM rec r JOIN ov o ON o.app_id = r.app_id WHERE o.release_dt IS NOT NULL AND r.date < o.release_dt"""),
          "Review rows dated before release")

    h(3, "C2. Release date side note: FronkonGames vs games.csv date_release")
    con.execute("""CREATE TABLE dcmp AS SELECT f.id AS app_id, f.name, f.release_dt AS fg_date,
        try_cast(k.date_release AS DATE) AS kz_date FROM fgid f JOIN
        (SELECT DISTINCT ON (app_id) * FROM kzg) k ON k.app_id = f.id""")
    table(q("""SELECT count(*) AS games_in_both_sources,
        count(*) FILTER (WHERE fg_date IS NULL) AS fg_date_not_full,
        count(*) FILTER (WHERE kz_date IS NULL) AS kz_date_null,
        count(*) FILTER (WHERE fg_date IS NOT NULL AND kz_date IS NOT NULL) AS comparable,
        count(*) FILTER (WHERE fg_date = kz_date) AS identical,
        count(*) FILTER (WHERE abs(date_diff('day', fg_date, kz_date)) BETWEEN 1 AND 7) AS differ_1_7_days,
        count(*) FILTER (WHERE abs(date_diff('day', fg_date, kz_date)) BETWEEN 8 AND 30) AS differ_8_30_days,
        count(*) FILTER (WHERE abs(date_diff('day', fg_date, kz_date)) BETWEEN 31 AND 365) AS differ_31_365_days,
        count(*) FILTER (WHERE abs(date_diff('day', fg_date, kz_date)) > 365) AS differ_over_365_days
        FROM dcmp"""), "Agreement of the two release dates")
    table(q("""SELECT app_id, name, fg_date, kz_date, date_diff('day', fg_date, kz_date) AS kz_minus_fg_days
        FROM dcmp WHERE fg_date IS NOT NULL AND kz_date IS NOT NULL
        ORDER BY abs(date_diff('day', fg_date, kz_date)) DESC LIMIT 10"""), "Largest disagreements")
    table(q("""SELECT count(*) AS games_with_reviews_before_kozyriev_date_release
        FROM dcmp d JOIN rec_app k ON k.app_id = d.app_id WHERE d.kz_date IS NOT NULL AND k.first_date < d.kz_date"""),
          "Same early-review check using games.csv date_release")

    h(3, "C3. Full 12-month velocity window inside the review date range")
    p(f"- Review date range: **{rmin}** to **{rmax}**.")
    p("- A window counts as inside when anchor >= min review date AND anchor + 12 months <= max review date. "
      "Window membership for the review counts is anchor <= date < anchor + 12 months (half-open). "
      "These are inspection conventions only; the final window (months 0 to 12 may mean 12 or 13 calendar months) is a later decision.")
    p("- Base: overlapping games with a full FronkonGames release date. Anchors: A = release date, "
      "B = first review date, Rule = CLAUDE.md rule (first review date if reviews exist before release, otherwise release date; "
      "equivalent to the earlier of the two).")
    con.execute(f"""CREATE TABLE win AS
        SELECT o.app_id, o.a_rel, o.a_fr, o.a_rule,
        count(*) FILTER (WHERE r.date >= o.a_rel AND r.date < CAST(o.a_rel + INTERVAL 12 MONTH AS DATE)) AS w_rel,
        count(*) FILTER (WHERE r.date >= o.a_fr AND r.date < CAST(o.a_fr + INTERVAL 12 MONTH AS DATE)) AS w_fr,
        count(*) FILTER (WHERE r.date >= o.a_rule AND r.date < CAST(o.a_rule + INTERVAL 12 MONTH AS DATE)) AS w_rule
        FROM (SELECT app_id, release_dt AS a_rel, first_date AS a_fr, least(release_dt, first_date) AS a_rule
              FROM ov WHERE release_dt IS NOT NULL) o JOIN rec r ON r.app_id = o.app_id GROUP BY ALL""")
    rows = []
    for label, a, w in [("A: release date", "a_rel", "w_rel"), ("B: first review date", "a_fr", "w_fr"),
                        ("Rule: earlier of release and first review", "a_rule", "w_rule")]:
        r = con.execute(f"""SELECT count(*) AS base,
            count(*) FILTER (WHERE {a} < DATE '{rmin}') AS anchor_before_data_start,
            count(*) FILTER (WHERE CAST({a} + INTERVAL 12 MONTH AS DATE) > DATE '{rmax}') AS window_runs_past_data_end,
            count(*) FILTER (WHERE {a} >= DATE '{rmin}' AND CAST({a} + INTERVAL 12 MONTH AS DATE) <= DATE '{rmax}') AS full_window_inside,
            count(*) FILTER (WHERE {a} >= DATE '{rmin}' AND CAST({a} + INTERVAL 12 MONTH AS DATE) <= DATE '{rmax}' AND {w} >= 1) AS inside_with_1plus_review_in_window,
            count(*) FILTER (WHERE {a} >= DATE '{rmin}' AND CAST({a} + INTERVAL 12 MONTH AS DATE) <= DATE '{rmax}' AND {w} >= 10) AS inside_with_10plus_reviews_in_window
            FROM win""").fetchone()
        rows.append({"anchor": label, "base_games": r[0], "anchor_before_data_start": r[1],
                     "window_runs_past_data_end": r[2], "full_window_inside": r[3],
                     "inside_with_1+_review_in_window": r[4], "inside_with_10+_reviews_in_window": r[5]})
    table(pd.DataFrame(rows), "Games with a full 12-month window inside the review data, by anchor rule")
    p(f"- Overlapping games without a full FronkonGames release date (not in the base above): "
      f"**{scalar('SELECT count(*) FROM ov WHERE release_dt IS NULL'):,}**.")

    # ------------------------------------------------------------------
    # Done
    # ------------------------------------------------------------------
    runtime = time.perf_counter() - T0
    h(2, "Runtime")
    p(f"Total runtime: **{runtime:.1f} s** ({runtime / 60:.1f} min).")
    REPORT.write_text("\n".join(md), encoding="utf-8")

    print("\n=== Summary ===")
    print(f"games.json entries            : {total:,}")
    print(f"  missing name                : {n_noname:,}")
    print(f"recommendations.csv rows      : {nrec:,}  ({rmin} to {rmax})")
    print(f"overlap (fg ids in rec)       : {scalar('SELECT count(*) FROM ov'):,}")
    print(f"Report written to             : {REPORT.relative_to(ROOT)}")
    print(f"Runtime                       : {runtime:.1f} s")


if __name__ == "__main__":
    main()
