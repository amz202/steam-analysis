# The State of Steam: A Market Analysis of PC Games (2005 to 2025)

A Big Data Analysis project on the Steam catalogue. Python and DuckDB turn two public Kaggle datasets (about 154,000 games and 41 million user reviews) into a small set of load-ready tables. A six-page Power BI dashboard is built on top of them.

![Overview page mockup](powerbi/mockups/01_overview.png)

## Questions answered

Each dashboard page answers one question.

| Page | Question |
|---|---|
| Overview | How large is the Steam catalogue? |
| Market over time | How has the catalogue changed from 2005 to 2025? |
| Genres and tags | Which categories dominate, and which succeed? |
| Indie vs Studio | Do self-published games perform differently? |
| What predicts success | Which features go with a successful game? |
| Long tail | How concentrated are reviews? |

## Repository layout

```
scripts/     Python pipeline, run in numbered order
output/      Final Parquet tables (pipeline result)
powerbi/     Everything needed to build the dashboard
  data/        Tables as Parquet and CSV
  build_guide.md   Click-by-click dashboard build
  model_setup.md   Data loading and relationships
  m_queries.md     Power Query (M) code per table
  measures.tmdl    All DAX measures, for Power BI's TMDL view
  measures.dax     Same measures as plain DAX (fallback)
  expected_values.md  Values every measure must show (verification)
  theme.json       Report theme
  mockups/         Reference image of each page
reports/     Findings, key numbers, data dictionary, limitations
```

## Getting started

There are three ways to use this repository, depending on what you need.

### A. Build the dashboard only (Windows, no Python needed)

1. Install Power BI Desktop (free, Microsoft Store).
2. Copy the `powerbi/` folder to the Windows machine.
3. Follow `powerbi/build_guide.md` from the top. It covers the theme import, data loading, relationships, measures, and every page. Allow about 3 hours.
4. Check the measures against `powerbi/expected_values.md`.

### B. Regenerate the Power BI package from `output/` (no raw data needed)

Developed and tested on Python 3.14 (Fedora Linux).

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/06_powerbi_prep.py
python scripts/06_mockups.py
```

### C. Full rebuild from raw data

The raw data is not included because of its size (about 3 GB). Download both datasets from Kaggle:

- Steam Games Dataset (FronkonGames): https://www.kaggle.com/datasets/fronkongames/steam-games-dataset (use `games.json`, not the CSV)
- Game Recommendations on Steam (Anton Kozyriev): https://www.kaggle.com/datasets/antonkozyriev/game-recommendations-on-steam

Place the files in a `data/` folder next to this repository, not inside it:

```
parent-folder/
  data/
    fronkongames/games.json
    kozyriev/recommendations.csv
    kozyriev/games.csv
    kozyriev/users.csv
    kozyriev/games_metadata.json
  steam-analysis/        (this repository)
```

Then, with the virtual environment from B active, run from the repository root:

```bash
python scripts/01_inspect.py
python scripts/02_build_games.py
python scripts/03_dev_pub_match.py
python scripts/03b_finalize_games.py
python scripts/04_reduce_recs.py
python scripts/05_checks_calendar.py
python scripts/06_powerbi_prep.py
python scripts/06_mockups.py
```

Each script prints a summary and writes a report to `reports/`. Step 4 reads the 41-million-row review file through DuckDB and takes a few minutes. Intermediate files go to `interim/`, which is not tracked.

## Key definitions

- **Scope:** games released 1 January 2005 to 31 December 2025 (114,003 games after cleaning).
- **Owners:** Steam owner brackets, using the bracket midpoint. A review-based estimate (reviews x 30 to 50) is used only as a robustness check.
- **Share positive:** only computed for games with 10 or more reviews. Games with fewer than 10 reviews are counted as "invisible".
- **Success:** at least 200,000 owners (bracket lower bound) and at least 80% positive reviews (3,320 games).
- **Self-published:** developer and publisher are the same after name normalisation. This is the main indie definition, and the Indie tag is used as a comparison.
- **Review velocity:** each game's share of first-year reviews by month since launch, for games with 10 or more reviews in their first 12 months.

Full definitions are in `reports/data_dictionary.md`. Known limitations, such as the two datasets' different time horizons (reviews end in 2022, the catalogue snapshot is from December 2026), are in `reports/limitations.md`.

## Tools

Python, DuckDB, pandas, PyArrow, ijson, matplotlib, Power BI Desktop.

## License

Code is released under the license in `LICENSE`. The datasets remain under their original Kaggle licenses.
