# Olympiacos — From Group-Stage Chaos to European Glory (2023-24) 🔴⚪🏆

A football-analytics deep dive into **Olympiacos winning the 2023-24 UEFA Europa
Conference League** — the **first European trophy ever won by a Greek club**. This isn't
just the trophy run; it's the whole rollercoaster: a chaotic Europa League group stage, a
mid-season manager change, and then an unbeaten-in-the-knockouts march to glory.

> 📓 **Prefer one scrollable page** (narrative + code + charts)? Open
> [`Olympiacos-ECL-analysis.ipynb`](Olympiacos-ECL-analysis.ipynb) — it renders on GitHub.

---

## The story in two acts

### Act 1 — A rollercoaster Europa League group stage
Olympiacos started in the **Europa League**. The group was wild: a famous **2-1 home win
over reigning Conference League holders West Ham** (Fortounis the difference), but also a
**0-5 collapse away at Freiburg**. They finished **3rd (2W-1D-3L)** and dropped into the
Conference League knockout phase.
![Group stage highs and lows](outputs/09_group_stage_highs_lows.png)

### The turning point — a new manager
The season churned through **three coaches** (Martínez → Carvalhal → **José Luis
Mendílibar, appointed 11 February 2024**). Mendílibar took over exactly as the knockouts
began. The before/after is stark — the win rate jumped and the defence tightened:
![The turning point](outputs/02_manager_turning_point.png)

### Act 2 — An unbeaten march to the trophy
Under Mendílibar, Olympiacos **won every Conference League tie** — past Ferencváros,
Maccabi Tel Aviv, Fenerbahçe (on penalties after 3-3), Aston Villa, and finally
**Fiorentina 1-0** in the final.
![The road to glory](outputs/03_road_to_glory.png)

The full-season timeline makes the transformation obvious — note the Freiburg crater, then
the steady wins after the dashed line:
![Results timeline](outputs/01_results_timeline.png)

---

## Who delivered it

**Ayoub El Kaabi** won the competition's **Golden Boot with 11 goals**, including a stunning
**5 across the semi-final** against Aston Villa.
![El Kaabi Golden Boot](outputs/05_elkaabi_golden_boot.png)

By overall goal contributions, **El Kaabi** (goals) and **Kostas Fortounis** (the creator,
10 assists) led the way:
![Top contributors](outputs/04_top_contributors.png)

**The midfield engine room.** **Santiago Hezze** was the relentless ever-present —
**9/9 appearances** in the knockout run — while **Chiquinho** was a regular (8/9). Their
value was largely in link-up and defensive work that box scores don't fully capture (see
*caveats*), but their availability was central to the run:
![Midfield engine](outputs/06_midfield_engine.png)

---

## A continent-wide run & goal timing
![Opponents across Europe](outputs/08_opponents_across_europe.png)
![Goal timing](outputs/07_goal_timing.png)

---

## How it works
```
Wikipedia season page ─► build_dataset.py ─► matches.csv + goals.csv + player_contributions.csv
   (match boxes,                 │  (parsed, manager-tagged by date, validated)
    squad tables)                ▼
                       analyze_sql.py (DuckDB SQL) ─► q_*.csv
                                 ▼
                              viz.py ─► outputs/*.png
```
- **Data:** the [Wikipedia "2023–24 Olympiacos F.C. season"](https://en.wikipedia.org/wiki/2023%E2%80%9324_Olympiacos_F.C._season)
  page — match boxes (scorers + minutes) and the squad goals/assists/appearances tables.
- Matches are **tagged by manager** using their dates, enabling the before/after analysis.
- **SQL** runs on the CSVs via **DuckDB**; charts use **matplotlib**.
- A **correctness gate** asserts El Kaabi's 11 Conference League goals before building.

See [`SOURCES.md`](SOURCES.md) for full provenance.

## Run it yourself
```bash
pip install -r requirements.txt
python run_all.py
```

## Project structure
```
olympiacos-conference-league-2024/
├── run_all.py
├── src/
│   ├── common.py          # paths, Wikipedia/wikitext helpers, country codes
│   ├── build_dataset.py   # parse + manager-tag + validate -> 3 CSVs
│   ├── analyze_sql.py     # DuckDB SQL aggregations
│   └── viz.py             # 9 matplotlib charts
├── data/processed/        # matches, goals, player contributions + query outputs
└── outputs/               # generated charts (PNG)
```

## Caveats (honesty matters in analytics)
- **No event/tracking data.** Free positional data (heatmaps) and metrics like *key passes*
  or *distance covered* don't exist publicly for the 2023-24 Conference League, so this is a
  **match- and box-score-level** analysis (goals, assists, appearances, results). Hezze's and
  Chiquinho's off-ball/creative work is therefore under-represented by the numbers alone.
- The Fenerbahçe quarter-final finished **3-3 on aggregate** and was won **on penalties**.
- Goal/assist/appearance totals are parsed from Wikipedia and cross-checked (El Kaabi = 11).

---
*Personal football-analytics portfolio project. Data: Wikipedia (CC BY-SA) — free and public.*
