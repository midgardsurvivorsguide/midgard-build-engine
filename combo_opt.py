"""Optimizer for the Champion combo build: bleed_opt's coordinate descent with combo_model.dps."""
import sys, json, math, copy, itertools
sys.path.insert(0, r"<project>\builds\model")
import bleed_opt as bo
import combo_model as cm
from bleed_model import I, emperiums

bo.dps = cm.dps
bo.USEFUL |= {"basic_dmg", "weak_bonus", "count", "aspd", "double"}


def cands(slot):
    t = bo.ITEM_SLOT[slot]; out = []
    for k, d in I.items():
        if d.get("slot") != t or d.get("soul_of") or d.get("fixed"): continue
        if t == "weapon" and not (d.get("class") == "acolyte" and (d.get("weapon_type") == "knuckle" or "knuckle" in k or k == "hurricane_fury")): continue
        if d.get("class") not in (None, "acolyte"): continue
        if d.get("job") and not set(d["job"]) & {"monk", "champion"}: continue
        if not bo.useful(d): continue
        out.append(k)
    return out


bo.CANDS = {s: cands(s) for s in bo.ITEM_SLOT if s != "offhand"}
bo.ITEM_SLOT = {k: v for k, v in bo.ITEM_SLOT.items() if k != "offhand"}
bo.PACTS = ["blood", "agony", "grace", "affinity", "might", "frenzy", "twin", "solitude", "venom", "ashes"]
KEYS = ["chain", "finish", "iron", "spirits", "signum", "blessing", "agi_up", "ce"]


def realloc(b, budget, fixed_vit=53, chunk=5):
    b["lv"] = {k: 5 for k in KEYS}; b["lv"]["triple"] = 5
    b["run"] = dict(str=0, agi=0, vit=fixed_vit, int=0, dex=0, luk=0)
    spent = sum(b["lv"].values()) + fixed_vit + 5 + 5  # Steel Body 5 (survival) + Judgment of Asgard 5 (evolves Signum)
    if b.get("plag"): b["lv"]["plag"] = 5; spent += 5
    keys = [("lv", k) for k in KEYS + (["plag"] if b.get("plag") else [])] + [("run", s) for s in ("str", "agi", "dex", "luk")]
    while spent + chunk <= budget:
        cur = math.log(cm.dps(b)); best, g0 = None, -1
        for a, k in keys:
            b[a][k] += chunk; g = math.log(cm.dps(b)) - cur; b[a][k] -= chunk
            if g > g0: best, g0 = (a, k), g
        b[best[0]][best[1]] += chunk; spent += chunk
    return b


bo.realloc = realloc

if __name__ == "__main__":
    L = int(sys.argv[1]) if len(sys.argv) > 1 else 530
    marks = int(sys.argv[2]) if len(sys.argv) > 2 else 14
    boons = int(sys.argv[3]) if len(sys.argv) > 3 else 11
    b = cm.start(L, marks, boons)
    b = bo.opt(b, L=L, rounds=3)
    s = bo.summary(b); s["detail"] = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in cm.dps(b, True).items()}
    print(json.dumps(s, indent=1, default=str))
    json.dump(s, open(rf"<project>\builds\model\combo_{L}_{marks}_{boons}.json", "w"), indent=1, default=str)
