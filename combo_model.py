"""Champion basic-attack COMBO build on the festival Emperium (0.2.7, expected values).
Uses the calibrated bleed_model machinery (gear, swings, crit, account multipliers) with the Monk combo from main.gd monk_combo:
  Raging Trifecta 3 hits x1, Raging Quadruple 4 hits x chain_combo, Raging Thrust x combo_finish (+60% line, same target),
  every combo hit x(1 + 0.04*charges) x swing_hits^0.7, x(1+0.05*fury) with Berserk Knuckle (max x2),
  all are 'basic' damage: Blood pact / serrated bleed, Glacial freeze rolls, no Lex. Chain Crush banished so charges sit at 30.
Cycle ~1.5 s (0.09 s per hit, 0.25 s gaps)."""
import sys, math, copy, json
sys.path.insert(0, r"<project>\builds\model")
import bleed_model as bm
from bleed_model import I, C, G, lvm, capped, keep, gather, emperiums

ACO_ASPD, TRANS = 140.0, 7.0
ACO_ATK = 12.0
CH_DMG, CH_MORE = .30, 1.3
# monk_combo timers: 3 hits x 0.09 s, 0.25 s gap, 4 hits x 0.09 s, 0.25 s gap, Raging Thrust; then the next swing (<=0.08 s, avg 0.04)
CYCLE = 3 * .09 + .25 + 4 * .09 + .25 + .04
KI_CHAIN, KI_DMG = .35, .5  # Critical Explosion ki_chain at Lv5 (not an over-level field); alone, the chain hits the same target


def pas(base, per, lv):
    """Passive value at level lv (cap 5, then over-level steps)."""
    return (base + per * (min(lv, 5) - 1)) * lvm(lv, 5) if lv > 0 else 0.0


def dps(b, detail=False):
    mods, fx, _ = gather(b)
    lv, pacts = b["lv"], b.get("pacts") or []
    grace = "grace" in pacts
    bp = fx.get("buff_power", 0) + (.4 if grace else 0)
    pct = lambda s: mods.get("all_pct", 0) + mods.get(s + "_pct", 0)
    base, run = b["base"], b["run"]
    eff = {s: (capped(base.get(s, 0)) + capped(run.get(s, 0))) * (1 + pct(s)) for s in ("str", "agi", "vit", "int", "dex", "luk")}
    dexbuff = 1 + .05 * eff["dex"] * .5
    dmg = mods.get("dmg", 0) + CH_DMG
    _pl = b.get("plag"); _pv = lv.get("plag", 0)
    _bm = (1 + bp * .25) * dexbuff
    if _pv and _pl in ("edp", "over_thrust"): dmg += ((.2, .06) if _pl == "edp" else (.08, .04))[0] * 0 + pas(*((.2, .06) if _pl == "edp" else (.08, .04)), _pv) * _bm
    if lv.get("blessing"): dmg += .24 * lvm(lv["blessing"], 5) * (1 + bp * .25) * dexbuff
    crit_add = crit_dmg_add = 0
    if lv.get("ce"):
        # skills.gd 'fury': value * buff_boost_dmg() = 1 + buff_power*0.25 (no Grace, no DEX)
        crit_add = .1 * lvm(lv["ce"], 5) * (1 + fx.get("buff_power", 0) * .25); crit_dmg_add = .7 * lvm(lv["ce"], 5) * (1 + fx.get("buff_power", 0) * .25)
    spheres = 5
    aspd = mods.get("aspd", 0) + .02 * spheres
    if _pv and _pl in ("adrenaline_rush", "assassin_cross_sunset"): aspd += pas(.1, .04, _pv) * _bm
    if _pv and _pl == "venom_splasher": fx["bleed_dmg"] = fx.get("bleed_dmg", 0) + pas(.1, .08, _pv)
    if _pv and _pl == "double_attack": fx["double"] = fx.get("double", 0) + pas(.15, .07, _pv)
    if lv.get("agi_up"): aspd += .17 * lvm(lv["agi_up"], 5) * (1 + bp * .25) * dexbuff
    wd = 200 - (ACO_ASPD + TRANS)
    cut = (1 + eff["agi"] * 8) / 35 / 10
    raw = wd * keep(cut) * keep(max(0, aspd)) * .02
    swings = 1 / max(bm.MIN_DELAY, raw)
    flow = max(1.0, bm.MIN_DELAY / raw)
    if flow > bm.SOFT_FROM: flow = bm.SOFT_FROM + (flow - bm.SOFT_FROM) ** bm.SOFT_POW
    power = flow / 2 if flow > 2 else 1.0
    mains = min(flow, 2.0)
    count = int(mods.get("count", 0))
    W = mains * power + count * .5 * power + min(9, fx.get("double", 0))
    S = max(1.0, flow) ** .7
    str_ = eff["str"]
    lone = 5 if "solitude" in pacts else 0  # no attack skills: the combo and Chain Crush are combo_only
    tongue = 1.75 if "steamed_tongue" in (b.get("dishes") or []) else 1.0
    atk0 = ACO_ATK + (1 + 6 * str_) * .72
    plag, pl = b.get("plag"), lv.get("plag", 0)  # one Plagiarism skill (Save.plagiarism_pick); copied skills get Grace (player.grace_on)
    if plag == "aura_blade" and pl: atk0 *= 1 + pas(.2, .05, pl)   # effects.aura_blade multiplies basic_atk(), combo hits included
    atk = atk0 * tongue  # Steamed Tongue: _tongue_now is reset to 1 at the end of each swing, so combo hits never get it
    basic_mult = 1 + .07 * str_ + mods.get("basic_dmg", 0) + pas(.08, .08, lv.get("iron", 0)) + pas(.03, .01, lv.get("spirits", 1)) * spheres + .12 * lone
    dmg_mult = (1 + dmg) * (1 + bm.HEL_PACT * b.get("boons", 0) + b.get("altar_risk", 0)) * (1 + mods.get("grade_mult", 0)) \
        * CH_MORE * bm.HEL_MARK ** b.get("marks", 0)
    crit_raw = .03 + .03 * eff["luk"] + mods.get("crit", 0) + crit_add + .04 * lone
    crit = min(1, crit_raw)
    cd = 1.5 + mods.get("crit_dmg", 0) + crit_dmg_add + .025 * eff["luk"] + max(0, crit_raw - 1)
    critf = (1 - crit) + crit * cd * (1.25 if cd >= 2.5 else 1) * (1 + .25 * .5 if cd >= 5 else 1)
    bleeding = fx.get("bleed_hit", 0) > 0
    ills = (1 if bleeding else 0) + (1 if fx.get("burn_hit", 0) > 0 else 0) + (1 if fx.get("poison_hit", 0) + mods.get("poison_hit", 0) > 0 else 0)
    agony = 1 + .12 * ills if "agony" in pacts else 1
    sig = lv.get("signum", 0)
    # Signum EX (Divine Judgment), an Acolyte skill: Grace reaches it (same as the Asura page)
    frail = .4 * lvm(sig, 1) * 1.5 * (1 + bp * .25) * dexbuff * (1.5 if grace else 1) if sig else 0
    stacks = 40 * (1 + fx.get("poison_cap", 0)) if fx.get("poison_hit", 0) + mods.get("poison_hit", 0) > 0 else 0
    corrode = 1 + .01 * stacks * (1 + fx.get("poison_amp", 0)) * .95
    situ = corrode * (1 + fx.get("vs_boss", 0)) * (1 + (bm.DOOM if b.get("doom", True) else 0)) * (1 + mods.get("vs_mvp", 0)) * agony * (1 + frail)
    # combo
    chain = pas(3.2, .7, lv.get("chain", 1)); fin = pas(8.0, 2.0, lv.get("finish", 1))
    charges = 30 if not lv.get("crush") else 8
    ch = 1 + .04 * charges
    fury = 2.0 if any(g and g["item"] == "berserk_knuckle" for g in b["gear"].values()) else 1.0
    combo_hits = (3 + 4 * chain + 1.6 * fin) * ch * S * fury
    combo_n = 3 + 4 + 2  # combo hit events per cycle (for freeze rolls)
    P = 1 + fx.get("bleed_power", 0); cut_ch = min(1.0, fx.get("bleed_hit", 0))
    B = 1 + cut_ch * .9 * P * (1 + fx.get("bleed_dmg", 0))
    wb = fx.get("weak_bonus", 0)
    glacial = "glacial_heart" in {g["item"] for g in b["gear"].values() if g}
    events = swings * (mains + count) + combo_n / CYCLE
    fu = (1 - math.exp(-min(12.5, events * .06))) if glacial else 0.0
    blow_el = 1 + fu * (1.75 * (1 + wb) - 1)
    stored_el = 1 + fu * wb
    unit = atk0 * basic_mult * dmg_mult * critf * situ
    ki = KI_CHAIN * crit * KI_DMG if lv.get("ce") else 0  # chained ki hit: tag critical_explosion, so no Berserk fury
    basic = swings * W * unit * tongue * (1 + ki)
    combo = combo_hits / CYCLE * unit * (1 + ki / fury)
    out = (basic + combo) * (blow_el + (B - 1) * stored_el)
    if detail:
        return dict(dps=out, basic_share=basic / (basic + combo), swings=swings, flow=flow, S=S, W=W, count=count, chain=chain, fin=fin,
                    ch=ch, fury=fury, B=B, atk=atk, basic_mult=basic_mult, dmg_mult=dmg_mult, crit=crit_raw, crit_dmg=cd, critf=critf,
                    frail=frail, situ=situ, blow_el=blow_el, fu=fu, aspd=aspd, eff={k: round(v) for k, v in eff.items()}, bp=bp,
                    emperiums=emperiums(out * 60))
    return out


def start(L=530, marks=14, boons=11):
    S7 = ("stats", "stats", "stats")
    g = lambda item, cards=(), trait=None, pot=S7, slots=None: dict(item=item, cards=list(cards), trait=trait, pot=pot, slots=slots)
    gear = {"weapon": g("berserk_knuckle", ["vanberk_card"] * 2, slots=0),
            "head": g("ribbon", ["katrinn_card"] * 4, "serrated"), "mid": g("sunglasses", ["katrinn_card"] * 4, "serrated"),
            "low": g("fish_in_mouth"), "armor": g("odin_blessing", ["angeling_card"] * 2, slots=0),
            "garment": g("heavenly_maiden_robe", ["nine_tail_card"] * 4, "hunter"), "shoes": g("odin_boots", ["eddga_card"] * 2, slots=0),
            "acc1": g("glacial_heart", ["vitata_card"] * 2, slots=0), "acc2": g("earring", ["vitata_card"] * 4, "hunter"),
            "wings": g("sword_wings", ["satan_morroc_card"] * 2, slots=0)}
    return dict(gear=gear, soul=None, album=[], pet=["mistress"], dishes=["steamed_tongue", "desert_scorpions", "mastela_wine"],
                pacts=["blood", "affinity", "grace"], marks=marks, boons=boons, doom=True, altar_risk=.8,
                altar_mods={"crit": .4, "crit_dmg": .75}, altar_fx={},
                lv=dict(chain=100, finish=100, iron=20, spirits=20, signum=50, blessing=50, agi_up=50, ce=10, triple=5),
                base=dict(str=2, agi=4, vit=2, int=3, dex=27, luk=2), run=dict(str=100, agi=100, vit=53, int=0, dex=100, luk=100), L=L)


if __name__ == "__main__":
    b = start()
    d = dps(b, True)
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items()})


def survival(b, hell=15, oath=20):
    """One plain monster hit at Hell `hell` / Oath `oath`, as a share of max HP, after every cut (player.gd take_damage).
    Hell 15 monsters out-hit the cap, so a plain hit is always the cap."""
    mods, fx, _ = gather(b)
    pct = mods.get("all_pct", 0) + mods.get("vit_pct", 0)
    vit = (capped(b["base"].get("vit", 0)) + capped(b["run"].get("vit", 0))) * (1 + pct)
    cap = 1.0 + max(0, hell - 10) * .1 + .04 * oath           # main.gd mob_hit_cap (share 1.0 at Hell 15)
    resist = min(.5, .01 * vit)                                 # hit_resist
    garment_s = .15 if b["gear"].get("garment") else 0         # equipment.gd grade bonus: garment S = grade_hit 0.15
    grade = min(.5, mods.get("grade_hit", 0) + garment_s)
    pact = 1 + .2 * b.get("boons", 0)                           # Hel's Pact: +20% taken per boon
    steel = .75 if b["lv"].get("steel", 5) >= 1 else 0          # Steel Body: guard x buff power x DEX hits the 0.75 cap
    armor = 2.0 + mods.get("armor", 0)
    dr = armor / (armor + 30)
    vcut = min(.25, .005 * vit)
    f = cap * (1 - resist) * (1 - grade) * pact * (1 - steel) * (1 - dr) * (1 - vcut)
    return dict(hit=f, vit=vit, cap=cap, resist=resist, grade=grade, pact=pact, armor=armor, dr=dr, vcut=vcut)
