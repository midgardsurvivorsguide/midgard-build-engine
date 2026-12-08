"""Each guide's build as a Build Planner state, for the "Open in planner" button.

The data comes from the same source the guide page is rendered from, so the planner opens what the page shows:
  kagerou-beginner     beginner_kits_t2.json (the two kits the page draws: "early" and "hell15")
  kagerou-intermediate content_intermediate.GEAR / PRIO + the banish list and album/pacts/dishes of its body
  kagerou-advanced     content_advanced.GEAR + its priority table, banish list and festival setup
  champion-intermediate content_champion_intermediate.GEAR / PRIO / BANISH + its album/pet/pacts/dishes
  champion-advanced    heal_final.json (gear, album, pet, pacts, dishes, plag, priority, bans, skills, stats)

export() writes site/planner/guides.json: {guide id: [{key, label, state}]}. guide_audit.py checks every state.
"""
import collections, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.dirname(HERE)
for p in (HERE, MODEL):
    if p not in sys.path: sys.path.insert(0, p)

PL = json.load(open(os.path.join(HERE, "planner", "data.json"), encoding="utf-8"))
STATS = ["str", "agi", "vit", "int", "dex", "luk"]

SLOT = {"weapon": "weapon", "left hand": "shield", "offhand": "shield", "shield": "shield", "head": "head", "upper face": "mid", "mid": "mid",
        "lower face": "low", "low": "low", "armor": "armor", "cape": "garment", "garment": "garment", "shoes": "shoes",
        "accessory": "acc", "acc": "acc", "acc1": "acc1", "acc2": "acc2", "wings": "wings", "soul": "soul"}
POT_KEY = {"bleed": "dot"}             # guide wording -> planner Star Potential key


class GuideError(Exception):
    pass


# ---------------------------------------------------------------- name -> id lookups
def _names(table):
    return {re.sub(r"\s+card$", "", v["n"].lower() if isinstance(v["n"], str) else v["n"]["en"].lower()): k for k, v in table.items()}


SKILL_BY_NAME = {**_names(PL["plag"]), **_names(PL["skills"])}
CARD_BY_NAME = _names(PL["cards"])
TRAIT_BY_NAME = {(v["n"] if "n" in v else v)["en"].lower(): k for k, v in PL["traits"].items()}


def upgrade_id(name_or_id):
    """'STR' -> 'str', 'Mirror Image EX' -> 'mirror_image', 'signum_crucis_x' -> 'signum_crucis' (the planner lists base skills)."""
    s = str(name_or_id).strip()
    if s.lower() in STATS: return s.lower()
    sid = s if s in PL["skills"] or s in PL["plag"] else None
    if sid is None and s.endswith("_x") and (s[:-2] in PL["skills"] or s[:-2] in PL["plag"]): sid = s[:-2]
    if sid is None:
        base = re.sub(r"\s+ex$", "", s.lower())
        sid = SKILL_BY_NAME.get(base) or (base.replace(" ", "_") if base.replace(" ", "_") in PL["skills"] else None)
    if not sid: raise GuideError("unknown upgrade: %r" % name_or_id)
    return sid


def trait_id(name):
    if not name or name in ("—", "-"): return None
    n = (name if isinstance(name, str) else name["en"]).lower()
    for en, k in TRAIT_BY_NAME.items():
        if n.startswith(en): return k
    raise GuideError("unknown trait: %r" % name)


def cards_from_html(h):
    """'<i class="ico i-card_argiope ..."></i><b>4×</b> Argiope' -> ['argiope_card'] * 4. A chip with no icon is looked up by name."""
    out = []
    for chip in re.findall(r'<span class="cd">(.*?)</span>', h or ""):
        m = re.search(r"<b>(\d+)×</b>\s*(.*)$", chip)
        if not m: raise GuideError("card chip: %r" % chip)
        n, name = int(m.group(1)), m.group(2).strip()
        ic = re.search(r"i-card_(\w+)", chip)
        cid = CARD_BY_NAME.get(name.lower()) or (ic.group(1) + "_card" if ic else None)
        if name.lower() in ("mvp card", "carta de mvp"): cid = None      # "any MVP card": nothing specific to put in the planner
        if cid is None:
            if name.lower() in ("mvp card", "carta de mvp"): continue
            raise GuideError("unknown card: %r" % name)
        out += [cid] * n
    return out


# ---------------------------------------------------------------- items
def item(slot, iid, cards=(), trait=None, pot=(), refine=0, grade=0, slots=None, extra=None):
    """A planner gear entry. Normal items roll 3 natural slots (best stat tier); legendaries, uniques and wings have none,
    so every card socket on them is an extra one (planner natSlots/extraCap/sockets)."""
    if slot == "soul" and not iid.startswith("soul_"): iid = "soul_" + iid
    it = PL["items"].get(iid)
    if not it: raise GuideError("unknown item: %s" % iid)
    slotless = it["s"] == "soul" or (it["s"] == "low" and it.get("face"))
    no_roll = it["r"] in ("l", "u") or bool(it.get("wings"))
    cards = [c for c in cards if c]
    if slots is None: slots = 0 if (it["s"] == "soul" or no_roll) else (it["fs"] if "fs" in it else 3)
    wing = 1 if it.get("wings") and refine >= 5 else 0
    if extra is None: extra = max(0, len(cards) - slots - wing) if not slotless else 0
    return {"id": iid, "refine": refine, "slots": slots, "extra": extra, "grade": grade, "cards": cards,
            "trait": trait, "pot": [{"k": POT_KEY.get(k, k), "t": t} for k, t in pot]}


def place(gear, slot, entry):
    if slot == "acc": slot = "acc1" if "acc1" not in gear else "acc2"
    if slot in gear: raise GuideError("slot used twice: " + slot)
    gear[slot] = entry


def from_rows(rows, parse):
    gear = {}
    for r in rows:
        slot, entry = parse(r)
        place(gear, slot, entry)
    return gear


def num(text, pat):
    m = re.search(pat, text or "")
    return int(m.group(1)) if m else 0


def prio_rows(rows, ban_when_limit=True):
    """(id or None, name, limit) rows of a guide table -> planner prio. '∞' / None = no limit; the guides banish at the limit."""
    out = []
    for k, n, lim in rows:
        lim = 0 if lim in (None, "∞", "") else int(lim)
        out.append({"id": upgrade_id(k or n), "lim": lim, "ban": bool(lim) and ban_when_limit})
    return out


def state(cls, name, gear, *, album=(), pet="", pacts=(), dishes=(), plag=(), prio=(), banish=(), reborn=True, **extra):
    s = {"v": 1, "cls": cls, "name": name, "reborn": reborn, "towerTop": 100, "gear": gear,
         "pacts": list(pacts), "dishes": list(dishes), "chef": 3, "pet": pet or "", "album": list(album), "albumLv": 3,
         "plag": list(plag), "prio": list(prio), "banish": [upgrade_id(b) for b in banish], "favs": [], "holy": 20, "fill": True}
    s.update(extra)
    return s


# ---------------------------------------------------------------- the guides
def kagerou_beginner():
    kits = json.load(open(os.path.join(MODEL, "beginner_kits_t2.json"), encoding="utf-8"))
    banish = ["throw_shuriken", "throw_huuma", "flaming_petals", "shuriken_training", "kunai_explosion", "kunai_splash", "cross_slash",
              "killing_strike", "exploding_dragon", "huuma_storm", "meikyou_shisui", "STR", "INT"]
    # page: Left Hand Mastery above the stats, Mirror Image / Signum / Ninja Aura with a ~145-150 limit, then the small skills
    prio = prio_rows([("left_hand_mastery", "", None), ("ninja_aura", "", "150"), ("mirror_image", "", "145"), ("signum_crucis", "", "145"),
                      ("first_aid", "", "4"), ("cicada_skin_shed", "", "3"), ("right_hand_mastery", "", "1")])
    out = []
    for key, label in (("early", {"en": "Early kit", "pt": "Kit inicial", "es": "Kit inicial", "zh": "初期配置"}),
                       ("hell15", {"en": "Hell 15 kit", "pt": "Kit Hell 15", "es": "Kit Hell 15", "zh": "Hell 15 配置"})):
        k = kits[key]
        gear = {}
        for slot, (iid, cards, trait, pot) in k["gear"].items():
            place(gear, SLOT[slot], item(SLOT[slot], iid, cards, trait, [(p, 2) for p in pot], refine=10))   # page: +4% all stats = tier 2
        if k.get("soul"): place(gear, "soul", item("soul", k["soul"]))
        out.append(dict(key=key, label=label, state=state("kagerou", "Kagerou " + label["en"], gear, album=k["album"], pet=(k["pet"] or [""])[0],
                                                          pacts=k["pacts"], dishes=k["dishes"], plag=["signum_crucis"], prio=prio, banish=banish, reborn=False)))
    return out


def kagerou_intermediate():
    import content_intermediate as m
    def parse(r):
        slot, iid, _n, rf, cards, trait, _w = r
        return SLOT[slot], item(SLOT[slot], iid, cards_from_html(cards), trait_id(trait), refine=num(rf if isinstance(rf, str) else rf["en"], r"\+(\d+)"))
    banish = ["STR", "VIT", "INT", "Throw Shuriken", "Throw Huuma", "Flaming Petals", "Shuriken Training", "Kunai Explosion", "Kunai Splash",
              "Cross Slash", "Final Strike", "Exploding Dragon", "Huuma Storm"]
    # page: album "Angeling · Vitata and 2 more cards" (the other two are free), pacts Blood/Agony/Grace, dishes Stew/Scorpions/Wine
    s = state("kagerou", "Kagerou Intermediate", from_rows(m.GEAR, parse), album=["angeling_card", "vitata_card"],
              pacts=["blood", "agony", "grace"], dishes=["immortal_stew", "desert_scorpions", "mastela_wine"], plag=["signum_crucis"],
              prio=prio_rows(m.PRIO), banish=banish, reborn=False)
    return [dict(key="main", label=None, state=s)]


def kagerou_advanced():
    import content_advanced as m
    def parse(r):
        slot, iid, _n, rf, cards, trait, pots, _w = r
        txt = rf["en"]
        pot = [(k, 4) for n, k in pots for _ in range(int(n))]          # page: +7% all stats / +30% bleed = perfect (7★) lines
        return SLOT[slot.lower()], item(SLOT[slot.lower()], iid, cards_from_html(cards), trait_id(trait), pot,
                                        refine=num(txt, r"\+(\d+)"), grade=5 if "grade S" in txt else 0)
    banish = ["Throw Shuriken", "Throw Huuma", "Flaming Petals", "Kunai Explosion", "Kunai Splash", "Cross Slash", "Final Strike",
              "Exploding Dragon", "Huuma Storm", "Meikyou Shisui", "Shuriken Training", "INT"]
    prio = prio_rows([(k, n if not k else "", lim) for k, n, lim in m.PRIO])
    # festival setup of the rank-1 record (Stormy Knight = knight_of_windstorm, Blood/Agony/Grace, Tongue/Scorpions/Wine)
    s = state("kagerou", "Kagerou Bleed (Advanced)", from_rows(m.GEAR, parse),
              album=["angeling_card", "katrinn_card", "argiope_card", "skel_soldier_card"], pet="knight_of_windstorm",
              pacts=["blood", "agony", "grace"], dishes=["steamed_tongue", "desert_scorpions", "mastela_wine"], plag=["signum_crucis"],
              prio=prio, banish=banish, reborn=False)
    return [dict(key="main", label=None, state=s)]


def high_priest_beginner():
    import content_high_priest_beginner as m
    return champion_beginner(m, "high_priest", "High Priest",
                             [(k, "", None) for k, _ in m.P1])


def champion_beginner(m=None, cls="champion", title="Champion", p1=None):
    """Champion and High Priest beginner pages: a starter kit (phase 1) and a Hell 15 kit (phase 2, Heal)."""
    import importlib
    m = m or importlib.import_module("content_champion_beginner")
    out = []
    for key, label in (("early", {"en": "Starter kit", "pt": "Kit inicial", "es": "Kit inicial", "zh": "新手套裝"}),
                       ("hell15", {"en": "Hell 15 kit", "pt": "Kit Hell 15", "es": "Kit Hell 15", "zh": "Hell 15 配置"})):
        k = m.KITS[key]
        gear = {}
        for slot, iid, cards, trait, pot in k["gear"]:   # page: purple +4% all stats = tier 2
            place(gear, slot, item(slot, iid, [c + "_card" for c in cards], trait, [(p, 2) for p in pot], refine=0 if slot == "soul" else k["refine"]))
        heal = key == "hell15"
        p1 = p1 or [("combo_finish", "", None), ("blessing", "", None), ("signum_crucis", "", None), ("increase_agi", "", None),
                    ("triple_attack", "", None), ("chain_combo", "", None), ("call_spirits", "", None), ("iron_hand", "", None),
                    ("steel_body", "", None), ("heal", "", None)]
        prio = prio_rows(m.PRIO_HEAL) if heal else prio_rows(p1, ban_when_limit=False)
        out.append(dict(key=key, label=label, state=state(cls, title + " " + label["en"], gear, album=k["album"], pet=k["pet"],
                                                          pacts=k["pacts"], dishes=k["dishes"], plag=["meltdown"] if heal else [], prio=prio,
                                                          banish=m.BANISH_HEAL if heal else getattr(m, "BANISH_COMBO", None) or m.BANISH_P1, reborn=True)))
    return out


def champion_intermediate():
    import content_champion_intermediate as m
    def parse(r):
        slot, iid, _n, rf, cards, trait, _w = r
        return SLOT[slot], item(SLOT[slot], iid, cards_from_html(cards), trait_id(trait), refine=num(rf if isinstance(rf, str) else rf["en"], r"\+(\d+)"))
    s = state("champion", "Quadrille Champion (Hell 15)", from_rows(m.GEAR, parse),
              album=["angeling_card", "katrinn_card", "vitata_card", "nine_tail_card"], pet="cookie_xmas",
              pacts=["overload", "vengeance", "grace"], dishes=["immortal_stew", "mastela_wine", "lutie_pancake"], plag=["meltdown"],
              prio=prio_rows(m.PRIO), banish=m.BANISH)
    return [dict(key="main", label=None, state=s)]


def champion_advanced():
    F = json.load(open(os.path.join(MODEL, "heal_final.json"), encoding="utf-8"))
    from calc.engine.game import Game
    g = Game()
    top = g.K["MAX_SKILL_LEVEL"]
    back = {ev["to"]: sid for sid, ev in g.G.get("EVOLUTIONS", {}).items()}
    gear = {}
    for slot, x in F["build"]["gear"].items():   # same pieces as the page (F["gear"]), with the slot counts
        if not x: continue
        lines = [(l["k"], 4 if l.get("p") else int(l["t"])) for l in ((x.get("pot") or {}).get("lines") or [])]
        iid = "hel_wings" if x.get("hel") else x["id"]
        place(gear, slot, item(slot, iid, x.get("cards") or [], x.get("trait"), lines, refine=int(x.get("refine", 0)), grade=int(x.get("grade", 0)),
                               slots=int(x.get("slots", 0)), extra=int(x.get("extra_slots", 0))))
    b = F["build"]
    skl = {}
    for sid, lv in b["skills"].items():          # the planner takes the total picks: an EX at level n was picked top + n - 1 times
        if sid in back: skl[back[sid]] = top + int(lv) - 1
        else: skl[sid] = int(lv)
    gods = dict(collections.Counter(b["acct"].get("gods", [])))
    base = {k: int(b["base"].get(k, 0)) for k in STATS}
    run = {k: int(b["stats"][k]) - base[k] for k in STATS}
    prio = [{"id": upgrade_id(p["id"]), "lim": int(p["limit"] or 0), "ban": bool(p["limit"])} for p in F["priority"]]  # page: "yes" at every limit
    s = state("champion", "Quadrille Champion (Emperium)", gear, album=F["album"], pet=F["pet"], pacts=F["pacts"], dishes=F["dishes"],
              plag=[F["plag"]], prio=prio, banish=F["bans"], lv=int(b["L"]), base=base, run=run, skl=skl,
              acct={"marks": int(b["acct"]["marks"]), "boons": int(b["acct"]["boons"]), "gods": gods, "upFull": True, "stew": int(b.get("stew_hp", 0))})
    return [dict(key="main", label=None, state=s)]


def from_engine(b):
    """A build in the damage engine's format (calc/builds/*) -> planner gear, skills, stats and account (same rules as champion_advanced)."""
    from calc.engine.game import Game
    g = Game()
    top = g.K["MAX_SKILL_LEVEL"]
    back = {ev["to"]: sid for sid, ev in g.G.get("EVOLUTIONS", {}).items()}
    gear = {}
    for slot, x in b["gear"].items():
        if not x: continue
        lines = [(l["k"], 4 if l.get("p") else int(l["t"])) for l in ((x.get("pot") or {}).get("lines") or [])]
        iid = "hel_wings" if x.get("hel") else x["id"]
        place(gear, slot, item(slot, iid, x.get("cards") or [], x.get("trait"), lines, refine=int(x.get("refine", 0)), grade=int(x.get("grade", 0)),
                               slots=int(x.get("slots", 0)), extra=int(x.get("extra_slots", 0))))
    skl = {(back[sid] if sid in back else sid): (top + int(lv) - 1 if sid in back else int(lv)) for sid, lv in b["skills"].items()}
    base = {k: int(b["base"].get(k, 0)) for k in STATS}
    run = {k: int(b["stats"][k]) - base[k] for k in STATS}
    acct = {"marks": int(b["acct"]["marks"]), "boons": int(b["acct"]["boons"]), "gods": dict(collections.Counter(b["acct"].get("gods", []))),
            "upFull": True, "stew": int(b.get("stew_hp", 0))}
    return gear, dict(lv=int(b["L"]), base=base, run=run, skl=skl, acct=acct)


def high_priest_advanced():
    """Mochi's High-Priest Quadrille: the engine build (calc/builds/hp_quadrille, Base Lv 555) + the page's priority and banishes."""
    import content_high_priest as m
    from calc.builds import hp_quadrille as H
    b = H.build(H.DEFAULT_LEVEL)
    gear, ch = from_engine(b)
    s = state("high_priest", "High-Priest Quadrille (Mochi)", gear, album=b["album"], pet=b["pet"], pacts=b["pacts"], dishes=b["dishes"],
              plag=[b["plag"]] if b.get("plag") else [], prio=prio_rows(m.PRIO), banish=m.BANISH,
              noEvo=["signum_crucis"], **ch)   # Mochi's result screen: Signum Crucis 150, not evolved (evolving is a level-up choice)
    return [dict(key="main", label=None, state=s)]


def run_guide(gid):
    """content_runs pages: each game export as a planner state, with the run's priority, banishes and favourites."""
    import content_runs as m
    p, out = m.RUNS[gid], []
    for code, label in zip(p["codes"], p["names"]):
        d = m.load(code); s = dict(d["state"]); prio, ban, favs = m.auto(d)
        known = lambda i: i in STATS or i in PL["skills"] or i in PL["plag"]
        s["prio"] = [{"id": m.rid(r), "lim": int(r["lim"] or 0), "ban": bool(r["ban"])} for r in prio if known(m.rid(r))]
        s["banish"] = [b for b in ban if known(b)]; s["favs"] = [f for f in favs if known(f)]
        s["name"] = "%s: %s" % (p["title"]["en"], label["en"]) if len(p["codes"]) > 1 else p["title"]["en"]
        btn = p.get("btn", [None])[len(out)] if p.get("btn") else None
        out.append(dict(key=code.lower(), label={l: btn for l in label} if btn else label, state=s))
    return out


def run_beginner(gid, cls):
    """content_beg_kits pages: the starter kit and, when there is a Hell 15 export, that run."""
    import content_beg_kits as KB
    import content_runs as R
    k, gear = KB.K[gid], {}
    for s, i in k["kit"]: place(gear, s, item(s, i, refine=k["refine"]))
    trans = R.beg_names(R.BEG[gid])[2]["name"]
    known = lambda i: i in STATS or i in PL["skills"] or i in PL["plag"]
    lim = dict(k["lim"])
    ids = list(dict.fromkeys(k["early"] + k["late"] + [a for a, _ in k["lim"]]))
    prio = [{"id": i, "lim": int(lim.get(i, 0)), "ban": False} for i in ids if known(i)]
    out = [dict(key="early", label={"en": "Starter kit", "pt": "Kit inicial", "es": "Kit inicial", "zh": "新手套裝"},
                state=state(cls, trans + " Starter kit", gear, album=[c + "_card" for c in k["album"]], pet="", pacts=k["pactnow"], dishes=k["dishes"],
                            plag=[k["plag"]] if k["plag"] else [], prio=prio, reborn=True))]
    if k["hell"]:
        e = next(x for x in run_guide(gid.replace("beginner", "intermediate")) if x["key"] == k["hell"].lower())
        out.append(dict(e, key="hell15", label={"en": "Hell 15 kit", "pt": "Kit Hell 15", "es": "Kit Hell 15", "zh": "Hell 15 配置"}))
    return out


GUIDES = {"kagerou-beginner": kagerou_beginner, "kagerou-intermediate": kagerou_intermediate, "kagerou-advanced": kagerou_advanced,
          "champion-beginner": champion_beginner, "high-priest-beginner": high_priest_beginner, "champion-intermediate": champion_intermediate, "champion-advanced": champion_advanced,
          "high-priest-advanced": high_priest_advanced}
for _g in ("paladin-intermediate", "whitesmith-intermediate", "assassin-cross-intermediate", "spirit-handler-advanced", "stalker-advanced"):
    GUIDES[_g] = (lambda g=_g: run_guide(g))


for _g in ("assassin-cross", "stalker", "whitesmith", "creator"):
    GUIDES[_g + "-beginner"] = (lambda g=_g: run_beginner(g + "-beginner", g.replace("-", "_")))


def collect():
    import os                                                    # build.py draft pages (local only) stay out of guides.json
    hide = set() if os.environ.get("SHOW_DRAFTS") else {"stalker-advanced"}
    return {gid: fn() for gid, fn in GUIDES.items() if gid not in hide}


def export(path=os.path.join(HERE, "planner", "guides.json")):
    data = collect()
    json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    return data


if __name__ == "__main__":
    d = export()
    print({k: [e["key"] for e in v] for k, v in d.items()})
