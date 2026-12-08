"""Take the best build, re-split levels at 550 / 565 / 580, and write heal_final.json for the site plus a plain report."""
import sys, json, copy
sys.path.insert(0, r"<project>\builds\model")
import heal_model as hm, heal_opt as ho

src = sys.argv[1]
b0 = json.load(open(src))["build"]
LEVELS = [550, 565, 580]
levels = {}
for L in LEVELS:
    b = copy.deepcopy(b0)
    if L != b["L"]:
        ho.realloc(b, L, list(b["skills"].keys()), chunk=4)
    ho.refine_levels(b)
    r = dict(score=hm.smooth_score(hm.state(b)))
    surv = hm.survival(b)
    levels[str(L)] = dict(emperiums=r["score"], skills=b["skills"], stats=b["stats"], hits_to_die=surv["hits_to_die"])
    if L == 565: mid = b
    print(L, round(r["score"], 2), b["skills"], b["stats"], "hits to die %.2f" % surv["hits_to_die"]); sys.stdout.flush()

g = {}
for s, it in mid["gear"].items():
    if not it: continue
    d = hm.I[it["id"]]
    g[s] = dict(id=it["id"], cards=it.get("cards", []), trait=it.get("trait"), lines=[l["k"] for l in (it.get("pot") or {}).get("lines", [])],
                refine=it.get("refine", 0) if "refine" in d or d.get("wings") else 0, grade=it.get("grade", 0) if it.get("grade") else 0,
                legendary=bool(d.get("legendary")))
sk = mid["skills"]
order = sorted([k for k in sk if hm.SK[k]["type"] != "passive"], key=lambda k: -sk[k]) + [k for k in sk if hm.SK[k]["type"] == "passive"]
shown = lambda k, lv: lv + 9 if hm.SK[k].get("evolved") else lv
lim = {k: max(shown(k, levels[str(L)]["skills"].get(k, 0)) for L in LEVELS) for k in sk}
prio = [dict(kind="skill", id=k, limit=lim[k], ban=hm.SK[k]["type"] == "passive" or k == "increase_agi") for k in order]
a = int(round(ho.ALLSTAT_PER_LEVEL * 565))
for s in ("str", "agi", "luk"):
    prio.append(dict(kind="stat", id=s, limit=max(levels[str(L)]["stats"][s] for L in LEVELS), ban=True))
prio.append(dict(kind="stat", id="dex", limit=0, ban=False))
POOLS = ["holy_light", "ruwach", "asura_strike", "critical_explosion", "investigate", "chain_crush", "triple_attack", "chain_combo", "combo_finish",
         "iron_hand", "call_spirits"]
NAMES = {"holy_light": "Holy Light", "ruwach": "Ruwach", "asura_strike": "Asura Strike", "critical_explosion": "Critical Explosion",
         "investigate": "Occult Impaction", "chain_crush": "Chain Crush Combo", "triple_attack": "Raging Trifecta Blow", "chain_combo": "Raging Quadruple Blow",
         "combo_finish": "Raging Thrust", "iron_hand": "Iron Fists", "call_spirits": "Summon Spirit Sphere"}
bans = ["VIT", "INT"] + [NAMES[k] for k in POOLS if k not in sk]
legs = sum(1 for it in mid["gear"].values() if it and hm.I[it["id"]].get("legendary"))
out = dict(gear=g, album=mid["album"], pet=mid["pet"], dishes=mid["dishes"], pacts=mid["pacts"], plag=mid.get("plag", "meltdown"),
           run_pacts=mid.get("run_pacts", ["grace", "vengeance", "overload"]), run_dishes=mid.get("run_dishes", ["hwergelmir_tonic", "lutie_pancake", "immortal_stew"]),
           levels=levels, level_cols=LEVELS, skill_order=order, stat_order=["str", "agi", "luk", "dex", "vit", "int"], priority=prio, bans=bans,
           legend_count=legs, build=mid)
json.dump(out, open(hm.ROOT + r"\heal_final.json", "w", encoding="utf-8"), indent=1, default=str)
print("bans", bans); print("priority", prio)
