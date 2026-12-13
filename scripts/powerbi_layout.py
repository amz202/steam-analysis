"""Page layout shared by scripts/06_mockups.py and powerbi/build_guide.md (imported, not run). Revised in step 7.

Canvas 1280 x 720 pixels (16:9), 20 px margins and gutters. Each visual is (x, y, width, height) from the top-left
corner. Titles and subtitles are the exact texts to type into Power BI (Format > General > Title and Subtitle). Rules
decided by the user:
- every visual using a (10+ reviews) measure says "games with 10+ reviews" in its title or subtitle;
- every visual the slicer cannot change says "all games, 2005 to 2025" (on pages that have a slicer);
- about 2 charts per page (3 where needed), different chart types, at most 4 cards per page.

Takeaways are templates: the placeholders {name} are filled by scripts/06_mockups.py from powerbi/data, and the same
final texts go into build_guide.md.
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

# 8-step sequential navy ramp for the review buckets (light = 0 reviews, dark = 1M+). Linear in RGB from #C5CEDA to
# #1F3A5F. Not in theme.json: dataColors positions 1 to 8 are the default series order of every other chart.
BUCKET_LABELS = ["0", "1-9", "10-99", "100-999", "1k-9.9k", "10k-99.9k", "100k-999k", "1M+"]
BUCKET_RAMP = ["#C5CEDA", "#ADB9C8", "#96A4B7", "#7E8FA5", "#667994", "#4E6482", "#374F71", "#1F3A5F"]

TEN_PLUS = "games with 10+ reviews"
STATIC = "all games, 2005 to 2025"

TITLE_RECT = (20, 10, 1240, 36)
TAKEAWAY_RECT = (20, 48, 1240, 44)
SLICER_RECT = (20, 98, 420, 52)

TOP_GENRES = 15
TOP_TAGS = 15
MIN_TAG_GAMES = 500


def V(vid, kind, x, y, w, h, title, sub="", **extra):
    d = {"id": vid, "kind": kind, "rect": (x, y, w, h), "title": title, "sub": sub}
    d.update(extra)
    return d


PAGES = [
    {"key": "01_overview", "name": "Overview", "slicer": False,
     "title": "Overview: how large is the Steam catalogue?",
     "takeaway": ("{n_games} games released 2005 to 2025 hold {n_reviews} reviews. The median price is {median_price} "
                  "and {share_free} of games are free. {share_invisible} of games have fewer than 10 reviews, and "
                  "{n_success} games ({success_of_all} of all games) meet the success definition."),
     "visuals": [
         V("card_games", "card", 20, 108, 295, 96, "Games", "released 2005 to 2025", metric="games"),
         V("card_reviews", "card", 335, 108, 295, 96, "Total reviews", "positive and negative", metric="reviews"),
         V("card_invisible", "card", 650, 108, 295, 96, "Share invisible", "fewer than 10 reviews", metric="invisible"),
         V("card_success", "card", 965, 108, 295, 96, "Successful games", "200,000+ owners, 80% positive",
           metric="success"),
         V("funnel", "funnel", 20, 224, 610, 440, "From all games to successful games",
           f"All games, 2005 to 2025. Success = 200,000+ owners and 80% positive, among {TEN_PLUS}"),
         V("col_price", "col_price_games", 650, 224, 610, 440, "Games by price band",
           "Number of games in each price band, USD at collection time"),
         V("text_notes", "footer", 20, 676, 1240, 24, "",
           "Prices are USD at dataset collection time. Owners are estimated brackets. Review counts are a December 2026 "
           "snapshot."),
     ]},
    {"key": "02_market_over_time", "name": "Market over time", "slicer": False,
     "title": "Market over time: how has the catalogue changed?",
     "takeaway": ("Releases grew from {rel_2015} in 2015 to {rel_2025} in 2025. The share of games with fewer than 10 "
                  "reviews rose from {inv_2015} (2015) to {inv_2025} (2025), and games with no reviews went from "
                  "{zero_2015} to {zero_2025} of releases. The median share positive stayed between 0.74 and 0.90. "
                  "Part of the rise is an age effect: recent games have had less time to collect reviews."),
     "visuals": [
         V("card_multiple", "card", 20, 108, 300, 96, "Releases, 2025 divided by 2015", STATIC, metric="multiple"),
         V("combo", "combo", 20, 224, 610, 476, "Releases per year and share invisible",
           "Columns: games released. Line: share of games with fewer than 10 reviews (right axis)"),
         V("stack100", "stack100", 650, 224, 610, 476, "Games by number of reviews, per release year",
           "Share of each year's games by total reviews received"),
     ]},
    {"key": "03_genres_and_tags", "name": "Genres and tags", "slicer": True,
     "title": "Genres and tags: which categories dominate and which succeed?",
     "takeaway": ("Indie ({g_indie} games), Casual ({g_casual}) and Action ({g_action}) are the largest genres. Among "
                  "games with 10+ reviews, genre success rates range from {g_min_rate} ({g_min_name}) to {g_max_rate} "
                  "({g_max_name}). Among tags with 500+ games with 10+ reviews, {t_top_name} leads ({t_top_rate}); it "
                  "partly reflects popularity, since mod communities form around successful games. Opinion tags such as "
                  "Classic and Great Soundtrack are excluded: players apply them to games that already succeeded."),
     "visuals": [
         V("scatter", "scatter", 20, 160, 700, 540, "Genre size and success rate",
           f"Top {TOP_GENRES} genres by game count; success rate among {TEN_PLUS}; x axis on a log scale"),
         V("bar_tags", "tag_bar", 740, 160, 520, 540, f"Top {TOP_TAGS} tags by success rate",
           f"Tags with {MIN_TAG_GAMES}+ {TEN_PLUS}, opinion tags excluded; success rate among {TEN_PLUS}"),
     ]},
    {"key": "04_indie_vs_studio", "name": "Indie vs Studio", "slicer": True,
     "title": "Indie vs Studio: do self-published games perform differently?",
     "takeaway": ("{share_self} of games with a value are self-published. Among games with 10+ reviews the success "
                  "rate is {sr_self} (self-published) against {sr_not} (not), a gap of {gap}; under the Indie tag it is "
                  "{sr_tag} against {sr_notag}. Median reviews: {mr_self} against {mr_not}. Month 0 holds a median "
                  "{cum0_self} (self-published) and {cum0_not} (not) of first-year reviews."),
     "visuals": [
         V("card_share_self", "card", 20, 160, 300, 96, "Share self-published", "of games with a value",
           metric="share_self"),
         V("card_gap", "card", 340, 160, 300, 96, "Success rate gap: not self-published minus self-published",
           f"percentage points, {TEN_PLUS}", metric="gap"),
         V("col_success", "indie_success", 20, 276, 380, 424, "Success rate by indie definition",
           f"Success rate among {TEN_PLUS}"),
         V("col_reviews", "indie_reviews", 420, 276, 380, 424, "Median reviews by indie definition",
           f"Median total reviews, {TEN_PLUS}"),
         V("cum_line", "cum_line", 820, 276, 440, 424, f"Median cumulative share of first-year reviews, {TEN_PLUS}",
           "Curves overlap: both groups receive about 38-39% of first-year reviews in month 0"),
     ]},
    {"key": "05_what_predicts_success", "name": "What predicts success", "slicer": True,
     "title": "What predicts success: which features go with a successful game?",
     "takeaway": ("Among games with 10+ reviews, the success rate rises with platform count (4.7% on one platform, 10.8% "
                  "on three) and language count (2.7% with one language, 15.9% with 11 or more). By price band the "
                  "highest rate is $20-40 (14.7%). Self-published games: 4.5%; not self-published: 9.2%."),
     "visuals": [
         V("card_sr", "card", 20, 160, 300, 96, "Success rate", TEN_PLUS, metric="success_rate"),
         V("ki", "ki", 20, 276, 760, 424, "Key influencers on success",
           f"{TEN_PLUS}; success = 200,000+ owners and 80% positive"),
         V("col_price_sr", "col_price_success", 800, 160, 460, 270, "Success rate by price band",
           f"Success rate among {TEN_PLUS}"),
         V("era_table", "era_table", 800, 450, 460, 180, "Release era: a large factor, but not a key influencer",
           f"Success rate among {TEN_PLUS}"),
         V("era_note", "note", 800, 640, 460, 40, "",
           "Older games have had more time to gather owners and were released into a curated store."),
     ]},
    {"key": "06_long_tail", "name": "Long tail", "slicer": True,
     "title": "Long tail: how concentrated are reviews?",
     "takeaway": ("The top 1% of games hold {top1} of all reviews and the top 10% hold {top10}; the Gini coefficient is "
                  "{gini}. {low_games} of games have fewer than 10 reviews and hold {low_reviews} of reviews, while "
                  "games with 100,000 or more reviews are {high_games} of games and hold {high_reviews}. Part of the "
                  "rise in concentration by release year is an age effect."),
     "visuals": [
         V("card_top1", "card", 20, 160, 400, 96, "Top 1% of games, share of reviews", "selected release years",
           metric="top1"),
         V("card_top10", "card", 440, 160, 400, 96, "Top 10% of games, share of reviews", "selected release years",
           metric="top10"),
         V("card_gini", "card", 860, 160, 400, 96, "Gini coefficient", STATIC, metric="gini"),
         V("bucket_bars", "bucket_bars", 20, 276, 610, 424, "Share of games and share of reviews by number of reviews",
           "Selected release years; each series sums to 100%. 1M+ = 12 games."),
         V("line_top1", "line_top1", 650, 276, 610, 424, "Top 1% share of reviews by release year",
           "Within each release year, from 2014 (first year with 1,000+ releases); newer games have had less time to "
           "collect reviews"),
     ]},
]
