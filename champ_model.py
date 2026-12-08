"""Midgard Survivors 0.2.7 - Champion Asura Strike EX on the festival Emperium (expected values).
Constants from the decompiled game; see archive/NOTES.md and champion notes in the page."""
import json, math, copy, itertools, collections
SCR = r"<home>\AppData\Local\Temp\claude\1224b3864cac2da5\e2b42803-8d04-432d-8def-8f279efc09bb\scratchpad"
G = json.load(open(SCR + r"\data.json", encoding="utf-8"))["game_data"]
I, C, SETS = G["ITEMS"], G["CARDS"], G["SETS"]

TIER = {0: 1.0, 1: 1.3, 2: 1.6, 3: 2.0}; R = 10
STAT_CAP = 19; HASTE_SOFT = 4.0
CHAMP_DMG, CHAMP_MORE, CHAMP_HP = .30, 1.3, .45
ASURA_CD = 9.28; SPHERE_RATE = 1 / .35  # spheres per second at the gain cap
FREEZE = 1.75; ENDOW = 1.0  # Asura uses the weapon element (Wind); no ammo bonus
THOR = 1.4


def steps(o):
    return o if o <= 5 else (5 + (o - 5) * .5 if o <= 145 else 75 + (o - 145) * .25)


def lvm(level, cap):
    return 1 + .1 * steps(max(0, level - cap))


def soft(h):
    return h / (1 + max(0, h) / HASTE_SOFT)


def capped(v):
    return min(v, STAT_CAP) + max(0, v - STAT_CAP) * .5


def add(m, d, k=1.0):
    for a, b in (d or {}).items():
        m[a] = m.get(a, 0) + b * k


GRADE = {"armor": {"grade_hp": .3}, "garment": {"grade_hit": .15}, "shoes": {"move": .1}, "head": {"grade_haste": .1},
         "acc": {}, "shield": {"grade_mech": .15}}


def item_mods(iid, slot_kind, epic_face=False):
    d = I[iid]; out = {}
    leg = d.get("legendary", False)
    base_slots = 0 if leg else 3
    mult = TIER[base_slots]
    grow = 1 + .15 * R if ("refine" in d and not d.get("face")) else 1.0
    for k, v in d.get("mods", {}).items():
        g = grow
        if k == "crit_dmg" and "refine" in d: g = 1 + .15 * R / 3
        out[k] = out.get(k, 0) + (v * mult * g if v > 0 else v)
    for k, v in (d.get("refine") or {}).items():
        out[k] = out.get(k, 0) + v * R
    if slot_kind == "weapon":
        out["dmg"] = out.get("dmg", 0) + .05 * (R - 7); out["grade_mult"] = out.get("grade_mult", 0) + .2
    elif slot_kind in GRADE and not d.get("face"):
        add(out, GRADE[slot_kind])
    fx = dict(d.get("effects", {}))
    for k in ("weak_bonus", "vs_boss", "buff_power", "double_cast", "status_vuln"):
        if k in fx: out[k] = out.get(k, 0) + fx[k]
    sockets = 0 if d.get("slot") == "low" else (2 if leg else 4)
    if d.get("slot") == "wings": sockets = 2
    return out, sockets, leg, d.get("unique", False)


# candidate items per slot (Champion can use: knuckles, shields, any armor-type piece without a class lock)
CAND = {
    "weapon": ["hurricane_fury"],
    "shield": ["bradium_shield", "valkyrja_shield", "mirror_shield", "shield"],
    "head": ["orc_hero_helm", "bradium_helm", "valkyrie_helm", "freya_crown", "lord_kaho_horn", "ribbon", "cap"],
    "mid": ["monocle", "ifrit_eye", "sunglasses", "elven_ears", "angel_wing_ears", "eye_patch"],
    "low": ["fish_in_mouth", "angel_kiss", "frozen_breath", "mustache", "pipe", "pacifier"],
    "armor": ["bradium_armor", "valkyrian_armor", "odin_blessing", "silk_robe", "full_plate", "flame_armor"],
    "garment": ["heavenly_maiden_robe", "valkyrian_manteau", "ifrit_manteau", "morpheus_shawl", "ancient_cape"],
    "shoes": ["einherjar_boots", "sleipnir", "crystal_pumps", "greaves"],
    "acc1": ["glacial_heart", "osiris_ankh", "dark_rune", "critical_ring", "megingjard", "bradium_earring"],
    "acc2": ["megingjard", "bradium_earring", "critical_ring", "brisingamen", "valkyrie_ring", "earring", "necklace"],
    "wings": ["sword_wings"],
}
KIND = {"weapon": "weapon", "shield": "shield", "head": "head", "mid": "head", "low": "low", "armor": "armor",
        "garment": "garment", "shoes": "shoes", "acc1": "acc", "acc2": "acc", "wings": "wings"}
CARD_TYPE = {"weapon": "weapon", "shield": "shield", "head": "head", "mid": "head", "armor": "armor", "garment": "garment",
             "shoes": "shoes", "acc1": "acc", "acc2": "acc", "wings": "mvp"}
MVP = {c["id"].replace("_card", "") for c in json.load(open(r"<project>\esqueminhas\catalog_base.json", encoding="utf-8"))["cards"] if c.get("mvp")}
KEYS = {"dmg", "skill_dmg", "crit", "crit_dmg", "max_hp_pct", "max_hp", "haste", "all_pct", "str_pct", "int_pct", "luk_pct",
        "dex_pct", "vit_pct", "agi_pct", "area", "vs_mvp", "vs_boss", "weak_bonus", "buff_power", "double_cast", "grade_haste", "count", "aspd"}


def card_pool(t):
    out = {}
    for cid, c in C.items():
        k = cid.replace("_card", "")
        if t == "mvp":
            if k not in MVP: continue
        elif c.get("type") != t: continue
        m = {kk: v for kk, v in {**c.get("mods", {}), **c.get("effects", {})}.items() if kk in KEYS}
        if m: out[k] = m
    return out


LINES = {"stats": {"all_pct": .07}, "dmg": {"dmg": .10}, "boss": {"vs_boss": .15}, "skill": {"skill_dmg": .18},
         "crit_dmg": {"crit_dmg": .32}, "haste": {"haste": .12}, "hp": {"max_hp_pct": .15}}
PETS = {"knight_of_windstorm": {"weak_bonus": .2}, "fallen_bishop": {"skill_dmg": .06, "vs_boss": .12}, "dark_lord": {"skill_dmg": .1},
        "gloom": {"dmg": .06, "vs_boss": .1}, "isis": {"crit_dmg": .25}, "sohee": {"max_hp_pct": .12}, "ork_hero": {"max_hp_pct": .12},
        "lord_of_death": {"dmg": .05, "crit_dmg": .2}, "randgris_fallen": {"dmg": .1, "crit_dmg": .1}}
DISHES = {"hwergelmir_tonic": {"skill_dmg": .08, "haste": .06, "area": .06}, "lucky_soup": {"crit": .04, "crit_dmg": .15},
          "mastela_wine": {"buff_power": .25}, "twin_skewer": {}}


def dps(b, detail=False):
    m = {}; add(m, b["mods"])
    lv = b["lv"]; pacts = b["pacts"]; grace = "grace" in pacts
    if "devotion" in pacts:
        add(m, {"skill_dmg": 1.0, "haste": .4, "area": .5})  # 5 free slots (Asura is the only attack)
    if "affinity" in pacts: m["weak_bonus"] = m.get("weak_bonus", 0) + .5
    bp = m.get("buff_power", 0) + (.4 if grace else 0)
    m["dmg"] = m.get("dmg", 0) + CHAMP_DMG + m.get("tower_dmg", 0) * 20
    pct = lambda s: m.get("all_pct", 0) + m.get(s + "_pct", 0)
    eff = {s: (capped(b["base"].get(s, 0)) + capped(b["run"].get(s, 0))) * (1 + pct(s)) for s in ("str", "int", "dex", "luk", "vit", "agi")}
    dexbuff = 1 + .05 * eff["dex"] * .5
    # Blessing (buff, dmg) and Critical Explosion (fury: crit +.1, crit_dmg .7 at Lv5, both over-level)
    m["dmg"] += .24 * lvm(lv["blessing"], 5) * (1 + bp * .25) * dexbuff
    ce = 1 + bp * .25
    m["crit"] = m.get("crit", 0) + .1 * lvm(lv["ce"], 5) * ce
    m["crit_dmg"] = m.get("crit_dmg", 0) + .7 * lvm(lv["ce"], 5) * ce
    dmg_mult = (1 + m["dmg"]) * (1 + m.get("grade_mult", 0)) * CHAMP_MORE * 1.08 ** b["marks"]
    craw = .03 + .03 * eff["luk"] + m.get("crit", 0)
    crit = min(1, craw); cd = 1.5 + m.get("crit_dmg", 0) + .025 * eff["luk"] + max(0, craw - 1)
    critf = (1 - crit) + crit * cd * (1.25 if cd >= 2.5 else 1) * (1.125 if cd >= 5 else 1)
    area_raw = .06 * max(eff["str"], eff["int"]) + m.get("area", 0)
    amp = 1 + m.get("skill_dmg", 0) * .5
    kind = (1 + max(0, area_raw - 2.5) * .5 + .15 * (.5 * eff["str"] + .5 * eff["int"])) * amp
    # max HP
    hp = (140 + 50 * eff["vit"] + m.get("max_hp", 0) + b["flat_hp"]) * (1 + m.get("max_hp_pct", 0) + CHAMP_HP + .03 * eff["vit"]) * (1 + m.get("grade_hp", 0) * 1.2)
    hpf = 1 + .023 * hp ** .6
    # cadence: Hurricane Fury uses the full haste, floor 1 s
    h = .035 * eff["dex"] + .02 * eff["agi"] * .5 + m.get("haste", 0)
    T = max(1.0, ASURA_CD / (1 + h) / (1 + m.get("grade_haste", 0) * 1.2))
    # basic swings: delay = max(0.08, (200-147)*0.02*keep(agi cut)*keep(aspd bonus)); 2 events per swing + count
    keep = lambda c: 1 - c if c <= .8 else .2 / (1 + 5 * (c - .8))
    aspd_b = m.get("aspd", 0) + .17 * lvm(lv.get("agi_up", 0), 5) * (1 + bp * .25) * dexbuff * (1 if lv.get("agi_up", 0) else 0) + .02 * 5
    cut = (1 + eff["agi"] * 8) / 35 / 10
    delay = max(.08, 53 * .02 * keep(cut) * keep(max(0, aspd_b)))
    events = (2 + int(m.get("count", 0))) / delay
    sph = min(5, min(SPHERE_RATE, events * 2 / 14) * T)
    lam = min(12.5, events * .06)
    b["freeze_up"] = (1 - math.exp(-lam * 1.0)) if b.get("glacial", True) else 0.0
    signum = .4 * lvm(lv["signum"], 1) * 1.5 * (1 + bp * .25) * dexbuff * (1.5 if grace else 1)
    lex = 1 + (2.4 * lvm(lv["lex"], 5) - 1) * (1.5 if grace else 1)
    wb = m.get("weak_bonus", 0); fu = b.get("freeze_up", .9)
    elem = fu * FREEZE * (1 + wb) + (1 - fu)
    situ = (1 + m.get("vs_boss", 0)) * (1 + m.get("vs_mvp", 0)) * (1 + signum) * THOR * elem
    hit = 2160 * lvm(lv["asura"], 1) * (.25 + .15 * sph) * hpf * dmg_mult * kind * critf * situ * lex
    out = hit / T * (1 + .5 / 3 * T)  # Hurricane Fury ghost: half damage, at most once per 3 s
    if detail:
        return dict(dps=out, hit=hit, T=T, spheres=sph, hp=hp, hpf=hpf, dmg_mult=dmg_mult, kind=kind, crit=crit, crit_dmg=cd,
                    critf=critf, signum=signum, lex=lex, elem=elem, freeze_up=b['freeze_up'], events=events, delay=delay, situ=situ, haste=h, eff={k: round(v) for k, v in eff.items()},
                    weak_bonus=wb, vs_boss=m.get("vs_boss", 0), vs_mvp=m.get("vs_mvp", 0), skill_dmg=m.get("skill_dmg", 0),
                    all_pct=m.get("all_pct", 0), dmg_pool=m["dmg"], max_hp_pct=m.get("max_hp_pct", 0))
    return out


OL = ["asura", "signum", "lex", "ce", "blessing", "agi_up"]
STATS = ["str", "int", "luk", "dex", "vit", "agi"]


def allocate(b, budget, chunk=5):
    b = copy.deepcopy(b); spent = 0
    while spent < budget:
        cur = math.log(dps(b)); best, gain = None, -1
        for s in OL:
            b["lv"][s] += chunk; g = math.log(dps(b)) - cur; b["lv"][s] -= chunk
            if g > gain: best, gain = ("lv", s), g
        for s in STATS:
            b["run"][s] = b["run"].get(s, 0) + chunk; g = math.log(dps(b)) - cur; b["run"][s] -= chunk
            if g > gain: best, gain = ("run", s), g
        b[best[0]][best[1]] = b[best[0]].get(best[1], 0) + chunk; spent += chunk
    return b


def assemble(gear, cards, pot, pet, dishes, extra=None):
    mods = {}; legs = 0; uni = 0
    for slot, iid in gear.items():
        mm, so, leg, un = item_mods(iid, KIND[slot])
        if iid == "sword_wings":
            mm = {"dmg": .45, "haste": .3, "max_hp_pct": .45}
        add(mods, mm); legs += leg; uni += un
    worn = set(gear.values())
    for sid, s in SETS.items():
        its = s.get("items") or []
        if its and all(x in worn for x in its):
            add(mods, s.get("mods")); add(mods, {k: v for k, v in (s.get("effects") or {}).items() if k in KEYS})
    for slot, cl in cards.items():
        k = 1.3 if slot == "wings" else 1.0
        for c in cl: add(mods, card_pool(CARD_TYPE.get(slot, "head") if slot != "album" else "any").get(c, {}) if slot != "album" else ALBUM.get(c, {}), k)
    for p in pot: add(mods, LINES[p])
    add(mods, PETS[pet])
    for d in dishes: add(mods, DISHES[d])
    if extra: add(mods, extra)
    return mods, legs, uni


ALBUM = {}
for t in ("head", "armor", "garment", "shoes", "acc", "weapon", "shield"):
    ALBUM.update(card_pool(t))
