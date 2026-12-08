"""Exports the build planner's data from the game (0.2.15): items, cards, traits, Star Potential, grades and the
loadout rules, with names and descriptions in EN / PT / ES / zh-TW from the game's own .po files.
Writes site/planner/data.json and site/planner/icons/*.png (item icons and card art, small)."""
import io, json, os, sys
sys.path.insert(0, r"<project>\Midgard Editor")
import game_files as gf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "site", "planner")
P = gf.Packs(r"<project>\MidgardSurvivors.pck")
G = json.load(open(os.path.join(HERE, "game_src", "data_0215.json"), encoding="utf-8"))["game_data"]


def unq(s):
    return json.loads('"' + s + '"')


def po(lang):
    out, mid = {}, None
    for line in P.get(f"locale/{lang}.po").decode("utf-8", "replace").splitlines():
        if line.startswith("msgid "):
            mid = unq(line[7:-1])
        elif line.startswith("msgstr ") and mid is not None:
            if line[8:-1]:
                out[mid] = unq(line[8:-1])
            mid = None
    return out


PO = {"en": po("en"), "pt": po("pt"), "zh": po("zh_TW")}


def tr(es):
    """{'en','pt','es','zh'} for a Spanish source string; English is the fallback for missing translations."""
    if not es:
        return None
    en = PO["en"].get(es, es)
    return {"en": en, "pt": PO["pt"].get(es, en), "es": es, "zh": PO["zh"].get(es, en)}


def name(es):
    """Item / card names: the community uses the English name everywhere."""
    n = PO["en"].get(es, es)
    return n


# ---------- icons ----------
os.makedirs(os.path.join(OUT, "icons"), exist_ok=True)
ICON_CACHE = {}


def save_icon(key, cands, max_h=None):
    if key in ICON_CACHE:
        return ICON_CACHE[key]
    for res in cands:
        try:
            raw, _ = P.image(res)
        except Exception:
            continue
        im = Image.open(io.BytesIO(raw)).convert("RGBA")
        if max_h and im.height > max_h:
            im = im.resize((round(im.width * max_h / im.height), max_h), Image.LANCZOS)
        im.save(os.path.join(OUT, "icons", key + ".png"), optimize=True)
        ICON_CACHE[key] = key
        return key
    ICON_CACHE[key] = None
    return None


def item_icon(id_, d):
    src = d.get("soul_of")
    icon = str(d.get("icon", id_))
    if src:
        sd = G["ITEMS"].get(src, {})
        icon = str(sd.get("icon", src))
    return save_icon("i_" + icon, [f"assets/ro/ui/skin/item_icons/{icon}.png", f"assets/ro/ui/skin/item_icons/{id_}.png"])


NO_CLIENT_ART = {"zherlthsh_card", "khalitzburg_card", "ktullanux_card"}   # ro_assets.gd: these skip their card png


def compose(sheet, js):
    """ro_sprite.gd::compose_image of action 0, frame 0 (every layer: centre, scale, mirror, tint), cropped to the used rect."""
    draws = []
    for L in js["actions"][0]["frames"][0].get("layers", []):
        ref = int(L[2])
        if ref < 0 or ref >= len(js["frames"]): continue
        x, y, w, h = js["frames"][ref][:4]
        sx, sy = (abs(L[8]), abs(L[9])) if len(L) >= 10 else (1.0, 1.0)
        if sx > 2.0 or sy > 2.0: continue
        src = sheet.crop((x, y, x + w, y + h))
        if int(L[3]): src = src.transpose(Image.FLIP_LEFT_RIGHT)
        size = (round(w * sx), round(h * sy))
        if size != (w, h) and size[0] > 0 and size[1] > 0: src = src.resize(size, Image.NEAREST)
        if len(L) >= 8 and tuple(L[4:8]) != (255, 255, 255, 255):
            r, g, b, a = src.split(); k = [v / 255.0 for v in L[4:8]]
            src = Image.merge("RGBA", [ch.point(lambda v, f=f: round(v * f)) for ch, f in zip((r, g, b, a), k)])
        draws.append((src, int((L[0] - size[0] / 2.0) // 1), int((L[1] - size[1] / 2.0) // 1)))
    x0 = min(d[1] for d in draws); y0 = min(d[2] for d in draws)
    x1 = max(d[1] + d[0].width for d in draws); y1 = max(d[2] + d[0].height for d in draws)
    img = Image.new("RGBA", (x1 - x0, y1 - y0))
    for src, px, py in draws: img.alpha_composite(src, (px - x0, py - y0))
    return img.crop(img.getbbox() or (0, 0, img.width, img.height))


def card_art(id_):
    """ro_assets.gd::card_art fallback: 150x200 card, dark-to-red gradient, gold 4 px edge, the monster's first sprite frame."""
    key = "c_" + id_
    mob = next((k for k, m in G["MONSTERS"].items() if m.get("card") == id_), None)
    try:
        js = json.loads(P.get(f"assets/ro/sprites/{mob}.json"))
        sheet = Image.open(io.BytesIO(P.image(f"assets/ro/sprites/{js['sheet']}")[0])).convert("RGBA")
        m = compose(sheet, js)
    except Exception:
        m = None
    img = Image.new("RGBA", (150, 200))
    top, bot, gold = (0.16, 0.12, 0.2), (0.45, 0.12, 0.14), (0.85, 0.72, 0.4)
    px = img.load()
    for yy in range(200):
        f = yy / 199.0; c = tuple(round(255 * (a + (b - a) * f)) for a, b in zip(top, bot)) + (255,)
        for xx in range(150):
            px[xx, yy] = tuple(round(255 * v) for v in gold) + (255,) if (xx < 4 or yy < 4 or xx > 145 or yy > 195) else c
    if m is not None:
        k = min(130.0 / m.width, 170.0 / m.height); m = m.resize((max(1, int(m.width * k)), max(1, int(m.height * k))), Image.NEAREST)
        img.alpha_composite(m, ((150 - m.width) // 2, (200 - m.height) // 2))
    img = img.resize((72, 96), Image.LANCZOS)
    img.save(os.path.join(OUT, "icons", key + ".png"), optimize=True)
    ICON_CACHE[key] = key
    return key


def card_icon(id_):
    base = id_[:-5] if id_.endswith("_card") else id_
    if id_ in NO_CLIENT_ART: return card_art(id_)
    return save_icon("c_" + id_, [f"assets/ro/ui/skin/cards/{id_}.png", f"assets/ro/ui/skin/cards/{base}_card.png",
                                  f"assets/ro/ui/skin/cards/{base}.png"], max_h=96) or card_art(id_)


# ---------- classes (the 18 final jobs) ----------
FINAL = []
for cid, c in G["CLASSES"].items():
    lines = [c[k] for k in ("job2", "job2_alt") if c.get(k)]
    if not lines:
        FINAL.append({"id": cid, "base": cid, "job": "", "name": c["name"]})
        continue
    for j in lines:
        t = j.get("trans") or {}
        FINAL.append({"id": t.get("id", j["id"]), "base": cid, "job": t.get("id", j["id"]), "name": t.get("name", j["name"])})
def own_skills(f):
    c = G["CLASSES"][f["base"]]; out = set(c.get("skills", [])) | set(c.get("passives", [])) | {c.get("start", "")}
    for k in ("job2", "job2_alt"):
        j = c.get(k) or {}
        t = j.get("trans") or {}
        if f["job"] in (j.get("id"), t.get("id")):
            out |= set(j.get("skills", [])) | set(j.get("skills_dance", [])) | set(j.get("passives", [])) | {j.get("start", "")}      # skills_dance: Dancer / Gypsy book
            if t.get("id") == f["job"]:
                out |= set(t.get("skills", [])) | set(t.get("skills_dance", [])) | set(t.get("passives", [])) | {t.get("start", "")}
    return sorted(x for x in out if x)


for f in FINAL:
    f["dual"] = f["job"] in G["DUAL_JOBS"]
    f["own"] = own_skills(f)
    c = G["CLASSES"][f["base"]]
    for k in ("job2", "job2_alt"):
        j = c.get(k) or {}
        t = j.get("trans") or {}
        if f["job"] in (j.get("id"), t.get("id")):
            pick = lambda x: {"hp": x.get("hp_bonus", 0), "dmg": x.get("dmg_bonus", 0), "more": x.get("dmg_more", 1)}
            f["jb"] = pick(j)
            if t:
                f["jbT"] = {**f["jb"], **{kk: vv for kk, vv in pick(t).items() if kk in ("hp", "dmg", "more") and (kk + "_bonus" in t or (kk == "more" and "dmg_more" in t))}}
    f["rogue"] = f["job"] in G["ROGUE_JOBS"]
    f["shield"] = f["base"] in G["SHIELD_CLASSES"]    # SHIELD_NO_JOBS (Whitesmith) only stops finding one in the run: a shield worn as Merchant from the start stays on (equipment.gd::fix_hands)
    f["kinds"] = G["JOB_WEAPON_KINDS"].get(f["job"] or f["base"], G["JOB_WEAPON_KINDS"].get(f["base"], []))
    f["no_rebirth"] = bool(G["CLASSES"][f["base"]].get("no_rebirth", False))

# ---------- items ----------
WK = G["WEAPON_KINDS"]


def weapon_kind(id_, d):
    if id_ in WK:
        return WK[id_]
    if id_.startswith("huuma"):
        return "huuma"
    return "gun" if d.get("class") == "gunslinger" else ""


def weapon_level(id_, d):
    if "wlv" in d:
        return int(d["wlv"])
    if d.get("legendary"):
        return 4
    rank = int(d.get("rank", 1))
    if rank <= 1:
        for oid, o in G["ITEMS"].items():
            if o["slot"] == "weapon" and o.get("class", "") == d.get("class", ""):
                return 1 if oid == id_ else 2
    return min(4, rank + 1)


def safe_refine(table):
    s = 0
    while s < len(table) and float(table[s]) >= 1.0:
        s += 1
    return s


ITEMS = {}
for id_, d in G["ITEMS"].items():
    if d.get("bound") or d.get("book") or id_ == "fists":
        pass
    rar = "s" if d.get("soul_of") else ("u" if d.get("unique") else ("l" if d.get("legendary") else ("p" if d.get("purple") else "n")))
    src = G["ITEMS"].get(d["soul_of"], {}) if d.get("soul_of") else d
    e = {"n": name(d["name"]), "s": d["slot"], "r": rar, "ic": item_icon(id_, d)}
    for k_src, k_out in (("class", "cls"), ("job", "job"), ("also_class", "also"), ("not_job", "nj")):
        if d.get(k_src):
            e[k_out] = d[k_src]
    if d.get("soul_of"):
        e["of"] = d["soul_of"]
        if d.get("unique"):
            e["u"] = 1
        for k_src, k_out in (("class", "cls"), ("job", "job"), ("also_class", "also")):
            if src.get(k_src):
                e[k_out] = src[k_src]
        if src.get("slot") == "weapon":
            e["ofw"] = weapon_kind(d["soul_of"], src)
    if d.get("mods") and not d.get("soul_of"):
        e["m"] = d["mods"]
    if d.get("refine") and not d.get("soul_of"):
        e["rf"] = d["refine"]
    if "refine" in d and not d.get("soul_of"):
        e["rg"] = 1   # game: any "refine" key (even empty) makes the stats grow 15% per refine level
    fx = src.get("effects") or {}
    if fx:
        e["fx"] = fx
    desc = tr(src.get("desc"))
    if desc:
        e["d"] = desc
    if d["slot"] == "weapon":
        wk = weapon_kind(id_, d)
        e["wk"] = wk
        e["el"] = d.get("element", "neutral")
        if wk in G["TWO_HANDED_KINDS"]:
            e["th"] = 1
        e["safe"] = safe_refine(G["REFINE_RATES"]["w%d" % weapon_level(id_, d)])
        if d.get("left_only"):
            e["lo"] = 1
        if d.get("weapon_type") == "dagger":
            e["dg"] = 1   # equipment.gd::offhand_fits: weapon_type "dagger" goes in the left hand whatever its kind (Kamaitachi, Kagekiri)
    else:
        e["safe"] = safe_refine(G["REFINE_RATES"]["armor"])
    if "fixed_slots" in d:
        e["fs"] = int(d["fixed_slots"])
    if d.get("fixed"):
        e["fixed"] = 1
    if d.get("wings"):
        e["wings"] = 1
    if d.get("rank"):
        e["rk"] = d["rank"]
    if d.get("face"):
        e["face"] = d["face"]
    ITEMS[id_] = e

sw = dict(ITEMS["sword_wings"])
sw.update({"n": name(G["HEL_WINGS_NAME"]), "hel": 1, "base": "sword_wings",
           "d": tr("Despertadas por la Valkyria: todos sus bonos x1,5. Sus huecos solo aceptan cartas de MVP.")})
ITEMS["hel_wings"] = sw

# ---------- cards ----------
MVP = {str(m["card"]) for m in G["MONSTERS"].values() if m.get("mvp") and m.get("card")}
CARDS = {}
for id_, c in G["CARDS"].items():
    e = {"n": name(c["name"]), "t": c["type"], "ic": card_icon(id_)}
    if c.get("mods"):
        e["m"] = c["mods"]
    if c.get("effects"):
        e["fx"] = c["effects"]
    if c.get("desc"):
        e["d"] = tr(c["desc"])
    if id_ in MVP:
        e["mvp"] = 1
    CARDS[id_] = e

# ---------- traits, potential, grades, labels ----------
TRAITS = {k: {"n": tr(v["name"]), "txt": tr(v["text"]), "fx": v["fx"]} for k, v in G["PURPLE_TRAITS"].items()}
POT = {k: {"txt": tr(v["text"]), "mod": v.get("mod"), "fx": v.get("fx"), "v": v["vals"]} for k, v in G["POTENTIAL_LINES"].items()}
POT_TIERS = [tr(t["name"]) for t in G["POTENTIAL_TIERS"]] + [{"en": "Perfect", "pt": "Perfeito", "es": "Perfecto", "zh": "完美"}]

bs = open(os.path.join(HERE, "game_src", "scripts_ind", "ui", "bonus_summary.gd"), encoding="utf-8").read()
import re
LABELS = {k: {"n": tr(n), "pct": p == "true"} for k, n, p in re.findall(r'\["(\w+)", "([^"]+)", (true|false)\]', bs)}

SLOT_LABEL = {k: tr(v) for k, v in G["SLOT_NAMES"].items()}

def L4(en, pt, es, zh):
    return {"en": en, "pt": pt, "es": es, "zh": zh}


# general effects the game's bonus panel has no row for (pct = shown as %)
EXTRA = {
    "str_pct": (L4("STR", "STR", "FUE", "STR"), True), "agi_pct": (L4("AGI", "AGI", "AGI", "AGI"), True),
    "vit_pct": (L4("VIT", "VIT", "VIT", "VIT"), True), "int_pct": (L4("INT", "INT", "INT", "INT"), True),
    "dex_pct": (L4("DEX", "DEX", "DES", "DEX"), True), "luk_pct": (L4("LUK", "LUK", "SUE", "LUK"), True),
    "count": (L4("Extra hits per attack", "Golpes extras por ataque", "Golpes extra por ataque", "每次攻擊額外打擊"), False),
    "lives": (L4("Extra lives", "Vidas extras", "Vidas extra", "額外生命"), False),
    "stun_hit": (L4("Stun chance on hit", "Chance de atordoar", "Probabilidad de aturdir", "暈眩機率"), True),
    "poison_hit": (L4("Poison chance (basic attack)", "Chance de envenenar (ataque básico)", "Probabilidad de envenenar (ataque básico)", "普攻中毒機率"), True),
    "burn_hit": (L4("Burn chance (basic attack)", "Chance de queimar (ataque básico)", "Probabilidad de quemar (ataque básico)", "普攻燃燒機率"), True),
    "burn_time": (L4("Burn duration", "Duração da queimadura", "Duración de la quemadura", "燃燒持續時間"), True),
    "status_vuln": (L4("Damage to monsters with a status", "Dano em monstros com estado", "Daño a monstruos con estado", "對異常狀態怪物傷害"), True),
    "weak_bonus": (L4("Damage to weak elements", "Dano em elemento fraco", "Daño a elemento débil", "對弱點屬性傷害"), True),
    "vs_undead": (L4("Damage to Undead", "Dano em Morto-Vivo", "Daño a No Muertos", "對不死傷害"), True),
    "undead_guard": (L4("Less damage from Undead", "Menos dano de Morto-Vivo", "Menos daño de No Muertos", "受不死傷害降低"), True),
    "block": (L4("Block chance", "Chance de bloquear", "Probabilidad de bloquear", "格擋機率"), True),
    "reflect": (L4("Damage reflected", "Dano refletido", "Daño reflejado", "反彈傷害"), True),
    "chain_cast": (L4("Chain cast", "Conjuração em cadeia", "Lanzamiento en cadena", "連鎖施放"), True),
    "hit_proc": (L4("Procs when hit", "Procs ao ser atingido", "Procs al recibir golpes", "受擊觸發"), True),
    "hit_heal": (L4("Heal when hit", "Cura ao ser atingido", "Curación al recibir golpes", "受擊治療"), True),
    "stagger_hit": (L4("Stagger chance", "Chance de desequilibrar", "Probabilidad de desequilibrar", "踉蹌機率"), True),
    "proj_speed": (L4("Projectile speed", "Velocidade dos projéteis", "Velocidad de proyectiles", "投射物速度"), True),
    "magnet": (L4("Pickup range", "Alcance de coleta", "Alcance de recogida", "拾取範圍"), True),
    "homun_power": (L4("Homunculus power", "Poder do homúnculo", "Poder del homúnculo", "人工生命體強度"), True),
    "summon_count": (L4("Extra summons", "Invocações extras", "Invocaciones extra", "額外召喚數"), False),
    "arrow_dmg": (L4("Arrow damage", "Dano de flecha", "Daño de flecha", "箭矢傷害"), True),
    "combo_dmg": (L4("Elemental combo damage", "Dano de combo elemental", "Daño de combo elemental", "屬性連擊傷害"), True),
    "counter_dmg": (L4("Counter damage", "Dano de contra-ataque", "Daño de contraataque", "反擊傷害"), True),
}

# ---------- pacts, dishes, pets ----------
PACTS = {}
for k, v in G["PACTS"].items():
    PACTS[k] = {"n": tr(v["name"]), "tab": v["tab"], "d": tr(v.get("desc")), "ic": save_icon("p_" + k, [f"assets/ro/ui/skin/skill_icons/{v.get('icon', 'pact_' + k)}.png", f"assets/ro/ui/skin/skill_icons/pact_{k}.png"])}
    if v.get("mods"): PACTS[k]["m"] = v["mods"]
    if v.get("effects"): PACTS[k]["fx"] = v["effects"]
PACT_TABS = [{"id": t["id"], "n": tr(t["name"])} for t in G["PACT_TABS"]]
DISHES = {}
for k, v in G["RECIPES"].items():
    ic = str(v.get("icon", "dish_" + k))
    DISHES[k] = {"n": name(v["name"]), "d": tr(v.get("desc")), "ic": save_icon("d_" + k, [f"assets/ro/ui/skin/item_icons/{ic}.png", f"assets/ro/ui/skin/skill_icons/{ic}.png", f"assets/ro/ui/skin/item_icons/{k}.png"])}
    if v.get("mods"): DISHES[k]["m"] = v["mods"]
    if v.get("effects"): DISHES[k]["fx"] = v["effects"]
MON = G["MONSTERS"]
PLAG = {}
for boss, v in G["PLAGIARISM"].items():
    for sid in (v if isinstance(v, list) else [v]):
        sk = G["SKILLS"].get(sid)
        if not sk:
            continue
        PLAG[sid] = {"n": name(sk["name"]), "d": tr(sk.get("desc")), "boss": name(MON.get(boss, {}).get("name", boss)),
                     "ic": save_icon("s_" + sid, [f"assets/ro/ui/skin/skill_icons/{sk.get('icon', sid)}.png", f"assets/ro/ui/skin/skill_icons/{sid}.png"])}
SKILLS = {}
for f in FINAL:
    for sid in f["own"]:
        sk = G["SKILLS"].get(sid)
        if not sk or sid in SKILLS:
            continue
        SKILLS[sid] = {"n": name(sk["name"]), "d": tr(sk.get("desc")), "pas": 1 if sk.get("type") == "passive" else 0,
                       "ic": save_icon("s_" + sid, [f"assets/ro/ui/skin/skill_icons/{sk.get('icon', sid)}.png", f"assets/ro/ui/skin/skill_icons/{sid}.png"])}
SETS = {}
for k, v in G["SETS"].items():
    e = {"n": tr(v["name"]), "items": v.get("items", []), "cards": v.get("cards", []), "d": tr(v.get("desc"))}
    for a, b in (("more", "more"), ("mods", "m"), ("effects", "fx"), ("full_mods", "fm"), ("full_effects", "ffx")):
        if v.get(a): e[b] = v[a]
    if v.get("full_desc"): e["fd"] = tr(v["full_desc"])
    SETS[k] = e
PETS = {}
for k, v in G["PETS"].items():
    PETS[k] = {"n": name(v["name"]), "d": tr(v.get("desc")), "ic": save_icon("pet_" + k, [f"assets/ro/ui/skin/item_icons/{v.get('tame', '')}.png", "assets/ro/ui/skin/item_icons/pet_egg.png"])}
    if v.get("mods"): PETS[k]["m"] = v["mods"]
    if v.get("effects"): PETS[k]["fx"] = v["effects"]
    if v.get("mvp"): PETS[k]["mvp"] = 1
    if v.get("skill"): PETS[k]["sk"] = tr(v["skill"].get("name"))

data = {
    "v": "0.2.15",
    "slots": G["EQUIP_SLOTS"],
    "slotNames": SLOT_LABEL,
    "classes": FINAL,
    "items": ITEMS,
    "cards": CARDS,
    "traits": TRAITS,
    "pot": POT, "potTiers": POT_TIERS, "potLines": 3,
    "itemTiers": [t["mult"] for t in G["ITEM_TIERS"]],
    "gearGrades": G["GEAR_GRADES"], "weaponGrades": [g.get("name", "") for g in G["WEAPON_GRADES"]],
    "weaponGradeDmg": [g.get("dmg", 0) for g in G["WEAPON_GRADES"]],
    "elements": {k: tr(v) for k, v in G["ELEMENT_NAMES"].items()}, "endow": G["ENDOW_ELEMENTS"],
    "mvps": sorted([{"id": k, "n": name(m.get("name", k)), "el": G.get("MONSTER_ELEMENTS", {}).get(k, "neutral")}
                    for k, m in G["MONSTERS"].items() if m.get("mvp") and not m.get("dummy")], key=lambda x: x["n"]),
    "labels": {**LABELS, **{k: {"n": n, "pct": p} for k, (n, p) in EXTRA.items()}},
    "pacts": PACTS, "pactTabs": PACT_TABS, "dishes": DISHES, "pets": PETS, "plag": PLAG, "sets": SETS, "skills": SKILLS,
    "rules": {
        "legendBase": G["LOADOUT_MAX_LEGENDARY"], "legendRebirth": G["REBIRTH_LEGEND_SLOTS"],
        "towerFloors": sorted(int(k) for k, v in G["TOWER_REWARDS"].items() if v == "legend"),
        "uniqueMax": G["LOADOUT_MAX_UNIQUE"], "maxRefine": G["MAX_REFINE"], "refineStep": G["REFINE_STAT_STEP"],
        "overDmg": G["REFINE_OVER_DMG"], "naturalSlots": len(G["SLOT_WEIGHTS"]) - 1,
        "socketExtra": G["SOCKET_MAX_EXTRA"], "socketExtraLegend": G["SOCKET_MAX_LEGENDARY"],
        "twoHandBonus": G["TWO_HANDED_BONUS"], "offhandShare": G["OFFHAND_SHARE"], "offhandKinds": G["OFFHAND_KINDS"],
        # equipment.gd::offhand_mult / player.gd offhand_share: 1 for offhand_full items, else the share + Left Hand Mastery (stats.py skill_value)
        "offhandFull": sorted(k for k, d in G["ITEMS"].items() if d.get("offhand_full")),
        "leftHand": {"base": G["SKILLS"]["left_hand_mastery"]["offhand"], "per": G["SKILLS"]["left_hand_mastery"]["per_level"]["offhand"], "max": G["MAX_SKILL_LEVEL"],
                     "step": G["OVERLEVEL_STEP"] * G["OVERLEVEL_BUFF_K"], "full": G["OVERLEVEL_FULL"], "half": G["OVERLEVEL_HALF"]},
        "gradeMinRefine": G["GRADE_MIN_REFINE"], "faceSlots": G["FACE_SLOTS"],
        "maxPacts": G["MAX_PACTS"], "chefMax": G["CHEF_MAX_LEVEL"],
        "albumBase": G["BASE_CARD_SLOTS"], "albumUpgrades": G["UPGRADES"]["card_slot"]["max"],
        "plagAny": G["PLAGIARISM_ANY"], "plagRogue": G["PLAGIARISM_ACTIVE"],
        "harmonyShare": G["HARMONY_SHARE"], "harmonyMin": G["HARMONY_MIN_PIECES"], "harmonySlots": G["HARMONY_SLOTS"],
        "towerPower": G["TOWER_POWER"], "towerGearTop": G["TOWER_GEAR_TOP"], "towerTier": G["TOWER_TIER_FLOORS"],
        "towerRewards": sorted([int(k), v] for k, v in G["TOWER_REWARDS"].items()),
        "holyMax": G.get("SAGE_UPGRADES", {}).get("fly_wing", {}).get("max", 20), "favMax": G["RUN_FAV_MAX"],
        "maxStat": G["MAX_STAT"], "helMult": G["HEL_WINGS_MULT"], "helKeep": G["HEL_WINGS_KEEP"],
    },
}
# meter icons: main.gd::meter_icon (poison = envenom, burn = fire_bolt, bleed = sonic_blow, procs = their skill)
# game icon names (build export from the game, core/build_card.gd: icons are "folder/name") -> planner ids, for the Import box
data["gameIcons"] = {
    "pacts": {str(v.get("icon", "pact_" + k)): k for k, v in G["PACTS"].items()},
    "dishes": {str(v.get("icon", "dish_" + k)): k for k, v in G["RECIPES"].items()},
    "pets": {str(v.get("tame")): k for k, v in G["PETS"].items() if v.get("tame")},
    "plag": {str(G["SKILLS"][k].get("icon", k)): k for k in PLAG},
    "gods": {k: str(v.get("god", "")) for k, v in G["ALTARS"].items() if v.get("god")},
}
data["meterIcons"] = {k: save_icon("s_" + sid, [f"assets/ro/ui/skin/skill_icons/{sid}.png"]) for k, sid in
                      (("poison", "envenom"), ("burn", "fire_bolt"), ("bleed", "sonic_blow"), ("heal", "heal"), ("heal_hit", "heal"),
                       ("envenom", "envenom"), ("holy_light", "holy_light"), ("lex", "lex_aeterna"))}
# DPS meter row names: every skill the engine can name (EX and proc-only skills are not in SKILLS/PLAG above)
data["meterNames"] = {k: str(v["name"]) for k, v in G["SKILLS"].items() if v.get("name")}
json.dump(data, open(os.path.join(OUT, "data.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
miss_i = sum(1 for e in ITEMS.values() if not e["ic"]); miss_c = sum(1 for e in CARDS.values() if not e["ic"])
size = os.path.getsize(os.path.join(OUT, "data.json")) // 1024
icons = sum(os.path.getsize(os.path.join(OUT, "icons", f)) for f in os.listdir(os.path.join(OUT, "icons"))) // 1024
print(f"class skills {len(SKILLS)} no icon {sum(1 for x in SKILLS.values() if not x['ic'])}")
print(f"plagiarism skills {len(PLAG)} no icon {sum(1 for x in PLAG.values() if not x['ic'])}")
print(f"pacts {len(PACTS)} dishes {len(DISHES)} pets {len(PETS)} no-icon pacts {sum(1 for x in PACTS.values() if not x['ic'])} dishes {sum(1 for x in DISHES.values() if not x['ic'])} pets {sum(1 for x in PETS.values() if not x['ic'])}")
print(f"classes {len(FINAL)} items {len(ITEMS)} (no icon {miss_i}) cards {len(CARDS)} (no art {miss_c}) traits {len(TRAITS)} "
      f"pot {len(POT)} labels {len(LABELS)} | data.json {size} KB, icons {icons} KB")
