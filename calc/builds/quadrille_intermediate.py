"""Quadrille Champion intermediário (Hell 15): gear set 'Quad Intermed H15' (tudo +7, sem grade/Star Potential/asas) do vídeo 0.2.8.
Mesma mecânica da quadrille; só muda a configuração."""
import copy, json, os
from calc.builds import quadrille as _q

NAME = "quadrille_intermediate"
TITLE = "Quadrille Champion intermediário (Hell 15)"
with open(os.path.join(os.path.dirname(__file__), "data", "quadrille_intermediate.json"), encoding="utf-8") as _f:
    DATA = json.load(_f)
LEVELS = sorted(int(L) for L in DATA["levels"])
DEFAULT_LEVEL = 367


def build(L=DEFAULT_LEVEL):
    b = copy.deepcopy(DATA["build"])
    lv = DATA["levels"][str(min(LEVELS, key=lambda x: abs(x - L)))]
    b["skills"] = dict(lv["skills"]); b["stats"] = dict(lv["stats_total"]); b["L"] = L
    return b


def evaluate(g, L=DEFAULT_LEVEL, quick=False, b=None):
    return _q.evaluate(g, L, quick, b or build(L))


def data_ids(g, L=DEFAULT_LEVEL):
    b = build(L); ids = set()
    for it in b["gear"].values():
        if not it: continue
        ids.add(("ITEMS", it["id"]))
        for c in it.get("cards", []): ids.add(("CARDS", c))
        if it.get("trait"): ids.add(("PURPLE_TRAITS", it["trait"]))
    for c in b["album"]: ids.add(("CARDS", c))
    for s in b["skills"]: ids.add(("SKILLS", s))
    for p in b["pacts"]: ids.add(("PACTS", p))
    for d in b["dishes"]: ids.add(("RECIPES", d))
    ids.add(("PETS", b["pet"]))
    return ids
