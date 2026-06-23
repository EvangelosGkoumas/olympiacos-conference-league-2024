# Data sources & provenance

Free, public data only.

| Layer | Source | What we take |
|---|---|---|
| Match results + goalscorers (every European match) | [Wikipedia — "2023–24 Olympiacos F.C. season"](https://en.wikipedia.org/wiki/2023%E2%80%9324_Olympiacos_F.C._season), raw wikitext `{{football box collapsible}}` + `{{goal}}` | date, competition, round, opponent (+ country), score, scorers & minutes |
| Player goals, assists & appearances | Same page — the "Goalscorers & Assists" and "Appearances" wikitables | per-competition goals, assists, appearances |
| Manager timeline | Same page — managerial history (Martínez → Carvalhal → Mendílibar, 11 Feb 2024) | used to tag each match by manager |

## Accuracy gate
`build_dataset.py` validates Ayoub El Kaabi's **Conference League goals = 11** (he won the
competition's Golden Boot) before writing any output. Aggregate cross-checks: 19 European
matches; Conference League knockout record 7W-0D-2L (the two losses were single legs of ties
that Olympiacos still won on aggregate / penalties).

## Known limitations
- **No event or tracking data** is freely available for the 2023-24 Conference League
  (that comes from paid providers such as Opta / StatsBomb). So there are **no heatmaps**
  and no "key passes / progressive passes / distance covered" metrics here — this is a
  match- and box-score-level analysis. "Assists" is the nearest available creative metric.
- The **Fenerbahçe quarter-final** was 3-3 on aggregate, decided on **penalties**.
- Own goals are attributed as "Own goal" so team goal totals stay consistent with scores.

## Credit
Wikipedia content is licensed CC BY-SA; please credit Wikipedia contributors if reused.
