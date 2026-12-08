"""High-Priest Quadrille do Mochi: procs de Heal (lg_heal) + Lex Aeterna marcado a cada 4 golpes via Aspersio."""
import copy, json, os
from calc.engine.player import state
from calc.engine.festival import smooth_score, festival, run
from calc.engine.survival import survival

NAME = "hp_quadrille"
TITLE = "High-Priest Quadrille (Heal smite x Lex Aeterna, build do Mochi)"
with open(os.path.join(os.path.dirname(__file__), "data", "hp_quadrille.json"), encoding="utf-8") as _f:
    DATA = json.load(_f)
LEVELS = sorted(int(L) for L in DATA["levels"])
DEFAULT_LEVEL = 555


def build(L=DEFAULT_LEVEL):
    """A build no formato do save no nível L (usa o split de skills/atributos salvo mais próximo)."""
    b = copy.deepcopy(DATA["build"])
    near = min(LEVELS, key=lambda x: abs(x - L))
    lv = DATA["levels"][str(near)]
    b["skills"] = dict(lv["skills"]); b["stats"] = dict(lv["stats"]); b["L"] = L
    return b


def evaluate(g, L=DEFAULT_LEVEL, quick=False, b=None):
    b = b or build(L)
    st = state(g, b)
    if quick:
        return dict(emperiums=festival(g, st)["score"], st=st)
    det = festival(g, st, detail=True)
    return dict(emperiums=smooth_score(g, st), raw=det["score"], parts=det["parts"], st=st,
                survival=survival(g, st, b))


def data_ids(g, L=DEFAULT_LEVEL):
    """(tabela, id) que a build usa, para o diff de patch."""
    b = build(L); ids = set()
    for it in b["gear"].values():
        if not it: continue
        ids.add(("ITEMS", it["id"]))
        for c in it.get("cards", []): ids.add(("CARDS", c))
        if it.get("trait"): ids.add(("PURPLE_TRAITS", it["trait"]))
        for l in (it.get("pot") or {}).get("lines", []): ids.add(("POTENTIAL_LINES", l["k"]))
        soul = g.G["ITEMS"].get(it["id"], {}).get("soul_of")
        if soul: ids.add(("ITEMS", soul))
    for c in b["album"]: ids.add(("CARDS", c))
    for s in b["skills"]: ids.add(("SKILLS", s))
    for p in b["pacts"]: ids.add(("PACTS", p))
    for d in b["dishes"]: ids.add(("RECIPES", d))
    if b.get("pet"): ids.add(("PETS", b["pet"]))
    ids.add(("CLASSES", b["job"][0]))
    for god in b["acct"].get("gods", []): ids.add(("ALTARS", god))
    for u in b["acct"].get("upgrades", {}): ids.add(("UPGRADES", u))
    return ids
