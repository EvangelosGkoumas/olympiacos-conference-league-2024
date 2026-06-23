# 🧭 GUIDE — running this & building similar campaign deep-dives

The most detailed of the three portfolio projects: a full-season **narrative** deep dive
(two competitions, a manager change, player contributions) built entirely from Wikipedia.

## Run it
```bash
python -m venv .venv && .venv\Scripts\activate     # Windows (source .venv/bin/activate on Mac/Linux)
pip install -r requirements.txt
python run_all.py
```
Charts → `outputs/`, tables → `data/processed/`. First run downloads + caches the
Wikipedia page; later runs are offline. Run a single step with e.g. `python src/viz.py`.

## What makes this one a "deep dive"
1. **Two data layers from one page** — match boxes (results + scorers) *and* the squad
   stat tables (goals/assists/appearances). Most projects use one; combining them is richer.
2. **A narrative spine** — the data is split by **manager era** (date-tagged) to tell a
   before/after story, not just totals.
3. **Honest scope** — where data doesn't exist (heatmaps, key passes), the README says so
   rather than faking it. That honesty is itself a credibility signal.

## The reusable recipe (same as every project)
```
GET (Wikipedia)  ->  CLEAN (parse boxes + tables)  ->  ANALYZE (DuckDB SQL)  ->  SHOW (charts + README)
```
Two professional habits to keep: a **correctness gate** (here: El Kaabi = 11 goals) and
**written-down sources** (`SOURCES.md`).

## Parsing Wikipedia (the transferable skill)
- Fetch raw wikitext with `?action=raw` (cleaner than HTML).
- Match templates with **balanced braces** (see `common.extract_templates`) — regex alone
  breaks on nested `{{...}}`.
- Two gotchas this project handles, worth remembering:
  - `str.lower()` can change string length (Turkish `İ`, German `ß`) and desync indices —
    find positions on the **original** text.
  - Read stat-table columns from the **end** of the row, so jersey numbers / birth years in
    a player's wikilink don't shift the numbers.

## Make a new campaign deep-dive — change these
1. **The page** in `src/common.py` (`WIKI_SEASON`) — any club season page works.
2. The **competition filter** + **manager dates** in `build_dataset.py`.
3. The **questions** (`analyze_sql.py`) and **charts** (`viz.py`).

## Ideas to extend
- Add **xG** if you ever get event data (StatsBomb/Opta) — would let you show shot maps and
  Hezze's heatmap properly.
- Compare this run to other Conference League winners, or to Olympiacos' domestic season.
- Pull **attendances** from the match boxes for a "fortress Karaiskakis" angle.

See the big **`Sports-Analytics-Field-Guide.pdf`** in the portfolio folder for the full
catalogue of data sources, tools and a learning plan.
