"""
Build Olympiacos' 2023-24 European campaign dataset from Wikipedia.

The story has two acts:
  ACT 1 — UEFA Europa League (qualifying + group stage). A rollercoaster: a famous home win
          over reigning Conference League holders West Ham (2-1), but also a 5-0 collapse at
          Freiburg. Olympiacos finished 3rd in the group and dropped into the Conference League.
  ACT 2 — UEFA Europa Conference League knockout phase. After a mid-season managerial change
          (José Luis Mendilibar took over on 11 Feb 2024, the club's 3rd coach of the season),
          Olympiacos won every tie to lift the trophy — the first European trophy by a Greek club.

Outputs:
  data/processed/olympiacos_european_matches.csv   — one row per match (19), tagged by manager
  data/processed/olympiacos_european_goals.csv     — one row per Olympiacos goal (scorer + minute)
  data/processed/olympiacos_player_contributions.csv — goals, assists, appearances per player

Correctness gate: El Kaabi's Conference League goals = 11 (he won the Golden Boot).
"""
import os, re, csv
from datetime import date, datetime
import common as C

EURO_COMPS = {"UEFA Europa League", "UEFA Europa Conference League", "Final"}
STAGE_ORDER = {
    "Third qualifying round": 0, "Play-off round": 1, "Group stage": 2,
    "Knockout round play-offs": 3, "Round of 16": 4, "Quarter-finals": 5,
    "Semi-finals": 6, "Final": 7,
}
# manager eras (date-based). Mendilibar is the turning point.
MENDILIBAR_START = date(2024, 2, 11)
CARVALHAL_START = date(2023, 12, 5)
DASH = {"–": "-", "—": "-", "−": "-"}


def norm_dash(s):
    for k, v in DASH.items():
        s = s.replace(k, v)
    return s


def parse_date(s):
    s = re.sub(r"^[A-Za-z]+,?\s*", "", s.strip())   # drop a leading weekday if present
    for fmt in ("%d %B %Y", "%d %b %Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


def manager_for(d):
    if d is None:
        return "Unknown"
    if d >= MENDILIBAR_START:
        return "Mendílibar"
    if d >= CARVALHAL_START:
        return "Carvalhal"
    return "Martínez"


def comp_stage_at(heads, pos):
    comp, stage = "", ""
    for hp, lvl, ht in heads:
        if hp >= pos:
            break
        if lvl == 3:
            comp, stage = ht, ""
        elif lvl >= 4:
            stage = ht
    return comp, stage


def parse_scorers(goals_field):
    out = []
    for m in re.finditer(r"\{\{goal\|([^}]*)\}\}", goals_field):
        seg = goals_field[:m.start()]
        names = re.findall(r"\[\[(?:[^\]|]*\|)?([^\]]+)\]\]", seg)
        name = C.clean_name(names[-1]) if names else "Unknown"
        og = bool(re.search(r"o\.?g\.?\)?\s*$", seg.strip()[-12:], re.I))
        for a in m.group(1).split("|"):
            mm = re.match(r"\s*(\d+)", a)
            if mm:
                out.append(("Own goal" if og else name, int(mm.group(1)), og))
    return out


# ----------------------------- squad stat tables -----------------------------
def _section(wt, heads, name):
    pos = next(h[0] for h in heads if h[2] == name)
    nxt = min((h[0] for h in heads if h[0] > pos), default=len(wt))
    return wt[pos:nxt].split("|}")[0]


def _rows(seg):
    return re.split(r"\n\|-", seg)


def _name_pos(chunk):
    name = None
    for c in re.findall(r"\[\[(?:[^\]|]*\|)?([^\]]+)\]\]", chunk):
        if "flag" not in c.lower() and not re.match(r"^[a-z]{2,3}$", c):
            name = C.clean_name(c); break
    pos = ""
    m = re.search(r"\|\s*(GK|DF|MF|FW)\s*\n", chunk)
    if m:
        pos = m.group(1)
    return name, pos


def _stat_ints(chunk, k):
    """Leading integer of each table cell; return the LAST k (the stat columns).

    Reading from the end makes this immune to prefix numbers like the jersey No. or a
    birth year inside the player's wikilink (e.g. 'Chiquinho (footballer, born 1995)').
    """
    ints = []
    for cell in chunk.replace("\n|", "||").split("||"):
        m = re.search(r"\d+", cell)
        if m:
            ints.append(int(m.group()))
    return ints[-k:] if len(ints) >= k else ints


def parse_contributions(wt, heads):
    """player -> dict(position, el_g, el_a, ecl_g, ecl_a, eu_g, eu_a)."""
    seg = _section(wt, heads, "Goalscorers & Assists")
    res = {}
    for chunk in _rows(seg):
        name, pos = _name_pos(chunk)
        if not name:
            continue
        n = _stat_ints(chunk, 11)
        # last-11 stat columns: SLG_G,SLG_A,Cup_G,Cup_A,EL_G,EL_A,ECL_G,ECL_A,Tot_G,Tot_A,Tot_GA
        if len(n) < 11:
            continue
        el_g, el_a, ecl_g, ecl_a = n[4], n[5], n[6], n[7]
        res[name] = dict(position=pos, el_g=el_g, el_a=el_a, ecl_g=ecl_g, ecl_a=ecl_a,
                         eu_g=el_g + ecl_g, eu_a=el_a + ecl_a)
    return res


def parse_appearances(wt, heads):
    """player -> dict(el_apps, ecl_apps)."""
    seg = _section(wt, heads, "Appearances")
    res = {}
    for chunk in _rows(seg):
        name, _ = _name_pos(chunk)
        if not name:
            continue
        n = _stat_ints(chunk, 5)
        # last-5 stat columns: SLG, Cup, EL, ECL, Total  (starts; sub counts ignored)
        if len(n) < 5:
            continue
        res[name] = dict(el_apps=n[2], ecl_apps=n[3])
    return res


def build():
    wt = C.wiki_raw(C.WIKI_SEASON, cache_name="wiki_olympiacos_2023_24.txt")
    heads = C.headings(wt)
    boxes = C.extract_templates(wt, "football box collapsible")

    matches, goals, mid = [], [], 0
    for pos, box in boxes:
        comp, stage = comp_stage_at(heads, pos)
        if comp not in EURO_COMPS:
            continue
        competition = "UEFA Europa Conference League" if comp in ("UEFA Europa Conference League", "Final") else comp
        if comp == "Final":
            stage = "Final"
        d = C.split_params(box)
        t1, t2 = d.get("team1", ""), d.get("team2", "")
        home = "olympiac" in C.norm_token(t1)
        opp_field = t2 if home else t1
        sm = re.search(r"(\d+)\D+(\d+)", norm_dash(d.get("score", "")))
        if not sm:
            continue
        hs, as_ = int(sm.group(1)), int(sm.group(2))
        gf, ga = (hs, as_) if home else (as_, hs)
        mdate = parse_date(C.clean_name(d.get("date", "")))
        mid += 1
        scorers = parse_scorers(d.get("goals1", "") if home else d.get("goals2", ""))
        cc = C.country_code(opp_field)
        matches.append(dict(
            match_id=mid, competition=competition, stage=stage,
            stage_order=STAGE_ORDER.get(stage, 9),
            match_date=mdate.isoformat() if mdate else "",
            manager=manager_for(mdate),
            opponent=C.clean_name(opp_field), opponent_country=C.COUNTRY.get(cc, cc),
            venue="Home" if home else "Away", ol_gf=gf, ol_ga=ga,
            result="W" if gf > ga else "L" if gf < ga else "D",
            scorers="; ".join(f"{n} {m}'" for n, m, _ in scorers)))
        for n, minute, og in scorers:
            goals.append(dict(match_id=mid, competition=competition, stage=stage,
                              stage_order=STAGE_ORDER.get(stage, 9),
                              manager=manager_for(mdate), player=n, minute=minute, own_goal=og,
                              venue="Home" if home else "Away", opponent=C.clean_name(opp_field)))

    matches.sort(key=lambda r: (r["match_date"] or "9999", r["stage_order"]))

    # player contributions (goals + assists + appearances)
    contrib = parse_contributions(wt, heads)
    apps = parse_appearances(wt, heads)
    players = []
    for name, c in contrib.items():
        a = apps.get(name, {})
        players.append(dict(player=name, position=c["position"],
                            el_goals=c["el_g"], el_assists=c["el_a"],
                            ecl_goals=c["ecl_g"], ecl_assists=c["ecl_a"],
                            eu_goals=c["eu_g"], eu_assists=c["eu_a"],
                            eu_goal_contributions=c["eu_g"] + c["eu_a"],
                            el_apps=a.get("el_apps", 0), ecl_apps=a.get("ecl_apps", 0)))
    players.sort(key=lambda r: (-r["eu_goal_contributions"], -r["eu_goals"]))

    _write(os.path.join(C.PROC, "olympiacos_european_matches.csv"), matches,
           ["match_id", "competition", "stage", "stage_order", "match_date", "manager",
            "opponent", "opponent_country", "venue", "ol_gf", "ol_ga", "result", "scorers"])
    _write(os.path.join(C.PROC, "olympiacos_european_goals.csv"), goals,
           ["match_id", "competition", "stage", "stage_order", "manager", "player",
            "minute", "own_goal", "venue", "opponent"])
    _write(os.path.join(C.PROC, "olympiacos_player_contributions.csv"), players,
           ["player", "position", "el_goals", "el_assists", "ecl_goals", "ecl_assists",
            "eu_goals", "eu_assists", "eu_goal_contributions", "el_apps", "ecl_apps"])

    # ---- correctness gate + headline numbers ----
    ecl = [m for m in matches if m["competition"] == "UEFA Europa Conference League"]
    elk_ecl = sum(1 for g in goals if g["competition"] == "UEFA Europa Conference League" and "Kaabi" in g["player"])
    def rec(ms): return f"{sum(m['result']=='W' for m in ms)}W-{sum(m['result']=='D' for m in ms)}D-{sum(m['result']=='L' for m in ms)}L"
    pre = [m for m in matches if m["manager"] != "Mendílibar"]
    men = [m for m in matches if m["manager"] == "Mendílibar"]
    print("=== Olympiacos 2023-24 European campaign ===")
    print(f"  19-match European run | El Kaabi CCL goals: {elk_ecl} (expected 11)  {'OK' if elk_ecl==11 else '!! MISMATCH'}")
    print(f"  Europa League group: beat West Ham 2-1, lost 0-5 at Freiburg, finished 3rd")
    print(f"  Before Mendílibar: {rec(pre)} | After Mendílibar (CCL knockouts): {rec(men)}")
    print(f"  Conference League knockout record: {rec(ecl)}  -> CHAMPIONS")
    hezze = next((p for p in players if "Hezze" in p["player"]), {})
    print(f"  Hezze (midfield engine): {hezze.get('ecl_apps','?')}/9 CCL apps, "
          f"{hezze.get('eu_goals','?')}G + {hezze.get('eu_assists','?')}A in Europe")
    if elk_ecl != 11:
        raise SystemExit("Correctness gate FAILED.")
    return matches, goals, players


def _write(path, rows, cols):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in cols})
    print(f"  wrote {len(rows)} rows -> {os.path.basename(path)}")


if __name__ == "__main__":
    build()
