"""Builds que ainda rodam nos modelos antigos (regras do 0.2.7, números escritos à mão).

Ficam registradas para aparecer no CLI, nos testes e no diff (marcadas LEGADO). Elas NÃO leem as constantes da versão:
um patch não muda o resultado delas. Próximo passo é portar cada uma para o motor, como foi feito com a Quadrille.
"""
import json, os, sys

MODEL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if MODEL not in sys.path: sys.path.insert(0, MODEL)


class Legacy:
    LEGACY = True
    LEVELS = []

    def data_ids(self, g, L=None):
        return set()


class ChampionCombo(Legacy):
    """Champion Berserk Knuckle combo + bleed (combo_model.py). Builds salvas por combo_opt.py."""
    NAME = "champion_combo"; TITLE = "Champion combo + bleed [LEGADO 0.2.7]"
    LEVELS = [425, 515]; DEFAULT_LEVEL = 425
    MARKS, BOONS = 14, 11

    def build(self, L=DEFAULT_LEVEL):
        import combo_model as cm
        L = min(self.LEVELS, key=lambda x: abs(x - L))
        with open(os.path.join(MODEL, "combo_%d_%d_%d.json" % (L, self.MARKS, self.BOONS)), encoding="utf-8") as f:
            d = json.load(f)
        b = cm.start(L, self.MARKS, self.BOONS)
        b["gear"] = {s: dict(item=v[0], cards=v[1], trait=v[2], pot=tuple(v[3]) if v[3] else ()) for s, v in d["gear"].items() if v}
        for k in ("soul", "album", "pet", "dishes", "pacts", "lv", "run"): b[k] = d[k]
        return b

    def evaluate(self, g, L=DEFAULT_LEVEL, quick=False, b=None):
        import combo_model as cm
        d = cm.dps(b or self.build(L), True)
        return dict(emperiums=cm.emperiums(d["dps"] * 60), dps=d["dps"], detail=d, legacy=True)


class KagerouBleed(Legacy):
    """Kagerou bleed do recorde de 117 (bleed_model.friend, calibrado no PDF do recorde real)."""
    NAME = "kagerou_bleed"; TITLE = "Kagerou bleed (recorde 117) [LEGADO 0.2.6/0.2.7]"
    LEVELS = []; DEFAULT_LEVEL = 0

    def build(self, L=None):
        import bleed_model as bm
        return bm.friend()

    def evaluate(self, g, L=None, quick=False, b=None):
        import bleed_model as bm
        d = bm.dps(b or self.build(), True)
        return dict(emperiums=bm.emperiums(d["dps"] * 60), dps=d["dps"], detail=d, legacy=True)


class KagerouBleed122(KagerouBleed):
    """Rank 1 Ninja do servidor: 122 Emperiums (0.2.7). bleed_model.record122, ficha em records/kagerou_122/RECORD.md."""
    NAME = "kagerou_bleed_122"; TITLE = "Kagerou bleed (recorde 122, rank 1 Ninja) [LEGADO 0.2.7]"

    def build(self, L=None):
        import bleed_model as bm
        return bm.record122()


champion_combo = ChampionCombo()
kagerou_bleed = KagerouBleed()
kagerou_bleed_122 = KagerouBleed122()
