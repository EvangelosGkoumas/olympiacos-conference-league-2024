"""
Charts for Olympiacos' 2023-24 European campaign. Reads the processed CSVs + query
outputs and writes PNGs to outputs/. House colours: Olympiacos red + W/D/L coding.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import common as C

RED, DARK, GOLD, GREY = "#C8102E", "#1d1d1f", "#d4af37", "#9aa3b2"
WIN, DRAW, LOSS = "#2e7d32", "#9e9e9e", "#c62828"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": GREY,
    "axes.linewidth": 0.8, "axes.grid": True, "grid.color": "#eef0f4",
    "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 130,
})

M = pd.read_csv(os.path.join(C.PROC, "olympiacos_european_matches.csv"))
G = pd.read_csv(os.path.join(C.PROC, "olympiacos_european_goals.csv"))
P = pd.read_csv(os.path.join(C.PROC, "olympiacos_player_contributions.csv"))


def q(name):
    return pd.read_csv(os.path.join(C.PROC, f"q_{name}.csv"))


def _labels(ax, bars, fmt="{:.0f}", color=DARK, dy=0):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + dy,
                fmt.format(b.get_height()), ha="center", va="bottom", fontsize=9, color=color)


def chart_timeline():
    d = M.copy().reset_index(drop=True)
    gd = d["ol_gf"] - d["ol_ga"]
    colors = [WIN if r == "W" else DRAW if r == "D" else LOSS for r in d["result"]]
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.bar(range(len(d)), gd, color=colors)
    # manager change marker
    first_men = d.index[d["manager"] == "Mendílibar"].min()
    ax.axvline(first_men - 0.5, color=DARK, ls="--", lw=1.4)
    ax.text(first_men - 0.4, gd.min() - 0.4, "Mendílibar appointed (11 Feb 2024)",
            color=DARK, fontsize=9, fontweight="bold")
    ax.set_xticks(range(len(d)))
    ax.set_xticklabels([f"{o[:10]}\n{v[0]}" for o, v in zip(d["opponent"], d["venue"])],
                       rotation=90, fontsize=7)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_ylabel("Goal difference");
    ax.set_title("Olympiacos' European season: from group-stage chaos to the trophy\n"
                 "(green = win, grey = draw, red = loss; note the West Ham win and the 0-5 at Freiburg)",
                 fontweight="bold", color=DARK, fontsize=12)
    fig.tight_layout(); fig.savefig(os.path.join(C.OUT, "01_results_timeline.png")); plt.close(fig)


def chart_manager_eras():
    d = q("manager_eras")
    d["label"] = ["Before Mendílibar\n(Europa League)", "After Mendílibar\n(Conference League)"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    b1 = axes[0].bar(d["label"], d["win_pct"], color=[GREY, RED])
    _labels(axes[0], b1, "{:.0f}%")
    axes[0].set_title("Win rate", fontweight="bold", color=DARK); axes[0].set_ylim(0, 100)
    for x, (w, dr, l) in enumerate(zip(d["W"], d["D"], d["L"])):
        axes[0].text(x, 4, f"{int(w)}W-{int(dr)}D-{int(l)}L", ha="center", color="white", fontweight="bold", fontsize=9)
    b2 = axes[1].bar(d["label"], d["ga_per_game"], color=[GREY, RED])
    _labels(axes[1], b2, "{:.2f}")
    axes[1].set_title("Goals conceded per game (tighter under Mendílibar)", fontweight="bold", color=DARK)
    fig.suptitle("The turning point: a new coach mid-season", fontweight="bold", color=RED, fontsize=13)
    fig.tight_layout(); fig.savefig(os.path.join(C.OUT, "02_manager_turning_point.png")); plt.close(fig)


def chart_road():
    d = q("ccl_road")
    labels = [f"{s}\n{o} ({c})" for s, o, c in zip(d["stage"], d["opponent"], d["opponent_country"])]
    y = range(len(d))
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.barh(y, d["agg_for"], color=RED, label="Goals for (aggregate)")
    ax.barh(y, -d["agg_against"], color=GREY, label="Goals against (aggregate)")
    for i, (f, a) in enumerate(zip(d["agg_for"], d["agg_against"])):
        ax.text(f + 0.1, i, f"{int(f)}", va="center", color=RED, fontweight="bold")
        ax.text(-a - 0.1, i, f"{int(a)}", va="center", ha="right", color=GREY)
    ax.set_yticks(list(y)); ax.set_yticklabels(labels, fontsize=9)
    ax.invert_yaxis(); ax.axvline(0, color=DARK, lw=0.8)
    ax.set_title("The road to glory: every Conference League tie won (aggregate scores)",
                 fontweight="bold", color=DARK)
    ax.set_xlabel("← conceded   |   scored →"); ax.legend(frameon=False, loc="lower right")
    fig.tight_layout(); fig.savefig(os.path.join(C.OUT, "03_road_to_glory.png")); plt.close(fig)


def chart_contributors():
    d = q("top_contributors").head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.barh(d["player"], d["goals"], color=RED, label="Goals")
    ax.barh(d["player"], d["assists"], left=d["goals"], color=GOLD, label="Assists")
    for i, (g, a) in enumerate(zip(d["goals"], d["assists"])):
        if g: ax.text(g / 2, i, int(g), va="center", ha="center", color="white", fontsize=9, fontweight="bold")
        if a: ax.text(g + a / 2, i, int(a), va="center", ha="center", color=DARK, fontsize=9)
    ax.set_title("Who delivered it: goals + assists across the European run",
                 fontweight="bold", color=DARK)
    ax.set_xlabel("Goal contributions"); ax.legend(frameon=False, loc="lower right")
    fig.tight_layout(); fig.savefig(os.path.join(C.OUT, "04_top_contributors.png")); plt.close(fig)


def chart_elkaabi():
    d = q("elkaabi_by_stage")
    fig, ax = plt.subplots(figsize=(9, 4.6))
    colors = [GOLD if v == d["el_kaabi_goals"].max() else RED for v in d["el_kaabi_goals"]]
    bars = ax.bar(d["stage"], d["el_kaabi_goals"], color=colors)
    _labels(ax, bars)
    ax.set_title("Ayoub El Kaabi — Conference League Golden Boot (11 goals; 5 in the semi-final)",
                 fontweight="bold", color=DARK)
    ax.set_ylabel("Goals"); plt.setp(ax.get_xticklabels(), rotation=25, ha="right", fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(C.OUT, "05_elkaabi_golden_boot.png")); plt.close(fig)


def chart_midfield_engine():
    d = q("midfield_engine").sort_values("ecl_apps").tail(8)
    key = d["player"].str.contains("Hezze|Chiquinho")
    colors = [RED if k else GREY for k in key]
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(d["player"], d["ecl_apps"], color=colors)
    for i, (ap, g, a) in enumerate(zip(d["ecl_apps"], d["goals"], d["assists"])):
        ax.text(ap + 0.1, i, f"{int(ap)}/9 apps · {int(g)}G {int(a)}A", va="center", fontsize=8, color=DARK)
    ax.axvline(9, color=DARK, ls="--", lw=1)
    ax.set_title("The midfield engine room — Conference League appearances (max 9)\n"
                 "Hezze: ever-present (9/9); Chiquinho a regular (8/9)  [red = highlighted]",
                 fontweight="bold", color=DARK, fontsize=11)
    ax.set_xlabel("Knockout appearances"); ax.set_xlim(0, 11)
    fig.tight_layout(); fig.savefig(os.path.join(C.OUT, "06_midfield_engine.png")); plt.close(fig)


def chart_goal_timing():
    d = q("goal_timing")
    colors = [GOLD if "late" in w else RED for w in d["window"]]
    fig, ax = plt.subplots(figsize=(8, 4.4))
    bars = ax.bar(d["window"], d["goals"], color=colors); _labels(ax, bars)
    ax.set_title("When Olympiacos scored (all European goals)", fontweight="bold", color=DARK)
    ax.set_ylabel("Goals"); ax.set_xlabel("Minute")
    fig.tight_layout(); fig.savefig(os.path.join(C.OUT, "07_goal_timing.png")); plt.close(fig)


def chart_countries():
    d = q("opponents_by_country").sort_values("matches")
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.barh(d["opponent_country"], d["matches"], color=RED)
    for i, (mt, cl) in enumerate(zip(d["matches"], d["clubs"])):
        ax.text(mt + 0.05, i, f"{int(mt)} matches · {int(cl)} club(s)", va="center", fontsize=8, color=DARK)
    ax.set_title("A continent-wide run: opponents faced across Europe", fontweight="bold", color=DARK)
    ax.set_xlabel("Matches"); ax.set_xlim(0, d["matches"].max() + 1.5)
    fig.tight_layout(); fig.savefig(os.path.join(C.OUT, "08_opponents_across_europe.png")); plt.close(fig)


def chart_group_highs_lows():
    d = M[(M["competition"] == "UEFA Europa League") & (M["stage"] == "Group stage")].copy().reset_index(drop=True)
    gd = d["ol_gf"] - d["ol_ga"]
    colors = [WIN if r == "W" else DRAW if r == "D" else LOSS for r in d["result"]]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    bars = ax.bar(range(len(d)), gd, color=colors)
    for i, (gf, ga) in enumerate(zip(d["ol_gf"], d["ol_ga"])):
        ax.text(i, (gd[i]) + (0.1 if gd[i] >= 0 else -0.3), f"{gf}-{ga}", ha="center", fontsize=9, color=DARK)
    ax.set_xticks(range(len(d)))
    ax.set_xticklabels([f"{v[0]} {o[:10]}" for o, v in zip(d["opponent"], d["venue"])], rotation=30, ha="right", fontsize=8)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_title("Act 1 — the rollercoaster group stage (beat holders West Ham; 0-5 at Freiburg)",
                 fontweight="bold", color=DARK, fontsize=11)
    ax.set_ylabel("Goal difference")
    fig.tight_layout(); fig.savefig(os.path.join(C.OUT, "09_group_stage_highs_lows.png")); plt.close(fig)


def run():
    chart_timeline(); chart_manager_eras(); chart_road(); chart_contributors()
    chart_elkaabi(); chart_midfield_engine(); chart_goal_timing(); chart_countries()
    chart_group_highs_lows()
    print("Saved charts -> outputs/01..09")


if __name__ == "__main__":
    run()
