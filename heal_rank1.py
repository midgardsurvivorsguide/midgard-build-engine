"""The rank-1 'Quadrille Champion' (Phenomz, Nv 544 build sheet in rank1_champion/) in heal_model format, plus the user's account."""
import sys, json, copy
sys.path.insert(0, r"<project>\builds\model")
sys.path.insert(0, r"<project>\esqueminhas")
import heal_model as hm


def P(*lines):
    """Potential lines: ('stats', 3, True) = +7% (star), ('stats', 3) = +5%, ('stats', 2) = +4%."""
    return {"tier": 3, "lines": [dict(k=l[0], t=l[1], p=(len(l) > 2 and l[2])) for l in lines]}


def it(iid, cards=(), slots=None, extra=None, refine=10, grade=5, pot=None, trait=None, hel=False):
    leg = hm.I[iid].get("legendary")
    d = dict(id=iid, cards=list(cards), slots=(0 if leg else 3) if slots is None else slots,
             extra_slots=(2 if leg else 1) if extra is None else extra, refine=refine, grade=grade, pot=pot or {}, trait=trait, hel=hel)
    return d


S7 = ("stats", 3, True); S5 = ("stats", 3); S4 = ("stats", 2)


def user_account():
    import save_file as sf
    d = sf.read_profile()[0]
    b = d["tower"]["builds"][10]
    k = b["karma"]
    return dict(marks=int(b["hel_marks"]), boons=int(k["boons"]), gods=list(b["gods"]), karma_altars=list(k.get("altars", [])),
                upgrades={u: int(v) for u, v in d["upgrades"].items()}, tower_power=.5), b


def rank1(L=544, acct=None):
    gear = {
        "weapon": it("stunner", ["mastering_card"] * 4, pot=P(("heal", 3), S5, S7), trait="hunter"),
        "head": it("odin_mask", ["katrinn_card"] * 2, pot=P(S4, S4, S7)),
        "low": it("angel_kiss", [], slots=0, extra=0, refine=0, grade=0, pot=P(S4, S4, S7)),
        "mid": it("sunglasses", ["katrinn_card"] * 4, refine=0, grade=0, pot=P(S4, S4, ("hp", 3)), trait="hunter"),
        "armor": it("odin_blessing", ["angeling_card"] * 2, pot=P(S4, ("boss", 3), S5)),
        "garment": it("odin_mantle", ["nine_tail_card"] * 2, pot=P(S4, S4, ("hp", 2))),
        "shoes": it("odin_boots", ["thief_bug_card"] * 2, pot=P(("mech", 2), ("skill", 3), S4)),
        "shield": it("valkyrja_shield", ["golden_bug_card"] * 2, pot=P(S5, S4, S4)),
        "acc1": it("rosary", ["vitata_card"] * 4, pot=P(S4, S4, S5), trait="hunter"),
        "acc2": it("rosary", ["vitata_card"] * 4, pot=P(S4, S4, S5), trait="hunter"),
        "wings": it("sword_wings", ["satan_morroc_card", "randgris_card"], slots=0, extra=1, refine=10, grade=0, hel=True),
        "soul": it("soul_quadrille", [], slots=0, extra=0, refine=0, grade=0),
    }
    skills = dict(meltdown=180, blessing=180, steel_body=180, heal=180, signum_crucis_x=171, increase_agi=40, divine_judgment=5, call_spirits=5)
    # stats: totals like the save (base included). Fitted so the panel shows STR 111 / AGI 66 / DEX 334 (see calibrate()).
    base = dict(str=1, agi=4, vit=8, int=8, dex=2, luk=7)
    stats = dict(str=85, agi=35, vit=22, int=23, dex=297, luk=21)
    if acct is None: acct = user_account()[0]
    return dict(gear=gear, album=["mastering_card", "hornet_card", "cookie_xmas_card", "vitata_card"], pet="fallen_bishop",
                dishes=["hwergelmir_tonic", "lutie_pancake", "immortal_stew"], pacts=["grace", "vengeance", "overload"], plag="meltdown",
                skills=skills, base=base, stats=stats, L=L, acct=acct, stew_hp=40000, max_skills=6)


if __name__ == "__main__":
    b = rank1()
    st = hm.state(b)
    print("eff", {k: round(v) for k, v in st["eff"].items()})
    print("dmg_mult %.0f (panel: dmg bonus ~+218000%% => ~2181)" % st["dmg_mult"], " crit %.2f crit_dmg %.2f (panel ~15.3)" % (st["crit"], st["crit_dmg"]))
    for k in ["basic_mult", "support", "steel", "signum", "signum_cd", "melt", "judgment", "power", "flow", "delay", "extra", "proc_more",
              "heal_unit", "kind_heal", "critf", "vs", "poison_cap", "risk", "duration_mult", "stat_cap"]:
        v = st[k]; print(" ", k, round(v, 4) if isinstance(v, float) else v)
    print(" effects buff_power %.2f heal_power %.2f proc_power %.2f proc_chance %.2f" % tuple(st["effects"].get(x, 0) for x in ("buff_power", "heal_power", "proc_power", "proc_chance")))
    print(" mods dmg %.2f all_pct %.2f aspd %.2f haste %.2f count %s" % tuple(st["mods"].get(x, 0) for x in ("dmg", "all_pct", "aspd", "haste", "count")))
    r = hm.run(b, detail=True)
    print("festival:", round(r["score"], 2), "emperiums broken %.1f" % r["emperiums"], {k: "%.2e" % v for k, v in r["runs"][0]["parts"].items()})
    print("steady", {k: "%.2e" % v for k, v in hm.steady_dps(st).items()})
