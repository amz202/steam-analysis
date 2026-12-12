#!/usr/bin/env python3
"""Step 2: build games, game_genre and game_tag (Parquet in output/).

Reads ../data (read-only), writes output/games.parquet, output/game_genre.parquet,
output/game_tag.parquet, reports/02_build_games.md and the rebuildable cache
interim/games_step2.parquet.

- games.json (1 GB, one JSON object keyed by app_id) is streamed with ijson.kvitems (constant
  memory) into a Parquet cache that, unlike the step 1 slim cache, keeps tag votes.
- Everything after that is DuckDB SQL over the cache; pandas only holds small report tables.
- recommendations.csv is not touched in this step.

Filters, in order: no name, no developer AND no publisher, release date outside 2005-2025,
duplicate (name, release date) groups. is_success is computed with a PROPOSED cutoff that is
marked "pending approval" in the report.

Run from the project root: python scripts/02_build_games.py
"""
import time
from collections import Counter
from datetime import date, datetime
from pathlib import Path

import duckdb
import ijson
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from steam_common import PLACEHOLDER_NAMES, blank_only_sql, clean_names_sql, placeholder_sql_list

T0 = time.perf_counter()

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT.parent / "data"
FG_JSON = DATA / "fronkongames" / "games.json"
CACHE = ROOT / "interim" / "games_step2.parquet"
OUT = ROOT / "output"
OUT_GAMES = OUT / "games.parquet"
OUT_GENRE = OUT / "game_genre.parquet"
OUT_TAG = OUT / "game_tag.parquet"
REPORT = ROOT / "reports" / "02_build_games.md"
DUCK_TMP = ROOT / "interim" / "duckdb_tmp"

BATCH = 20_000
DATE_MIN, DATE_MAX = "2005-01-01", "2025-12-31"
MIN_REVIEWS = 10
SUCCESS_PCT = 0.80
SUCCESS_SHARE = 0.10
BOXLEITER_LOW, BOXLEITER_HIGH = 30, 50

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
# 1. Stream games.json into the step 2 cache
# ---------------------------------------------------------------------------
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
    coerce_fail[f] += 1
    return None


def to_taglist(v, f):
    """Tags are a dict {tag: votes}, or an empty list when the game has none."""
    if v is None:
        return None
    if isinstance(v, dict):
        return [{"tag": str(k), "votes": to_int(x, "tags.votes")} for k, x in v.items()]
    if isinstance(v, list):
        return [{"tag": str(x), "votes": None} for x in v if x is not None]
    coerce_fail[f] += 1
    return None


SCHEMA = pa.schema([
    ("app_id", pa.string()),
    ("name", pa.string()),
    ("release_date", pa.string()),
    ("price", pa.float64()),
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
    ("tags", pa.list_(pa.struct([("tag", pa.string()), ("votes", pa.int64())]))),
    ("n_languages", pa.int64()),
])


def cache_row(app_id, r):
    langs = r.get("supported_languages")
    return {
        "app_id": app_id,
        "name": to_str(r.get("name"), "name"),
        "release_date": to_str(r.get("release_date"), "release_date"),
        "price": to_dbl(r.get("price"), "price"),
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
        "tags": to_taglist(r.get("tags"), "tags"),
        "n_languages": len(langs) if isinstance(langs, list) else None,
    }


def stream_games():
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    n = non_dict = 0
    writer = pq.ParquetWriter(CACHE, SCHEMA)
    buf = []
    with open(FG_JSON, "rb") as f:
        for app_id, rec in ijson.kvitems(f, "", use_float=True):
            n += 1
            if not isinstance(rec, dict):
                non_dict += 1
                continue
            buf.append(cache_row(app_id, rec))
            if len(buf) >= BATCH:
                writer.write_table(pa.Table.from_pylist(buf, schema=SCHEMA))
                buf = []
    if buf:
        writer.write_table(pa.Table.from_pylist(buf, schema=SCHEMA))
    writer.close()
    return n, non_dict


def main():
    for pth in (FG_JSON,):
        if not pth.exists():
            raise SystemExit(f"Missing input: {pth}")
    OUT.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    DUCK_TMP.mkdir(parents=True, exist_ok=True)

    stage(f"Streaming {FG_JSON.name} (ijson backend: {ijson.backend})")
    n_entries, n_non_dict = stream_games()
    stage(f"Streamed {n_entries:,} entries into {CACHE.relative_to(ROOT)}")

    con = duckdb.connect()
    con.execute("SET memory_limit='16GB'")
    con.execute(f"SET temp_directory='{DUCK_TMP}'")

    def q(sql):
        return con.execute(sql).df()

    def scalar(sql):
        return con.execute(sql).fetchone()[0]

    # -- raw table with parsed and cleaned helper columns --------------------------------
    con.execute(f"""
        CREATE TABLE raw AS
        SELECT *,
          CAST(app_id AS BIGINT) AS id,
          CAST(try_strptime(release_date, '%b %d, %Y') AS DATE) AS rd,
          TRY_CAST(regexp_extract(estimated_owners, '^\\s*(\\d+)\\s*-\\s*(\\d+)\\s*$', 1) AS BIGINT) AS own_lo,
          TRY_CAST(regexp_extract(estimated_owners, '^\\s*(\\d+)\\s*-\\s*(\\d+)\\s*$', 2) AS BIGINT) AS own_hi,
          {clean_names_sql('developers')} AS dev,
          {clean_names_sql('publishers')} AS pub,
          {blank_only_sql('developers')} AS dev_nb,
          {blank_only_sql('publishers')} AS pub_nb,
          COALESCE(list_filter(genres, lambda x: trim(x) <> ''), []::VARCHAR[]) AS gen,
          COALESCE(list_filter(tags, lambda t: trim(t.tag) <> ''), []::STRUCT(tag VARCHAR, votes BIGINT)[]) AS tg,
          positive + negative AS total
        FROM read_parquet('{CACHE}')
    """)
    n_raw = scalar("SELECT count(*) FROM raw")
    n_unparsed_date = scalar("SELECT count(*) FROM raw WHERE rd IS NULL")
    n_unparsed_owners = scalar("SELECT count(*) FROM raw WHERE own_lo IS NULL")

    run_dt = datetime.now().strftime("%Y-%m-%d %H:%M")
    h(1, "Step 2: games, game_genre and game_tag")
    p(f"Generated {run_dt}. Runtime is given at the end of the report.")
    p("Decisions applied: duplicate key is lower-cased, trimmed name plus release date; blank strings in "
      "developer, publisher, genre and tag lists count as missing; developer and publisher names that are a "
      f"placeholder ({', '.join(PLACEHOLDER_NAMES)}; compared lower-cased and trimmed) also count as missing and "
      "are removed from the lists before the drop rule and the games columns; median_playtime is in hours "
      "(minutes / 60) with 0 treated as missing; has_indie_tag is null for games without tags; "
      "language_count is 0 for an empty language list; owners_midpoint is the midpoint of the stated "
      "bracket bounds (\"0 - 0\" = 0); Boxleiter columns are 0 for zero-review games; "
      "pct_positive is a fraction (0 to 1).")

    # ======================================================================
    # A. Filters
    # ======================================================================
    h(2, "A. Filters")
    p(f"Entries read from games.json: {n_raw:,} (top-level entries: {n_entries:,}, "
      f"non-object entries skipped: {n_non_dict:,}). Release dates that did not parse as \"Mon D, YYYY\": "
      f"{n_unparsed_date:,}. Owner brackets that did not parse: {n_unparsed_owners:,}.")
    if coerce_fail:
        table(pd.DataFrame([{"field": k, "values that could not be coerced (set to NULL)": v}
                            for k, v in coerce_fail.items()]), "Coercion failures while building the cache")
    else:
        p("No coercion failures while building the cache.")

    funnel = []

    def log_step(label, before, after):
        funnel.append({"step": label, "rows_before": before, "rows_removed": before - after, "rows_after": after})
        stage(f"{label}: removed {before - after:,}, remaining {after:,}")

    # 1. No name
    con.execute("CREATE TABLE s1 AS SELECT * FROM raw WHERE name IS NOT NULL AND trim(name) <> ''")
    n1 = scalar("SELECT count(*) FROM s1")
    log_step("1. No name", n_raw, n1)

    # 2. No developer AND no publisher
    con.execute("CREATE TABLE s2 AS SELECT * FROM s1 WHERE len(dev) > 0 OR len(pub) > 0")
    n2 = scalar("SELECT count(*) FROM s2")
    log_step("2. No developer and no publisher", n1, n2)
    stub = q("""
        SELECT count(*) AS dropped,
               count(*) FILTER (WHERE len(gen) = 0) AS also_no_genres,
               count(*) FILTER (WHERE own_lo = 0 AND own_hi = 0) AS in_0_0_bracket,
               count(*) FILTER (WHERE len(gen) = 0 AND own_lo = 0 AND own_hi = 0) AS no_genres_and_0_0,
               count(*) FILTER (WHERE total > 0) AS with_reviews,
               count(*) FILTER (WHERE len(dev_nb) > 0 OR len(pub_nb) > 0) AS dropped_only_because_of_placeholders
        FROM s1 WHERE len(dev) = 0 AND len(pub) = 0
    """)

    # 3. Release date outside 2005-01-01 to 2025-12-31
    con.execute(f"CREATE TABLE s3 AS SELECT * FROM s2 WHERE rd BETWEEN DATE '{DATE_MIN}' AND DATE '{DATE_MAX}'")
    n3 = scalar("SELECT count(*) FROM s3")
    log_step(f"3. Release date outside {DATE_MIN} to {DATE_MAX}", n2, n3)
    outside = q(f"""
        SELECT count(*) FILTER (WHERE rd < DATE '{DATE_MIN}') AS before_2005,
               count(*) FILTER (WHERE rd > DATE '{DATE_MAX}' AND year(rd) = 2026) AS in_2026,
               count(*) FILTER (WHERE rd > DATE '{DATE_MAX}' AND year(rd) > 2026) AS after_2026,
               count(*) FILTER (WHERE rd IS NULL) AS no_parseable_date
        FROM s2
    """)

    # 4. Duplicate (name, release date) groups
    con.execute("""
        CREATE TABLE ranked AS
        SELECT *,
          row_number() OVER (PARTITION BY lower(trim(name)), rd ORDER BY total DESC NULLS LAST, id ASC) AS rn,
          count(*) OVER (PARTITION BY lower(trim(name)), rd) AS gn
        FROM s3
    """)
    con.execute("CREATE TABLE s4 AS SELECT * EXCLUDE (rn, gn) FROM ranked WHERE rn = 1")
    n4 = scalar("SELECT count(*) FROM s4")
    log_step("4. Duplicate name + release date (kept: most reviews, tie: lowest app_id)", n3, n4)

    funnel_df = pd.DataFrame(funnel)
    funnel_df.insert(0, "order", range(1, len(funnel_df) + 1))
    funnel_df = funnel_df.drop(columns="order")
    table(funnel_df, "Filter funnel (in the order applied)")
    p(f"Final games rows: {n4:,}. Total removed: {n_raw - n4:,}.")

    h(3, "A2. Step 2 detail: records with no developer and no publisher")
    table(stub.rename(columns={
        "dropped": "dropped_records",
        "also_no_genres": "also_lack_genres",
        "in_0_0_bracket": "in_0_0_bracket",
        "no_genres_and_0_0": "lack_genres_and_in_0_0",
        "with_reviews": "with_at_least_1_review",
        "dropped_only_because_of_placeholders": "dropped_only_because_of_placeholders"}),
        "Counted among rows that passed filter 1 (the last column counts rows that would have been kept had "
        "placeholder names not been treated as missing)")

    h(3, "A3. Step 3 detail: release date outside the scope")
    table(outside, "Counted among rows that passed filter 2")

    h(3, "A4. Step 4 detail: duplicate name + release date groups")
    dup_summary = q("""
        SELECT count(DISTINCT (lower(trim(name)), rd)) AS duplicate_groups,
               count(*) AS rows_in_groups,
               count(*) - count(DISTINCT (lower(trim(name)), rd)) AS rows_removed
        FROM ranked WHERE gn > 1
    """)
    table(dup_summary, "Duplicate groups (after filters 1 to 3)")
    ties = scalar("""
        SELECT count(*) FROM ranked a JOIN ranked b
          ON lower(trim(a.name)) = lower(trim(b.name)) AND a.rd = b.rd AND a.rn = 1 AND b.rn = 2
        WHERE a.total IS NOT DISTINCT FROM b.total
    """)
    p(f"Groups where the top two rows have the same review count (tie broken by lowest app_id): {ties:,}.")
    top = q("""
        SELECT any_value(name) AS name, rd AS release_date, any_value(gn) AS group_size,
               max(id) FILTER (WHERE rn = 1) AS kept_app_id,
               max(total) FILTER (WHERE rn = 1) AS kept_reviews,
               string_agg(CAST(id AS VARCHAR), ' ' ORDER BY rn) FILTER (WHERE rn > 1) AS dropped_app_ids
        FROM ranked WHERE gn > 1
        GROUP BY lower(trim(name)), rd
        ORDER BY group_size DESC, lower(trim(name)), rd
        LIMIT 10
    """)
    top["dropped_app_ids"] = top["dropped_app_ids"].map(
        lambda s: s if len(s.split()) <= 8 else " ".join(s.split()[:8]) + f" (+{len(s.split()) - 8} more)")
    table(top, "10 largest duplicate groups")

    h(3, "A5. Placeholder developer and publisher names")
    p(f"Names treated as missing (compared lower-cased and trimmed): {', '.join(PLACEHOLDER_NAMES)}. They are removed "
      "from the developer and publisher lists in the cache-derived tables before filter 2 and before the games "
      "columns are built.")
    ph_list = placeholder_sql_list()
    ph_by_value = q(f"""
        SELECT field, lower(trim(x)) AS placeholder, count(*) AS entries, count(DISTINCT id) AS games
        FROM (SELECT id, 'developer' AS field, unnest(developers) AS x FROM raw
              UNION ALL SELECT id, 'publisher', unnest(publishers) FROM raw)
        WHERE lower(trim(x)) IN ({ph_list})
        GROUP BY 1, 2 ORDER BY 1, games DESC, 2
    """)
    table(ph_by_value, "Placeholder entries by field and value, over all games in games.json")

    def ph_summary(tbl, label):
        return q(f"""
            SELECT '{label}' AS population,
              (SELECT count(*) FROM (SELECT unnest(developers) AS x FROM {tbl}
                                     UNION ALL SELECT unnest(publishers) FROM {tbl})
               WHERE lower(trim(x)) IN ({ph_list})) AS placeholder_entries,
              count(*) FILTER (WHERE len(dev_nb) > len(dev) OR len(pub_nb) > len(pub)) AS games_with_a_placeholder,
              count(*) FILTER (WHERE len(dev) = 0 AND len(dev_nb) > 0) AS developer_list_now_empty,
              count(*) FILTER (WHERE len(pub) = 0 AND len(pub_nb) > 0) AS publisher_list_now_empty
            FROM {tbl}""")

    ph_total = pd.concat([ph_summary("raw", "all games in games.json"),
                          ph_summary("s4", "final games table")], ignore_index=True)
    table(ph_total, "Placeholder entries in total, and the games affected "
                    "(developer_list_now_empty: the only listed developer name was a placeholder)")
    n_ph_entries_all = int(ph_total.loc[0, "placeholder_entries"])
    n_ph_entries_kept = int(ph_total.loc[1, "placeholder_entries"])

    # ======================================================================
    # B. is_success analysis (owners brackets)
    # ======================================================================
    con.execute(f"""
        CREATE TABLE kept AS
        SELECT id AS app_id, name, rd AS release_date, year(rd) AS release_year, price,
          CASE WHEN price IS NULL THEN NULL
               WHEN price = 0 THEN 'Free'
               WHEN price < 5 THEN '<$5'
               WHEN price < 10 THEN '$5-10'
               WHEN price < 20 THEN '$10-20'
               WHEN price < 40 THEN '$20-40'
               ELSE '$40+' END AS price_band,
          (own_lo + own_hi) / 2.0 AS owners_midpoint,
          positive, negative, total AS total_reviews,
          CASE WHEN total >= {MIN_REVIEWS} THEN CAST(positive AS DOUBLE) / total END AS pct_positive,
          total < {MIN_REVIEWS} AS is_invisible,
          CASE WHEN median_playtime_forever IS NULL OR median_playtime_forever = 0 THEN NULL
               ELSE median_playtime_forever / 60.0 END AS median_playtime,
          NULLIF(metacritic_score, 0) AS metacritic,
          CASE WHEN len(dev) = 0 THEN NULL ELSE array_to_string(dev, ' | ') END AS developer,
          len(dev) AS developer_count,
          CASE WHEN len(pub) = 0 THEN NULL ELSE array_to_string(pub, ' | ') END AS publisher,
          len(pub) AS publisher_count,
          windows, mac, linux,
          COALESCE(n_languages, 0) AS language_count,
          CASE WHEN len(tg) = 0 THEN NULL
               ELSE list_contains(list_transform(tg, lambda t: t.tag), 'Indie') END AS has_indie_tag,
          total * {BOXLEITER_LOW} AS owners_boxleiter_low,
          total * {BOXLEITER_HIGH} AS owners_boxleiter_high,
          own_lo, own_hi, dev, pub, gen, tg, median_playtime_forever, metacritic_score
        FROM s4
    """)

    br = q("""
        SELECT own_lo, own_hi, count(*) AS n_all,
               count(*) FILTER (WHERE total_reviews >= 10) AS n_b
        FROM kept WHERE own_lo IS NOT NULL
        GROUP BY own_lo, own_hi ORDER BY own_lo, own_hi
    """)
    br["bracket"] = br["own_lo"].astype(str) + " - " + br["own_hi"].astype(str)
    br["mid"] = (br["own_lo"] + br["own_hi"]) / 2.0
    for col, tag in (("n_all", "all"), ("n_b", "b")):
        tot = br[col].sum()
        cum = br[col].cumsum()
        br[f"cum_le_{tag}"] = cum / tot
        br[f"share_ge_{tag}"] = (tot - (cum - br[col])) / tot

    def p90_idx(tag):
        return int((br[f"cum_le_{tag}"] >= 0.90).idxmax())

    ia, ib = p90_idx("all"), p90_idx("b")
    ok_b = br[br["n_b"] > 0]
    prop_idx = int((ok_b["share_ge_b"] - SUCCESS_SHARE).abs().idxmin())  # ties: first (lowest) bracket
    cutoff_mid = float(br.loc[prop_idx, "mid"])

    def n_success(mid):
        return scalar(f"""SELECT count(*) FROM kept
                          WHERE owners_midpoint >= {mid} AND pct_positive >= {SUCCESS_PCT}""")

    cands = []
    for label, idx in (("A: all kept games, 90th percentile bracket", ia),
                       ("A: next bracket up", ia + 1),
                       ("B: games with >= 10 reviews, 90th percentile bracket", ib),
                       ("B: next bracket up", ib + 1),
                       ("PROPOSAL (B, at-or-above share closest to 10%)", prop_idx)):
        if idx >= len(br):
            continue
        mid = float(br.loc[idx, "mid"])
        cands.append({
            "candidate": label, "cutoff_bracket": br.loc[idx, "bracket"],
            "share_at_or_above_all": 100 * br.loc[idx, "share_ge_all"],
            "share_at_or_above_b": 100 * br.loc[idx, "share_ge_b"],
            "is_success_games": n_success(mid)})
    cand_df = pd.DataFrame(cands)

    con.execute(f"""
        CREATE TABLE games AS
        SELECT app_id, name, release_date, release_year, price, price_band, owners_midpoint,
          positive, negative, total_reviews, pct_positive, is_invisible, median_playtime, metacritic,
          developer, developer_count, publisher, publisher_count, windows, mac, linux, language_count,
          has_indie_tag,
          COALESCE(owners_midpoint >= {cutoff_mid} AND pct_positive >= {SUCCESS_PCT}, FALSE) AS is_success,
          owners_boxleiter_low, owners_boxleiter_high
        FROM kept ORDER BY app_id
    """)
    n_games = scalar("SELECT count(*) FROM games")
    n_success_prop = scalar("SELECT count(*) FROM games WHERE is_success")

    h(2, "B. is_success cutoff (PENDING USER APPROVAL)")
    p(f"Rule from CLAUDE.md: top 10% by owners_midpoint AND pct_positive >= {int(SUCCESS_PCT * 100)}%. Owners are "
      "brackets, so the 10% line lands on a bracket boundary. \"At or above\" below means every game whose "
      "bracket is the stated one or higher. Population A = all kept games, population B = kept games with at "
      f"least {MIN_REVIEWS} reviews. Games with fewer than {MIN_REVIEWS} reviews have no pct_positive and are "
      "never successes.")
    p(f"Population sizes: A = {int(br['n_all'].sum()):,}, B = {int(br['n_b'].sum()):,}.")
    show = br[["bracket", "n_all", "share_ge_all", "n_b", "share_ge_b"]].copy()
    show["share_ge_all"] = (100 * show["share_ge_all"]).round(3)
    show["share_ge_b"] = (100 * show["share_ge_b"]).round(3)
    show = show.rename(columns={"n_all": "games_A", "share_ge_all": "pct_at_or_above_A",
                                "n_b": "games_B", "share_ge_b": "pct_at_or_above_B"})
    table(show, "Owner brackets with the share of games at or above each bracket")
    table(cand_df.rename(columns={"share_at_or_above_all": "pct_at_or_above_A",
                                  "share_at_or_above_b": "pct_at_or_above_B"}),
          "Candidate cutoffs and the number of is_success games each would give (pct_positive >= 80% applied)")
    p(f"**Proposal, PENDING USER APPROVAL:** population B, cutoff bracket \"{br.loc[prop_idx, 'bracket']}\" "
      f"(midpoint {cutoff_mid:,.0f}) and above, because its share at or above ({100 * br.loc[prop_idx, 'share_ge_b']:.3f}% "
      f"of B) is closest to 10%. games.is_success is currently computed with this cutoff: {n_success_prop:,} games "
      f"({100 * n_success_prop / n_games:.3f}% of all kept games). To change it, say which population and "
      "cutoff bracket to use; only that one expression changes.")

    # ======================================================================
    # C. Column notes
    # ======================================================================
    h(2, "C. Column notes")
    pt = q("""
        SELECT count(*) FILTER (WHERE median_playtime_forever = 0) AS zero_minutes_now_null,
               count(*) FILTER (WHERE median_playtime_forever IS NULL) AS null_in_source,
               count(*) FILTER (WHERE median_playtime IS NOT NULL) AS with_playtime
        FROM kept
    """)
    table(pt, "median_playtime (hours = minutes / 60, 0 becomes null)")
    mc = q("""
        SELECT count(*) FILTER (WHERE metacritic_score = 0) AS zero_now_null,
               count(*) FILTER (WHERE metacritic IS NOT NULL) AS with_metacritic FROM kept
    """)
    table(mc, "metacritic (0 becomes null)")
    delim = q("""
        SELECT (SELECT count(*) FROM (SELECT unnest(dev) AS d FROM kept) WHERE position(' | ' IN d) > 0) AS developer_names_with_delimiter,
               (SELECT count(*) FROM (SELECT unnest(pub) AS d FROM kept) WHERE position(' | ' IN d) > 0) AS publisher_names_with_delimiter
    """)
    table(delim, "Developer or publisher names that themselves contain \" | \" (would make the joined string ambiguous)")
    cnts = q("""
        SELECT count(*) FILTER (WHERE developer_count > 1) AS games_with_several_developers,
               count(*) FILTER (WHERE publisher_count > 1) AS games_with_several_publishers,
               count(*) FILTER (WHERE developer_count = 0) AS no_developer,
               count(*) FILTER (WHERE publisher_count = 0) AS no_publisher
        FROM games
    """)
    table(cnts, "Developer and publisher counts")
    pb = q("""
        SELECT price_band, count(*) AS games FROM games GROUP BY 1
        ORDER BY CASE price_band WHEN 'Free' THEN 0 WHEN '<$5' THEN 1 WHEN '$5-10' THEN 2
                 WHEN '$10-20' THEN 3 WHEN '$20-40' THEN 4 ELSE 5 END
    """)
    table(pb, "price_band")
    inv = q("""
        SELECT count(*) FILTER (WHERE is_invisible) AS invisible_games,
               count(*) FILTER (WHERE total_reviews = 0) AS zero_review_games,
               count(*) FILTER (WHERE NOT is_invisible) AS with_pct_positive
        FROM games
    """)
    table(inv, "Review visibility")

    # ======================================================================
    # D. has_indie_tag vs Indie genre
    # ======================================================================
    h(2, "D. has_indie_tag against the Indie genre")
    p("has_indie_tag is null for games without tags (unknown), so agreement is measured only over tagged games.")
    ag = q("""
        SELECT has_indie_tag, list_contains(gen, 'Indie') AS indie_genre, count(*) AS games
        FROM kept WHERE has_indie_tag IS NOT NULL GROUP BY 1, 2 ORDER BY 1 DESC, 2 DESC
    """)
    table(ag, "Tagged games: Indie tag vs Indie genre")
    agr = q("""
        SELECT 'tagged games' AS population, count(*) AS games,
               count(*) FILTER (WHERE has_indie_tag = list_contains(gen, 'Indie')) AS agree,
               count(*) FILTER (WHERE has_indie_tag AND NOT list_contains(gen, 'Indie')) AS tag_only,
               count(*) FILTER (WHERE NOT has_indie_tag AND list_contains(gen, 'Indie')) AS genre_only,
               round(100.0 * count(*) FILTER (WHERE has_indie_tag = list_contains(gen, 'Indie')) / count(*), 3) AS agreement_pct
        FROM kept WHERE has_indie_tag IS NOT NULL
        UNION ALL
        SELECT 'tagged games with at least one genre', count(*),
               count(*) FILTER (WHERE has_indie_tag = list_contains(gen, 'Indie')),
               count(*) FILTER (WHERE has_indie_tag AND NOT list_contains(gen, 'Indie')),
               count(*) FILTER (WHERE NOT has_indie_tag AND list_contains(gen, 'Indie')),
               round(100.0 * count(*) FILTER (WHERE has_indie_tag = list_contains(gen, 'Indie')) / count(*), 3)
        FROM kept WHERE has_indie_tag IS NOT NULL AND len(gen) > 0
    """)
    table(agr, "Agreement")
    p(f"Games with no tags (has_indie_tag null): {scalar('SELECT count(*) FROM games WHERE has_indie_tag IS NULL'):,}.")

    # ======================================================================
    # E. Bridges
    # ======================================================================
    con.execute("""
        CREATE TABLE game_genre AS
        SELECT DISTINCT app_id, genre FROM (SELECT app_id, unnest(gen) AS genre FROM kept)
        ORDER BY app_id, genre
    """)
    con.execute("""
        CREATE TABLE game_tag AS
        SELECT app_id, u.tag AS tag, u.votes AS votes
        FROM (SELECT app_id, unnest(tg) AS u FROM kept)
        ORDER BY app_id, tag
    """)
    raw_genre_pairs = scalar("SELECT sum(len(gen)) FROM kept")
    n_genre = scalar("SELECT count(*) FROM game_genre")
    n_tag = scalar("SELECT count(*) FROM game_tag")

    h(2, "E. Bridge tables")
    gstat = q("""
        SELECT (SELECT count(*) FROM game_genre) AS rows,
               (SELECT count(DISTINCT genre) FROM game_genre) AS distinct_genres,
               (SELECT count(DISTINCT app_id) FROM game_genre) AS games_with_a_genre,
               (SELECT count(*) FROM games) - (SELECT count(DISTINCT app_id) FROM game_genre) AS games_without_genre
    """)
    gstat["duplicate_pairs_removed"] = raw_genre_pairs - n_genre
    table(gstat, "game_genre")
    top_genres = q("SELECT genre, count(*) AS games FROM game_genre GROUP BY 1 ORDER BY games DESC, genre")
    table(top_genres, "Games per genre")
    tstat = q("""
        SELECT (SELECT count(*) FROM game_tag) AS rows,
               (SELECT count(DISTINCT tag) FROM game_tag) AS distinct_tags,
               (SELECT count(DISTINCT app_id) FROM game_tag) AS games_with_a_tag,
               round(100.0 * (SELECT count(DISTINCT app_id) FROM game_tag) / (SELECT count(*) FROM games), 3) AS pct_of_kept_games_with_a_tag,
               round(1.0 * (SELECT count(*) FROM game_tag) / (SELECT count(DISTINCT app_id) FROM game_tag), 3) AS avg_tags_per_tagged_game,
               (SELECT count(*) FROM game_tag WHERE votes IS NULL) AS rows_with_null_votes
    """)
    table(tstat, "game_tag")
    top_tags = q("SELECT tag, count(*) AS games, sum(votes) AS total_votes FROM game_tag "
                 "GROUP BY 1 ORDER BY games DESC, tag LIMIT 30")
    table(top_tags, "Top 30 tags by game count")

    # ======================================================================
    # Write Parquet
    # ======================================================================
    for tbl, path in (("games", OUT_GAMES), ("game_genre", OUT_GENRE), ("game_tag", OUT_TAG)):
        con.execute(f"COPY {tbl} TO '{path}' (FORMAT PARQUET, COMPRESSION zstd)")
        stage(f"Wrote {path.relative_to(ROOT)}")

    # ======================================================================
    # F. Checks (all read back from the written files)
    # ======================================================================
    h(2, "F. Checks (read back from the written Parquet files)")
    con.execute(f"CREATE VIEW og AS SELECT * FROM read_parquet('{OUT_GAMES}')")
    con.execute(f"CREATE VIEW ogg AS SELECT * FROM read_parquet('{OUT_GENRE}')")
    con.execute(f"CREATE VIEW ogt AS SELECT * FROM read_parquet('{OUT_TAG}')")
    rc = q("""
        SELECT 'games' AS table_name, count(*) AS rows FROM og
        UNION ALL SELECT 'game_genre', count(*) FROM ogg
        UNION ALL SELECT 'game_tag', count(*) FROM ogt
    """)
    table(rc, "Row counts")
    integ = q("""
        SELECT (SELECT count(*) FROM og) - (SELECT count(DISTINCT app_id) FROM og) AS duplicate_game_app_ids,
               (SELECT count(*) FROM ogg WHERE app_id NOT IN (SELECT app_id FROM og)) AS genre_app_ids_missing_in_games,
               (SELECT count(*) FROM ogt WHERE app_id NOT IN (SELECT app_id FROM og)) AS tag_app_ids_missing_in_games,
               (SELECT count(*) FROM (SELECT app_id, genre FROM ogg GROUP BY ALL HAVING count(*) > 1)) AS duplicate_genre_pairs,
               (SELECT count(*) FROM (SELECT app_id, tag FROM ogt GROUP BY ALL HAVING count(*) > 1)) AS duplicate_tag_pairs
    """)
    table(integ, "Integrity (all should be 0)")
    ok = int(integ.iloc[0].sum()) == 0
    p("Bridge confirmation: every app_id in game_genre and game_tag exists in games."
      if ok else "**WARNING: integrity check failed, see the table above.**")

    cols = [r[0] for r in con.execute("DESCRIBE og").fetchall()]
    union = " UNION ALL ".join(
        f"SELECT '{c}' AS column_name, count(*) FILTER (WHERE \"{c}\" IS NULL) AS null_rows, "
        f"round(100.0 * count(*) FILTER (WHERE \"{c}\" IS NULL) / count(*), 3) AS null_pct FROM og" for c in cols)
    table(q(union), "Null rate per games column")

    yr = q("SELECT release_year, count(*) AS games FROM og GROUP BY 1 ORDER BY 1")
    table(yr, "Games per release_year")
    p(f"Release year range in games: {int(yr['release_year'].min())} to {int(yr['release_year'].max())}.")

    sample = con.execute("SELECT * FROM og ORDER BY hash(app_id) LIMIT 5").fetchall()
    md.append("\n**Sample of 5 games rows (chosen by hash of app_id)**\n")
    md.append("| field | " + " | ".join(f"row {i + 1}" for i in range(len(sample))) + " |")
    md.append("|---|" + "|".join("---" for _ in sample) + "|")

    def cell(v):
        if v is None or (isinstance(v, float) and v != v):
            return "n/a"
        if isinstance(v, (datetime, date)):
            return v.strftime("%Y-%m-%d")
        if isinstance(v, float):
            return str(round(v, 4))
        return str(v).replace("|", "\\|").replace("\n", " ")

    for i, c in enumerate(cols):
        md.append(f"| {c} | " + " | ".join(cell(r[i]) for r in sample) + " |")
    md.append("")

    runtime = time.perf_counter() - T0
    h(2, "Runtime")
    p(f"{runtime:.1f} s")
    REPORT.write_text("\n".join(md), encoding="utf-8")

    print()
    print("=" * 70)
    print("STEP 2 SUMMARY")
    print("=" * 70)
    for r in funnel:
        print(f"{r['step'][:62]:<62} -{r['rows_removed']:>8,}  -> {r['rows_after']:>8,}")
    print(f"placeholder developer/publisher entries: {n_ph_entries_all:,} in games.json, "
          f"{n_ph_entries_kept:,} in the final games table")
    print(f"games       : {n_games:,}")
    print(f"game_genre  : {n_genre:,}")
    print(f"game_tag    : {n_tag:,}")
    print(f"is_success (PROPOSED, pending approval): {n_success_prop:,} "
          f"(cutoff bracket {br.loc[prop_idx, 'bracket']}, population B)")
    print(f"Integrity checks passed: {ok}")
    print(f"Report      : {REPORT.relative_to(ROOT)}")
    print(f"Runtime     : {runtime:.1f} s")


if __name__ == "__main__":
    main()
