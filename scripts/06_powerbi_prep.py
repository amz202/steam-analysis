#!/usr/bin/env python3
"""Step 6a: Power BI data package.

Inputs: output/*.parquet (never modified).
Outputs: powerbi/data/<table>.parquet and .csv, powerbi/expected_values.md, powerbi/m_queries.md,
reports/06_powerbi_prep.md.

Tables written: games (27 columns + added columns), game_genre, game_tag, review_velocity (+ window_reviews,
month_share), calendar, pareto_curve, and two optional tables (rec_summary, long_tail) that no planned page uses.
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
TOP_GENRES, TOP_TAGS = 15, 20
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
LOADED = ["games", "game_genre", "game_tag", "review_velocity", "calendar", "pareto_curve"]
OPTIONAL = ["rec_summary", "long_tail"]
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
           g.total_reviews * 10000000 + (10000000 - g.app_id) AS review_sort_key
    FROM o_games g LEFT JOIN f USING (app_id)
    ORDER BY g.app_id""")
check("price_band_sort has no null (all price bands known)", scalar(
    "SELECT count(*) FROM t_games WHERE price_band_sort IS NULL") == 0)

con.execute("CREATE TABLE t_game_genre AS SELECT * FROM o_game_genre")
con.execute("CREATE TABLE t_game_tag AS SELECT * FROM o_game_tag")
con.execute("CREATE TABLE t_calendar AS SELECT * FROM o_calendar")
con.execute("CREATE TABLE t_rec_summary AS SELECT * FROM o_rec_summary")
con.execute("CREATE TABLE t_long_tail AS SELECT * FROM o_long_tail")
con.execute(f"""
    CREATE TABLE t_review_velocity AS
    SELECT v.*, w.window_reviews,
           CASE WHEN w.window_reviews >= {MIN_REVIEWS} THEN v.reviews::DOUBLE / w.window_reviews END AS month_share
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
        SELECT count(*), sum(total_reviews), median(price),
               count(*) FILTER (WHERE price_band = 'Free'), count(*) FILTER (WHERE is_invisible),
               count(*) FILTER (WHERE is_success), count(*) FILTER (WHERE ki_population),
               median(pct_positive), median(owners_midpoint), median(total_reviews),
               median(owners_midpoint) FILTER (WHERE ki_population), median(total_reviews) FILTER (WHERE ki_population),
               count(*) FILTER (WHERE is_self_published), count(is_self_published)
        FROM p_games WHERE {where}""").fetchone()
    n, rev, mprice, nfree, ninv, nsucc, nki, mpp, mown, mrev, mown10, mrev10, nself, nself_nn = r
    t1, t10 = top_shares(where)
    return {"Game count": (n, d_int(n)), "Total reviews": (rev, d_int(rev)),
            "Median price": (mprice, d_price(mprice)),
            "Share free": (nfree / n, d_pct(nfree / n)), "Share invisible": (ninv / n, d_pct(ninv / n)),
            "Successful games": (nsucc, d_int(nsucc)), "KI population games": (nki, d_int(nki)),
            "Success rate": (nsucc / nki if nki else None, d_pct(nsucc / nki if nki else None)),
            "Median pct positive": (mpp, d_pct(mpp)),
            "Median owners": (mown, d_int(mown)), "Median reviews": (mrev, d_int(mrev)),
            "Median owners (10+ reviews)": (mown10, d_int(mown10)),
            "Median reviews (10+ reviews)": (mrev10, d_int(mrev10)),
            "Share self-published": (nself / nself_nn if nself_nn else None,
                                     d_pct(nself / nself_nn if nself_nn else None)),
            "Top 1% review share": (t1, d_pct(t1)), "Top 10% review share": (t10, d_pct(t10))}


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

exp.h(2, "1. No filters, every measure")
rows = [{"measure": k, "display": v[1], "raw": v[0]} for k, v in base.items()]
rows.insert(8, {"measure": "Release multiple 2015 to 2025 (static)", "display": f"{multiple:.2f}x", "raw": multiple})
rows.append({"measure": "Gini (static)", "display": f"{GINI_LITERAL:.3f}", "raw": gini_all})
rows.append({"measure": "Velocity month share, month 0, all games reference (incl. blank is_self_published)",
             "display": d_pct(curve.loc[0, "all_games_reference"]), "raw": curve.loc[0, "all_games_reference"]})
exp.table(pd.DataFrame(rows), "Measure values with no filter and no slicer")
exp.p("Median owners (all games) is 10,000 for every group because half of all games sit in the 0 - 20000 owners "
      "bracket; this is not an error. The (10+ reviews) variants restrict to games with 10 or more reviews.")

check("Game count 114,003", base["Game count"][0] == 114003)
check("Total reviews 145,319,802", base["Total reviews"][0] == 145319802)
check("Successful games 3,320", base["Successful games"][0] == 3320)
check("KI population 56,427", base["KI population games"][0] == 56427)
check("Success rate 5.884%", round(base["Success rate"][0] * 100, 3) == 5.884)
check("Share free 15.752%", round(base["Share free"][0] * 100, 3) == 15.752)
check("Share invisible 50.504%", round(base["Share invisible"][0] * 100, 3) == 50.504)
check("Median price 2.99", round(base["Median price"][0], 2) == 2.99)
check("Top 1% share 0.794 and top 10% share 0.975", round(base["Top 1% review share"][0], 3) == 0.794
      and round(base["Top 10% review share"][0], 3) == 0.975)
check("Release multiple 8.66", round(multiple, 2) == 8.66, f"({n_y[2025]:,} / {n_y[2015]:,})")
check("Gini equals the literal 0.976", round(gini_all, 3) == GINI_LITERAL, f"({gini_all:.4f})")
for key, col in (("all", "all_games_reference"), ("self", "self_published"), ("not", "not_self_published")):
    got = [round(float(x), 3) for x in curve[col]]
    check(f"velocity curve '{key}' equals reports/05_key_numbers.md", got == EXPECTED_CURVE[key], str(got))


def group_table(col, label_sql=None):
    label = label_sql or f"CAST({col} AS VARCHAR)"
    return q(f"""
        SELECT coalesce({label}, 'blank') AS "group", count(*) AS games,
               median(owners_midpoint) AS median_owners, median(total_reviews) AS median_reviews,
               median(owners_midpoint) FILTER (WHERE ki_population) AS median_owners_10plus,
               median(total_reviews) FILTER (WHERE ki_population) AS median_reviews_10plus,
               100 * median(pct_positive) AS median_pct_positive_pct,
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

exp.h(2, "2. Blank filters: games removed")
exp.p("The Indie comparison cards and the velocity line carry a visual-level filter that drops blank values, so no "
      "blank series or card appears. Games removed by those filters:")
exp.table(pd.DataFrame([
    {"visual": "Self-published comparison cards (is_self_published blank)", "games_removed": n_blank_self,
     "of_games": base["Game count"][0]},
    {"visual": "Indie tag comparison cards (has_indie_tag blank, untagged games)", "games_removed": n_blank_tag,
     "of_games": base["Game count"][0]},
    {"visual": "Velocity line, all full-window games (is_self_published blank)", "games_removed": n_vel_blank,
     "of_games": n_vel_games},
    {"visual": "Velocity line, headline population (10+ reviews in the 12 months; blank removed)",
     "games_removed": n_vel_head_blank, "of_games": n_vel_head},
]), "Games removed by the blank filters")
exp.p(f"Velocity line population after the filter: {n_vel_head_self:,} self-published and {n_vel_head_not:,} "
      "not self-published games (step 4 reports 14,154 and 7,165).")
check("velocity headline population is 14,154 self-published and 7,165 not", n_vel_head_self == 14154
      and n_vel_head_not == 7165)

exp.h(2, "3. Self-published (visual-level filter keeps True and False; the blank row is shown for reference only)")
exp.table(group_table("is_self_published"), "Comparison cards, self-published vs not")
exp.p("Cards on the page use the (10+ reviews) medians (median_owners_10plus, median_reviews_10plus) and the "
      "success rate (ki_population_games is its denominator).")
exp.table(curve.rename(columns={"month": "month"}), "Velocity month share (median per-game share of window reviews), "
                                                    "games with 10+ reviews in the 12 months")

exp.h(2, "4. Indie tag (visual-level filter keeps True and False; untagged games are blank)")
exp.table(group_table("has_indie_tag"), "Comparison cards, Indie tag vs no Indie tag")

exp.h(2, "5. Success rate by price band")
bands = q("""
    SELECT price_band, price_band_sort, count(*) AS games, count(*) FILTER (WHERE ki_population) AS ki_population_games,
           count(*) FILTER (WHERE is_success) AS successful_games,
           100.0 * count(*) FILTER (WHERE is_success) / nullif(count(*) FILTER (WHERE ki_population), 0) AS success_rate_pct
    FROM p_games GROUP BY 1, 2 ORDER BY 2""")
best = bands.sort_values("success_rate_pct", ascending=False).iloc[0]
bands["highlight"] = np.where(bands["price_band"] == best["price_band"], "teal", "")
exp.table(bands.drop(columns="price_band_sort"), "Success rate by price band (bar chart)")
exp.p(f"Highest success rate: **{best['price_band']}** ({best['success_rate_pct']:.1f}%). This is the one bar to colour "
      "teal; all other bars are navy.")
check(f"highest success-rate price band is {EXPECTED_HIGHLIGHT_BAND} (named in the build guide)",
      best["price_band"] == EXPECTED_HIGHLIGHT_BAND, f"(found {best['price_band']})")

exp.h(2, "5b. Success rate by release era (ki_population only)")
era = q("""
    SELECT release_era, release_era_sort, count(*) FILTER (WHERE ki_population) AS ki_population_games,
           count(*) FILTER (WHERE is_success) AS successful_games,
           100.0 * count(*) FILTER (WHERE is_success) / nullif(count(*) FILTER (WHERE ki_population), 0) AS success_rate_pct
    FROM p_games GROUP BY 1, 2 ORDER BY 2""")
exp.table(era.drop(columns="release_era_sort"), "Success rate by release era (table under the price band bar)")
exp.p("release_era is not a Key Influencers explain-by field (owners are cumulative, the pre-2012 catalogue was curated "
      "and only surviving old games reach 10 or more reviews); it is shown as a table with the note: Older games have "
      "had more time to gather owners and were released into a curated store.")

exp.h(2, "6. Genres and tags")
gen = q(f"""
    SELECT gg.genre, count(*) AS games, median(g.owners_midpoint) AS median_owners,
           median(g.owners_midpoint) FILTER (WHERE g.ki_population) AS median_owners_10plus,
           100 * median(g.pct_positive) AS median_pct_positive_pct,
           100.0 * count(*) FILTER (WHERE g.is_success) / nullif(count(*) FILTER (WHERE g.ki_population), 0) AS success_rate_pct
    FROM p_game_genre gg JOIN p_games g USING (app_id) GROUP BY 1 ORDER BY games DESC, genre LIMIT {TOP_GENRES}""")
exp.table(gen, f"Top {TOP_GENRES} genres by game count (bar and matrix; a game counts under each of its genres)")
tags = q(f"SELECT tag, count(DISTINCT app_id) AS games FROM p_game_tag GROUP BY 1 ORDER BY games DESC, tag LIMIT {TOP_TAGS}")
exp.table(tags, f"Top {TOP_TAGS} tags by game count")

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
exp.table(yr, "Per release year (releases chart, market line, top 1% line); matches reports/05_key_numbers.md")
check("2025 top 1% share 87.8% and 2024 median pct_positive 87.5%",
      round(yr.loc[yr.release_year == 2025, "top_1pct_share_pct"].iloc[0], 1) == 87.8
      and round(yr.loc[yr.release_year == 2024, "median_pct_positive_pct"].iloc[0], 1) == 87.5)

exp.h(2, "8. Slicer spot checks (release-year range, pooled over the selected years)")
for lo, hi in SPOT_RANGES:
    mb = measures_block(f"release_year BETWEEN {lo} AND {hi}")
    exp.table(pd.DataFrame([{"measure": k, "display": v[1], "raw": v[0]} for k, v in mb.items()]),
              f"Release years {lo} to {hi}")
exp.p("Top 1% and top 10% review share are computed within the selected games (n = games in the selected range), not "
      "per year. They equal the per-year values in section 7 when one year is selected.")

exp.h(2, "9. Static visuals (do not follow the slicer; label: all games, 2005 to 2025)")
exp.table(pd.DataFrame([
    {"visual": "Gini card", "expected": f"{GINI_LITERAL:.3f}"},
    {"visual": "Release multiple card (2025 / 2015)", "expected": f"{multiple:.2f}x ({n_y[2025]:,} / {n_y[2015]:,})"},
    {"visual": "Pareto curve, top 1% of games", "expected": d_pct(scalar(
        "SELECT cum_review_share FROM p_pareto_curve WHERE game_permille = 10"))},
    {"visual": "Pareto curve, top 10% of games", "expected": d_pct(scalar(
        "SELECT cum_review_share FROM p_pareto_curve WHERE game_permille = 100"))},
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
rep.p("# Step 6: Power BI data package")
rep.p(f"Generated {datetime.now():%Y-%m-%d %H:%M}. Output folder: powerbi/data (output/ is untouched). Parquet is "
      "snappy-compressed; CSV is UTF-8, comma, ISO dates, TRUE/FALSE booleans, nulls empty.")
rep.table(files_df, "Files written (sizes in MB)")
rep.p(f"Genre flags (top {N_GENRE_FLAGS} by game count): " + ", ".join(f"{c} ({g})" for g, c in flag_cols) + ".")
rep.p("Columns added to games: release_era, release_era_sort, platform_count, language_band, language_band_sort, "
      "price_band_sort, ki_population, the ten genre flags, publishing_type (helper: legend and card labels) and "
      "review_sort_key (helper: exact top 1% and top 10% shares). Added to review_velocity: window_reviews and "
      "month_share (null when window_reviews < 10). pareto_curve: game_percentile, cum_review_share, game_permille.")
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
