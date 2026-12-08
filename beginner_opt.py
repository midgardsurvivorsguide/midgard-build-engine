"""Beginner Kagerou kit: no MVP cards, no Legendary/Unique/souls, no Sword Wings, Star Potential Epic (purple) at most.
Phases follow what a new account has unlocked (pacts open by beating Danger N)."""
import json, copy, math, itertools, sys
import bleed_model as bm
import bleed_opt as bo
from bleed_opt import I, C, dps, friend, fill, realloc, legend_ok, ITEM_SLOT, summary

TIER = int(sys.argv[1]) if len(sys.argv) > 1 else 2      # 1 = Rare (blue), 2 = Epic (purple)


def line(name, tier=None):
    p = bm.PL[name]; v = p["vals"][(tier or TIER) - 1]
    if p.get("fx"):
        return {}, {k: v for k in p["fx"]}
    key = {"stats": "all_pct", "dmg": "dmg", "basic": "basic_dmg", "crit_dmg": "crit_dmg", "skill": "skill_dmg",
           "haste": "haste", "hp": "max_hp_pct", "proc": "proc_dmg"}[name]
    return {key: v}, {}


bm.line = line
for slot in ITEM_SLOT:
    bo.CANDS[slot] = [i for i in bo.CANDS[slot] if not I[i].get("legendary") and not I[i].get("unique")]
NONMVP = lambda c: c not in bo.MVP
for t in list(bo.POOL):
    bo.POOL[t] = [c for c in bo.POOL[t] if NONMVP(c)]
bo.POOL["wings"] = []
bo.ALBUM_POOL = [c for c in bo.ALBUM_POOL if NONMVP(c)]
bo.SOULS = [None]
bo.TRAITS = ["serrated", "hunter", "venom"]

PACT_OPEN = {k: (v.get("unlock") or 0) for k, v in bm.G["PACTS"].items()}
ALL_PACTS = list(bo.PACTS)
MVP_PET = lambda p: (p + "_card") in bo.MVP
PET_SETS = {"any": list(bo.PETS), "nonmvp": [p for p in bo.PETS if not MVP_PET(p)]}


def beginner(level, danger, marks=0, boons=0, valk=0, freyja=0, dishes=("desert_scorpions", "mastela_wine", "steamed_tongue")):
    b = friend()
    b["gear"].pop("wings", None)
    b["soul"] = None
    b.update(marks=marks, boons=boons, altar_risk=.2 * valk, altar_mods={"crit": .08 * freyja, "crit_dmg": .15 * freyja},
             doom=True, dishes=list(dishes), pet=["mistress"])
    b["album"] = []
    for s in ITEM_SLOT:
        b["gear"][s] = dict(item=bo.CANDS[s][0], cards=[], pot=[], trait=None, slots=3)
    allowed = [p for p in ALL_PACTS if PACT_OPEN.get(p, 99) <= danger]
    return b, allowed


POOL0 = {t: list(v) for t, v in bo.POOL.items()}; ALB0 = list(bo.ALBUM_POOL)


def restrict(cards):
    for t in POOL0: bo.POOL[t] = [c for c in POOL0[t] if cards is None or c in cards]
    bo.ALBUM_POOL = [c for c in ALB0 if cards is None or c in cards]


def solve(level, danger, rounds=3, pets="any", cards=None, **kw):
    restrict(cards)
    b, allowed = beginner(level, danger, **kw)
    bo.PACTS = allowed
    b["pacts"] = list(allowed[:3])
    realloc(b, 3 * level)
    for r in range(rounds):
        for slot in ITEM_SLOT:
            best = None
            for iid in bo.CANDS[slot]:
                keep = copy.deepcopy(b["gear"][slot])
                b["gear"][slot] = dict(item=iid, cards=[], pot=[], trait=None, slots=3)
                fill(b, slot); v = bo.val(b)
                if best is None or v > best[0]: best = (v, copy.deepcopy(b["gear"][slot]))
                b["gear"][slot] = keep
            b["gear"][slot] = best[1]
        b["album"] = []
        for _ in range(4):
            b["album"].append(max([c for c in bo.ALBUM_POOL if c not in b["album"]], key=lambda c: (b["album"].append(c), bo.val(b), b["album"].pop())[1]))
        best = (-1, None, None)
        for p in itertools.combinations(allowed, 3):
            for pet in PET_SETS[pets]:
                b["pacts"], b["pet"] = list(p), [pet]; v = bo.val(b)
                if v > best[0]: best = (v, list(p), [pet])
        b["pacts"], b["pet"] = best[1], best[2]
        realloc(b, 3 * level)
    return b


if __name__ == "__main__":
    out = {}
    import card_sources as cs
    EARLY_MAPS = ["prontera", "culvert", "payon", "pay_cave", "byalan", "turtle", "pyramid", "anthell"]
    early_cards = cs.available(EARLY_MAPS)
    print("early cards available:", sorted(early_cards & set(sum(POOL0.values(), []))))
    for name, level, danger, kw in [("early", 150, 4, dict(cards=early_cards, dishes=("rice_cake", "steamed_tongue", "mastela_wine"))),
                                    ("mid", 250, 15, {}),
                                    ("hell15", 350, 29, dict(marks=8, boons=4, valk=3, freyja=3))]:
        b = solve(level, danger, **kw)
        nb = solve(level, danger, pets="nonmvp", **kw)
        s = summary(b); s["level"] = level; s["danger"] = danger
        s["nonmvp_pet"] = nb["pet"]; s["nonmvp_pet_ratio"] = bo.val(nb) / bo.val(b)
        out[name] = s
        print("   best non-MVP pet:", nb["pet"], "x%.3f" % (bo.val(nb) / bo.val(b)), "pacts", nb["pacts"])
        print("==", name, "lv", level, "danger", danger, "pacts", b["pacts"], "pet", b["pet"], "album", b["album"])
        for sl, g in b["gear"].items():
            if g: print("  ", sl, g["item"], g["cards"], g.get("trait"), g["pot"])
        print("   lv", b["lv"], "run", b["run"], flush=True)
    json.dump(out, open("beginner_kits_t%d.json" % TIER, "w"), indent=1, default=str)
