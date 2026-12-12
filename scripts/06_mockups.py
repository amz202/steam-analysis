#!/usr/bin/env python3
"""Step 6b: one PNG mockup per Power BI page, 1280 x 720, drawn from powerbi/data with the real numbers.

Layout (rectangles, titles, subtitles, colours) comes from scripts/powerbi_layout.py, the same numbers as
powerbi/build_guide.md. One main colour (navy) for all marks, grey for the comparison series, teal for a single
highlighted bar or point. The mockups double as fallback figures for the written report.

Key Influencers cannot be reproduced outside Power BI (it fits a model); its mockup shows univariate success rates by
feature value and says so on the figure.

Inputs: powerbi/data/*.parquet (run scripts/06_powerbi_prep.py first). Output: powerbi/mockups/*.png
Run from the project root: python scripts/06_mockups.py
"""
import sys
import textwrap
import time
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import powerbi_layout as L  # noqa: E402

T0 = time.perf_counter()
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "powerbi" / "data"
OUTDIR = ROOT / "powerbi" / "mockups"
W, H = L.CANVAS
CARD_FILL = "#F5F7FA"
MIN_KI_GROUP = 200          # smallest group shown in the Key Influencers illustration
KI_BARS = 14
GINI_LITERAL = 0.976        # same literal as the Gini (static) measure
TOP1_FIRST_YEAR = 2014      # first release year with 1,000+ releases (1,516 in 2014; 458 in 2013)

plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": L.GRID, "axes.labelcolor": L.TEXT_MUTED,
                     "xtick.color": L.TEXT_MUTED, "ytick.color": L.TEXT_MUTED, "xtick.labelsize": 8,
                     "ytick.labelsize": 8, "axes.labelsize": 8.5})

for needed in ("games", "game_genre", "game_tag", "review_velocity", "pareto_curve"):
    if not (DATA / f"{needed}.parquet").exists():
        sys.exit(f"Missing {DATA / (needed + '.parquet')}. Run scripts/06_powerbi_prep.py first.")
con = duckdb.connect()
for t in ("games", "game_genre", "game_tag", "review_velocity", "pareto_curve"):
    con.execute(f"CREATE VIEW {t} AS SELECT * FROM read_parquet('{DATA / (t + '.parquet')}')")


def q(sql):
    return con.execute(sql).df()


def scalar(sql):
    return con.execute(sql).fetchone()[0]


def pct1(v):
    return f"{v * 100:.1f}%"


def thousands(v):
    return f"{int(round(v)):,}"


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
n_games = scalar("SELECT count(*) FROM games")
overview = {
    "games": thousands(n_games),
    "reviews": thousands(scalar("SELECT sum(total_reviews) FROM games")),
    "price": f"${scalar('SELECT median(price) FROM games'):,.2f}",
    "free": pct1(scalar("SELECT count(*) FILTER (WHERE price_band = 'Free') / count(*)::DOUBLE FROM games")),
    "invisible": pct1(scalar("SELECT count(*) FILTER (WHERE is_invisible) / count(*)::DOUBLE FROM games")),
    "success": thousands(scalar("SELECT count(*) FILTER (WHERE is_success) FROM games")),
}
by_year = q("""
    WITH r AS (SELECT release_year, total_reviews, pct_positive, is_invisible,
                      row_number() OVER (PARTITION BY release_year ORDER BY review_sort_key DESC) AS rk,
                      count(*) OVER (PARTITION BY release_year) AS n FROM games)
    SELECT release_year AS year, any_value(n) AS releases, median(pct_positive) AS median_pct_positive,
           count(*) FILTER (WHERE is_invisible)::DOUBLE / count(*) AS share_invisible,
           sum(total_reviews) FILTER (WHERE rk <= ceil(round(n * 0.01, 9)))::DOUBLE / sum(total_reviews) AS top1
    FROM r GROUP BY release_year ORDER BY release_year""")
releases_2015 = int(by_year.loc[by_year.year == 2015, "releases"].iloc[0])
releases_2025 = int(by_year.loc[by_year.year == 2025, "releases"].iloc[0])
genres = q("""
    SELECT gg.genre, count(*) AS games, median(g.total_reviews) FILTER (WHERE g.ki_population) AS median_reviews,
           median(g.pct_positive) AS median_pct_positive,
           count(*) FILTER (WHERE g.is_success)::DOUBLE / nullif(count(*) FILTER (WHERE g.ki_population), 0) AS success_rate
    FROM game_genre gg JOIN games g USING (app_id) GROUP BY 1 ORDER BY games DESC, genre LIMIT 15""")
tags = q("SELECT tag, count(DISTINCT app_id) AS games FROM game_tag GROUP BY 1 ORDER BY games DESC, tag LIMIT 20")


def group_stats(col, value):
    r = con.execute(f"""
        SELECT median(owners_midpoint) FILTER (WHERE ki_population), median(total_reviews) FILTER (WHERE ki_population),
               count(*) FILTER (WHERE is_success)::DOUBLE / nullif(count(*) FILTER (WHERE ki_population), 0)
        FROM games WHERE {col} IS {value}""").fetchone()
    return {"owners": thousands(r[0]), "reviews": thousands(r[1]), "success": pct1(r[2])}


GROUP_STATS = {("sp", "t"): group_stats("is_self_published", "TRUE"), ("sp", "f"): group_stats("is_self_published", "FALSE"),
               ("tag", "t"): group_stats("has_indie_tag", "TRUE"), ("tag", "f"): group_stats("has_indie_tag", "FALSE")}
velocity = q("""
    SELECT v.month, median(v.month_share) FILTER (WHERE g.is_self_published) AS self_published,
           median(v.month_share) FILTER (WHERE NOT g.is_self_published) AS not_self_published
    FROM review_velocity v JOIN games g USING (app_id) GROUP BY 1 ORDER BY 1""")
price_bands = q("""
    SELECT price_band, price_band_sort,
           count(*) FILTER (WHERE is_success)::DOUBLE / nullif(count(*) FILTER (WHERE ki_population), 0) AS success_rate
    FROM games GROUP BY 1, 2 ORDER BY 2""")
pareto = q("SELECT game_percentile, cum_review_share, game_permille FROM pareto_curve ORDER BY game_permille")
top_shares = con.execute("""
    WITH r AS (SELECT total_reviews, row_number() OVER (ORDER BY review_sort_key DESC) AS rk, count(*) OVER () AS n FROM games)
    SELECT sum(total_reviews) FILTER (WHERE rk <= ceil(round(n * 0.01, 9)))::DOUBLE / sum(total_reviews),
           sum(total_reviews) FILTER (WHERE rk <= ceil(round(n * 0.10, 9)))::DOUBLE / sum(total_reviews) FROM r""").fetchone()

era_rates = q("""
    SELECT release_era, release_era_sort,
           count(*) FILTER (WHERE is_success)::DOUBLE / nullif(count(*) FILTER (WHERE ki_population), 0) AS success_rate
    FROM games GROUP BY 1, 2 ORDER BY 2""")

# Key Influencers illustration (release_era is not an explain-by field, see the era table): success rate among games with 10+ reviews by feature value
ki_rows = []
for col in ("price_band", "platform_count", "language_band", "is_self_published", "has_indie_tag"):
    d = q(f"""SELECT CAST({col} AS VARCHAR) AS v, count(*) AS n, count(*) FILTER (WHERE is_success) AS s
              FROM games WHERE ki_population AND {col} IS NOT NULL GROUP BY 1""")
    ki_rows += [(f"{col} = {r.v}", r.s / r.n, r.n) for r in d.itertuples()]
for col in [c[0] for c in con.execute("DESCRIBE SELECT * FROM games").fetchall() if c[0].startswith("genre_")]:
    r = con.execute(f"SELECT count(*), count(*) FILTER (WHERE is_success) FROM games WHERE ki_population AND {col}").fetchone()
    ki_rows.append((f"{col} = true", r[1] / r[0], r[0]))
ki_rows = sorted([r for r in ki_rows if r[2] >= MIN_KI_GROUP], key=lambda r: -r[1])[:KI_BARS]


# ---------------------------------------------------------------------------
# Drawing helpers (pixel rectangles on a 1280 x 720 canvas)
# ---------------------------------------------------------------------------
def fx(x):
    return x / W


def fy(y):
    return 1 - y / H


def wrap(text, width_px, px_per_char):
    return textwrap.wrap(text, max(10, int(width_px / px_per_char))) or [""]


def put_text(fig, x, y, s, size=9, color=L.TEXT, weight="normal", ha="left", va="top"):
    fig.text(fx(x), fy(y), s, fontsize=size, color=color, fontweight=weight, ha=ha, va=va)


def header(fig, rect, title, sub):
    """Visual title and subtitle inside the rectangle; returns the y pixel where the plot area starts."""
    x, y, w, h = rect
    y_cur = y + 6
    for line in wrap(title, w - 16, 9.5):
        put_text(fig, x + 8, y_cur, line, size=11, weight="bold")
        y_cur += 17
    for line in wrap(sub, w - 16, 6.9) if sub else []:
        put_text(fig, x + 8, y_cur, line, size=8.5, color=L.TEXT_MUTED)
        y_cur += 13
    return y_cur + 8


def plot_axes(fig, rect, top, left=62, right=14, bottom=42):
    x, y, w, h = rect
    ax = fig.add_axes([fx(x + left), fy(y + h - bottom), (w - left - right) / W, (y + h - bottom - top) / H])
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0)
    return ax


def value_grid(ax, axis="y"):
    ax.grid(axis=axis, color=L.GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def pct_axis(ax, axis="y", decimals=0):
    f = FuncFormatter(lambda v, _: f"{v * 100:.{decimals}f}%")
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(f)


def card(fig, v, value, value_color=L.NAVY):
    x, y, w, h = v["rect"]
    fig.add_artist(Rectangle((fx(x), fy(y + h)), w / W, h / H, transform=fig.transFigure, facecolor=CARD_FILL,
                             edgecolor="none"))
    y_cur = y + 8
    for line in wrap(v["title"], w - 16, 8.7):
        put_text(fig, x + 8, y_cur, line, size=10, weight="bold")
        y_cur += 15
    size = min(22, (w - 16) / (len(value) * 0.62 * 100 / 72))   # shrink long values to fit the card
    put_text(fig, x + 8, y + h - 38, value, size=size, color=value_color, weight="bold", va="center")
    if v["sub"]:
        put_text(fig, x + 8, y + h - 8, v["sub"], size=8.5, color=L.TEXT_MUTED, va="bottom")


def slicer(fig):
    x, y, w, h = L.SLICER_RECT
    fig.add_artist(Rectangle((fx(x), fy(y + h)), w / W, h / H, transform=fig.transFigure, facecolor=CARD_FILL,
                             edgecolor="none"))
    put_text(fig, x + 8, y + 6, "Release year", size=9, weight="bold")
    ly = y + 38
    fig.add_artist(plt.Line2D([fx(x + 50), fx(x + w - 50)], [fy(ly), fy(ly)], color=L.GREY, linewidth=2,
                              transform=fig.transFigure))
    for hx in (x + 50, x + w - 50):
        fig.add_artist(plt.Line2D([fx(hx)], [fy(ly)], marker="o", markersize=7, color=L.NAVY, transform=fig.transFigure))
    put_text(fig, x + 8, ly, "2005", size=8.5, color=L.TEXT_MUTED, va="center")
    put_text(fig, x + w - 8, ly, "2025", size=8.5, color=L.TEXT_MUTED, va="center", ha="right")


def new_page(page):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="white")
    x, y, _, _ = L.TITLE_RECT
    put_text(fig, x, y + 4, page["title"], size=16, weight="bold", color=L.NAVY)
    tx, ty, tw, _ = L.TAKEAWAY_RECT
    for i, line in enumerate(wrap(page["takeaway"], tw, 6.9)):
        put_text(fig, tx, ty + i * 15, line, size=9, color=L.TEXT)
    if page["slicer"]:
        slicer(fig)
    return fig


# ---------------------------------------------------------------------------
# Visual renderers
# ---------------------------------------------------------------------------
def year_axis(ax):
    ax.set_xticks([2005, 2010, 2015, 2020, 2025])
    ax.set_xlabel("Release year")


def draw_line_releases(fig, v):
    top = header(fig, v["rect"], v["title"], v["sub"])
    ax = plot_axes(fig, v["rect"], top)
    ax.plot(by_year.year, by_year.releases, color=L.NAVY, linewidth=2)
    ax.set_ylabel("Games released")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda t, _: f"{int(t):,}"))
    year_axis(ax)
    value_grid(ax)


def draw_col_releases(fig, v):
    top = header(fig, v["rect"], v["title"], v["sub"])
    ax = plot_axes(fig, v["rect"], top)
    ax.bar(by_year.year, by_year.releases, color=L.NAVY, width=0.7)
    ax.set_ylabel("Games released")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda t, _: f"{int(t):,}"))
    year_axis(ax)
    value_grid(ax)


def draw_line_quality(fig, v):
    top = header(fig, v["rect"], v["title"], v["sub"])
    ax = plot_axes(fig, v["rect"], top)
    ax.plot(by_year.year, by_year.median_pct_positive, color=L.NAVY, linewidth=2, label="Median share positive")
    ax.plot(by_year.year, by_year.share_invisible, color=L.GREY, linewidth=2, label="Share invisible")
    ax.set_ylim(0, 1)
    pct_axis(ax)
    ax.set_ylabel("Share of games")
    year_axis(ax)
    value_grid(ax)
    ax.legend(frameon=False, loc="upper left", fontsize=8.5)


def draw_hbar(fig, v, labels, values, fmt, left, xlabel, highlight=None, value_axis_fmt=None):
    top = header(fig, v["rect"], v["title"], v["sub"])
    ax = plot_axes(fig, v["rect"], top, left=left, right=50)
    colors = [L.TEAL if i == highlight else L.NAVY for i in range(len(values))]
    ax.barh(range(len(values)), values, color=colors, height=0.7)
    ax.set_yticks(range(len(values)))
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    top_val = max(values)
    for i, val in enumerate(values):
        ax.text(val + top_val * 0.01, i, fmt(val), va="center", fontsize=8, color=L.TEXT)
    ax.set_xlim(0, top_val * 1.15)
    ax.set_xlabel(xlabel)
    if value_axis_fmt:
        ax.xaxis.set_major_formatter(value_axis_fmt)
    value_grid(ax, "x")


def draw_bar_genres(fig, v):
    draw_hbar(fig, v, genres.genre.tolist(), genres.games.tolist(), thousands, 130, "Games",
              value_axis_fmt=FuncFormatter(lambda t, _: f"{int(t):,}"))


def draw_bar_tags(fig, v):
    draw_hbar(fig, v, tags.tag.tolist(), tags.games.tolist(), thousands, 100, "Games",
              value_axis_fmt=FuncFormatter(lambda t, _: f"{int(t):,}"))


def draw_matrix(fig, v):
    x, y, w, h = v["rect"]
    top = header(fig, v["rect"], v["title"], v["sub"])
    cols = [("Genre", x + 8, "left"), ("Games", x + 205, "right"), ("Median\nreviews", x + 295, "right"),
            ("Median share\npositive", x + 392, "right"), ("Success\nrate", x + w - 10, "right")]
    for name, cx, ha in cols:
        put_text(fig, cx, top, name, size=8.5, weight="bold", color=L.TEXT_MUTED, ha=ha)
    row_h = (y + h - (top + 36)) / len(genres)
    for i, r in enumerate(genres.itertuples()):
        ry = top + 36 + i * row_h
        fig.add_artist(plt.Line2D([fx(x + 8), fx(x + w - 8)], [fy(ry), fy(ry)], color=L.GRID, linewidth=0.8,
                                  transform=fig.transFigure))
        cells = [r.genre, thousands(r.games), thousands(r.median_reviews), f"{r.median_pct_positive * 100:.1f}%",
                 pct1(r.success_rate)]
        for (name, cx, ha), text in zip(cols, cells):
            put_text(fig, cx, ry + row_h / 2, text, size=8.5, ha=ha, va="center")


def draw_text(fig, v):
    x, y, w, h = v["rect"]
    put_text(fig, x, y + 4, v["title"], size=11, weight="bold", color=L.NAVY if v["sub"] == "" else L.TEXT)
    for i, line in enumerate(wrap(v["sub"], w, 6.9) if v["sub"] else []):
        put_text(fig, x, y + 26 + i * 14, line, size=9, color=L.TEXT_MUTED)


def draw_card(fig, v):
    m = v.get("metric")
    if "group" in v:   # indie comparison card (metric names collide with the overview cards)
        stats = GROUP_STATS[(v["id"].split("_")[0], v["group"])]
        card(fig, v, stats[m], value_color=L.NAVY if v["group"] == "t" else L.TEXT_MUTED)
    elif m in overview:
        card(fig, v, overview[m])
    elif m == "multiple":
        card(fig, v, f"{releases_2025 / releases_2015:.2f}x")
    elif m == "top1":
        card(fig, v, pct1(top_shares[0]))
    elif m == "top10":
        card(fig, v, pct1(top_shares[1]))
    elif m == "gini":
        card(fig, v, f"{GINI_LITERAL:.3f}")


def draw_line_velocity(fig, v):
    top = header(fig, v["rect"], v["title"], v["sub"])
    ax = plot_axes(fig, v["rect"], top, left=70, right=120)
    ax.plot(velocity.month, velocity.self_published, color=L.NAVY, linewidth=2, marker="o", markersize=4)
    ax.plot(velocity.month, velocity.not_self_published, color=L.GREY, linewidth=2, marker="o", markersize=4)
    ax.set_ylim(0, 0.42)
    ax.text(11.15, velocity.self_published.iloc[-1] - 0.012, "Self-published", color=L.NAVY, fontsize=8.5, va="center")
    ax.text(11.15, velocity.not_self_published.iloc[-1] + 0.022, "Not self-published", color=L.TEXT_MUTED, fontsize=8.5,
            va="center")
    ax.set_xticks(range(12))
    ax.set_xlabel("Month since launch (0 to 11)")
    ax.set_ylabel("Median share of reviews")
    pct_axis(ax)
    value_grid(ax)


def draw_ki(fig, v):
    labels = [r[0] for r in ki_rows]
    vals = [r[1] for r in ki_rows]
    v = dict(v, title="Key influencers on success (illustration)",
             sub=f"Success rate by feature value, {L.TEN_PLUS}. Univariate; not the Key Influencers model, whose "
                 "ranking will differ.")
    draw_hbar(fig, v, labels, vals, pct1, 190, "Success rate (%)", value_axis_fmt=FuncFormatter(lambda t, _: f"{t * 100:.0f}%"))


def draw_bar_price(fig, v):
    rates = price_bands.success_rate.tolist()
    draw_hbar(fig, v, price_bands.price_band.tolist(), rates, pct1, 70, "Success rate (%)", highlight=rates.index(max(rates)),
              value_axis_fmt=FuncFormatter(lambda t, _: f"{t * 100:.0f}%"))


def draw_era_table(fig, v):
    x, y, w, h = v["rect"]
    top = header(fig, v["rect"], v["title"], v["sub"])
    put_text(fig, x + 8, top, "Release era", size=8.5, weight="bold", color=L.TEXT_MUTED)
    put_text(fig, x + w - 10, top, "Success rate", size=8.5, weight="bold", color=L.TEXT_MUTED, ha="right")
    row_h = (y + h - (top + 18)) / len(era_rates)
    for i, r in enumerate(era_rates.itertuples()):
        ry = top + 18 + i * row_h
        fig.add_artist(plt.Line2D([fx(x + 8), fx(x + w - 8)], [fy(ry), fy(ry)], color=L.GRID, linewidth=0.8,
                                  transform=fig.transFigure))
        put_text(fig, x + 8, ry + row_h / 2, r.release_era, size=9, va="center")
        put_text(fig, x + w - 10, ry + row_h / 2, pct1(r.success_rate), size=9, va="center", ha="right")


def draw_note(fig, v):
    x, y, w, h = v["rect"]
    for i, line in enumerate(wrap(v["sub"], w - 16, 6.9)):
        put_text(fig, x + 8, y + 4 + i * 13, line, size=8.5, color=L.TEXT_MUTED)


def draw_pareto(fig, v):
    top = header(fig, v["rect"], v["title"], v["sub"])
    ax = plot_axes(fig, v["rect"], top)
    ax.plot(pareto.game_percentile, pareto.cum_review_share, color=L.NAVY, linewidth=2)
    row = pareto[pareto.game_permille == 10].iloc[0]
    ax.plot([row.game_percentile], [row.cum_review_share], "o", color=L.TEAL, markersize=8)
    ax.annotate(f"Top 1% of games hold {row.cum_review_share * 100:.1f}% of reviews",
                (row.game_percentile, row.cum_review_share), xytext=(0.05, 0.62), fontsize=8.5, color=L.TEXT,
                arrowprops={"arrowstyle": "-", "color": L.GREY})
    ax.set_xlim(0, 0.2)
    ax.set_xticks([0, 0.05, 0.10, 0.15, 0.20])
    ax.set_ylim(0, 1.02)
    pct_axis(ax, "x")
    pct_axis(ax, "y")
    ax.set_xlabel("Share of games, ranked from most to least reviewed")
    ax.set_ylabel("Cumulative share of all reviews")
    value_grid(ax)


def draw_line_top1(fig, v):
    top = header(fig, v["rect"], v["title"], v["sub"])
    ax = plot_axes(fig, v["rect"], top)
    sel = by_year[by_year.year >= TOP1_FIRST_YEAR]   # first year with 1,000+ releases
    ax.plot(sel.year, sel.top1, color=L.NAVY, linewidth=2)
    ax.set_ylim(0, 1)
    pct_axis(ax)
    ax.set_ylabel("Top 1% share of reviews")
    ax.set_xticks(range(TOP1_FIRST_YEAR, 2026, 2))
    ax.set_xlabel("Release year")
    value_grid(ax)


DRAW = {"card": draw_card, "text": draw_text, "line_releases": draw_line_releases, "col_releases": draw_col_releases,
        "line_quality": draw_line_quality, "bar_genres": draw_bar_genres, "matrix_genres": draw_matrix,
        "bar_tags": draw_bar_tags, "line_velocity": draw_line_velocity, "ki": draw_ki, "bar_price": draw_bar_price, "era_table": draw_era_table, "note": draw_note,
        "pareto": draw_pareto, "line_top1": draw_line_top1}

OUTDIR.mkdir(parents=True, exist_ok=True)
for page in L.PAGES:
    fig = new_page(page)
    for v in page["visuals"]:
        DRAW[v["kind"]](fig, v)
    path = OUTDIR / f"{page['key']}.png"
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    print(f"  wrote {path.relative_to(ROOT)}")
print(f"\nDone in {time.perf_counter() - T0:.1f} s. {len(L.PAGES)} PNG files in {OUTDIR.relative_to(ROOT)} "
      f"(1280 x 720 pixels).")
