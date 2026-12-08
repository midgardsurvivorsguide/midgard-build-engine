import sys, math, copy, itertools, json
sys.path.insert(0, r"<home>\AppData\Local\Temp\claude\1224b3864cac2da5\e2b42803-8d04-432d-8def-8f279efc09bb\scratchpad")
from ninja_model import *

R10 = 1 + REFINE * 10  # x2.5


def piece(base, slots=3, refine=True):
    k = TIER[slots] * (R10 if refine else 1)
    return {a: v * k for a, v in base.items()}


CARDS = {  # damage-relevant cards by type (flat, not scaled by tier/refine)
    "weapon": {"randgris_fallen": {"dmg": .2, "crit_dmg": .2}, "thanatos": {"dmg": .15, "crit_dmg": .25},
               "lord_of_death": {"dmg": .2}, "vanberk": {"dmg": .04, "vs_boss": .1}, "strouf": {"dmg": .12, "crit": .05}},
    "garment": {"kraken": {"dmg": .18}, "fallen_bishop": {"dmg": .15}, "shecil": {"crit_dmg": .15},
                "necromancer": {"double_cast": .05}, "dark_lord": {}},
    "shoes": {"eddga": {"dmg": .1}, "high_orc": {"dmg": .1}},
    "acc": {"smokie": {"double_cast": .05}, "orc_shaman": {"skill_dmg": .06, "double_cast": .04},
            "tha_odium": {"dmg": .06, "skill_dmg": .06}, "beholder_master": {"skill_dmg": .08, "haste": .04},
            "banshee_master": {"haste": .06, "skill_dmg": .05}, "alarm": {"double_cast": .04}},
    "head": {"katrinn": {"count": 1}, "dark_priest": {"skill_dmg": .09, "double_cast": .05}, "moonlight": {"skill_dmg": .18}},
    "armor": {"angeling": {"count": 1}, "satan_morroc": {"skill_dmg": .2}, "isis": {"dmg": .06, "double_cast": .03}},
    "mvp": {"randgris_fallen": {"dmg": .2, "crit_dmg": .2}, "thanatos": {"dmg": .15, "crit_dmg": .25},
            "satan_morroc": {"skill_dmg": .2}, "moonlight": {"skill_dmg": .18}, "mistress": {"haste": .15},
            "kraken": {"dmg": .18}, "lord_of_death": {"dmg": .2}},
}


def gear(variant):
    """Returns (mods, card_slots list[(type, n, k)], pot_lines main, pot offhand lines, share)."""
    v = dict(dict(mid="eye_patch", low="mustache", acc2="megingjard", main="venom", off=True, trait="echo"), **variant)
    mods = {}
    share = .5 + .34 * lv_mult(v.get("lhm", 0), 5) if v["off"] and v.get("lhm", 0) else .5
    slots = []
    # main hand
    if v["main"] == "venom":
        add(mods, piece({"dmg": .14})); add(mods, {"dmg": .5 + .15, "grade_mult": .2}); slots.append(("weapon", 4, 1))
    elif v["main"] == "giant_wheel":  # Legendary huuma, two-handed x1.5, 0+2
        add(mods, {"dmg": (.25 * R10 + .5 + .15) * 1.5, "grade_mult": .2 * 1.5, "mirror_extra": 1}); slots.append(("weapon", 2, 1)); v["off"] = False
    off = {}
    if v["off"]:
        add(off, piece({"dmg": .14})); add(off, {"dmg": .65, "grade_mult": .2}); slots.append(("offhand", 4, 1))
    # head: Ribbon 3+1 +10 S, 4 head cards
    add(mods, piece({"skill_dmg": .05})); add(mods, {"grade_haste": .1}); slots.append(("head", 4, 1))
    # mid face
    if v["mid"] == "eye_patch":
        add(mods, piece({"str_pct": .06, "crit_dmg": .05}, refine=False)); slots.append(("head", 4, 1))
    elif v["mid"] == "ifrit_eye":
        add(mods, {"vs_mvp": .3, "tower_dmg": .02, "str_pct": .08}); slots.append(("head", 2, 1))
    elif v["mid"] == "monocle":
        add(mods, piece({"luk_pct": .06, "vs_mvp": .05}, refine=False)); slots.append(("head", 4, 1))
    # low face (no cards)
    low = {"angel_kiss": {"all_pct": .06}, "mustache": piece({"tower_dmg": .012, "str_pct": .03}, refine=False),
           "pipe": piece({"all_pct": .03}, refine=False), "fish": piece({"vs_mvp": .08, "agi_pct": .04}, refine=False)}[v["low"]]
    add(mods, low)
    # armor / garment / shoes (3+1 +10 S)
    add(mods, piece({"skill_dmg": .06, "haste": .03})); slots.append(("armor", 4, 1))
    add(mods, piece({"skill_dmg": .06})); slots.append(("garment", 4, 1))
    add(mods, piece({"skill_dmg": .05})); slots.append(("shoes", 4, 1))
    # accessories: Glacial Heart (Unique, 0+2) + acc2
    slots.append(("acc", 2, 1))
    if v["acc2"] == "megingjard":
        add(mods, {"dmg": .25 * R10}); slots.append(("acc", 2, 1)); v["thor"] = True
    elif v["acc2"] == "critical_ring":
        add(mods, {"crit": .12 * R10, "crit_dmg": .5 * (1 + REFINE * 10 / 3), "dmg": .08 * R10}); slots.append(("acc", 2, 1))
    elif v["acc2"] == "earring":
        add(mods, piece({"skill_dmg": .08})); slots.append(("acc", 4, 1))
    # Hel Sword Wings +10, 2 MVP cards x1.3
    add(mods, {"dmg": .45, "haste": .3, "count": 1}); slots.append(("mvp", 2, 1.3))
    # traits on 3+1 normal pieces (main, off x share, head, mid, armor, garment, shoes)
    n_tr = 5 + (1 if v["mid"] != "ifrit_eye" else 0) + (1 if v["main"] == "venom" else 0)
    tr = {"echo": {"double_cast": .06}, "hunter": {"vs_boss": .1}}[v["trait"]]
    add(mods, tr, n_tr);
    if v["off"]: add(off, tr)
    mods["__off"] = off
    n_pot = 3 * (1 + 1 + 1 + 1 + 1 + 1 + 1 + 1 + 1 + 1)  # main, head, mid, low, armor, garment, shoes, acc1, acc2, wings
    return mods, slots, n_pot, (3 if v["off"] else 0), share, v


def fill_cards(b, slots, album=3):
    picks = []
    for typ, n, k in slots + [("album", album, 1)]:
        tgt = b.setdefault("off", {}) if typ == "offhand" else b["mods"]
        for _ in range(n):
            pool = CARDS["weapon"] if typ == "offhand" else CARDS[typ] if typ != "album" else {**CARDS["head"], **CARDS["armor"]}
            cur = math.log(dps(b)); best, g0 = None, -9
            for cid, d in pool.items():
                add(tgt, d, k); g = math.log(dps(b)) - cur; add(tgt, d, -k)
                if g > g0: best, g0 = cid, g
            add(tgt, pool[best], k); picks.append((typ, best))
    return picks


EXTRAS = {
    "pet": {"dark_lord": {"skill_dmg": .1, "double_cast": .08}, "fallen_bishop": {"skill_dmg": .06, "vs_boss": .12},
            "gloom": {"dmg": .06, "vs_boss": .1}, "isis": {"crit_dmg": .25}, "knight_of_windstorm": {"weak_bonus": .2},
            "randgris_fallen": {"dmg": .1, "crit_dmg": .1}, "lord_of_death": {"dmg": .05, "crit_dmg": .2}},
    "dish": {"twin_skewer": {"double_cast": .1}, "hwergelmir_tonic": {"skill_dmg": .08, "haste": .06, "area": .06},
             "lucky_soup": {"crit": .04, "crit_dmg": .15}},
}


def build(variant, pacts, plag, level, marks, perm=None):
    mods, slots, n_pot, n_off, share, v = gear(variant)
    off = mods.pop("__off")
    b = dict(mods=mods, off=off, pacts=pacts, plag=plag, marks=marks, freeze_up=.97, broken_up=.3,
             lv=dict(shuriken=1, aura=1, training=5, mastery=5, plag=5 if plag else 0, lhm=5),
             run={}, base=perm or dict(str=5, luk=19, dex=5, agi=3, int=1, vit=1))
    if not v.get("thor"): b["no_thor"] = True
    # pet + dishes (greedy, dishes pick 3 distinct)
    budget = int(3 * level)
    base_lv = dict(b["lv"]); prev_lv, prev_run = dict(base_lv), {}
    for it in range(3):
        bb = copy.deepcopy(b); bb["lv"], bb["run"] = dict(prev_lv), dict(prev_run)
        picks_c = fill_cards(bb, slots)
        best_pet, bv = None, -1
        for p, d in EXTRAS["pet"].items():
            add(bb["mods"], d); val = dps(bb); add(bb["mods"], d, -1)
            if val > bv: best_pet, bv = p, val
        pet = best_pet; add(bb["mods"], EXTRAS["pet"][pet])
        for d in EXTRAS["dish"].values(): add(bb["mods"], d)
        bb, pot = pot_greedy(bb, n_pot, n_off, share)
        bb["lv"], bb["run"] = dict(base_lv), {}
        bb = allocate(bb, budget)
        prev_lv, prev_run = dict(bb["lv"]), dict(bb["run"])
        final = bb
    return final, picks_c, pet, pot


if __name__ == "__main__":
    L = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    marks = int(sys.argv[2]) if len(sys.argv) > 2 else 15
    res = {}
    for pacts in [("obsession", "affinity", "grace"), ("obsession", "affinity", "devotion"), ("obsession", "grace", "devotion"),
                  ("affinity", "grace", "devotion")]:
        for plag in ["signum", "wp"]:
            f, cards, pet, pot = build({}, list(pacts), plag, L, marks)
            res[(pacts, plag)] = dps(f)
            print(pacts, plag, "%.3e" % dps(f), pet)
    best = max(res, key=res.get)
    print("BEST", best)
