"""Emperium optimizer for any class, on the same engine and Build Lab rules as the site (2026-12-02).

    py -3.14 calc/optimize.py <class> [--start state.json] [--out out.json] [--lv 565] [--rounds 3] [--quick]

Score = web.simulate's Emperiums (default options: 40 min dark-path account estimate, 60 s Emperium Festival,
pet phases averaged). Every state it tries is legal in the Build Lab (planner.js rules ported below):
fitsSlot / weaponAllowed / classAllowed, legendary and unique caps (towerTop 100), soul pairing, natural slots,
extra sockets, card kinds (wings: MVP cards only), traits (tier = natural slots), 3 potential lines Perfect.
Fixed (house rules): Wings of Hel +10, every refinable piece +10 grade S, every potential line Perfect.
Level-up points: LV_PTS per level after the first (the reference Emperium builds: Champion 1510 at Lv 565,
High Priest 1499 at Lv 555 -> 2.69); skills cap MAX_SKILLS + job extra actives, passives MAX_PASSIVES + job + trans + Sage's 2.
Search: coordinate descent (gear piece, cards, trait, potentials, album, pacts, dishes, pet, plagiarism, skill set),
then a point-transfer climb between skills and stats; repeated `rounds` times. Results are local optima of a
deterministic simulation (fixed seeds): treat them as the engine's best guess, to be checked in game.
"""
import copy, json, os, sys, time, argparse, hashlib

HERE = os.path.dirname(os.path.abspath(__file__)); MODEL = os.path.dirname(HERE)
sys.path.insert(0, MODEL)
from calc import web                                                      # noqa: E402

D = json.load(open(os.path.join(MODEL, "site", "planner", "data.json"), encoding="utf-8"))
R = D["rules"]; IT = D["items"]; CA = D["cards"]
LV_PTS = 2.69
BASE = {"str": 2, "agi": 2, "vit": 3, "int": 4, "dex": 2, "luk": 26}
ACCT = {"marks": 17, "boons": 12, "gods": {"freyja": 6, "emperium": 6, "niflheim": 3, "odin": 5, "loki": 5, "thor": 2, "yggdrasil": 1, "valkyrie": 2},
        "upFull": True, "stew": 40000}
STATS = ["str", "agi", "vit", "int", "dex", "luk"]
SLOTS = ["weapon", "shield", "head", "mid", "low", "armor", "garment", "shoes", "acc1", "acc2", "soul", "wings"]


# ---------------- planner.js rules ----------------
def cls_of(cid): return next(c for c in D["classes"] if c["id"] == cid)
def kind(slot): return "acc" if slot in ("acc1", "acc2") else slot
def weapon_ok(c, it):
    if it.get("job") and c["job"] not in it["job"]: return False
    if it.get("nj") and c["job"] in it["nj"]: return False
    if it.get("cls") == c["base"] or c["base"] in (it.get("also") or []): return True
    return it.get("wk") in c["kinds"]
def class_ok(c, it):
    if it.get("job") and c.get("job") and c["job"] not in it["job"]: return False
    if it.get("cls") and it["cls"] != c["base"] and c["base"] not in (it.get("also") or []): return False
    return True
def offhand_ok(it): return bool(it.get("dg")) or it.get("wk") in R["offhandKinds"]
BAN = set()
def fits(c, gear, slot, iid):
    it = IT.get(iid)
    if not it or iid in BAN or it.get("of") in BAN: return False
    if slot == "weapon": return it["s"] == "weapon" and not it.get("lo") and weapon_ok(c, it)
    if slot == "shield":
        w = gear.get("weapon") and IT[gear["weapon"]["id"]]
        if w and (w.get("th") or w.get("wk") in ("katar", "huuma")): return False
        if it["s"] == "shield": return c["shield"] and class_ok(c, it)
        if it["s"] == "weapon" and c["dual"]: return offhand_ok(it) and weapon_ok(c, it)
        return False
    if slot == "soul":
        if it["s"] != "soul": return False
        src = IT.get(it.get("of"))
        if src and src["s"] == "weapon": return weapon_ok(c, src)
        return class_ok(c, it)
    if slot == "wings": return iid == "hel_wings"
    return it["s"] == kind(slot) and class_ok(c, it)
def is_leg(it): return it["r"] == "l" or (it["r"] == "s" and not it.get("u"))
def is_uni(it): return it["r"] == "u" or (it["r"] == "s" and it.get("u"))
def leg_cap(c, S): return R["legendBase"] + (R["legendRebirth"] if (S["reborn"] or c["no_rebirth"]) else 0) + \
    sum(1 for f, k in R["towerRewards"] if k == "legend" and f <= S["towerTop"])
def legal(c, S):
    n_l = n_u = 0; ids = [g["id"] for g in S["gear"].values() if g]
    for g in S["gear"].values():
        if not g: continue
        it = IT[g["id"]]
        if is_uni(it): n_u += 1
        elif is_leg(it): n_l += 1
        if it.get("of") and it["of"] in ids: return False
    return n_u <= R["uniqueMax"] and n_l <= leg_cap(c, S)
def slotless(it): return it["s"] == "soul" or (it["s"] == "low" and it.get("face"))
def no_roll(it): return it["r"] in ("l", "u") or bool(it.get("wings"))
def nat(it): return it["fs"] if "fs" in it else (0 if it["s"] == "soul" or no_roll(it) else R["naturalSlots"])
def extra_cap(it): return 0 if slotless(it) else (R["socketExtraLegend"] if (is_leg(it) or is_uni(it)) else R["socketExtra"])
def sockets(it, extra, refine):
    if slotless(it): return 0
    return nat(it) + extra + (1 if it.get("wings") and refine >= 5 else 0)
def can_trait(it): return nat(it) >= 1 and not it.get("fixed") and it["r"] not in ("l", "u", "s") and not it.get("wings")
def card_fits(it, cid):
    cd = CA.get(cid)
    if not cd: return False
    if it.get("wings"): return bool(cd.get("mvp"))
    if it.get("face"): return it["s"] == "mid" and cd["t"] == "head"
    return cd["t"] == kind(it["s"])
def refinable(it): return it["s"] != "soul" and not it.get("fixed")
def gradable(it): return it["s"] == "weapon" or it["s"] in D["gearGrades"]


def piece(iid, card=None, trait=None, pots=("stats", "stats", "stats")):
    it = IT[iid]; ref = 10 if refinable(it) else 0; ex = extra_cap(it); n = sockets(it, ex, ref)
    cards = [card] * n if card and card_fits(it, card) else []
    return {"id": iid, "refine": ref, "slots": nat(it), "extra": ex, "grade": 5 if gradable(it) and ref >= 10 else 0, "cards": cards,
            "trait": trait if trait and can_trait(it) else None, "pot": [] if it["s"] == "soul" else [{"k": k, "t": 4} for k in pots]}


# ---------------- skills and points ----------------
SK_TYPE = {}
def sk_type(sid):
    if sid not in SK_TYPE: SK_TYPE[sid] = web.game().G["SKILLS"].get(sid, {}).get("type", "")
    return SK_TYPE[sid]
def caps(c, S):
    G = web.game().G; K = web.game().K
    act = K["MAX_SKILLS"] + K["JOB_EXTRA_SKILLS"]
    pas = K["MAX_PASSIVES"] + K["JOB_EXTRA_PASSIVES"] + (K["TRANS_EXTRA_PASSIVES"] if S["reborn"] and not c["no_rebirth"] else 0) + 2
    return act, pas
# LUK shifts level-up rarity (docs/MECHANICS.md "Level-up points"): more points per level. Empirical fit on real
# Stalker exports 2026-12-02: Haz LUK 201 -> 3.42/lv (Lv 522), Chakra LUK 88 -> 3.07/lv (Lv 668), refs 2.69 at low LUK.
LUK_PTS, LUK_PTS_CAP = 0.0037, 250
def budget(lv, luk=0): return round((LV_PTS + LUK_PTS * min(max(luk, 0), LUK_PTS_CAP)) * (lv - 1))
def used(S): return sum(S["skl"].values()) + sum(S["run"].values())
def skills_ok(c, S):
    act, pas = caps(c, S)
    a = sum(1 for k in S["skl"] if sk_type(k) != "passive"); p = sum(1 for k in S["skl"] if sk_type(k) == "passive")
    own = set(c["own"]); copies = [k for k in S["skl"] if k not in own]
    pc = R["plagAny"] + (R["plagRogue"] if c["rogue"] else 0)
    return a <= act and p <= pas and all(k in S["plag"] for k in copies) and len(S["plag"]) <= pc


# ---------------- scoring ----------------
CACHE = {}; EVALS = [0]; POOL = [None]
def key(S): return hashlib.md5(json.dumps(S, sort_keys=True).encode()).hexdigest()
def _sim(js):
    r = json.loads(web.simulate(js)); return r["emperiums"] if r.get("ok") else -1.0
def score(S):
    k = key(S)
    if k in CACHE: return CACHE[k]
    EVALS[0] += 1
    CACHE[k] = v = _sim(json.dumps(S)); return v
def score_many(Ss):
    """Parallel scores (multiprocessing pool when started with --jobs > 1)."""
    todo = {}
    for S in Ss:
        k = key(S)
        if k not in CACHE and k not in todo: todo[k] = json.dumps(S)
    if todo:
        EVALS[0] += len(todo)
        ks = list(todo); vs = POOL[0].map(_sim, [todo[k] for k in ks], chunksize=1) if POOL[0] and len(ks) > 1 else [_sim(todo[k]) for k in ks]
        CACHE.update(zip(ks, vs))
    return [CACHE[key(S)] for S in Ss]


class Opt:
    def __init__(self, cid, S, log):
        self.c = cls_of(cid); self.S = S; self.best = score(S); self.log = log

    def say(self, what):
        self.log(f"{time.strftime('%H:%M:%S')} {self.best:9.3f}  evals {EVALS[0]:5d}  {what}")

    def ok(self, S): return legal(self.c, S) and skills_ok(self.c, S) and used(S) <= budget(S["lv"], S["run"].get("luk", 0))

    def try_all(self, cands, what):
        """cands: list of states; keep the best if it beats the current one."""
        best, bs = None, self.best
        cands = [T for T in cands if self.ok(T)]
        for T, v in zip(cands, score_many(cands)):
            if v > bs + 1e-6: best, bs = T, v
        if best is not None:
            self.S, self.best = best, bs; self.say(what() if callable(what) else what); return True
        return False

    # ---- gear
    def cur(self, slot): return self.S["gear"].get(slot)
    def card_of(self, g): return g["cards"][0] if g and g.get("cards") else None
    def gear_items(self):
        for slot in SLOTS:
            if slot == "wings": continue
            g = self.cur(slot); cands = []
            for iid in IT:
                if not fits(self.c, self.S["gear"], slot, iid) or (g and g["id"] == iid): continue
                T = copy.deepcopy(self.S)
                old = g or {}
                T["gear"][slot] = piece(iid, self.card_of(old), old.get("trait"), [p["k"] for p in old.get("pot", [])] or ["stats"] * 3)
                if slot == "weapon" and T["gear"].get("shield") and not fits(self.c, T["gear"], "shield", T["gear"]["shield"]["id"]):
                    T["gear"].pop("shield")
                cands.append(T)
            if g:
                T = copy.deepcopy(self.S); T["gear"].pop(slot); cands.append(T)
            self.try_all(cands, lambda: f"gear {slot} -> {(self.S['gear'].get(slot) or {}).get('id')}")

    def gear_cards(self, pool):
        for slot, g in list(self.S["gear"].items()):
            if not g: continue
            it = IT[g["id"]]; n = sockets(it, g.get("extra", 0), g["refine"])
            if not n: continue
            cs = [cid for cid in pool if card_fits(it, cid)]
            cands = []
            for cid in cs:                                     # all sockets one card
                T = copy.deepcopy(self.S); T["gear"][slot]["cards"] = [cid] * n; cands.append(T)
            self.try_all(cands, lambda: f"cards {slot} all -> {self.S['gear'][slot]['cards'][:1]}")
            for i in range(n):                                 # then each socket
                cands = []
                for cid in cs:
                    if len(self.S["gear"][slot]["cards"]) < n: break
                    T = copy.deepcopy(self.S); T["gear"][slot]["cards"][i] = cid; cands.append(T)
                self.try_all(cands, lambda: f"cards {slot}[{i}] -> {self.S['gear'][slot]['cards'][i:i + 1]}")

    def gear_traits(self):
        for slot, g in list(self.S["gear"].items()):
            if not g or not can_trait(IT[g["id"]]): continue
            cands = []
            for tr in D["traits"]:
                T = copy.deepcopy(self.S); T["gear"][slot]["trait"] = tr; cands.append(T)
            self.try_all(cands, lambda: f"trait {slot} -> {self.S['gear'][slot]['trait']}")

    def gear_pots(self):
        keys = list(D["pot"])
        for slot, g in list(self.S["gear"].items()):
            if not g or not g.get("pot"): continue
            cands = []
            for k in keys:
                T = copy.deepcopy(self.S); T["gear"][slot]["pot"] = [{"k": k, "t": 4}] * 3; cands.append(T)
            self.try_all(cands, lambda: f"pots {slot} all -> {self.S['gear'][slot]['pot'][0]['k']}")
            for i in range(3):
                cands = []
                for k in keys:
                    T = copy.deepcopy(self.S); T["gear"][slot]["pot"] = list(T["gear"][slot]["pot"]); T["gear"][slot]["pot"][i] = {"k": k, "t": 4}; cands.append(T)
                self.try_all(cands, lambda: f"pot {slot}[{i}] -> {self.S['gear'][slot]['pot'][i]['k']}")

    # ---- lists
    def list_field(self, field, pool, cap, what):
        for i in range(cap):
            cands = []
            for x in pool:
                if x in self.S[field]: continue
                T = copy.deepcopy(self.S); L = T[field]
                if i < len(L): L[i] = x
                else: L.append(x)
                cands.append(T)
            if i < len(self.S[field]):
                T = copy.deepcopy(self.S); T[field].pop(i); cands.append(T)
            self.try_all(cands, lambda: f"{what}[{i}] -> {self.S[field][i] if i < len(self.S[field]) else '-'}")

    def pet(self):
        cands = []
        for p in D["pets"]:
            if p == self.S["pet"]: continue
            T = copy.deepcopy(self.S); T["pet"] = p; cands.append(T)
        self.try_all(cands, lambda: f"pet -> {self.S['pet']}")

    def plag(self):
        """Copies: Preserve-only copies (not in the skill list) and copies used as skills (skill set step adds those)."""
        pc = R["plagAny"] + (R["plagRogue"] if self.c["rogue"] else 0)
        pool = [k for k in D["plag"] if k not in self.c["own"]]
        for i in range(pc):
            cands = []
            for x in pool:
                if x in self.S["plag"]: continue
                T = copy.deepcopy(self.S); L = T["plag"]
                old = L[i] if i < len(L) else None
                if old in T["skl"]:                            # the replaced copy leaves the skills: its points go to the new one
                    T["skl"][x] = T["skl"].pop(old)
                if i < len(L): L[i] = x
                else: L.append(x)
                cands.append(T)
                if x not in T["skl"]:                          # also as a skill: points from the biggest stat
                    for n in (5, 60, 200):
                        U = copy.deepcopy(T); src = max(STATS, key=lambda k: U["run"][k])
                        if U["run"][src] >= n: U["run"][src] -= n; U["skl"][x] = n; cands.append(U)
            self.try_all(cands, lambda: f"plag[{i}] -> {self.S['plag'][i] if i < len(self.S['plag']) else '-'}")

    # ---- skill set and points
    def skill_set(self):
        pool = list(self.c["own"]) + [k for k in self.S["plag"] if k not in self.c["own"]]
        for s in list(self.S["skl"]):
            if s not in self.S["skl"]: continue
            cands = []
            for x in pool:
                if x in self.S["skl"]: continue
                T = copy.deepcopy(self.S); T["skl"][x] = T["skl"].pop(s); cands.append(T)
            T = copy.deepcopy(self.S); pts = T["skl"].pop(s); T["run"]["dex"] += pts; cands.append(T)       # drop it
            self.try_all(cands, lambda: f"skill {s} -> swap")
        cands = []                                             # add one (points from the biggest holder)
        for x in pool:
            if x in self.S["skl"]: continue
            for frac in (1, 0.1):
                T = copy.deepcopy(self.S); src = max(STATS, key=lambda k: T["run"][k]); n = max(1, int(T["run"][src] * frac) if frac < 1 else 5)
                if T["run"][src] < n: continue
                T["run"][src] -= n; T["skl"][x] = n; cands.append(T)
        self.try_all(cands, "skill add")

    def points(self, steps=(150, 50, 15, 5, 1), iters=12):
        def vars_(S): return [("skl", k) for k in S["skl"]] + [("run", k) for k in STATS]
        def get(S, v): return S[v[0]][v[1]]
        def floor(v): return 1 if v[0] == "skl" else 0
        for step in steps:
            for _ in range(iters):
                V = vars_(self.S); ups, dns = [], []
                for v in V:
                    T = copy.deepcopy(self.S); T[v[0]][v[1]] += step; ups.append((v, T))
                    if get(self.S, v) - step >= floor(v):
                        T = copy.deepcopy(self.S); T[v[0]][v[1]] -= step; dns.append((v, T))
                sc = score_many([T for _, T in ups + dns])
                up = {v: x for (v, _), x in zip(ups, sc[:len(ups)])}; dn = {v: x for (v, _), x in zip(dns, sc[len(ups):])}
                pairs = sorted(((up[a] + dn[b], a, b) for a in V for b in V if a != b and b in dn and up[a] > 0), reverse=True)[:4]
                moved = False
                for _, a, b in pairs:
                    T = copy.deepcopy(self.S); T[a[0]][a[1]] += step; T[b[0]][b[1]] -= step
                    if self.try_all([T], lambda: f"points {step}: {b[1]} -> {a[1]}"): moved = True; break
                if not moved: break

    def ok_pts(self, T, step): return True     # the +step alone is over budget; only the transfer pair is checked by try_all

    def run(self, rounds, quick=False):
        pool = None
        for r in range(rounds):
            self.say(f"== round {r + 1}")
            self.points(steps=(150, 50, 15) if r == 0 else (50, 15, 5, 1))
            self.skill_set(); self.plag()
            self.gear_items()
            if pool is None or r == rounds - 1: pool = self.card_pool(30 if quick else 45)
            self.gear_cards(pool); self.gear_traits(); self.gear_pots()
            self.list_field("album", pool, R["albumBase"] + R["albumUpgrades"], "album")
            self.list_field("pacts", list(D["pacts"]), R["maxPacts"], "pact")
            self.list_field("dishes", list(D["dishes"]), R["chefMax"], "dish")
            self.pet()
        self.points(steps=(15, 5, 1))
        return self.S, self.best

    def card_pool(self, n):
        """Screen every card: its gain as the 4th album card (album takes any kind); keep the best n plus the MVP cards for the wings."""
        gains = []
        T0 = copy.deepcopy(self.S); T0["album"] = T0["album"][:R["albumBase"] + R["albumUpgrades"] - 1]; b0 = score(T0)
        ids = [c for c in CA if c not in T0["album"]]; Ts = []
        for cid in ids:
            T = copy.deepcopy(T0); T["album"].append(cid); Ts.append(T)
        gains = [(v - b0, c) for c, v in zip(ids, score_many(Ts))] + [(99, c) for c in T0["album"]]
        gains.sort(reverse=True)
        keep = [c for _, c in gains[:n]]
        mvp = [c for g_, c in gains if CA[c].get("mvp") and c not in keep][:12]
        self.say(f"card pool: {keep[:10]}...")
        return keep + mvp


def fresh(cid, lv):
    c = cls_of(cid)
    S = {"v": 1, "cls": cid, "name": "", "reborn": True, "towerTop": 100, "gear": {}, "pacts": [], "dishes": [], "chef": 3, "pet": "",
         "album": [], "albumLv": R["albumUpgrades"], "plag": [], "prio": [], "banish": [], "favs": [], "holy": 20, "fill": True,
         "lv": lv, "base": dict(BASE), "run": {k: 0 for k in STATS}, "skl": {}, "acct": copy.deepcopy(ACCT)}
    for slot in SLOTS:
        if slot == "wings": S["gear"]["wings"] = piece("hel_wings"); continue
        for iid in IT:
            if fits(c, S["gear"], slot, iid) and not is_leg(IT[iid]) and not is_uni(IT[iid]):
                S["gear"][slot] = piece(iid); break
    dmg = [k for k in c["own"] if sk_type(k) != "passive" and "damage" in web.game().G["SKILLS"].get(k, {})][:4]
    left = budget(lv)
    for k in dmg: S["skl"][k] = 60
    left -= 60 * len(dmg)
    S["run"]["str"] = left // 3; S["run"]["dex"] = left // 3; S["run"]["luk"] = left - 2 * (left // 3)
    return S


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cls"); ap.add_argument("--start"); ap.add_argument("--out"); ap.add_argument("--lv", type=int, default=565)
    ap.add_argument("--rounds", type=int, default=3); ap.add_argument("--quick", action="store_true"); ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--ban", default="", help="comma-separated item ids the search may not use")
    a = ap.parse_args()
    S = json.load(open(a.start, encoding="utf-8")) if a.start else fresh(a.cls, a.lv)
    S["lv"] = a.lv
    for _ in range(4):                    # fit the points to this level: spare -> DEX (the climb moves them), excess -> scaled down
        bd, us = budget(S["lv"], S["run"].get("luk", 0)), used(S)
        if us == bd: break
        if us < bd: S["run"]["dex"] = S["run"].get("dex", 0) + bd - us; break
        f = bd / us
        S["skl"] = {k: max(1, int(v * f)) for k, v in S["skl"].items()}; S["run"] = {k: int(v * f) for k, v in S["run"].items()}
    BAN.update(x for x in a.ban.split(",") if x)
    for k_ in [k_ for k_, g_ in S["gear"].items() if g_ and (g_["id"] in BAN or IT[g_["id"]].get("of") in BAN)]: S["gear"].pop(k_)
    out = a.out or os.path.join(MODEL, "out_opt", f"{a.cls}.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    logf = open(out.replace(".json", ".log"), "a", encoding="utf-8")
    def log(s): print(s, flush=True); logf.write(s + "\n"); logf.flush()
    if a.jobs > 1:
        import multiprocessing as mp
        POOL[0] = mp.Pool(a.jobs)
    o = Opt(a.cls, S, log); o.say(f"start ({a.cls}, Lv {a.lv}, budget {budget(a.lv, S["run"].get("luk", 0))})")
    def save():
        json.dump({"emperiums": o.best, "state": o.S}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    try:
        o.run(a.rounds, a.quick)
    finally:
        save(); o.say(f"saved {out}")
