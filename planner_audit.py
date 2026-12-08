"""Planner audit: an independent reference of the build totals, written from the game's own code
(Equipment._base_mods / item_mods / mods / effects / active_sets / harmony_mods, Player.recompute) on the GAME data
(game_src/data_0215.json), and random test builds. Writes site/planner/_audit.json for the browser comparison."""
import json, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, "game_src", "data_0215.json"), encoding="utf-8"))["game_data"]
PL = json.load(open(os.path.join(HERE, "site", "planner", "data.json"), encoding="utf-8"))
I, C = G["ITEMS"], G["CARDS"]


def add(o, k, v):
    o[k] = o.get(k, 0.0) + v


def idef(g):
    return I["sword_wings"] if g["id"] == "hel_wings" else I[g["id"]]


def weapon_level(id_, d):
    if "wlv" in d: return int(d["wlv"])
    if d.get("legendary"): return 4
    rank = int(d.get("rank", 1))
    if rank <= 1:
        for oid, o in I.items():
            if o["slot"] == "weapon" and o.get("class", "") == d.get("class", ""):
                return 1 if oid == id_ else 2
    return min(4, rank + 1)


def refine_safe(g):
    d = idef(g)
    t = G["REFINE_RATES"]["w%d" % weapon_level(g["id"], d)] if d["slot"] == "weapon" else G["REFINE_RATES"]["armor"]
    s = 0
    while s < len(t) and t[s] >= 1.0: s += 1
    return s


def weapon_kind(id_):
    if id_ in G["WEAPON_KINDS"]: return G["WEAPON_KINDS"][id_]
    if id_.startswith("huuma"): return "huuma"
    return "gun" if I.get(id_, {}).get("class") == "gunslinger" else ""


def two_hands(g):
    d = idef(g)
    return d["slot"] == "weapon" and weapon_kind(g["id"]) in G["TWO_HANDED_KINDS"]


def slotless(g):
    d = idef(g)
    return (d["slot"] == "low" and d.get("face")) or "soul_of" in d


def nat(g):
    d = idef(g)
    if "fixed_slots" in d: return int(d["fixed_slots"])
    if "soul_of" in d or d.get("legendary") or d.get("wings"): return 0   # Equipment.make(id, 0) for legendaries, uniques, Tower wings
    return 3   # Epic items always counted with 3 slots (site rule)


def wing_fx(r):
    fx = {}; cap = (2 if r >= 1 else 0) + (2 if r >= 4 else 0) + (5 if r >= 10 else 0)
    if cap: fx["wing_stat_cap"] = float(cap)
    if r >= 2: fx["wing_stun"] = 1.0
    if r >= 3: fx["wing_card"] = 0.3 if r >= 8 else 0.15
    if r >= 5: fx["wing_ymir"] = 0.5
    if r >= 6: fx["wing_break_cd"] = 0.3
    if r >= 7: fx["wing_fill"] = 0.25
    if r >= 9: fx["wing_broken"] = 0.2
    return fx


def pot_val(k, t):  # Potential.value: tiers 1..3, 4 = legendary + perfect
    vals = G["POTENTIAL_LINES"][k]["vals"]; i = min(t, 3) - 1
    if t >= 4: i += 1
    return float(vals[min(i, len(vals) - 1)])


def grade(g):
    d = idef(g)
    if not (d["slot"] == "weapon" or d["slot"] in G["GEAR_GRADES"]): return 0
    return int(g.get("grade", 0)) if int(g.get("refine", 0)) >= G["GRADE_MIN_REFINE"] else 0


def refinable(g):
    d = idef(g)
    return "soul_of" not in d and not d.get("fixed")


def item_mods(g):
    d = idef(g); r = int(g.get("refine", 0)) if refinable(g) else 0
    out = {}
    mult = G["ITEM_TIERS"][max(0, min(3, nat(g)))]["mult"]
    grow = 1.0 + G["REFINE_STAT_STEP"] * r if "refine" in d else 1.0
    hel = g["id"] == "hel_wings"
    for k, v in d.get("mods", {}).items():
        v = float(v) * mult
        if hel and v > 0 and k not in G["HEL_WINGS_KEEP"]: v *= G["HEL_WINGS_MULT"]
        add(out, k, v * grow if v > 0 else v)
    for k, v in d.get("refine", {}).items(): add(out, k, float(v) * r)
    if d["slot"] == "weapon" and r - refine_safe(g) > 0: add(out, "dmg", G["REFINE_OVER_DMG"] * (r - refine_safe(g)))
    for l in g.get("pot") or []:
        if l and l.get("k") and G["POTENTIAL_LINES"][l["k"]].get("mod"): add(out, G["POTENTIAL_LINES"][l["k"]]["mod"], pot_val(l["k"], l.get("t", 1)))
    if two_hands(g):
        for k in out:
            if out[k] > 0: out[k] *= 1 + G["TWO_HANDED_BONUS"]
    gr = grade(g)
    if gr and d["slot"] == "weapon": add(out, "grade_mult", G["WEAPON_GRADES"][gr]["dmg"])
    elif gr:
        gg = G["GEAR_GRADES"][d["slot"]]
        for k in gg["keys"]: add(out, k, gg["vals"][gr])
    ck = 1.0 + (wing_fx(r).get("wing_card", 0.0) if d.get("wings") else 0.0)
    for c in g.get("cards") or []:
        if not c: continue
        for k, v in C[c]["mods"].items(): add(out, k, v * ck if v > 0 else v)
    return out


def offhand_share(S, d):
    """equipment.gd::offhand_mult: OFFHAND_SHARE + Left Hand Mastery; offhand_full items count whole."""
    if d.get("offhand_full"): return 1.0
    lv = int((S.get("skl") or {}).get("left_hand_mastery") or 0)
    if not lv: return G["OFFHAND_SHARE"]
    sk, top = G["SKILLS"]["left_hand_mastery"], G["MAX_SKILL_LEVEL"]
    full, half, over = G["OVERLEVEL_FULL"], G["OVERLEVEL_HALF"], max(0, lv - top)
    steps = min(over, full) + max(0, min(over, half) - full) * .5 + max(0, over - half) * .25
    return G["OFFHAND_SHARE"] + (sk["offhand"] + sk["per_level"]["offhand"] * (min(lv, top) - 1)) * (1 + G["OVERLEVEL_STEP"] * G["OVERLEVEL_BUFF_K"] * steps)


def build_totals(S, cls):
    gear = S["gear"]; mods, fx = {}, {}
    soul_open = S.get("reborn") or cls.get("no_rebirth")
    have = {g["id"] for g in gear.values()} | {"sword_wings" for g in gear.values() if g["id"] == "hel_wings"}
    for slot, g in gear.items():
        d = idef(g)
        m = item_mods(g)
        share = offhand_share(S, d) if slot == "shield" and d["slot"] == "weapon" else 1.0
        for k, v in m.items(): add(mods, k, v * share)
        src = I.get(d["soul_of"], {}) if "soul_of" in d else d
        efx = dict(src.get("effects", {})) if ("soul_of" not in d or soul_open) else {}
        if d.get("wings"):
            for k, v in wing_fx(int(g.get("refine", 0))).items(): efx[k] = efx.get(k, 0.0) + v
        for k, v in efx.items(): add(fx, k, v)
        if g.get("trait") and nat(g) >= 1 and not d.get("legendary") and not d.get("wings") and not d.get("fixed"):
            for k, arr in G["PURPLE_TRAITS"][g["trait"]]["fx"].items(): add(fx, k, arr[max(1, min(3, nat(g))) - 1])
        pk = 1 + G["TWO_HANDED_BONUS"] if two_hands(g) else 1.0
        for l in g.get("pot") or []:
            if l and l.get("k"):
                for e in G["POTENTIAL_LINES"][l["k"]].get("fx") or []: add(fx, e, pot_val(l["k"], l.get("t", 1)) * pk)
    # harmony
    pieces = [(k, gear[k]) for k in G["HARMONY_SLOTS"] if k in gear and idef(gear[k])["slot"] != "weapon" and idef(gear[k])["slot"] in G["GEAR_GRADES"] and not (idef(gear[k])["slot"] == "low" and idef(gear[k]).get("face"))]
    lv = min(grade(g) for _, g in pieces) if len(pieces) >= G["HARMONY_MIN_PIECES"] else 0
    if lv > 0:
        share = G["HARMONY_SHARE"][min(lv, len(G["HARMONY_SHARE"]) - 1)]
        for _, g in pieces:
            if grade(g) > 0:
                gg = G["GEAR_GRADES"][idef(g)["slot"]]
                for k in gg["keys"]: add(mods, k, gg["vals"][grade(g)] * share)
    # cards in play
    album = (S.get("album") or [])[: G["BASE_CARD_SLOTS"] + int(S.get("albumLv", 0))]
    sockets = [c for g in gear.values() for c in (g.get("cards") or []) if c]
    for sid, st in G["SETS"].items():
        parts = []
        if "more" in st:
            worn = sum(1 for i in st["items"] + st["more"] if i in have)
            if worn >= 2: parts.append((st.get("mods", {}), st.get("effects", {})))
            if worn >= 4: parts.append((st.get("full_mods", {}), st.get("full_effects", {})))
        elif all(i in have for i in st.get("items", [])) and all(c in sockets + album for c in st.get("cards", [])):
            parts.append((st.get("mods", {}), st.get("effects", {})))
        for m, e in parts:
            for k, v in m.items(): add(mods, k, v)
            for k, v in e.items(): add(fx, k, v)
    for p in S.get("pacts") or []:
        for k, v in G["PACTS"][p].get("mods", {}).items(): add(mods, k, v)
        for k, v in G["PACTS"][p].get("effects", {}).items(): add(fx, k, v)
    top = int(S.get("towerTop", 0))
    power = sum(1 for f, kind in G["TOWER_REWARDS"].items() if kind == "power" and int(f) <= top) * G["TOWER_POWER"]
    add(mods, "dmg", power); add(mods, "max_hp_pct", power)
    tens = min(top, G["TOWER_GEAR_TOP"]) / G["TOWER_TIER_FLOORS"]
    add(mods, "dmg", mods.get("tower_dmg", 0.0) * tens); add(mods, "max_hp_pct", mods.get("tower_hp", 0.0) * tens)
    jb = cls.get("jbT") if (S.get("reborn") and cls.get("jbT")) else cls.get("jb")
    if jb: add(mods, "dmg", jb["dmg"]); add(mods, "max_hp_pct", jb["hp"])
    for c in album:
        for k, v in C[c]["mods"].items(): add(mods, k, v)
    if S.get("pet"):
        for k, v in G["PETS"][S["pet"]].get("mods", {}).items(): add(mods, k, v)
        for k, v in G["PETS"][S["pet"]].get("effects", {}).items(): add(fx, k, v)
    for dsh in (S.get("dishes") or [])[: int(S.get("chef", 1))]:
        for k, v in G["RECIPES"][dsh].get("mods", {}).items(): add(mods, k, v)
        for k, v in G["RECIPES"][dsh].get("effects", {}).items(): add(fx, k, v)
    for c in album + sockets:
        for k, v in C[c].get("effects", {}).items(): add(fx, k, v)
    wing = gear.get("wings")
    if wing and wing_fx(int(wing.get("refine", 0))).get("wing_card", 0) > 0:
        wc = wing_fx(int(wing.get("refine", 0)))["wing_card"]
        for c in wing.get("cards") or []:
            for k, v in C[c].get("effects", {}).items():
                if v > 0: add(fx, k, v * wc)
    # display = mods + effects on the planner's labelled keys (+ status_dmg feeding the DoT effects)
    out = {}
    for k in PL["labels"]:
        v = mods.get(k, 0.0) + fx.get(k, 0.0)
        if k in ("poison_dmg", "bleed_dmg", "burn_power"): v += mods.get("status_dmg", 0.0) + fx.get("status_dmg", 0.0)
        if abs(v) > 1e-9: out[k] = v
    return out


def random_build(rng):
    cls = rng.choice(PL["classes"])
    gear = {}
    by_kind = {}
    for iid, it in PL["items"].items(): by_kind.setdefault(it["s"], []).append(iid)
    for slot in ["head", "mid", "low", "armor", "weapon", "shield", "garment", "shoes", "acc1", "acc2", "wings", "soul"]:
        if rng.random() < 0.15: continue
        kind = "acc" if slot.startswith("acc") else slot
        pool = by_kind.get(kind, []) + (by_kind["weapon"] if slot == "shield" and rng.random() < 0.4 else [])
        if not pool: continue
        iid = rng.choice(pool); it = PL["items"][iid]
        g = {"id": iid, "refine": rng.randint(0, 10), "slots": rng.randint(0, 3), "extra": rng.randint(0, 2), "grade": rng.randint(0, 5)}
        n = (it["fs"] if "fs" in it else (0 if (it["s"] == "soul" or (it["s"] == "low" and it.get("face"))) else g["slots"])) + g["extra"] + (1 if it.get("wings") and g["refine"] >= 5 else 0)
        ctype = "acc" if kind == "acc" else kind
        cpool = [c for c, cd in PL["cards"].items() if (cd.get("mvp") if it.get("wings") else cd["t"] == ctype)]
        g["cards"] = [rng.choice(cpool) for _ in range(n)] if cpool and n else []
        if rng.random() < 0.6: g["trait"] = rng.choice(list(PL["traits"]))
        g["pot"] = [{"k": rng.choice(list(PL["pot"])), "t": rng.randint(1, 4)} for _ in range(rng.randint(0, 3))]
        gear[slot] = g
    S = {"v": 1, "cls": cls["id"], "name": "audit", "reborn": rng.random() < 0.7, "towerTop": rng.choice(range(0, 201, 10)), "gear": gear,
         "pacts": rng.sample(list(PL["pacts"]), 3), "dishes": rng.sample(list(PL["dishes"]), 3), "chef": rng.randint(1, 3),
         "pet": rng.choice(list(PL["pets"])), "albumLv": rng.randint(0, 3), "album": rng.sample(list(PL["cards"]), 4), "plag": []}
    return S, cls


if __name__ == "__main__":
    rng = random.Random(7)
    cases = []
    for _ in range(400):
        S, cls = random_build(rng)
        cases.append({"state": S, "expect": build_totals(S, cls)})
    json.dump(cases, open(os.path.join(HERE, "site", "planner", "_audit.json"), "w", encoding="utf-8"))
    print("cases", len(cases), "avg keys", sum(len(c["expect"]) for c in cases) / len(cases))
