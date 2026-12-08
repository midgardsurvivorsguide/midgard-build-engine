"""Optimizer for the Heal-proc Champion (heal_model). Gear/cards/traits/potentials by coordinate descent on the analytic steady DPS
(fast), then levels, pacts, pet, dishes and skill set on the full 60 s festival simulation. All gear is obtainable: epic [4] (3+1 socket),
legendary [2] (+2 sockets), refine +10, grade S, Star Potential lines (perfect tier 3), Hel wings +10 with 2 MVP cards, legend cap 7."""
import sys, json, math, copy, itertools, random
sys.path.insert(0, r"<project>\builds\model")
sys.path.insert(0, r"<project>\esqueminhas")
import heal_model as hm
import heal_rank1 as r1
from heal_model import I, C, G

MVP = {c["id"] for c in json.load(open(r"<project>\esqueminhas\catalog_base.json",
                                        encoding="utf-8"))["cards"] if c.get("mvp")}
MVP = {k for k in C if k in MVP}
STEPS_PER_LEVEL = 2.5      # ESTIMATE: level-up steps per level (rank-1 sheet ~1360 at Nv 544; your Champion ~1070-1200 at Nv 427)
ALLSTAT_PER_LEVEL = .03    # ESTIMATE: legendary choices give +1 to every stat
LEG_CAP, UNI_CAP = 7, 1
CARD_TYPE = {"weapon": "weapon", "head": "head", "mid": "head", "armor": "armor", "garment": "garment", "shoes": "shoes", "shield": "shield",
             "acc1": "acc", "acc2": "acc"}
SLOTS = ["weapon", "head", "mid", "low", "armor", "garment", "shoes", "shield", "acc1", "acc2"]
USEFUL = {"dmg", "aspd", "basic_dmg", "crit", "crit_dmg", "all_pct", "str_pct", "agi_pct", "dex_pct", "luk_pct", "vs_mvp", "count", "grade_mult",
          "buff_power", "heal_power", "proc_power", "proc_chance", "proc_dmg", "vs_boss", "double", "poison_hit", "poison_cap", "poison_amp",
          "melee_hits", "haste", "lg_heal", "judgment", "melt", "aura_blade", "skill_dmg"}
LINES = ["stats", "dmg", "boss", "basic", "proc", "crit_dmg", "heal", "haste"]
TRAITS = list(G["PURPLE_TRAITS"].keys())
WEAPONS = ["club", "mace", "morning_star", "chain", "stunner", "mjolnir", "quadrille", "hurricane_fury", "kaiser_knuckle", "berserk_knuckle", "bishop_bible"]


def useful_def(d):
    keys = list((d.get("mods") or {}).keys()) + list((d.get("effects") or {}).keys())
    return any(k in USEFUL for k in keys) or d.get("proc") or d.get("face")


def card_useful(c):
    d = C[c]
    return any(k in USEFUL for k in list((d.get("mods") or {})) + list((d.get("effects") or {}))) or (d.get("proc") or {}).get("skill") in ("heal", "envenom")


POOL = {t: [c for c, d in C.items() if d.get("type") == t and card_useful(c)] for t in set(CARD_TYPE.values())}
POOL["wings"] = [c for c in MVP if card_useful(c)]
ALBUM_POOL = sorted({c for c in C if card_useful(c)})


def cands(slot):
    t = {"acc1": "acc", "acc2": "acc"}.get(slot, slot)
    if slot == "weapon": return WEAPONS
    out = []
    for k, d in I.items():
        if d.get("slot") != t or d.get("soul_of") or d.get("fixed") or d.get("wings"): continue
        if d.get("class") not in (None, "acolyte") and not d.get("face"): continue
        if d.get("job") and "champion" not in d["job"]: continue
        if useful_def(d) or not d.get("legendary"): out.append(k)
    return out


SOULS = [None] + [k for k, d in I.items() if d.get("soul_of") and useful_def(I[d["soul_of"]])
                  and (I[d["soul_of"]].get("slot") != "weapon" or d["soul_of"] in WEAPONS)
                  and I[d["soul_of"]].get("class") in (None, "acolyte") and (not I[d["soul_of"]].get("job") or "champion" in I[d["soul_of"]]["job"])]
PETS = list(G["PETS"].keys())
DISHES = list(G["RECIPES"].keys())
PACTS = list(G["PACTS"].keys())


def new_item(slot, iid):
    d = I[iid]
    if slot == "wings": return r1.it("sword_wings", [], slots=0, extra=1, refine=10, grade=0, hel=True)
    if slot == "soul": return r1.it(iid, [], slots=0, extra=0, refine=0, grade=0)
    if d.get("face") and slot == "low": return r1.it(iid, [], slots=0, extra=0, refine=0, grade=0)
    if d.get("legendary"): return r1.it(iid, [], slots=0, extra=2, refine=10, grade=5)
    return r1.it(iid, [], slots=3, extra=1, refine=10 if "refine" in d else 0, grade=5 if d["slot"] in ("weapon",) or d["slot"] in G["GEAR_GRADES"] else 0)


def nsock(it):
    return 0 if I[it["id"]].get("soul_of") else int(it.get("slots", 0)) + int(it.get("extra_slots", 0)) + (1 if I[it["id"]].get("wings") and it.get("refine", 0) >= 5 else 0)


def legal(b):
    g = [it for it in b["gear"].values() if it]
    legs = sum(1 for it in g if I[it["id"]].get("legendary"))
    uni = sum(1 for it in g if I[it["id"]].get("unique"))
    ids = [it["id"] for it in g]
    weapon2h = b["gear"].get("weapon") and G["WEAPON_KINDS"].get(b["gear"]["weapon"]["id"]) in G["TWO_HANDED_KINDS"]
    if weapon2h and b["gear"].get("shield"): return False
    soul = b["gear"].get("soul")
    if soul and I[soul["id"]]["soul_of"] in ids: return False
    return legs <= LEG_CAP and uni <= UNI_CAP


def proxy(b):
    if not legal(b): return 0.0
    st = hm.state(b)
    d = hm.steady_dps(st)
    return d["heal"] + d["basic"]


def sim(b, n=1):
    if not legal(b): return 0.0
    random.seed(7)
    return hm.smooth_score(hm.state(b))


def fill(b, slot, f=proxy):
    it = b["gear"][slot]; n = nsock(it)
    pool = POOL["wings"] if slot == "wings" else POOL.get(CARD_TYPE.get(slot), [])
    if I[it["id"]].get("face") and slot == "mid": pool = POOL["head"]
    keep_cards = list(it["cards"]); it["cards"] = []
    if pool and n:
        for _ in range(n):
            best = max(pool, key=lambda c: (it["cards"].append(c), f(b), it["cards"].pop())[1]); it["cards"].append(best)
    if slot not in ("low", "wings", "soul") and not I[it["id"]].get("legendary") and int(it.get("slots", 0)) >= 1:
        it["trait"] = max(TRAITS, key=lambda t: (it.__setitem__("trait", t), f(b))[1])
    if slot != "soul":  # wings get Star Potential too
        it["pot"] = {"tier": 3, "lines": []}
        for _ in range(3):
            best = max(LINES, key=lambda k: (it["pot"]["lines"].append(dict(k=k, t=3, p=True)), f(b), it["pot"]["lines"].pop())[1])
            it["pot"]["lines"].append(dict(k=best, t=3, p=True))


def budget(L):
    return int(STEPS_PER_LEVEL * L)


SKILL_COST_EXTRA = {"signum_crucis_x": 5}   # Signum 1..5 then evolve, EX starts at 1


def spent(b):
    s = sum(lv + SKILL_COST_EXTRA.get(k, 0) for k, lv in b["skills"].items())
    a = b.get("allstat", 0)
    s += sum(max(0, b["stats"][k] - b["base"].get(k, 0) - a) for k in b["stats"])
    return s


def realloc(b, L, keys_skills, chunk=8, f=None, stats=("str", "agi", "dex", "luk")):
    """Greedy level split on the festival sim. Skills start at 1 (Judgment 5, Spirits 5 for the 5 spheres)."""
    f = f or sim
    b["L"] = L
    a = int(round(ALLSTAT_PER_LEVEL * L)); b["allstat"] = a
    b["skills"] = {k: 1 for k in keys_skills}
    if "divine_judgment" in b["skills"]: b["skills"]["divine_judgment"] = 5
    if "call_spirits" in b["skills"]: b["skills"]["call_spirits"] = 5
    b["stats"] = {k: b["base"].get(k, 0) + a for k in ("str", "agi", "vit", "int", "dex", "luk")}
    B = budget(L)
    keys = [("skills", k) for k in keys_skills if k not in ("divine_judgment",)] + [("stats", s) for s in stats]
    while spent(b) + chunk <= B:
        cur = f(b); best, g0 = None, -1e9
        for grp, k in keys:
            b[grp][k] += chunk; g = f(b) - cur; b[grp][k] -= chunk
            if g > g0: best, g0 = (grp, k), g
        b[best[0]][best[1]] += chunk
    return b


def opt_gear(b, rounds=2, log=print):
    for r in range(rounds):
        for slot in SLOTS:
            best = None
            for iid in cands(slot):
                keepg = copy.deepcopy(b["gear"].get(slot))
                b["gear"][slot] = new_item(slot, iid)
                if not legal(b): b["gear"][slot] = keepg; continue
                if slot == "weapon" and iid == "mastering": pass
                fill(b, slot); v = proxy(b)
                if best is None or v > best[0]: best = (v, copy.deepcopy(b["gear"][slot]))
                b["gear"][slot] = keepg
            b["gear"][slot] = best[1]
        fill(b, "wings")
        best = None
        for s in SOULS:
            keep = b["gear"].get("soul")
            b["gear"]["soul"] = new_item("soul", s) if s else None
            v = proxy(b)
            if best is None or v > best[0]: best = (v, b["gear"]["soul"])
            b["gear"]["soul"] = keep
        b["gear"]["soul"] = best[1]
        b["album"] = []
        for _ in range(4):
            b["album"].append(max([c for c in ALBUM_POOL if c not in b["album"]], key=lambda c: (b["album"].append(c), proxy(b), b["album"].pop())[1]))
        log("  gear round %d: proxy %.3e  sim %.2f" % (r, proxy(b), sim(b)))
    return b


def opt_discrete(b, log=print, top=12):
    b["pet"] = max(PETS, key=lambda p: (b.__setitem__("pet", p), sim(b))[1])
    combos = list(itertools.combinations(DISHES, 3))
    scored = sorted(combos, key=lambda d: -(b.__setitem__("dishes", list(d)), proxy(b))[1])[:top]
    b["dishes"] = list(max(scored, key=lambda d: (b.__setitem__("dishes", list(d)), sim(b))[1]))
    combos = list(itertools.combinations(PACTS, 3))
    scored = sorted(combos, key=lambda p: -(b.__setitem__("pacts", list(p)), proxy(b))[1])[:top * 3]
    b["pacts"] = list(max(scored, key=lambda p: (b.__setitem__("pacts", list(p)), sim(b))[1]))
    log("  pet %s dishes %s pacts %s: sim %.2f" % (b["pet"], b["dishes"], b["pacts"], sim(b)))
    return b


def summary(b):
    st = hm.state(b)
    return dict(score=sim(b, n=3), gear={s: (it["id"], it["cards"], it.get("trait"), [l["k"] for l in (it.get("pot") or {}).get("lines", [])]) for s, it in b["gear"].items() if it},
                album=b["album"], pet=b["pet"], dishes=b["dishes"], pacts=b["pacts"], plag=b.get("plag"), skills=b["skills"], stats=b["stats"], L=b["L"],
                eff={k: round(v) for k, v in st["eff"].items()}, dmg_mult=round(st["dmg_mult"]), crit_dmg=round(st["crit_dmg"], 2),
                power=round(st["power"], 1), count=st["extra"], proc_more=round(st["proc_more"], 2), signum=round(st["signum"], 1), melt=round(st["melt"], 1),
                steel=round(st["steel"], 2), signum_cd=round(st["signum_cd"], 2))


def refine_levels(b, steps=(16, 8, 4, 2), f=None, stats=("str", "agi", "dex", "luk"), log=None):
    """Pairwise transfers: move n levels from one key to another while it improves (never worse than the start)."""
    f = f or sim
    keys = [("skills", k) for k in b["skills"] if k not in ("divine_judgment", "iron_hand", "call_spirits")] + [("stats", s) for s in stats]
    cur = f(b)
    for n in steps:
        improved = True
        while improved:
            improved = False
            for (ga, ka) in keys:
                floor = 1 if ga == "skills" else b["base"].get(ka, 0) + b.get("allstat", 0)
                if b[ga][ka] - n < floor: continue
                for (gb, kb) in keys:
                    if (ga, ka) == (gb, kb): continue
                    b[ga][ka] -= n; b[gb][kb] += n
                    v = f(b)
                    if v > cur + 1e-4:
                        cur = v; improved = True
                        if log: log("   move %d %s -> %s: %.3f" % (n, ka, kb, v))
                        break
                    b[ga][ka] += n; b[gb][kb] -= n
                if improved: break
    return b
