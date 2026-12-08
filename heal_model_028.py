"""Midgard Survivors 0.2.8 - "Quadrille" Champion (Heal procs -> holy bursts) on the Emperium Festival.
heal_model.py with the 0.2.8 rules (scripts_028): held = (1+saved)^PROC_HELD_POW 0.75, PROC_LEVEL_DMG_LATE 0.0075,
card_merges (Envenom/Holy Light card procs dropped when the skill is owned; Heal cards still cast). Data: data_028.json. Outputs: out028/.

Everything follows the decompiled 0.2.7 scripts (re-decompiled WITH indentation into game_src/scripts_ind):
  player.gd  recompute()/_counters()      -> stats, mods, effects, dmg_mult, basic_mult, crit, haste, support_mult
  player.gd  _basic_attack()/on_basic_hit -> swing_hits, _hit_power, extra blows, proc rolls (chance x proc_more x power, cap 12)
  player.gd  _proc_cast()                 -> PROC_GAP_MS 100: casts inside the gap are saved and the next one carries held = 1+saved
  skills.gd  "heal"                       -> lg_heal smite: _holy_burst(amount x (1+heal_power) x support_mult x 3 x held), holy, source skill
  skills.gd  v("amount") on a proc        -> x proc_level_mult(level)  (so the level multiplier counts twice: amount and kind_mult)
  main.gd    damage_enemy()               -> vs_boss, Doom, vs_mvp, vengeance, agony, poison corrode, acid (Meltdown), Signum,
                                             Judgment marks (holy), kind_mult = own_proc_mult, crit/ultra/lethal, Lex (skill hits)
  festival_run.gd                         -> 60 s, HP 6000 x 1.4^k, overkill lost, a new Emperium the next frame
  enemy.gd   _touch_heroes                -> the Emperium touches you (1 dmg) on spawn and every 1.5 s: Vengeance stacks, when-hit procs
Estimates (not in the code) are marked ESTIMATE."""
import json, math, copy, random

SRC = r"<project>\builds\model"
ROOT = SRC + r"\out028"
G = json.load(open(SRC + r"\game_src\data_028.json", encoding="utf-8"))["game_data"]
I, C, SETS, PL, PETS, RECIPES, PACTS, SK = G["ITEMS"], G["CARDS"], G["SETS"], G["POTENTIAL_LINES"], G["PETS"], G["RECIPES"], G["PACTS"], G["SKILLS"]
UPG, ALT, PT, WKA, WK = G["UPGRADES"], G["ALTARS"], G["PURPLE_TRAITS"], G["WEAPON_KIND_ATTACK"], G["WEAPON_KINDS"]
EFFECT_BONUS = set("""intimidate combo_dmg kunai_dmg charm_dmg forge_basic melt homun_power homun_extra aura_blade double poison_hit arrow_dmg kill_heal
vs_undead undead_guard block hit_proc proc_chance hit_heal status_time status_vuln kick_fury aura_stats burn_power skill_burn bleed_hit bleed_dmg
poison_stack poison_cap poison_dmg summon_dmg summon_count sea_wave chain_cast weak_bonus zeny_discount heal_power auto_counter reflect block_heal
plag_proc proc_power hindsight sage_double falcon_dmg auto_blitz trap_vuln trap_dmg holy_weapon judgment weapon_perfection triple chain_combo
combo_finish coins amp throw_dmg cicada offhand vs_boss stance sprint kaizel kaahi adjust cleave_extra cleave_reach cleave_dmg parry riposte""".split())
BUFF_DMG_KEYS = set(G["BUFF_POWER_DMG_KEYS"])
OVER_FIELDS = set(G["OVERLEVEL_FIELDS"]); OVER_NEVER = set(G["OVERLEVEL_NEVER"])
FEST_HP, FEST_GROW, FEST_T = 6000.0, 1.4, 60.0
GAP = 0.1                       # PROC_GAP_MS
MIN_DELAY = .08; SOFT_FROM, SOFT_POW = 20.0, .7
CH = G["CLASSES"]["acolyte"]["job2_alt"]["trans"]  # champion: dmg_bonus .3, dmg_more 1.3, hp_bonus .45
SLOT_TYPE = {"weapon": "weapon", "shield": "shield", "head": "head", "mid": "mid", "low": "low", "armor": "armor", "garment": "garment",
             "shoes": "shoes", "acc1": "acc", "acc2": "acc", "wings": "wings", "soul": "soul"}
HARMONY = G["HARMONY_SLOTS"]


# ------------------------------------------------------------------ game_data helpers
def osteps(o):
    return o if o <= 5 else (5 + (o - 5) * .5 if o <= 145 else 5 + 70 + (o - 145) * .25)


def sv(sid, f, lv):
    """GameData.skill_value."""
    s = SK[sid]; per = s.get("per_level") or {}
    top = 1 if s.get("evolved") else 5
    v = float(s.get(f, 0.0)) + float(per.get(f, 0.0)) * (min(lv, top) - 1)
    if lv > top and f in (s.get("over_add") or {}): return v + s["over_add"][f] * (lv - top)
    if lv > top and f in (s.get("over_never") or []): return v
    if lv > top and (f in OVER_FIELDS or f in (s.get("bonus") or [])) and f not in OVER_NEVER:
        v *= 1 + float(s.get("over_step", .1)) * osteps(lv - top)
    return v


def plm(L):
    return 1 + .025 * (min(L, 100) - 1) + .0075 * max(0, L - 100)


def soft(h):
    return h / (1 + max(0.0, h) / 4.0)


def keep(c):
    return 1 - c if c <= .8 else .2 / (1 + 5 * (c - .8))


def add(d, src, k=1.0):
    for a, v in (src or {}).items():
        if isinstance(v, (int, float)): d[a] = d.get(a, 0.0) + v * k


# ------------------------------------------------------------------ equipment.gd
def is_leg(it): return bool(I[it["id"]].get("legendary"))


def wing_fx(r):
    fx = {}; cap = (2 if r >= 1 else 0) + (2 if r >= 4 else 0) + (5 if r >= 10 else 0)
    if cap: fx["wing_stat_cap"] = cap
    if r >= 3: fx["wing_card"] = .3 if r >= 8 else .15
    if r >= 7: fx["wing_fill"] = .25
    return fx


def refine_safe(it):
    d = I[it["id"]]
    if d["slot"] == "weapon":
        wl = d.get("wlv") or (4 if d.get("legendary") else min(4, int(d.get("rank", 1)) + 1))
        tab = G["REFINE_RATES"]["w%d" % wl]
    else:
        tab = G["REFINE_RATES"]["armor"]
    n = 0
    while n < len(tab) and tab[n] >= 1: n += 1
    return n


def grade_of(it): return int(it.get("grade", 0))


def pot_val(l):
    vals = PL[l["k"]]["vals"]; i = min(int(l.get("t", 3)), 3) - 1
    if i >= 2 and l.get("p"): i += 1
    return vals[min(i, len(vals) - 1)]


def item_mods(it):
    d = I[it["id"]]; out = {}; r = int(it.get("refine", 0))
    mult = G["ITEM_TIERS"][max(0, min(3, int(it.get("slots", 0))))]["mult"]
    grow = 1 + .15 * r if "refine" in d else 1.0
    hel = it.get("hel") and d.get("wings")
    for k, v in (d.get("mods") or {}).items():
        v = v * mult
        if hel and v > 0 and k not in G["HEL_WINGS_KEEP"]: v *= G["HEL_WINGS_MULT"]
        out[k] = out.get(k, 0) + (v * grow if v > 0 else v)
    for k, v in (d.get("refine") or {}).items(): out[k] = out.get(k, 0) + v * r
    if d["slot"] == "weapon" and r > refine_safe(it): out["dmg"] = out.get("dmg", 0) + .05 * (r - refine_safe(it))
    for l in (it.get("pot") or {}).get("lines", [])[:3]:
        p = PL[l["k"]]
        if "mod" in p: out[p["mod"]] = out.get(p["mod"], 0) + pot_val(l)
    g = grade_of(it)
    if g and d["slot"] == "weapon": out["grade_mult"] = out.get("grade_mult", 0) + G["WEAPON_GRADES"][g]["dmg"]
    elif g and d["slot"] in G["GEAR_GRADES"]:
        gg = G["GEAR_GRADES"][d["slot"]]
        for k in gg["keys"]: out[k] = out.get(k, 0) + gg["vals"][g]
    ck = 1.0 + (wing_fx(r).get("wing_card", 0) if d.get("wings") else 0)
    for c in it.get("cards", []):
        for k, v in (C[c].get("mods") or {}).items(): out[k] = out.get(k, 0) + (v * ck if v > 0 else v)
    return out


def item_fx(it, worn_ids):
    d = I[it["id"]]
    if d.get("soul_of"):
        src = d["soul_of"]
        if src in worn_ids: return {}            # soul_active: not while wearing the item itself
        fx = dict(I[src].get("effects") or {})
    else:
        fx = dict(d.get("effects") or {})
    if d.get("wings"): add(fx, wing_fx(int(it.get("refine", 0))))
    t = it.get("trait")
    if t in PT:
        tier = max(1, min(3, int(it.get("slots", 0))))
        for k, vals in PT[t]["fx"].items(): fx[k] = fx.get(k, 0) + vals[min(tier, len(vals)) - 1]
    for l in (it.get("pot") or {}).get("lines", [])[:3]:
        for k in PL[l["k"]].get("fx", []): fx[k] = fx.get(k, 0) + pot_val(l)
    return fx


def proc_of(it):
    d = I[it["id"]]
    if d.get("soul_of"): d = I[d["soul_of"]]
    return d.get("proc"), d.get("proc_hit")


# ------------------------------------------------------------------ player.gd recompute
def state(b):
    """b: gear{slot: save-style item}, album, pet, dishes, pacts, skills{id: lv}, base{}, stats{} (totals, like the save), L, acct{...}."""
    gear = {k: v for k, v in b["gear"].items() if v}
    worn = {it["id"] for it in gear.values()}
    acct = b["acct"]
    meta = {}
    for uid, lv in acct.get("upgrades", {}).items():
        if uid in UPG and lv > 0: add(meta, UPG[uid].get("mods"), min(lv, UPG[uid].get("max", lv)))
    mods = dict(meta)
    gear_fx = {}
    for it in gear.values(): add(gear_fx, item_fx(it, worn))
    sockets = [c for it in gear.values() for c in it.get("cards", [])]
    album = list(b.get("album", []))
    sets = []
    for sid, st in SETS.items():
        if st.get("more"):
            n = sum(1 for x in list(st.get("items", [])) + list(st["more"]) if x in worn)
            if n >= 2: sets.append((st.get("mods"), st.get("effects")))
            if n >= 4: sets.append((st.get("full_mods"), st.get("full_effects")))
        elif all(x in worn for x in st.get("items", [])) and all(c in sockets + album for c in st.get("cards", [])):
            sets.append((st.get("mods"), st.get("effects")))
    for m, e in sets: add(gear_fx, e)
    stat_cap = 10 + gear_fx.get("wing_stat_cap", 0)
    # pacts mods, altar mods (gods), Hel karma
    for p in b.get("pacts", []): add(mods, PACTS[p].get("mods"))
    altar = {}
    for g in acct.get("gods", []):
        pm = ALT[g].get("mods", {})
        for k in ["dmg", "max_hp_pct", "regen", "loot", "card", "xp", "crit", "crit_dmg", "proc_chance", "hit_proc", "skill_dmg", "summon_dmg"]:
            if k in pm: altar[k] = altar.get(k, 0) + pm[k]
    risk = .5 * acct.get("boons", 0) + sum(ALT[g]["mods"].get("dmg", 0) for g in acct.get("karma_altars", []))
    add(mods, altar)
    mods["dmg"] = mods.get("dmg", 0) + acct.get("tower_power", 0)
    mods["max_hp_pct"] = mods.get("max_hp_pct", 0) + acct.get("tower_power", 0)
    for slot, it in gear.items():
        share = .5 if slot == "shield" and I[it["id"]]["slot"] == "weapon" else 1.0
        add(mods, item_mods(it), share)
    # harmony (graded non-weapon pieces)
    hp_ = [it for s, it in gear.items() if s in HARMONY and I[it["id"]]["slot"] in G["GEAR_GRADES"] and not I[it["id"]].get("face")]
    if len(hp_) >= G["HARMONY_MIN_PIECES"]:
        low = min(grade_of(it) for it in hp_)
        if low > 0:
            sh = G["HARMONY_SHARE"][min(low, len(G["HARMONY_SHARE"]) - 1)]
            for it in hp_:
                gg = G["GEAR_GRADES"][I[it["id"]]["slot"]]
                for k in gg["keys"]: mods[k] = mods.get(k, 0) + gg["vals"][grade_of(it)] * sh
    pct = {s: mods.get(s + "_pct", 0) + mods.get("all_pct", 0) for s in ("str", "agi", "vit", "int", "dex", "luk")}
    effects = dict(gear_fx)
    for m, e in sets: add(mods, m)
    mods["dmg"] = mods.get("dmg", 0) + CH["dmg_bonus"]; mods["max_hp_pct"] = mods.get("max_hp_pct", 0) + CH["hp_bonus"]
    for c in album: add(mods, C[c].get("mods"))
    pet = b.get("pet")
    if pet: add(mods, PETS[pet].get("mods")); add(effects, PETS[pet].get("effects"))
    for d in b.get("dishes", []): add(mods, RECIPES[d].get("mods")); add(effects, RECIPES[d].get("effects"))
    for c in album + sockets: add(effects, C[c].get("effects"))
    wcards = gear.get("wings", {}).get("cards", []) if gear.get("wings") else []
    for c in wcards:
        for k, v in (C[c].get("effects") or {}).items():
            if v > 0: effects[k] = effects.get(k, 0) + v * gear_fx.get("wing_card", 0)
    for k, fxs in G["UPGRADE_EFFECTS"].items():
        for f in fxs: effects[f] = effects.get(f, 0) + mods.get(k, 0)
    for k in ("proc_chance", "hit_proc"):
        if k in altar: effects[k] = effects.get(k, 0) + altar[k]

    def capd(v): return min(v, stat_cap) + max(0.0, v - stat_cap) * .5
    base, tot = b["base"], b["stats"]
    eff = {s: (capd(base.get(s, 0)) + capd(max(0, tot.get(s, 0) - base.get(s, 0)))) * (1 + pct[s]) for s in pct}
    dex = eff["dex"]
    # skill bonus loop (before pacts: Grace is not in effects yet, so it does not touch these)
    bp0 = effects.get("buff_power", 0)
    skills = dict(b["skills"])
    plag = b.get("plag")
    for sid, lv in skills.items():
        s = SK[sid]
        for k in s.get("bonus", []):
            v = sv(sid, k, lv)
            if s["type"] == "buff":
                dm = k in BUFF_DMG_KEYS
                v *= (1 + bp0 * (.25 if dm else 1)) * (1 + .05 * dex * (.5 if dm else 1))
            if k in EFFECT_BONUS: effects[k] = effects.get(k, 0) + v
            else: mods[k] = mods.get(k, 0) + v
    for p in b.get("pacts", []): add(effects, PACTS[p].get("effects"))
    n_attack = sum(1 for sid in skills if SK[sid]["type"] != "passive" and SK[sid]["type"] not in G["SOLITUDE_FREE_TYPES"] and not SK[sid].get("combo_only"))
    free = max(0, b.get("max_skills", 6) - n_attack)
    if "devotion" in b.get("pacts", []): add(mods, PACTS["devotion"]["per_free"], free)
    lone = free if "solitude" in b.get("pacts", []) else 0
    # _counters
    st = {}
    st["eff"] = eff; st["mods"] = mods; st["effects"] = effects; st["meta"] = meta
    dmg_mult = (1 + mods.get("dmg", 0)) * max(.1, 1 + risk) * (1 + mods.get("grade_mult", 0)) * CH["dmg_more"] * 1.08 ** acct.get("marks", 0)
    crit = .03 + .03 * eff["luk"] + mods.get("crit", 0) + .04 * lone
    cd = 1.5 + mods.get("crit_dmg", 0) + .025 * eff["luk"] + max(0, crit - 1)
    crit = min(1.0, crit)
    spheres = int(mods.get("spheres", 0))
    basic_mult = 1 + .07 * eff["str"] + mods.get("basic_dmg", 0) + mods.get("sphere_power", 0) * spheres + .12 * lone
    aspd_bonus = mods.get("aspd", 0) + (.02 * spheres if spheres > 0 else 0)
    area_raw = .06 * max(eff["str"], eff["int"]) + mods.get("area", 0)
    skill_base = 1 + max(0, area_raw - 2.5) * .5
    sd = mods.get("skill_dmg", 0); amp = max(.1, 1 + sd * (.5 if sd > 0 else 1))
    support = 1 + .05 * dex
    haste = .035 * dex + mods.get("haste", 0); agi_haste = .02 * eff["agi"]
    grade_haste = mods.get("grade_haste", 0)
    st.update(dmg_mult=dmg_mult, crit=crit, crit_dmg=cd, basic_mult=basic_mult, aspd_bonus=aspd_bonus, skill_base=skill_base, amp=amp,
              support=support, risk=risk, spheres=spheres, lone=lone, free=free, stat_cap=stat_cap)
    st["cd_mult"] = lambda w_int=0.0: 1 / (1 + soft(haste + agi_haste * (1 - w_int))) / (1 + grade_haste)
    st["duration_mult"] = min(2.5, 1 + .04 * dex + mods.get("duration", 0))
    bp = effects.get("buff_power", 0)
    grace = "grace" in b.get("pacts", [])
    # Steel Body (cast-time: buff_boost = 1 + buff_power)
    st["steel"] = sv("steel_body", "proc_power", skills["steel_body"]) * (1 + bp) if skills.get("steel_body") else 0.0
    # Signum Crucis EX on the boss: frail x buff_mult_for("frail") x debuff_mult x boss_frail
    sig = "signum_crucis_x" if "signum_crucis_x" in skills else ("signum_crucis" if "signum_crucis" in skills else None)
    if sig:
        s = SK[sig]; gb = .4 if grace else 0
        f = sv(sig, "frail", skills[sig]) * (1 + (bp + gb) * .25) * (1 + .05 * dex * .5) * (1 + (.5 if grace else 0)) * float(s.get("boss_frail", 1.0))
        st["signum"] = f; st["signum_cd"] = sv(sig, "cooldown", skills[sig]) * st["cd_mult"]()
    else:
        st["signum"] = 0.0; st["signum_cd"] = 99
    # weapon / swing
    wid = gear["weapon"]["id"] if gear.get("weapon") else None
    kind = WK.get(wid, "") if wid else ""
    feel = {"aspd": 0.0, "dmg": 1.0}
    if kind and kind != "knuckle" and kind in WKA:
        feel = {"aspd": WKA[kind]["aspd"] - WKA["knuckle"]["aspd"], "dmg": WKA[kind]["dmg"] / WKA["knuckle"]["dmg"]}
    base_aspd = 140.0 + feel["aspd"] + 7.0
    cut = (1 + eff["agi"] * 8) / 35 / 10
    raw = (200 - base_aspd) * keep(cut) * keep(max(0, aspd_bonus)) * .02
    flow = max(1.0, MIN_DELAY / max(raw, 1e-9))
    if flow > SOFT_FROM: flow = SOFT_FROM + (flow - SOFT_FROM) ** SOFT_POW
    st["delay"] = max(MIN_DELAY, raw)
    st["flow"] = flow
    st["power"] = flow / 2 if flow > 2 else 1.0
    st["mains"] = min(2.0, flow)
    count_items = int(mods.get("count", 0)) - int(meta.get("count", 0))
    st["extra"] = int(meta.get("melee_hits", 0)) + max(0, count_items)
    st["double"] = min(9, effects.get("double", 0))
    st["basic_atk"] = (12.0 + (1 + eff["str"] * 6) * .72) * (1 + effects.get("aura_blade", 0)) * feel["dmg"]
    # procs (card + item order: album, sockets, then items)
    procs, hits = [], []
    for c in album + sockets:
        if C[c].get("proc"): procs.append(C[c]["proc"])
        if C[c].get("proc_hit"): hits.append(C[c]["proc_hit"])
    for it in gear.values():
        p, ph = proc_of(it)
        if p: procs.append(p)
        if ph: hits.append(ph)
    own = set(b["skills"])   # 0.2.8 card_merges: owned damage skill -> card no longer casts it (Heal is type heal: still casts)
    merges = lambda p: p["skill"] in ("envenom", "holy_light") and (p["skill"] in own or p["skill"] + "_x" in own)
    procs = [p for p in procs if not merges(p)]; hits = [p for p in hits if not merges(p)]
    st["procs"], st["procs_hit"] = procs, hits
    st["proc_more"] = 1 + effects.get("proc_chance", 0)
    # heal holy burst unit (held = 1): amount x proc_level_mult x (1+heal_power) x support x 3
    L = b["L"]; st["L"] = L
    hl = skills.get("heal", 1)
    st["lg_heal"] = "lg_heal" in effects
    st["heal_unit"] = sv("heal", "amount", hl) * plm(L) * (1 + effects.get("heal_power", 0)) * support * G["LG_HEAL_DMG"]
    pp = effects.get("proc_power", 0)
    st["proc_power"] = pp

    def skill_mult_for(sid):
        w = G["SKILL_SCALE"].get(sid.replace("_x", ""), G["_SCALE_MAGIC"] if SK.get(sid, {}).get("magic") else G["_SCALE_PHYS"])
        return (skill_base + sum(v * .15 * eff.get(k, 0) for k, v in w.items() if k in eff)) * amp

    def kind_mult(skill, stack=1.0, steel=True):
        k = plm(L) * 1.25 * float(G["PROC_SKILL_DMG"].get(skill, 1.0)) * (1 + pp) * stack * ((1 + st["steel"]) if steel else 1)
        km = (basic_mult + mods.get("proc_dmg", 0)) * k
        for sid in (skill + "_x", skill):
            if sid in skills:
                own = skill_mult_for(sid) * stack * (1 + pp) * ((1 + st["steel"]) if steel else 1)
                return max(km, own)
        return km
    st["kind_mult"] = kind_mult
    st["kind_heal"] = kind_mult("heal")
    vit_or_str = max(eff["str"], eff["vit"])
    # max HP (for when-hit scaling and survival)
    max_hp = (140.0 + 50 * eff["vit"] + mods.get("max_hp", 0) + b.get("stew_hp", 0)) * (1 + mods.get("max_hp_pct", 0) + .03 * eff["vit"]) * (1 + mods.get("grade_hp", 0))
    st["max_hp"] = max_hp
    hit_k = plm(L) * 1.25 * (1 + pp) * (1 + st["steel"])
    st["kind_heal_hit"] = (1 + .07 * vit_or_str + mods.get("proc_dmg", 0)) * hit_k * (1 + math.sqrt(max_hp) * .01)
    st["vs"] = (1 + effects.get("vs_boss", 0)) * (1 + (G["DOOM_BOSS_DMG"] if mods.get("doom", 0) > 0 else 0)) * (1 + mods.get("vs_mvp", 0))
    ultra = cd >= 2.5
    st["critf"] = (1 - crit) + crit * cd * (1.25 if ultra else 1) * (1 + .25 * .5 if cd >= 5 else 1)
    st["melt"] = effects.get("melt", 0)
    st["judgment"] = round(effects.get("judgment", 0))
    st["grace"] = grace
    st["pacts"] = list(b.get("pacts", []))
    st["poison_cap"] = round(40 * (1 + effects.get("poison_cap", 0)))
    st["poison_amp"] = effects.get("poison_amp", 0)
    st["poison_hit"] = effects.get("poison_hit", 0) + mods.get("poison_hit", 0)
    st["pet_skill"] = PETS[pet].get("skill") if pet else None
    st["hit_mult"] = 1 + effects.get("hit_proc", 0) + (1.0 if st["steel"] else 0)
    st["skills"] = skills
    st["bleed_hit"] = effects.get("bleed_hit", 0); st["burn_hit"] = effects.get("burn_hit", 0)
    return st


# ------------------------------------------------------------------ festival simulation (discrete hits)
def festival(st, T=FEST_T, detail=False, touch=True, pet_phase=0.0, dmul=1.0):
    """Swing by swing. Within a swing: blows in order (2 mains with power, extra blows x0.5 power, doubles); after each blow its
    on_basic_hit rolls procs (expected counts). Heal/Envenom/Holy Light casts respect the 100 ms gap and carry the saved casts.
    When a blow kills the Emperium the swing ends (no target until the next frame); a gated cast with no target loses its bundle."""
    power, mains, extra, dbl = st["power"], st["mains"], st["extra"], st["double"]
    blows = [power] * int(round(mains)) + [power * .5] * extra + [1.0] * int(dbl)
    if dbl - int(dbl) > 0: blows.append(1.0 * (dbl - int(dbl)))   # fractional double as a partial blow (expected value)
    pm = st["proc_more"]
    heal_e = sum(min(12.0, p["chance"] * pm * power) for p in st["procs"] if p["skill"] == "heal") if st["lg_heal"] else 0.0
    ven_e = sum(min(12.0, p["chance"] * pm * power) for p in st["procs"] if p["skill"] == "envenom")
    hl_e = sum(min(12.0, p["chance"] * pm * power) for p in st["procs"] if p["skill"] == "holy_light")
    U = st["heal_unit"] * st["kind_heal"] * st["dmg_mult"] * st["critf"] * st["vs"]
    B = st["basic_atk"] * st["basic_mult"] * st["dmg_mult"] * st["critf"] * st["vs"]
    km_v = st["kind_mult"]("envenom") / max(1e-9, 1.0)  # x proc_stack applied per cast
    V = sv("envenom", "damage", 1) * st["dmg_mult"] * st["critf"] * st["vs"]
    km_h = st["kind_mult"]("holy_light")
    H = sv("holy_light", "damage", 1) * km_h * st["dmg_mult"] * st["critf"] * st["vs"]
    UH = st["heal_unit"] * st["kind_heal_hit"] * st["dmg_mult"] * st["critf"] * st["vs"]  # when-hit heal, held 1
    U, B, V, H, UH = U * dmul, B * dmul, V * dmul, H * dmul, UH * dmul
    sig_f, sig_cd = st["signum"], st["signum_cd"]
    melt = st["melt"]; most = st["judgment"]; pacts = st["pacts"]
    cap, amp = st["poison_cap"], st["poison_amp"]
    vmax = 10 if "vengeance" in pacts else 0
    agony = "agony" in pacts
    pet = st["pet_skill"]; pet_every = float(pet["every"]) if pet else 1e9
    # state
    k, hp = 0, FEST_HP; banked = 0.0
    t = 0.0
    nxt = {"heal": 0.0, "env": 0.0, "hl": 0.0}
    saved = {"heal": 0.0, "env": 0.0, "hl": 0.0}
    sig_next = 0.0; sig_on = False
    em = dict(melt=False, poison=0, judg=0, judg_at=-9, lex=0.0, spawn=0.0, touch_next=0.0, bleed=False)
    ven, ven_at, ven_last = 0, -9.0, -9.0
    pet_next = pet_phase
    hit_heal_next = 0.0
    parts = {"heal": 0.0, "basic": 0.0, "envenom": 0.0, "holy_light": 0.0, "heal_hit": 0.0}
    alive = True

    def situ(holy, skill):
        m = 1.0
        if sig_on: m *= 1 + sig_f
        if em["melt"]: m *= 1 + melt
        if em["poison"]: m *= 1 + .01 * em["poison"] * (1 + amp)
        if agony: m *= 1 + .12 * ((1 if em["poison"] else 0) + (1 if em["bleed"] else 0))
        if vmax: m *= 1 + .08 * ven
        if holy and em["judg"]: m *= 1 + .03 * em["judg"]
        return m

    def deal(amount, part, holy=False, skill=False):
        nonlocal hp, alive, banked, k
        a = amount * situ(holy, skill)
        if skill and em["lex"] > t:
            a *= lex_mult; em["lex"] = 0.0
        dealt = min(a, hp); hp -= dealt; parts[part] += dealt
        if holy and most and hp > 0 and t - em["judg_at"] >= .5 and em["judg"] < most:
            em["judg"] += 1; em["judg_at"] = t
        if hp <= 0:
            banked += FEST_HP * FEST_GROW ** k; k += 1; alive = False
        return dealt

    lex_mult = float(pet.get("mark", 1.0)) if pet and pet.get("mark") else 1.0
    delay = st["delay"]
    while t < T:
        if not alive:  # next frame: a new Emperium (touch on spawn)
            hp = FEST_HP * FEST_GROW ** k; alive = True
            em = dict(melt=False, poison=0, judg=0, judg_at=-9, lex=0.0, spawn=t, touch_next=t, bleed=False)
            sig_on = False
        # timed things
        if sig_f and t >= sig_next:
            sig_on = True; sig_next = t + sig_cd
        if pet and t >= pet_next:
            pet_next = t + pet_every
            if pet.get("mark"): em["lex"] = t + 6.0
            if pet.get("judge") and most: em["judg"] = min(most, em["judg"] + int(pet["judge"]))
        if touch and t >= em["touch_next"]:
            em["touch_next"] = t + 1.5
            if vmax and t - ven_at >= .5:
                ven = min(vmax, (ven if t - ven_last < 6 else 0) + 1); ven_at = t
            ven_last = t
            for ph in st["procs_hit"]:
                if ph["skill"] == "heal" and st["lg_heal"] and t >= hit_heal_next and random.random() < ph["chance"] * st["hit_mult"]:
                    hit_heal_next = t + .5
                    deal(UH, "heal_hit", holy=True, skill=True)
                    if not alive: break
            if not alive:
                t += 1 / 60; continue
        # one swing
        for i, pw in enumerate(blows):
            if not alive: break
            if i > 0 and pw < 1e-9: continue
            deal(B * pw, "basic")
            first_blow_melt = melt > 0
            if st["poison_hit"] > 0: em["poison"] = min(cap, em["poison"] + 1)
            if st["bleed_hit"] > 0: em["bleed"] = True
            if first_blow_melt: em["melt"] = True
            frac = 1.0 if pw >= 1 or i < len(blows) - 1 else pw
            for key, e_n in (("heal", heal_e * frac), ("env", ven_e * frac), ("hl", hl_e * frac)):
                if e_n <= 0: continue
                if t >= nxt[key] and e_n >= 1:
                    held = (1 + saved[key]) ** 0.75; saved[key] = e_n - 1; nxt[key] = t + GAP
                    if not alive: continue        # gated cast with no target: bundle lost
                    if key == "heal":
                        deal(U * held, "heal", holy=True, skill=True)
                    elif key == "env":
                        deal(V * st["kind_mult"]("envenom", stack=held), "envenom", skill=True)
                        if alive: em["poison"] = min(cap, em["poison"] + int(held))
                    else:
                        deal(H * held, "holy_light", holy=True, skill=True)
                else:
                    saved[key] += e_n
        t += delay
    total = banked + (FEST_HP * FEST_GROW ** k - hp if alive else 0)
    out = dict(total=total, emperiums=k, score=math.log(.4 * total / 6000 + 1, 1.4))
    if detail: out.update(parts=parts, heal_per_swing=heal_e * len(blows), blows=len(blows))
    return out


def steady_dps(st):
    """Analytic full-uptime DPS on one Emperium (Signum, melt, poison cap, max vengeance, max judgment)."""
    power = st["power"]; nb = int(round(st["mains"])) + st["extra"] + st["double"]
    heal_e = sum(min(12.0, p["chance"] * st["proc_more"] * power) for p in st["procs"] if p["skill"] == "heal") if st["lg_heal"] else 0
    sw = 1 / st["delay"]
    situ = (1 + st["signum"]) * (1 + st["melt"]) * (1 + .01 * st["poison_cap"] * (1 + st["poison_amp"]) if any(p["skill"] == "envenom" for p in st["procs"]) else 1) \
        * (1.8 if "vengeance" in st["pacts"] else 1)
    U = st["heal_unit"] * st["kind_heal"] * st["dmg_mult"] * st["critf"] * st["vs"] * situ * (1 + .03 * st["judgment"])
    B = st["basic_atk"] * st["basic_mult"] * st["dmg_mult"] * st["critf"] * st["vs"] * situ
    blows = power * int(round(st["mains"])) + .5 * power * st["extra"] + st["double"]
    # 0.2.8: at most one Heal cast per PROC_GAP (100 ms); the rest bundle into it and count (1+saved)^PROC_HELD_POW
    rate = sw * nb * heal_e; casts = min(rate, 1 / GAP); hp = float(G.get("PROC_HELD_POW", 1.0))
    heal = casts * (rate / casts) ** hp * U if casts > 0 else 0.0
    return dict(heal=heal, basic=sw * blows * B)


def score(total):
    return math.log(.4 * total / 6000 + 1, 1.4)


def run(b, n=3, **kw):
    st = state(b)
    res = [festival(st, pet_phase=ph, **kw) for ph in [0.0, 2.3, 4.6][:n]]
    tot = sum(r["total"] for r in res) / len(res)
    return dict(total=tot, score=score(tot), emperiums=sum(r["emperiums"] for r in res) / len(res), st=st, runs=res)


def survival(b, hell=15, oath=20):
    """One plain monster hit at Hell `hell` / Oath `oath` as a share of max HP after every cut (player.gd take_damage; same
    accounting as combo_model.survival). Lower is safer; compare against the rank-1 sheet, which held 40 min at Hell 15."""
    st = state(b); m = st["mods"]; e = st["effects"]
    vit = st["eff"]["vit"]
    cap = 1.0 + max(0, hell - 10) * .1 + .04 * oath
    resist = min(.5, .01 * vit)
    grade = min(.5, m.get("grade_hit", 0))
    pact = 1 + .2 * b["acct"].get("boons", 0)
    steel = .75 if b["skills"].get("steel_body") else 0
    armor = 2.0 + m.get("armor", 0)
    dr = armor / (armor + 30); vcut = min(.25, .005 * vit)
    f = cap * (1 - resist) * (1 - grade) * pact * (1 - steel) * (1 - dr) * (1 - vcut)
    flee = min(.65, m.get("dodge", 0) + .015 * st["eff"]["agi"])
    return dict(hit=f, hits_to_die=1 / f if f > 0 else 99, max_hp=st["max_hp"], flee=flee, vit=vit, armor=armor, grade=grade,
                lives=e.get("lives", 0))


SMOOTH = [1.4 ** (i / 5) for i in range(5)]


def smooth_score(st, **kw):
    """Expected score with the end-of-fight phase averaged out: the last Emperium can break just before or just after 60 s, so the raw
    score is a staircase in damage. Average score(x m) - log1.4(m) over one full x1.4 cycle."""
    return sum(festival(st, dmul=m, **kw)["score"] - math.log(m, 1.4) for m in SMOOTH) / len(SMOOTH)
