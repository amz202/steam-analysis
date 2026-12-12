#!/usr/bin/env python3
"""Step 3b: apply the decided rules and finalize output/games.parquet.

- is_self_published: L5 normalization plus L6 (spaces ignored), variant (b) "every publisher is
  also a developer", plus the own-label exception for containment pairs (coverage >= 75%).
  NULL when the game has no developer or no publisher.
- is_success: owners bracket lower bound >= SUCCESS_MIN_OWNERS and pct_positive >= 0.80
  (false when pct_positive is null). Recomputed and checked against the old column.

Reads output/games.parquet (through interim/games_before_3b.parquet, see below) and the
developer/publisher lists and estimated_owners in interim/games_step2.parquet. Normalization code
is imported from scripts/03_dev_pub_match.py. Rewrites output/games.parquet and writes
reports/03b_finalize_games.md.

Re-running is safe: interim/games_before_3b.parquet is the untouched step 2 version of games. It is
(re)created from output/games.parquet only when it does not exist or output/games.parquet has no
is_self_published column yet. If step 2 is re-run, delete interim/games_before_3b.parquet.

Run from the project root: python scripts/03b_finalize_games.py
"""
import importlib.util
import os
import shutil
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
SUCCESS_MIN_OWNERS = 200000      # owners bracket lower bound
SUCCESS_MIN_PCT = 0.80           # pct_positive, as a fraction
MIN_REVIEWS = 10                 # games below this have no pct_positive
OWN_LABEL_MIN_COVERAGE = 0.75    # share of the publisher's games that also list the developer
TOP_PUBLISHERS = 50
SEED = 42

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "interim" / "games_step2.parquet"
OUT_GAMES = ROOT / "output" / "games.parquet"
BEFORE = ROOT / "interim" / "games_before_3b.parquet"
TMP_OUT = ROOT / "interim" / "games_after_3b.tmp.parquet"
REPORT = ROOT / "reports" / "03b_finalize_games.md"
DUCK_TMP = ROOT / "interim" / "duckdb_tmp"
TOP50_OUT = ROOT / "interim" / "top50_excluded_games.parquet"
M03 = ROOT / "scripts" / "03_dev_pub_match.py"

# the step 3 module name starts with a digit, so it is loaded by path
_spec = importlib.util.spec_from_file_location("dev_pub_match_03", M03)
m03 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m03)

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


def contained(a, b):
    """Whole-word containment of one normalized name in the other (either direction)."""
    return f" {a} " in f" {b} " or f" {b} " in f" {a} "


def l6(k5):
    return k5.replace(" ", "") or k5


def main():
    for pth in (OUT_GAMES, CACHE, M03):
        if not pth.exists():
            raise SystemExit(f"Missing input: {pth}")
    DUCK_TMP.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)

    con = duckdb.connect()
    con.execute("SET memory_limit='16GB'")
    con.execute(f"SET temp_directory='{DUCK_TMP}'")

    def q(sql):
        return con.execute(sql).df()

    def scalar(sql):
        return con.execute(sql).fetchall()[0][0]

    # -- base copy ---------------------------------------------------------------------------
    cols_now = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM read_parquet('{OUT_GAMES}')").fetchall()]
    if not BEFORE.exists() or "is_self_published" not in cols_now:
        shutil.copy2(OUT_GAMES, BEFORE)
        base_note = f"Saved a copy of the step 2 games table to {BEFORE.relative_to(ROOT)}."
    else:
        base_note = (f"{BEFORE.relative_to(ROOT)} already exists and output/games.parquet is already finalized; "
                     "the existing copy is used as the base.")
    old_desc = con.execute(f"DESCRIBE SELECT * FROM read_parquet('{BEFORE}')").fetchall()
    old_cols = [r[0] for r in old_desc]
    old_types = {r[0]: r[1] for r in old_desc}
    if "is_self_published" in old_cols:
        raise SystemExit("The base copy already has is_self_published: delete interim/games_before_3b.parquet and "
                         "re-run step 2.")

    con.execute(f"""
        CREATE TABLE src AS
        SELECT g.*,
               {clean_names_sql('c.developers')} AS dev,
               {clean_names_sql('c.publishers')} AS pub,
               TRY_CAST(regexp_extract(c.estimated_owners, '^\\s*(\\d+)\\s*-', 1) AS BIGINT) AS own_lo
        FROM read_parquet('{BEFORE}') g
        JOIN read_parquet('{CACHE}') c ON CAST(c.app_id AS BIGINT) = g.app_id
    """)
    n_base = scalar(f"SELECT count(*) FROM read_parquet('{BEFORE}')")
    n_src = scalar("SELECT count(*) FROM src")
    if n_src != n_base:
        raise SystemExit(f"Cache rows for kept games ({n_src}) differ from games rows ({n_base}).")
    n_null_expected = scalar("SELECT count(*) FROM src WHERE len(dev) = 0 OR len(pub) = 0")
    n_no_dev = scalar("SELECT count(*) FROM src WHERE len(dev) = 0")
    n_no_pub = scalar("SELECT count(*) FROM src WHERE len(pub) = 0")
    n_bad_owner = scalar("SELECT count(*) FROM src WHERE own_lo IS NULL")
    if n_bad_owner:
        raise SystemExit(f"{n_bad_owner} games have an unparseable owners bracket.")
    stage(f"Loaded {n_src:,} games; {n_null_expected:,} without developer or publisher")

    h(1, "Step 3b: finalize games (is_self_published and is_success)")
    p(f"Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}. {base_note}")
    p("Rules applied (all decided by the user): "
      "is_self_published = L5 normalization plus L6 (spaces ignored; underscores and hyphens are already removed at L2), "
      "variant (b) every publisher is also a developer, plus the own-label exception for whole-word containment pairs "
      f"(true only if at least {int(OWN_LABEL_MIN_COVERAGE * 100)}% of the publisher's games also list that developer, "
      "compared at L6); NULL when the game has no developer or no publisher. "
      f"is_success = owners bracket lower bound >= SUCCESS_MIN_OWNERS ({SUCCESS_MIN_OWNERS}) and pct_positive >= "
      f"{SUCCESS_MIN_PCT:.2f}; false when pct_positive is null.")

    # -- name keys -------------------------------------------------------------------------
    names = [r[0] for r in con.execute("""
        SELECT DISTINCT raw FROM (SELECT unnest(dev) AS raw FROM src UNION ALL SELECT unnest(pub) FROM src)
    """).fetchall()]
    recs = []
    for raw in names:
        keys, _ = m03.all_levels(raw)
        recs.append({"raw": raw, "k5": keys[5], "k6": l6(keys[5])})
    nm_df = pd.DataFrame(recs)
    con.register("nm_df", nm_df)
    con.execute("CREATE TABLE nm AS SELECT * FROM nm_df")
    stage(f"Normalized {len(names):,} distinct names (L5 keys: {nm_df['k5'].nunique():,}, L6 keys: {nm_df['k6'].nunique():,})")

    con.execute("CREATE TABLE dv AS SELECT DISTINCT id, raw FROM (SELECT app_id AS id, unnest(dev) AS raw FROM src)")
    con.execute("CREATE TABLE pv AS SELECT DISTINCT id, raw FROM (SELECT app_id AS id, unnest(pub) AS raw FROM src)")
    con.execute("CREATE TABLE dk AS SELECT DISTINCT dv.id, m.k5, m.k6 FROM dv JOIN nm m ON m.raw = dv.raw")
    con.execute("CREATE TABLE pk AS SELECT DISTINCT pv.id, m.k5, m.k6 FROM pv JOIN nm m ON m.raw = pv.raw")
    con.execute("""
        CREATE TABLE pairs AS
        SELECT dv.id, dv.raw AS draw, pv.raw AS praw, a.k5 AS d5, a.k6 AS d6, b.k5 AS p5, b.k6 AS p6
        FROM dv JOIN pv ON dv.id = pv.id JOIN nm a ON a.raw = dv.raw JOIN nm b ON b.raw = pv.raw
    """)

    def base_rule(level):
        """Variant (b) at one level: every publisher key is also a developer key. NULL when a list is empty."""
        t = f"b_{level}"
        con.execute(f"""
            CREATE TABLE {t} AS
            WITH np AS (SELECT id, count(DISTINCT {level}) AS n FROM pk GROUP BY id),
                 ne AS (SELECT pk.id, count(DISTINCT pk.{level}) AS n
                        FROM pk JOIN dk ON dk.id = pk.id AND dk.{level} = pk.{level} GROUP BY pk.id)
            SELECT s.app_id AS id,
                   CASE WHEN len(s.dev) = 0 OR len(s.pub) = 0 THEN NULL
                        ELSE COALESCE(ne.n, 0) = np.n END AS sp
            FROM src s LEFT JOIN np ON np.id = s.app_id LEFT JOIN ne ON ne.id = s.app_id
        """)
        return t

    t5, t6 = base_rule("k5"), base_rule("k6")
    n_eval = n_src - n_null_expected
    c5 = scalar(f"SELECT count(*) FILTER (WHERE sp) FROM {t5}")
    c6 = scalar(f"SELECT count(*) FILTER (WHERE sp) FROM {t6}")
    stage(f"Variant (b): L5 {c5:,}, L6 {c6:,}")

    # ======================================================================
    # 1. is_self_published
    # ======================================================================
    h(2, "1. is_self_published")
    table(pd.DataFrame([{
        "kept_games": n_src, "no_developer": n_no_dev, "no_publisher": n_no_pub,
        "null_expected": n_null_expected, "games_evaluated": n_eval}]),
        "Games without a developer or without a publisher get NULL")

    h(3, "1a. Gain of L6 over L5 (variant b, before the own-label exception)")
    new = q("""
        SELECT any_value(draw) AS developer_name, any_value(praw) AS publisher_name, any_value(d6) AS l6_key,
               count(DISTINCT id) AS games
        FROM pairs WHERE d6 = p6 AND d5 <> p5 GROUP BY draw, praw
    """)
    n_new_games = scalar("SELECT count(DISTINCT id) FROM pairs WHERE d6 = p6 AND d5 <> p5")
    table(pd.DataFrame([{"matched_at_L5": c5, "matched_at_L6": c6, "gain": c6 - c5,
                         "new_name_pairs": len(new), "games_with_a_new_pair": n_new_games}]), "L5 against L6")
    p(f"{min(15, len(new))} random newly matching (developer, publisher) pairs (seed {SEED}):")
    if len(new):
        table(new.sample(min(15, len(new)), random_state=SEED).sort_values("games", ascending=False))

    # -- containment pairs and coverage -------------------------------------------------------
    h(3, "1b. Own-label exception: coverage of containment pairs")
    p("Population: (publisher, developer) name pairs that appear together in a game, are not equal at L6, and are "
      "whole-word containment at L5 (either direction; \"ubisoft montreal\" contains \"ubisoft\"). "
      "Coverage = games that list the publisher and also list the developer, divided by all games that list the "
      "publisher (both at L6 keys, over all 114,015 kept games).")
    cand = q("SELECT d5, p5, d6, p6 FROM pairs WHERE d6 <> p6 GROUP BY d5, p5, d6, p6")
    cand["is_cont"] = [contained(a, b) for a, b in zip(cand["d5"], cand["p5"])]
    ck = cand[cand["is_cont"]][["p6", "d6"]].drop_duplicates()
    con.register("ck_df", ck)
    con.execute("""
        CREATE TABLE cont AS
        SELECT c.p6, c.d6, b.n_both, np.n AS n_pub, b.praw, b.draw
        FROM ck_df c
        JOIN (SELECT p6, d6, count(DISTINCT id) AS n_both, mode(praw) AS praw, mode(draw) AS draw
              FROM pairs GROUP BY p6, d6) b ON b.p6 = c.p6 AND b.d6 = c.d6
        JOIN (SELECT k6 AS p6, count(DISTINCT id) AS n FROM pk GROUP BY k6) np ON np.p6 = c.p6
    """)
    n_cont = scalar("SELECT count(*) FROM cont")
    n_pass = scalar(f"SELECT count(*) FROM cont WHERE n_both * 100 >= n_pub * {int(OWN_LABEL_MIN_COVERAGE * 100)}")
    p(f"Containment pairs found: {n_cont:,}. Passing the {int(OWN_LABEL_MIN_COVERAGE * 100)}% test: {n_pass:,}; "
      f"failing: {n_cont - n_pass:,}.")
    hist = q("""
        SELECT CASE WHEN n_both = n_pub THEN 10 ELSE least(CAST(floor(10.0 * n_both / n_pub) AS INTEGER), 9) END AS b,
               count(*) AS pairs, sum(n_both) AS pair_games
        FROM cont GROUP BY 1
    """).set_index("b")
    rows = []
    for b in range(10):
        lo, hi = 10 * b, 10 * (b + 1)
        rows.append({"coverage_bin": f"{lo}% to <{hi}%",
                     "pairs": int(hist["pairs"].get(b, 0)), "games_in_pairs": int(hist["pair_games"].get(b, 0))})
    rows.append({"coverage_bin": "exactly 100%",
                 "pairs": int(hist["pairs"].get(10, 0)), "games_in_pairs": int(hist["pair_games"].get(10, 0))})
    table(pd.DataFrame(rows), "Histogram of coverage over all containment pairs (10% bins; games_in_pairs counts a "
                              "game once per pair it contributes to)")
    mid = q("""
        SELECT praw AS publisher_example, draw AS developer_example, n_pub AS publisher_games,
               n_both AS games_with_developer, round(100.0 * n_both / n_pub, 3) AS coverage_pct,
               n_both * 100 >= n_pub * 75 AS passes_75
        FROM cont WHERE n_both * 100 >= n_pub * 50 AND n_both * 10 <= n_pub * 9
        ORDER BY n_both * 1.0 / n_pub DESC, n_pub DESC, p6, d6
    """)
    mid = mid.rename(columns={"passes_75": f"passes_{int(OWN_LABEL_MIN_COVERAGE * 100)}"})
    p(f"Every pair with coverage from 50% to 90% inclusive: {len(mid):,} pairs.")
    table(mid)

    con.execute(f"""
        CREATE TABLE own_pass AS
        SELECT p6, d6, n_pub, n_both FROM cont
        WHERE n_both * 100 >= n_pub * {int(OWN_LABEL_MIN_COVERAGE * 100)}
    """)

    # -- final rule --------------------------------------------------------------------------
    con.execute("""
        CREATE TABLE eq6 AS
        SELECT DISTINCT pk.id, pk.k6 FROM pk JOIN dk ON dk.id = pk.id AND dk.k6 = pk.k6
    """)
    con.execute("""
        CREATE TABLE own6 AS
        SELECT DISTINCT pk.id, pk.k6 FROM pk JOIN dk ON dk.id = pk.id
        JOIN own_pass o ON o.p6 = pk.k6 AND o.d6 = dk.k6
    """)
    con.execute("""
        CREATE TABLE spfinal AS
        WITH np AS (SELECT id, count(DISTINCT k6) AS n FROM pk GROUP BY id),
             cv AS (SELECT id, count(*) AS n FROM (SELECT id, k6 FROM eq6 UNION SELECT id, k6 FROM own6) GROUP BY id)
        SELECT s.app_id AS id,
               CASE WHEN len(s.dev) = 0 OR len(s.pub) = 0 THEN NULL
                    ELSE COALESCE(cv.n, 0) = np.n END AS sp
        FROM src s LEFT JOIN np ON np.id = s.app_id LEFT JOIN cv ON cv.id = s.app_id
    """)
    c_final = scalar("SELECT count(*) FILTER (WHERE sp) FROM spfinal")
    n_false = scalar("SELECT count(*) FILTER (WHERE NOT sp) FROM spfinal")
    n_null = scalar("SELECT count(*) FILTER (WHERE sp IS NULL) FROM spfinal")
    lost = scalar(f"SELECT count(*) FROM {t6} a JOIN spfinal b USING (id) WHERE a.sp AND NOT b.sp")

    h(3, "1c. Counts")
    table(pd.DataFrame([
        {"stage": "L5, variant b", "true": c5},
        {"stage": "L6, variant b", "true": c6},
        {"stage": "L6, variant b + own-label exception (final)", "true": c_final}]),
        "Games true at each stage")
    table(pd.DataFrame([{
        "true": c_final, "false": n_false, "null": n_null,
        "true_share_of_evaluated_pct": round(100.0 * c_final / n_eval, 3),
        "games_true_at_L6_but_false_in_final": lost}]), "Final is_self_published")

    h(3, "1d. Games added by the own-label exception")
    added_n = scalar(f"SELECT count(*) FROM {t6} a JOIN spfinal b USING (id) WHERE b.sp AND NOT a.sp")
    p(f"Games added by the exception: {added_n:,}.")
    top_added = q(f"""
        SELECT mode(pr.praw) AS publisher_example, mode(pr.draw) AS developer_example,
               any_value(o.n_pub) AS publisher_games, any_value(o.n_both) AS games_with_developer,
               round(100.0 * any_value(o.n_both) / any_value(o.n_pub), 3) AS coverage_pct,
               count(DISTINCT pr.id) AS games_added
        FROM pairs pr
        JOIN own_pass o ON o.p6 = pr.p6 AND o.d6 = pr.d6
        JOIN (SELECT a.id FROM {t6} a JOIN spfinal b USING (id) WHERE b.sp AND NOT a.sp) ad ON ad.id = pr.id
        WHERE NOT EXISTS (SELECT 1 FROM eq6 e WHERE e.id = pr.id AND e.k6 = pr.p6)
        GROUP BY pr.p6, pr.d6 ORDER BY games_added DESC, publisher_example LIMIT 20
    """)
    table(top_added, "Top 20 publisher / developer pairs by games added")
    single = q("""
        SELECT count(*) AS passing_pairs_with_a_one_game_publisher,
               (SELECT count(*) FROM own_pass) AS passing_pairs_total
        FROM own_pass WHERE n_pub = 1
    """)
    table(single, "Passing pairs whose publisher has only one game (these pass trivially: 1 of 1)")

    h(3, "1e. Subsidiary pairs stay false")
    fail = q(f"""
        SELECT praw AS publisher_example, draw AS developer_example, n_pub AS publisher_games,
               n_both AS games_with_developer, round(100.0 * n_both / n_pub, 3) AS coverage_pct
        FROM cont WHERE n_both * 100 < n_pub * {int(OWN_LABEL_MIN_COVERAGE * 100)}
        ORDER BY n_pub DESC, n_both DESC, p6, d6 LIMIT 10
    """)
    table(fail, "10 failing containment pairs with the most publisher games (these do not count as self-published)")
    ub = q(f"""
        SELECT praw AS publisher_example, draw AS developer_example, n_pub AS publisher_games,
               n_both AS games_with_developer, round(100.0 * n_both / n_pub, 3) AS coverage_pct,
               n_both * 100 >= n_pub * {int(OWN_LABEL_MIN_COVERAGE * 100)} AS passes_exception
        FROM cont WHERE p6 = 'ubisoft' ORDER BY n_both DESC, d6
    """)
    table(ub, "All containment pairs whose publisher is Ubisoft")
    ub_pass = int(ub["passes_exception"].sum()) if len(ub) else 0
    p("Ubisoft check: " + ("all containment pairs with Ubisoft as publisher fail the exception."
                           if ub_pass == 0 else f"**WARNING: {ub_pass} Ubisoft pair(s) pass the exception.**"))

    # ======================================================================
    # 2. is_success and write
    # ======================================================================
    sel = []
    for c in old_cols:
        if c == "has_indie_tag":
            sel.append("f.sp AS is_self_published")
        if c == "is_success":
            sel.append(f"COALESCE(s.own_lo >= {SUCCESS_MIN_OWNERS} AND s.pct_positive >= {SUCCESS_MIN_PCT}, FALSE) "
                       f"AS is_success")
        else:
            sel.append(f's."{c}"')
    con.execute(f"""
        CREATE TABLE fin AS
        SELECT {', '.join(sel)} FROM src s JOIN spfinal f ON f.id = s.app_id ORDER BY s.app_id
    """)
    con.execute(f"COPY fin TO '{TMP_OUT}' (FORMAT PARQUET, COMPRESSION zstd)")
    os.replace(TMP_OUT, OUT_GAMES)
    stage(f"Wrote {OUT_GAMES.relative_to(ROOT)}")
    con.execute(f"CREATE VIEW og AS SELECT * FROM read_parquet('{OUT_GAMES}')")
    con.execute(f"CREATE VIEW ob AS SELECT * FROM read_parquet('{BEFORE}')")

    h(2, "2. is_success")
    n_succ = scalar("SELECT count(*) FILTER (WHERE is_success) FROM og")
    n_vis = scalar(f"SELECT count(*) FROM og WHERE total_reviews >= {MIN_REVIEWS}")
    old_succ = scalar("SELECT count(*) FILTER (WHERE is_success) FROM ob")
    diff_succ = scalar("SELECT count(*) FROM og JOIN ob USING (app_id) WHERE og.is_success IS DISTINCT FROM ob.is_success")
    table(pd.DataFrame([{
        "SUCCESS_MIN_OWNERS": SUCCESS_MIN_OWNERS, "min_pct_positive": SUCCESS_MIN_PCT,
        "is_success_true": n_succ,
        "games_with_10plus_reviews": n_vis,
        "share_of_10plus_reviews_pct": round(100.0 * n_succ / n_vis, 3),
        "share_of_all_games_pct": round(100.0 * n_succ / n_src, 3),
        "old_column_true": old_succ,
        "rows_differing_from_old_column": diff_succ}]), "Success count")
    p("The recomputed is_success equals the old column." if diff_succ == 0
      else "**WARNING: the recomputed is_success differs from the old column.**")

    # ======================================================================
    # 3. Sanity
    # ======================================================================
    h(2, "3. Sanity: self-published against the rest")
    p(f"Games with a NULL is_self_published ({n_null:,}) are left out of every comparison below. "
      f"The medians table shows three versions side by side: no exclusion, excluding the {TOP_PUBLISHERS} "
      "publishers with the largest total owners_midpoint (tests in-house AAA studios), and excluding the "
      f"{TOP_PUBLISHERS} publishers with the most distinct developers (tests publishing houses).")
    table(q("""
        SELECT count(*) FILTER (WHERE is_self_published) AS self_published,
               count(*) FILTER (WHERE NOT is_self_published) AS not_self_published,
               count(*) FILTER (WHERE is_self_published IS NULL) AS null_games,
               round(100.0 * count(*) FILTER (WHERE is_self_published)
                     / count(*) FILTER (WHERE is_self_published IS NOT NULL), 3) AS self_published_share_pct
        FROM og"""), "Overall")
    table(q("""
        SELECT release_year, count(*) AS games_evaluated, count(*) FILTER (WHERE is_self_published) AS self_published,
               round(100.0 * count(*) FILTER (WHERE is_self_published) / count(*), 3) AS share_pct
        FROM og WHERE is_self_published IS NOT NULL GROUP BY 1 ORDER BY 1"""), "By release_year")
    table(q("""
        SELECT has_indie_tag, is_self_published, count(*) AS games
        FROM og WHERE has_indie_tag IS NOT NULL AND is_self_published IS NOT NULL
        GROUP BY 1, 2 ORDER BY 1 DESC, 2 DESC"""), "Self-published vs Indie tag (tagged games only)")
    table(q("""
        SELECT count(*) AS tagged_games_evaluated,
               count(*) FILTER (WHERE has_indie_tag = is_self_published) AS agree,
               round(100.0 * count(*) FILTER (WHERE has_indie_tag = is_self_published) / count(*), 3) AS agreement_pct,
               count(*) FILTER (WHERE has_indie_tag AND NOT is_self_published) AS indie_tag_not_self_published,
               count(*) FILTER (WHERE NOT has_indie_tag AND is_self_published) AS self_published_not_indie_tag
        FROM og WHERE has_indie_tag IS NOT NULL AND is_self_published IS NOT NULL"""), "Agreement")

    con.execute("""
        CREATE TABLE pubstat AS
        SELECT pk.k6, sum(g.owners_midpoint) AS total_owners, count(*) AS games,
               count(*) FILTER (WHERE g.is_self_published) AS sp_games,
               count(*) FILTER (WHERE g.is_self_published IS NOT NULL) AS evaluated
        FROM pk JOIN og g ON g.app_id = pk.id GROUP BY pk.k6
    """)
    con.execute("""
        CREATE TABLE pubname AS
        SELECT m.k6, mode(pv.raw) AS publisher FROM pv JOIN nm m ON m.raw = pv.raw GROUP BY m.k6
    """)
    # distinct developers (L6 keys) across all games the publisher lists
    con.execute("""
        CREATE TABLE pubdev AS
        SELECT pk.k6, count(DISTINCT dk.k6) AS n_devs FROM pk JOIN dk ON dk.id = pk.id GROUP BY pk.k6
    """)
    rankings = {
        "owners": ("total owners_midpoint (summed over their games; a game with several publishers counts under "
                   "each, so sums can double count)", "s.total_owners DESC, s.k6", "total_owners DESC, k6"),
        "devs": ("number of distinct developers (L6 developer names across all games the publisher lists; ties "
                 "broken by total owners_midpoint)", "d.n_devs DESC, s.total_owners DESC, s.k6",
                 "n_devs DESC, total_owners DESC, k6"),
    }
    for key, (desc, order, _plain) in rankings.items():
        con.execute(f"""
            CREATE TABLE top50_{key} AS
            SELECT s.*, d.n_devs, n.publisher FROM pubstat s JOIN pubname n USING (k6) JOIN pubdev d USING (k6)
            ORDER BY {order} LIMIT {TOP_PUBLISHERS}
        """)
        con.execute(f"CREATE TABLE top50_{key}_games AS "
                    f"SELECT DISTINCT pk.id FROM pk JOIN top50_{key} t ON t.k6 = pk.k6")
    overlap = scalar("SELECT count(*) FROM top50_owners a JOIN top50_devs b USING (k6)")
    # exclusion sets for step 5 (recomputes the three indie-comparison versions from games.parquet)
    con.execute(f"""
        COPY (SELECT id AS app_id, 'owners' AS exclusion FROM top50_owners_games
              UNION ALL SELECT id AS app_id, 'devs' AS exclusion FROM top50_devs_games
              ORDER BY exclusion, app_id)
        TO '{TOP50_OUT}' (FORMAT PARQUET, COMPRESSION zstd)""")

    versions = [
        ("no exclusion", ""),
        ("excluding top 50 by owners (in-house AAA test)", "AND app_id NOT IN (SELECT id FROM top50_owners_games)"),
        ("excluding top 50 by distinct developers (publishing-house test)",
         "AND app_id NOT IN (SELECT id FROM top50_devs_games)"),
    ]

    def medians_all():
        parts = []
        for i, (label, where) in enumerate(versions):
            for j, (pop, cond) in enumerate((("all evaluated games", ""),
                                             (f"games with >= {MIN_REVIEWS} reviews",
                                              f"AND total_reviews >= {MIN_REVIEWS}"))):
                parts.append(f"""
                    SELECT {i} AS o1, {j} AS o2, '{label}' AS version, '{pop}' AS population,
                           is_self_published AS self_published, count(*) AS games,
                           median(owners_midpoint) AS median_owners_midpoint,
                           median(total_reviews) AS median_total_reviews,
                           median(pct_positive) AS median_pct_positive,
                           round(100.0 * count(*) FILTER (WHERE is_success) / count(*), 3) AS success_rate_pct
                    FROM og WHERE is_self_published IS NOT NULL {where} {cond}
                    GROUP BY is_self_published""")
        df = q(" UNION ALL ".join(parts) + " ORDER BY o1, o2, self_published DESC")
        return df.drop(columns=["o1", "o2"])

    med = medians_all()
    table(med, "Medians and success rate, self-published vs not, three versions side by side "
               "(median_pct_positive is over games that have a value)")

    excl_rows = []
    for key, label in (("owners", "top 50 by owners"), ("devs", "top 50 by distinct developers")):
        excl_rows.append(q(f"""
            SELECT '{label}' AS exclusion, count(*) AS games_excluded,
                   count(*) FILTER (WHERE g.is_self_published) AS self_published,
                   count(*) FILTER (WHERE NOT g.is_self_published) AS not_self_published,
                   count(*) FILTER (WHERE g.is_self_published IS NULL) AS null_games
            FROM top50_{key}_games t JOIN og g ON g.app_id = t.id""").iloc[0].to_dict())
    table(pd.DataFrame(excl_rows), "Games removed by each exclusion")
    p(f"Publishers in both top-50 lists: {overlap}.")

    for key, (desc, _order, plain) in rankings.items():
        top_list = q(f"""
            SELECT row_number() OVER (ORDER BY {plain}) AS rank, publisher,
                   n_devs AS distinct_developers, games, total_owners AS total_owners_midpoint,
                   round(100.0 * sp_games / NULLIF(evaluated, 0), 3) AS self_published_pct
            FROM top50_{key} ORDER BY rank""")
        h(3, f"Top {TOP_PUBLISHERS} publishers by {key}")
        p(f"Ranking by {desc}. Excluding a ranking removes every game that lists any of its publishers.")
        table(top_list)

    # ======================================================================
    # 4. Integrity
    # ======================================================================
    h(2, "4. Integrity (read back from the written file)")
    n_out = scalar("SELECT count(*) FROM og")
    n_uniq = scalar("SELECT count(DISTINCT app_id) FROM og")
    unchanged = [c for c in old_cols if c != "is_success"]
    col_sql = ", ".join(f'"{c}"' for c in unchanged)
    only_old = scalar(f"SELECT count(*) FROM (SELECT {col_sql} FROM ob EXCEPT SELECT {col_sql} FROM og)")
    only_new = scalar(f"SELECT count(*) FROM (SELECT {col_sql} FROM og EXCEPT SELECT {col_sql} FROM ob)")
    new_desc = {r[0]: r[1] for r in con.execute("DESCRIBE og").fetchall()}
    type_diff = [c for c in old_cols if new_desc.get(c) != old_types[c]]
    nulls_sp = scalar("SELECT count(*) FILTER (WHERE is_self_published IS NULL) FROM og")
    table(pd.DataFrame([{
        "rows_before": n_base, "rows_after": n_out, "duplicate_app_ids": n_out - n_uniq,
        "old_rows_missing_from_new": only_old, "new_rows_missing_from_old": only_new,
        "columns_with_changed_type": len(type_diff),
        "is_self_published_nulls": nulls_sp, "expected_nulls": n_null_expected,
        "is_success_rows_differing": diff_succ}]),
        f"Checks (all old columns compared except is_success: {len(unchanged)} columns)")
    ok = (n_out == n_base and n_out == n_uniq and only_old == 0 and only_new == 0 and not type_diff
          and nulls_sp == n_null_expected and diff_succ == 0)
    p("All integrity checks passed." if ok else "**WARNING: an integrity check failed, see the table above.**")
    table(pd.DataFrame([{"position": i + 1, "column": c, "type": t}
                        for i, (c, t) in enumerate(new_desc.items())]), "Final games schema")

    runtime = time.perf_counter() - T0
    h(2, "Runtime")
    p(f"{runtime:.1f} s")
    REPORT.write_text("\n".join(md), encoding="utf-8")

    print()
    print("=" * 70)
    print("STEP 3b SUMMARY")
    print("=" * 70)
    print(f"is_self_published: true {c_final:,}, false {n_false:,}, null {n_null:,} "
          f"({100.0 * c_final / n_eval:.2f}% of {n_eval:,} evaluated)")
    print(f"  variant b: L5 {c5:,}, L6 {c6:,} (+{c6 - c5:,}), + own-label exception {c_final:,} (+{added_n:,})")
    print(f"  containment pairs {n_cont:,}, passing {int(OWN_LABEL_MIN_COVERAGE * 100)}% test {n_pass:,}; "
          f"Ubisoft pairs passing: {ub_pass}")
    print(f"is_success: {n_succ:,} ({100.0 * n_succ / n_vis:.2f}% of {n_vis:,} games with >= {MIN_REVIEWS} reviews); "
          f"differs from old column in {diff_succ:,} rows")
    print(f"success rate, games with >= {MIN_REVIEWS} reviews (self-published vs not; median reviews):")
    for v, _ in versions:
        sub = med[(med["version"] == v) & med["population"].str.startswith("games with")]
        t, f = sub[sub["self_published"]].iloc[0], sub[~sub["self_published"]].iloc[0]
        print(f"  {v[:62]:<62} {t['success_rate_pct']:.2f}% vs {f['success_rate_pct']:.2f}%; "
              f"{t['median_total_reviews']:.0f} vs {f['median_total_reviews']:.0f}")
    print(f"Integrity checks passed: {ok}")
    print(f"Report  : {REPORT.relative_to(ROOT)}")
    print(f"Runtime : {runtime:.1f} s")


if __name__ == "__main__":
    main()
