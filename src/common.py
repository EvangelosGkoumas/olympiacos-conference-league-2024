"""Shared paths, Wikipedia fetch + wikitext helpers for the Olympiacos project."""
import os, re, urllib.request, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
PROC = os.path.join(ROOT, "data", "processed")
OUT = os.path.join(ROOT, "outputs")
for d in (RAW, PROC, OUT):
    os.makedirs(d, exist_ok=True)

WIKI_SEASON = "2023–24 Olympiacos F.C. season"   # note: en-dash

# El Kaabi was the Conference League's top scorer (Golden Boot) — used as a correctness gate.
KNOWN = dict(elkaabi_ecl_goals=11)

UA = {"User-Agent": "Mozilla/5.0 (compatible; olympiacos-ecl-portfolio/1.0)"}

# country code -> readable name (for "opponents beaten across Europe")
COUNTRY = {
    "HUN": "Hungary", "ISR": "Israel", "TUR": "Türkiye", "ENG": "England", "ITA": "Italy",
    "CZE": "Czechia", "AUT": "Austria", "FRA": "France", "GER": "Germany", "POR": "Portugal",
    "ESP": "Spain", "NED": "Netherlands", "BEL": "Belgium", "CYP": "Cyprus", "SVK": "Slovakia",
    "BUL": "Bulgaria", "ROU": "Romania", "SRB": "Serbia", "GRE": "Greece", "SCO": "Scotland",
    "UKR": "Ukraine", "POL": "Poland", "CRO": "Croatia", "SUI": "Switzerland", "DEN": "Denmark",
    "NOR": "Norway", "SWE": "Sweden", "KAZ": "Kazakhstan", "AZE": "Azerbaijan", "SVN": "Slovenia",
}


def http_get(url, cache_name):
    path = os.path.join(RAW, cache_name)
    if os.path.exists(path):
        return open(path, encoding="utf-8").read()
    txt = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode("utf-8", "ignore")
    open(path, "w", encoding="utf-8").write(txt)
    return txt


def wiki_raw(title, cache_name):
    url = f"https://en.wikipedia.org/w/index.php?title={urllib.parse.quote(title)}&action=raw"
    return http_get(url, cache_name)


def extract_templates(text, name):
    """All top-level {{name ...}} templates with balanced braces (positions found on original text)."""
    out = []
    for m in re.finditer(re.escape("{{" + name), text, re.IGNORECASE):
        i = m.start(); depth = 0; j = i
        while j < len(text):
            if text[j:j + 2] == "{{": depth += 1; j += 2
            elif text[j:j + 2] == "}}": depth -= 1; j += 2
            else: j += 1
            if depth == 0: break
        out.append((i, text[i:j]))
    return out


def split_params(t):
    inner = t[2:-2]; parts = []; depth = 0; cur = ""; k = 0
    while k < len(inner):
        if inner[k:k + 2] in ("{{", "[["): depth += 1; cur += inner[k:k + 2]; k += 2
        elif inner[k:k + 2] in ("}}", "]]"): depth -= 1; cur += inner[k:k + 2]; k += 2
        elif inner[k] == "|" and depth == 0: parts.append(cur); cur = ""; k += 1
        else: cur += inner[k]; k += 1
    parts.append(cur)
    d = {}
    for p in parts[1:]:
        if "=" in p:
            key, _, val = p.partition("="); d[key.strip()] = val.strip()
    return d


def clean_name(s):
    s = re.sub(r"\{\{[^}]*\}\}", "", s)
    s = re.sub(r"\[\[([^\]|]*\|)?([^\]]*)\]\]", r"\2", s)
    return re.sub(r"<[^>]+>", "", s).strip()


def norm_token(s):
    return re.sub(r"[^a-z0-9]", "", clean_name(s).lower())


def country_code(team_field):
    """First 3-letter flag code in a team field, e.g. '{{fb|HUN}} Ferencvaros' -> 'HUN'."""
    m = re.search(r"\b([A-Z]{3})\b", re.sub(r"\[\[[^\]]*\]\]", "", team_field))
    return m.group(1) if m else ""


def headings(wt):
    """Return [(pos, level, text)] for every == heading == in the wikitext."""
    out = []
    for m in re.finditer(r"^(=+)\s*(.*?)\s*=+\s*$", wt, re.M):
        out.append((m.start(), len(m.group(1)), m.group(2).strip()))
    return out
