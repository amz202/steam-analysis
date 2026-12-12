"""Page layout shared by scripts/06_mockups.py and powerbi/build_guide.md (imported, not run).

Canvas 1280 x 720 pixels (16:9). Each visual is (x, y, width, height) from the top-left corner. Titles and subtitles
are the exact texts to type into Power BI (Format > General > Title and Subtitle). Rules decided by the user:
- every visual using a (10+ reviews) measure says "games with 10+ reviews" in its title or subtitle;
- every visual the slicer cannot change says "all games, 2005 to 2025".
"""

CANVAS = (1280, 720)

# Colours (same values as powerbi/theme.json)
NAVY = "#1F3A5F"
GREY = "#9AA0A6"
TEAL = "#3F8F8A"
TINTS = ["#4A6485", "#7388A5", "#A3B1C6", "#C9D2DE", "#E1E6EC"]
TEXT = "#1F2937"
TEXT_MUTED = "#6B7280"
GRID = "#E5E7EB"

TEN_PLUS = "games with 10+ reviews"
STATIC = "all games, 2005 to 2025"

TITLE_RECT = (20, 10, 1240, 36)
TAKEAWAY_RECT = (20, 48, 1240, 44)
SLICER_RECT = (20, 98, 420, 52)


def V(vid, kind, x, y, w, h, title, sub="", **extra):
    d = {"id": vid, "kind": kind, "rect": (x, y, w, h), "title": title, "sub": sub}
    d.update(extra)
    return d


def _cards_block(prefix, x0, y0, labels):
    """Six comparison cards: two rows (group a, group b) of three metrics."""
    metrics = [("owners", f"Median owners, {TEN_PLUS}"), ("reviews", f"Median reviews, {TEN_PLUS}"),
               ("success", f"Success rate, {TEN_PLUS}")]
    out = []
    for r, (gkey, glabel) in enumerate(labels):
        for c, (mkey, mtitle) in enumerate(metrics):
            out.append(V(f"{prefix}_{mkey}_{gkey}", "card", x0 + c * 210, y0 + r * 124, 190, 116, mtitle, glabel,
                         metric=mkey, group=gkey))
    return out


PAGES = [
    {"key": "01_overview", "name": "Overview", "slicer": False,
     "title": "Overview: how large is the Steam catalogue?",
     "takeaway": ("114,003 games released 2005 to 2025 hold 145,319,802 reviews. The median price is $2.99, 15.8% of "
                  "games are free and 50.5% have fewer than 10 reviews. 3,320 games meet the success definition."),
     "visuals": [
         V("card_games", "card", 20, 108, 196, 120, "Games", "released 2005 to 2025", metric="games"),
         V("card_reviews", "card", 228, 108, 196, 120, "Total reviews", "positive and negative", metric="reviews"),
         V("card_price", "card", 436, 108, 196, 120, "Median price", "USD at collection time", metric="price"),
         V("card_free", "card", 644, 108, 196, 120, "Share free", "of all games", metric="free"),
         V("card_invisible", "card", 852, 108, 196, 120, "Share invisible", "fewer than 10 reviews",
           metric="invisible"),
         V("card_success", "card", 1060, 108, 196, 120, "Successful games", "200,000+ owners, 80% positive",
           metric="success"),
         V("line_releases", "line_releases", 20, 250, 840, 450, "Releases per year", "Games by release year"),
         V("text_notes", "text", 880, 250, 380, 150, "Notes",
           "Prices are USD at dataset collection time. Owners are estimated brackets. Review counts are a December "
           "2026 snapshot."),
     ]},
    {"key": "02_market_over_time", "name": "Market over time", "slicer": False,
     "title": "Market over time: how has the catalogue changed?",
     "takeaway": ("Releases grew from 2,497 in 2015 to 21,618 in 2025. The median share positive stayed between 0.74 and "
                  "0.90, while the share of games with fewer than 10 reviews rose from 4.5% (2015) to 85.4% (2025). Part of the rise "
                  "in share invisible is an age effect: recent games have had less time to collect reviews."),
     "visuals": [
         V("card_multiple", "card", 20, 104, 300, 100, "Releases, 2025 divided by 2015", STATIC, metric="multiple"),
         V("col_releases", "col_releases", 20, 224, 610, 440, "Releases per year", "Games by release year"),
         V("line_quality", "line_quality", 650, 224, 610, 440, "Median share positive and share invisible by release year",
           f"Median share positive: {TEN_PLUS}. Share invisible: games with fewer than 10 reviews."),
     ]},
    {"key": "03_genres_and_tags", "name": "Genres and tags", "slicer": True,
     "title": "Genres and tags: which categories dominate and which succeed?",
     "takeaway": ("Indie (80,457 games), Casual (50,099) and Action (46,066) are the largest genres. Among games with 10+ "
                  "reviews, success rates in the top 15 genres range from 3.3% (Early Access) to 7.8% (Free To Play). "
                  "Singleplayer is the most common tag (44.1% of games)."),
     "visuals": [
         V("bar_genres", "bar_genres", 20, 160, 380, 540, "Top 15 genres by game count",
           "A game counts under each of its genres"),
         V("matrix_genres", "matrix_genres", 420, 160, 480, 540, "Reviews, share positive and success rate by genre",
           f"Median reviews, median share positive and success rate: {TEN_PLUS}"),
         V("bar_tags", "bar_tags", 920, 160, 340, 540, "Top 20 tags by game count", "A game counts under each of its tags"),
     ]},
    {"key": "04_indie_vs_studio", "name": "Indie vs Studio", "slicer": True,
     "title": "Indie vs Studio: do self-published games perform differently?",
     "takeaway": ("76.0% of games with a value are self-published. Among games with 10+ reviews, median owners are "
                  "10,000 (self-published) against 35,000 (not), and the success rate is 4.5% against 9.2%. Under the "
                  "Indie tag the success rate is 5.0% against 7.2%. Month 0 holds a median 38.2% (self-published) and "
                  "39.4% (not) of first-year reviews."),
     "visuals": (
         [V("text_a", "text", 20, 160, 610, 26, "Self-published vs not self-published", ""),
          V("text_b", "text", 650, 160, 610, 26, "Indie tag vs no Indie tag (untagged games excluded)", "")]
         + _cards_block("sp", 20, 190, [("t", "Self-published"), ("f", "Not self-published")])
         + _cards_block("tag", 650, 190, [("t", "Indie tag"), ("f", "No Indie tag")])
         + [V("line_velocity", "line_velocity", 20, 438, 1240, 262, "Share of first-year reviews by month since launch",
              f"Median per game; {TEN_PLUS} in their first 12 months")]),
     },
    {"key": "05_what_predicts_success", "name": "What predicts success", "slicer": True,
     "title": "What predicts success: which features go with a successful game?",
     "takeaway": ("Among games with 10+ reviews, the success rate rises with platform count (4.7% on one platform, 10.8% "
                  "on three) and language count (2.7% with one language, 15.9% with 11 or more). By price band the "
                  "highest rate is $20-40 (14.7%). Self-published games: 4.5%; not self-published: 9.2%."),
     "visuals": [
         V("ki", "ki", 20, 160, 760, 540, "Key influencers on success",
           f"{TEN_PLUS}; success = 200,000+ owners and 80% positive"),
         V("bar_price", "bar_price", 800, 160, 460, 310, "Success rate by price band", f"Success rate among {TEN_PLUS}"),
         V("era_table", "era_table", 800, 480, 460, 180, "Release era: a large factor, but not a key influencer",
           f"Success rate among {TEN_PLUS}"),
         V("era_note", "note", 800, 664, 460, 36, "", "Older games have had more time to gather owners and were released into a curated store."),
     ]},
    {"key": "06_long_tail", "name": "Long tail", "slicer": True,
     "title": "Long tail: how concentrated are reviews?",
     "takeaway": ("The top 1% of games hold 79.4% of all reviews and the top 10% hold 97.5%. The Gini coefficient is "
                  "0.976. Part of the rise in concentration by release year is an age effect: newer games have had "
                  "less time to collect reviews."),
     "visuals": [
         V("pareto", "pareto", 20, 160, 600, 540, "Cumulative share of reviews by game percentile",
           f"Top 20% of games shown; {STATIC}"),
         V("card_top1", "card", 640, 160, 190, 104, "Top 1% of games, share of reviews", "selected release years",
           metric="top1"),
         V("card_top10", "card", 850, 160, 190, 104, "Top 10% of games, share of reviews", "selected release years",
           metric="top10"),
         V("card_gini", "card", 1060, 160, 190, 104, "Gini coefficient", STATIC, metric="gini"),
         V("line_top1", "line_top1", 640, 284, 620, 416, "Top 1% share of reviews by release year",
           "Within each release year, from 2014 (first year with 1,000+ releases); newer games have had less time to collect reviews"),
     ]},
]
