"""player.gd recompute() + _counters(): de uma build (formato do save) para os números do personagem.

Build `b`:
  job      ["acolyte", "job2_alt", "trans"]  caminho em CLASSES (classe base, ramo da 2ª, trans opcional)
  gear     {slot: item}   slots: weapon shield head mid low armor garment shoes acc1 acc2 wings soul
  album [cartas], pet, dishes [], pacts [], skills {id: nível}, base {stat}, stats {stat: total como no save}, L (nível)
  acct     {path: dark|light, marks, boons, gods[], karma_altars[], upgrades{}, tower_power}
  opcionais: stew_hp, max_skills (6), plag
"""
import math
from .stats import skill_value as sv, proc_level_mult, soft_haste, keep, capped, add, skill_dmg_amp, stat_pct_soft, card_star_value, ws_fortune, card_awaken
from .gear import item_mods, item_fx, proc_of, item_def
from .procs import card_procs

STATS = ("str", "agi", "vit", "int", "dex", "luk")
# altares de deuses: chaves de mods que entram (player.gd::recompute)
ALTAR_KEYS = ["dmg", "max_hp_pct", "regen", "loot", "card", "xp", "crit", "crit_dmg", "proc_chance", "hit_proc", "skill_dmg", "summon_dmg"]


def job_def(g, b):
    """Caminho em CLASSES: [classe] | [classe, "job2"/"job2_alt"] | [classe, ramo, "trans"].
    Devolve (classe base, dados da 2ª classe já com a trans por cima, renascida?, tem 2ª classe?)."""
    path = b.get("job") or ["acolyte", "job2_alt", "trans"]
    c = g.G["CLASSES"][path[0]]
    if len(path) == 1: return c, {}, False, False
    j = dict(c[path[1]])
    if len(path) >= 3 and j.get("trans"): j.update(j["trans"])
    return c, j, len(path) >= 3, True


def job_path(g, job_id, reborn=True):
    """Id da classe final (como no planner: 'champion', 'kagerou'...) -> caminho em CLASSES."""
    for cid, c in g.G["CLASSES"].items():
        if cid == job_id and not any(c.get(k) for k in ("job2", "job2_alt")): return [cid]
        for k in ("job2", "job2_alt"):
            j = c.get(k) or {}; t = j.get("trans") or {}
            if job_id in (j.get("id"), t.get("id")):
                return [cid, k, "trans"] if t and reborn else [cid, k]
    raise KeyError("classe %s não existe" % job_id)


def weapon_kind(g, wid):
    """game_data.gd::weapon_kind"""
    if wid in g.G["WEAPON_KINDS"]: return g.G["WEAPON_KINDS"][wid]
    d = g.G["ITEMS"].get(wid, {})
    if d.get("weapon_type") == "katar": return "katar"
    return "huuma" if wid.startswith("huuma") else ("gun" if d.get("class") == "gunslinger" else "")


def sn_mult(g, sid):
    """game_data.gd::sn_mult: a skill that multiplies damage (bonus field in SN_MULT_FIELDS, vuln, or a Signum)."""
    SK = g.G["SKILLS"]; s = SK.get(sid, {})
    if any(f in g.K.get("SN_MULT_FIELDS", ()) for f in s.get("bonus", [])): return True
    to = str((g.G.get("EVOLUTIONS", {}).get(sid) or {}).get("to", ""))
    return "vuln" in s or "vuln" in SK.get(to, {}) or s.get("type") == "signum"


def plag_copies(g, b):
    """player.gd::_copied_now: a Rogue/Stalker keeps PLAGIARISM_ACTIVE copies + the PLAGIARISM_ANY pick every class has (so 3 + 1);
    any other class only the pick. Own skills are never copies; game_data.gd::plag_mult_trim keeps at most PLAGIARISM_MULT_MAX
    multiplier copies (first ones in the list win). The planner keeps one list: the Rogue's 3 active first, the shared pick last."""
    K, G = g.K, g.G
    cls, job, _, _ = job_def(g, b)
    own = set(cls.get("skills", [])) | set(cls.get("passives", [])) | set(job.get("skills", [])) | set(job.get("passives", []))
    rogue = str(job.get("id", "")) in (G.get("ROGUE_JOBS") or ())
    cap = int(K.get("PLAGIARISM_ANY", 1)) + (int(K.get("PLAGIARISM_ACTIVE", 3)) if rogue else 0)
    atk_ids = G.get("PLAGIARISM_ATTACKS")
    each = (int(K["PLAGIARISM_ROGUE_EACH"]) if str(job.get("id", "")) in (G.get("PLAG_RULE_JOBS") or ()) else 1) if atk_ids else 0
    if atk_ids: cap = 2 * each                     # player.gd::_copied + plag_rogue_trim (0.3.0)
    out, n, per = [], 0, {True: 0, False: 0}
    for x in b.get("plag") or []:
        if x not in G["SKILLS"] or x in own or x in out: continue
        if len(out) >= cap: break
        if each:
            a_ = x in atk_ids
            if per[a_] >= each: continue
            per[a_] += 1
        if "PLAGIARISM_MULT_MAX" in K and sn_mult(g, x):
            if n >= K["PLAGIARISM_MULT_MAX"]: continue
            n += 1
        out.append(x)
    return out


def state(g, b):
    g.use("player"); g.use("stats"); g.use("gear")
    K, G = g.K, g.G
    I, C, SETS, PACTS, PETS, RECIPES, SK = G["ITEMS"], G["CARDS"], G["SETS"], G["PACTS"], G["PETS"], G["RECIPES"], G["SKILLS"]
    cls, job, reborn, has_job2 = job_def(g, b)
    if b.get("plag"):                       # player.gd::keep_build_copies: a copy cut by the caps leaves the skill list too
        kept_ = plag_copies(g, b); cut_ = set(b["plag"]) - set(kept_) - set(cls.get("skills", [])) - set(job.get("skills", [])) \
            - set(cls.get("passives", [])) - set(job.get("passives", []))
        b = dict(b, plag=kept_, skills={k: v for k, v in b["skills"].items() if (k[:-2] if k.endswith("_x") else k) not in cut_})
    EFFECT_BONUS = set(K["player.EFFECT_BONUS"])
    gear = {k: v for k, v in b["gear"].items() if v}
    worn = {it["id"] for it in gear.values()}
    acct = b["acct"]
    meta = {}
    for uid, lv in acct.get("upgrades", {}).items():
        u = G["UPGRADES"].get(uid)
        if u and lv > 0: add(meta, u.get("mods"), min(lv, u.get("max", lv)))
    mods = dict(meta)
    gear_fx = {}
    for it in gear.values(): add(gear_fx, item_fx(g, it, worn))
    sockets = [c for it in gear.values() for c in it.get("cards", [])]
    album = list(b.get("album", []))
    sets = []
    for st_ in SETS.values():
        if st_.get("more"):
            n = sum(1 for x in list(st_.get("items", [])) + list(st_["more"]) if x in worn)
            if n >= 2: sets.append((st_.get("mods"), st_.get("effects")))
            if n >= 4: sets.append((st_.get("full_mods"), st_.get("full_effects")))
        elif all(x in worn for x in st_.get("items", [])) and all(c in sockets + album for c in st_.get("cards", [])):
            sets.append((st_.get("mods"), st_.get("effects")))
    for m, e in sets: add(gear_fx, e)
    stat_cap = K["MAX_STAT"] + gear_fx.get("wing_stat_cap", 0)
    for p in b.get("pacts", []): add(mods, PACTS[p].get("mods"))
    altar = {}
    for god in acct.get("gods", []):
        pm = G["ALTARS"][god].get("mods", {})
        for k in ALTAR_KEYS:
            if k in pm: altar[k] = altar.get(k, 0) + pm[k]
    # karma.gd:226-241 route_won / hero_boons: each raid won on the run's path. Niflheim (dark) = Hel Pact +HEL_PACT_DMG risk;
    # Valhalla (light) = +VALHALLA_DMG risk and +VALHALLA_HP max HP (+1 life, regen: not damage).
    light = acct.get("path", "dark") == "light"
    boons = acct.get("boons", 0)
    risk = (K["VALHALLA_DMG"] if light else K["HEL_PACT_DMG"]) * boons
    # karma.gd:190-197 take_altar: karma altars (Hel / Baldur) put "dmg" into risk_dmg and "max_hp_pct" into the HP pool
    karma_hp = K["VALHALLA_HP"] * boons if light else 0.0
    for a in acct.get("karma_altars", []):
        km = G["ALTARS"][a].get("mods", {})
        risk += km.get("dmg", 0); karma_hp += km.get("max_hp_pct", 0)
    add(mods, altar)
    mods["max_hp_pct"] = mods.get("max_hp_pct", 0) + karma_hp
    mods["dmg"] = mods.get("dmg", 0) + acct.get("tower_power", 0)
    mods["max_hp_pct"] = mods.get("max_hp_pct", 0) + acct.get("tower_power", 0)
    left = 0.0
    for slot, it in gear.items():
        share = 1.0
        if slot == "shield" and item_def(g, it)["slot"] == "weapon":                       # arma na mão esquerda (equipment.gd::offhand_mult)
            lh_ = b["skills"].get("left_hand_mastery", 0)
            share = 1.0 if item_def(g, it).get("offhand_full") else K.get("OFFHAND_SHARE", .5) + (sv(g, "left_hand_mastery", "offhand", lh_) if lh_ else 0.0)
            left = share
        add(mods, item_mods(g, it, b.get("card_stars")), share)
    # harmonia (peças não-arma com grade)
    hp_ = [it for s, it in gear.items() if s in G["HARMONY_SLOTS"] and I[it["id"]]["slot"] in G["GEAR_GRADES"] and not I[it["id"]].get("face")]
    if len(hp_) >= K["HARMONY_MIN_PIECES"]:
        low = min(int(it.get("grade", 0)) for it in hp_)
        if low > 0:
            sh = G["HARMONY_SHARE"][min(low, len(G["HARMONY_SHARE"]) - 1)]
            for it in hp_:
                gg = G["GEAR_GRADES"][I[it["id"]]["slot"]]
                for k in gg["keys"]: mods[k] = mods.get(k, 0) + gg["vals"][int(it.get("grade", 0))] * sh
    pct_raw = {s: mods.get(s + "_pct", 0) + mods.get("all_pct", 0) for s in STATS}
    pct = {s: stat_pct_soft(g, v) for s, v in pct_raw.items()}            # player.gd:1887 (0.3.4): at most +60%
    effects = dict(gear_fx)
    for m, e in sets: add(mods, m)
    mods["dmg"] = mods.get("dmg", 0) + job.get("dmg_bonus", 0); mods["max_hp_pct"] = mods.get("max_hp_pct", 0) + job.get("hp_bonus", 0)
    stars = b.get("card_stars") or {}
    for c in album:
        for k, v in (C[c].get("mods") or {}).items(): mods[k] = mods.get(k, 0) + card_star_value(g, k, v, stars.get(c, 0))
        add(mods, card_awaken(g, c, stars.get(c, 0))[0])                    # ★5 awakening line (0.3)
    pet = b.get("pet")
    if pet: add(mods, PETS[pet].get("mods")); add(effects, PETS[pet].get("effects"))
    for d in b.get("dishes", []): add(mods, RECIPES[d].get("mods")); add(effects, RECIPES[d].get("effects"))
    for c in album + sockets:
        for k, v in (C[c].get("effects") or {}).items():
            if isinstance(v, (int, float)) and not isinstance(v, bool): effects[k] = effects.get(k, 0) + card_star_value(g, k, v, stars.get(c, 0))
        add(effects, card_awaken(g, c, stars.get(c, 0))[1])
    wcards = gear["wings"].get("cards", []) if gear.get("wings") else []
    for c in wcards:
        for k, v in (C[c].get("effects") or {}).items():
            if v > 0: effects[k] = effects.get(k, 0) + v * gear_fx.get("wing_card", 0)
    for k, fxs in G["UPGRADE_EFFECTS"].items():
        for f in fxs: effects[f] = effects.get(f, 0) + mods.get(k, 0)
    for k in ("proc_chance", "hit_proc"):
        if k in altar: effects[k] = effects.get(k, 0) + altar[k]

    base, tot = b["base"], b["stats"]
    eff = {s: (capped(g, base.get(s, 0), stat_cap) + capped(g, max(0, tot.get(s, 0) - base.get(s, 0)), stat_cap)) * (1 + pct[s]) for s in pct}
    dex = eff["dex"]
    # bônus das skills (antes dos pactos: Grace ainda não está em effects)
    bp0 = effects.get("buff_power", 0)
    # player.gd recompute power_boost: gear, sets, cards and dishes only (no pet, no wings' card bonus)
    pb0 = gear_fx.get("buff_power", 0) + sum((C[c].get("effects") or {}).get("buff_power", 0) for c in album + sockets) \
        + sum((RECIPES[d].get("effects") or {}).get("buff_power", 0) for d in b.get("dishes", []))
    skills = dict(b["skills"])
    bp_share, dex_share = K["BUFF_POWER_DMG_SHARE"], K["BUFF_DEX_DMG_SHARE"]
    V2 = "ASURA_V2" in K                                                   # game_data.gd::buff_v2 (0.3.0, always on)
    jid = str(job.get("id", "-"))
    wkind = weapon_kind(g, gear["weapon"]["id"]) if gear.get("weapon") else ""
    # ---- songs and dances (player.gd::_tick_songs, encore.gd): every owned one plays during the fight, a beat each BEAT_TIME, the Bis every BIS_EVERY beats
    songs = [x for x in (next((i for i in (n_ + "_x", n_) if i in skills), None) for n_ in G.get("SONG_ORDER", [])) if x] if "BIS_MULT" in K else []
    perf = jid in ("bard", "clown")
    dance = perf and (wkind == "whip" or any(SK[x].get("dance") for x in skills))          # the dance book (Dancer / Gypsy)
    bis_every = max(2, int(K.get("BIS_EVERY", 4)) - int(effects.get("bis_faster", 0))) if songs else 0
    bis_mult = K.get("BIS_MULT", 1.0) + (K.get("LG_WHIP_BIS", 0.0) * len(songs) if "lg_whip" in effects and dance else 0.0)
    bis_up = K["BIS_TIME"] / (K["BEAT_TIME"] * bis_every) if songs else 0.0
    song = dict(songs=songs, perf=perf, dance=dance, every=bis_every, mult=bis_mult, up=bis_up) if songs else None
    for sid, lv in skills.items():
        s = SK[sid]
        if s.get("needs_kind") and wkind != s["needs_kind"]: continue          # player.gd recompute (0.2.13): Spear Quicken, masteries
        for k in s.get("bonus", []):
            only = (s.get("job_only") or {}).get(k)                            # game_data.gd::bonus_for_job (0.2.13)
            if only is not None and jid not in only: continue
            v = sv(g, sid, k, lv)
            if s["type"] == "buff":
                dm = k in G["BUFF_POWER_DMG_KEYS"]
                if k == "aura_stats" and V2: v *= 1 + bp0 * bp_share
                elif dm and V2: v *= (1 + bp0 * bp_share) * (1 + K["BUFF_LV_DMG"] * b["L"])
                else: v *= (1 + bp0 * (bp_share if dm else 1)) * (1 + K["DEX_SUPPORT"] * dex * (dex_share if dm else 1))
                if s.get("song") and song: v *= 1 + (bis_mult - 1) * bis_up          # x bis_mult during the Bis (average over the cycle)
            if k in EFFECT_BONUS: effects[k] = effects.get(k, 0) + v
            else: mods[k] = mods.get(k, 0) + v
    # player.gd recompute, forge_on(): the run's forge levels raise the weapon's refine (base mods at refine + forge) and
    # forge_refine() = weapon refine + forge gives FORGE_SKILL skill_dmg and forge_basic basic_dmg per level. b["forge"] = levels
    # above the weapon's refine (web.simulate sets the expected level of the fight, see forge_plan).
    forge_on = jid in (K.get("FORGE_JOBS", []) or []) and bool(gear.get("weapon")); flv = 0
    if forge_on:
        w_ = gear["weapon"]; fl_ = max(0.0, float(b.get("forge", 0))); wr_ = int(w_.get("refine", 0)); flv = wr_ + fl_
        if fl_ > 0:                                    # a time-average level: weapon mods between the two whole levels around it
            lo_, fr_ = int(fl_), fl_ - int(fl_); now_ = item_mods(g, w_)
            a_, c_ = item_mods(g, dict(w_, refine=wr_ + lo_)), item_mods(g, dict(w_, refine=wr_ + lo_ + 1))
            for k in set(a_) | set(c_):
                mods[k] = mods.get(k, 0) + a_.get(k, 0) * (1 - fr_) + c_.get(k, 0) * fr_ - now_.get(k, 0)
        mods["skill_dmg"] = mods.get("skill_dmg", 0) + K["FORGE_SKILL"] * flv
        mods["basic_dmg"] = mods.get("basic_dmg", 0) + effects.get("forge_basic", 0) * flv
    for p in b.get("pacts", []): add(effects, PACTS[p].get("effects"))
    n_attack = sum(1 for sid in skills if SK[sid]["type"] != "passive" and SK[sid]["type"] not in G["SOLITUDE_FREE_TYPES"] and not SK[sid].get("combo_only"))
    free = max(0, b.get("max_skills", 6) - n_attack)
    if "devotion" in b.get("pacts", []): add(mods, PACTS["devotion"]["per_free"], free)
    if "arsenal" in b.get("pacts", []) and free == 0: add(mods, PACTS["arsenal"]["full"])     # player.gd:2037 arsenal_on (0.3.2)
    lone = free if "solitude" in b.get("pacts", []) else 0
    sol = PACTS["solitude"]["per_free"]

    grace_on = "grace" in b.get("pacts", []); gfx0 = PACTS["grace"]["effects"]
    own_ids = set(cls.get("skills", [])) | set(cls.get("passives", [])) | set(job.get("skills", [])) | set(job.get("passives", [])) | set(job.get("skills_dance", []))

    def grace_for(sid):
        """player.gd::grace_on: the pact feeds the class's own skills and plagiarized ones (a power without a skill, like gospel_might, gets none)."""
        own = sid[:-2] if sid.endswith("_x") else sid
        return grace_on and (own in own_ids or own in (b.get("plag") or []))

    def power_mult(pid, key):
        """player.gd::power_mod_mult x power_dex_mult (0.2.13): buff power, Grace and DEX on the mods of a power."""
        if "DEX_POWERS" not in K: return 1.0
        dm = key in G["BUFF_POWER_DMG_KEYS"]
        return (1 + (pb0 + (gfx0["grace_buff"] if grace_for(pid) else 0)) * (bp_share if dm else 1)) \
            * ((1 + K["BUFF_LV_DMG"] * b["L"] if V2 and dm else 1 + K["DEX_SUPPORT"] * dex * (dex_share if dm else 1))
               if (pid in G["DEX_POWERS"] or pid.startswith("spirit_")) else 1.0)        # player.gd::power_dex_mult (0.3.0)

    st = dict(eff=eff, mods=mods, effects=effects, meta=meta, skills=skills, L=b["L"], pacts=list(b.get("pacts", [])))
    st["stat_pct_raw"] = pct_raw
    st["forge_on"], st["forge_lv"], st["forge_job"] = forge_on, flv, jid
    st["song"] = song
    # main.gd::_pet_skill kind "power": PET_POWERS mods for `time` s every `every` s (War Cry +dmg, Moonlight aspd).
    # Averaged over the cycle (uptime = time / every); a power in "extra" fires with its parent skill.
    pet_up = {}
    # player.gd::duration_mult; Player.add_power multiplies the time of every power by it AGAIN (skills.gd v("duration") already did)
    dm_ = min(1 + K["DURATION_MAX"], 1 + K["DEX_DURATION"] * dex + mods.get("duration", 0))
    if pet:
        def _pp(sk, every):
            if not sk: return
            if sk.get("kind") == "power":
                for k_, v_ in (G["PET_POWERS"].get(sk.get("power"), {}).get("mods") or {}).items():
                    pet_up[k_] = pet_up.get(k_, 0) + float(v_) * min(1.0, float(sk.get("time", 0)) * dm_ / max(0.1, every))
            _pp(sk.get("extra"), every)
        psk = PETS[pet].get("skill") or {}
        _pp(psk, float(psk.get("every", 1e9)))
    # ---- powers cast by skills, as average uptime (duration / recast), like the pet powers: Union, Heat Barrel (standing still)
    cdm_ = 1 / (1 + soft_haste(g, K["DEX_HASTE"] * dex + mods.get("haste", 0) + K["AGI_SKILL_HASTE"] * eff["agi"])) / (1 + mods.get("grade_haste", 0))

    def cycle(sid):
        """(duration, recast period, uptime) of a power skill (skills.gd v("duration") -> Player.add_power, both x duration_mult): it is
        cast again when it ends and its cooldown is over."""
        d_ = sv(g, sid, "duration", skills[sid]) * dm_ * dm_; c_ = sv(g, sid, "cooldown", skills[sid]) * cdm_
        per = max(d_, c_, 0.1); return d_, per, min(1.0, d_ / per)
    st["cycle"] = cycle
    bp1 = effects.get("buff_power", 0)
    st["union_up"] = 0.0
    if "union" in skills:
        u_ = st["union_up"] = cycle("union")[2]
        if "u_cosmos" in effects and "U_COSMOS_DURATION" in K:             # Star of Blessing: x3 time, then half the cooldown, counted from its end
            d3_ = cycle("union")[0] * K["U_COSMOS_DURATION"]
            d3_ *= 1 + K.get("U_COSMOS_EXT_CAP", 0.0)    # 0.3: each kick in Union adds U_COSMOS_KICK_EXT s, up to +EXT_CAP of the time (kicks land often)
            u_ = st["union_up"] = d3_ / (d3_ + sv(g, "union", "cooldown", skills["union"]) * cdm_ * K["U_COSMOS_COOLDOWN"])
        for k_, v_ in G["SKILL_POWERS"]["union"]["mods"].items():
            if k_ in ("aspd", "dmg", "crit"): pet_up[k_] = pet_up.get(k_, 0) + float(v_) * power_mult("union", k_) * u_
    coins = int(effects.get("coins", 0))                                   # Coin Flip: full purse (a hit taken would cost one)
    if "heat_barrel" in skills:                                            # player.gd::_tick_heat at full heat, standing still
        hb = SK["heat_barrel"]; lv_ = skills["heat_barrel"]
        for k_ in ("aspd", "dmg"):
            pet_up[k_] = pet_up.get(k_, 0) + (sv(g, "heat_barrel", k_, lv_) + float(hb.get("coin_" + k_, 0)) * coins) * (1 + bp1 * bp_share) * K["HEAT_STILL_MAX"]
    pet_up["dmg"] = pet_up.get("dmg", 0) + K.get("COIN_DMG", 0.0) * coins
    pet_up["crit"] = pet_up.get("crit", 0) + K.get("COIN_CRIT", 0.0) * coins
    if "u_tiger" in effects and "U_TIGER_CD" in K:                         # uniques.gd::after_hurt: the Emperium touches every 1.5 s, so the power never ends
        pet_up["aspd"] = pet_up.get("aspd", 0) + float(G["LEGEND_POWERS"]["tiger_rush"]["mods"]["aspd"])
    st["pet_power"] = pet_up
    # ---- _counters
    job_more = float(job.get("dmg_more", 1.0))
    rule_open = bool(b.get("rule_open", True)) and "ASHURA_MULT" in K        # player.gd::has_rule: open after the class's first Rebirth
    st["rule_open"] = rule_open; rules = {}
    if rule_open:
        if jid == "whitesmith" and float(acct.get("bank") or 0) > 0: rules["fortune"] = ws_fortune(g, float(acct["bank"]))
        if jid == "high_priest":
            n_ = sum(1 for x in G["SACRAMENTS"] if x in skills or x + "_x" in skills)
            rules["sacraments"] = 1 + K["SACRAMENT_DMG"] * n_; st["sanctified"] = n_ >= K["SANCTIFIED_AT"]
            if "LIGHT_SHARE" in K: rules["holy_wrath"] = 1.0                 # player.gd::light_on (caster.py: healed amount -> holy burst)
        if jid == "lord_knight" and gear.get("shield") and item_def(g, gear["shield"])["slot"] == "weapon": rules["dual_edge"] = K["DUAL_EDGE_MULT"]
        if jid == "high_wizard" and int(b.get("max_skills", 6)) >= 7 and n_attack >= 7: rules["limitless"] = 1 + K["HW_FULL_COMBO"]
        if jid == "professor": rules["conclave"] = 1.0                   # caster.py: spells x (1 + CONCLAVE_OVER x double cast)
        if jid == "paladin": rules["faith"] = 1.0                        # caster.py: Glory
        if jid == "sniper":                    # Elite Marksman: +ELITE_RANGE_PER per m past ELITE_RANGE_FROM (cap ELITE_RANGE_MAX);
            d_ = float(b.get("range_m", 10.0))  # assumption: the Sniper shoots from 10 m (the Emperium stands still)
            st["elite_far"] = max(0.0, d_ - K["ELITE_RANGE_FROM"])
            rules["elite"] = 1 + min(K["ELITE_RANGE_MAX"], K["ELITE_RANGE_PER"] * st["elite_far"])
        if jid in ("kagerou", "oboro"): rules["hijutsu"] = 1.0             # caster.py: Secret Technique casts
        if jid == "star_gladiator": rules["constellation"] = 1.0       # caster.py: Stellar Judgment events
        if jid == "champion":                  # Ashura Avatar: ASHURA_TIME s of x ASHURA_MULT after every ASHURA_CHARGE s of fighting
            up_ = K["ASHURA_TIME"] / (K["ASHURA_TIME"] + K["ASHURA_CHARGE"]); st["ashura_up"] = up_
            rules["ashura"] = 1 + 2 * K["ASHURA_EXTRA_SHARE"] * up_          # ASHURA_MULT = 1 + 2 x ASHURA_EXTRA_SHARE (the dump loses the expression)
        if jid == "clown" and st.get("songs_on", True) and song:      # Metronome: full Rhythm (assumption: on-beat presses)
            rules["rhythm"] = 1 + K["RHYTHM_DMG"] * K["RHYTHM_MAX"]
    st["rules"] = rules
    for k_, v_ in rules.items():
        if k_ in ("fortune", "sacraments", "dual_edge", "ashura", "rhythm", "elite"): job_more *= v_     # player.gd::_counters dmg_mult
    pacts_ = b.get("pacts") or []
    if ("horizon" in pacts_ or "brawl" in pacts_) and "horizon" in G["PACTS"]:
        # player.gd::pos_mult (0.3, skill and basic hits, like Elite Marksman): ASSUMPTION without b["range_m"] the hero stands at the pact's
        # best distance (Horizon 15 m, Brawl 3 m; both: 3 m)
        d_ = float(b["range_m"]) if b.get("range_m") is not None else (3.0 if "brawl" in pacts_ else 15.0)
        pm_ = 1.0
        if "horizon" in pacts_:
            f_ = G["PACTS"]["horizon"]["far"]
            pm_ *= f_["close_mult"] if d_ <= f_["close"] else 1 + min(f_["max"], f_["per"] * max(0.0, d_ - f_["from"]))
        if "brawl" in pacts_:
            n_ = G["PACTS"]["brawl"]["near"]
            if d_ <= n_["full"]: pm_ *= 1 + n_["max"]
            elif d_ < n_["fade"]: pm_ *= 1 + n_["max"] * (n_["fade"] - d_) / (n_["fade"] - n_["full"])
            elif d_ > n_["far"]: pm_ *= n_["far_mult"]
        st["pos_mult"] = pm_; job_more *= pm_
    if V2 and jid in ("crusader", "paladin") and "dmg_more" in job: job_more = K["paladin.V2_BUFF_DMG_MORE"]
    if V2 and jid in (G.get("V2_DMG_MORE") or {}): job_more = float(G["V2_DMG_MORE"][jid])
    dmg_mult = (1 + mods.get("dmg", 0) + pet_up.get("dmg", 0)) * max(.1, 1 + risk) * (1 + mods.get("grade_mult", 0)) * job_more \
        * K["HEL_MARK_DMG"] ** acct.get("marks", 0)         * (1 + effects.get("dragon", 0))   # 0.2.10 player.gd:1176 _counters: Dragonology (Professor) is its own multiplier
    crit = K["CRIT_BASE"] + K["LUK_CRIT"] * eff["luk"] + mods.get("crit", 0) + sol["crit"] * lone + pet_up.get("crit", 0)
    crit_raw, cd_raw = crit, K["CRIT_DMG_BASE"] + mods.get("crit_dmg", 0) + K["LUK_CRIT_DMG"] * eff["luk"]
    cd = K["CRIT_DMG_BASE"] + mods.get("crit_dmg", 0) + K["LUK_CRIT_DMG"] * eff["luk"] + max(0, crit - 1) * K["CRIT_OVERFLOW_DMG"]
    crit = min(1.0, crit)
    spheres = int(mods.get("spheres", 0))
    # player.gd basic_stat/basic_by_int: with Mace Mastery the basic attack scales with max(STR, INT)
    basic_stat = max(eff["str"], eff["int"]) if "mace_mastery" in b["skills"] else eff["str"]
    st["proc_int_basic"] = K["STR_DMG"] * max(0.0, eff["int"] - basic_stat)              # player.gd:1196 (0.2.10)
    st["proc_int_hit"] = K["STR_DMG"] * max(0.0, eff["int"] - max(eff["str"], eff["vit"]))  # player.gd:1160
    basic_mult = 1 + K["STR_DMG"] * basic_stat + mods.get("basic_dmg", 0) + mods.get("sphere_power", 0) * spheres + sol["basic_dmg"] * lone
    aspd_bonus = mods.get("aspd", 0) + (K["SPHERE_ASPD"] * spheres if spheres > 0 else 0) + pet_up.get("aspd", 0)
    # player.gd::area_mult / mount / weapon for skills (caster.py)
    area_raw = K["INT_AREA"] * max(eff["str"], eff["int"]) + mods.get("area", 0) + mods.get("magnet", 0) * effects.get("magnet_area", 0)
    area_cap = K["AMP_AREA_MAX"] if effects.get("amp", 0) > 0 else K["AREA_MAX"]      # player.gd recompute: Amplify has its own cap
    skill_base = 1 + max(0, area_raw - area_cap) * K["AREA_OVERFLOW_DMG"]
    st["area_mult"] = 1 + min(area_cap, max(0.0, area_raw))
    # job_engines.gd::mult, the parts that are always on (source "skill" or "basic", never DoTs; they stay inside the DoT base)
    jm = 1.0
    if jid in (K.get("FORGE_JOBS", []) or []): jm *= K["job_engines.SMITH_POWER"]
    if jid in ("bard", "clown"): jm *= K["job_engines.BARD_POWER"]
    st["job_mult"] = jm
    lance = 1.0
    if "peco_riding" in skills and jid in (G.get("MOUNTS") or {}): lance *= K["MOUNT_LANCE"]
    if wkind == "spear": lance *= K["SPEAR_LANCE"]
    st["lance_mult"] = lance
    st["weapon_refine"] = int((gear.get("weapon") or {}).get("refine", 0))
    st["huuma"] = any(weapon_kind(g, it["id"]) == "huuma" for s_, it in gear.items() if s_ in ("weapon", "shield"))
    sh = gear.get("shield")
    st["shield"] = None
    if sh and I[sh["id"]]["slot"] == "shield":
        st["shield"] = dict(refine=int(sh.get("refine", 0)), rank=int(I[sh["id"]].get("rank", 1)), grade=int(sh.get("grade", 0)))
    dur_raw = K["DEX_DURATION"] * dex + mods.get("duration", 0)
    skill_base += max(0.0, dur_raw - K["DURATION_MAX"]) * K.get("DURATION_OVERFLOW_DMG", 0.0)   # 0.2.13: half of the lost duration
    sd = mods.get("skill_dmg", 0); amp = skill_dmg_amp(g, sd)
    support = 1 + K["DEX_SUPPORT"] * dex
    haste = K["DEX_HASTE"] * dex + mods.get("haste", 0); agi_haste = K["AGI_SKILL_HASTE"] * eff["agi"]
    grade_haste = mods.get("grade_haste", 0)
    st.update(dmg_mult=dmg_mult, crit=crit, crit_dmg=cd, basic_mult=basic_mult, aspd_bonus=aspd_bonus, skill_base=skill_base, amp=amp,
              support=support, risk=risk, spheres=spheres, lone=lone, free=free, stat_cap=stat_cap)
    refund = min(K["ELITE_REFUND_CAP"], K["ELITE_REFUND"] + K["ELITE_REFUND_PER"] * st["elite_far"]) if "elite" in st["rules"] else 0.0
    # player.gd::elite_refund / _elite_boss_tick (0.3.0): hitting a boss cuts every cooldown by `refund` s each second
    st["cd_mult"] = lambda w_int=0.0: 1 / (1 + soft_haste(g, haste + agi_haste * (1 - w_int))) / (1 + grade_haste) / (1 + refund)
    st["duration_mult"] = min(1 + K["DURATION_MAX"], 1 + K["DEX_DURATION"] * dex + mods.get("duration", 0))
    bp = effects.get("buff_power", 0)
    grace = "grace" in b.get("pacts", [])
    gfx = PACTS["grace"]["effects"]
    st["steel"] = sv(g, "steel_body", "proc_power", skills["steel_body"]) * (1 + bp) if skills.get("steel_body") else 0.0
    if V2: st["steel"] *= (1 + K["BUFF_LV_DMG"] * b["L"]) * K["STEEL_PROC_V2"]      # skills.gd:380 (0.3.0)
    st["steel_up"] = st["cycle"]("steel_body")[2] if st["steel"] else 0.0; st["steel"] *= st["steel_up"]      # Steel Body is a power too
    sig = "signum_crucis_x" if "signum_crucis_x" in skills else ("signum_crucis" if "signum_crucis" in skills else None)
    if sig:
        gb = gfx["grace_buff"] if grace else 0
        f = sv(g, sig, "frail", skills[sig]) * (1 + (bp + gb) * bp_share) * (1 + K["DEX_SUPPORT"] * dex * dex_share) \
            * (1 + (gfx["grace_debuff"] if grace else 0)) * float(SK[sig].get("boss_frail", 1.0))
        st["signum"] = f; st["signum_cd"] = sv(g, sig, "cooldown", skills[sig]) * st["cd_mult"]()
    else:
        st["signum"] = 0.0; st["signum_cd"] = 99
    # ---- arma / golpe (aspd, swing_hits, attack_delay, basic_atk)
    # player.gd::weapon_feel: relative to the job's own weapon kind (JOB_WEAPON_KINDS[job2 or class][0]), no change when equal or unknown
    WKA = G["WEAPON_KIND_ATTACK"]
    kind = wkind
    path = b.get("job") or ["acolyte", "job2_alt", "trans"]
    JWK = G["JOB_WEAPON_KINDS"]
    kinds = JWK.get(str(job.get("id")) if has_job2 else path[0], JWK.get(path[0], []))
    own_kind = kinds[0] if kinds else ""
    feel = {"aspd": 0.0, "dmg": 1.0}
    if kind != own_kind and kind in WKA and own_kind in WKA:
        feel = {"aspd": WKA[kind]["aspd"] - WKA[own_kind]["aspd"], "dmg": WKA[kind]["dmg"] / WKA[own_kind]["dmg"]}
    base_aspd = float(cls["basic"]["aspd"]) + feel["aspd"] + (float(G["JOB_ASPD_BONUS"]["trans" if reborn else "job2"]) if has_job2 else 0.0)
    cut = (1 + eff["agi"] * K["AGI_ASPD_PER_POINT"]) / K["AGI_ASPD_DIV"] / 10
    mx = K["MAX_SWING_HITS"]

    def speed(bonus):
        """player.gd::attack_delay / swing_hits: (delay, flow) with this attack speed bonus."""
        raw = (K["ASPD_CEIL"] - base_aspd) * keep(g, cut) * keep(g, max(0, bonus)) * K["ASPD_DELAY_K"]
        fl = max(1.0, K["MIN_ATTACK_DELAY"] / max(raw, 1e-9))
        if fl > K["SWING_SOFT_FROM"]: fl = K["SWING_SOFT_FROM"] + (fl - K["SWING_SOFT_FROM"]) ** K["SWING_SOFT_POW"]
        return max(K["MIN_ATTACK_DELAY"], raw), fl
    st["delay"], flow = speed(aspd_bonus)
    st["flow"] = flow
    # doram.gd::_speed / aspd_share / summon_hits / move_share
    bare = max(0.1, (200.0 - float(cls["basic"]["aspd"])) * 0.02)
    spd = bare / max(1e-6, st["delay"] / max(1.0, flow))
    st["summon_aspd"] = min(1.0, max(K.get("SUMMON_ASPD_MIN", 1.0), 1.0 / spd))
    over_ = spd * K.get("SUMMON_ASPD_MIN", 1.0)
    st["summon_hits"] = over_ ** K.get("SUMMON_HITS_POW", 0.0) if over_ > 1 else 1.0
    st["move_share"] = min(K.get("SUMMON_MOVE_MAX", 1.0), max(1.0, 1 + K["AGI_MOVE"] * eff["agi"] + mods.get("move", 0.0)))
    st["power"] = flow / mx if flow > mx else 1.0
    st["mains"] = min(float(mx), flow)
    count_items = int(mods.get("count", 0)) - int(meta.get("count", 0))
    # player.gd::_basic_attack: melee extras = melee_hits + items' count; ranged extras = extra_count only; arrows have no double hits
    ranged, bullet = bool(cls["basic"].get("ranged")), bool(cls["basic"].get("bullet"))
    st["extra"] = max(0, int(mods.get("count", 0))) if ranged else int(meta.get("melee_hits", 0)) + max(0, count_items)
    from .uniques import double_hits
    st["double"] = 0.0 if ranged and not bullet else double_hits(g, effects)
    st["left"] = left if not ranged and jid in (G.get("DUAL_JOBS") or ()) else 0.0        # the left-hand weapon's own basic hit
    # one swing: (power of the blow, chance that it happens)
    def blows_of(power, mains):
        mn = math.floor(mains + 1e-9)
        return [(power, 1.0)] * mn + ([(power, mains - mn)] if mains - mn > 1e-9 else []) \
            + [(power * K["BASIC_EXTRA_DMG"], 1.0)] * st["extra"] + [(1.0, 1.0)] * int(st["double"]) \
            + ([(1.0, st["double"] - int(st["double"]))] if st["double"] - int(st["double"]) > 1e-9 else []) + ([(st["left"], 1.0)] if st["left"] > 0 else [])
    st["blows"] = blows_of(st["power"], st["mains"])

    def swing_at(more):
        """(delay, power, blows) of the swing with `more` attack speed on top (Gospel's haste verse)."""
        d_, f_ = speed(aspd_bonus + more); p_ = f_ / mx if f_ > mx else 1.0
        return d_, p_, blows_of(p_, min(float(mx), f_))
    st["swing_at"] = swing_at
    st["basic_atk"] = (float(cls["basic"]["atk"]) + (1 + basic_stat * K["RO_STAT_PER_PICK"]) * K["BASIC_STR_ATK"]) \
        * (1 + effects.get("aura_blade", 0)) * feel["dmg"]
    # ---- procs
    st["procs"], st["procs_hit"], st["own_skill_bonus"] = card_procs(g, b, gear, album, sockets)
    if "bare_blade" in effects:              # Pact of the Bare Blade (0.3.0): no card/gear autocasts; basic x proc_level_mult x BARE_BLADE_DMG
        st["procs"], st["procs_hit"], st["own_skill_bonus"] = [], [], {}
        st["basic_atk"] *= proc_level_mult(g, b["L"]) * K["BARE_BLADE_DMG"]           # player.gd::bare_blade_mult
    st["proc_more"] = 1 + effects.get("proc_chance", 0)
    L = b["L"]; plm = proc_level_mult(g, L)
    hl = skills.get("heal", 1)
    st["lg_heal"] = "lg_heal" in effects
    st["support_dmg"] = 1 + K["BUFF_LV_DMG"] * L if V2 else support
    st["heal_unit"] = sv(g, "heal", "amount", hl) * plm * (1 + effects.get("heal_power", 0) * K.get("HEAL_POWER_DMG_SHARE", 1.0)) \
        * st["support_dmg"] * K["LG_HEAL_DMG"]
    pp = effects.get("proc_power", 0); st["proc_power"] = pp

    V2_SCALE = K.get("paladin.V2_SCALE", None) or ({"shield_boomerang": 1, "grand_cross": 1, "holy_cross": 1} if "paladin.V2_CHAIN_RAMP" in K else {})

    def skill_weights(sid):
        """player.gd::skill_weights: copied skills (not in the class lists) and HIGHER_STAT_SKILLS use the higher of STR/INT; Paladin 0.2.15."""
        own = sid[:-2] if sid.endswith("_x") else sid
        if jid == "paladin" and own in V2_SCALE and own in own_ids:
            k_, h_ = (K["paladin.V2_BUFF_STAT"], K["paladin.V2_BUFF_HP"]) if V2 else (0.5, 1.0)     # paladin.gd:41 (0.3.0)
            if own == "shield_boomerang": return {"str": k_, "hp": h_}
            return {"int": k_, "hp": h_} if eff["int"] > eff["str"] else {"str": k_, "hp": h_}
        if own in G.get("HIGHER_STAT_SKILLS", []) or (sid in skills and own not in own_ids):
            return {"int": 1.0} if eff["int"] > eff["str"] else {"str": 1.0}
        if own == "reflect_shield" and jid == "paladin": return {"str": 1.0, "hp": 1.0}
        if own == "asura_strike" and V2: return G["_SCALE_PHYS"]            # game_data.gd::skill_stats (0.3.0): full STR
        return G["SKILL_SCALE"].get(own, G["_SCALE_MAGIC"] if SK.get(sid, {}).get("magic") else G["_SCALE_PHYS"])
    st["skill_weights"] = skill_weights

    def skill_mult_plain(sid):
        w = skill_weights(sid)
        out = (skill_base + sum(v * K["INT_SKILL_DMG"] * eff.get(k, 0) for k, v in w.items() if k in eff)) * amp
        if w.get("hp"):                    # player.gd::hp_stat (scaling_hp: full HP + the shield you carry)
            out += w["hp"] * K["INT_SKILL_DMG"] * max(1.0, st.get("hp_scale", 1.0)) ** K["HP_STAT_POW"] / K["HP_STAT_DIV"] * amp
        return out

    def proc_by_int(skill):   # game_data.gd proc_by_int -> skill_stats(skill).has("int")
        own = skill[:-2] if skill.endswith("_x") else skill
        w = G["SKILL_SCALE"].get(own, G["_SCALE_MAGIC"] if SK.get(skill, {}).get("magic") else G["_SCALE_PHYS"])
        return "int" in w

    def kind_mult(skill, stack=1.0, steel=True):
        k = plm * K["PROC_DMG"] * float(G["PROC_SKILL_DMG"].get(skill, 1.0)) * (1 + pp) * stack * ((1 + st["steel"]) if steel else 1)
        # player.gd proc_kind_mult: a proc of an INT-scaled skill (proc_by_int: SKILL_SCALE has "int"; Heal since 0.2.10) adds proc_int_basic
        km = (basic_mult + mods.get("proc_dmg", 0) + (st["proc_int_basic"] if proc_by_int(skill) else 0)) * k
        for sid in (skill + "_x", skill):
            if sid in skills:
                own = skill_mult_plain(sid) * stack * (1 + pp) * ((1 + st["steel"]) if steel else 1)
                return max(km, own)
        return km
    GUN = set(G.get("GUN_MARK_SKILLS", [])) if "POISON_SPEED_POW" in K else set()      # own_as_proc came with 0.2.13
    ROGUE_OWN = ("back_stab", "raid", "full_strip", "envenom", "throw_stone", "double_strafe")   # thief_arts.gd ROGUE_OWN

    def skill_mult_for(sid):
        """player.gd::skill_mult_for (0.2.13): own_as_proc (Gunslinger weapons, Taekwon kicks except Soul Linker) hit as their
        autocast when that is more; a Rogue/Stalker with Intimidate grows its own skills with the base level (own_growth)."""
        out = skill_mult_plain(sid); own = sid[:-2] if sid.endswith("_x") else sid
        if "POISON_SPEED_POW" not in K: return out
        if (path[0] == "gunslinger" and own in GUN) or (path[0] == "taekwon" and jid != "soul_linker" and SK.get(own, {}).get("type") == "kick"):
            k = plm * K["PROC_DMG"] * float(G["PROC_SKILL_DMG"].get(own, 1.0)) * (1 + pp) * (1 + st["steel"])
            return max(out, (basic_mult + mods.get("proc_dmg", 0) + (st["proc_int_basic"] if proc_by_int(own) else 0)) * k)
        if path[0] == "thief" and jid in G.get("ROGUE_JOBS", ()) and "intimidate" in skills and own in ROGUE_OWN: out *= plm
        return out
    st["skill_mult_for"] = skill_mult_for
    st["skill_mult_plain"] = skill_mult_plain
    st["kind_mult"] = kind_mult
    st["kind_heal"] = kind_mult("heal")
    max_hp = (float(cls["hp"]) + K["VIT_FLAT_HP"] * eff["vit"] + mods.get("max_hp", 0) + b.get("stew_hp", 0)) \
        * (1 + mods.get("max_hp_pct", 0) + K["VIT_HP_PCT"] * eff["vit"]) * (1 + mods.get("grade_hp", 0))
    # max HP of the game's own character sheet (export): what the engine cannot know, mostly Immortal Stew's HP per kill, becomes flat HP
    hpk = (1 + mods.get("max_hp_pct", 0) + K["VIT_HP_PCT"] * eff["vit"]) * (1 + mods.get("grade_hp", 0))
    st["hp_extra"] = max(0.0, (b.get("hp_sheet") or 0) - max_hp) / hpk
    max_hp += st["hp_extra"] * hpk
    st["max_hp"] = max_hp
    st["armor"] = float(cls.get("armor", 0.0)) + mods.get("armor", 0.0)          # player.gd recompute (without powers)
    # ---- the shield you carry (skills.gd "shield", First Aid's bandage, pet shields): the Emperium's touch passes it by (take_damage: a touch
    # only costs HP), so it never goes down. player.gd::scaling_hp = max HP + shield. Cast in the skills' order; a cast fails over half of it.
    vs_ = 1 + K.get("VIT_SHIELD", 0.0) * eff["vit"]; shp, src_ = 0.0, ""
    SX = G.get("SHIELD_X") or {}
    for sid, lv in skills.items():
        s_ = SK[sid]
        if s_["type"] == "shield":
            am_ = (sv(g, sid, "amount", lv) + max_hp * float(s_.get("amount_hp", 0.0))) * support * (1 + (gfx0.get("grace_shield", 0.0) if grace_for(sid) else 0.0)) * vs_
            if sid.startswith("kaite"): am_ *= 1 + effects.get("kaite_power", 0.0)
            if shp <= am_ * 0.5: shp, src_ = am_, sid
        elif "shield_hp" in s_:
            am_ = max_hp * min(sv(g, sid, "shield_hp", lv) * support, K["FIRST_AID_SHIELD_MAX"]) * vs_
            if shp < am_ * 0.5 and src_ not in SX: shp, src_ = am_, sid
    for q_ in ([psk, psk.get("extra") or {}] if pet else []):             # main.gd::_pet_skill "shield" (the source stays the skill's)
        if q_.get("kind") == "shield": shp = max(shp, max_hp * float(q_["pct"]) * vs_)
    st["shield_hp"], st["shield_src"], st["vit_shield"] = shp, src_, vs_
    st["hp_scale"] = max_hp + shp
    sx_ = (SX.get(src_) or {}) if shp > 0 else {}                          # player.gd::shield_x (Endure EX: when-hit procs +100%, reflect)
    st["shield_hit"] = float(sx_.get("hit_proc", 0.0)); st["reflect"] = effects.get("reflect", 0.0) + float(sx_.get("reflect", 0.0))
    # ---- Sleipnir (player.gd gallop_bonus): damage while you move and GALLOP_GRACE 1 s after. Free in the Festival: a step per second keeps it.
    # Heat Barrel wants you standing still, so there it counts 0
    gal_ = 0.0
    for it in gear.values():
        fx_ = item_fx(g, it, worn)
        if "gallop" in fx_ and "GALLOP_MAX" in K: gal_ += float(K["GALLOP_DMG"] if fx_["gallop"] is None else fx_["gallop"])
    move_ = K["AGI_MOVE"] * eff["agi"] + mods.get("move", 0.0)
    if st["union_up"]: move_ += float(G["SKILL_POWERS"]["union"]["mods"].get("move", 0.0)) * power_mult("union", "move") * st["union_up"]
    st["gallop"] = min(K["GALLOP_MAX"], gal_ * max(0.0, move_)) if gal_ > 0 and "heat_barrel" not in skills else 0.0
    hit_k = plm * K["PROC_DMG"] * (1 + pp) * (1 + st["steel"])
    st["kind_heal_hit"] = (1 + K["STR_DMG"] * max(eff["str"], eff["vit"]) + mods.get("proc_dmg", 0) + (st["proc_int_hit"] if proc_by_int("heal") else 0)) * hit_k * (1 + math.sqrt(st["hp_scale"]) * K["PROC_HIT_HP_ROOT"])         * (1 + effects.get("hit_proc_power", 0.0))                                             # Bloody Oath (0.3)
    st["vs"] = (1 + effects.get("vs_boss", 0)) * (1 + (K["DOOM_BOSS_DMG"] if mods.get("doom", 0) > 0 else 0)) * (1 + mods.get("vs_mvp", 0))
    st["vs_core"] = st["vs"]                                      # the part Martyr's Reckoning replaces (again = 1.0)
    # main.gd::damage_enemy: Weapon Perfection x (1 + wp) on bosses, and the damage roll is always the top one (1.1; mean 1.0 without it)
    wp = effects.get("weapon_perfection", 0)
    if wp > 0: st["vs"] *= (1 + wp) * 1.1
    ultra = cd >= K["ULTRA_CRIT_AT"]
    # game_data.gd::lethal_at / lethal_chance / assassinate_chance: Assassin Cross with EDP has its own lethal crit and Assassinate
    if jid == "assassin_cross" and "edp" in skills and "ASSASSIN_LETHAL_AT" in K:
        if cd >= K["ASSASSIN_LETHAL_AT"]:
            asn = min(K["ASSASSINATE_MAX"], K["ASSASSINATE_BASE"] + K["ASSASSINATE_PER_X"] * (cd - K["ASSASSIN_LETHAL_AT"]))
            lb_ = K.get("ASSASSIN_LETHAL_BONUS", K["LETHAL_CRIT_BONUS"])                 # game_data.gd::lethal_bonus (0.3.0: x2.5)
            ab_ = min(K.get("ASSASSINATE_BONUS_MAX", 1e9), K["ASSASSINATE_BONUS"] + K.get("ASSASSINATE_BONUS_PER_X", 0.0) * (cd - K["ASSASSIN_LETHAL_AT"]))
            lethal = 1 + K["ASSASSIN_LETHAL_CHANCE"] * ((1 - asn) * lb_ + asn * ab_ - 1)
        else: lethal = 1
    else:
        lethal = 1 + K["LETHAL_CRIT_CHANCE"] * (K["LETHAL_CRIT_BONUS"] - 1) if cd >= K["LETHAL_CRIT_AT"] else 1
    def critf_at(more=0.0, k=1.0):
        """Crit factor with main.gd crit_bonus / crit_dmg_bonus (Back Stab EX): the ultra and lethal thresholds use the plain crit damage."""
        c_ = min(1.0, crit + more)
        return (1 - c_) + c_ * cd * k * (K["ULTRA_CRIT_BONUS"] if ultra else 1) * lethal
    st["critf_at"] = critf_at; st["ninja"] = path[0] == "ninja"
    st["critf"] = (1 - crit) + crit * cd * (K["ULTRA_CRIT_BONUS"] if ultra else 1) * lethal
    st["crit_roll"] = lambda rng: cd * (K["ULTRA_CRIT_BONUS"] if ultra else 1) * (K["LETHAL_CRIT_BONUS"] if lethal > 1 and rng.random() < K["LETHAL_CRIT_CHANCE"] else 1)
    st["skill_mult_max"] = max((skill_base + K["INT_SKILL_DMG"] * eff[x]) * amp for x in ("str", "int"))      # player.gd skill_mult (tags without a skill)
    st["skill_mult_int"] = (skill_base + K["INT_SKILL_DMG"] * eff["int"]) * amp
    st["proc_mult"] = 1 + K["STR_DMG"] * eff["str"] + mods.get("proc_dmg", 0)                                  # player.gd proc_mult (AUTOCAST_TAGS)
    st["bank"] = float(acct.get("bank") or 0); st["bash_kills"] = float(acct.get("bash_kills") or 0)
    # ---- Critical Explosion (skills.gd "fury", main.gd::_ki_chain): while it lasts + crit, + crit damage, and each crit of a basic or own
    # skill hit (not procs, not DoTs) has fury_chain chance to hit again for FURY_CHAIN_DMG (the same target when it is alone)
    st["fury"] = None
    if "critical_explosion" in skills:
        lv_ = skills["critical_explosion"]; bb = 1 + bp1 * bp_share
        c2 = crit_raw + sv(g, "critical_explosion", "crit", lv_) * bb; d2 = cd_raw + sv(g, "critical_explosion", "crit_dmg", lv_) * bb
        d2 += max(0.0, c2 - 1) * K["CRIT_OVERFLOW_DMG"]; c2 = min(1.0, c2)
        le2 = 1 + K["LETHAL_CRIT_CHANCE"] * (K["LETHAL_CRIT_BONUS"] - 1) if d2 >= K["LETHAL_CRIT_AT"] else 1
        f2 = (1 - c2) + c2 * d2 * (K["ULTRA_CRIT_BONUS"] if d2 >= K["ULTRA_CRIT_AT"] else 1) * le2
        dur_, per_, _ = cycle("critical_explosion")
        st["fury"] = dict(ratio=f2 / st["critf"], ki=1 + c2 * min(1.0, sv(g, "critical_explosion", "ki_chain", lv_)) * K["FURY_CHAIN_DMG"], dur=dur_, per=per_)
    # ---- Provoke (main.gd: every hit on a provoked monster x (1 + vuln)); a Paladin hits them PROVOKED_DMG harder
    # (the mark is on the enemy: v("duration") x TAUNT_BOSS, gone with it; Provoke EX marks again every `pulse` s while its power lasts)
    st["provoke"] = None
    for sid in ("provoke_x", "provoke"):
        if sid in skills and "vuln" in SK[sid]:
            st["provoke"] = dict(vuln=sv(g, sid, "vuln", skills[sid]) * (1 + (gfx["grace_debuff"] if grace else 0)), pulse=float(SK[sid].get("pulse", 0.0)),
                                 time=sv(g, sid, "duration", skills[sid]) * dm_ * K.get("TAUNT_BOSS", 1.0), power=cycle(sid)[0],
                                 cd=max(0.15, sv(g, sid, "cooldown", skills[sid]) * st["cd_mult"]()), paladin=K.get("paladin.PROVOKED_DMG", 0.0) if jid == "paladin" else 0.0)
            break
    # ---- Martyr's Reckoning (skills.gd "sacrifice", main.gd: the basic hit becomes max(basic, HP x martyr_pct) while it lasts)
    # the armor of Provoke's power (LEGEND_POWERS) is on while it lasts: caster.py armor(t); Gospel's verses too
    LP = G.get("LEGEND_POWERS") or {}
    st["provoke_armor"] = float(LP[sid]["mods"].get("armor", 0.0)) * power_mult(sid, "armor") if st["provoke"] and sid in LP else 0.0
    st["gospel"] = None
    if any(x in skills for x in ("gospel", "gospel_x")) and "gospel_might" in LP:
        st["gospel"] = {k_: float(LP["gospel_" + w_]["mods"][k_]) * power_mult("gospel_" + w_, k_) for w_, k_ in (("might", "dmg"), ("guard", "armor"), ("haste", "aspd"))}
        st["gospel"].update(time=5.0 * dm_, might=1 + st["gospel"]["dmg"] / max(1e-9, 1 + mods.get("dmg", 0) + pet_up.get("dmg", 0)), hit_proc=K.get("GOSPEL_HIT_PROC", 0.0))
        st["swing_haste"] = swing_at(st["gospel"]["aspd"])
    st["martyr"] = None
    for sid in ("martyrs_reckoning_x", "martyrs_reckoning"):
        if sid in skills:
            dur_, per_, _ = cycle(sid)
            # martyr_pct is fixed at the cast: Provoke first (the player decides which one is cast before)
            pct_ = (sv(g, sid, "hp_dmg", skills[sid]) + (st["armor"] + st["provoke_armor"]) * float(SK[sid].get("tank_def_pct", 0.0))) * (1 + bp1 * bp_share)

            def mm_(arm): return (1 + K["paladin.ARMOR_PCT"] * max(0.0, arm)) * K["paladin.V2_MARTYR_DMG"] if "paladin.V2_MARTYR_DMG" in K and jid == "paladin" else 1.0
            st["martyr"] = dict(pct=pct_, base=st["hp_scale"] * pct_, mult_at=mm_, mult=mm_(st["armor"] + st["provoke_armor"]), dur=dur_, per=per_); break
    # ---- Mirror Image EX (main.gd::_core_mirror / _flush_shadows): every shadow repeats the basic hits with `mult` of their damage
    st["shadows"] = 0.0
    if "mirror_image_x" in skills:
        lv_ = skills["mirror_image_x"]; n_ = int(sv(g, "mirror_image_x", "count", lv_)) + int(effects.get("mirror_extra", 0))
        from .stats import over_mult
        share_ = SK["mirror_image_x"].get("mult")
        st["shadows"] = n_ * (K["SHADOW_STRIKE"] * (over_mult(g, SK["mirror_image_x"], "mult", lv_ - 1) if lv_ > 1 else 1.0) if share_ is None
                              else sv(g, "mirror_image_x", "mult", lv_))
    st["th_share"] = effects.get("th_share", 0.0)                          # lord_knight.gd::two_hand_swing
    # ---- Plagiarism copies: Preserve casts one, a Rogue/Stalker's copies deal x (1 + ROGUE_COPY_DMG)
    st["copies"] = [x for x in (b.get("plag") or []) if x in SK and "damage" in SK[x]]
    st["rogue_copy"] = jid in (G.get("PLAG_RULE_JOBS") or G.get("ROGUE_JOBS") or ()) and "ROGUE_COPY_DMG" in K and (st["rule_open"] or "ASHURA_MULT" not in K)
    st["own_ids"] = own_ids
    # ---- Mild Wind (skills.gd::_mild_wind, player.gd::basic_element): the basic element becomes the best of MILD_ELEMENTS against the
    # target while the power lasts (it wins over Aspersio). Recast with <= 2 s left; cast at the start (an enemy within range).
    if "mild_wind" in skills:
        d_, per_, _ = cycle("mild_wind")
        st["mild"] = (d_, max(sv(g, "mild_wind", "cooldown", skills["mild_wind"]) * cdm_, d_ - 2.0, 0.1))
    # ---- Sniper with Steel Crow: the falcon keeps the prey marked (main.gd prey_stacks: + PREY_DMG per stack on everything)
    if jid == "sniper" and "steel_crow" in skills and "PREY_DMG" in K:
        rate_ = (effects.get("auto_blitz", 0) + K["AUTO_BLITZ_LUK"] * eff["luk"]) * st["power"] * (st["mains"] + st["extra"]) / st["delay"]
        if rate_ >= 1: st["vs"] *= 1 + K["PREY_DMG"] * K["PREY_MAX"]
    st["melt"] = effects.get("melt", 0)
    st["judgment"] = round(effects.get("judgment", 0))
    st["grace"] = grace
    st["poison_cap"] = round(K["POISON_MAX_STACKS"] * (1 + effects.get("poison_cap", 0)))
    st["poison_amp"] = effects.get("poison_amp", 0)
    # 0.2.13 player.gd::poison_speed: the basic hit's dose x swing_hits^POISON_SPEED_POW
    st["poison_hit"] = (effects.get("poison_hit", 0) + mods.get("poison_hit", 0)) * st["flow"] ** K.get("POISON_SPEED_POW", 0.0)
    st["pet_skill"] = PETS[pet].get("skill") if pet else None
    st["hit_mult"] = 1 + effects.get("hit_proc", 0) + st["steel_up"] + st["shield_hit"]
    st["bleed_hit"] = effects.get("bleed_hit", 0); st["burn_hit"] = effects.get("burn_hit", 0)
    # ---- Lex Aeterna do jogador. Marca por golpe básico só com Aspersio (main.gd:4826, mult puro da skill);
    # lançamento ativo no cooldown com mult 1+(mult-1)×debuff_mult (skills.gd:293; Grace só em skill da classe/plágio).
    st["lex"] = None
    if skills.get("lex_aeterna"):
        llv = skills["lex_aeterna"]; m = sv(g, "lex_aeterna", "mult", llv)
        dbm = 1 + (gfx["grace_debuff"] if grace else 0)
        st["lex"] = dict(basic="aspersio" in skills, cast=True, every=K["LEX_BASIC_EVERY"],
                         mult_basic=m, mult_cast=1 + (m - 1) * dbm, dur=sv(g, "lex_aeterna", "duration", llv),
                         cd=sv(g, "lex_aeterna", "cooldown", llv) * st["cd_mult"]())
    return st
