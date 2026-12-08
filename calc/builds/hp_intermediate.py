"""High Priest Quadrille intermediário (Hell 15): mecânica do hp_quadrille (Heal smite x Lex Aeterna, Mochi) com as regras
do Champion intermediário: tudo +7, sem grade/Star Potential/asas, sem cartas e pets de MVP."""
import copy, json, os
from calc.builds import hp_quadrille as _hp

NAME = "hp_intermediate"
TITLE = "High Priest Quadrille intermediário (Hell 15)"
with open(os.path.join(os.path.dirname(__file__), "data", "hp_intermediate.json"), encoding="utf-8") as _f:
    DATA = json.load(_f)
LEVELS = sorted(int(L) for L in DATA["levels"])
DEFAULT_LEVEL = 367


def build(L=DEFAULT_LEVEL):
    b = copy.deepcopy(DATA["build"])
    lv = DATA["levels"][str(min(LEVELS, key=lambda x: abs(x - L)))]
    b["skills"] = dict(lv["skills"]); b["stats"] = dict(lv["stats"]); b["L"] = L
    return b


def evaluate(g, L=DEFAULT_LEVEL, quick=False, b=None):
    return _hp.evaluate(g, L, quick, b or build(L))


def data_ids(g, L=DEFAULT_LEVEL):
    return _ids(g, build(L))


def _ids(g, b):
    ids = set()
    for it in b["gear"].values():
        if not it: continue
        ids.add(("ITEMS", it["id"]))
        for c in it.get("cards", []): ids.add(("CARDS", c))
        if it.get("trait"): ids.add(("PURPLE_TRAITS", it["trait"]))
    for c in b["album"]: ids.add(("CARDS", c))
    for s in b["skills"]: ids.add(("SKILLS", s))
    for p in b["pacts"]: ids.add(("PACTS", p))
    for d in b["dishes"]: ids.add(("RECIPES", d))
    if b.get("pet"): ids.add(("PETS", b["pet"]))
    ids.add(("CLASSES", b["job"][0]))
    return ids
