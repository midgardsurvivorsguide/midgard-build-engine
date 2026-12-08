"""Midgard Survivors 0.2.7 - Kagerou basic-attack BLEED build on the festival Emperium (expected values).
Constants and formulas from the decompiled 0.2.7 scripts (player.gd _basic_attack / swing_hits, main.gd damage_enemy,
dots.gd bleed_on / burst, equipment.gd mods). One static boss, nothing hits you."""
import json, math, copy

SCR = r"<home>\AppData\Local\Temp\claude\1224b3864cac2da5\e2b42803-8d04-432d-8def-8f279efc09bb\scratchpad"
G = json.load(open(SCR + r"\data.json", encoding="utf-8"))["game_data"]
I, C, SETS, PL = G["ITEMS"], G["CARDS"], G["SETS"], G["POTENTIAL_LINES"]

TIER = [1.0, 1.3, 1.6, 2.0]; R = 10; STAT_CAP = 19
MIN_DELAY = .08; SOFT_FROM = 20.0; SOFT_POW = .7
NINJA_ASPD, DAGGER_ASPD, DAGGER_DMG, JOB_ASPD, NINJA_ATK = 152.0, 6.0, .9, 4.0, 14.0
KAGEROU_DMG, KAGEROU_MORE = .3, 1.2
DOOM = .3; HEL_MARK = 1.08; HEL_PACT = .5


def steps(o):
    return o if o <= 5 else (5 + (o - 5) * .5 if o <= 145 else 75 + (o - 145) * .25)


def lvm(level, cap):
    return 1 + .1 * steps(max(0, level - cap))


def capped(v):
    return min(v, STAT_CAP) + max(0, v - STAT_CAP) * .5


def keep(c):
    return 1 - c if c <= .8 else .2 / (1 + 5 * (c - .8))


def add(m, d, k=1.0):
    for a, b in (d or {}).items():
        if isinstance(b, (int, float)): m[a] = m.get(a, 0) + b * k


def line(name):
    """Perfect Star Potential line -> (mods, effects)."""
    p = PL[name]; v = p["vals"][-1]
    if p.get("fx"):
        return {}, {k: v for k in p["fx"]}
    key = {"stats": "all_pct", "dmg": "dmg", "basic": "basic_dmg", "crit_dmg": "crit_dmg", "skill": "skill_dmg",
           "haste": "haste", "hp": "max_hp_pct", "proc": "proc_dmg"}[name]
    return {key: v}, {}


TRAIT = {"serrated": {"bleed_hit": .06, "bleed_power": .1}, "hunter": {"vs_boss": .1}, "venom": {"poison_stack": 1, "poison_dmg": .1},
         None: {}}


def piece(slot, iid, cards=(), trait=None, pot=(), slots=None, refine=R, grade=True):
    """Returns (mods, effects) of one equipped piece, before the off-hand share."""
    d = I[iid]; leg = d.get("legendary", False); face = d.get("face", False)
    s = (0 if leg else 3) if slots is None else slots
    if slot == "wings": s = 0  # Sword Wings are 0+1: tier x1.0
    mods, fx = {}, {}
    r = 0 if face else refine
    grow = 1 + .15 * r if "refine" in d else 1.0
    for k, v in (d.get("mods") or {}).items():
        mods[k] = mods.get(k, 0) + (v * TIER[s] * grow if v > 0 else v)
    for k, v in (d.get("refine") or {}).items():
        mods[k] = mods.get(k, 0) + v * r
    if d.get("slot") == "weapon" and grade and not face:
        mods["grade_mult"] = mods.get("grade_mult", 0) + .2
    add(fx, d.get("effects"))
    for c in cards:
        add(mods, C[c].get("mods"), 1.3 if slot == "wings" else 1.0)
        add(fx, C[c].get("effects"))
    add(fx, TRAIT[trait])
    for p in pot:
        m, e = line(p); add(mods, m); add(fx, e)
    return mods, fx


def gather(b):
    """b['gear'] = {slot: dict(item, cards, trait, pot)}; returns summed mods/effects with the off-hand at its share."""
    lv = b["lv"]
    share = .5 + .34 * lvm(lv["lhm"], 5) if lv.get("lhm", 0) > 0 else .5
    mods, fx = {}, {}
    worn = set()
    for slot, g in b["gear"].items():
        if not g: continue
        m, e = piece(slot, g["item"], g.get("cards", ()), g.get("trait"), g.get("pot", ()), g.get("slots"))
        add(mods, m, share if slot == "offhand" else 1.0); add(fx, e)
        worn.add(g["item"])
    if b.get("soul"): add(fx, I[I[b["soul"]].get("soul_of", b["soul"])].get("effects"))
    for sid, st in SETS.items():
        pieces = list(st.get("items") or []) + list(st.get("more") or [])
        n = sum(1 for x in pieces if x in worn)
        if st.get("more"):
            if n >= 2: add(mods, st.get("mods")); add(fx, st.get("effects"))
            if n >= 4: add(mods, st.get("full_mods")); add(fx, st.get("full_effects"))
        elif st.get("items") and all(x in worn for x in st["items"]) and not st.get("cards"):
            add(mods, st.get("mods")); add(fx, st.get("effects"))
    for c in b.get("album", ()):
        add(mods, C[c].get("mods")); add(fx, C[c].get("effects"))
    for src in ("pet", "dishes", "pacts"):
        for x in (b.get(src) or []):
            d = {"pet": G["PETS"], "dishes": G["RECIPES"], "pacts": G["PACTS"]}[src][x]
            add(mods, d.get("mods")); add(fx, d.get("effects"))
    add(mods, b.get("altar_mods")); add(fx, b.get("altar_fx"))
    return mods, fx, share


def dps(b, detail=False):
    mods, fx, share = gather(b)
    lv, pacts = b["lv"], b.get("pacts") or []
    grace = "grace" in pacts
    # skill bonuses (passives)
    lhm = lv.get("lhm", 0); rhm = lv.get("rhm", 0)
    double = fx.get("double", 0) + (.36 * lvm(lhm, 5) if lhm else 0)
    bleed_dmg = fx.get("bleed_dmg", 0) + (.5 * lvm(lhm, 5) if lhm else 0)
    bleed_hit = fx.get("bleed_hit", 0) + ((.1 + .05 * (min(rhm, 5) - 1)) * lvm(rhm, 5) if rhm else 0)
    basic_dmg = mods.get("basic_dmg", 0) + ((.1 + .08 * (min(rhm, 5) - 1)) * lvm(rhm, 5) if rhm else 0)
    bp = fx.get("buff_power", 0) + (.4 if grace else 0)
    aura = 30 * lvm(lv.get("aura", 0), 1) * (1 + .25 * bp) if lv.get("aura", 0) else 0
    pct = lambda s: mods.get("all_pct", 0) + mods.get(s + "_pct", 0)
    base, run = b["base"], b["run"]
    eff = {s: (capped(base.get(s, 0)) + capped(run.get(s, 0) + (aura if s in ("str", "int") else 0))) * (1 + pct(s))
           for s in ("str", "agi", "vit", "int", "dex", "luk")}
    # attack speed -> swings and per-swing power
    wd = 200 - (NINJA_ASPD + DAGGER_ASPD + JOB_ASPD)
    cut = (1 + eff["agi"] * 8) / 35 / 10
    raw = wd * keep(cut) * keep(max(0, mods.get("aspd", 0))) * .02
    swings = 1 / max(MIN_DELAY, raw)
    flow = max(1.0, MIN_DELAY / raw)
    if flow > SOFT_FROM: flow = SOFT_FROM + (flow - SOFT_FROM) ** SOFT_POW
    power = flow / 2 if flow > 2 else 1.0
    mains = min(flow, 2.0)
    count = int(mods.get("count", 0))
    W = mains * power + count * .5 * power + min(9, double) + share
    # blow value
    str_ = eff["str"]
    tongue = 1.75 if "steamed_tongue" in (b.get("dishes") or []) else 1.0
    atk = (NINJA_ATK + (1 + 6 * str_) * .72) * DAGGER_DMG * tongue
    basic_mult = 1 + .07 * str_ + basic_dmg
    dmg_mult = (1 + mods.get("dmg", 0) + KAGEROU_DMG) * (1 + HEL_PACT * b.get("boons", 0) + b.get("altar_risk", 0)) * (1 + mods.get("grade_mult", 0)) \
        * KAGEROU_MORE * HEL_MARK ** b.get("marks", 0)
    crit_raw = .03 + .03 * eff["luk"] + mods.get("crit", 0)
    crit = min(1, crit_raw)
    cd = 1.5 + mods.get("crit_dmg", 0) + .025 * eff["luk"] + max(0, crit_raw - 1)
    critf = (1 - crit) + crit * cd * (1.25 if cd >= 2.5 else 1) * (1 + .25 * .5 if cd >= 5 else 1)
    # target multipliers (each applied once, to blows and to bursts alike)
    ills = 1 + (1 if fx.get("burn_hit", 0) > 0 else 0) + (1 if fx.get("poison_hit", 0) + mods.get("poison_hit", 0) > 0 else 0)
    agony = 1 + .12 * ills if "agony" in pacts else 1
    stacks = 40 * (1 + fx.get("poison_cap", 0)) if fx.get("poison_hit", 0) > 0 else 0
    corrode = 1 + .01 * stacks * (1 + fx.get("poison_amp", 0)) * b.get("poison_up", .95)
    sig = lv.get("signum", 0)
    # Signum is not a Ninja skill: Grace (buff and debuff) does not reach it (player.grace_on)
    frail = .28 * lvm(sig, 5) * (1 + .25 * fx.get("buff_power", 0)) * (1 + .05 * eff["dex"] * .5) if sig else 0
    situ = (1 + fx.get("vs_boss", 0)) * (1 + (DOOM if b.get("doom", True) else 0)) * (1 + mods.get("vs_mvp", 0)) * agony * corrode \
        * (1 + frail * b.get("signum_up", .95))
    # shadows and bleed
    mi = lv.get("mirror", 0)
    shadows = (5 + count + int(fx.get("mirror_extra", 0))) if mi else 0
    shadow_k = .2 * lvm(mi, 1) * shadows if mi else 0
    P = 1 + fx.get("bleed_power", 0); cut_ch = min(1.0, bleed_hit)
    B = 1 + cut_ch * .9 * P * (1 + bleed_dmg)
    # Glacial Heart: freeze marks keep the Emperium marked; Wind blows get the combo x1.75 and weak_bonus,
    # the stored bleed base carries weak_bonus once (bursts are neutral, so no x1.75 on them)
    wb = fx.get("weak_bonus", 0)
    glacial = "glacial_heart" in {g["item"] for g in b["gear"].values() if g}
    fu = .97 if glacial else 0.0
    blow_el = 1 + fu * (1.75 * (1 + wb) - 1)
    stored_el = 1 + fu * wb
    hit = atk * situ * dmg_mult * basic_mult * critf
    direct = swings * W * hit * (1 + shadow_k)
    out = direct * (blow_el + (B - 1) * stored_el)
    if detail:
        return dict(dps=out, bleed_share=1 - blow_el / (blow_el + (B - 1) * stored_el), blow_el=blow_el, stored_el=stored_el, swings=swings, flow=flow, power=power, W=W, count=count, shadows=shadows,
                    shadow_k=shadow_k, share=share, double=double, P=P, BD=bleed_dmg, cut=bleed_hit, B=B, atk=atk,
                    basic_mult=basic_mult, dmg_mult=dmg_mult, crit=crit_raw, crit_dmg=cd, critf=critf, frail=frail, situ=situ,
                    stacks=stacks, corrode=corrode, agony=agony, aura=aura, bp=bp, eff={k: round(v) for k, v in eff.items()},
                    aspd=mods.get("aspd", 0), dmg_pool=mods.get("dmg", 0), vs_boss=fx.get("vs_boss", 0),
                    all_pct=mods.get("all_pct", 0), mirror_dps=swings * W * hit * shadow_k, basic_dps=swings * W * hit)
    return out


def emperiums(total):
    return math.log(.4 * total / 6000 + 1, 1.4)


# ---------------- the friend's record build (PDF "Kagerou 117 Emperiums") ----------------
def friend(pacts=("blood", "agony", "grace"), dishes=("steamed_tongue", "desert_scorpions", "mastela_wine")):
    S7 = ("stats", "stats", "stats")
    gear = {
        "weapon": dict(item="kamaitachi", cards=["argiope_card"] * 4, trait="hunter", pot=("dot", "dot", "boss")),
        "offhand": dict(item="kamaitachi", cards=["apocalips_card"] * 4, trait="serrated", pot=S7),
        "head": dict(item="ribbon", cards=["katrinn_card"] * 4, trait="serrated", pot=("boss", "boss", "dot")),
        "mid": dict(item="sunglasses", cards=["katrinn_card"] * 4, trait="serrated", pot=("dot", "stats", "stats")),
        "low": dict(item="angel_kiss", pot=S7),
        "armor": dict(item="odin_blessing", cards=["angeling_card"] * 2, pot=S7),
        "garment": dict(item="heavenly_maiden_robe", cards=["beelzebub_card"] * 2 + ["nine_tail_card"] * 2, trait="hunter", pot=S7),
        "shoes": dict(item="odin_boots", cards=["kukre_card", "eddga_card"], pot=S7),
        "acc1": dict(item="earring", cards=["vitata_card"] * 4, trait="hunter", pot=S7),
        "acc2": dict(item="earring", cards=["vitata_card"] * 4, trait="hunter", pot=S7),
        "wings": dict(item="sword_wings", cards=["satan_morroc_card"] * 2, pot=S7, slots=0),
    }
    return dict(gear=gear, soul="soul_diabolus_ring", album=["argiope_card", "katrinn_card", "angeling_card", "skel_soldier_card"],
                pet=["mistress"], dishes=list(dishes), pacts=list(pacts), marks=14, boons=11, doom=True,
                altar_risk=.8, altar_mods={"crit": .4, "crit_dmg": .75}, altar_fx={},  # god altars: dmg goes to risk_dmg (karma.take_altar)
                lv=dict(mirror=435, lhm=221, signum=178, aura=169, rhm=1),
                base=dict(str=2, agi=4, vit=2, int=3, dex=27, luk=2), run=dict(str=61, agi=140, vit=53, int=44, dex=143, luk=154))


def record122():
    """Rank 1 Ninja/Kagerou Emperium do servidor: 122 Emperiums (11.73 Sx), jogo 0.2.7, build salva 2026-11-21 20:38.
    Fonte: Downloads/Kagerou 122 Emperiums.pdf (cópia em records/kagerou_122/). Ficha completa: records/kagerou_122/RECORD.md.
    Diferenças para o 117: off-hand Vesper x4 (era Apocalips), Glacial Heart (Vitata x2) no lugar de um Earring,
    Eddga x2 nas botas, Vesper x2 nas Sword Wings, pet Stormy Knight, 17 marcas / 13 boons, níveis maiores."""
    S7 = ("stats", "stats", "stats")
    gear = {
        "weapon": dict(item="kamaitachi", cards=["argiope_card"] * 4, trait="hunter", pot=("dot", "dot", "boss")),
        "offhand": dict(item="kamaitachi", cards=["apocalips_card"] * 4, trait="serrated", pot=S7),  # Vesper Card = apocalips_card
        "head": dict(item="ribbon", cards=["katrinn_card"] * 4, trait="serrated", pot=("boss", "boss", "dot")),
        "mid": dict(item="sunglasses", cards=["katrinn_card"] * 4, trait="serrated", pot=("dot", "stats", "stats")),
        "low": dict(item="angel_kiss", pot=S7),
        "armor": dict(item="odin_blessing", cards=["angeling_card"] * 2, pot=S7),
        "garment": dict(item="heavenly_maiden_robe", cards=["beelzebub_card"] * 2 + ["nine_tail_card"] * 2, trait="hunter", pot=S7),
        "shoes": dict(item="odin_boots", cards=["eddga_card"] * 2, pot=S7),
        "acc1": dict(item="glacial_heart", cards=["vitata_card"] * 2, pot=S7, slots=0),
        "acc2": dict(item="earring", cards=["vitata_card"] * 4, trait="hunter", pot=S7),
        "wings": dict(item="sword_wings", cards=["apocalips_card"] * 2, pot=S7, slots=0),
    }
    # altares (31): Valkyrie x5 -> risk_dmg +1.0; Freyja x5 -> crit +.40, crit_dmg +.75.
    # Odin x6 (proc +180%), Niflheim x5 + Thor x2 (skill_dmg +.9) ficam fora: o modelo não lê essas chaves (igual ao 117).
    return dict(gear=gear, soul="soul_diabolus_ring", album=["argiope_card", "katrinn_card", "angeling_card", "skel_soldier_card"],
                pet=["knight_of_windstorm"], dishes=["steamed_tongue", "desert_scorpions", "mastela_wine"],
                pacts=["blood", "agony", "grace"], marks=17, boons=13, doom=True,
                altar_risk=1.0, altar_mods={"crit": .4, "crit_dmg": .75}, altar_fx={},
                lv=dict(mirror=518, lhm=263, signum=147, aura=238, rhm=1),
                base=dict(str=2, agi=4, vit=2, int=3, dex=27, luk=2), run=dict(str=80, agi=162, vit=73, int=66, dex=180, luk=176))


if __name__ == "__main__":
    for p in [("blood", "agony", "grace"), ("devotion", "agony", "grace")]:
        b = friend(p); d = dps(b, True)
        print(p, "dps %.3e" % d["dps"], "60s %.3e" % (d["dps"] * 60), "emperiums %.1f" % emperiums(d["dps"] * 60))
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items()})
