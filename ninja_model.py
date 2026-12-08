"""Midgard Survivors 0.2.7 - Kagerou Throw Shuriken EX festival model (single static boss: the Emperium).
Every constant comes from the decompiled game (see archive/NOTES.md). Expected values, not a frame simulation."""
import math, copy, json, itertools

# ---------- game constants ----------
STR_DMG = .07; INT_SKILL_DMG = .15; SKILL_DMG_MULT = .5
LUK_CRIT = .03; LUK_CRIT_DMG = .025; CRIT_OVER = 1.0
DEX_HASTE = .035; AGI_HASTE = .02; HASTE_SOFT = 4.0
AREA_MAX = 2.5; INT_AREA = .06; AREA_OVER = .5
INT_DOUBLE = .004; INT_DOUBLE_MAX = .25; MULTI_MAX = 3
STAT_CAP = 19  # 10 + Sword Wings +10 (wing_stat_cap 9)
LG_MIRROR = .6; HUNT = 1 + .04 * 19
BROKEN = .3; DEX_SUPPORT = .05; BUFF_DEX_SHARE = .5; BUFF_DMG_SHARE = .25
TIER = {0: 1.0, 1: 1.3, 2: 1.6, 3: 2.0}; REFINE = .15
KAGEROU_DMG = .3; KAGEROU_MORE = 1.2
FREEZE_COMBO = 1.75  # wind vs a freeze-marked boss (water)
ENDOW = 1.25         # kunai element == weapon element (Nakurusa)
THOR = 1.40          # Megingjard at 40 stacks (Emperium breaks are kills)


def steps(over):
    if over <= 5: return over
    if over <= 145: return 5 + (over - 5) * .5
    return 75 + (over - 145) * .25


def lv_mult(level, cap):  # value multiplier of an over-levelled bonus field
    return 1 + .1 * steps(max(0, level - cap))


def soft(h):
    return h / (1 + max(0, h) / HASTE_SOFT)


def capped(v, cap=STAT_CAP):
    return min(v, cap) + max(0, v - cap) * .5


# ---------- build description ----------
BASE = dict(
    count=0, dmg=0, skill_dmg=0, crit=0, crit_dmg=0, haste=0, grade_haste=0, all_pct=0, str_pct=0, luk_pct=0,
    dex_pct=0, agi_pct=0, vs_boss=0, vs_mvp=0, double_cast=0, weak_bonus=0, grade_mult=0, area=0, arrow_dmg=0,
    throw_dmg=0, buff_power=0, wing_broken=0, mirror_extra=0, tower_dmg=0, max_hp_pct=0, aspd=0,
)


def add(m, d, k=1.0):
    for a, b in d.items():
        m[a] = m.get(a, 0) + b * k


def dps(b, detail=False):
    """b: dict with keys mods (summed gear/cards/pot/pet/dish/pacts), lv (skill levels), run (run stat points),
    base (permanent stats), pacts list, marks (Hel marks), plag ('signum'|'wp'), freeze_up (combo uptime),
    broken_up (Poise-break uptime)."""
    m = dict(BASE); add(m, b["mods"])
    share = .5 + .34 * lv_mult(b["lv"].get("lhm", 5), 5)
    add(m, b.get("off", {}), share)
    pacts = b["pacts"]; lv = b["lv"]
    grace = "grace" in pacts
    # skills that add bonuses
    m["throw_dmg"] += .34 * lv_mult(lv["training"], 5)
    m["haste"] += .26 * lv_mult(lv["mastery"], 5)
    if "devotion" in pacts:
        free = 5  # 6 active slots, 1 attack skill
        m["skill_dmg"] += .2 * free; m["haste"] += .08 * free; m["area"] += .1 * free
    if "obsession" in pacts: m["double_cast"] += .4
    if "affinity" in pacts: m["weak_bonus"] += .5
    bp = m["buff_power"] + (.4 if grace else 0)
    m["dmg"] += KAGEROU_DMG + m["tower_dmg"] * 20
    pct = lambda s: m["all_pct"] + m.get(s + "_pct", 0)
    aura = 30 * lv_mult(lv["aura"], 1) * (1 + bp)  # Ninja Aura EX -> run STR and INT
    eff = {s: (capped(b["base"].get(s, 0)) + capped(b["run"].get(s, 0) + (aura if s in ("str", "int") else 0))) * (1 + pct(s))
           for s in ("str", "agi", "vit", "int", "dex", "luk")}
    # damage pools
    dmg_mult = (1 + m["dmg"]) * (1 + m["grade_mult"]) * KAGEROU_MORE * 1.08 ** b["marks"]
    crit = min(1, .03 + LUK_CRIT * eff["luk"] + m["crit"])
    over = max(0, .03 + LUK_CRIT * eff["luk"] + m["crit"] - 1)
    cd = 1.5 + m["crit_dmg"] + LUK_CRIT_DMG * eff["luk"] + over * CRIT_OVER
    critf = (1 - crit) + crit * cd * (1.25 if cd >= 2.5 else 1) * (1 + .25 * .5 if cd >= 5 else 1)
    area_raw = INT_AREA * max(eff["str"], eff["int"]) + m["area"]
    area_over = max(0, area_raw - AREA_MAX)
    amp = 1 + m["skill_dmg"] * SKILL_DMG_MULT
    kind = (1 + area_over * AREA_OVER + INT_SKILL_DMG * eff["str"]) * amp
    spread = 1.0
    if b["plag"] == "wp":
        kind *= 1 + .3 * lv_mult(lv["plag"], 5); spread = 1.1
    frail = 0
    if b["plag"] == "signum":
        frail = .28 * lv_mult(lv["plag"], 5) * (1 + bp * BUFF_DMG_SHARE) * (1 + DEX_SUPPORT * eff["dex"] * BUFF_DEX_SHARE) * (1.5 if grace else 1)
    # per-hit situational
    wb = m["weak_bonus"]
    fu = b.get("freeze_up", .97)
    elem = fu * FREEZE_COMBO * (1 + wb) + (1 - fu) * 1.0
    bu = b.get("broken_up", 0)
    broken = 1 + bu * (BROKEN + m["wing_broken"])
    base_situ = (1 + m["vs_boss"]) * (1 + m["vs_mvp"]) * HUNT * (1 + frail) * (1 if b.get("no_thor") else THOR) * elem * broken
    shuriken = 48 * lv_mult(lv["shuriken"], 1)
    arrow = (1 + m["arrow_dmg"]) * ENDOW * (1 + m["throw_dmg"])
    hit = shuriken * arrow * base_situ * dmg_mult * kind * spread * critf
    N = 6 + int(m["count"]); M = 5 + int(m["count"]) + int(m["mirror_extra"])
    shots = N * (1 + LG_MIRROR * M)
    h = DEX_HASTE * eff["dex"] + AGI_HASTE * eff["agi"] + m["haste"]
    cdm = 1 / (1 + soft(h)) / (1 + m["grade_haste"])
    casts = 1 / (.5 * cdm)
    dc = min(INT_DOUBLE_MAX, INT_DOUBLE * eff["str"]) + m["double_cast"]
    casts *= 1 + min(MULTI_MAX, dc)
    out = hit * shots * casts
    if detail:
        return dict(dps=out, hit=hit, shots=shots, casts_s=casts, cd=.5 * cdm, dc=dc, eff={k: round(v) for k, v in eff.items()},
                    crit=crit, crit_dmg=cd, critf=critf, kind=kind, dmg_mult=dmg_mult, frail=frail, arrow=arrow,
                    situ=base_situ, aura=aura, count=int(m["count"]), shadows=M, haste_raw=h, dmg_pool=m["dmg"],
                    vs_boss=m["vs_boss"], vs_mvp=m["vs_mvp"], skill_dmg=m["skill_dmg"], all_pct=m["all_pct"])
    return out


# ---------- level-up allocation (greedy on marginal log gain) ----------
SKILLS_OL = ["shuriken", "aura", "training", "mastery", "plag", "lhm"]
STATS = ["str", "luk", "dex", "agi"]


def allocate(b, budget, chunk=5, stat_floor=None):
    b = copy.deepcopy(b)
    spent = 0
    base_lv = dict(b["lv"]); base_run = dict(b["run"])
    while spent < budget:
        cur = math.log(dps(b))
        best, gain = None, -1
        for s in SKILLS_OL:
            if s == "plag" and not b["plag"]: continue
            b["lv"][s] += chunk; g = math.log(dps(b)) - cur; b["lv"][s] -= chunk
            if g > gain: best, gain = ("lv", s), g
        for s in STATS:
            b["run"][s] = b["run"].get(s, 0) + chunk; g = math.log(dps(b)) - cur; b["run"][s] -= chunk
            if g > gain: best, gain = ("run", s), g
        b[best[0]][best[1]] = b[best[0]].get(best[1], 0) + chunk
        spent += chunk
    return b


# ---------- Star Potential (33 perfect lines, offhand lines x share) ----------
LINES = {"stats": {"all_pct": .07}, "dmg": {"dmg": .10}, "boss": {"vs_boss": .15}, "skill": {"skill_dmg": .18},
         "crit_dmg": {"crit_dmg": .32}, "double": {"double_cast": .10}, "haste": {"haste": .12}}


def pot_greedy(b, n_lines, n_off=0, share=.5):
    b = copy.deepcopy(b); picks = []
    for i in range(n_lines + n_off):
        tgt = b.setdefault("off", {}) if i >= n_lines else b["mods"]
        cur = math.log(dps(b)); best, gain = None, -9
        for name, d in LINES.items():
            add(tgt, d); g = math.log(dps(b)) - cur; add(tgt, d, -1)
            if g > gain: best, gain = name, g
        add(tgt, LINES[best]); picks.append(best + ("@off" if i >= n_lines else ""))
    return b, picks
