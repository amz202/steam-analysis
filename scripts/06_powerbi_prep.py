#!/usr/bin/env python3
"""Step 6a: Power BI data package.

Inputs: output/*.parquet (never modified).
Outputs: powerbi/data/<table>.parquet and .csv, powerbi/expected_values.md, powerbi/m_queries.md,
reports/06_powerbi_prep.md.

Tables written: games (+ added columns incl. review_bucket), game_genre, game_tag, review_velocity (+ window_reviews,
month_share, cum_month_share), calendar, funnel_stage, indie_group, and three optional tables (pareto_curve,
rec_summary, long_tail) that no page loads (the Pareto visual was removed in step 7).
Parquet is written with snappy compression (safest for the Power BI Parquet connector). CSV is the fallback: UTF-8,
comma, ISO dates, booleans as TRUE/FALSE, nulls empty, no index column.

Run from the project root: python scripts/06_powerbi_prep.py
"""
import os
import re
import resource
import sys
import time
from datetime import date, datetime
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

T0 = time.perf_counter()

# ---------------------------------------------------------------------------
# Decided parameters
# ---------------------------------------------------------------------------
MIN_REVIEWS = 10                      # pct_positive and ki_population cut (CLAUDE.md)
N_GENRE_FLAGS = 10                    # top 10 genres by game count become boolean columns
EXPECTED_GENRES = ["Indie", "Casual", "Action", "Adventure", "Simulation", "Strategy", "RPG",
                   "Free To Play", "Early Access", "Sports"]   # from reports/05_key_numbers.md; asserted
PRICE_BANDS = ["Free", "<$5", "$5-10", "$10-20", "$20-40", "$40+"]
PARETO_POINTS = 1000                  # k / 1000 for k = 0..1000
GINI_LITERAL = 0.976                  # literal in the Gini (static) measure; asserted against the data
TOP_GENRES, TOP_TAGS = 15, 15
MIN_TAG_GAMES = 500                   # tag bar: only tags with >= 500 games in ki_population (step 7, decided)
# Opinion (evaluative) tags, decided by the user: players apply them to games that already succeeded (reverse
# causality), so the tag bar ignores them. Matched on lower-cased, trimmed tag text.
OPINION_TAGS = ["Classic", "Great Soundtrack", "Beautiful", "Replay Value", "Funny", "Memes",
                "Addictive", "Cult Classic", "Epic", "Masterpiece"]
EXPECTED_TOP_TAGS = ["Moddable", "Co-op", "Online Co-Op", "Multiplayer", "Open World", "Competitive", "Turn-Based",
                     "Sandbox", "Local Co-Op", "Split Screen", "RTS", "Stealth", "Gore", "Fighting", "Team-Based"]
ACCEPTED_SMALL = {"1M+": "kept as its own bucket (user decision, 2026-12-13); state n in the report"}
SMALL_BUCKET = 20                     # a review bucket with fewer games is reported, never merged
# review_bucket on total_reviews (step 7, decided): (label, sort, lower edge, upper edge or None)
BUCKETS = [("0", 1, 0, 0), ("1-9", 2, 1, 9), ("10-99", 3, 10, 99), ("100-999", 4, 100, 999),
           ("1k-9.9k", 5, 1000, 9999), ("10k-99.9k", 6, 10000, 99999), ("100k-999k", 7, 100000, 999999),
           ("1M+", 8, 1000000, None)]
EXPECTED_SCATTER_GENRES = ["Indie", "Casual", "Action", "Adventure", "Simulation", "Strategy", "RPG", "Free To Play",
                           "Early Access", "Sports", "Racing", "Massively Multiplayer", "Utilities",
                           "Design & Illustration", "Animation & Modeling"]
FUNNEL_STAGES = ["All games", "Games with 10+ reviews", "Successful games"]
DEFINITIONS = ("Self-published definition", "Indie tag definition")
GROUPS = ("Indie", "Not indie")
SPOT_RANGES = [(2015, 2019), (2020, 2025)]
EXPECTED_HIGHLIGHT_BAND = "$20-40"    # stated in the build guide; asserted against the data
MEMORY_LIMIT = "12GB"

# From reports/05_key_numbers.md and reports/04_reduce_recs.md (cross-checks only)
EXPECTED_CURVE = {
    "all": [0.385, 0.075, 0.059, 0.045, 0.041, 0.037, 0.036, 0.035, 0.033, 0.033, 0.030, 0.030],
    "self": [0.382, 0.077, 0.059, 0.045, 0.042, 0.038, 0.036, 0.034, 0.033, 0.032, 0.029, 0.029],
    "not": [0.394, 0.071, 0.056, 0.047, 0.040, 0.037, 0.037, 0.036, 0.034, 0.034, 0.032, 0.031],
}

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
PB = ROOT / "powerbi"
DATA = PB / "data"
REP = ROOT / "reports" / "06_powerbi_prep.md"
EXP = PB / "expected_values.md"
MQ = PB / "m_queries.md"
DUCK_TMP = ROOT / "interim" / "duckdb_tmp"

SRC = {"games": OUT / "games.parquet", "game_genre": OUT / "game_genre.parquet",
       "game_tag": OUT / "game_tag.parquet", "review_velocity": OUT / "review_velocity.parquet",
       "calendar": OUT / "calendar.parquet", "rec_summary": OUT / "rec_summary.parquet",
       "long_tail": OUT / "long_tail.parquet"}
LOADED = ["games", "game_genre", "game_tag", "review_velocity", "calendar", "funnel_stage", "indie_group"]
OPTIONAL = ["pareto_curve", "rec_summary", "long_tail"]
ALL_TABLES = LOADED + OPTIONAL


# ---------------------------------------------------------------------------
# Markdown helpers
# ---------------------------------------------------------------------------
def fmt(v, col=""):
    if v is None:
        return "n/a"
    try:
        if pd.isna(v):
            return "n/a"
    except (TypeError, ValueError):
        pass
    if isinstance(v, (datetime, date)):
        return v.strftime("%Y-%m-%d")
    if isinstance(v, (bool, np.bool_)):
        return str(bool(v))
    plain = any(hint in str(col) for hint in ("app_id", "year", "permille", "month"))
    if isinstance(v, (int, float, np.integer, np.floating)):
        if v == int(v) and abs(v) < 1e15:
            return str(int(v)) if plain else f"{int(v):,}"
        return f"{v:,.3f}"
    return str(v).replace("|", "\\|").replace("\n", " ")


class Doc:
    def __init__(self):
        self.lines = []

    def h(self, level, title):
        self.lines.append("\n" + "#" * level + " " + title + "\n")

    def p(self, text):
        self.lines.append(text + "\n")

    def table(self, df, caption=None):
        if caption:
            self.lines.append(f"\n**{caption}**\n")
        if df is None or len(df) == 0:
            self.lines.append("_(no rows)_\n")
            return
        cols = list(df.columns)
        self.lines.append("| " + " | ".join(str(c) for c in cols) + " |")
        self.lines.append("|" + "|".join("---" for _ in cols) + "|")
        for row in df.itertuples(index=False):
            self.lines.append("| " + " | ".join(fmt(v, c) for v, c in zip(row, cols)) + " |")
        self.lines.append("")

    def write(self, path):
        tmp = Path(str(path) + ".tmp")
        tmp.write_text("\n".join(self.lines).rstrip() + "\n", encoding="utf-8")
        os.replace(tmp, path)


def stage(msg):
    print(f"[{time.perf_counter() - T0:7.1f}s] {msg}", flush=True)


def d_int(v):
    return "n/a" if v is None or pd.isna(v) else f"{int(round(v)):,}"


def d_pct(v):
    return "n/a" if v is None or pd.isna(v) else f"{v * 100:.1f}%"


def d_price(v):
    return "n/a" if v is None or pd.isna(v) else f"${v:,.2f}"


# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------
for path in SRC.values():
    if not path.exists():
        sys.exit(f"Missing input {path}. Run steps 2 to 5 first.")
DATA.mkdir(parents=True, exist_ok=True)
DUCK_TMP.mkdir(parents=True, exist_ok=True)
con = duckdb.connect()
con.execute(f"SET memory_limit='{MEMORY_LIMIT}'")
con.execute(f"SET temp_directory='{DUCK_TMP}'")


def q(sql):
    return con.execute(sql).df()


def scalar(sql):
    return con.execute(sql).fetchone()[0]


for name, path in SRC.items():
    con.execute(f"CREATE VIEW o_{name} AS SELECT * FROM read_parquet('{path}')")

checks = []   # (description, ok, detail)


def check(desc, ok, detail=""):
    checks.append((desc, bool(ok), detail))
    print(f"  [{'pass' if ok else 'FAIL'}] {desc} {detail}".rstrip(), flush=True)


# ---------------------------------------------------------------------------
# 1. Build the package tables
# ---------------------------------------------------------------------------
stage("building tables")
top_genres = q(f"SELECT genre, count(DISTINCT app_id) AS games FROM o_game_genre GROUP BY genre "
               f"ORDER BY games DESC, genre LIMIT {N_GENRE_FLAGS}")
genre_list = top_genres["genre"].tolist()
check("top 10 genres by game count equal the planned list", genre_list == EXPECTED_GENRES, str(genre_list))
if genre_list != EXPECTED_GENRES:
    sys.exit("Genre list differs from the plan (and from the build guide). Stop and review.")


def flag_name(genre):
    return "genre_" + re.sub(r"[^a-z0-9]+", "_", genre.lower()).strip("_")


flag_cols = [(g, flag_name(g)) for g in genre_list]
BUCKET_CASE_LABEL = "CASE " + " ".join(
    f"WHEN g.total_reviews >= {lo}" + (f" AND g.total_reviews <= {hi}" if hi is not None else "") + f" THEN '{lab}'"
    for lab, _, lo, hi in BUCKETS) + " END"
BUCKET_CASE_SORT = "CASE " + " ".join(
    f"WHEN g.total_reviews >= {lo}" + (f" AND g.total_reviews <= {hi}" if hi is not None else "") + f" THEN {srt}"
    for _, srt, lo, hi in BUCKETS) + " END"
flag_agg = ", ".join("bool_or(genre = '" + g.replace("'", "''") + "') AS " + c for g, c in flag_cols)
flag_sel = ", ".join(f"COALESCE(f.{c}, FALSE) AS {c}" for _, c in flag_cols)

n_out_games = scalar("SELECT count(*) FROM o_games")
check("release_year within 2005 to 2025", scalar(
    "SELECT count(*) FROM o_games WHERE release_year NOT BETWEEN 2005 AND 2025") == 0)
check("windows, mac, linux have no nulls and every game has a platform", scalar(
    "SELECT count(*) FROM o_games WHERE windows IS NULL OR mac IS NULL OR linux IS NULL "
    "OR NOT (windows OR mac OR linux)") == 0)
check("app_id below 10,000,000 (review_sort_key is unique)", scalar("SELECT max(app_id) FROM o_games") < 10_000_000)

con.execute(f"""
    CREATE TABLE t_games AS
    WITH f AS (SELECT app_id, {flag_agg} FROM o_game_genre GROUP BY app_id)
    SELECT g.*,
           CASE WHEN g.release_year <= 2009 THEN '2005-09' WHEN g.release_year <= 2014 THEN '2010-14'
                WHEN g.release_year <= 2019 THEN '2015-19' ELSE '2020-25' END AS release_era,
           CASE WHEN g.release_year <= 2009 THEN 1 WHEN g.release_year <= 2014 THEN 2
                WHEN g.release_year <= 2019 THEN 3 ELSE 4 END AS release_era_sort,
           (g.windows::INTEGER + g.mac::INTEGER + g.linux::INTEGER) AS platform_count,
           CASE WHEN g.language_count IS NULL OR g.language_count = 0 THEN NULL
                WHEN g.language_count = 1 THEN '1' WHEN g.language_count <= 5 THEN '2-5'
                WHEN g.language_count <= 10 THEN '6-10' ELSE '11+' END AS language_band,
           CASE WHEN g.language_count IS NULL OR g.language_count = 0 THEN NULL
                WHEN g.language_count = 1 THEN 1 WHEN g.language_count <= 5 THEN 2
                WHEN g.language_count <= 10 THEN 3 ELSE 4 END AS language_band_sort,
           CASE g.price_band WHEN 'Free' THEN 1 WHEN '<$5' THEN 2 WHEN '$5-10' THEN 3 WHEN '$10-20' THEN 4
                WHEN '$20-40' THEN 5 WHEN '$40+' THEN 6 END AS price_band_sort,
           (g.total_reviews >= {MIN_REVIEWS}) AS ki_population,
           {flag_sel},
           CASE WHEN g.is_self_published THEN 'Self-published'
                WHEN NOT g.is_self_published THEN 'Not self-published' END AS publishing_type,
           g.total_reviews * 10000000 + (10000000 - g.app_id) AS review_sort_key,
           {BUCKET_CASE_LABEL} AS review_bucket, {BUCKET_CASE_SORT} AS review_bucket_sort
    FROM o_games g LEFT JOIN f USING (app_id)
    ORDER BY g.app_id""")
check("price_band_sort has no null (all price bands known)", scalar(
    "SELECT count(*) FROM t_games WHERE price_band_sort IS NULL") == 0)

con.execute("CREATE TABLE t_game_genre AS SELECT * FROM o_game_genre")
_opinion_sql = ", ".join("'" + t.lower().replace("'", "''") + "'" for t in OPINION_TAGS)
con.execute(f"CREATE TABLE t_game_tag AS SELECT *, lower(trim(tag)) IN ({_opinion_sql}) AS is_opinion_tag FROM o_game_tag")
con.execute("CREATE TABLE t_calendar AS SELECT * FROM o_calendar")
con.execute("CREATE TABLE t_rec_summary AS SELECT * FROM o_rec_summary")
con.execute("CREATE TABLE t_long_tail AS SELECT * FROM o_long_tail")
con.execute(f"""
    CREATE TABLE t_review_velocity AS
    SELECT v.*, w.window_reviews,
           CASE WHEN w.window_reviews >= {MIN_REVIEWS} THEN v.reviews::DOUBLE / w.window_reviews END AS month_share,
           CASE WHEN w.window_reviews >= {MIN_REVIEWS}
                THEN (sum(v.reviews) OVER (PARTITION BY v.app_id ORDER BY v.month ROWS UNBOUNDED PRECEDING))::DOUBLE
                     / w.window_reviews END AS cum_month_share
    FROM o_review_velocity v
    JOIN (SELECT app_id, sum(reviews)::BIGINT AS window_reviews FROM o_review_velocity GROUP BY app_id) w USING (app_id)
    ORDER BY v.app_id, v.month""")
con.execute(f"""
    CREATE TABLE t_pareto_curve AS
    WITH n AS (SELECT count(*) AS n FROM o_long_tail), ks AS (SELECT range::INTEGER AS k FROM range(0, {PARETO_POINTS + 1}))
    SELECT ks.k::DOUBLE / {PARETO_POINTS} AS game_percentile,
           CASE WHEN ks.k = 0 THEN 0.0 ELSE l.cum_review_share END AS cum_review_share,
           ks.k AS game_permille
    FROM ks CROSS JOIN n
    LEFT JOIN o_long_tail l ON l.review_rank = CAST(ceil(round(n.n::DOUBLE * ks.k / {PARETO_POINTS}, 9)) AS INTEGER)
    ORDER BY ks.k""")
stage_rows = ", ".join(f"('{n}', {i + 1})" for i, n in enumerate(FUNNEL_STAGES))
con.execute(f"CREATE TABLE t_funnel_stage AS SELECT * FROM (VALUES {stage_rows}) AS t(stage, stage_sort)")
con.execute(f"""
    CREATE TABLE t_indie_group AS
    SELECT app_id, '{DEFINITIONS[0]}' AS definition,
           CASE WHEN is_self_published THEN '{GROUPS[0]}' ELSE '{GROUPS[1]}' END AS group_label
    FROM t_games WHERE is_self_published IS NOT NULL
    UNION ALL
    SELECT app_id, '{DEFINITIONS[1]}',
           CASE WHEN has_indie_tag THEN '{GROUPS[0]}' ELSE '{GROUPS[1]}' END
    FROM t_games WHERE has_indie_tag IS NOT NULL
    ORDER BY app_id, 2""")

# ---------------------------------------------------------------------------
# 2. Write Parquet and CSV
# ---------------------------------------------------------------------------
stage("writing files")


def csv_select(name):
    parts = []
    for col in con.execute(f"DESCRIBE SELECT * FROM t_{name}").fetchall():
        qn = '"' + col[0] + '"'
        if col[1] == "BOOLEAN":
            parts.append(f"CASE WHEN {qn} THEN 'TRUE' WHEN NOT {qn} THEN 'FALSE' END AS {qn}")
        else:
            parts.append(qn)
    return ", ".join(parts)


files = []
for name in ALL_TABLES:
    pq, cs = DATA / f"{name}.parquet", DATA / f"{name}.csv"
    tpq, tcs = Path(str(pq) + ".tmp"), Path(str(cs) + ".tmp")
    con.execute(f"COPY (SELECT * FROM t_{name}) TO '{tpq}' (FORMAT PARQUET, COMPRESSION snappy)")
    con.execute(f"COPY (SELECT {csv_select(name)} FROM t_{name}) TO '{tcs}' "
                f"(FORMAT CSV, HEADER, DELIMITER ',', QUOTE '\"', NULLSTR '')")
    os.replace(tpq, pq)
    os.replace(tcs, cs)
    rows = scalar(f"SELECT count(*) FROM t_{name}")
    ncols = len(con.execute(f"DESCRIBE SELECT * FROM t_{name}").fetchall())
    files.append({"table": name, "loaded_by_default": "yes" if name in LOADED else "no (optional)", "rows": rows,
                  "columns": ncols, "parquet_mb": pq.stat().st_size / 1e6, "csv_mb": cs.stat().st_size / 1e6})
files_df = pd.DataFrame(files)
print(files_df.to_string(index=False, float_format=lambda x: f"{x:,.2f}"))

# read the written files back: this is the source of every expected value
for name in ALL_TABLES:
    con.execute(f"CREATE VIEW p_{name} AS SELECT * FROM read_parquet('{DATA / (name + '.parquet')}')")

# ---------------------------------------------------------------------------
# 3. Integrity checks
# ---------------------------------------------------------------------------
stage("checks")
for name in ("games", "game_genre", "game_tag", "review_velocity", "calendar", "rec_summary", "long_tail"):
    check(f"{name}: rows equal output/{name}.parquet",
          scalar(f"SELECT count(*) FROM p_{name}") == scalar(f"SELECT count(*) FROM o_{name}"))
check("pareto_curve has 1,001 points", scalar("SELECT count(*) FROM p_pareto_curve") == PARETO_POINTS + 1)
check("pareto_curve starts at (0, 0) and ends at (1, 1)", scalar(
    "SELECT count(*) FROM p_pareto_curve WHERE (game_permille = 0 AND cum_review_share = 0) "
    "OR (game_permille = 1000 AND abs(cum_review_share - 1) < 1e-9)") == 2)
check("games.app_id unique", scalar("SELECT count(DISTINCT app_id) FROM p_games") == scalar("SELECT count(*) FROM p_games"))
check("review_sort_key unique", scalar("SELECT count(DISTINCT review_sort_key) FROM p_games") == n_out_games)
check("platform_count only 1 to 3", scalar("SELECT count(*) FROM p_games WHERE platform_count NOT BETWEEN 1 AND 3") == 0)
for g, c in flag_cols:
    n_flag = scalar(f"SELECT count(*) FROM p_games WHERE {c}")
    n_src = scalar("SELECT count(DISTINCT app_id) FROM o_game_genre WHERE genre = '" + g.replace("'", "''") + "'")
    check(f"{c} count equals game_genre count", n_flag == n_src, f"({n_flag:,})")
for name in ALL_TABLES:   # CSV reads back with the same row count (quoting and embedded newlines)
    n_csv = scalar(f"SELECT count(*) FROM read_csv('{DATA / (name + '.csv')}', header = true)")
    check(f"{name}.csv reads back with the same row count", n_csv == scalar(f"SELECT count(*) FROM p_{name}"))

# ---------------------------------------------------------------------------
# 4. Expected values (from the written Parquet files)
# ---------------------------------------------------------------------------
stage("expected values")
exp = Doc()
exp.p("# Expected values for the Power BI measures")
exp.p(f"Generated {datetime.now():%Y-%m-%d %H:%M} by scripts/06_powerbi_prep.py from powerbi/data/*.parquet with DuckDB. "
      "Compare each Power BI value with the Display column (Power BI rounds with the measure format; the Raw column is "
      "the unrounded value). Percent columns ending in _pct are shown as percent numbers, so 4.460 means 4.460%.")


def top_shares(where="TRUE"):
    r = con.execute(f"""
        WITH r AS (SELECT total_reviews, row_number() OVER (ORDER BY review_sort_key DESC) AS rk, count(*) OVER () AS n
                   FROM p_games WHERE {where})
        SELECT sum(total_reviews) FILTER (WHERE rk <= ceil(round(n * 0.01, 9))) / nullif(sum(total_reviews), 0),
               sum(total_reviews) FILTER (WHERE rk <= ceil(round(n * 0.10, 9))) / nullif(sum(total_reviews), 0)
        FROM r""").fetchone()
    return r


def gini(where="TRUE"):
    return scalar(f"""
        SELECT 2.0 * sum(CAST(i AS DOUBLE) * x) / (n * sum(x)) - (n + 1.0) / n
        FROM (SELECT total_reviews AS x, row_number() OVER (ORDER BY total_reviews, app_id) AS i, count(*) OVER () AS n
              FROM p_games WHERE {where}) GROUP BY n""")


def measures_block(where="TRUE"):
    """All slicer-aware measures for the games matching `where` (as a Power BI filter context would)."""
    r = con.execute(f"""
        SELECT count(*), sum(total_reviews), count(*) FILTER (WHERE is_invisible),
               count(*) FILTER (WHERE is_success), count(*) FILTER (WHERE ki_population),
               median(total_reviews) FILTER (WHERE ki_population),
               count(*) FILTER (WHERE is_self_published), count(is_self_published),
               count(*) FILTER (WHERE is_success AND is_self_published = FALSE),
               count(*) FILTER (WHERE ki_population AND is_self_published = FALSE),
               count(*) FILTER (WHERE is_success AND is_self_published = TRUE),
               count(*) FILTER (WHERE ki_population AND is_self_published = TRUE)
        FROM p_games WHERE {where}""").fetchone()
    n, rev, ninv, nsucc, nki, mrev10, nself, nself_nn, s_not, k_not, s_sp, k_sp = r
    t1, t10 = top_shares(where)
    rate = nsucc / nki if nki else None
    gap = (s_not / k_not - s_sp / k_sp) * 100 if k_not and k_sp else None
    return {"Game count": (n, d_int(n)), "Total reviews": (rev, d_int(rev)),
            "Share invisible": (ninv / n, d_pct(ninv / n)),
            "Successful games": (nsucc, d_int(nsucc)), "KI population games": (nki, d_int(nki)),
            "Success rate": (rate, d_pct(rate)),
            "Median reviews (10+ reviews)": (mrev10, d_int(mrev10)),
            "Share self-published": (nself / nself_nn if nself_nn else None,
                                     d_pct(nself / nself_nn if nself_nn else None)),
            "Success rate gap (pp)": (gap, "n/a" if gap is None else f"{gap:.1f} pp"),
            "Top 1% review share": (t1, d_pct(t1)), "Top 10% review share": (t10, d_pct(t10))}


def text_only_block(where="TRUE"):
    """Numbers that only appear in takeaway text now (their measures were removed in step 7)."""
    r = con.execute(f"""
        SELECT median(price), count(*) FILTER (WHERE price_band = 'Free')::DOUBLE / count(*),
               median(pct_positive) FROM p_games WHERE {where}""").fetchone()
    return pd.DataFrame([{"item": "Median price", "display": d_price(r[0]), "raw": r[0]},
                         {"item": "Share free", "display": d_pct(r[1]), "raw": r[1]},
                         {"item": "Median pct positive (games with 10+ reviews)", "display": d_pct(r[2]), "raw": r[2]}])


def bucket_table(where="TRUE"):
    return q(f"""
        WITH b AS (SELECT review_bucket, review_bucket_sort, total_reviews FROM p_games WHERE {where}),
             t AS (SELECT count(*) AS n, sum(total_reviews) AS rev FROM b)
        SELECT review_bucket AS bucket, review_bucket_sort, count(*) AS games,
               100.0 * count(*) / any_value(t.n) AS share_of_games_pct, sum(total_reviews) AS total_reviews,
               100.0 * sum(total_reviews) / any_value(t.rev) AS share_of_reviews_pct,
               min(total_reviews) AS min_reviews, max(total_reviews) AS max_reviews
        FROM b, t GROUP BY 1, 2 ORDER BY 2""")


base = measures_block()
n_y = {y: scalar(f"SELECT count(*) FROM p_games WHERE release_year = {y}") for y in (2015, 2025)}
multiple = n_y[2025] / n_y[2015]
gini_all = gini()
curve = q("""
    SELECT v.month,
           median(v.month_share) AS all_games_reference,
           median(v.month_share) FILTER (WHERE g.is_self_published) AS self_published,
           median(v.month_share) FILTER (WHERE NOT g.is_self_published) AS not_self_published
    FROM p_review_velocity v JOIN p_games g USING (app_id) GROUP BY v.month ORDER BY v.month""")
cum_curve = q("""
    SELECT v.month,
           median(v.cum_month_share) AS all_games_reference,
           median(v.cum_month_share) FILTER (WHERE g.is_self_published) AS self_published,
           median(v.cum_month_share) FILTER (WHERE NOT g.is_self_published) AS not_self_published
    FROM p_review_velocity v JOIN p_games g USING (app_id) GROUP BY v.month ORDER BY v.month""")
cum_all_months = scalar("SELECT median(cum_month_share) FROM p_review_velocity")

exp.h(2, "1. No filters, every measure")
rows = [{"measure": k, "display": v[1], "raw": v[0]} for k, v in base.items()]
rows.insert(5, {"measure": "Release multiple 2015 to 2025 (static)", "display": f"{multiple:.2f}x", "raw": multiple})
rows.append({"measure": "Gini (static)", "display": f"{GINI_LITERAL:.3f}", "raw": gini_all})
rows.append({"measure": "Cumulative month share, no month on the axis (median over all game-months; check month by month in section 3)",
             "display": d_pct(cum_all_months), "raw": cum_all_months})
rows.append({"measure": "Success rate (500+ games), no tag on the axis (equals Success rate)", "display": base["Success rate"][1],
             "raw": base["Success rate"][0]})
exp.table(pd.DataFrame(rows), "Measure values with no filter and no slicer (18 measures; Funnel value, the two bucket "
                              "measures and the tag measure by category are in sections 1b, 1c and 6)")
exp.table(text_only_block(), "Text only (no measure): numbers quoted in takeaways")
exp.p("Success rate gap (pp) = success rate of not self-published minus self-published games, in percentage points, "
      "games with 10+ reviews. It uses games[publishing_type], not a TRUE/FALSE test, because in DAX a blank is_self_published "
      "equals FALSE() and would pull the 635 blank games into the not-self-published group.")

exp.h(3, "1b. Funnel value (Overview funnel)")
funnel = pd.DataFrame([{"stage": FUNNEL_STAGES[0], "funnel_value": base["Game count"][0]},
                       {"stage": FUNNEL_STAGES[1], "funnel_value": base["KI population games"][0]},
                       {"stage": FUNNEL_STAGES[2], "funnel_value": base["Successful games"][0]}])
funnel["percent_of_first_stage"] = 100.0 * funnel["funnel_value"] / funnel["funnel_value"].iloc[0]
exp.table(funnel, "Funnel value by stage (disconnected funnel_stage table)")

exp.h(3, "1c. Games and reviews by review bucket (all games, no slicer)")
bk = bucket_table()
exp.table(bk.drop(columns="review_bucket_sort"),
          "Share of games (bucket) and Share of reviews (bucket); shares are in percent")
small = bk[bk["games"] < SMALL_BUCKET]
if len(small):
    exp.p("**ATTENTION: buckets with fewer than 20 games (not merged, to be decided by the user): "
          + ", ".join(f"{r.bucket} ({r.games})" for r in small.itertuples()) + ".**")
    for r in small.itertuples():
        if r.bucket in ACCEPTED_SMALL:
            exp.p(f"Decision for {r.bucket}: {ACCEPTED_SMALL[r.bucket]}.")
print("\nReview buckets (all games):")
print(bk.drop(columns="review_bucket_sort").to_string(index=False, float_format=lambda x: f"{x:,.3f}"))
for r in small.itertuples():
    print(f"  ATTENTION: bucket {r.bucket} has only {r.games} games (< {SMALL_BUCKET}). Not merged; "
          + (ACCEPTED_SMALL[r.bucket] if r.bucket in ACCEPTED_SMALL else "ask the user."))

check("Game count 114,003", base["Game count"][0] == 114003)
check("Total reviews 145,319,802", base["Total reviews"][0] == 145319802)
check("Successful games 3,320", base["Successful games"][0] == 3320)
check("KI population 56,427", base["KI population games"][0] == 56427)
check("Funnel is decreasing 114,003 > 56,427 > 3,320", funnel["funnel_value"].tolist() == [114003, 56427, 3320])
check("Success rate 5.884%", round(base["Success rate"][0] * 100, 3) == 5.884)
check("Share invisible 50.504%", round(base["Share invisible"][0] * 100, 3) == 50.504)
check("Top 1% share 0.794 and top 10% share 0.975", round(base["Top 1% review share"][0], 3) == 0.794
      and round(base["Top 10% review share"][0], 3) == 0.975)
check("Release multiple 8.66", round(multiple, 2) == 8.66, f"({n_y[2025]:,} / {n_y[2015]:,})")
check("Gini equals the literal 0.976", round(gini_all, 3) == GINI_LITERAL, f"({gini_all:.4f})")
check("Success rate gap is 4.742 pp (9.202 minus 4.460)", round(base["Success rate gap (pp)"][0], 3) == 4.742,
      f"({base['Success rate gap (pp)'][0]:.3f})")
for key, col in (("all", "all_games_reference"), ("self", "self_published"), ("not", "not_self_published")):
    got = [round(float(x), 3) for x in curve[col]]
    check(f"velocity curve '{key}' equals reports/05_key_numbers.md", got == EXPECTED_CURVE[key], str(got))

# review buckets
check("review_bucket: 8 buckets, counts sum to the game count",
      len(bk) == 8 and int(bk["games"].sum()) == base["Game count"][0], str(bk["games"].tolist()))
check("review_bucket: no game without a bucket", scalar(
    "SELECT count(*) FROM p_games WHERE review_bucket IS NULL OR review_bucket_sort IS NULL") == 0)
edge_ok = all(int(r.min_reviews) >= lo and (hi is None or int(r.max_reviews) <= hi)
              for r, (_, _, lo, hi) in zip(bk.itertuples(), BUCKETS))
check("review_bucket: min and max total_reviews of every bucket lie inside its edges", edge_ok)
check("review_bucket: labels and sort 1 to 8 are in the decided order",
      bk["bucket"].tolist() == [b[0] for b in BUCKETS] and bk["review_bucket_sort"].tolist() == list(range(1, 9)))
check("review_bucket: share of reviews sums to 100%", abs(bk["share_of_reviews_pct"].sum() - 100) < 1e-6)

# cumulative velocity
nonmono = scalar("""
    SELECT count(*) FROM (SELECT cum_month_share - lag(cum_month_share) OVER (PARTITION BY app_id ORDER BY month) AS d
                          FROM p_review_velocity) WHERE d < 0""")
check("cum_month_share is non-decreasing within every game", nonmono == 0)
check("cum_month_share at month 11 is 1 for every game with 10+ window reviews", scalar(
    "SELECT count(*) FROM p_review_velocity WHERE month = 11 AND window_reviews >= 10 AND abs(cum_month_share - 1) > 1e-12") == 0)
check("cum_month_share is null exactly when window_reviews < 10", scalar(
    "SELECT count(*) FROM p_review_velocity WHERE (cum_month_share IS NULL) <> (window_reviews < 10)") == 0)
check("cum_month_share month 0 equals month_share month 0", scalar(
    "SELECT count(*) FROM p_review_velocity WHERE month = 0 AND abs(coalesce(cum_month_share, -1) - coalesce(month_share, -1)) > 1e-12") == 0)

# helper tables
n_ig = scalar("SELECT count(*) FROM p_indie_group")
check("indie_group: one row per (app_id, definition)", scalar(
    "SELECT count(*) FROM (SELECT DISTINCT app_id, definition FROM p_indie_group)") == n_ig, f"({n_ig:,} rows)")
ig = q("SELECT definition, group_label, count(*) AS n FROM p_indie_group GROUP BY 1, 2 ORDER BY 1, 2")
ig_map = {(r.definition, r.group_label): r.n for r in ig.itertuples()}
check("indie_group counts: self-published 86,160 / 27,208 and Indie tag 48,532 / 34,722",
      ig_map == {(DEFINITIONS[0], "Indie"): 86160, (DEFINITIONS[0], "Not indie"): 27208,
                 (DEFINITIONS[1], "Indie"): 48532, (DEFINITIONS[1], "Not indie"): 34722}, str(ig_map))
check("funnel_stage has 3 stages sorted 1 to 3", scalar("SELECT count(*) FROM p_funnel_stage") == 3 and scalar(
    "SELECT string_agg(stage, '|' ORDER BY stage_sort) FROM p_funnel_stage") == "|".join(FUNNEL_STAGES))


def group_table(col, label_sql=None):
    label = label_sql or f"CAST({col} AS VARCHAR)"
    return q(f"""
        SELECT coalesce({label}, 'blank') AS "group", count(*) AS games,
               median(total_reviews) FILTER (WHERE ki_population) AS median_reviews_10plus,
               count(*) FILTER (WHERE is_success) AS successful_games,
               count(*) FILTER (WHERE ki_population) AS ki_population_games,
               100.0 * count(*) FILTER (WHERE is_success) / nullif(count(*) FILTER (WHERE ki_population), 0) AS success_rate_pct
        FROM p_games GROUP BY 1 ORDER BY 1""")


n_blank_self = scalar("SELECT count(*) FROM p_games WHERE is_self_published IS NULL")
n_blank_tag = scalar("SELECT count(*) FROM p_games WHERE has_indie_tag IS NULL")
n_vel_games = scalar("SELECT count(DISTINCT app_id) FROM p_review_velocity")
n_vel_blank = scalar("SELECT count(DISTINCT v.app_id) FROM p_review_velocity v JOIN p_games g USING (app_id) "
                     "WHERE g.is_self_published IS NULL")
n_vel_head = scalar("SELECT count(DISTINCT app_id) FROM p_review_velocity WHERE window_reviews >= 10")
n_vel_head_blank = scalar("SELECT count(DISTINCT v.app_id) FROM p_review_velocity v JOIN p_games g USING (app_id) "
                          "WHERE v.window_reviews >= 10 AND g.is_self_published IS NULL")
n_vel_head_self = scalar("SELECT count(DISTINCT v.app_id) FROM p_review_velocity v JOIN p_games g USING (app_id) "
                         "WHERE v.window_reviews >= 10 AND g.is_self_published")
n_vel_head_not = scalar("SELECT count(DISTINCT v.app_id) FROM p_review_velocity v JOIN p_games g USING (app_id) "
                        "WHERE v.window_reviews >= 10 AND NOT g.is_self_published")

exp.h(2, "2. Blank groups: games left out")
exp.p("Games with a blank is_self_published or a blank has_indie_tag are not in the helper table indie_group, so no blank "
      "group appears on the Indie vs Studio charts. The cumulative line still carries a visual-level filter on "
      "games[publishing_type] (blank unticked).")
exp.table(pd.DataFrame([
    {"item": "Self-published definition: is_self_published blank (not in indie_group)", "games_left_out": n_blank_self,
     "of_games": base["Game count"][0]},
    {"item": "Indie tag definition: has_indie_tag blank, untagged games (not in indie_group)", "games_left_out": n_blank_tag,
     "of_games": base["Game count"][0]},
    {"item": "Cumulative line, all full-window games (is_self_published blank)", "games_left_out": n_vel_blank,
     "of_games": n_vel_games},
    {"item": "Cumulative line, headline population (10+ reviews in the 12 months; blank removed)",
     "games_left_out": n_vel_head_blank, "of_games": n_vel_head},
]), "Games left out")
exp.p(f"Cumulative line population after the filter: {n_vel_head_self:,} self-published and {n_vel_head_not:,} "
      "not self-published games (step 4 reports 14,154 and 7,165).")
check("velocity headline population is 14,154 self-published and 7,165 not", n_vel_head_self == 14154
      and n_vel_head_not == 7165)

exp.h(2, "3. Indie vs Studio: both definitions side by side")
ind = q("""
    SELECT i.definition, i.group_label AS "group", count(*) AS games,
           count(*) FILTER (WHERE g.ki_population) AS ki_population_games,
           count(*) FILTER (WHERE g.is_success) AS successful_games,
           100.0 * count(*) FILTER (WHERE g.is_success) / nullif(count(*) FILTER (WHERE g.ki_population), 0) AS success_rate_pct,
           median(g.total_reviews) FILTER (WHERE g.ki_population) AS median_reviews_10plus
    FROM p_indie_group i JOIN p_games g USING (app_id) GROUP BY 1, 2 ORDER BY 1 DESC, 2""")
exp.table(ind, "Clustered columns: success rate and median reviews (10+ reviews) by definition and group "
               "(success_rate_pct is the first chart, median_reviews_10plus the second)")
exp.table(group_table("is_self_published"), "Reference: is_self_published groups including the blank row (not charted)")
ind_get = {(r.definition, r.group): r for r in ind.itertuples()}
check("indie comparison: success rates 4.460 / 9.202 (self-published) and 4.993 / 7.160 (Indie tag)",
      [round(ind_get[(DEFINITIONS[0], "Indie")].success_rate_pct, 3), round(ind_get[(DEFINITIONS[0], "Not indie")].success_rate_pct, 3),
       round(ind_get[(DEFINITIONS[1], "Indie")].success_rate_pct, 3), round(ind_get[(DEFINITIONS[1], "Not indie")].success_rate_pct, 3)]
      == [4.460, 9.202, 4.993, 7.160])
check("indie comparison: median reviews 46 / 129 (self-published) and 55 / 68 (Indie tag)",
      [ind_get[(DEFINITIONS[0], "Indie")].median_reviews_10plus, ind_get[(DEFINITIONS[0], "Not indie")].median_reviews_10plus,
       ind_get[(DEFINITIONS[1], "Indie")].median_reviews_10plus, ind_get[(DEFINITIONS[1], "Not indie")].median_reviews_10plus]
      == [46, 129, 55, 68])
exp.table(cum_curve, "Cumulative month share: median per-game cumulative share of first-year reviews, games with 10+ "
                     "reviews in the 12 months (the line chart; month 11 is 100% by construction)")
exp.table(curve, "Reference: non-cumulative month share (step 4 curve; the old line, no longer charted)")

exp.h(2, "4. Success rate by price band")
bands = q("""
    SELECT price_band, price_band_sort, count(*) AS games, count(*) FILTER (WHERE ki_population) AS ki_population_games,
           count(*) FILTER (WHERE is_success) AS successful_games,
           100.0 * count(*) FILTER (WHERE is_success) / nullif(count(*) FILTER (WHERE ki_population), 0) AS success_rate_pct
    FROM p_games GROUP BY 1, 2 ORDER BY 2""")
best = bands.sort_values("success_rate_pct", ascending=False).iloc[0]
bands["highlight"] = np.where(bands["price_band"] == best["price_band"], "teal", "")
exp.table(bands.drop(columns="price_band_sort"),
          "Overview column (games, all games) and What predicts success column (success_rate_pct)")
exp.p(f"Highest success rate: **{best['price_band']}** ({best['success_rate_pct']:.1f}%). This is the one bar to colour "
      "teal on the success-rate chart; all other bars are navy.")
check(f"highest success-rate price band is {EXPECTED_HIGHLIGHT_BAND} (named in the build guide)",
      best["price_band"] == EXPECTED_HIGHLIGHT_BAND, f"(found {best['price_band']})")

exp.h(2, "5. Success rate by release era (ki_population only)")
era = q("""
    SELECT release_era, release_era_sort, count(*) FILTER (WHERE ki_population) AS ki_population_games,
           count(*) FILTER (WHERE is_success) AS successful_games,
           100.0 * count(*) FILTER (WHERE is_success) / nullif(count(*) FILTER (WHERE ki_population), 0) AS success_rate_pct
    FROM p_games GROUP BY 1, 2 ORDER BY 2""")
exp.table(era.drop(columns="release_era_sort"), "Success rate by release era (table under the price band column)")
exp.p("release_era is not a Key Influencers explain-by field (owners are cumulative, the pre-2012 catalogue was curated "
      "and only surviving old games reach 10 or more reviews); it is shown as a table with the note: Older games have "
      "had more time to gather owners and were released into a curated store.")

exp.h(2, "6. Genres and tags")
gen = q(f"""
    SELECT gg.genre, count(*) AS games, count(*) FILTER (WHERE g.ki_population) AS ki_population_games,
           count(*) FILTER (WHERE g.is_success) AS successful_games,
           100.0 * count(*) FILTER (WHERE g.is_success) / nullif(count(*) FILTER (WHERE g.ki_population), 0) AS success_rate_pct
    FROM p_game_genre gg JOIN p_games g USING (app_id) GROUP BY 1 ORDER BY games DESC, genre LIMIT {TOP_GENRES}""")
exp.table(gen, f"Scatter: top {TOP_GENRES} genres by game count (x = games, y = success_rate_pct; a game counts under each "
               "of its genres)")
check("the 15 scatter genres equal the planned list", gen["genre"].tolist() == EXPECTED_SCATTER_GENRES, str(gen["genre"].tolist()))
tag_all = q("""
    SELECT t.tag, bool_or(t.is_opinion_tag) AS is_opinion_tag, count(DISTINCT g.app_id) AS games,
           count(DISTINCT g.app_id) FILTER (WHERE g.ki_population) AS ki_population_games,
           count(DISTINCT g.app_id) FILTER (WHERE g.is_success) AS successful_games
    FROM p_game_tag t JOIN p_games g USING (app_id) GROUP BY 1""")
tag_all["success_rate_pct"] = 100.0 * tag_all["successful_games"] / tag_all["ki_population_games"].where(tag_all["ki_population_games"] > 0)
tag_qual = tag_all[tag_all["ki_population_games"] >= MIN_TAG_GAMES].sort_values(
    ["success_rate_pct", "tag"], ascending=[False, True]).reset_index(drop=True)
tag_qual["rank_with_opinion_tags"] = range(1, len(tag_qual) + 1)
tag_q = tag_qual[~tag_qual["is_opinion_tag"]].reset_index(drop=True)
tag_top = tag_q.head(TOP_TAGS).drop(columns="is_opinion_tag").copy()
tag_top.insert(0, "rank", range(1, len(tag_top) + 1))
exp.table(tag_top, f"Tag bar: top {TOP_TAGS} tags by success rate among tags with {MIN_TAG_GAMES}+ games in ki_population, "
                   "opinion tags excluded (tooltip: ki_population_games and games; rank_with_opinion_tags is the rank "
                   "before the exclusion)")
exp.p(f"Tags with {MIN_TAG_GAMES}+ games in ki_population: {len(tag_qual):,} of {len(tag_all):,} tags; "
      f"{int(tag_qual['is_opinion_tag'].sum())} of them are opinion tags, leaving {len(tag_q):,}.")
excluded = tag_all[tag_all["is_opinion_tag"]].merge(
    tag_qual[["tag", "rank_with_opinion_tags"]], on="tag", how="left").sort_values("success_rate_pct", ascending=False)
excluded = excluded.drop(columns="is_opinion_tag").rename(columns={"rank_with_opinion_tags": "rank_among_500plus_tags"})
exp.table(excluded, "Opinion tags flagged in game_tag[is_opinion_tag] (players apply them to games that already succeeded; "
                    "decided). rank_among_500plus_tags is blank for tags below the 500-game threshold, which cannot reach "
                    "the bar anyway")
exp.p("Moddable stays on the bar (decided) but partly reflects popularity, since mod communities form around successful "
      "games.")
print(f"\nTag bar: {len(tag_qual):,} of {len(tag_all):,} tags have {MIN_TAG_GAMES}+ games with 10+ reviews; "
      f"{int(tag_qual['is_opinion_tag'].sum())} opinion tags excluded. Top {TOP_TAGS}:")
print(tag_top.to_string(index=False, float_format=lambda x: f"{x:,.3f}"))
print("Excluded opinion tags:")
print(excluded.to_string(index=False, float_format=lambda x: f"{x:,.3f}"))
present = {t.strip().lower() for t in tag_all["tag"]}
absent = [t for t in OPINION_TAGS if t.lower() not in present]
n_flag_tags = int(tag_all["is_opinion_tag"].sum())
check("opinion tags: every listed tag exists in game_tag and is flagged", not absent and n_flag_tags == len(OPINION_TAGS),
      f"({n_flag_tags} flagged; absent: {absent or 'none'})")
check("opinion tags: none is in the recomputed top 15", not tag_top["tag"].isin(tag_all.loc[tag_all["is_opinion_tag"], "tag"]).any())
check("opinion tags: top 15 equals the list expected from the user decision", tag_top["tag"].tolist() == EXPECTED_TOP_TAGS,
      str(tag_top["tag"].tolist()))
check(f"at least {TOP_TAGS} non-opinion tags have {MIN_TAG_GAMES}+ games in ki_population", len(tag_q) >= TOP_TAGS,
      f"({len(tag_q):,} tags)")
if len(tag_q) > TOP_TAGS:
    tie = round(tag_q.iloc[TOP_TAGS - 1]["success_rate_pct"], 9) == round(tag_q.iloc[TOP_TAGS]["success_rate_pct"], 9)
    check("tag bar: rank 15 and rank 16 do not tie (a tie would show 16 bars in Power BI)", not tie)

exp.h(2, "7. By release year")
yr = q("""
    WITH r AS (SELECT release_year, total_reviews, pct_positive, is_invisible, is_success, ki_population,
                      row_number() OVER (PARTITION BY release_year ORDER BY review_sort_key DESC) AS rk,
                      count(*) OVER (PARTITION BY release_year) AS n FROM p_games)
    SELECT release_year, any_value(n) AS releases, 100 * median(pct_positive) AS median_pct_positive_pct,
           100.0 * count(*) FILTER (WHERE is_invisible) / count(*) AS share_invisible_pct,
           100.0 * count(*) FILTER (WHERE is_success) / nullif(count(*) FILTER (WHERE ki_population), 0) AS success_rate_pct,
           100 * sum(total_reviews) FILTER (WHERE rk <= ceil(round(n * 0.01, 9))) / nullif(sum(total_reviews), 0) AS top_1pct_share_pct,
           100 * sum(total_reviews) FILTER (WHERE rk <= ceil(round(n * 0.10, 9))) / nullif(sum(total_reviews), 0) AS top_10pct_share_pct
    FROM r GROUP BY release_year ORDER BY release_year""")
exp.table(yr, "Per release year (combo chart: releases and share_invisible_pct; top 1% line; median_pct_positive_pct is "
              "takeaway text only); matches reports/05_key_numbers.md")
check("2025 top 1% share 87.8% and 2024 median pct_positive 87.5%",
      round(yr.loc[yr.release_year == 2025, "top_1pct_share_pct"].iloc[0], 1) == 87.8
      and round(yr.loc[yr.release_year == 2024, "median_pct_positive_pct"].iloc[0], 1) == 87.5)
bk_year = q("""
    SELECT release_year, review_bucket, review_bucket_sort, count(*) AS games,
           100.0 * count(*) / sum(count(*)) OVER (PARTITION BY release_year) AS share_of_year_pct
    FROM p_games GROUP BY 1, 2, 3 ORDER BY 1, 3""")
wide = bk_year.pivot(index="release_year", columns="review_bucket", values="share_of_year_pct").reindex(
    columns=[b[0] for b in BUCKETS]).fillna(0.0).reset_index()
exp.table(wide, "100% stacked column: share of each release year's games by review bucket (percent)")

exp.h(2, "8. Slicer spot checks (release-year range, pooled over the selected years)")
for lo, hi in SPOT_RANGES:
    where = f"release_year BETWEEN {lo} AND {hi}"
    mb = measures_block(where)
    exp.table(pd.DataFrame([{"measure": k, "display": v[1], "raw": v[0]} for k, v in mb.items()]),
              f"Release years {lo} to {hi}")
    exp.table(text_only_block(where), f"Text only, release years {lo} to {hi}")
    b2 = bucket_table(where)
    exp.table(b2.drop(columns="review_bucket_sort"), f"Share of games (bucket) and Share of reviews (bucket), release "
                                                     f"years {lo} to {hi}")
exp.p("Top 1% and top 10% review share are computed within the selected games (n = games in the selected range), not "
      "per year. They equal the per-year values in section 7 when one year is selected. The 500-game threshold of the "
      "tag bar is evaluated inside the selected years, so the tag list changes with the slicer.")

exp.h(2, "9. Static visuals (do not follow the slicer; label: all games, 2005 to 2025)")
exp.table(pd.DataFrame([
    {"visual": "Gini card", "expected": f"{GINI_LITERAL:.3f}"},
    {"visual": "Release multiple card (2025 / 2015)", "expected": f"{multiple:.2f}x ({n_y[2025]:,} / {n_y[2015]:,})"},
    {"visual": "Overview funnel and price band column (no slicer on the page)",
     "expected": f"{base['Game count'][1]} > {base['KI population games'][1]} > {base['Successful games'][1]}"},
]))
exp.write(EXP)

# ---------------------------------------------------------------------------
# 5. M queries and column types
# ---------------------------------------------------------------------------
stage("m_queries.md")
M_TYPE = {"BIGINT": ("Int64.Type", "Whole number"), "INTEGER": ("Int64.Type", "Whole number"),
          "DOUBLE": ("type number", "Decimal number"), "DATE": ("type date", "Date"),
          "BOOLEAN": ("type logical", "True/False"), "VARCHAR": ("type text", "Text")}
mq = Doc()
mq.p("# Power Query (M) code for every table")
mq.p(f"Generated {datetime.now():%Y-%m-%d %H:%M} by scripts/06_powerbi_prep.py from the written files, so column names "
     "and types match the data exactly. Use one variant for all tables: Parquet (default) or CSV (fallback). The "
     "parameter DataFolder (Text) holds the folder, with no trailing backslash, for example D:\\powerbi\\data. Paste "
     "each block into a Blank Query (Advanced Editor) and name the query exactly as the table name in the heading.")
mq.p("Parameter DataFolder, as it appears in the Advanced Editor if created as a query instead of through Manage "
     "Parameters:")
mq.lines.append('```\n"D:\\powerbi\\data" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]\n```\n')
for name in ALL_TABLES:
    cols = [(c[0], c[1]) for c in con.execute(f"DESCRIBE SELECT * FROM p_{name}").fetchall()]
    for _, t in cols:
        if t not in M_TYPE:
            sys.exit(f"Unmapped column type {t} in {name}")
    mq.h(2, name + ("" if name in LOADED else " (optional, not loaded by default)"))
    mq.lines.append("Parquet:\n\n```\nlet\n    Source = Parquet.Document(File.Contents(DataFolder & \"\\" + name
                    + ".parquet\"))\nin\n    Source\n```\n")
    typed = ", ".join("{\"" + c + "\", " + M_TYPE[t][0] + "}" for c, t in cols)
    mq.lines.append("CSV:\n\n```\nlet\n    Source = Csv.Document(File.Contents(DataFolder & \"\\" + name
                    + ".csv\"), [Delimiter = \",\", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),\n"
                    "    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),\n"
                    "    Typed = Table.TransformColumnTypes(Promoted, {" + typed + "}, \"en-US\")\nin\n    Typed\n```\n")
    mq.table(pd.DataFrame([{"column": c, "type_in_power_bi": M_TYPE[t][1]} for c, t in cols]),
             f"Column types to check after load: {name}")
mq.write(MQ)

# ---------------------------------------------------------------------------
# 6. Report
# ---------------------------------------------------------------------------
stage("report")
rep = Doc()
rep.p("# Step 6 (revised in step 7): Power BI data package")
rep.p(f"Generated {datetime.now():%Y-%m-%d %H:%M}. Output folder: powerbi/data (output/ is untouched). Parquet is "
      "snappy-compressed; CSV is UTF-8, comma, ISO dates, TRUE/FALSE booleans, nulls empty.")
rep.table(files_df, "Files written (sizes in MB)")
rep.p(f"Genre flags (top {N_GENRE_FLAGS} by game count): " + ", ".join(f"{c} ({g})" for g, c in flag_cols) + ".")
rep.p("Columns added to games: release_era, release_era_sort, platform_count, language_band, language_band_sort, "
      "price_band_sort, ki_population, the ten genre flags, publishing_type (helper: legend and card labels), "
      "review_sort_key (helper: exact top 1% and top 10% shares) and, from step 7, review_bucket and "
      "review_bucket_sort. Added to review_velocity: window_reviews, month_share (null when window_reviews < 10) and, "
      "from step 7, cum_month_share (running share of the 12-month window reviews, same null rule). New tables "
      "(step 7): funnel_stage (stage, stage_sort; disconnected) and indie_group (app_id, definition, group_label; one row "
      "per game and definition, blank is_self_published and blank has_indie_tag left out). pareto_curve is still written "
      "(game_percentile, cum_review_share, game_permille) but no longer loaded: the Pareto visual was removed in step 7.")
rep.table(bk.drop(columns="review_bucket_sort"), "Review buckets (all games): games, share of games, reviews, share of "
                                                 "reviews, min and max total_reviews")
if len(small):
    rep.p("**ATTENTION: buckets with fewer than 20 games, never merged: "
          + ", ".join(f"{r.bucket} ({r.games})" for r in small.itertuples()) + ".**")
    for r in small.itertuples():
        rep.p(f"Decision for {r.bucket}: " + ACCEPTED_SMALL.get(r.bucket, "open, ask the user") + ".")
else:
    rep.p("No review bucket has fewer than 20 games; no bucket was merged.")
rep.p(f"Tag bar: {len(tag_qual):,} of {len(tag_all):,} tags have {MIN_TAG_GAMES}+ games in ki_population; "
      f"{int(tag_qual['is_opinion_tag'].sum())} of them are opinion tags (flagged in game_tag[is_opinion_tag], excluded "
      f"from the bar: {', '.join(OPINION_TAGS)}). The top {TOP_TAGS} of the remaining {len(tag_q):,} by success rate are "
      "listed in powerbi/expected_values.md, section 6.")
rep.table(pd.DataFrame([{"check": d, "result": "pass" if ok else "FAIL", "detail": det} for d, ok, det in checks]),
          "Checks")
peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6
rep.p(f"Runtime {time.perf_counter() - T0:.1f} s; peak resident memory {peak:.2f} GB.")
rep.write(REP)

n_fail = sum(1 for _, ok, _ in checks if not ok)
print(f"\nDone in {time.perf_counter() - T0:.1f} s. {len(checks)} checks, {n_fail} failed.")
print(f"Wrote {DATA}, {EXP}, {MQ}, {REP}")
if n_fail:
    sys.exit(1)
