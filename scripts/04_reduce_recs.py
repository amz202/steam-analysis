#!/usr/bin/env python3
"""Step 4: reduce the 41M recommendations to rec_summary and review_velocity.

DuckDB only over ../data/kozyriev/recommendations.csv (never pandas on it). The CSV is parsed once
into interim/recs_clean.parquet (app_id, user_id, date, is_recommended, hours); every later query
reads that file. The interim file is reused when it is newer than the CSV, unless --rebuild is given.

Scope: app_ids present in output/games.parquet. Rows and app_ids outside it are counted by reason.

rec_summary: one row per in-scope app_id with >= 1 review.
  anchor_date = earlier of games.release_date and first review date (tie: 'release').
  has_full_window = anchor_date >= first review date of the whole file AND
                    anchor_date + 12 months <= last review date of the whole file + 1 day.
review_velocity: has_full_window games only, dense (12 rows per game, month 0 to 11).
  Month k covers [anchor + k months, anchor + (k+1) months); window is half-open.

Run from the project root: python scripts/04_reduce_recs.py [--rebuild]
Writes output/rec_summary.parquet, output/review_velocity.parquet, reports/04_reduce_recs.md.
"""
import os
import resource
import sys
import time
from datetime import date, datetime
from pathlib import Path

import duckdb
import pandas as pd

from steam_common import clean_names_sql

T0 = time.perf_counter()

# ---------------------------------------------------------------------------
# Decided parameters
# ---------------------------------------------------------------------------
MIN_REVIEWS = 10            # pct_recommended is null below this; also the "visible" cut for the curves
WINDOW_MONTHS = 12
EARLY_DATA_DAYS = 90        # first-review anchors within this many days of the data start are flagged
SCOPE_MIN_DATE = "2005-01-01"
SCOPE_MAX_DATE = "2025-12-31"
MEMORY_LIMIT = "12GB"

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT.parent / "data" / "kozyriev" / "recommendations.csv"
GAMES = ROOT / "output" / "games.parquet"
STEP2 = ROOT / "interim" / "games_step2.parquet"
CLEAN = ROOT / "interim" / "recs_clean.parquet"
CLEAN_TMP = ROOT / "interim" / "recs_clean.tmp.parquet"
DUCK_TMP = ROOT / "interim" / "duckdb_tmp"
OUT_SUMMARY = ROOT / "output" / "rec_summary.parquet"
OUT_VELOCITY = ROOT / "output" / "review_velocity.parquet"
REPORT = ROOT / "reports" / "04_reduce_recs.md"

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
    if isinstance(v, bool):
        return str(v)
    plain = any(hint in str(col) for hint in PLAIN_HINTS)
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        if v == int(v) and abs(v) < 1e15:
            return str(int(v)) if plain else f"{int(v):,}"
        return f"{v:,.3f}"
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
        md.append("| " + " | ".join(fmt(v, c) for v, c in zip(row, cols)) + " |")
    md.append("")


def h(level, title):
    md.append("\n" + "#" * level + " " + title + "\n")


def p(text):
    md.append(text + "\n")


def stage(msg):
    print(f"[{time.perf_counter() - T0:7.1f}s] {msg}", flush=True)


def main():
    rebuild = "--rebuild" in sys.argv
    for pth in (CSV, GAMES, STEP2):
        if not pth.exists():
            raise SystemExit(f"Missing input: {pth}")
    DUCK_TMP.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    OUT_SUMMARY.parent.mkdir(parents=True, exist_ok=True)

    con = duckdb.connect()
    con.execute(f"SET memory_limit='{MEMORY_LIMIT}'")
    con.execute(f"SET temp_directory='{DUCK_TMP}'")

    def q(sql):
        return con.execute(sql).df()

    def scalar(sql):
        return con.execute(sql).fetchone()[0]

    h(1, "Step 4: rec_summary and review_velocity")
    p(f"Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}. Runtime and memory are given at the end of the report.")
    p("Rules applied (decided by the user): scope = app_ids in output/games.parquet; anchor_date = earlier of "
      "games.release_date and the first review date (a tie counts as 'release'); has_full_window = anchor_date >= "
      f"first review date in the file and anchor_date + {WINDOW_MONTHS} months <= last review date in the file + 1 day; "
      f"velocity month k covers [anchor + k months, anchor + k+1 months), half-open, months 0 to {WINDOW_MONTHS - 1}, "
      f"dense (12 rows per game, empty months have reviews = 0); pct_recommended is null when the denominator is "
      f"below {MIN_REVIEWS} in rec_summary and when reviews = 0 in review_velocity. Columns of rec_summary are named "
      "rec_total_reviews and rec_recommended so they do not collide with games.total_reviews in Power BI. "
      "median_hours includes zero-hour reviews.")

    # ======================================================================
    # 1. Parse the CSV once
    # ======================================================================
    reuse = (CLEAN.exists() and not rebuild and CLEAN.stat().st_mtime >= CSV.stat().st_mtime)
    if reuse:
        stage(f"reusing {CLEAN.relative_to(ROOT)}")
    else:
        stage("parsing recommendations.csv into interim/recs_clean.parquet (one scan)")
        con.execute(f"""
            COPY (
              SELECT CAST(app_id AS BIGINT) AS app_id, CAST(user_id AS BIGINT) AS user_id,
                     CAST(date AS DATE) AS date, CAST(is_recommended AS BOOLEAN) AS is_recommended,
                     CAST(hours AS DOUBLE) AS hours
              FROM read_csv('{CSV}', header = true)
            ) TO '{CLEAN_TMP}' (FORMAT PARQUET, COMPRESSION zstd)
        """)
        os.replace(CLEAN_TMP, CLEAN)
    con.execute(f"CREATE VIEW rec AS SELECT * FROM read_parquet('{CLEAN}')")

    n_rows = scalar("SELECT count(*) FROM rec")
    n_null = scalar("SELECT count(*) FROM rec WHERE app_id IS NULL OR date IS NULL OR is_recommended IS NULL "
                    "OR hours IS NULL OR user_id IS NULL")
    min_date, max_date = con.execute("SELECT min(date), max(date) FROM rec").fetchone()
    n_rec_apps_all = scalar("SELECT count(DISTINCT app_id) FROM rec")
    con.execute(f"CREATE TABLE win_end AS SELECT DATE '{max_date}' + 1 AS d")
    window_end_excl = scalar("SELECT d FROM win_end")
    stage(f"rows {n_rows:,}, dates {min_date} to {max_date}, app_ids {n_rec_apps_all:,}")

    h(2, "A. Input and data range")
    p(f"Source: ../data/kozyriev/recommendations.csv ({'interim copy reused' if reuse else 'parsed in this run'}: "
      f"interim/recs_clean.parquet). Rows: **{n_rows:,}**. Rows with a null in any kept column: {n_null:,}. "
      f"Distinct app_ids: {n_rec_apps_all:,}.")
    p(f"Review dates in the data: **{min_date}** to **{max_date}** (taken from the data). A window is inside the data "
      f"when anchor_date >= {min_date} and anchor_date + {WINDOW_MONTHS} months <= {window_end_excl} (exclusive end).")

    # ======================================================================
    # 2. Scope: which app_ids are in games
    # ======================================================================
    con.execute(f"""
        CREATE TABLE gm AS
        SELECT CAST(app_id AS BIGINT) AS app_id, CAST(release_date AS DATE) AS release_date, is_self_published
        FROM read_parquet('{GAMES}')
    """)
    n_games = scalar("SELECT count(*) FROM gm")
    n_games_dup = n_games - scalar("SELECT count(DISTINCT app_id) FROM gm")
    con.execute(f"""
        CREATE TABLE fg AS
        SELECT CAST(app_id AS BIGINT) AS id, name,
               CAST(try_strptime(release_date, '%b %d, %Y') AS DATE) AS rd,
               len(dev) = 0 AND len(pub) = 0 AS no_dp
        FROM (SELECT *, {clean_names_sql('developers')} AS dev, {clean_names_sql('publishers')} AS pub
              FROM read_parquet('{STEP2}'))
    """)
    con.execute("CREATE TABLE rec_apps AS SELECT app_id, count(*) AS n FROM rec GROUP BY app_id")
    reasons = q(f"""
        SELECT CASE
                 WHEN g.app_id IS NOT NULL THEN '0. in games (kept)'
                 WHEN f.id IS NULL THEN '1. never in FronkonGames'
                 WHEN f.name IS NULL OR trim(f.name) = '' THEN '2. excluded by our filters: no name'
                 WHEN f.no_dp THEN '3. excluded by our filters: no developer and no publisher'
                 WHEN f.rd IS NULL THEN '4. excluded by our filters: no release date'
                 WHEN f.rd < DATE '{SCOPE_MIN_DATE}' THEN '5. excluded by our filters: release before 2005'
                 WHEN f.rd > DATE '{SCOPE_MAX_DATE}' THEN '6. excluded by our filters: release in 2026'
                 ELSE '7. excluded by our filters: duplicate name + release date' END AS reason,
               count(*) AS n_apps, CAST(sum(r.n) AS BIGINT) AS review_rows
        FROM rec_apps r
        LEFT JOIN gm g ON g.app_id = r.app_id
        LEFT JOIN fg f ON f.id = r.app_id
        GROUP BY 1 ORDER BY 1
    """)
    reasons["reason"] = reasons["reason"].str.replace(r"^\d\. ", "", regex=True)
    kept_apps = int(reasons.loc[reasons["reason"] == "in games (kept)", "n_apps"].sum())
    kept_rows = int(reasons.loc[reasons["reason"] == "in games (kept)", "review_rows"].sum())
    dropped = reasons[reasons["reason"] != "in games (kept)"]
    dropped_apps, dropped_rows = int(dropped["n_apps"].sum()), int(dropped["review_rows"].sum())
    never_apps = int(reasons.loc[reasons["reason"] == "never in FronkonGames", "n_apps"].sum())
    never_rows = int(reasons.loc[reasons["reason"] == "never in FronkonGames", "review_rows"].sum())

    h(2, "B. Scope: recommendations restricted to app_ids in games.parquet")
    p(f"games.parquet rows: {n_games:,} (duplicate app_ids: {n_games_dup:,}). Recommendation rows kept: "
      f"**{kept_rows:,}** ({100.0 * kept_rows / n_rows:.2f}%) on {kept_apps:,} app_ids. Dropped: **{dropped_rows:,}** "
      f"rows ({100.0 * dropped_rows / n_rows:.2f}%) on {dropped_apps:,} app_ids. Of these, never in FronkonGames: "
      f"{never_apps:,} app_ids ({never_rows:,} rows); in FronkonGames but excluded by our filters: "
      f"{dropped_apps - never_apps:,} app_ids ({dropped_rows - never_rows:,} rows).")
    table(reasons, "All recommendation app_ids by scope outcome (each excluded app_id gets its first matching filter, "
                   "in the order of the step 2 funnel)")

    # ======================================================================
    # 3. rec_summary
    # ======================================================================
    stage("building rec_summary")
    con.execute(f"""
        CREATE TABLE app AS
        SELECT a.app_id, a.n AS rec_total_reviews, a.rec AS rec_recommended, a.med AS median_hours,
               a.first_d AS first_review_date, a.last_d AS last_review_date, g.release_date,
               g.is_self_published,
               least(g.release_date, a.first_d) AS anchor_date,
               CASE WHEN g.release_date <= a.first_d THEN 'release' ELSE 'first_review' END AS anchor_source
        FROM (SELECT app_id, count(*) AS n, sum(CAST(is_recommended AS INTEGER)) AS rec, median(hours) AS med,
                     min(date) AS first_d, max(date) AS last_d
              FROM rec WHERE app_id IN (SELECT app_id FROM gm) GROUP BY app_id) a
        JOIN gm g ON g.app_id = a.app_id
    """)
    con.execute(f"""
        CREATE TABLE rec_summary AS
        SELECT app_id, rec_total_reviews, rec_recommended,
               CASE WHEN rec_total_reviews >= {MIN_REVIEWS}
                    THEN CAST(rec_recommended AS DOUBLE) / rec_total_reviews END AS pct_recommended,
               median_hours, first_review_date, last_review_date, anchor_date, anchor_source,
               (anchor_date >= DATE '{min_date}'
                AND CAST(anchor_date + INTERVAL {WINDOW_MONTHS} MONTH AS DATE) <= DATE '{window_end_excl}') AS has_full_window
        FROM app
    """)
    n_summary = scalar("SELECT count(*) FROM rec_summary")
    n_full = scalar("SELECT count(*) FROM rec_summary WHERE has_full_window")
    n_games_no_rec = n_games - n_summary

    h(2, "C. rec_summary")
    p(f"Rows: **{n_summary:,}** (one per app_id with >= 1 review). games.parquet rows without any review in the "
      f"recommendations table: {n_games_no_rec:,}. Games with a full {WINDOW_MONTHS}-month window "
      f"(has_full_window): **{n_full:,}** ({100.0 * n_full / n_summary:.2f}%).")
    table(q("""
        SELECT anchor_source, count(*) AS games,
               count(*) FILTER (WHERE has_full_window) AS full_window_games,
               round(100.0 * count(*) / sum(count(*)) OVER (), 3) AS pct_of_games
        FROM rec_summary GROUP BY 1 ORDER BY 1
    """), "anchor_source split (all rec_summary games, and those with a full window)")
    table(q(f"""
        SELECT count(*) FILTER (WHERE anchor_date < DATE '{min_date}') AS anchor_before_data_start,
               count(*) FILTER (WHERE anchor_date >= DATE '{min_date}'
                   AND CAST(anchor_date + INTERVAL {WINDOW_MONTHS} MONTH AS DATE) > DATE '{window_end_excl}')
                   AS window_runs_past_data_end,
               count(*) FILTER (WHERE has_full_window) AS full_window,
               count(*) AS total
        FROM rec_summary
    """), "Games outside the full-window rule, by reason")
    p("Games released before the first review date in the file get anchor = release date, so they cannot have a full "
      "window even though their first reviews exist. Launch decay is therefore not measured for the earliest Steam "
      "games.")
    table(q("""
        SELECT CASE WHEN date_diff('day', first_review_date, release_date) BETWEEN 1 AND 7 THEN '1-7 days'
                    WHEN date_diff('day', first_review_date, release_date) BETWEEN 8 AND 30 THEN '8-30 days'
                    WHEN date_diff('day', first_review_date, release_date) BETWEEN 31 AND 365 THEN '31-365 days'
                    ELSE '>365 days' END AS first_review_before_release_by,
               count(*) AS games, count(*) FILTER (WHERE has_full_window) AS full_window_games
        FROM rec_summary s JOIN gm g ON g.app_id = s.app_id
        WHERE anchor_source = 'first_review'
        GROUP BY 1 ORDER BY min(date_diff('day', first_review_date, release_date))
    """), "Games anchored on first_review (first review precedes the release date), by size of the gap")

    # -- data-start check -------------------------------------------------------------------
    early = q(f"""
        SELECT count(*) FILTER (WHERE first_review_date <= DATE '{min_date}' + {EARLY_DATA_DAYS}) AS first_review_within_window_of_data_start,
               count(*) FILTER (WHERE first_review_date <= DATE '{min_date}' + {EARLY_DATA_DAYS}
                                  AND anchor_source = 'first_review') AS anchored_on_first_review,
               count(*) FILTER (WHERE first_review_date <= DATE '{min_date}' + {EARLY_DATA_DAYS}
                                  AND anchor_source = 'first_review' AND has_full_window) AS anchored_on_first_review_and_full_window
        FROM rec_summary
    """)
    n_early_anchor = int(early["anchored_on_first_review"].iloc[0])
    n_early_anchor_full = int(early["anchored_on_first_review_and_full_window"].iloc[0])
    table(early.rename(columns={"first_review_within_window_of_data_start":
                                f"first_review_within_{EARLY_DATA_DAYS}d_of_data_start"}),
          f"Games whose first review falls within {EARLY_DATA_DAYS} days of the data start ({min_date}); for those "
          "anchored on first_review the 'launch' may be the start of the data. Reported only, nothing excluded")

    # -- median_hours -------------------------------------------------------------------------
    h(3, "median_hours distribution (hours are capped at 1,000 in the source)")
    table(q("""
        SELECT count(median_hours) AS games, min(median_hours) AS min, quantile_cont(median_hours, 0.1) AS p10,
               quantile_cont(median_hours, 0.25) AS p25, median(median_hours) AS median,
               quantile_cont(median_hours, 0.75) AS p75, quantile_cont(median_hours, 0.9) AS p90,
               quantile_cont(median_hours, 0.99) AS p99, max(median_hours) AS max,
               count(*) FILTER (WHERE median_hours = 0) AS games_with_median_0,
               count(*) FILTER (WHERE median_hours >= 1000) AS games_with_median_at_cap
        FROM rec_summary
    """), "Per-game median hours (rec_summary.median_hours), all games")
    table(q(f"""
        SELECT count(*) AS review_rows, count(*) FILTER (WHERE hours = 0) AS zero_hours,
               count(*) FILTER (WHERE hours >= 1000) AS at_cap_1000,
               round(100.0 * count(*) FILTER (WHERE hours >= 1000) / count(*), 3) AS pct_at_cap,
               median(hours) AS median_hours_all_rows
        FROM rec WHERE app_id IN (SELECT app_id FROM gm)
    """), "Review-level hours, in-scope rows")
    table(q(f"""
        SELECT count(*) AS games, count(pct_recommended) AS games_with_pct_recommended,
               count(*) - count(pct_recommended) AS null_pct_recommended_under_{MIN_REVIEWS}_reviews,
               median(pct_recommended) AS median_pct_recommended
        FROM rec_summary
    """), f"pct_recommended coverage (null when rec_total_reviews < {MIN_REVIEWS})")

    # -- duplicate (app_id, user_id) ---------------------------------------------------------
    stage("duplicate (app_id, user_id) check")
    dups = q("""
        SELECT count(*) AS duplicated_pairs, coalesce(sum(c), 0) AS rows_in_duplicated_pairs,
               coalesce(sum(c - 1), 0) AS extra_rows, coalesce(max(c), 0) AS max_rows_per_pair,
               count(DISTINCT app_id) AS app_ids_affected
        FROM (SELECT app_id, user_id, count(*) AS c FROM rec
              WHERE app_id IN (SELECT app_id FROM gm) GROUP BY app_id, user_id HAVING count(*) > 1)
    """)
    h(2, "D. Duplicate (app_id, user_id) pairs")
    p("In-scope rows only. Reported only: nothing is removed, all rows count in both tables.")
    table(dups)
    n_dup_extra = int(dups["extra_rows"].iloc[0])

    # ======================================================================
    # 4. review_velocity
    # ======================================================================
    stage("building review_velocity")
    n_before_anchor = scalar("""
        SELECT count(*) FROM rec r JOIN rec_summary s ON s.app_id = r.app_id
        WHERE s.has_full_window AND r.date < s.anchor_date
    """)
    if n_before_anchor != 0:
        raise SystemExit(f"Assertion failed: {n_before_anchor:,} reviews dated before anchor_date")
    con.execute(f"""
        CREATE TABLE rev_win AS
        SELECT app_id, month_idx - CAST(CAST(anchor_date + to_months(CAST(month_idx AS INTEGER)) AS DATE) > date AS INTEGER) AS k,
               anchor_date, date, is_recommended
        FROM (SELECT r.app_id, s.anchor_date, r.date, r.is_recommended,
                     date_diff('month', s.anchor_date, r.date) AS month_idx
              FROM rec r JOIN rec_summary s ON s.app_id = r.app_id
              WHERE s.has_full_window AND r.date >= s.anchor_date
                AND r.date < CAST(s.anchor_date + INTERVAL {WINDOW_MONTHS} MONTH AS DATE))
    """)
    n_win_rows = scalar("SELECT count(*) FROM rev_win")
    n_bad_k = scalar(f"""
        SELECT count(*) FROM rev_win
        WHERE k < 0 OR k > {WINDOW_MONTHS - 1}
           OR date < CAST(anchor_date + to_months(CAST(k AS INTEGER)) AS DATE)
           OR date >= CAST(anchor_date + to_months(CAST(k + 1 AS INTEGER)) AS DATE)
    """)
    if n_bad_k != 0:
        raise SystemExit(f"Assertion failed: {n_bad_k:,} reviews with a month index outside its boundaries")
    con.execute(f"""
        CREATE TABLE velocity AS
        SELECT a.app_id, CAST(m.month AS INTEGER) AS month,
               CAST(coalesce(c.reviews, 0) AS BIGINT) AS reviews,
               CAST(coalesce(c.recommended, 0) AS BIGINT) AS recommended,
               CASE WHEN coalesce(c.reviews, 0) > 0
                    THEN CAST(c.recommended AS DOUBLE) / c.reviews END AS pct_recommended
        FROM (SELECT app_id FROM rec_summary WHERE has_full_window) a
        CROSS JOIN range(0, {WINDOW_MONTHS}) AS m(month)
        LEFT JOIN (SELECT app_id, k, count(*) AS reviews, sum(CAST(is_recommended AS INTEGER)) AS recommended
                   FROM rev_win GROUP BY app_id, k) c
               ON c.app_id = a.app_id AND c.k = m.month
    """)
    n_vel = scalar("SELECT count(*) FROM velocity")

    # ======================================================================
    # 5. Write outputs
    # ======================================================================
    stage("writing parquet")
    tmp_s, tmp_v = OUT_SUMMARY.with_suffix(".tmp.parquet"), OUT_VELOCITY.with_suffix(".tmp.parquet")
    con.execute(f"COPY (SELECT * FROM rec_summary ORDER BY app_id) TO '{tmp_s}' (FORMAT PARQUET, COMPRESSION zstd)")
    con.execute(f"COPY (SELECT * FROM velocity ORDER BY app_id, month) TO '{tmp_v}' (FORMAT PARQUET, COMPRESSION zstd)")
    os.replace(tmp_s, OUT_SUMMARY)
    os.replace(tmp_v, OUT_VELOCITY)

    h(2, "E. review_velocity")
    p(f"Rows: **{n_vel:,}** = {n_full:,} games x {WINDOW_MONTHS} months. Review rows inside the windows: "
      f"{n_win_rows:,}. Reviews dated before anchor_date among full-window games: {n_before_anchor:,} (asserted 0). "
      f"Reviews whose month index falls outside its [anchor + k months, anchor + k+1 months) boundaries: {n_bad_k:,} "
      "(asserted 0). Anchors on day 29 to 31 clamp to the end of shorter months.")

    # -- launch-decay curves ----------------------------------------------------------------
    con.execute("""
        CREATE TABLE vg AS
        SELECT v.app_id, v.month, v.reviews, g.is_self_published,
               sum(v.reviews) OVER (PARTITION BY v.app_id) AS wtot
        FROM velocity v JOIN gm g ON g.app_id = v.app_id
    """)
    pops = [("all games", "TRUE"), ("self-published", "is_self_published IS TRUE"),
            ("not self-published", "is_self_published IS FALSE")]
    scopes = [("all full-window games", "wtot >= 0", 1), (f"games with >= {MIN_REVIEWS} reviews in the window", f"wtot >= {MIN_REVIEWS}", MIN_REVIEWS)]

    def curve(scope_sql, expr, agg, norm_min=None):
        out = None
        for name, pf in pops:
            where = f"{scope_sql} AND {pf}" + (f" AND wtot >= {norm_min}" if norm_min else "")
            d = q(f"SELECT month, {agg}({expr}) AS \"{name}\" FROM vg WHERE {where} GROUP BY month ORDER BY month")
            out = d if out is None else out.merge(d, on="month", how="outer")
        return out

    h(2, "F. Launch-decay curve (reviews per month index, month 0 = first month after the anchor)")
    n_null_sp = scalar("SELECT count(DISTINCT app_id) FROM vg WHERE is_self_published IS NULL")
    p(f"Full-window games with null is_self_published (left out of the split, kept in 'all games'): {n_null_sp:,}. "
      "The dense table counts months without reviews as 0, so medians for small games are 0. The curves for all full-"
      f"window games are dominated by games with few reviews; the >= {MIN_REVIEWS} block restricts to games with at "
      f"least {MIN_REVIEWS} reviews inside their {WINDOW_MONTHS}-month window.")
    summary_rows = []
    for sname, ssql, nmin in scopes:
        h(3, sname)
        ng = {name: scalar(f"SELECT count(DISTINCT app_id) FROM vg WHERE {ssql} AND {pf}") for name, pf in pops}
        table(pd.DataFrame([ng]), "Games in population")
        table(curve(ssql, "reviews", "median"), "Median reviews per month index")
        table(curve(ssql, "reviews", "avg"), "Mean reviews per month index")
        table(curve(ssql, "CAST(reviews AS DOUBLE) / wtot", "median", norm_min=1),
              "Normalized curve: median per-game share of window reviews in each month index (games with >= "
              f"{max(nmin, 1)} review(s) in the window; the 12 medians need not sum to 1)")
        for name, pf in pops:
            r = con.execute(f"""
                SELECT count(DISTINCT app_id) FILTER (WHERE wtot >= 1),
                       sum(reviews) FILTER (WHERE month = 0), sum(reviews),
                       median(CAST(reviews AS DOUBLE) / wtot) FILTER (WHERE month = 0 AND wtot >= 1)
                FROM vg WHERE {ssql} AND {pf}
            """).fetchone()
            summary_rows.append({"scope": sname, "population": name, "games_with_1plus_review": r[0],
                                 "month0_reviews": r[1], "window_reviews": r[2],
                                 "pooled_share_in_month_0": (r[1] / r[2]) if r[2] else None,
                                 "median_per_game_share_in_month_0": r[3]})
    h(3, "Share of first-year reviews landing in month 0")
    table(pd.DataFrame(summary_rows), "Pooled share = sum of month 0 reviews / sum of all window reviews; per-game "
                                      "share = median over games with >= 1 review in the window")

    # ======================================================================
    # 6. Integrity checks
    # ======================================================================
    h(2, "G. Integrity checks")
    checks = {
        "review_velocity has exactly 12 rows per app_id":
            scalar(f"SELECT count(*) FROM (SELECT app_id FROM velocity GROUP BY app_id HAVING count(*) <> {WINDOW_MONTHS})") == 0,
        "review_velocity row count = full-window games x 12": n_vel == n_full * WINDOW_MONTHS,
        "review_velocity months are 0 to 11 only": scalar("SELECT count(*) FROM velocity WHERE month NOT BETWEEN 0 AND 11") == 0,
        "review_velocity app_ids are a subset of rec_summary (has_full_window)":
            scalar("SELECT count(*) FROM velocity WHERE app_id NOT IN (SELECT app_id FROM rec_summary WHERE has_full_window)") == 0,
        "sum of velocity reviews per game <= rec_summary rec_total_reviews":
            scalar("""SELECT count(*) FROM (SELECT v.app_id, sum(v.reviews) AS s FROM velocity v GROUP BY v.app_id) x
                      JOIN rec_summary r ON r.app_id = x.app_id WHERE x.s > r.rec_total_reviews""") == 0,
        "recommended <= reviews in review_velocity": scalar("SELECT count(*) FROM velocity WHERE recommended > reviews") == 0,
        "rec_recommended <= rec_total_reviews in rec_summary":
            scalar("SELECT count(*) FROM rec_summary WHERE rec_recommended > rec_total_reviews") == 0,
        "all app_ids in both tables exist in games.parquet":
            scalar("SELECT count(*) FROM rec_summary WHERE app_id NOT IN (SELECT app_id FROM gm)") == 0
            and scalar("SELECT count(*) FROM velocity WHERE app_id NOT IN (SELECT app_id FROM gm)") == 0,
        "app_id is unique in rec_summary": scalar("SELECT count(*) - count(DISTINCT app_id) FROM rec_summary") == 0,
        "rec_summary rows = distinct in-scope app_ids with a review": n_summary == kept_apps,
        "rec_summary rec_total_reviews sums to the in-scope review rows":
            scalar("SELECT sum(rec_total_reviews) FROM rec_summary") == kept_rows,
        "kept + dropped rows = CSV rows": kept_rows + dropped_rows == n_rows,
        "no review dated before anchor_date (full-window games)": n_before_anchor == 0,
        "games.parquet app_id unique": n_games_dup == 0,
    }
    ok = all(checks.values())
    table(pd.DataFrame([{"check": k, "result": "pass" if v else "FAIL"} for k, v in checks.items()]))
    tot_eq = scalar("""SELECT count(*) FROM (SELECT v.app_id, sum(v.reviews) AS s FROM velocity v GROUP BY v.app_id) x
                       JOIN rec_summary r ON r.app_id = x.app_id WHERE x.s = r.rec_total_reviews""")
    p(f"Games whose velocity reviews equal rec_total_reviews (all reviews fall in the first {WINDOW_MONTHS} months): "
      f"{tot_eq:,} of {n_full:,}.")

    # ======================================================================
    # 7. Runtime and memory
    # ======================================================================
    runtime = time.perf_counter() - T0
    peak_rss_gb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 / 1024  # Linux: KB
    duck_gb = scalar("SELECT coalesce(sum(memory_usage_bytes), 0) FROM duckdb_memory()") / 1024 ** 3
    h(2, "Runtime and memory")
    p(f"Total runtime: **{runtime:.1f} s** ({runtime / 60:.1f} min). Peak resident memory of the process "
      f"(ru_maxrss): {peak_rss_gb:.2f} GB. DuckDB memory in use at the end of the run: {duck_gb:.2f} GB (DuckDB does "
      f"not expose its peak). memory_limit = {MEMORY_LIMIT}.")
    REPORT.write_text("\n".join(md), encoding="utf-8")

    # ---- console summary ---------------------------------------------------------------------
    print()
    print("=" * 70)
    print("STEP 4 SUMMARY")
    print("=" * 70)
    print(f"CSV rows {n_rows:,}; dates {min_date} to {max_date}; app_ids {n_rec_apps_all:,}")
    print(f"In scope: {kept_rows:,} rows, {kept_apps:,} app_ids. Dropped: {dropped_rows:,} rows, {dropped_apps:,} app_ids "
          f"(never in FronkonGames {never_apps:,} app_ids / {never_rows:,} rows)")
    for r in dropped.itertuples(index=False):
        print(f"  {r.reason}: {r.n_apps:,} app_ids, {r.review_rows:,} rows")
    print(f"rec_summary rows {n_summary:,}; full window {n_full:,}; review_velocity rows {n_vel:,}")
    for r in q("SELECT anchor_source, count(*) n FROM rec_summary GROUP BY 1 ORDER BY 1").itertuples(index=False):
        print(f"  anchor_source {r.anchor_source}: {r.n:,}")
    print(f"Anchored on first_review within {EARLY_DATA_DAYS} days of data start: {n_early_anchor:,} "
          f"({n_early_anchor_full:,} with a full window); not excluded")
    print(f"Duplicate (app_id, user_id): {n_dup_extra:,} extra rows (not removed)")
    for r in summary_rows:
        if r["population"] == "all games":
            print(f"Month 0 share ({r['scope']}): pooled {r['pooled_share_in_month_0']:.3f}, "
                  f"median per game {r['median_per_game_share_in_month_0']:.3f}")
    print(f"Integrity checks passed: {ok}")
    for k, v in checks.items():
        if not v:
            print(f"  FAILED: {k}")
    print(f"Peak RSS {peak_rss_gb:.2f} GB; runtime {runtime:.1f} s")
    print(f"Report  : {REPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
