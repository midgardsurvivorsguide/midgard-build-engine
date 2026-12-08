"""Coordinate-descent optimizer for the Kagerou bleed build (uses bleed_model.dps)."""
import sys, json, math, copy, itertools, collections
sys.path.insert(0, r"<project>\builds\model")
import bleed_model as bm
from bleed_model import I, C, dps, friend, emperiums

MVP = {c["id"] for c in json.load(open(r"<project>\esqueminhas\catalog_base.json",
                                        encoding="utf-8"))["cards"] if c.get("mvp")}
MVP = {k for k in C if k in MVP or k.replace("_card", "") in {m.replace("_card", "") for m in MVP}}
SLOT_TYPE = {"weapon": "weapon", "offhand": "weapon", "head": "head", "mid": "head", "armor": "armor", "garment": "garment",
             "shoes": "shoes", "acc1": "acc", "acc2": "acc"}
ITEM_SLOT = {"weapon": "weapon", "offhand": "weapon", "head": "head", "mid": "mid", "low": "low", "armor": "armor",
             "garment": "garment", "shoes": "shoes", "acc1": "acc", "acc2": "acc"}
USEFUL = {"dmg", "aspd", "basic_dmg", "crit", "crit_dmg", "all_pct", "str_pct", "agi_pct", "dex_pct", "luk_pct", "vs_mvp", "count",
          "grade_mult", "bleed_hit", "bleed_power", "bleed_dmg", "buff_power", "vs_boss", "double", "poison_hit", "poison_cap",
          "poison_amp", "poison_stack", "burn_hit", "mirror_extra", "weak_bonus", "u_shatter", "weak_bonus"}


def useful(d):
    return any(k in USEFUL for k in list((d.get("mods") or {}).keys()) + list((d.get("effects") or {}).keys())) or d.get("face")


def cands(slot):
    t = ITEM_SLOT[slot]; out = []
    for k, d in I.items():
        if d.get("slot") != t or d.get("soul_of") or d.get("fixed"): continue
        if t == "weapon" and not (d.get("class") == "ninja" and d.get("weapon_type") == "dagger"): continue
        if d.get("class") not in (None, "ninja"): continue
        if not useful(d): continue
        out.append(k)
    return out


CANDS = {s: cands(s) for s in ITEM_SLOT}
POOL = {t: [c for c, d in C.items() if d.get("type") == t and any(k in USEFUL for k in list((d.get("mods") or {})) + list((d.get("effects") or {})))]
        for t in set(SLOT_TYPE.values())}
POOL["wings"] = [c for c in C if c in MVP and any(k in USEFUL for k in list((C[c].get("mods") or {})) + list((C[c].get("effects") or {})))]
ALBUM_POOL = sorted(set(sum(POOL.values(), [])))
LINES = ["stats", "dmg", "boss", "basic", "dot", "crit_dmg"]
TRAITS = ["serrated", "hunter", "venom"]
SOULS = [None] + [k for k, d in I.items() if d.get("soul_of") and useful(I[d["soul_of"]])]
PETS = list(bm.G["PETS"].keys())
DISHES = [k for k, v in bm.G["RECIPES"].items() if any(x in USEFUL for x in list((v.get("mods") or {})) + list((v.get("effects") or {}))) or k == "steamed_tongue"]
PACTS = ["blood", "agony", "grace", "twin", "might", "frenzy", "venom", "affinity", "ashes", "vengeance", "glacial", "elements", "echo", "overload"]


def legend_ok(b):
    legs = sum(1 for g in b["gear"].values() if g and I[g["item"]].get("legendary")) + (1 if b.get("soul") else 0)
    uni = sum(1 for g in b["gear"].values() if g and I[g["item"]].get("unique"))
    soul_item = I[b["soul"]]["soul_of"] if b.get("soul") else None
    dup = soul_item is not None and any(g and g["item"] == soul_item for g in b["gear"].values())
    return legs <= b.get("leg_cap", 7) and uni <= 1 and not dup


def val(b):
    return dps(b) if legend_ok(b) else 0.0


def sockets(slot, iid):
    d = I[iid]
    if slot == "low": return 0
    if slot == "wings": return 2
    return 2 if d.get("legendary") else 4


def has_trait(slot, iid):
    return slot not in ("low", "wings") and not I[iid].get("legendary")


def fill(b, slot):
    g = b["gear"][slot]; n = sockets(slot, g["item"])
    pool = POOL["wings"] if slot == "wings" else POOL.get(SLOT_TYPE.get(slot), [])
    g["cards"] = []
    if not pool: n = 0
    for _ in range(n):
        best = max(pool, key=lambda c: (g["cards"].append(c), val(b), g["cards"].pop())[1]); g["cards"].append(best)
    g["trait"] = max(TRAITS, key=lambda t: (g.__setitem__("trait", t), val(b))[1]) if has_trait(slot, g["item"]) else None
    g["pot"] = []
    for _ in range(3):
        best = max(LINES, key=lambda p: (g["pot"].append(p), val(b), g["pot"].pop())[1]); g["pot"].append(best)


def realloc(b, budget, fixed_vit=53, chunk=5):
    """Greedy level-up allocation: 3 picks per level split between skills and run stats."""
    b["lv"] = dict(mirror=10, lhm=10, signum=10 if b["lv"].get("signum") else 0, aura=10, rhm=1)
    b["run"] = dict(str=0, agi=0, vit=fixed_vit, int=0, dex=0, luk=0)
    spent = sum(b["lv"].values()) + fixed_vit + 8  # 8 = First Aid 4, Cicada 3, Ninja Mastery 1 (survival, kept)
    keys = [("lv", k) for k in b["lv"] if k != "rhm" and b["lv"][k]] + [("run", s) for s in ("str", "agi", "dex", "luk")]
    while spent + chunk <= budget:
        cur = math.log(dps(b)); best, g0 = None, -1
        for a, k in keys:
            b[a][k] += chunk; g = math.log(dps(b)) - cur; b[a][k] -= chunk
            if g > g0: best, g0 = (a, k), g
        b[best[0]][best[1]] += chunk; spent += chunk
    return b


def opt(b, L=530, rounds=3, fix_pacts=None, log=print):
    for r in range(rounds):
        for slot in ITEM_SLOT:
            best = None
            for iid in CANDS[slot]:
                keepg = copy.deepcopy(b["gear"][slot])
                b["gear"][slot] = dict(item=iid, cards=[], pot=[], trait=None, slots=0 if I[iid].get("legendary") else 3)
                if not legend_ok(b): b["gear"][slot] = keepg; continue
                fill(b, slot); v = val(b)
                if best is None or v > best[0]: best = (v, copy.deepcopy(b["gear"][slot]))
                b["gear"][slot] = keepg
            b["gear"][slot] = best[1]
        fill(b, "wings")
        b["soul"] = max(SOULS, key=lambda s: (b.__setitem__("soul", s), val(b))[1])
        b["album"] = []
        for _ in range(4):
            b["album"].append(max([c for c in ALBUM_POOL if c not in b["album"]], key=lambda c: (b["album"].append(c), val(b), b["album"].pop())[1]))
        b["pet"] = [max(PETS, key=lambda p: (b.__setitem__("pet", [p]), val(b))[1])]
        b["dishes"] = list(max(itertools.combinations(DISHES, 3), key=lambda d: (b.__setitem__("dishes", list(d)), val(b))[1]))
        if fix_pacts is None:
            b["pacts"] = list(max(itertools.combinations(PACTS, 3), key=lambda p: (b.__setitem__("pacts", list(p)), val(b))[1]))
        realloc(b, 3 * L)
        log("round %d: %.3e  (%.2f Emperiums)" % (r, val(b), emperiums(val(b) * 60)))
    return b


def summary(b):
    d = dps(b, True)
    return dict(gear={s: (g["item"], g["cards"], g.get("trait"), g["pot"]) for s, g in b["gear"].items()}, soul=b["soul"], album=b["album"],
                pet=b["pet"], dishes=b["dishes"], pacts=b["pacts"], lv=b["lv"], run=b["run"],
                detail={k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items()})


if __name__ == "__main__":
    f = friend()
    base = val(f)
    print("friend %.3e %.2f" % (base, emperiums(base * 60)))
    g = realloc(copy.deepcopy(f), 3 * 530)
    print("friend gear, re-allocated levels: x%.3f" % (val(g) / base), g["lv"], g["run"])
    b = opt(copy.deepcopy(f), rounds=4)
    s = summary(b); s["vs_friend"] = val(b) / base
    print(json.dumps(s, indent=1, default=str))
    json.dump(s, open(r"<project>\builds\model\bleed_530.json", "w"), indent=1, default=str)
