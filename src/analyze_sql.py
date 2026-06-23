"""
SQL analysis (DuckDB) of Olympiacos' 2023-24 European campaign — run locally over the
three CSVs, the same way I'd use BigQuery at work. Each query builds part of the story:
the rollercoaster group stage, the manager turning point, the road to the trophy, and
who delivered it.
"""
import os
import duckdb
import common as C

M = os.path.join(C.PROC, "olympiacos_european_matches.csv")
G = os.path.join(C.PROC, "olympiacos_european_goals.csv")
P = os.path.join(C.PROC, "olympiacos_player_contributions.csv")
con = duckdb.connect()
con.execute(f"CREATE VIEW m AS SELECT * FROM read_csv_auto('{M}', header=true)")
con.execute(f"CREATE VIEW g AS SELECT * FROM read_csv_auto('{G}', header=true)")
con.execute(f"CREATE VIEW p AS SELECT * FROM read_csv_auto('{P}', header=true)")

QUERIES = {
"by_competition": """
    SELECT competition, COUNT(*) AS matches,
           SUM((result='W')::INT) AS W, SUM((result='D')::INT) AS D, SUM((result='L')::INT) AS L,
           SUM(ol_gf) AS goals_for, SUM(ol_ga) AS goals_against
    FROM m GROUP BY competition ORDER BY MIN(stage_order)
""",
# the turning point: before vs after Mendilibar
"manager_eras": """
    SELECT CASE WHEN manager='Mendílibar' THEN '2 After Mendílibar (CCL knockouts)'
                ELSE '1 Before Mendílibar (Europa League)' END AS era,
           COUNT(*) AS matches,
           SUM((result='W')::INT) AS W, SUM((result='D')::INT) AS D, SUM((result='L')::INT) AS L,
           ROUND(100.0*SUM((result='W')::INT)/COUNT(*),0) AS win_pct,
           ROUND(AVG(ol_gf),2) AS gf_per_game, ROUND(AVG(ol_ga),2) AS ga_per_game
    FROM m GROUP BY 1 ORDER BY 1
""",
# road to the trophy: aggregate each knockout tie
"ccl_road": """
    SELECT stage_order, stage, opponent, opponent_country,
           SUM(ol_gf) AS agg_for, SUM(ol_ga) AS agg_against, COUNT(*) AS legs
    FROM m WHERE competition='UEFA Europa Conference League'
    GROUP BY stage_order, stage, opponent, opponent_country
    ORDER BY stage_order
""",
"goals_by_stage": """
    SELECT stage, COUNT(*) AS goals
    FROM g GROUP BY stage ORDER BY MIN(stage_order)
""",
"top_contributors": """
    SELECT player, position, eu_goals AS goals, eu_assists AS assists,
           eu_goal_contributions AS goals_plus_assists, ecl_apps
    FROM p WHERE eu_goal_contributions > 0
    ORDER BY goals_plus_assists DESC, goals DESC LIMIT 10
""",
"elkaabi_by_stage": """
    SELECT stage, COUNT(*) AS el_kaabi_goals
    FROM g WHERE player LIKE '%Kaabi%'
    GROUP BY stage ORDER BY MIN(stage_order)
""",
"goal_timing": """
    SELECT CASE WHEN minute<=15 THEN '01-15' WHEN minute<=30 THEN '16-30'
                WHEN minute<=45 THEN '31-45' WHEN minute<=60 THEN '46-60'
                WHEN minute<=75 THEN '61-75' ELSE '76+ (late)' END AS window,
           COUNT(*) AS goals
    FROM g GROUP BY 1 ORDER BY 1
""",
"opponents_by_country": """
    SELECT opponent_country, COUNT(DISTINCT opponent) AS clubs, COUNT(*) AS matches
    FROM m GROUP BY opponent_country ORDER BY matches DESC
""",
# midfield engine + key men: appearances in the CCL knockout run (max 9)
"midfield_engine": """
    SELECT player, position, ecl_apps, eu_goals AS goals, eu_assists AS assists
    FROM p WHERE position='MF' AND ecl_apps>0
    ORDER BY ecl_apps DESC, (eu_goals+eu_assists) DESC LIMIT 8
""",
}


def run():
    out = {}
    for name, sql in QUERIES.items():
        df = con.execute(sql).df()
        out[name] = df
        df.to_csv(os.path.join(C.PROC, f"q_{name}.csv"), index=False)
        print(f"\n=== {name} ===")
        print(df.to_string(index=False))

    print("\n" + "=" * 60)
    print("HEADLINE: From group-stage chaos to European glory")
    print("  Europa League group: beat holders West Ham 2-1, lost 0-5 at Freiburg -> 3rd, dropped to ECL")
    print("  José Luis Mendílibar appointed 11 Feb 2024 (the season's 3rd coach)")
    print("  Conference League knockouts under Mendílibar: won every tie -> CHAMPIONS")
    print("  Ayoub El Kaabi: 11 goals = Conference League Golden Boot")
    print("  Santiago Hezze: ever-present midfield engine (9/9 knockout appearances)")
    return out


if __name__ == "__main__":
    run()
