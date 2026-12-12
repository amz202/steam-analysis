#!/usr/bin/env python3
"""Step 3: developer / publisher matching (MEASURES options, picks no final rule).

Reads the developer and publisher LISTS from interim/games_step2.parquet (never the " | " joined
strings), restricted to the app_ids in output/games.parquet. Writes reports/03_dev_pub_match.md and
interim/self_published_candidates.parquet (app_id + one boolean column per level and variant).
output/games.parquet is not modified.

Levels (cumulative): L0 exact, L1 lowercase/trim/collapse whitespace, L2 + strip accents and
punctuation, L3 + legal suffixes, L4 + studio/studios, L5 + games/entertainment/interactive/
software/productions. Suffixes are stripped from the END of the name only, repeatedly. A name is
never reduced to nothing: if stripping would empty it, the previous level's form is kept.
Because every level is a function of the previous level's form, equal names at one level stay
equal at all later levels (match counts can only grow).

Variants for games with several names: (a) identical sets, (b) every publisher is also a developer,
(c) at least one name in common. Games with no developer or no publisher get NULL in every
candidate column (unknown, not false).

Fuzzy matching and containment are only SHOWN, never applied.

Run from the project root: python scripts/03_dev_pub_match.py
"""
import time
import unicodedata
from datetime import date, datetime
from pathlib import Path

import duckdb
import pandas as pd

from steam_common import clean_names_sql

T0 = time.perf_counter()

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "interim" / "games_step2.parquet"
GAMES = ROOT / "output" / "games.parquet"
CAND = ROOT / "interim" / "self_published_candidates.parquet"
REPORT = ROOT / "reports" / "03_dev_pub_match.md"
DUCK_TMP = ROOT / "interim" / "duckdb_tmp"

SEED = 42
LEVELS = range(6)
VARIANTS = ("a", "b", "c")
VARIANT_TEXT = {"a": "identical sets", "b": "every publisher is also a developer",
                "c": "at least one name in common"}
FUZZY_MIN = 85

S3 = {"inc", "ltd", "llc", "co", "corp", "gmbh", "sa", "sro", "pty", "plc", "limited", "corporation"}
S4 = S3 | {"studio", "studios"}
S5 = S4 | {"games", "entertainment", "interactive", "software", "productions"}
SUFFIX_SETS = {3: S3, 4: S4, 5: S5}

try:
    from rapidfuzz.fuzz import token_sort_ratio as _tsr

    FUZZ_LIB = "rapidfuzz.fuzz.token_sort_ratio"

    def sim(a, b):
        return float(_tsr(a, b))
except ImportError:
    from difflib import SequenceMatcher

    FUZZ_LIB = "difflib.SequenceMatcher on token-sorted strings (rapidfuzz not importable)"

    def sim(a, b):
        ta, tb = " ".join(sorted(a.split())), " ".join(sorted(b.split()))
        return 100.0 * SequenceMatcher(None, ta, tb).ratio()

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


# ---------------------------------------------------------------------------
# Normalization
# ---------------------------------------------------------------------------
def norm_l1(s):
    return " ".join(s.lower().split())


def norm_l2(s):
    """Remove accents (NFD, drop combining marks) and delete punctuation and symbols.

    Letters and digits of every script are kept. NFD (not NFKD) is used so that symbols such as
    the trade mark sign are not turned into letters.
    """
    out = []
    for ch in unicodedata.normalize("NFD", s):
        if unicodedata.combining(ch):
            continue
        if unicodedata.category(ch)[0] in "LN" or ch.isspace():
            out.append(ch)
    return " ".join("".join(out).split())


def strip_trailing(s, suffixes):
    toks = s.split()
    while toks and toks[-1] in suffixes:
        toks.pop()
    return " ".join(toks)


def all_levels(raw):
    """Return the six level keys plus flags for which fallbacks were used."""
    fb = {}
    k1 = norm_l1(raw)
    if not k1:
        k1, fb[1] = raw, True
    k2 = norm_l2(k1)
    if not k2:
        k2, fb[2] = k1, True
    keys = [raw, k1, k2]
    for lv in (3, 4, 5):
        prev = keys[-1]
        cur = strip_trailing(prev, SUFFIX_SETS[lv])
        if not cur:
            cur, fb[lv] = prev, True
        keys.append(cur)
    return keys, fb


def main():
    for pth in (CACHE, GAMES):
        if not pth.exists():
            raise SystemExit(f"Missing input: {pth} (run steps 1 and 2 first)")
    DUCK_TMP.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)

    con = duckdb.connect()
    con.execute("SET memory_limit='16GB'")
    con.execute(f"SET temp_directory='{DUCK_TMP}'")

    def q(sql):
        return con.execute(sql).df()

    def scalar(sql):
        return con.execute(sql).fetchall()[0][0]  # fetchall closes the result so register() can follow

    # -- source: lists from the cache, restricted to kept games ----------------------------
    con.execute(f"""
        CREATE TABLE src AS
        SELECT g.app_id AS id, g.name, g.release_year, g.has_indie_tag,
               g.developer_count, g.publisher_count,
               {clean_names_sql('c.developers')} AS dev,
               {clean_names_sql('c.publishers')} AS pub
        FROM read_parquet('{GAMES}') g
        JOIN read_parquet('{CACHE}') c ON CAST(c.app_id AS BIGINT) = g.app_id
    """)
    n_games = scalar("SELECT count(*) FROM read_parquet('{}')".format(GAMES))
    n_src = scalar("SELECT count(*) FROM src")
    if n_src != n_games:
        raise SystemExit(f"Cache rows for kept games ({n_src}) differ from games rows ({n_games}).")
    count_mismatch = scalar("SELECT count(*) FROM src WHERE len(dev) <> developer_count OR len(pub) <> publisher_count")
    n_no_dev = scalar("SELECT count(*) FROM src WHERE len(dev) = 0")
    n_no_pub = scalar("SELECT count(*) FROM src WHERE len(pub) = 0")
    n_null = scalar("SELECT count(*) FROM src WHERE len(dev) = 0 OR len(pub) = 0")
    n_eval = n_src - n_null
    stage(f"Loaded {n_src:,} kept games; {n_null:,} have no developer or no publisher (NULL candidates)")

    h(1, "Step 3: developer / publisher matching (measured, no rule chosen)")
    p(f"Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}. Nothing in this report is applied to "
      "output/games.parquet. Runtime is given at the end.")
    p("Names are read from the developer and publisher lists in interim/games_step2.parquet (blank strings "
      "dropped), restricted to the app_ids in output/games.parquet. Level definitions: L0 exact string; L1 lowercase, "
      "trim, collapse whitespace; L2 plus accent and punctuation removal (letters and digits of all scripts kept); "
      "L3 plus trailing legal suffixes (inc, ltd, llc, co, corp, gmbh, sa, sro, pty, plc, limited, corporation; "
      "\"s.a.\" and \"s.r.o.\" become sa and sro after L2); L4 plus studio and studios; L5 plus games, entertainment, "
      "interactive, software, productions. Suffixes are removed from the end of the name only, repeatedly. If removal "
      "would leave nothing, the previous level's form is kept. Variants for several names: (a) identical sets, "
      "(b) every publisher is also a developer, (c) at least one name in common; for games with one developer and "
      "one publisher all three coincide.")

    h(2, "0. Inputs and checks")
    table(pd.DataFrame([{
        "kept_games": n_src,
        "no_developer": n_no_dev,
        "no_publisher": n_no_pub,
        "null_candidates_total": n_null,
        "games_evaluated": n_eval,
        "list_length_differs_from_count_column": count_mismatch}]),
        "Games with no developer or no publisher get NULL in every candidate column")

    # -- name mapping ----------------------------------------------------------------------
    names = [r[0] for r in con.execute("""
        SELECT DISTINCT raw FROM (SELECT unnest(dev) AS raw FROM src UNION ALL SELECT unnest(pub) FROM src)
    """).fetchall()]
    recs, fb_counts = [], {lv: 0 for lv in range(1, 6)}
    for raw in names:
        keys, fb = all_levels(raw)
        for lv in fb:
            fb_counts[lv] += 1
        recs.append({"raw": raw, **{f"k{i}": keys[i] for i in LEVELS}})
    nm_df = pd.DataFrame(recs)
    con.register("nm_df", nm_df)
    con.execute("CREATE TABLE nm AS SELECT * FROM nm_df")
    stage(f"Normalized {len(names):,} distinct names")

    diag = pd.DataFrame([{
        "level": f"L{i}",
        "distinct_keys": nm_df[f"k{i}"].nunique(),
        "names_where_fallback_to_previous_form_was_used": (fb_counts.get(i, 0) if i >= 1 else 0)} for i in LEVELS])
    table(diag, f"Normalization diagnostics over {len(names):,} distinct names (developer and publisher together)")

    con.execute("CREATE TABLE dv AS SELECT DISTINCT id, raw FROM (SELECT id, unnest(dev) AS raw FROM src)")
    con.execute("CREATE TABLE pv AS SELECT DISTINCT id, raw FROM (SELECT id, unnest(pub) AS raw FROM src)")

    # -- match flags per level -------------------------------------------------------------
    for k in LEVELS:
        con.execute(f"""
            CREATE TABLE m{k} AS
            WITH dk AS (SELECT DISTINCT dv.id, m.k{k} AS k FROM dv JOIN nm m ON m.raw = dv.raw),
                 pk AS (SELECT DISTINCT pv.id, m.k{k} AS k FROM pv JOIN nm m ON m.raw = pv.raw),
                 nd AS (SELECT id, count(*) AS n FROM dk GROUP BY id),
                 np AS (SELECT id, count(*) AS n FROM pk GROUP BY id),
                 nc AS (SELECT dk.id, count(*) AS n FROM dk JOIN pk ON dk.id = pk.id AND dk.k = pk.k GROUP BY dk.id)
            SELECT s.id,
              CASE WHEN len(s.dev) = 0 OR len(s.pub) = 0 THEN NULL
                   ELSE COALESCE(nc.n, 0) = nd.n AND COALESCE(nc.n, 0) = np.n END AS sp_a,
              CASE WHEN len(s.dev) = 0 OR len(s.pub) = 0 THEN NULL
                   ELSE COALESCE(nc.n, 0) = np.n END AS sp_b,
              CASE WHEN len(s.dev) = 0 OR len(s.pub) = 0 THEN NULL
                   ELSE COALESCE(nc.n, 0) >= 1 END AS sp_c
            FROM src s
            LEFT JOIN nd ON nd.id = s.id LEFT JOIN np ON np.id = s.id LEFT JOIN nc ON nc.id = s.id
        """)
    stage("Computed match flags for L0 to L5")

    # name pairs that co-occur in the same game
    sel_d = ", ".join(f"a.k{i} AS d{i}" for i in LEVELS)
    sel_p = ", ".join(f"b.k{i} AS p{i}" for i in LEVELS)
    con.execute(f"""
        CREATE TABLE pairs AS
        SELECT dv.id, dv.raw AS draw, pv.raw AS praw, {sel_d}, {sel_p}
        FROM dv JOIN pv ON dv.id = pv.id
        JOIN nm a ON a.raw = dv.raw JOIN nm b ON b.raw = pv.raw
    """)

    # ======================================================================
    # 1. Levels
    # ======================================================================
    h(2, "1. Normalization levels (cumulative)")
    p(f"Games evaluated: {n_eval:,} (of {n_src:,}; {n_null:,} NULL). Gain = games matched at this level minus the "
      "previous level.")
    counts = {}
    for k in LEVELS:
        counts[k] = {v: scalar(f"SELECT count(*) FILTER (WHERE sp_{v}) FROM m{k}") for v in VARIANTS}
    rows = []
    for k in LEVELS:
        row = {"level": f"L{k}"}
        for v in VARIANTS:
            row[f"({v}) matched"] = counts[k][v]
            row[f"({v}) gain"] = None if k == 0 else counts[k][v] - counts[k - 1][v]
        rows.append(row)
    table(pd.DataFrame(rows), "Games matched per level and variant (a: " + "; b: ".join(
        [VARIANT_TEXT["a"], VARIANT_TEXT["b"]]) + "; c: " + VARIANT_TEXT["c"] + ")")
    share_rows = [{"level": f"L{k}", **{f"({v}) share_pct": round(100 * counts[k][v] / n_eval, 3)
                                          for v in VARIANTS}} for k in LEVELS]
    table(pd.DataFrame(share_rows), "Same, as a share of evaluated games (percent)")

    for k in range(2, 6):
        new = q(f"""
            SELECT draw AS developer_name, praw AS publisher_name, any_value(d{k}) AS normalized_name,
                   count(DISTINCT id) AS games
            FROM pairs WHERE d{k} = p{k} AND d{k - 1} <> p{k - 1}
            GROUP BY draw, praw
        """)
        h(3, f"1.{k - 1}. Pairs that newly match at L{k}")
        n_new_games = scalar(f"SELECT count(DISTINCT id) FROM pairs WHERE d{k} = p{k} AND d{k - 1} <> p{k - 1}")
        p(f"Distinct (developer, publisher) name pairs newly matching: {len(new):,}, in {n_new_games:,} games "
          f"(a game with several names may already match through another pair). "
          f"{min(15, len(new))} random pairs (seed {SEED}):")
        if len(new):
            table(new.sample(min(15, len(new)), random_state=SEED).sort_values("games", ascending=False))
    stage("Section 1 done")

    # ======================================================================
    # 2. Multi-valued games, L3
    # ======================================================================
    h(2, "2. Games with several developers or publishers (L3 names)")
    multi = q("""
        SELECT s.id AS app_id, s.name, m.sp_a, m.sp_b, m.sp_c,
               array_to_string(s.dev, ' ; ') AS developers, array_to_string(s.pub, ' ; ') AS publishers
        FROM src s JOIN m3 m ON m.id = s.id
        WHERE (s.developer_count > 1 OR s.publisher_count > 1) AND m.sp_a IS NOT NULL
    """)
    tiers = {
        "a": multi[multi["sp_a"]],
        "b": multi[multi["sp_b"] & ~multi["sp_a"]],
        "c": multi[multi["sp_c"] & ~multi["sp_b"]],
    }
    none_n = int((~multi["sp_c"]).sum())
    table(pd.DataFrame([
        {"variant": "(a) identical sets", "games": int(multi["sp_a"].sum())},
        {"variant": "(b) every publisher is also a developer", "games": int(multi["sp_b"].sum())},
        {"variant": "(c) at least one name in common", "games": int(multi["sp_c"].sum())},
        {"variant": "(b) but not (a)", "games": len(tiers["b"])},
        {"variant": "(c) but not (b)", "games": len(tiers["c"])},
        {"variant": "none of the variants", "games": none_n},
        {"variant": "all multi-valued games evaluated", "games": len(multi)}]),
        "Counts among games with developer_count > 1 or publisher_count > 1 (variants are nested: a within b within c)")
    for v, title in (("a", "(a) identical sets"),
                     ("b", "(b) every publisher is also a developer, but not identical (b not a)"),
                     ("c", "(c) at least one name in common, but not every publisher is a developer (c not b)")):
        t = tiers[v]
        h(3, f"2{v}. Examples: {title}")
        p(f"{len(t):,} games; {min(10, len(t))} random examples (seed {SEED}):")
        if len(t):
            table(t.sample(min(10, len(t)), random_state=SEED)[["app_id", "name", "developers", "publishers"]])

    # ======================================================================
    # 3 and 4. Near-misses and containment (distinct L5 pairs within the same game)
    # ======================================================================
    pp = q("""
        SELECT d5 AS dev_l5, p5 AS pub_l5, count(DISTINCT id) AS games,
               any_value(draw) AS developer_example, any_value(praw) AS publisher_example
        FROM pairs WHERE d5 <> p5 GROUP BY d5, p5
    """)
    stage(f"Scoring {len(pp):,} distinct unequal L5 pairs with {FUZZ_LIB}")
    pp["similarity"] = [sim(a, b) for a, b in zip(pp["dev_l5"], pp["pub_l5"])]

    def contained(a, b):
        pa_, pb_ = f" {a} ", f" {b} "
        if pa_ in pb_:
            return "developer inside publisher name"
        if pb_ in pa_:
            return "publisher inside developer name"
        return None

    pp["containment"] = [contained(a, b) for a, b in zip(pp["dev_l5"], pp["pub_l5"])]

    h(2, "3. Near-misses not matched at L5 (shown only, not applied)")
    p(f"Population: (developer, publisher) name pairs that appear together in the same game and are not equal at L5. "
      f"Similarity: {FUZZ_LIB} on the L5 names, threshold {FUZZY_MIN}. Distinct L5 pairs scored: {len(pp):,}.")
    near = pp[pp["similarity"] >= FUZZY_MIN].copy()
    con.register("near_df", near[["dev_l5", "pub_l5"]])
    n_near_games = scalar("SELECT count(DISTINCT p.id) FROM pairs p JOIN near_df n ON p.d5 = n.dev_l5 AND p.p5 = n.pub_l5")
    n_near_unmatched = scalar("""
        SELECT count(DISTINCT p.id) FROM pairs p JOIN near_df n ON p.d5 = n.dev_l5 AND p.p5 = n.pub_l5
        JOIN m5 ON m5.id = p.id WHERE m5.sp_c = FALSE""")
    table(pd.DataFrame([{
        "distinct_pairs_at_or_above_threshold": len(near),
        "games_with_such_a_pair": n_near_games,
        "of_which_not_matched_at_L5_variant_c": n_near_unmatched}]), "Near-miss counts")
    top = near.sort_values(["similarity", "games"], ascending=[False, False]).head(40)
    table(top[["developer_example", "publisher_example", "dev_l5", "pub_l5", "similarity", "games"]],
          "Top 40 near-miss pairs by similarity")

    h(2, "4. Subsidiary / containment pairs (shown only, NOT self-published under our rule)")
    p("Population as in section 3. A pair counts when one L5 name is a whole-word contiguous part of the other "
      "(\"ubisoft montreal\" contains \"ubisoft\"; \"art\" does not match \"smart\").")
    cont = pp[pp["containment"].notna()].copy()
    con.register("cont_df", cont[["dev_l5", "pub_l5"]])
    n_cont_games = scalar("SELECT count(DISTINCT p.id) FROM pairs p JOIN cont_df n ON p.d5 = n.dev_l5 AND p.p5 = n.pub_l5")
    table(pd.DataFrame([{
        "distinct_pairs": len(cont),
        "games_with_such_a_pair": n_cont_games,
        "pairs_also_in_section_3": int((cont["similarity"] >= FUZZY_MIN).sum())}]), "Containment counts")
    table(cont.sort_values(["games", "dev_l5"], ascending=[False, True]).head(20)[
        ["developer_example", "publisher_example", "containment", "games"]], "20 containment pairs with the most games")

    # ======================================================================
    # 5. Sanity: L3 + variant (b)
    # ======================================================================
    h(2, "5. Sanity check for L3 + variant (b)")
    p("This candidate (sp_L3_b) is used here only to check plausibility; no rule is chosen.")
    tot = q("""
        SELECT count(*) AS games, count(*) FILTER (WHERE sp_b IS NULL) AS null_games,
               count(*) FILTER (WHERE sp_b) AS self_published,
               round(100.0 * count(*) FILTER (WHERE sp_b) / count(*) FILTER (WHERE sp_b IS NOT NULL), 3) AS share_pct
        FROM m3
    """)
    table(tot, "Overall (share over evaluated games)")
    yr = q("""
        SELECT s.release_year, count(*) AS games_evaluated, count(*) FILTER (WHERE m.sp_b) AS self_published,
               round(100.0 * count(*) FILTER (WHERE m.sp_b) / count(*), 3) AS share_pct
        FROM src s JOIN m3 m ON m.id = s.id WHERE m.sp_b IS NOT NULL GROUP BY 1 ORDER BY 1
    """)
    table(yr, "By release_year")
    ind = q("""
        SELECT s.has_indie_tag, m.sp_b AS self_published, count(*) AS games
        FROM src s JOIN m3 m ON m.id = s.id
        WHERE s.has_indie_tag IS NOT NULL AND m.sp_b IS NOT NULL
        GROUP BY 1, 2 ORDER BY 1 DESC, 2 DESC
    """)
    table(ind, "Self-published vs Indie tag (tagged games only)")
    ag = q("""
        SELECT count(*) AS tagged_games_evaluated,
               count(*) FILTER (WHERE s.has_indie_tag = m.sp_b) AS agree,
               round(100.0 * count(*) FILTER (WHERE s.has_indie_tag = m.sp_b) / count(*), 3) AS agreement_pct,
               count(*) FILTER (WHERE s.has_indie_tag AND NOT m.sp_b) AS indie_tag_not_self_published,
               count(*) FILTER (WHERE NOT s.has_indie_tag AND m.sp_b) AS self_published_not_indie_tag
        FROM src s JOIN m3 m ON m.id = s.id WHERE s.has_indie_tag IS NOT NULL AND m.sp_b IS NOT NULL
    """)
    table(ag, "Agreement")
    p(f"Excluded from the 2x2: untagged games {scalar('SELECT count(*) FROM src WHERE has_indie_tag IS NULL'):,}; "
      f"games with NULL self-published flag {n_null:,} (some overlap).")
    tp = q("""
        WITH pk AS (SELECT DISTINCT pv.id, m.k3 AS k, pv.raw FROM pv JOIN nm m ON m.raw = pv.raw)
        SELECT mode(pk.raw) AS publisher, count(DISTINCT pk.id) AS games,
               count(DISTINCT pk.id) FILTER (WHERE m3.sp_b IS NOT NULL) AS games_evaluated,
               count(DISTINCT pk.id) FILTER (WHERE m3.sp_b) AS self_published,
               round(100.0 * count(DISTINCT pk.id) FILTER (WHERE m3.sp_b)
                     / NULLIF(count(DISTINCT pk.id) FILTER (WHERE m3.sp_b IS NOT NULL), 0), 3) AS self_published_pct
        FROM pk JOIN m3 ON m3.id = pk.id GROUP BY pk.k ORDER BY games DESC, pk.k LIMIT 20
    """)
    table(tp, "Top 20 publishers by game count (grouped on the L3 name, most common spelling shown; "
              "a game with several publishers counts under each)")

    # ======================================================================
    # Candidate file and checks
    # ======================================================================
    sel = ["s.id AS app_id"]
    joins = []
    for k in LEVELS:
        joins.append(f"JOIN m{k} ON m{k}.id = s.id")
        for v in VARIANTS:
            sel.append(f"m{k}.sp_{v} AS sp_L{k}_{v}")
    con.execute(f"CREATE TABLE cand AS SELECT {', '.join(sel)} FROM src s {' '.join(joins)} ORDER BY s.id")
    con.execute(f"COPY cand TO '{CAND}' (FORMAT PARQUET, COMPRESSION zstd)")
    stage(f"Wrote {CAND.relative_to(ROOT)}")

    h(2, "6. Checks (candidate file read back)")
    con.execute(f"CREATE VIEW oc AS SELECT * FROM read_parquet('{CAND}')")
    cols = [r[0] for r in con.execute("DESCRIBE oc").fetchall() if r[0] != "app_id"]
    n_c = scalar("SELECT count(*) FROM oc")
    dup = n_c - scalar("SELECT count(DISTINCT app_id) FROM oc")
    null_counts = {c: scalar(f'SELECT count(*) FILTER (WHERE "{c}" IS NULL) FROM oc') for c in cols}
    mono = 0
    for k in range(1, 6):
        for v in VARIANTS:
            mono += scalar(f"SELECT count(*) FROM oc WHERE sp_L{k - 1}_{v} AND NOT sp_L{k}_{v}")
    ok = (n_c == n_games and dup == 0 and mono == 0 and all(x == n_null for x in null_counts.values()))
    table(pd.DataFrame([{
        "candidate_rows": n_c, "games_rows": n_games, "duplicate_app_ids": dup,
        "candidate_columns": len(cols),
        "columns_whose_null_count_differs_from_expected": sum(1 for x in null_counts.values() if x != n_null),
        "games_true_at_a_level_but_false_at_the_next": mono}]),
        f"Integrity (expected null count per column: {n_null})")
    p("All checks passed." if ok else "**WARNING: a check failed, see the table above.**")

    runtime = time.perf_counter() - T0
    h(2, "Runtime")
    p(f"{runtime:.1f} s")
    REPORT.write_text("\n".join(md), encoding="utf-8")

    print()
    print("=" * 74)
    print("STEP 3 SUMMARY")
    print("=" * 74)
    print(f"kept games {n_src:,}; NULL candidates {n_null:,} (no developer {n_no_dev:,}, no publisher {n_no_pub:,}); "
          f"evaluated {n_eval:,}")
    print(f"{'level':<6}" + "".join(f"{'(' + v + ') matched':>16}{'gain':>9}" for v in VARIANTS))
    for k in LEVELS:
        line = f"L{k:<5}"
        for v in VARIANTS:
            gain = "" if k == 0 else f"{counts[k][v] - counts[k - 1][v]:+,}"
            line += f"{counts[k][v]:>16,}{gain:>9}"
        print(line)
    print(f"near-miss pairs (>= {FUZZY_MIN}, not applied): {len(near):,} pairs, {n_near_games:,} games")
    print(f"containment pairs (not applied): {len(cont):,} pairs, {n_cont_games:,} games")
    print(f"fuzzy library: {FUZZ_LIB}")
    print(f"Integrity checks passed: {ok}")
    print(f"Report    : {REPORT.relative_to(ROOT)}")
    print(f"Candidates: {CAND.relative_to(ROOT)}")
    print(f"Runtime   : {runtime:.1f} s")


if __name__ == "__main__":
    main()
