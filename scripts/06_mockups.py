#!/usr/bin/env python3
"""Step 6b (redesigned in step 7): one PNG mockup per Power BI page, 1280 x 720, drawn from powerbi/data with the real numbers.

Layout (rectangles, titles, subtitles, colours, takeaway templates) comes from scripts/powerbi_layout.py, the same
numbers as powerbi/build_guide.md. One main colour (navy) for all marks, grey for the comparison series, teal for a single
highlighted bar, the 8-step navy ramp for the review buckets. The mockups double as fallback figures for the report.

Key Influencers cannot be reproduced outside Power BI (it fits a model); its mockup shows univariate success rates by
feature value and says so on the figure.

Inputs: powerbi/data/*.parquet (run scripts/06_powerbi_prep.py first). Output: powerbi/mockups/*.png and powerbi/takeaways.md
Run from the project root: python scripts/06_mockups.py
"""
import sys
import textwrap
import time
from pathlib import Path

import duckdb
import matplotlib
import numpy as np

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
DEF_SELF, DEF_TAG = "Self-published definition", "Indie tag definition"

plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "DejaVu Sans"],
                     "axes.edgecolor": L.GRID, "axes.labelcolor": L.TEXT_MUTED, "xtick.color": L.TEXT_MUTED,
                     "ytick.color": L.TEXT_MUTED, "xtick.labelsize": 8, "ytick.labelsize": 8, "axes.labelsize": 8.5})

TABLES = ("games", "game_genre", "game_tag", "review_velocity", "indie_group")
for needed in TABLES:
    if not (DATA / f"{needed}.parquet").exists():
        sys.exit(f"Missing {DATA / (needed + '.parquet')}. Run scripts/06_powerbi_prep.py first.")
con = duckdb.connect()
for t in TABLES:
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
n_reviews = scalar("SELECT sum(total_reviews) FROM games")
n_ki = scalar("SELECT count(*) FROM games WHERE ki_population")
n_success = scalar("SELECT count(*) FROM games WHERE is_success")
by_year = q("""
    WITH r AS (SELECT release_year, total_reviews, pct_positive, is_invisible,
                      row_number() OVER (PARTITION BY release_year ORDER BY review_sort_key DESC) AS rk,
                      count(*) OVER (PARTITION BY release_year) AS n FROM games)
    SELECT release_year AS year, any_value(n) AS releases, median(pct_positive) AS median_pct_positive,
           count(*) FILTER (WHERE is_invisible)::DOUBLE / count(*) AS share_invisible,
           sum(total_reviews) FILTER (WHERE rk <= ceil(round(n * 0.01, 9)))::DOUBLE / sum(total_reviews) AS top1
    FROM r GROUP BY release_year ORDER BY release_year""")
releases = dict(zip(by_year.year, by_year.releases))
price_bands = q("""
    SELECT price_band, price_band_sort, count(*) AS games,
           count(*) FILTER (WHERE is_success)::DOUBLE / nullif(count(*) FILTER (WHERE ki_population), 0) AS success_rate
    FROM games GROUP BY 1, 2 ORDER BY 2""")
bucket_year = q("""
    SELECT release_year AS year, review_bucket_sort AS b, count(*)::DOUBLE / sum(count(*)) OVER (PARTITION BY release_year) AS share
    FROM games GROUP BY 1, 2 ORDER BY 1, 2""")
bucket_all = q("""
    SELECT review_bucket_sort AS b, count(*) AS n_games, count(*)::DOUBLE / sum(count(*)) OVER () AS share_games,
           sum(total_reviews)::DOUBLE / sum(sum(total_reviews)) OVER () AS share_reviews
    FROM games GROUP BY 1 ORDER BY 1""")
genres = q(f"""
    SELECT gg.genre, count(*) AS games,
           count(*) FILTER (WHERE g.is_success)::DOUBLE / nullif(count(*) FILTER (WHERE g.ki_population), 0) AS success_rate
    FROM game_genre gg JOIN games g USING (app_id) GROUP BY 1 ORDER BY games DESC, genre LIMIT {L.TOP_GENRES}""")
tags = q(f"""
    SELECT t.tag, count(DISTINCT g.app_id) FILTER (WHERE g.ki_population) AS ki_games,
           count(DISTINCT g.app_id) FILTER (WHERE g.is_success)::DOUBLE
             / nullif(count(DISTINCT g.app_id) FILTER (WHERE g.ki_population), 0) AS success_rate
    FROM game_tag t JOIN games g USING (app_id) WHERE NOT t.is_opinion_tag GROUP BY 1
    HAVING count(DISTINCT g.app_id) FILTER (WHERE g.ki_population) >= {L.MIN_TAG_GAMES}
    ORDER BY success_rate DESC, tag LIMIT {L.TOP_TAGS}""")
indie = q("""
    SELECT i.definition, i.group_label,
           count(*) FILTER (WHERE g.is_success)::DOUBLE / nullif(count(*) FILTER (WHERE g.ki_population), 0) AS success_rate,
           median(g.total_reviews) FILTER (WHERE g.ki_population) AS median_reviews
    FROM indie_group i JOIN games g USING (app_id) GROUP BY 1, 2""")


def indie_val(defn, grp, col):
    return float(indie[(indie.definition == defn) & (indie.group_label == grp)][col].iloc[0])


cum = q("""
    SELECT v.month, median(v.cum_month_share) FILTER (WHERE g.is_self_published) AS self_published,
           median(v.cum_month_share) FILTER (WHERE NOT g.is_self_published) AS not_self_published
    FROM review_velocity v JOIN games g USING (app_id) GROUP BY 1 ORDER BY 1""")
top_shares = con.execute("""
    WITH r AS (SELECT total_reviews, row_number() OVER (ORDER BY review_sort_key DESC) AS rk, count(*) OVER () AS n FROM games)
    SELECT sum(total_reviews) FILTER (WHERE rk <= ceil(round(n * 0.01, 9)))::DOUBLE / sum(total_reviews),
           sum(total_reviews) FILTER (WHERE rk <= ceil(round(n * 0.10, 9)))::DOUBLE / sum(total_reviews) FROM r""").fetchone()
era_rates = q("""
    SELECT release_era, release_era_sort,
           count(*) FILTER (WHERE is_success)::DOUBLE / nullif(count(*) FILTER (WHERE ki_population), 0) AS success_rate
    FROM games GROUP BY 1, 2 ORDER BY 2""")
success_rate_all = n_success / n_ki
share_self = scalar("SELECT count(*) FILTER (WHERE is_self_published)::DOUBLE / count(is_self_published) FROM games")
gap_pp = (indie_val(DEF_SELF, "Not indie", "success_rate") - indie_val(DEF_SELF, "Indie", "success_rate")) * 100

# Key Influencers illustration (release_era is not an explain-by field, see the era table)
ki_rows = []
for col in ("price_band", "platform_count", "language_band", "is_self_published", "has_indie_tag"):
    d = q(f"""SELECT CAST({col} AS VARCHAR) AS v, count(*) AS n, count(*) FILTER (WHERE is_success) AS s
              FROM games WHERE ki_population AND {col} IS NOT NULL GROUP BY 1""")
    ki_rows += [(f"{col} = {r.v}", r.s / r.n, r.n) for r in d.itertuples()]
for col in [c[0] for c in con.execute("DESCRIBE SELECT * FROM games").fetchall() if c[0].startswith("genre_")]:
    r = con.execute(f"SELECT count(*), count(*) FILTER (WHERE is_success) FROM games WHERE ki_population AND {col}").fetchone()
    ki_rows.append((f"{col} = true", r[1] / r[0], r[0]))
ki_rows = sorted([r for r in ki_rows if r[2] >= MIN_KI_GROUP], key=lambda r: -r[1])[:KI_BARS]

# takeaway facts (the same strings go into build_guide.md)
g_by = genres.set_index("genre")
g_min, g_max = genres.loc[genres.success_rate.idxmin()], genres.loc[genres.success_rate.idxmax()]
bk = bucket_all.set_index("b")
yr_b = bucket_year.pivot(index="year", columns="b", values="share").fillna(0.0)
if tags.tag.iloc[0] != "Moddable":   # the Genres and tags takeaway comments on Moddable (decided)
    sys.exit(f"Top tag is {tags.tag.iloc[0]}, not Moddable: update the takeaway text in powerbi_layout.py.")
price_free = scalar("SELECT count(*) FILTER (WHERE price_band = 'Free')::DOUBLE / count(*) FROM games")
FACTS = {
    "n_games": thousands(n_games), "n_reviews": thousands(n_reviews),
    "median_price": f"${scalar('SELECT median(price) FROM games'):,.2f}", "share_free": pct1(price_free),
    "share_invisible": pct1(scalar("SELECT count(*) FILTER (WHERE is_invisible)::DOUBLE / count(*) FROM games")),
    "n_success": thousands(n_success), "success_of_all": pct1(n_success / n_games),
    "rel_2015": thousands(releases[2015]), "rel_2025": thousands(releases[2025]),
    "inv_2015": pct1(by_year.loc[by_year.year == 2015, "share_invisible"].iloc[0]),
    "inv_2025": pct1(by_year.loc[by_year.year == 2025, "share_invisible"].iloc[0]),
    "zero_2015": pct1(yr_b.loc[2015, 1]), "zero_2025": pct1(yr_b.loc[2025, 1]),
    "g_indie": thousands(g_by.loc["Indie", "games"]), "g_casual": thousands(g_by.loc["Casual", "games"]),
    "g_action": thousands(g_by.loc["Action", "games"]),
    "g_min_rate": pct1(g_min.success_rate), "g_min_name": g_min.genre, "g_max_rate": pct1(g_max.success_rate),
    "g_max_name": g_max.genre, "t_top_name": tags.tag.iloc[0], "t_top_rate": pct1(tags.success_rate.iloc[0]),
    "share_self": pct1(share_self), "sr_self": pct1(indie_val(DEF_SELF, "Indie", "success_rate")),
    "sr_not": pct1(indie_val(DEF_SELF, "Not indie", "success_rate")), "gap": f"{gap_pp:.1f} percentage points",
    "sr_tag": pct1(indie_val(DEF_TAG, "Indie", "success_rate")), "sr_notag": pct1(indie_val(DEF_TAG, "Not indie", "success_rate")),
    "mr_self": thousands(indie_val(DEF_SELF, "Indie", "median_reviews")),
    "mr_not": thousands(indie_val(DEF_SELF, "Not indie", "median_reviews")),
    "cum0_self": pct1(cum.self_published.iloc[0]), "cum0_not": pct1(cum.not_self_published.iloc[0]),
    "top1": pct1(top_shares[0]), "top10": pct1(top_shares[1]), "gini": f"{GINI_LITERAL:.3f}",
    "low_games": pct1(bk.loc[[1, 2], "share_games"].sum()), "low_reviews": pct1(bk.loc[[1, 2], "share_reviews"].sum()),
    "high_games": pct1(bk.loc[[7, 8], "share_games"].sum()), "high_reviews": pct1(bk.loc[[7, 8], "share_reviews"].sum()),
}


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
    """Visual title (bold) and subtitle at the top left of the rectangle; returns the y pixel where the plot starts."""
    x, y, w, h = rect
    y_cur = y + 4
    for line in wrap(title, w - 16, 8.6):
        put_text(fig, x + 8, y_cur, line, size=11, weight="bold")
        y_cur += 17
    for line in wrap(sub, w - 16, 6.4) if sub else []:
        put_text(fig, x + 8, y_cur, line, size=8.5, color=L.TEXT_MUTED)
        y_cur += 13
    return y_cur + 10


def plot_axes(fig, rect, top, left=48, right=16, bottom=34):
    x, y, w, h = rect
    ax = fig.add_axes([fx(x + left), fy(y + h - bottom), (w - left - right) / W, (y + h - bottom - top) / H])
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0)
    return ax


def value_grid(ax, axis="y"):
    ax.grid(axis=axis, color=L.GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def hide_value_axis(ax, axis="y"):
    """Data labels carry the values: no value axis, no gridlines, only the baseline."""
    if axis == "y":
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
    else:
        ax.set_xticks([])
        ax.spines["bottom"].set_visible(False)


def pct_fmt(decimals=0):
    return FuncFormatter(lambda v, _: f"{v * 100:.{decimals}f}%")


def legend_row(fig, x, y, items, size=8.5):
    """Manual legend: (label, colour) squares in a row starting at pixel (x, y); returns the x after the last item."""
    cx = x
    for label, colour in items:
        fig.add_artist(Rectangle((fx(cx), fy(y + 10)), 10 / W, 10 / H, transform=fig.transFigure, facecolor=colour,
                                 edgecolor="none"))
        put_text(fig, cx + 15, y - 1, label, size=size, color=L.TEXT_MUTED)
        cx += 15 + len(label) * 5.6 + 16
    return cx


def card(fig, v, value, value_color=L.NAVY):
    x, y, w, h = v["rect"]
    fig.add_artist(Rectangle((fx(x), fy(y + h)), w / W, h / H, transform=fig.transFigure, facecolor=CARD_FILL,
                             edgecolor="none"))
    y_cur = y + 8
    for line in wrap(v["title"], w - 16, 8.2):
        put_text(fig, x + 8, y_cur, line, size=10, weight="bold")
        y_cur += 14
    size = min(22, (w - 16) / (len(value) * 0.62 * 100 / 72))
    put_text(fig, x + 8, y + h - 36, value, size=size, color=value_color, weight="bold", va="center")
    if v["sub"]:
        put_text(fig, x + 8, y + h - 7, v["sub"], size=8.5, color=L.TEXT_MUTED, va="bottom")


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
    for i, line in enumerate(wrap(page["takeaway"].format(**FACTS), tw, 6.9)):
        put_text(fig, tx, ty + i * 15, line, size=9, color=L.TEXT)
    if page["slicer"]:
        slicer(fig)
    return fig


# ---------------------------------------------------------------------------
# Visual renderers
# ---------------------------------------------------------------------------
def year_ticks(ax, step=2):
    ax.set_xticks(range(2005, 2026, step))


def draw_footer(fig, v):
    x, y, w, h = v["rect"]
    put_text(fig, x + 8, y + 4, v["sub"], size=8.5, color=L.TEXT_MUTED)


def draw_note(fig, v):
    x, y, w, h = v["rect"]
    for i, line in enumerate(wrap(v["sub"], w - 16, 6.4)):
        put_text(fig, x + 8, y + 4 + i * 13, line, size=8.5, color=L.TEXT_MUTED)


def draw_card(fig, v):
    m = v["metric"]
    values = {"games": thousands(n_games), "reviews": thousands(n_reviews),
              "invisible": FACTS["share_invisible"], "success": thousands(n_success),
              "multiple": f"{releases[2025] / releases[2015]:.2f}x", "share_self": pct1(share_self),
              "gap": f"{gap_pp:.1f} pp", "success_rate": pct1(success_rate_all), "top1": pct1(top_shares[0]),
              "top10": pct1(top_shares[1]), "gini": f"{GINI_LITERAL:.3f}"}
    card(fig, v, values[m])


def draw_funnel(fig, v):
    x, y, w, h = v["rect"]
    top = header(fig, v["rect"], v["title"], v["sub"])
    ax = plot_axes(fig, v["rect"], top, left=190, right=120, bottom=40)
    stages = [("All games", n_games), ("Games with 10+ reviews", n_ki), ("Successful games", n_success)]
    vals = [s[1] for s in stages]
    for i, (name, val) in enumerate(stages):
        ax.barh(i, val, left=(vals[0] - val) / 2, height=0.62, color=L.NAVY)
        ax.text(vals[0] * 1.02, i, f"{val:,}  ({val / vals[0] * 100:.1f}%)", va="center", fontsize=9, color=L.TEXT)
    ax.set_yticks(range(3))
    ax.set_yticklabels([s[0] for s in stages], fontsize=9, color=L.TEXT)
    ax.invert_yaxis()
    ax.set_xlim(0, vals[0])
    ax.set_ylim(2.6, -0.6)
    hide_value_axis(ax, "x")
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_visible(False)


def draw_columns(ax, labels, values, fmt, colors, ylim_pad=1.14, fontsize=8.5):
    ax.bar(range(len(values)), values, color=colors, width=0.62)
    top = max(values)
    for i, val in enumerate(values):
        ax.text(i, val + top * 0.015, fmt(val), ha="center", va="bottom", fontsize=fontsize, color=L.TEXT)
    ax.set_xticks(range(len(values)))
    ax.set_xticklabels(labels)
    ax.set_ylim(0, top * ylim_pad)
    hide_value_axis(ax)


def draw_col_price_games(fig, v):
    top = header(fig, v["rect"], v["title"], v["sub"])
    ax = plot_axes(fig, v["rect"], top, left=16)
    draw_columns(ax, price_bands.price_band.tolist(), price_bands.games.tolist(), thousands, [L.NAVY] * len(price_bands),
                 fontsize=9)
    ax.set_xlabel("Price band (USD)")


def draw_col_price_success(fig, v):
    top = header(fig, v["rect"], v["title"], v["sub"])
    ax = plot_axes(fig, v["rect"], top, left=16)
    rates = price_bands.success_rate.tolist()
    colors = [L.TEAL if r == max(rates) else L.NAVY for r in rates]
    draw_columns(ax, price_bands.price_band.tolist(), rates, pct1, colors)
    ax.set_xlabel("Price band (USD)")


def draw_combo(fig, v):
    top = header(fig, v["rect"], v["title"], v["sub"])
    ax = plot_axes(fig, v["rect"], top, left=52, right=44)
    ax.bar(by_year.year, by_year.releases, color=L.NAVY, width=0.68, label="Games released (left axis)")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda t, _: f"{int(t):,}"))
    value_grid(ax)
    ax.set_ylim(0, by_year.releases.max() * 1.12)
    for yr in (2015, 2025):
        ax.text(yr + (0.45 if yr == 2015 else 0), releases[yr] + 350, f"{releases[yr]:,}",
                ha="right" if yr == 2015 else "center", va="bottom", fontsize=8.5, color=L.TEXT)
    year_ticks(ax)
    ax2 = ax.twinx()
    ax2.plot(by_year.year, by_year.share_invisible, color=L.GREY, linewidth=2.4, label="Share invisible (right axis)")
    ax2.set_ylim(0, 1.12)
    ax2.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax2.yaxis.set_major_formatter(pct_fmt())
    for side in ("top", "right", "left", "bottom"):
        ax2.spines[side].set_visible(False)
    ax2.tick_params(length=0)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, frameon=False, loc="upper left", fontsize=8.5)


def draw_stack100(fig, v):
    x, y, w, h = v["rect"]
    top = header(fig, v["rect"], v["title"], v["sub"])
    legend_row(fig, x + 8, top - 2, list(zip(L.BUCKET_LABELS, L.BUCKET_RAMP)), size=8)
    ax = plot_axes(fig, v["rect"], top + 22, left=44)
    bottom = np.zeros(len(yr_b))
    for b in range(1, 9):
        vals = yr_b[b].to_numpy()
        ax.bar(yr_b.index, vals, bottom=bottom, color=L.BUCKET_RAMP[b - 1], width=0.82, edgecolor="white", linewidth=0.6)
        bottom += vals
    ax.set_ylim(0, 1)
    ax.yaxis.set_major_formatter(pct_fmt())
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    year_ticks(ax)
    value_grid(ax)


def place_labels(fig, ax, xs, ys, names, fontsize=8.5):
    """Greedy label placement in pixel space: first candidate offset whose box overlaps no label, marker or the frame."""
    from matplotlib.transforms import Bbox
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    pts = ax.transData.transform(np.column_stack([xs, ys]))
    frame = ax.get_window_extent(rend)
    markers = [Bbox.from_extents(px - 7, py - 7, px + 7, py + 7) for px, py in pts]
    placed = []
    cands = [(9, 0, "left", "center"), (-9, 0, "right", "center"), (0, 8, "center", "bottom"), (0, -8, "center", "top"),
             (8, 6, "left", "bottom"), (8, -6, "left", "top"), (-8, 6, "right", "bottom"), (-8, -6, "right", "top"),
             (0, 20, "center", "bottom"), (0, -20, "center", "top")]
    for i in np.argsort(xs):
        chosen = None
        for dx, dy, ha, va in cands:
            ann = ax.annotate(names[i], (xs[i], ys[i]), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                              fontsize=fontsize, color=L.TEXT)
            bb = ann.get_window_extent(rend)
            ok = (bb.x0 >= frame.x0 and bb.x1 <= frame.x1 and bb.y0 >= frame.y0 and bb.y1 <= frame.y1
                  and not any(bb.overlaps(p) for p in placed)
                  and not any(bb.overlaps(m) for j, m in enumerate(markers) if j != i))
            if ok:
                chosen = bb
                break
            ann.remove()
        if chosen is None:   # fall back to the first candidate and report it
            dx, dy, ha, va = cands[0]
            ann = ax.annotate(names[i], (xs[i], ys[i]), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                              fontsize=fontsize, color=L.TEXT)
            chosen = ann.get_window_extent(rend)
            print(f"  WARNING: scatter label '{names[i]}' overlaps; adjust by hand")
        placed.append(chosen)


def draw_scatter(fig, v):
    top = header(fig, v["rect"], v["title"], v["sub"])
    ax = plot_axes(fig, v["rect"], top, left=56, right=24, bottom=44)
    xs, ys = genres.games.to_numpy(float), genres.success_rate.to_numpy(float)
    ax.scatter(xs, ys, s=46, color=L.NAVY, zorder=3)
    ax.set_xscale("log")
    ax.set_xlim(330, 180000)
    ax.set_xticks([500, 1000, 2000, 5000, 10000, 20000, 50000, 100000])
    ax.get_xaxis().set_major_formatter(FuncFormatter(lambda t, _: f"{int(t):,}"))
    ax.minorticks_off()
    ax.set_ylim(0.02, 0.095)
    ax.yaxis.set_major_formatter(pct_fmt())
    ax.set_xlabel("Games (log scale)")
    ax.set_ylabel("Success rate")
    value_grid(ax, "both")
    place_labels(fig, ax, xs, ys, genres.genre.tolist())


def draw_hbar(fig, v, labels, values, fmt, left, highlight=None, fontsize=8.5):
    top = header(fig, v["rect"], v["title"], v["sub"])
    ax = plot_axes(fig, v["rect"], top, left=left, right=60, bottom=14)
    colors = [L.TEAL if i == highlight else L.NAVY for i in range(len(values))]
    ax.barh(range(len(values)), values, color=colors, height=0.66)
    ax.set_yticks(range(len(values)))
    ax.set_yticklabels(labels, color=L.TEXT, fontsize=fontsize)
    ax.invert_yaxis()
    top_val = max(values)
    for i, val in enumerate(values):
        ax.text(val + top_val * 0.012, i, fmt(val), va="center", fontsize=fontsize, color=L.TEXT)
    ax.set_xlim(0, top_val * 1.12)
    hide_value_axis(ax, "x")
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_color(L.GRID)


def draw_tag_bar(fig, v):
    draw_hbar(fig, v, tags.tag.tolist(), tags.success_rate.tolist(), pct1, 120)


def draw_ki(fig, v):
    v = dict(v, title="Key influencers on success (illustration)",
             sub=f"Success rate by feature value, {L.TEN_PLUS}. Univariate; not the Key Influencers model, whose ranking "
                 "will differ.")
    draw_hbar(fig, v, [r[0] for r in ki_rows], [r[1] for r in ki_rows], pct1, 190)


def indie_cols(fig, v, col, fmt, ylab):
    top = header(fig, v["rect"], v["title"], v["sub"])
    x, y, w, h = v["rect"]
    legend_row(fig, x + 8, top - 2, [("Indie", L.NAVY), ("Not indie", L.GREY)])
    ax = plot_axes(fig, v["rect"], top + 22, left=16, bottom=44)
    bw = 0.34
    vals_all = []
    for gi, (grp, colr) in enumerate((("Indie", L.NAVY), ("Not indie", L.GREY))):
        vals = [indie_val(d, grp, col) for d in (DEF_SELF, DEF_TAG)]
        vals_all += vals
        xpos = np.arange(2) + (gi - 0.5) * (bw + 0.04)
        ax.bar(xpos, vals, width=bw, color=colr)
        for xp, val in zip(xpos, vals):
            ax.text(xp, val + max(vals_all) * 0.015, fmt(val), ha="center", va="bottom", fontsize=9, color=L.TEXT)
    ax.set_xticks(range(2))
    ax.set_xticklabels(["Self-published\ndefinition", "Indie tag\ndefinition"], color=L.TEXT, fontsize=8.5)
    ax.set_ylim(0, max(vals_all) * 1.16)
    ax.set_xlim(-0.6, 1.6)
    hide_value_axis(ax)


def draw_indie_success(fig, v):
    indie_cols(fig, v, "success_rate", pct1, "Success rate")


def draw_indie_reviews(fig, v):
    indie_cols(fig, v, "median_reviews", thousands, "Median reviews")


def draw_cum_line(fig, v):
    top = header(fig, v["rect"], v["title"], v["sub"])
    ax = plot_axes(fig, v["rect"], top, left=44, right=24, bottom=44)
    ax.plot(cum.month, cum.self_published, color=L.NAVY, linewidth=2.4, label="Self-published")
    ax.plot(cum.month, cum.not_self_published, color=L.GREY, linewidth=2.4, label="Not self-published")
    ax.set_ylim(0, 1)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.yaxis.set_major_formatter(pct_fmt())
    ax.set_xticks(range(12))
    ax.set_xlabel("Month since launch (0 to 11)")
    value_grid(ax)
    ax.legend(frameon=False, loc="lower right", fontsize=8.5)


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


def draw_bucket_bars(fig, v):
    x, y, w, h = v["rect"]
    top = header(fig, v["rect"], v["title"], v["sub"])
    legend_row(fig, x + 8, top - 2, [("Share of reviews", L.NAVY), ("Share of games", L.GREY)])
    ax = plot_axes(fig, v["rect"], top + 22, left=76, right=60, bottom=40)
    n = len(L.BUCKET_LABELS)
    bh = 0.36
    pos = np.arange(n)
    ax.barh(pos - bh / 2 - 0.01, bucket_all.share_reviews, height=bh, color=L.NAVY)
    ax.barh(pos + bh / 2 + 0.01, bucket_all.share_games, height=bh, color=L.GREY)
    top_val = max(bucket_all.share_reviews.max(), bucket_all.share_games.max())
    for i in range(n):
        ax.text(bucket_all.share_reviews.iloc[i] + top_val * 0.012, i - bh / 2 - 0.01, pct1(bucket_all.share_reviews.iloc[i]),
                va="center", fontsize=8, color=L.TEXT)
        n_b = int(bucket_all.n_games.iloc[i])
        label = f"{n_b} games" if i == n - 1 else pct1(bucket_all.share_games.iloc[i])   # 1M+ (12 games) reads 0.0% as a share
        ax.text(bucket_all.share_games.iloc[i] + top_val * 0.012, i + bh / 2 + 0.01, label, va="center", fontsize=8,
                color=L.TEXT_MUTED)
    ax.set_yticks(pos)
    ax.set_yticklabels(L.BUCKET_LABELS, color=L.TEXT, fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlim(0, top_val * 1.14)
    ax.set_ylabel("Reviews per game", labelpad=6)
    hide_value_axis(ax, "x")
    ax.spines["bottom"].set_visible(False)


def draw_line_top1(fig, v):
    top = header(fig, v["rect"], v["title"], v["sub"])
    ax = plot_axes(fig, v["rect"], top, left=44, right=30, bottom=44)
    sel = by_year[by_year.year >= TOP1_FIRST_YEAR]
    ax.plot(sel.year, sel.top1, color=L.NAVY, linewidth=2.4)
    ax.set_ylim(0, 1)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.yaxis.set_major_formatter(pct_fmt())
    ax.set_xticks(range(TOP1_FIRST_YEAR, 2026, 2))
    ax.set_xlabel("Release year")
    ax.text(sel.year.iloc[-1], sel.top1.iloc[-1] + 0.03, pct1(sel.top1.iloc[-1]), ha="center", va="bottom", fontsize=8.5,
            color=L.TEXT)
    value_grid(ax)


DRAW = {"card": draw_card, "footer": draw_footer, "note": draw_note, "funnel": draw_funnel,
        "col_price_games": draw_col_price_games, "col_price_success": draw_col_price_success, "combo": draw_combo,
        "stack100": draw_stack100, "scatter": draw_scatter, "tag_bar": draw_tag_bar, "indie_success": draw_indie_success,
        "indie_reviews": draw_indie_reviews, "cum_line": draw_cum_line, "ki": draw_ki, "era_table": draw_era_table,
        "bucket_bars": draw_bucket_bars, "line_top1": draw_line_top1}

OUTDIR.mkdir(parents=True, exist_ok=True)
TAKEAWAYS = OUTDIR.parent / "takeaways.md"
tk = ["# Takeaway texts per page", "",
      "Generated by scripts/06_mockups.py from powerbi/data. Paste each text into the takeaway text box of its page "
      "(build_guide.md, section 7). Edit the wording if needed; the numbers match expected_values.md.", ""]
print("Takeaways:")
for page in L.PAGES:
    text = page["takeaway"].format(**FACTS)
    tk += [f"## {page['name']}", "", text, ""]
    print(f"  {page['name']}: {text}")
TAKEAWAYS.write_text("\n".join(tk), encoding="utf-8")
print(f"  wrote {TAKEAWAYS.relative_to(ROOT)}")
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
