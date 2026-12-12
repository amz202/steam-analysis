#!/usr/bin/env python3
"""Step 5: calendar, long tail, Boxleiter robustness checks, key numbers, data dictionary, limitations.

Inputs: everything in output/ (games, game_genre, game_tag, rec_summary, review_velocity) and
interim/top50_excluded_games.parquet (written by scripts/03b_finalize_games.py: the games that list one of the
top-50 publishers by owners or by distinct developers).

Outputs: output/calendar.parquet, output/long_tail.parquet, reports/05_key_numbers.md,
reports/data_dictionary.md, reports/limitations.md (regenerated in full on every run: edit the text in this
script, not the file).

Run from the project root: python scripts/05_checks_calendar.py
"""
import math
import os
import resource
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
MIN_REVIEWS = 10                  # pct_positive and "visible" cut
SUCCESS_MIN_OWNERS = 200000       # bracket lower bound (same constant as step 3b)
SUCCESS_MIN_PCT = 0.80
JACCARD_MIN = 0.70                # success set counts as robust at or above this
JACCARD_BORDERLINE_MARGIN = 0.01  # below JACCARD_MIN by less than this: reported as "borderline"
SPEARMAN_MIN = 0.90               # genre ranking counts as robust at or above this
CALENDAR_START, CALENDAR_END = "2005-01-01", "2025-12-31"
DATA_START = date(2010, 10, 15)   # first review date in recommendations.csv (steps 1 and 4)
EARLY_DATA_DAYS = 90              # same constant as step 4
TOP_SHARES = (0.01, 0.05, 0.10, 0.20)
TOP_GENRES = 15
TOP_TAGS = 20
MEMORY_LIMIT = "12GB"

# Values printed in reports/03b_finalize_games.md (games with >= 10 reviews), used as a cross-check only
EXPECTED_3B = {
    "no exclusion": {True: (39101, 4.460), False: (16898, 9.202)},
    "owners": {True: (38748, 4.142), False: (15390, 6.192)},
    "devs": {True: (38843, 4.286), False: (13139, 8.007)},
}
EXPECTED_EXCLUDED = {"owners": 2008, "devs": 4994}

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
T = {name: OUT / f"{name}.parquet" for name in
     ("games", "game_genre", "game_tag", "rec_summary", "review_velocity")}
TOP50 = ROOT / "interim" / "top50_excluded_games.parquet"
OUT_CAL = OUT / "calendar.parquet"
OUT_LT = OUT / "long_tail.parquet"
REP_KEY = ROOT / "reports" / "05_key_numbers.md"
REP_DICT = ROOT / "reports" / "data_dictionary.md"
REP_LIM = ROOT / "reports" / "limitations.md"
DUCK_TMP = ROOT / "interim" / "duckdb_tmp"

# ---------------------------------------------------------------------------
# Report helpers (years and app_ids are printed without thousands separators)
# ---------------------------------------------------------------------------
md = []
PLAIN_HINTS = ("app_id", "year")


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
    plain = any(hint in str(col) for hint in PLAIN_HINTS)
    if isinstance(v, (int, float, np.integer, np.floating)):
        if v == int(v) and abs(v) < 1e15:
            return str(int(v)) if plain else f"{int(v):,}"
        return f"{v:,.3f}"
    return str(v).replace("|", "\\|").replace("\n", " ")


def table(df, caption=None, out=None):
    out = md if out is None else out
    if caption:
        out.append(f"\n**{caption}**\n")
    if df is None or len(df) == 0:
        out.append("_(no rows)_\n")
        return
    cols = list(df.columns)
    out.append("| " + " | ".join(str(c) for c in cols) + " |")
    out.append("|" + "|".join("---" for _ in cols) + "|")
    for row in df.itertuples(index=False):
        out.append("| " + " | ".join(fmt(v, c) for v, c in zip(row, cols)) + " |")
    out.append("")


def h(level, title, out=None):
    (md if out is None else out).append("\n" + "#" * level + " " + title + "\n")


def p(text, out=None):
    (md if out is None else out).append(text + "\n")


def stage(msg):
    print(f"[{time.perf_counter() - T0:7.1f}s] {msg}", flush=True)


def ceil_k(n, share):
    return int(math.ceil(round(n * share, 9)))


def spearman(a, b):
    ra, rb = pd.Series(a).rank().to_numpy(), pd.Series(b).rank().to_numpy()
    return float(np.corrcoef(ra, rb)[0, 1])


def direction(not_sp, sp):
    if pd.isna(not_sp) or pd.isna(sp):
        return "n/a"
    if not_sp > sp:
        return "not self-published higher"
    if not_sp < sp:
        return "self-published higher"
    return "equal"


def gap_verdict(dirs):
    if any(d in ("equal", "n/a") for d in dirs):
        return "inconclusive"
    return "robust" if len(set(dirs)) == 1 else "not robust"


# ---------------------------------------------------------------------------
# Column descriptions for the data dictionary (every output column must have one)
# ---------------------------------------------------------------------------
DESC = {
    "games": {
        "app_id": "Steam app id (join key between all tables)",
        "name": "Game title",
        "release_date": "Release date (FronkonGames)",
        "release_year": "Year of release_date",
        "price": "Price in USD at dataset collection time (0 = free)",
        "price_band": "Free, <$5, $5-10, $10-20, $20-40 or $40+ (lower bound inclusive)",
        "owners_midpoint": "Midpoint of the estimated owners bracket (main owners metric)",
        "positive": "Positive Steam reviews",
        "negative": "Negative Steam reviews",
        "total_reviews": "positive + negative",
        "pct_positive": "positive / total_reviews as a fraction; null when total_reviews < 10",
        "is_invisible": "True when total_reviews < 10",
        "median_playtime": "Median playtime in hours; null when the source has no value (about 25k games have one)",
        "metacritic": "Metacritic score; null when missing (source 0)",
        "developer": "Developer names joined with ' | '; null when none (placeholders removed)",
        "developer_count": "Number of developer names",
        "publisher": "Publisher names joined with ' | '; null when none (placeholders removed)",
        "publisher_count": "Number of publisher names",
        "windows": "Runs on Windows",
        "mac": "Runs on macOS",
        "linux": "Runs on Linux",
        "language_count": "Number of supported languages; 0 when the list is empty",
        "is_self_published": "Every publisher is also a developer (indie headline definition); null when no developer or no publisher",
        "has_indie_tag": "Carries the Indie tag; null for games without tags (comparison definition)",
        "is_success": "Owners bracket lower bound >= 200000 and pct_positive >= 0.80 (Key Influencers target)",
        "owners_boxleiter_low": "total_reviews x 30 (robustness check only)",
        "owners_boxleiter_high": "total_reviews x 50 (robustness check only)",
    },
    "game_genre": {
        "app_id": "Steam app id (many-to-one to games)",
        "genre": "Genre name as in the source (Indie, Free To Play and Early Access kept)",
    },
    "game_tag": {
        "app_id": "Steam app id (many-to-one to games)",
        "tag": "User tag name",
        "votes": "Votes for the tag on this game",
    },
    "rec_summary": {
        "app_id": "Steam app id (at most one row per games row)",
        "rec_total_reviews": "Reviews of the game in recommendations.csv (a sample; differs from games.total_reviews)",
        "rec_recommended": "Of those, reviews with is_recommended = true",
        "pct_recommended": "rec_recommended / rec_total_reviews; null when rec_total_reviews < 10",
        "median_hours": "Median review hours (capped at 1,000 in the source; zero-hour reviews included)",
        "first_review_date": "Date of the first review in recommendations.csv",
        "last_review_date": "Date of the last review in recommendations.csv",
        "anchor_date": "Earlier of games.release_date and first_review_date (start of the velocity window)",
        "anchor_source": "'release' or 'first_review' (which date gave anchor_date; a tie counts as release)",
        "has_full_window": "anchor_date >= 2010-10-15 and anchor_date + 12 months <= 2023-01-01",
    },
    "review_velocity": {
        "app_id": "Steam app id (many-to-one to games)",
        "month": "Month index 0 to 11 from anchor_date; month k covers [anchor + k months, anchor + k+1 months)",
        "reviews": "Reviews in that month (0 when none; table is dense, 12 rows per game)",
        "recommended": "Of those, reviews with is_recommended = true",
        "pct_recommended": "recommended / reviews; null when reviews = 0",
    },
    "calendar": {
        "date": "Calendar date, 2005-01-01 to 2025-12-31 (join to games.release_date)",
        "year": "Calendar year",
        "quarter": "Quarter number 1 to 4",
        "month": "Month number 1 to 12",
        "month_name": "Month name (sort by month)",
        "year_month": "YYYY-MM",
    },
    "long_tail": {
        "app_id": "Steam app id (one row per game; one-to-one with games)",
        "review_rank": "1 = most reviewed game by games.total_reviews; ties broken by app_id; unique 1..N",
        "cum_review_share": "Share of all reviews held by games ranked 1 up to this rank (Pareto curve)",
        "game_percentile": "review_rank / N (0 to 1; small = most reviewed)",
    },
}


def main():
    for pth in list(T.values()) + [TOP50]:
        if not pth.exists():
            hint = " (re-run scripts/03b_finalize_games.py to write it)" if pth == TOP50 else ""
            raise SystemExit(f"Missing input: {pth}{hint}")
    DUCK_TMP.mkdir(parents=True, exist_ok=True)
    REP_KEY.parent.mkdir(parents=True, exist_ok=True)

    con = duckdb.connect()
    con.execute(f"SET memory_limit='{MEMORY_LIMIT}'")
    con.execute(f"SET temp_directory='{DUCK_TMP}'")

    def q(sql):
        return con.execute(sql).df()

    def scalar(sql):
        return con.execute(sql).fetchone()[0]

    for name, pth in T.items():
        con.execute(f"CREATE VIEW {name} AS SELECT * FROM read_parquet('{pth}')")
    con.execute(f"CREATE VIEW top50 AS SELECT * FROM read_parquet('{TOP50}')")

    n_games = scalar("SELECT count(*) FROM games")
    total_reviews = scalar("SELECT sum(total_reviews) FROM games")
    n_visible = scalar(f"SELECT count(*) FROM games WHERE total_reviews >= {MIN_REVIEWS}")

    # ======================================================================
    # 1. Calendar
    # ======================================================================
    stage("calendar")
    con.execute(f"""
        CREATE TABLE calendar AS
        SELECT CAST(d AS DATE) AS date, CAST(year(d) AS INTEGER) AS year, CAST(quarter(d) AS INTEGER) AS quarter,
               CAST(month(d) AS INTEGER) AS month, monthname(d) AS month_name, strftime(d, '%Y-%m') AS year_month
        FROM generate_series(DATE '{CALENDAR_START}', DATE '{CALENDAR_END}', INTERVAL 1 DAY) AS t(d)
        ORDER BY 1
    """)
    n_cal = scalar("SELECT count(*) FROM calendar")

    # ======================================================================
    # 2. Long tail
    # ======================================================================
    stage("long tail")
    con.execute("""
        CREATE TABLE lt AS
        SELECT app_id, total_reviews, release_year, CAST(review_rank AS INTEGER) AS review_rank,
               CAST(sum(total_reviews) OVER (ORDER BY review_rank) AS DOUBLE) / sum(total_reviews) OVER () AS cum_review_share,
               review_rank * 1.0 / count(*) OVER () AS game_percentile
        FROM (SELECT app_id, total_reviews, release_year,
                     row_number() OVER (ORDER BY total_reviews DESC, app_id) AS review_rank FROM games)
    """)
    tmp_cal, tmp_lt = OUT_CAL.with_suffix(".tmp.parquet"), OUT_LT.with_suffix(".tmp.parquet")
    con.execute(f"COPY (SELECT * FROM calendar ORDER BY date) TO '{tmp_cal}' (FORMAT PARQUET, COMPRESSION zstd)")
    con.execute(f"COPY (SELECT app_id, review_rank, cum_review_share, game_percentile FROM lt ORDER BY review_rank) "
                f"TO '{tmp_lt}' (FORMAT PARQUET, COMPRESSION zstd)")
    os.replace(tmp_cal, OUT_CAL)
    os.replace(tmp_lt, OUT_LT)

    def gini(cond):
        return scalar(f"""
            SELECT 2.0 * sum(CAST(i AS DOUBLE) * x) / (n * sum(x)) - (n + 1.0) / n
            FROM (SELECT total_reviews AS x, row_number() OVER (ORDER BY total_reviews, app_id) AS i,
                         count(*) OVER () AS n FROM games WHERE {cond})
            GROUP BY n""")

    lt_rows = []
    for k in TOP_SHARES:
        cut = ceil_k(n_games, k)
        lt_rows.append({"top_share_of_games": f"{int(round(k * 100))}%", "games": cut,
                        "share_of_all_reviews": scalar(f"SELECT cum_review_share FROM lt WHERE review_rank = {cut}")})
    lt_df = pd.DataFrame(lt_rows)
    n_lt_invisible = scalar(f"SELECT count(*) FROM games WHERE total_reviews < {MIN_REVIEWS}")
    n_lt_zero = scalar("SELECT count(*) FROM games WHERE total_reviews = 0")
    gini_all, gini_vis = gini("TRUE"), gini(f"total_reviews >= {MIN_REVIEWS}")
    conc_year = q(f"""
        WITH r AS (SELECT release_year, total_reviews,
                          row_number() OVER (PARTITION BY release_year ORDER BY total_reviews DESC, app_id) AS rk,
                          count(*) OVER (PARTITION BY release_year) AS n FROM games)
        SELECT release_year, any_value(n) AS games, sum(total_reviews) AS reviews,
               sum(total_reviews) FILTER (WHERE rk <= ceil(round(n * 0.01, 9))) / nullif(sum(total_reviews), 0) AS top_1pct_share,
               sum(total_reviews) FILTER (WHERE rk <= ceil(round(n * 0.10, 9))) / nullif(sum(total_reviews), 0) AS top_10pct_share
        FROM r GROUP BY release_year ORDER BY release_year""")

    # ======================================================================
    # 3. Boxleiter robustness
    # ======================================================================
    stage("Boxleiter checks")
    excl_sql = {"no exclusion": "TRUE",
                "owners": "app_id NOT IN (SELECT app_id FROM top50 WHERE exclusion = 'owners')",
                "devs": "app_id NOT IN (SELECT app_id FROM top50 WHERE exclusion = 'devs')"}
    excl_label = {"no exclusion": "no exclusion",
                  "owners": "excluding top 50 publishers by owners (in-house AAA test)",
                  "devs": "excluding top 50 publishers by distinct developers (publishing-house test)"}
    measures = (("owners_midpoint", "midpoint"), ("owners_boxleiter_low", "Boxleiter low (x30)"),
                ("owners_boxleiter_high", "Boxleiter high (x50)"))
    gap_rows, verdicts = [], []
    for key, cond in excl_sql.items():
        dirs = []
        for col, mlabel in measures:
            r = con.execute(f"""
                SELECT median({col}) FILTER (WHERE is_self_published) AS sp,
                       median({col}) FILTER (WHERE NOT is_self_published) AS nsp
                FROM games WHERE total_reviews >= {MIN_REVIEWS} AND is_self_published IS NOT NULL AND {cond}""").fetchone()
            sp, nsp = r
            d = direction(nsp, sp)
            dirs.append(d)
            gap_rows.append({"version": excl_label[key], "measure": mlabel, "median_self_published": sp,
                             "median_not_self_published": nsp, "difference_not_minus_self": nsp - sp,
                             "ratio_not_over_self": (nsp / sp) if sp else None, "direction": d})
        verdicts.append({"check": "3a indie gap (games >= 10 reviews)", "version": excl_label[key],
                         "measure": "direction under midpoint, Boxleiter low, Boxleiter high",
                         "verdict": gap_verdict(dirs)})
    gap_df = pd.DataFrame(gap_rows)

    n_target = scalar(f"SELECT count(*) FROM games WHERE total_reviews >= {MIN_REVIEWS} AND owners_midpoint >= {SUCCESS_MIN_OWNERS}")
    box_cut = scalar(f"""SELECT owners_boxleiter_low FROM games WHERE total_reviews >= {MIN_REVIEWS}
                         ORDER BY owners_boxleiter_low DESC LIMIT 1 OFFSET {n_target - 1}""")
    n_box_set = scalar(f"SELECT count(*) FROM games WHERE total_reviews >= {MIN_REVIEWS} AND owners_boxleiter_low >= {box_cut}")
    n_box_tied = scalar(f"SELECT count(*) FROM games WHERE total_reviews >= {MIN_REVIEWS} AND owners_boxleiter_low = {box_cut}")

    def overlap(bracket_cond, box_cond, label):
        r = con.execute(f"""
            SELECT count(*) FILTER (WHERE ({bracket_cond}) AND ({box_cond})),
                   count(*) FILTER (WHERE ({bracket_cond}) AND NOT ({box_cond})),
                   count(*) FILTER (WHERE NOT ({bracket_cond}) AND ({box_cond}))
            FROM games WHERE total_reviews >= {MIN_REVIEWS}""").fetchone()
        both, only_b, only_x = r
        jac = both / (both + only_b + only_x)
        return {"set": label, "bracket_set_size": both + only_b, "boxleiter_set_size": both + only_x, "both": both,
                "only_bracket": only_b, "only_boxleiter": only_x, "jaccard": jac}, jac

    ov_top, jac_top = overlap(f"owners_midpoint >= {SUCCESS_MIN_OWNERS}", f"owners_boxleiter_low >= {box_cut}",
                              "top owners set (before pct_positive)")
    ov_succ, jac_succ = overlap("is_success", f"owners_boxleiter_low >= {box_cut} AND pct_positive >= {SUCCESS_MIN_PCT}",
                                "success set (with pct_positive >= 0.80)")
    ov_df = pd.DataFrame([ov_top, ov_succ])
    if jac_succ >= JACCARD_MIN:
        jac_verdict = "robust"
    elif jac_succ >= JACCARD_MIN - JACCARD_BORDERLINE_MARGIN:
        jac_verdict = f"borderline (Jaccard {jac_succ:.3f})"
    else:
        jac_verdict = "not robust"
    pct_bracket_also = 100.0 * ov_succ["both"] / (ov_succ["both"] + ov_succ["only_bracket"])
    verdicts.append({"check": "3b success set", "version": "success set vs is_success",
                     "measure": f"Jaccard vs cut-off {JACCARD_MIN}", "verdict": jac_verdict})

    def genre_table(cond):
        g = q(f"""
            SELECT x.genre, count(*) AS games, CAST(sum(g.owners_midpoint) AS DOUBLE) AS owners_midpoint_total,
                   CAST(sum(g.owners_boxleiter_low) AS DOUBLE) AS owners_boxleiter_low_total
            FROM game_genre x JOIN games g ON g.app_id = x.app_id WHERE {cond} GROUP BY x.genre""")
        g["rank_midpoint"] = g["owners_midpoint_total"].rank(ascending=False, method="average")
        g["rank_boxleiter_low"] = g["owners_boxleiter_low_total"].rank(ascending=False, method="average")
        return g

    g_all, g_vis = genre_table("TRUE"), genre_table(f"g.total_reviews >= {MIN_REVIEWS}")
    games_per_genre = q("SELECT genre, count(*) AS games FROM game_genre GROUP BY genre ORDER BY games DESC, genre")
    top_genres = list(games_per_genre["genre"].head(TOP_GENRES))
    sub = g_all[g_all["genre"].isin(top_genres)]
    sp_rows = [
        ("all genres, all games", len(g_all), spearman(g_all["owners_midpoint_total"], g_all["owners_boxleiter_low_total"])),
        (f"top {TOP_GENRES} genres by game count, all games", len(sub),
         spearman(sub["owners_midpoint_total"], sub["owners_boxleiter_low_total"])),
        (f"all genres, games with >= {MIN_REVIEWS} reviews", len(g_vis),
         spearman(g_vis["owners_midpoint_total"], g_vis["owners_boxleiter_low_total"])),
    ]
    sp_df = pd.DataFrame(sp_rows, columns=["population", "genres", "spearman"])
    for r in sp_rows:
        verdicts.append({"check": "3c genre ranking", "version": r[0], "measure": f"Spearman {r[2]:.3f}",
                         "verdict": "robust" if r[2] >= SPEARMAN_MIN else "not robust"})
    top10 = pd.DataFrame({
        "rank": range(1, 11),
        "genre_by_midpoint": g_all.sort_values("owners_midpoint_total", ascending=False)["genre"].head(10).to_list(),
        "owners_midpoint_total": g_all["owners_midpoint_total"].sort_values(ascending=False).head(10).to_list(),
        "genre_by_boxleiter_low": g_all.sort_values("owners_boxleiter_low_total", ascending=False)["genre"].head(10).to_list(),
        "owners_boxleiter_low_total": g_all["owners_boxleiter_low_total"].sort_values(ascending=False).head(10).to_list()})
    verdict_df = pd.DataFrame(verdicts)

    # ======================================================================
    # 4. Key numbers report
    # ======================================================================
    stage("key numbers")
    h(1, "Key numbers")
    p(f"Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}. Numbers only, one neutral sentence per section. Source: "
      f"output/*.parquet. Success rates are given twice: among games with >= {MIN_REVIEWS} reviews, and among all games "
      "(is_success is false for games below the review threshold; this is the population Key Influencers sees).")

    # -- Overview -----------------------------------------------------------------------------
    h(2, "Overview")
    ov = q(f"""
        SELECT count(*) AS games, sum(total_reviews) AS total_reviews, median(price) AS median_price_all,
               median(price) FILTER (WHERE price > 0) AS median_price_paid,
               round(100.0 * count(*) FILTER (WHERE price = 0) / count(*), 3) AS pct_free,
               round(100.0 * count(*) FILTER (WHERE is_invisible) / count(*), 3) AS pct_invisible,
               count(*) FILTER (WHERE is_success) AS success_count,
               round(100.0 * count(*) FILTER (WHERE is_success) / count(*) FILTER (WHERE total_reviews >= {MIN_REVIEWS}), 3)
                   AS success_pct_of_10plus
        FROM games""")
    table(ov)
    p(f"The games table holds {n_games:,} games released 2005 to 2025 and {total_reviews:,} reviews.")

    # -- Market over time ---------------------------------------------------------------------
    h(2, "Market over time")
    yr = q(f"""
        SELECT release_year, count(*) AS releases, median(pct_positive) AS median_pct_positive,
               round(100.0 * count(*) FILTER (WHERE is_invisible) / count(*), 3) AS pct_invisible
        FROM games GROUP BY release_year ORDER BY release_year""")
    table(yr, "Releases, median pct_positive (games with a value) and share invisible per release year")
    r15 = int(yr.loc[yr["release_year"] == 2015, "releases"].iloc[0])
    r25 = int(yr.loc[yr["release_year"] == 2025, "releases"].iloc[0])
    growth = r25 / r15
    p(f"Releases grew from {r15:,} in 2015 to {r25:,} in 2025, a multiple of {growth:.2f}.")

    # -- Genres and tags ----------------------------------------------------------------------
    def rates(label_expr, from_sql="games g", order="min(g.release_year)", where="TRUE", label="group"):
        return q(f"""
            SELECT {label_expr} AS "{label}", count(*) AS games,
                   count(*) FILTER (WHERE g.total_reviews >= {MIN_REVIEWS}) AS games_10plus,
                   count(*) FILTER (WHERE g.is_success) AS successes,
                   round(100.0 * count(*) FILTER (WHERE g.is_success)
                         / nullif(count(*) FILTER (WHERE g.total_reviews >= {MIN_REVIEWS}), 0), 3) AS success_rate_pct_10plus,
                   round(100.0 * count(*) FILTER (WHERE g.is_success) / count(*), 3) AS success_rate_pct_all
            FROM {from_sql} WHERE {where} GROUP BY 1 ORDER BY {order}""")

    h(2, "Genres and tags")
    gen_in = ", ".join("'" + g.replace("'", "''") + "'" for g in top_genres)
    gen = q(f"""
        SELECT x.genre, count(*) AS games, median(g.owners_midpoint) AS median_owners_midpoint,
               median(g.pct_positive) AS median_pct_positive,
               round(100.0 * count(*) FILTER (WHERE g.is_success)
                     / nullif(count(*) FILTER (WHERE g.total_reviews >= {MIN_REVIEWS}), 0), 3) AS success_rate_pct_10plus,
               round(100.0 * count(*) FILTER (WHERE g.is_success) / count(*), 3) AS success_rate_pct_all
        FROM game_genre x JOIN games g ON g.app_id = x.app_id WHERE x.genre IN ({gen_in})
        GROUP BY x.genre ORDER BY games DESC, x.genre""")
    table(gen, f"Top {TOP_GENRES} genres by game count (a game counts under each of its genres)")
    tags = q(f"""
        SELECT tag, count(*) AS games, round(100.0 * count(*) / {n_games}, 3) AS pct_of_all_games
        FROM game_tag GROUP BY tag ORDER BY games DESC, tag LIMIT {TOP_TAGS}""")
    table(tags, f"Top {TOP_TAGS} tags by game count")
    p(f"{games_per_genre['genre'].nunique()} distinct genres and {scalar('SELECT count(DISTINCT tag) FROM game_tag'):,} "
      "distinct tags are present.")

    # -- Indie vs studio ----------------------------------------------------------------------
    h(2, "Indie vs studio")

    def compare(col, where="TRUE", label=None):
        parts = []
        for o, (pop, cond) in enumerate((("all games with a value", "TRUE"),
                                         (f"games with >= {MIN_REVIEWS} reviews", f"total_reviews >= {MIN_REVIEWS}"))):
            parts.append(f"""
                SELECT {o} AS o, '{pop}' AS population, CAST({col} AS VARCHAR) AS "{label or col}",
                       count(*) AS games, median(owners_midpoint) AS median_owners_midpoint,
                       median(total_reviews) AS median_total_reviews, median(pct_positive) AS median_pct_positive,
                       count(*) FILTER (WHERE is_success) AS successes,
                       round(100.0 * count(*) FILTER (WHERE is_success)
                             / nullif(count(*) FILTER (WHERE total_reviews >= {MIN_REVIEWS}), 0), 3) AS success_rate_pct_10plus,
                       round(100.0 * count(*) FILTER (WHERE is_success) / count(*), 3) AS success_rate_pct_all
                FROM games WHERE {col} IS NOT NULL AND {where} AND {cond} GROUP BY {col}""")
        return q(" UNION ALL ".join(parts) + f' ORDER BY o, "{label or col}" DESC').drop(columns=["o"])

    table(q("""
        SELECT 'is_self_published' AS definition, count(*) FILTER (WHERE is_self_published) AS true_games,
               count(*) FILTER (WHERE NOT is_self_published) AS false_games,
               count(*) FILTER (WHERE is_self_published IS NULL) AS null_games,
               round(100.0 * count(*) FILTER (WHERE is_self_published) / count(is_self_published), 3) AS true_share_pct_of_evaluated
        FROM games
        UNION ALL
        SELECT 'has_indie_tag', count(*) FILTER (WHERE has_indie_tag), count(*) FILTER (WHERE NOT has_indie_tag),
               count(*) FILTER (WHERE has_indie_tag IS NULL),
               round(100.0 * count(*) FILTER (WHERE has_indie_tag) / count(has_indie_tag), 3)
        FROM games"""), "Shares under each definition (null games are left out of the comparisons)")
    table(compare("is_self_published"), "Headline definition: self-published (true) vs not (false)")
    table(compare("has_indie_tag"), "Comparison definition: Indie tag (true) vs no Indie tag (false); untagged games left out")
    table(q("""
        SELECT has_indie_tag, is_self_published, count(*) AS games FROM games
        WHERE has_indie_tag IS NOT NULL AND is_self_published IS NOT NULL
        GROUP BY 1, 2 ORDER BY 1 DESC, 2 DESC"""), "2x2: Indie tag vs self-published (tagged games with a self-published value)")
    table(q("""
        SELECT count(*) AS games, count(*) FILTER (WHERE has_indie_tag = is_self_published) AS agree,
               round(100.0 * count(*) FILTER (WHERE has_indie_tag = is_self_published) / count(*), 3) AS agreement_pct,
               count(*) FILTER (WHERE has_indie_tag AND NOT is_self_published) AS indie_tag_not_self_published,
               count(*) FILTER (WHERE NOT has_indie_tag AND is_self_published) AS self_published_not_indie_tag
        FROM games WHERE has_indie_tag IS NOT NULL AND is_self_published IS NOT NULL"""), "Agreement of the two definitions")

    ver_frames, warn_3b = [], []
    for key in ("no exclusion", "owners", "devs"):
        df = compare("is_self_published", where=excl_sql[key])
        df.insert(0, "version", excl_label[key])
        ver_frames.append(df)
        sub10 = df[df["population"].str.startswith("games with")]
        for _, row in sub10.iterrows():
            exp = EXPECTED_3B[key][row["is_self_published"] == "true"]
            if int(row["games"]) != exp[0] or abs(row["success_rate_pct_10plus"] - exp[1]) > 0.0015:
                warn_3b.append(f"{key} / {row['is_self_published']}: got {int(row['games'])} games and "
                               f"{row['success_rate_pct_10plus']:.3f}%, 3b report {exp[0]} and {exp[1]:.3f}%")
    table(pd.concat(ver_frames, ignore_index=True),
          "Three versions side by side (recomputed from games.parquet and interim/top50_excluded_games.parquet)")
    excl_counts = {k: scalar(f"SELECT count(DISTINCT app_id) FROM top50 WHERE exclusion = '{k}'") for k in ("owners", "devs")}
    table(pd.DataFrame([{"exclusion": k, "games_excluded": v, "games_excluded_in_3b_report": EXPECTED_EXCLUDED[k]}
                        for k, v in excl_counts.items()]), "Games removed by each exclusion")
    if warn_3b:
        p("**WARNING: differences from the step 3b report:** " + "; ".join(warn_3b))
    else:
        p("The recomputed three versions equal the step 3b report (games and success rates, games with >= 10 reviews).")

    # -- What predicts success ----------------------------------------------------------------
    h(2, "What predicts success")
    p("Univariate success rates only, to cross-check Key Influencers. Not a model; groups are not independent "
      "(a game counts once per genre).")
    table(rates("g.price_band", order="min(CASE g.price_band WHEN 'Free' THEN 0 WHEN '<$5' THEN 1 WHEN '$5-10' THEN 2 "
                "WHEN '$10-20' THEN 3 WHEN '$20-40' THEN 4 ELSE 5 END)", label="price_band"), "By price_band")
    table(rates("x.genre", from_sql="games g JOIN game_genre x ON x.app_id = g.app_id", order="count(*) DESC, x.genre",
                where=f"x.genre IN ({gen_in})", label="genre"), f"By genre (top {TOP_GENRES} by game count)")
    table(rates("CAST(CAST(g.windows AS INTEGER) + CAST(g.mac AS INTEGER) + CAST(g.linux AS INTEGER) AS VARCHAR)",
                order="min(CAST(g.windows AS INTEGER) + CAST(g.mac AS INTEGER) + CAST(g.linux AS INTEGER))",
                label="platform_count"), "By platform count (windows + mac + linux)")
    table(rates("CASE WHEN g.language_count = 0 THEN '0 (none listed)' WHEN g.language_count = 1 THEN '1' "
                "WHEN g.language_count <= 5 THEN '2-5' WHEN g.language_count <= 10 THEN '6-10' ELSE '11+' END",
                order="min(g.language_count)", label="language_count_band"), "By language_count band")
    table(rates("CASE WHEN g.is_self_published IS NULL THEN 'n/a' WHEN g.is_self_published THEN 'true' ELSE 'false' END",
                order="min(CASE WHEN g.is_self_published IS NULL THEN 2 WHEN g.is_self_published THEN 1 ELSE 0 END)",
                label="is_self_published"), "By is_self_published")
    table(rates("CASE WHEN g.has_indie_tag IS NULL THEN 'n/a' WHEN g.has_indie_tag THEN 'true' ELSE 'false' END",
                order="min(CASE WHEN g.has_indie_tag IS NULL THEN 2 WHEN g.has_indie_tag THEN 1 ELSE 0 END)",
                label="has_indie_tag"), "By has_indie_tag")
    table(rates("g.release_year", label="release_year"), "By release_year")

    # -- Long tail ----------------------------------------------------------------------------
    h(2, "Long tail")
    table(lt_df, "Share of all reviews held by the top share of games (ranked by games.total_reviews, all games)")
    table(pd.DataFrame([{"games": n_games, "games_below_10_reviews": n_lt_invisible,
                         "pct_below_10_reviews": 100.0 * n_lt_invisible / n_games, "games_with_0_reviews": n_lt_zero,
                         "pct_with_0_reviews": 100.0 * n_lt_zero / n_games, "gini_all_games": gini_all,
                         f"gini_games_{MIN_REVIEWS}plus_reviews": gini_vis}]), "Concentration")
    table(conc_year, "Concentration within each release year (top share = ceil(share x games that year))")
    p("Newer games have had less time to collect reviews, so part of the rise in concentration by release year reflects "
      "game age, not only a market shift.")
    p(f"The top 1% of games hold {100 * lt_df.loc[0, 'share_of_all_reviews']:.1f}% and the top 10% hold "
      f"{100 * lt_df.loc[2, 'share_of_all_reviews']:.1f}% of all reviews; the Gini coefficient is {gini_all:.3f}.")

    # -- Launch decay -------------------------------------------------------------------------
    h(2, "Launch decay")
    con.execute("""
        CREATE TABLE vg AS
        SELECT v.app_id, v.month, v.reviews, g.is_self_published, g.name,
               sum(v.reviews) OVER (PARTITION BY v.app_id) AS wtot
        FROM review_velocity v JOIN games g ON g.app_id = v.app_id""")
    pops = [("all games", "TRUE"), ("self-published", "is_self_published IS TRUE"),
            ("not self-published", "is_self_published IS FALSE")]

    def curve(scope_sql, expr, agg, norm_min=None):
        out = None
        for name, pf in pops:
            where = f"{scope_sql} AND {pf}" + (f" AND wtot >= {norm_min}" if norm_min else "")
            d = q(f'SELECT month, {agg}({expr}) AS "{name}" FROM vg WHERE {where} GROUP BY month ORDER BY month')
            out = d if out is None else out.merge(d, on="month", how="outer")
        return out

    scopes = [(f"Games with >= {MIN_REVIEWS} reviews in the 12-month window (headline)", f"wtot >= {MIN_REVIEWS}"),
              ("All full-window games", "wtot >= 0")]
    decay_rows = []
    for sname, ssql in scopes:
        n_in = {name: scalar(f"SELECT count(DISTINCT app_id) FROM vg WHERE {ssql} AND {pf}") for name, pf in pops}
        h(3, sname)
        table(pd.DataFrame([n_in]), "Games in population")
        table(curve(ssql, "CAST(reviews AS DOUBLE) / wtot", "median", norm_min=1),
              "Normalized curve: median per-game share of window reviews in each month index")
        for name, pf in pops:
            r = con.execute(f"""
                SELECT sum(reviews) FILTER (WHERE month = 0), sum(reviews),
                       median(CAST(reviews AS DOUBLE) / wtot) FILTER (WHERE month = 0 AND wtot >= 1)
                FROM vg WHERE {ssql} AND {pf}""").fetchone()
            decay_rows.append({"scope": sname.split(" (")[0], "population": name, "month0_reviews": r[0],
                               "window_reviews": r[1], "pooled_share_in_month_0": r[0] / r[1],
                               "median_per_game_share_in_month_0": r[2]})
    table(pd.DataFrame(decay_rows), "Share of first-year reviews landing in month 0")
    d0 = decay_rows[0]
    p(f"Month 0 holds {100 * d0['pooled_share_in_month_0']:.1f}% of first-year reviews pooled and a median of "
      f"{100 * d0['median_per_game_share_in_month_0']:.1f}% per game ({d0['scope'].lower()}).")

    # month 8 spike
    top_m8 = q("""
        SELECT app_id, name, reviews AS reviews_in_month_8 FROM vg
        WHERE month = 8 AND is_self_published IS FALSE ORDER BY reviews DESC, app_id LIMIT 5""")
    m8 = con.execute("""
        SELECT count(*), sum(reviews), avg(reviews) FROM vg WHERE month = 8 AND is_self_published IS FALSE""").fetchone()
    spike = top_m8.iloc[0]
    mean_with, mean_without = m8[2], (m8[1] - spike["reviews_in_month_8"]) / (m8[0] - 1)
    table(top_m8, "Not self-published games with the most reviews in month 8 of their window")
    p(f"Mean month 8 reviews, not self-published full-window games ({m8[0]:,} games): {mean_with:.3f} with and "
      f"{mean_without:.3f} without {spike['name']} (app_id {int(spike['app_id'])}, {int(spike['reviews_in_month_8']):,} reviews in month 8).")

    # -- Robustness section -------------------------------------------------------------------
    h(2, "Boxleiter robustness checks")
    p("Check only, not truth. Boxleiter owners are total_reviews x 30 (low) and x 50 (high), so a Boxleiter ranking is a "
      f"review-count ranking. Cut-offs for the verdicts: Jaccard >= {JACCARD_MIN} (borderline when within "
      f"{JACCARD_BORDERLINE_MARGIN} below it), Spearman >= {SPEARMAN_MIN}; "
      "for the indie gap the direction must be the same under all three measures (equal medians count as inconclusive).")
    h(3, "3a. Indie gap, games with >= 10 reviews")
    table(gap_df, "Median owners, self-published vs not")
    sr = {}
    for key, df in zip(("no exclusion", "owners", "devs"), ver_frames):
        sv = df[df["population"].str.startswith("games with")].set_index("is_self_published")["success_rate_pct_10plus"]
        sr[key] = (sv["true"], sv["false"])
    tied = [k for k in ("owners", "devs")
            if gap_df[(gap_df["version"] == excl_label[k]) & (gap_df["measure"] == "midpoint")]["direction"].iloc[0] == "equal"]
    box_hold = all(gap_df[(gap_df["version"] == excl_label[k]) & gap_df["measure"].str.startswith("Boxleiter")]["direction"]
                   .eq("not self-published higher").all() for k in tied)
    rate_hold = all(sr[k][1] > sr[k][0] for k in tied)
    box_ratios = ", ".join(
        f"{gap_df[(gap_df['version'] == excl_label[k]) & (gap_df['measure'] == 'Boxleiter low (x30)')]['ratio_not_over_self'].iloc[0]:.2f}"
        for k in tied)
    if tied and box_hold and rate_hold:
        tied_note = (
            "In the two exclusion versions the midpoint medians tie because of bracket coarseness (both medians sit in the "
            "0 - 20000 bracket, midpoint 10,000), while Boxleiter and success rates still show the gap "
            f"(Boxleiter low ratios {box_ratios}; "
            f"success rate self-published vs not, games with >= {MIN_REVIEWS} reviews: "
            + "; ".join(f"{sr[k][0]:.2f}% vs {sr[k][1]:.2f}%" for k in tied) + ").")
    else:
        tied_note = "Midpoint medians tie in at least one version; see the Boxleiter and success-rate columns above."
    p(tied_note)
    h(3, "3b. Success set")
    p(f"Bracket set size N = {n_target:,} games with >= {MIN_REVIEWS} reviews and bracket lower bound >= {SUCCESS_MIN_OWNERS:,} "
      f"({100.0 * n_target / n_visible:.3f}% of {n_visible:,}). Boxleiter set = games with >= {MIN_REVIEWS} reviews with "
      f"owners_boxleiter_low >= {box_cut:,} (the N-th largest value). {n_box_tied:,} games are tied at that value and all are "
      f"included, so the Boxleiter set has {n_box_set:,} games ({100.0 * n_box_set / n_visible:.3f}%). Low and high rank "
      "identically, so one set is shown for both.")
    table(ov_df, "Overlap with the bracket-based set")
    p(f"{ov_succ['both']:,} of {ov_succ['both'] + ov_succ['only_bracket']:,} bracket successes ({pct_bracket_also:.1f}%) are "
      "also successes under Boxleiter.")
    h(3, "3c. Genre ranking by total owners")
    table(sp_df, "Spearman rank correlation, midpoint vs Boxleiter low")
    table(top10, "Top 10 genres by total owners, all games")
    h(3, "Verdicts")
    table(verdict_df)

    # ======================================================================
    # 5. Integrity
    # ======================================================================
    stage("integrity")
    cal_cover = scalar("SELECT count(*) FROM games WHERE release_date NOT IN (SELECT date FROM calendar)")
    checks = {
        "calendar has 7,670 rows (2005-01-01 to 2025-12-31)": n_cal == 7670,
        "calendar covers every games.release_date": cal_cover == 0,
        "calendar.date is unique": scalar("SELECT count(*) - count(DISTINCT date) FROM calendar") == 0,
        "long_tail rows = games rows": scalar("SELECT count(*) FROM lt") == n_games,
        "long_tail app_id exists in games and is unique":
            scalar("SELECT count(*) FROM lt WHERE app_id NOT IN (SELECT app_id FROM games)") == 0
            and scalar("SELECT count(*) - count(DISTINCT app_id) FROM lt") == 0,
        "long_tail review_rank is exactly 1..N": scalar("SELECT min(review_rank) = 1 AND max(review_rank) = count(*) "
                                                        "AND count(DISTINCT review_rank) = count(*) FROM lt"),
        "long_tail cum_review_share is non-decreasing and ends at 1":
            scalar("""SELECT count(*) FROM (SELECT cum_review_share - lag(cum_review_share) OVER (ORDER BY review_rank) AS d
                      FROM lt) WHERE d < 0""") == 0
            and abs(scalar("SELECT max(cum_review_share) FROM lt") - 1.0) < 1e-9,
        "games.app_id is unique": scalar("SELECT count(*) - count(DISTINCT app_id) FROM games") == 0,
        "game_genre app_ids exist in games": scalar("SELECT count(*) FROM game_genre WHERE app_id NOT IN (SELECT app_id FROM games)") == 0,
        "game_tag app_ids exist in games": scalar("SELECT count(*) FROM game_tag WHERE app_id NOT IN (SELECT app_id FROM games)") == 0,
        "rec_summary app_ids exist in games": scalar("SELECT count(*) FROM rec_summary WHERE app_id NOT IN (SELECT app_id FROM games)") == 0,
        "review_velocity app_ids exist in games": scalar("SELECT count(*) FROM review_velocity WHERE app_id NOT IN (SELECT app_id FROM games)") == 0,
        "rec_summary.app_id is unique": scalar("SELECT count(*) - count(DISTINCT app_id) FROM rec_summary") == 0,
        "top-50 exclusion sets reproduce the 3b game counts": excl_counts == EXPECTED_EXCLUDED,
        "recomputed 3b versions equal the 3b report": not warn_3b,
    }
    ok = all(checks.values())
    h(2, "Integrity checks")
    table(pd.DataFrame([{"check": k, "result": "pass" if v else "FAIL"} for k, v in checks.items()]))

    # ======================================================================
    # 6. Data dictionary
    # ======================================================================
    dd = []
    h(1, "Data dictionary", dd)
    p(f"Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}. All tables are Parquet files in output/ and load as is in "
      "Power BI. app_id is a whole number everywhere.", dd)
    sources = {"games": "games", "game_genre": "game_genre", "game_tag": "game_tag", "rec_summary": "rec_summary",
               "review_velocity": "review_velocity", "calendar": "calendar", "long_tail": "long_tail"}
    missing_desc = []
    table_rows = []
    for tname in sources:
        path = OUT / f"{tname}.parquet"
        cols = con.execute(f"DESCRIBE SELECT * FROM read_parquet('{path}')").fetchall()
        nrows = scalar(f"SELECT count(*) FROM read_parquet('{path}')")
        table_rows.append((tname, nrows, cols))
    h(2, "Tables", dd)
    table(pd.DataFrame([{"table": t, "rows": n, "columns": len(c)} for t, n, c in table_rows]), None, dd)
    for tname, nrows, cols in table_rows:
        h(2, tname, dd)
        p(f"Rows: {nrows:,}.", dd)
        rows = []
        for i, (cname, ctype, *_rest) in enumerate(cols, 1):
            d = DESC.get(tname, {}).get(cname)
            if d is None:
                missing_desc.append(f"{tname}.{cname}")
                d = "(no description yet: add it to DESC in scripts/05_checks_calendar.py)"
            rows.append({"position": i, "column": cname, "type": ctype, "meaning": d})
        table(pd.DataFrame(rows), None, dd)
    h(2, "Power BI relationships", dd)
    table(pd.DataFrame([
        {"from": "games[app_id]", "to": "game_genre[app_id]", "cardinality": "1:*", "note": "bridge; a game has one row per genre"},
        {"from": "games[app_id]", "to": "game_tag[app_id]", "cardinality": "1:*", "note": "bridge; a game has one row per tag"},
        {"from": "games[app_id]", "to": "review_velocity[app_id]", "cardinality": "1:*", "note": "12 rows per game with a full window"},
        {"from": "games[app_id]", "to": "rec_summary[app_id]", "cardinality": "1:1",
         "note": f"rec_summary covers {scalar('SELECT count(*) FROM rec_summary'):,} of {n_games:,} games, so strictly 1:0..1; games without reviews in recommendations.csv show blanks"},
        {"from": "games[app_id]", "to": "long_tail[app_id]", "cardinality": "1:1", "note": "all games"},
        {"from": "calendar[date]", "to": "games[release_date]", "cardinality": "1:*", "note": "calendar covers every release date"},
    ]), None, dd)
    p("Notes: sort month_name by month in Power BI. Genres and tags are bridges, so filtering by a genre and summing a "
      "games measure counts a game once per selected genre. rec_summary.rec_total_reviews is a sample count and is not "
      "comparable with games.total_reviews. review_velocity and rec_summary cover review dates 2010-10-15 to 2022-12-31 only.", dd)

    # ======================================================================
    # 7. Limitations
    # ======================================================================
    n_early = scalar(f"""SELECT count(*) FROM rec_summary WHERE anchor_source = 'first_review'
                         AND first_review_date <= DATE '{DATA_START}' + {EARLY_DATA_DAYS}""")
    n_pre = scalar(f"SELECT count(*) FROM rec_summary WHERE anchor_date < DATE '{DATA_START}'")
    n_full = scalar("SELECT count(*) FROM rec_summary WHERE has_full_window")
    n_first_rev = scalar("SELECT count(*) FROM rec_summary WHERE anchor_source = 'first_review'")
    lim = []
    h(1, "Limitations", lim)
    p("Running list for the written report. Generated by scripts/05_checks_calendar.py: change the text in the script, "
      "not in this file. Each entry names the step that surfaced it.", lim)
    h(2, "Time horizons and sources", lim)
    for s in [
        "Two time horizons. The review data (recommendations.csv) ends on 2022-12-31; games.json is a December 2026 snapshot, scoped here to 2005 to 2025 releases. Review-based tables (rec_summary, review_velocity) say nothing about 2023 onward, while games, owners and price describe the 2026 state. (steps 1, 4)",
        "recommendations.csv covers 37,610 app_ids, a sample of Steam. rec_total_reviews therefore differs from games.total_reviews (FronkonGames positive + negative). (steps 1, 4)",
        "Prices are USD at the time the dataset was collected, not at release; no currency field exists. (CLAUDE.md)",
        "Owners are coarse brackets from a third-party estimate (for example 0 - 20000 covers about half of all games). The bracket midpoint is a convention and the median of owners is often a bracket value. The Boxleiter estimate (reviews x 30 to x 50) is used only as a robustness check. (steps 1, 5)",
        "Playtime exists for about 25k games only and is not used for headline findings. Review hours are capped at 1,000 in the source. (steps 2, 4)",
        f"{n_games:,} games remain after the filters of step 2. Games with no name, no developer and no publisher, or a release outside 2005 to 2025 are excluded (counts in reports/02_build_games.md). 13 games were dropped only because their sole developer or publisher name was a placeholder (none, n/a, tba and similar). (step 2)",
    ]:
        p("- " + s, lim)
    h(2, "Indie definition and publisher matching", lim)
    for s in [
        "Self-published (every publisher is also a developer after name normalization) is a proxy for indie. The Indie tag is a comparison only; the two definitions agree on 58% of tagged games. (step 3b)",
        "The own-label exception (publisher name contained in a developer name, accepted when at least 75% of the publisher's games list that developer) is a fixed cut-off. 405 of the 514 passing pairs involve a publisher with a single game, which passes trivially (1 of 1). (step 3b)",
        "Regional arms of larger publishers (Idea Factory International with Idea Factory, Frontwing USA with Frontwing) pass the own-label test and count as self-published. (step 3b)",
        "Schools appear as publishers (DigiPen, USC Games and others) and some publishers have split spellings (Mango Party and Mango Party News). They are left as in the data. (step 3b)",
        "The top-50-by-owners exclusion list contains single-hit indie studios (for example Game Science, Pocketpair, Facepunch Studios, Smartly Dressed Games, Grinding Gear Games), so excluding it removes some self-published successes along with in-house AAA studios. (step 3b)",
        "pct_positive and pct_recommended exist only for games with at least 10 reviews; the other half of the games is invisible in quality metrics. Metacritic exists for 4,186 games only. has_indie_tag is null for untagged games (27% of kept games). (CLAUDE.md, step 2)",
    ]:
        p("- " + s, lim)
    h(2, "Launch-decay analysis", lim)
    for s in [
        f"{n_pre:,} games released before 2010-10-15 cannot have a full 12-month window (their first reviews exist, but the launch month is not in the data), so launch decay is not measured for the earliest Steam launches. Only {n_full:,} of {scalar('SELECT count(*) FROM rec_summary'):,} games with reviews have a full window. (step 4)",
        f"{n_first_rev:,} games have reviews dated before the FronkonGames release date (re-releases, 1.0 launches, early access). The anchor is the earlier date, so the window follows the first review and not the store launch. (steps 1, 4)",
        f"{n_early:,} games are anchored on first_review with a first review within {EARLY_DATA_DAYS} days of the data start (2010-10-15). Their launch may be the start of the data rather than a real launch. Reported, not excluded. (step 4)",
        "Duplicate (app_id, user_id) review pairs exist (19 extra rows) and are not removed. Month boundaries are calendar months from the anchor day; anchors on day 29 to 31 clamp to the end of shorter months. (step 4)",
        f"The mean launch-decay curve of not self-published games has one outlier spike at month 8: {spike['name']} (app_id {int(spike['app_id'])}) has {int(spike['reviews_in_month_8']):,} reviews in month 8 of its window. The month 8 mean is {mean_with:.1f} with it and {mean_without:.1f} without it. Medians and the normalized curves are not affected. (steps 4, 5)",
    ]:
        p("- " + s, lim)
    h(2, "Long tail (step 5)", lim)
    p("- Newer games have had less time to collect reviews, so part of the rise in review concentration by release year reflects game age, not only a market shift. (step 5)", lim)
    h(2, "Key Influencers (step 6)", lim)
    p("- release_era is not used as a Key Influencers explain-by field, although it is a large factor in the success rate (it stays in the model and is shown as a note on the What predicts success page). Owners are cumulative, the pre-2012 catalogue was curated, and only surviving old games reach 10 or more reviews, so era reflects time on market and selection, not a driver of success. (step 6)", lim)
    h(2, "Robustness checks (step 5)", lim)
    for s in [
        "Boxleiter owners are proportional to total_reviews, so the Boxleiter gap, success set and genre ranking are review-count based by construction. Agreement with the bracket-based results shows that brackets and reviews tell a consistent story, not that either is the true owner count.",
        f"{ov_succ['both']:,} of {ov_succ['both'] + ov_succ['only_bracket']:,} bracket successes ({pct_bracket_also:.1f}%) are also successes under Boxleiter.",
        tied_note,
    ] + [f"{r['check']}, {r['version']}: {r['measure']}, {r['verdict']}." for r in verdicts]:
        p("- " + s, lim)

    # ======================================================================
    # 8. Write files
    # ======================================================================
    runtime = time.perf_counter() - T0
    peak_rss_gb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 / 1024
    h(2, "Runtime")
    p(f"{runtime:.1f} s; peak resident memory {peak_rss_gb:.2f} GB.")
    if missing_desc:
        print("WARNING: columns without a description in DESC: " + ", ".join(missing_desc))
    REP_KEY.write_text("\n".join(md), encoding="utf-8")
    REP_DICT.write_text("\n".join(dd), encoding="utf-8")
    REP_LIM.write_text("\n".join(lim), encoding="utf-8")

    # ---- console summary ---------------------------------------------------------------------
    print()
    print("=" * 70)
    print("STEP 5 SUMMARY")
    print("=" * 70)
    print(f"calendar rows {n_cal:,}; long_tail rows {n_games:,}")
    print("long tail: " + "; ".join(f"top {r['top_share_of_games']} holds {100 * r['share_of_all_reviews']:.1f}%"
                                   for r in lt_rows) + f"; Gini {gini_all:.3f} (>= 10 reviews: {gini_vis:.3f})")
    print(f"games below 10 reviews: {n_lt_invisible:,} ({100.0 * n_lt_invisible / n_games:.1f}%)")
    print(f"concentration per year, top 10% share: 2010 {conc_year.loc[conc_year.release_year == 2010, 'top_10pct_share'].iloc[0]:.3f}, "
          f"2015 {conc_year.loc[conc_year.release_year == 2015, 'top_10pct_share'].iloc[0]:.3f}, "
          f"2020 {conc_year.loc[conc_year.release_year == 2020, 'top_10pct_share'].iloc[0]:.3f}, "
          f"2025 {conc_year.loc[conc_year.release_year == 2025, 'top_10pct_share'].iloc[0]:.3f}")
    print(f"releases 2015 {r15:,} -> 2025 {r25:,} (x{growth:.2f})")
    for v in verdicts:
        print(f"  {v['check']} | {v['version'][:60]} | {v['measure']} | {v['verdict']}")
    print(f"success overlap: both {ov_succ['both']:,}, only bracket {ov_succ['only_bracket']:,}, "
          f"only Boxleiter {ov_succ['only_boxleiter']:,}, Jaccard {jac_succ:.3f}")
    print(f"month 8 spike: {spike['name']} (app_id {int(spike['app_id'])}), mean {mean_with:.2f} -> {mean_without:.2f}")
    print(f"games anchored on first_review within {EARLY_DATA_DAYS} days of data start: {n_early:,}")
    print(f"Integrity checks passed: {ok}")
    for k, v in checks.items():
        if not v:
            print(f"  FAILED: {k}")
    print(f"Reports : {REP_KEY.relative_to(ROOT)}, {REP_DICT.relative_to(ROOT)}, {REP_LIM.relative_to(ROOT)}")
    print(f"Runtime : {runtime:.1f} s; peak RSS {peak_rss_gb:.2f} GB")


if __name__ == "__main__":
    main()
