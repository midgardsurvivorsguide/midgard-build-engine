"""Active skills on a single standing target (Emperium Festival / MVP dummy), event by event.

Mirrors (0.2.10):
  player.gd  cooldown loop (s.cd = cooldown x cd_for), cut_cooldowns(chain_cut, capped) after each cast (SP Recovery chain_cast),
             _double_cast / double_cast_chance / multi_casts (INT_DOUBLE x INT capped at INT_DOUBLE_MAX, + double_cast,
             + Double Casting sage_double x SAGE_DOUBLE_PROF uncapped for the Professor, at most MULTI_CAST_MAX_PROF copies,
             copy i lands INT_DOUBLE_DELAY x i later), Hindsight on each basic swing (hindsight x (1+proc_chance),
             HINDSIGHT_CD, random HINDSIGHT_SKILLS at the Hindsight level, tag "hindsight": not magic, so it scales with STR
             and does not make Elemental Combos or Coma), Dragonology (_skill_amp x (1 + DRAGON_HASTE_DMG x haste lost to soft_haste)).
  skills.gd  v(field) (amp on magic damage, extra_count), _bolt (count capped at BOLTS_MAX with the rest folded into each bolt,
             bolt i at i x bolt_gap + bolt_time), _aoe_target (one hit on a lone target at +0.25 s; spider_web webs it),
             _projectile hitscan same_target (count hits 0.07 s apart), _soul_strike (gap x i + flight), _ground (ticks every
             `tick` for duration x duration_mult).
  main.gd    damage_enemy subset for a lone boss: vs_boss / Doom / vs_mvp (`st["vs"]`), boss status mark (_boss_status_mark:
             freeze/stone for min(time,STATUS_MAX_TIME)/2 s; wind on freeze, fire on stone use the status element:
             Status Combo), weak_bonus, web (WEB_FIRE on fire/water/earth/wind for WEB_FIRE_TIME), _wiz_combo (Professor
             only with the Elements Pact: a mark of one element, a magic or proc hit of another detonates it 0.05 s later for
             base x COMBO_MULT x (1+combo_dmg) x reaction share; COMBO_CAP per 0.1 s; the reaction is a neutral "wiz_combo"
             hit that goes through damage_enemy again), Lich's Bone Wand Coma on a boss (u_coma chance per magic skill hit,
             x U_COMA_BOSS_MULT for U_COMA_BOSS_TIME s, then U_COMA_BOSS_CD), pet skill (_pet_skill: dmg x MVP_PET_DMG x
             (1 + MVP_PET_LEVEL_DMG x (L-1)), one strike on a lone target, every `every` s).
Everything lands on the fight's Target (target.py): debuffs, Lex, Judgment, Coma, DoT pools and HP are the same ones the basic attack
uses. Caster is driven by festival()'s loop: next() = time of the next event, step() runs it, on_blow() per landed basic blow,
on_spawn() when a new Emperium appears. Not yet: Soul Strike detonation, Legends/JobEngines/Uniques damage_mult (some).
Crits use the expected factor st["critf"].
"""
import heapq, math, random
from .stats import skill_value as sv, soft_haste
from .target import Target, el_mult
from .gear import item_def

DAMAGE_TYPES = ("bolt", "aoe_target", "projectile", "soul_strike", "ground", "melee_arc", "aoe_self", "backstab", "issen",
                "jupitel", "sightrasher", "gravity", "drill", "ice_trail", "cart_cannon",
                "line", "finger", "asura", "meteor", "soul_breaker", "full_strip", "steal", "charge", "boomerang", "axe_tornado",
                "shield_chain", "falcon_assault", "kunai_boom", "acid_terror", "warmth", "gospel", "orbit", "radial",
                "huuma_storm", "petal_rain", "kick", "flying_kick", "doram", "summon", "kaihou")
MAX_PETS = 14               # doram.gd::MAX_PETS (per kind)
EMPERIUM_RADIUS = 0.7       # MONSTERS.item_emperium.radius (mob_grid.in_radius adds it to every search radius)
MELEE_GAP = 0.5             # main.gd charge_attack: the hero stops at e.radius + 0.5 from the target; used as the standing distance


def random_hit_share(half, reach):
    """Chance that a spot drawn uniformly in the square [-half, half]^2 around the target lies within `reach` of it (grid mean)."""
    if reach >= half * math.sqrt(2): return 1.0
    n = 60; step = 2 * half / n; inside = 0
    for i in range(n):
        for j in range(n):
            x = -half + (i + .5) * step; y = -half + (j + .5) * step
            inside += x * x + y * y <= reach * reach
    return inside / n ** 2


def _c(g, k):
    try: return g.K[k]
    except KeyError: return g.G[k]


def basic_el(st, t):
    """player.gd::basic_element at time t: Mild Wind's element while it lasts (festival sets st["mild_el"]), else the weapon's."""
    m = st.get("mild")
    if m and st.get("mild_el") and t % m[1] < m[0]: return st["mild_el"]
    return st.get("weapon_el", "neutral")


def cast_hits(g, st, sid, lv, tag, bake=1.0, rng=None, cx=None, t=0.0):
    """One cast of skill `sid` on a lone target: list of (delay, base damage, element, kind).
    Procs (tag "proc:..."): damage x proc_bake (held casts) and, above the level cap, the over_dmg_step correction (skills.gd v()).
    cx: the fight's state for skills that spend something (spheres, stuck kunai, souls, Monk echo); None = full/none assumed.
    Returns None when the game's cast would fail (no spheres, too few kunai, buff still on): the caller tries again."""
    G, K = g.G, g.K
    s = G["SKILLS"][sid]; eff = st["effects"]
    amp = eff.get("amp", 0.0)
    from .stats import skill_cap, over_mult

    cx = cx if cx is not None else {}
    so = st.get("song")

    def v(f):
        x = sv(g, sid, f, lv)
        if f == "damage" and s.get("song") and so:                                                 # player.gd::song_power
            x *= cx.get("song_cast", 1.0) * (1 + eff.get("song_dmg", 0.0))
            if sid.replace("_x", "") in ("dissonance", "scream"): x *= 1 + K["CHORUS_DMG"] * max(0, len(so["songs"]) - 1)
        if f == "damage" and amp > 0 and s.get("magic"): x *= 1 + amp
        if f == "damage" and tag.startswith("proc:"):
            x *= bake
            top = skill_cap(g, sid)
            if "over_dmg_step" in s and lv > top:
                x *= over_mult(g, s, "damage", lv - top, float(s.get("over_step", K["OVERLEVEL_STEP"]))) / over_mult(g, s, "damage", lv - top)
        if f == "damage" and s.get("tank_hp"):                       # skills.gd v(): after amp, before proc_bake in the game; additive
            x += cx.get("hp", st["hp_scale"]) * float(s["tank_hp"]) + (cx["armor"](t) if "armor" in cx else st.get("armor", 0.0)) * float(s.get("tank_def", 0.0))
        if f == "damage" and st.get("rogue_copy") and not tag.startswith("proc:"):      # skills.gd: Player.rogue_copy (0.2.13)
            own = sid[:-2] if sid.endswith("_x") else sid
            if own in st.get("copies", ()) and own not in st["own_ids"]: x *= 1 + K["ROGUE_COPY_DMG"]
        if f == "damage" and st.get("ninja") and "AURA_SKILL_SHARE" in K and not tag.startswith("proc:"):      # skills.gd v() of a Ninja (0.2.13+)
            if s.get("thrown"): x *= 1 + st.get("shadows", 0.0)                                    # Mirror Image EX: the shadows throw it too
            if s.get("ninjutsu") and s.get("element") == "fire": x *= 1 + eff.get("burn_power", 0.0)
        if f == "duration": return x * st["duration_mult"]
        if f == "count" and "count" in s: return x + int(st["mods"].get("count", 0))
        return x
    el = s.get("element", "neutral"); typ = s.get("type")
    am = st.get("area_mult", 1.0); wel = basic_el(st, t); R = EMPERIUM_RADIUS
    arrow = 1.0                                              # skills.gd::arrow_mult without the ammo part (neutral ammo assumed)
    if s.get("archer_arrow"): arrow *= 1 + eff.get("arrow_skill_dmg", 0.0)
    if s.get("thrown"): arrow *= 1 + eff.get("throw_dmg", 0.0)
    # skills.gd::element_of / melee_element (neutral ammo: the weapon's element)
    eo = wel if s.get("uses_arrows") else ("holy" if eff.get("holy_weapon") and el == "neutral" else el)
    me = wel if eo == "neutral" and "element" not in s and not s.get("magic") and not s.get("song") else eo
    # boss_dmg (TI_BOSS) is in caster's hit(): by tag, so procs and Thanatos echoes do not have it
    if s.get("elements"): el = eo = (rng.choice(list(s["elements"])) if rng is not None else "neutral") if not (eff.get("holy_weapon")) else "holy"
    from .uniques import zeny_mult
    zeny = zeny_mult(g, st, sid, lv)
    out = []
    if typ == "bolt" and "rain" in s:
        # skills.gd::_arrow_shower / main.gd::arrow_rain, _bolt_impact: an arrow on the target and the rest in a spiral over the area; the target
        # takes at most max_hits of one rain. lg_rudra: LG_RUDRA_WAVES rains, LG_RUDRA_WAVE s apart, Holy when the arrow has no element.
        n = max(1, int(v("count"))); area = v("area") * am; reach = float(s.get("hit_radius", 1.0)) * math.sqrt(am) + R
        near = 1 + sum(1 for k in range(n - 1) if area * math.sqrt((k + 0.5) / (n - 1)) <= reach)
        near = min(near, int(s.get("max_hits", 0)) or near); span = float(s.get("rain_span", 0.4))
        waves, gap = int(s.get("waves", 1)), float(s["rain"])
        if "lg_rudra" in eff:
            waves, gap = max(int(K["LG_RUDRA_WAVES"]), waves), K["LG_RUDRA_WAVE"]
            if eo == "neutral": eo = "holy"
        for w_ in range(waves):
            for k in range(near):
                out.append((gap * w_ + span * (k + 1) / (near + 1) + float(s.get("bolt_time", 0.22)), v("damage") * arrow, eo, "hit"))
    elif typ == "bolt":
        n = int(v("count")); each = 1.0
        if n > _c(g, "BOLTS_MAX"): each = n / _c(g, "BOLTS_MAX"); n = int(_c(g, "BOLTS_MAX"))
        for i in range(n):
            out.append((i * float(s.get("bolt_gap", 0.12)) + float(s.get("bolt_time", 0.22)), v("damage") * each, el, "hit"))
    elif typ == "aoe_target":
        out.append((0.25, v("damage"), el, "web" if s.get("web_fire") else ("bind" if s.get("mark") else "hit")))
        powder = lambda d0, dmg, what: [out.append((d0 + K["DORAM_POWDER_TICK"] * (k + 1), dmg * K["DORAM_POWDER_DMG"], "earth", what))
                                        for k in range(round(K["DORAM_POWDER_TIME"] / K["DORAM_POWDER_TICK"]))]
        if s.get("catnip") and "lg_catnip_powder" in eff: powder(0.25, v("damage"), "hit")                  # doram.gd::catnip_powder
        if s.get("elements") and eff.get("lg_spear_meteor", 0.0) > 0:                                     # doram.gd::spear_meteor
            mid = next((x for x in ("catnip_meteor_x", "catnip_meteor") if x in st["skills"]), None)
            if mid and t >= cx.get("spear_meteor_at", -99.0):
                cx["spear_meteor_at"] = t + K["DORAM_SPEAR_METEOR_GAP"]
                md = sv(g, mid, "damage", st["skills"][mid]) * eff["lg_spear_meteor"]
                out.append((0.6, md, el, ("tag", mid, True, "hit")))
                if "lg_catnip_powder" in eff: powder(0.6, md, ("tag", mid, True, "hit"))
    elif typ == "projectile":
        av = min(2, sum(x.replace("_x", "") in G["AV_SONGS"] for x in so["songs"])) if s.get("crescendo") and so else 0      # player.gd::vulcan_songs
        n = max(1, int(v("count")) + av)                         # every shot reaches a lone target next to you (fan of 0.12 rad, or aimed)
        sm = shield_mult(g, st, float(s["shield_scale"])) if s.get("shield_scale") else 1.0      # skills.gd::_shot
        d0 = v("damage") * arrow * sm
        if not s.get("hitscan"): d0 *= zeny
        if s.get("hitscan") and s.get("cast_fx") == "flash":                                     # Double Strafe
            # lg_ds: the arrows bounce on the lone target (pierce + LG_DS_BOUNCES, x LG_DS_GROW each, 0.05 s apart); a proc's arrows are
            # folded in one and its bounces do not grow (BOUNCE_DMG). lg_strip_arrow: every landed arrow strips (caster, "strip_arrow").
            ds = "lg_ds" in eff; fold = 1; grow = K["LG_DS_GROW"] if ds else 1.0
            jumps = int(s.get("pierce", 0)) + int(K["LG_DS_BOUNCES"]) if ds else 0
            if ds and tag.startswith("proc:"): fold, n, grow = n, 1, K["BOUNCE_DMG"]
            for i in range(n):
                for j in range(jumps + 1): out.append((i * 0.07 + 0.05 * j, d0 * fold * grow ** j, eo, "strip_arrow" if "lg_strip_arrow" in eff else "hit"))
            return out
        hf = s.get("huuma_form", {}) if st.get("huuma") else {}
        if hf: d0 *= float(hf["dmg"]); eo = wel
        what = ("acid", float(s["acid"]), float(s.get("acid_time", 4.0))) if s.get("acid") else "hit"       # main.gd::_shot_land
        step = 0.07 if s.get("same_target") or not s.get("hitscan") else (0.12 if s.get("pierce_line") else 0.0)
        sp = float(s.get("speed", 20.0)) * min(K["PROJ_SPEED_MAX"], K["PROJ_SPEED_BASE"] + st["mods"].get("proj_speed", 0.0))
        for i in range(n):
            m = (1 + float(s.get("crescendo", 0.0)) * i) * (1 + K.get("AV_SONG_DMG", 0.0) * av)      # Arrow Vulcan
            if s.get("crescendo") and i == n - 1: m *= float(s.get("finale", 1.0))
            out.append((i * step, d0 * m, eo, what))
            if s.get("boomerang"): out.append((i * step + 2 * v("range") / max(1.0, sp), d0, eo, what))   # it hits again on the way back
        if "lg_mirror" in eff and s.get("thrown") and not s.get("hitscan"):                      # every Mirror Image shadow throws it too, one shot
            mi = next((x for x in ("mirror_image_x", "mirror_image") if x in st["skills"]), None)
            if mi:
                for k in range(int(sv(g, mi, "count", st["skills"][mi])) + int(eff.get("mirror_extra", 0))):
                    out.append((0.04 + 0.05 * k, d0 * K["LG_MIRROR_DMG"] * max(1, int(v("count"))), eo, "hit"))
    elif typ == "line":
        # skills.gd::_line -> main.gd::line_shot: every line (count, 0.12 s apart) hits the target; Sharp Shooting x SHARP_FOCUS on the
        # strongest (0.2.13); lg_falken: two side lines x LG_FALKEN_SIDE, which also start at the target.
        n = max(1, int(v("count"))); focus = K.get("sniper.SHARP_FOCUS", 1.0) if sid.startswith("sharp_shooting") else 1.0
        for i in range(n): out.append((i * 0.12, v("damage") * arrow * focus, eo, "hit"))
        if sid.startswith("sharp_shooting") and "lg_falken" in eff:
            for _ in range(2): out.append((0.06, v("damage") * arrow * K["LG_FALKEN_SIDE"], eo, "hit"))
    elif typ == "finger":
        # skills.gd::_finger: spends every sphere; that many shots on the same target (projectile, 0.07 s apart)
        n = cx["spheres"](t, True) if "spheres" in cx else int(st["mods"].get("spheres", 0))
        if n <= 0: return None
        for i in range(n): out.append((i * 0.07, v("damage"), eo, "hit"))
    elif typ == "asura":
        # main.gd::asura_strike: spends every sphere, x (ASURA_BASE + ASURA_PER_SPHERE x spheres); EX x (1 + HP^POW x K); 0.45 s later.
        # lg_asura_echo: the ghost repeats it x echo, ASURA_ECHO_DELAY + 0.45 s after the blast, one echo per ASURA_ECHO_DELAY.
        n = cx["spheres"](t, True) if "spheres" in cx else int(st["mods"].get("spheres", 0))
        dmg = v("damage") * (K["ASURA_BASE"] + K["ASURA_PER_SPHERE"] * n) * K.get("ASURA_V2", 1.0)     # main.gd:14367 (0.3.0)
        if s.get("evolved"): dmg *= 1 + max(0.0, cx.get("hp", st["hp_scale"])) ** K["ASURA_X_HP_POW"] * K["ASURA_X_HP_K"]
        out.append((0.45, dmg, me, "hit"))
        if "ashura" in st.get("rules", {}):           # player.gd::_after_cast (0.3.0): the first Asura in each Ashura window fires again
            per_ = K["ASHURA_CHARGE"] + K["ASHURA_TIME"]; i_ = int(t // per_)      # 0.05 s later, with the spheres already spent
            if t % per_ >= K["ASHURA_CHARGE"] and cx.get("ashura_i") != i_:
                cx["ashura_i"] = i_; d2_ = dmg / (K["ASURA_BASE"] + K["ASURA_PER_SPHERE"] * n) * K["ASURA_BASE"]
                out.append((0.5, d2_, me, "hit"))
        echo = float(eff.get("lg_asura_echo", 0.0))
        if echo > 0 and t + 0.45 >= cx.get("echo_free", -1.0):
            cx["echo_free"] = t + 0.45 + K["ASURA_ECHO_DELAY"]
            out.append((0.45 + K["ASURA_ECHO_DELAY"] + 0.45, dmg * echo, me, "hit"))
    elif typ == "meteor":
        # skills.gd::_meteor_assault: after METEOR_WINDUP bursts the target's bleeding (dots.burst_many), then hits with the weapon's
        # element; EX aftershock x aftershock_dmg, `aftershock` s later, hits first and bursts after.
        w_ = K["METEOR_WINDUP"]
        out.append((w_, v("damage"), wel, "bleed_first"))
        if s.get("aftershock"):
            out.append((w_ + float(s["aftershock"]), v("damage") * float(s.get("aftershock_dmg", 0.7)), wel, "bleed_after"))
    elif typ == "soul_breaker":
        # thief_arts.gd::soul_breaker: `count` souls, all on the lone target, SOUL_GAP apart after SOUL_FLY; each hit on a boss reaps a
        # soul; with souls_max souls the next cast also releases them (souls_max hits x SOUL_RELEASE_DMG, which do not reap).
        n = max(1, int(v("count"))); fly = K["thief_arts.SOUL_FLY"]; gap = K["thief_arts.SOUL_GAP"]
        have = cx.get("souls", 0); full = int(s.get("souls_max", 5))
        for i in range(n): out.append((gap * i + fly, v("damage"), me, "hit"))
        if have >= full:
            have = 0
            for i in range(full): out.append((0.12 + gap * i + fly, v("damage") * K["thief_arts.SOUL_RELEASE_DMG"], me, "hit"))
        cx["souls"] = min(full, have + n)
    elif typ == "full_strip":
        # thief_arts.gd::full_strip: one hit; EX strips bosses for half the duration: they take + strip_taken from every hit (caster rows only)
        out.append((0.0, v("damage"), me, ("strip", v("duration") * K["thief_arts.STRIP_BOSS"], v("strip_taken")) if s.get("strip_boss") else "hit"))
    elif typ == "steal":
        out.append((0.0, v("damage"), el, "hit"))
    elif typ == "charge":
        # skills.gd::_charge / main.gd::charge_attack: damage x (1 + distance / range); the hero already stands next to the target
        dist = R + MELEE_GAP
        out.append((0.12, v("damage") * (1 + min(1.0, dist / max(1.0, v("range")))), wel, "hit"))
    elif typ == "boomerang":
        # main.gd::spear_boomerang: each spear hits on the way out and on the way back (SPEAR_FOCUS fan on a boss). lg_gungnir: it flies to
        # the target (at least 2.5) and Odin's strike falls as it turns back.
        odin = "lg_gungnir" in eff
        out_t = min(0.6, max(0.25, (min(v("range"), max(2.5, R + MELEE_GAP)) if odin else v("range")) / 20.0))
        for i in range(max(1, int(v("count")))):
            out.append((out_t * 0.2, v("damage"), wel, "hit")); out.append((out_t * 1.8, v("damage"), wel, "hit"))
            if odin: out.append((out_t, v("damage") * K["GUNGNIR_MULT"], wel, ("gungnir", tag)))
    elif typ == "axe_tornado":
        # main.gd::axe_tornado at forge heat 0 (the Whitesmith's forge heat is not simulated yet: more hits with it)
        storm = float(s.get("storm", 0.0)); every = float(s.get("storm_every", 0.22)) if storm > 0 else 0.22
        n = max(int(v("hits")), math.ceil(storm / every)) if storm > 0 else int(v("hits"))
        for i in range(n): out.append((every * i, v("damage"), wel, "hit"))
    elif typ == "shield_chain":
        # paladin.gd::shield_chain: `count` (+ lg_chain) hops, all on the lone boss (_chain_next), each +V2_CHAIN_RAMP per earlier hit.
        hops = max(1, int(v("count"))) + int(eff.get("lg_chain", 0.0))
        if s.get("evolved"): hops += cx.pop("chain_store", 0)             # pal_chain_store: one hop per reflected touch, up to CHAIN_STORE
        dmg = v("damage") * shield_mult(g, st, float(s.get("shield_scale", 0.0)))
        for i in range(hops):
            out.append((K["paladin.CHAIN_HOP"] * (1.4 + i), dmg * (1 + K.get("paladin.V2_CHAIN_RAMP", 0.0) * i), "neutral", "hit"))
    elif typ == "falcon_assault":
        # main.gd::falcon_strike: EX x FALCON_ASSAULT_BOSS on a boss; 0.2.13: fewer targets than dives -> repeats on the same x REPEAT
        n = max(1, int(v("count"))) if "sniper.REPEAT" in K else 1
        d0 = v("damage") * (1 + eff.get("falcon_dmg", 0.0)) * (K["FALCON_ASSAULT_BOSS"] if s.get("evolved") else 1.0)
        for i in range(n): out.append((0.3 + 0.45 * i, d0 * (K["sniper.REPEAT"] if i else 1.0), eo, "hit"))
    elif typ == "passive" and s.get("falcon_passive"):
        # a Blitz Beat cast by a card proc (Vagabond Wolf): skills.gd "passive" -> _falcon -> main.gd::falcon_strike, one dive on the lone
        # target (any class, not only the Archer); the hero's own auto blitz is the "swing" path below
        out.append((0.3, v("damage") * (1 + eff.get("falcon_dmg", 0.0)), eo, "hit"))
    elif typ == "kunai_boom":
        # skills.gd kunai_boom / main.gd::kunai_explosion: needs min_kunai stuck; one hit of damage x kunai, and they are spent
        n = cx["kunai"](t) if "kunai" in cx else 0
        if n < int(s.get("min_kunai", 3)): return None
        cx["kunai_spend"]()
        out.append((0.0, v("damage") * (1 + eff.get("kunai_dmg", 0.0)) * n, wel, "hit"))
    elif typ == "acid_terror":
        # skills.gd::acid_hit: `hits` hits hit_gap apart after the flight (melee: 0.16 s); the last one leaves acid (frail) and a puddle
        n = max(1, int(v("hits"))); gap = float(s.get("hit_gap", 0.13))
        for i in range(n):
            out.append((0.16 + gap * i, v("damage"), eo, ("acid", v("acid"), float(s.get("acid_time", 4.0))) if i == n - 1 else "hit"))
        tick = float(s.get("tick", 0.5)); u = 0.05; end = float(s.get("duration", 2.0))
        while u < end:
            out.append((0.16 + gap * (n - 1) + u, v("damage") * float(s.get("puddle_dmg", 0.3)), el, "hit")); u += tick
    elif typ == "warmth":
        # skills.gd "warmth" + player.gd::_tick_one_aura: an aura that hits every `every` s while it lasts (cast again only when it ends)
        if t < cx.get("aura_" + sid.replace("_x", ""), -1.0): return None
        dur = v("duration") * st["duration_mult"]; cx["aura_" + sid.replace("_x", "")] = t + dur      # Player.add_power: x duration_mult again
        u = 0.1
        while u < dur:
            out.append((u, v("damage"), eo, "hit")); u += float(s["every"])
    elif typ == "gospel":
        # player.gd::_tick_gospel: a verse every `every` s, one of 8: heal, might, guard, haste, smite x2, slow, frail ("verse" events; heal
        # and slow do nothing here). The smite's damage is fixed at the cast. Without rng: the expected smite.
        if t < cx.get("gospel", -1.0): return None
        dur = v("duration") * st["duration_mult"]; cx["gospel"] = t + dur; u = 0.3
        while u < dur:
            if rng is None: out.append((u, v("damage") * 0.25, "holy", "hit"))
            else:
                r_ = int(rng.random() * 8)
                if r_ in (4, 5): out.append((u, v("damage"), "holy", "hit"))
                elif r_ in (1, 2, 3, 7): out.append((u, 0.0, "holy", ("verse", ("might", "guard", "haste")[r_ - 1] if r_ < 4 else "frail")))
            u += float(s["every"])
    elif typ == "orbit":
        # skills.gd "orbit" / main.gd::_update_orbits: the orbs circle at range x area_mult, each touches within 0.9 x size (+ target
        # radius); one hit per hit_every at most. The target stands at MELEE_GAP + its radius from the hero.
        of = s.get("huuma_form", {}) if st.get("huuma") else {}
        size = min(am ** K["ORBIT_SIZE_POW"], K["ORBIT_SIZE_MAX"]); r = v("range") * am * float(of.get("range", 1.0))
        if abs(r - (R + MELEE_GAP)) <= 0.9 * size + R:
            n = max(1, math.ceil(int(v("count")) * float(of.get("count", 1.0)))); sp = float(s.get("orbit_speed", 3.0)) * float(of.get("speed", 1.0))
            gap = max(float(s.get("hit_every", 0.6)), 2 * math.pi / sp / n); u = gap / 2
            dur = min(float(s["cooldown"]) + 0.4, v("cooldown") * st["cd_mult"]())     # the next cast renews it
            while u < dur:
                out.append((u, v("damage") * float(of.get("dmg", 1.0)), el, "hit")); u += gap
    elif typ == "radial":
        # skills.gd::_radial: a ring of shots from 0.75 in front of the hero; the ones whose path passes the target hit it
        hf = s.get("huuma_form", {}) if st.get("huuma") else {}
        n = max(1, math.ceil(int(v("count")) * float(hf.get("count", 1.0))))
        for _ in range(ring_hits(n, float(s["size"]) * math.sqrt(am) * float(hf.get("size", 1.0)) + R)):
            out.append((0.1, v("damage") * arrow * float(hf.get("dmg", 1.0)), wel if hf else eo, "hit"))
    elif typ in ("huuma_storm", "petal_rain"):
        # skills.gd::_huuma_storm / _petal_rain: `count` blasts on random spots around the target (square 0.8 / 0.7 x area); expected share that
        # reaches it. Petals also leave a zone of damage x 0.5.
        hf = s.get("huuma_form", {}) if st.get("huuma") and typ == "huuma_storm" else {}
        area = v("area") * (math.sqrt(am) if typ == "huuma_storm" else am)
        share = random_hit_share(area * (0.8 if typ == "huuma_storm" else 0.7), float(s["hit_area"]) * math.sqrt(am) + R)
        n = math.ceil(int(v("count")) * float(hf.get("count", 1.0)))
        gap, d0 = (0.09, K["HUUMA_FALL"]) if typ == "huuma_storm" else (0.05, 0.15)
        for i in range(n):
            if rng is None: out.append((d0 + i * gap, v("damage") * float(hf.get("dmg", 1.0)) * share, wel if hf else eo, "hit"))
            elif rng.random() < share: out.append((d0 + i * gap, v("damage") * float(hf.get("dmg", 1.0)), wel if hf else eo, "hit"))
        if typ == "petal_rain":
            tick = float(s.get("tick", 0.5)); u = 0.05; end = v("duration")
            while u < end:
                out.append((u, v("damage") * 0.5, el, "hit")); u += tick
    elif typ == "kick":
        # skills.gd::_kick (stance kicks come from caster's stance roll): tornado EX twice; counter always crits (not simulated here)
        dmg = v("damage") * (1 + cx.get("stance_over", {}).get(sid, 0.0))
        if cx.get("cosmos_k"):                   # Star of Blessing (0.3): kicks in Union x U_COSMOS_KICK (stance rolls know; others: the odds)
            ck_ = cx.pop("cosmos_now", None)
            dmg *= ck_ if ck_ is not None else 1 + (cx["cosmos_k"] - 1) * cx.get("cosmos_up", 0.0)
        out.append((0.0, dmg, wel, "hit"))
        if s.get("kick") == "tornado" and s.get("twice"): out.append((0.22, dmg, wel, "hit"))
    elif typ == "summon":
        # skills.gd "summon" -> summons.gd::plant (run by caster() through cx["plant"])
        if "plant" in cx:
            cx["plant"](t, sid, tag, v("damage") * (1 + eff.get("homun_power", 0.0)) * (1 + eff.get("summon_dmg", 0.0)) * K["SUMMON_POWER"],
                        max(1, int(v("count"))), v("duration"))
    elif typ == "doram":
        # doram.gd::cast. Pickies and Tarous live for `duration` (cx["spawn"], run by caster()); Arclouse and Carrot Beat hit at once.
        n = max(1, int(v("count")) + int(eff.get("summon_count", 0)))
        dmg = v("damage") * (1 + eff.get("summon_dmg", 0.0))                      # player.gd::summon_power
        kind_ = s.get("doram")
        if kind_ in ("picky", "tarou"):
            if "spawn" in cx:
                for _ in range(n): cx["spawn"](t, sid, tag, kind_, dmg * K["SUMMON_POWER"], v("duration"))      # lg_picky_chain: caster "burst"
        elif kind_ == "arclouse":
            # a fan of n dashes 0.22 rad apart from the hero: a dash hits when it passes within width + radius; EX comes back and hits again
            dmg *= st.get("move_share", 1.0); w_ = float(s.get("width", 0.9)) * math.sqrt(am) + R; dist = R + MELEE_GAP
            sp = float(s.get("speed", 16.0)) * min(2.0, st.get("move_share", 1.0)); reach = v("range") * 1.3
            for i in range(n):
                a = abs(i - (n - 1) * 0.5) * 0.22
                side = dist * math.sin(a) if a < math.pi / 2 else dist
                if side > w_: continue
                out.append((i * 0.06 + dist / sp, dmg, el, "hit"))
                if s.get("back"): out.append((i * 0.06 + (2 * reach - dist) / sp, dmg, el, "hit"))
        elif kind_ == "lunatic":
            share = random_hit_share(v("area") * math.sqrt(am) * 0.7, float(s.get("hit_area", 1.4)) * math.sqrt(am) + R)
            for i in range(n):
                if rng is None: out.append((0.25 + i * 0.1, dmg * share, el, "hit"))
                elif rng.random() < share: out.append((0.25 + i * 0.1, dmg, el, "hit"))
    elif typ == "flying_kick":
        pass          # skills.gd::_flying_kick only dashes at an enemy farther than 2.5: never at a target in melee
    elif typ == "soul_strike":
        n = max(1, int(v("count")))
        for i in range(n): out.append((float(s.get("missile_gap", 0.08)) * i + float(s.get("flight", 0.42)), v("damage"), el, "hit"))
    elif typ == "backstab":
        # skills.gd "backstab" -> main.gd::blink_chain/_blink_step on a lone target: every stab hits it, BLINK_GAP apart;
        # stab i: x(1 + 0.18 i), or BACKSTAB_X_GROWTH^min(i, cap) when the skill escalates; repeats on the same target x BS_REPEAT.
        # EX: stab i also has crit + BACKSTAB_X_CRIT k and crit damage x BACKSTAB_X_CRIT_DMG^k (caster hit). lg_backstab: at least 5 + level stabs (12 EX), repeats x LG_BACKSTAB_REPEAT.
        n = max(1, int(v("count")))
        extra_c = int(st["mods"].get("count", 0))
        if sid.startswith("back_stab"): n = max(1, n - extra_c + min(extra_c, int(K["BS_EXTRA_STABS"])))
        rep = K["BS_REPEAT"]
        if "lg_backstab" in eff and sid.startswith("back_stab"):
            n = max(n, int(K["LG_BACKSTAB_EVOLVED"]) if sid.endswith("_x") else int(K["LG_BACKSTAB_HITS"]) + lv); rep = K["LG_BACKSTAB_REPEAT"]
        if sid == "back_stab_x" and rng is not None:
            luk = float(st["eff"]["luk"]); ch = luk / (luk + K["BS_LUK_K"])
            while rng.random() < ch: n += 1; ch *= K["BS_LUK_FADE"]
        for i in range(n):
            m = pow(K["BACKSTAB_X_GROWTH"], min(i, K["BACKSTAB_X_GROWTH_CAP"])) if s.get("escalate") else 1 + 0.18 * i
            if i > 0: m *= rep
            out.append((i * K["BLINK_GAP"], v("damage") * m, s.get("element", "neutral"),
                        ("stab", min(i, int(K["BACKSTAB_X_GROWTH_CAP"])) if s.get("escalate") else 0) if sid.startswith("back_stab") else "hit"))
        rid = next((x for x in ("raid_x", "raid") if x in st["skills"]), None)
        if sid.startswith("back_stab") and n >= K.get("thief_arts.FINISH_MIN", 99) and rid:         # thief_arts.gd::raid_finisher
            for d_, x_, e2, w2 in cast_hits(g, st, rid, st["skills"][rid], rid, 1.0, rng, cx, t) or ():
                out.append(((n - 1) * K["BLINK_GAP"] + d_, x_ * m, e2, ("tag", rid, bool(G["SKILLS"][rid].get("magic")), w2)))
    elif typ == "jupitel":
        # main.gd::jupitel: one ball per target (count) -> lone target 1 ball, `hits` hits 0.075 s apart after the flight
        for k in range(max(1, int(v("hits")))): out.append((0.15 + 0.075 * k, v("damage"), s.get("element", "wind"), "hit"))
    elif typ == "sightrasher":
        # main.gd::sightrasher: `waves` fire rings 0.28 s apart
        for w_ in range(max(1, int(s.get("waves", 1)))): out.append((0.28 * w_, v("damage"), "fire", "hit"))
    elif typ == "gravity":
        # main.gd::gravitation: a tick every 0.3 s for duration (neutral), then the implode x sk.implode
        dur = v("duration"); ticks = math.ceil(dur / 0.3)
        for k in range(ticks): out.append((0.3 * (k + 1), v("damage"), "neutral", "hit"))
        if s.get("implode"): out.append((dur + 0.3, v("damage") * float(s["implode"]), "neutral", "hit"))
    elif typ == "drill":
        # main.gd::spiral_drill: `hits` hits 0.09 s apart, x boss_mult on bosses, weapon element
        # 0.2.15 player.gd::spiral_power: + SPIRAL_REFINE per weapon refine, x (1 + spiral_dmg). lg_gungnir: Odin's strike on the target.
        if "lg_gungnir" in eff: out.append((0.0, v("damage") * K["GUNGNIR_MULT"], wel, ("gungnir", tag)))
        bm = float(s.get("boss_mult", 1.0)) * (1 + K.get("SPIRAL_REFINE", 0.0) * st.get("weapon_refine", 0)) * (1 + eff.get("spiral_dmg", 0.0))
        for k in range(max(1, int(v("hits")))): out.append((0.09 * k, v("damage") * bm, basic_el(st, t), "hit"))
    elif typ == "ice_trail":
        # main.gd::ice_trail (Frost Diver): the trail reaches the lone target once
        out.append((0.2, v("damage"), s.get("element", "water"), "hit"))
    elif typ == "cart_cannon":
        # main.gd::cart_cannon/_cannon_boom: one blast on the target, weapon element (forge heat not yet)
        out.append((0.3, v("damage"), basic_el(st, t), "hit"))
    elif typ == "issen":
        # skills.gd::_issen (Killing Strike): damage + (HP + shield) x hp_power; HP assumed full between casts.
        # 0.2.13: damage x (1 + HP^ASURA_X_HP_POW x hp_k) instead of + HP x hp_power.
        dmg = v("damage") * (1 + cx.get("hp", st["hp_scale"]) ** K["ASURA_X_HP_POW"] * float(s["hp_k"])) if s.get("hp_k") else v("damage") + st["max_hp"] * v("hp_power")
        out.append((0.0, dmg, s.get("element", "neutral"), "hit"))
    elif typ in ("aoe_self", "melee_arc"):
        # skills.gd::_aoe_self / _melee_arc: one hit on a lone target, melee_element (weapon element when the skill has none).
        # Zeny skills: uniques.zeny_mult. Ignition Break's detonate and Bowling's packed hits: not yet.
        mel = el
        if el == "neutral" and "element" not in s and not s.get("magic") and not s.get("song"): mel = basic_el(st, t)
        if s.get("ignition"): mel = "fire"
        dmg = v("damage") * (zeny if typ == "melee_arc" else 1.0)
        out.append((0.0, dmg, mel, ("poison", v("poison")) if typ == "melee_arc" and "poison" in s else "hit"))
        if typ == "aoe_self" and s.get("grenades") and "lg_grenades" in eff:          # main.gd::destroyer_grenades: one enemy, one grenade
            out.append((K["DESTROYER_FUSE"], dmg * K["DESTROYER_GRENADE_DMG"], "fire", "hit"))
    elif typ == "ground":
        every = float(s.get("tick", 0.5)); u = 0.05; dur = v("duration")
        zk_ = 1.0
        if "zone_dmg" in eff and cx is not None:
            # Pact of the Terrain (0.3, main.gd::ground_zone): x(1 + zone_dmg) x(1 + zone_stack per own zone already there, a merged zone
            # is one; at most PACT_ZONE_STACK_MAX), duration x(1 + zone_time)
            zs_ = cx.setdefault("zones", {})
            under = min(int(K.get("PACT_ZONE_STACK_MAX", 4)), sum(1 for e_ in zs_.values() if e_ > t))
            zk_ = (1 + eff["zone_dmg"]) * (1 + eff.get("zone_stack", 0.0) * under); dur *= 1 + eff.get("zone_time", 0.0)
            zs_[tag] = max(zs_.get(tag, -1.0), t + dur)
        if tag.startswith("proc:fire_wall") and "PROC_ZONE_STACK" in K:
            # main.gd::_update_zones: the zones tick together (zone clock); at most PROC_ZONE_STACK walls of a proc hit an enemy per tick
            out.append((u, v("damage") * zk_, el, "hit")); k = math.floor((t + u + every * 0.5) / every) + 1; seen = cx.setdefault("walls", {})
            while k * every < t + dur:
                if seen.get(k, 0) < K["PROC_ZONE_STACK"]: seen[k] = seen.get(k, 0) + 1; out.append((k * every - t, v("damage") * zk_, el, "hit"))
                k += 1
            return out
        while u < dur:
            out.append((u, v("damage") * zk_, el, "hit")); u += every
    return out


def ring_hits(n, reach):
    """How many of n shots, TAU / n apart and starting 0.75 in front of the hero, pass within `reach` of a target in melee (the first is aimed)."""
    d = EMPERIUM_RADIUS + MELEE_GAP; hits = 0
    for i in range(n):
        a = 2 * math.pi * i / n; c, s_ = math.cos(a), math.sin(a)
        gap = abs(d * s_) if c * d >= 0.75 else math.hypot(0.75 * c - d, 0.75 * s_)
        hits += gap <= reach
    return hits


def _list(g, k):
    """A constant list of the game (empty in versions that do not have it)."""
    return g.G.get(k) or g.K.get(k, None) or []


def shield_mult(g, st, per_refine):
    """player.gd::shield_mult: shield refine, rank and (0.2.15) grade. No shield = 1."""
    sh = st.get("shield")
    if not sh: return 1.0
    K = g.K
    return 1 + per_refine * sh["refine"] + _c(g, "SHIELD_RANK_DMG") * (sh["rank"] - 1) + K.get("paladin.V2_SHIELD_GRADE", 0.0) * sh["grade"]


def caster(g, st, b, T=None, seed=None, target=None):
    """Skills alone on a target that does not die (tests): no basic hits, but the swing clock still rolls procs and Meltdown stays on."""
    g.use("festival")
    T = g.K["FESTIVAL_TIME"] if T is None else T
    tg = Target(g, st, 1e300, 1.0, (target or {}).get("el", "neutral"))
    if st.get("melt", 0) > 0: tg.acid_on(0.0, st["melt"], 1e9)
    cs = Caster(g, st, b, tg, T, seed=seed, own_swings=True)
    while True:
        d, c = tg.next_dot(), cs.next()
        if d is None and c is None: break
        if d is not None and (c is None or d[0] <= c):
            if d[0] > T: break
            tg.run_dot(d)
        else:
            if c > T: break
            cs.step()
    return dict(total=sum(tg.parts.values()), parts=tg.parts, casts=cs.casts, reactions=cs.reactions, dragon=cs.dragon, skipped=sorted(cs.skipped))


class Caster:
    def __init__(self, g, st, b, tg, T, seed=None, pet_phase=0.0, dmul=1.0, own_swings=False):
        self.casts = {}; self.skipped = set(); self.reactions = 0
        _setup(self, g, st, b, tg, T, seed, pet_phase, dmul, own_swings)


def _setup(self, g, st, b, tg, T, seed, pet_phase, dmul, own_swings):
    """Builds the closures of one fight: self.next / step / on_blow / on_spawn / kick_mult."""
    g.use("festival")
    G, K, A = g.G, g.K, g.A
    rng = random.Random(A["SEED"] if seed is None else seed)
    SK = G["SKILLS"]; skills = st["skills"]; eff = st["effects"]; mods = st["mods"]; e_ = st["eff"]
    from .player import job_def
    _, job, _, _ = job_def(g, b)
    jid = job.get("id", "")
    prof = jid == "professor"
    # Dragonology: haste lost to the soft cap turns into skill damage (player.gd:1152)
    haste = K["DEX_HASTE"] * e_["dex"] + mods.get("haste", 0)
    dragon = 1 + K["DRAGON_HASTE_DMG"] * max(0.0, haste - soft_haste(g, haste)) if eff.get("dragon", 0) > 0 else 1.0
    own_bonus = st.get("own_skill_bonus", {})
    st["hp_scale"] = st["max_hp"] + st["shield_hp"]                      # player.gd::scaling_hp (a Kyrie proc can raise it in the fight)
    cx = {"stance_over": {}, "hp": st["hp_scale"]}

    from .stats import proc_level_mult
    pp = st.get("proc_power", 0.0); steel = 1 + st.get("steel", 0.0)

    def proc_by_int(skill):
        own = skill[:-2] if skill.endswith("_x") else skill
        return "int" in G["SKILL_SCALE"].get(own, G["_SCALE_MAGIC"] if SK.get(skill, {}).get("magic") else G["_SCALE_PHYS"])

    def proc_kind(skill, when_hit):
        """player.gd own_proc_mult / proc_kind_mult."""
        k = proc_level_mult(g, st["L"]) * K["PROC_DMG"] * float(G["PROC_SKILL_DMG"].get(skill, 1.0)) * (1 + pp) * steel
        magic = proc_by_int(skill)
        if not when_hit:
            km = (st["basic_mult"] + mods.get("proc_dmg", 0) + (st["proc_int_basic"] if magic else 0)) * k
        else:
            root = K["PROC_HIT_HP_ROOT"]
            if "retaliation" in st["pacts"]: root = float(G["PACTS"]["retaliation"]["retaliate"]["hp_root"])
            km = (1 + K["STR_DMG"] * max(e_["str"], e_["vit"]) + mods.get("proc_dmg", 0) + (st["proc_int_hit"] if magic else 0)) * k \
                * (1 + math.sqrt(max(0.0, cx["hp"])) * root) * (1 + eff.get("hit_proc_power", 0.0))     # Bloody Oath (0.3)
        for sid in (skill + "_x", skill):
            if sid in skills:
                return max(km, st["skill_mult_plain"](sid) * dragon * (1 + pp) * steel)
        return km

    pet_km = max(st["skill_base"] + K["INT_SKILL_DMG"] * e_[x] for x in ("str", "int")) * st["amp"] * dragon

    AUTO, AUTO_MAGIC, AUTO_INT = (set(_list(g, k)) for k in ("AUTOCAST_TAGS", "AUTOCAST_MAGIC_TAGS", "AUTOCAST_INT_TAGS"))
    plm_ = proc_level_mult(g, st["L"])

    def summ_mult():
        # main.gd::_core_summon: summons x (1 + SUMMON_BOSS_DMG + summon_boss) on a boss, x swing_hits^SUMMON_OVERFLOW_POW
        return (1 + K.get("SUMMON_BOSS_DMG", 0.0) + eff.get("summon_boss", 0.0)) * max(1.0, st["flow"]) ** K.get("SUMMON_OVERFLOW_POW", 0.0)

    def proc_plain(skill):                                               # player.gd::proc_kind_mult(false, skill)
        k = plm_ * K["PROC_DMG"] * float(G["PROC_SKILL_DMG"].get(skill, 1.0)) * (1 + pp) * steel
        return (st["basic_mult"] + mods.get("proc_dmg", 0) + (st["proc_int_basic"] if skill and proc_by_int(skill) else 0)) * k

    def kind(sid_or_tag):
        tg_ = sid_or_tag
        if tg_ == "u_owl": return proc_plain("jupitel_thunder")          # main.gd::damage_enemy kind_mult, in its order
        if tg_ == "u_flies": return proc_plain("")
        if tg_ in AUTO:
            out = st["skill_mult_int"] * dragon if tg_ in AUTO_INT else st["proc_mult"] + (K["STR_DMG"] * max(0.0, e_["int"] - e_["str"]) if tg_ in AUTO_MAGIC else 0.0)
            return out * plm_ * (summ_mult() if tg_ in SUMMON_TAGS else 1.0)
        if tg_.startswith("u_"):                                         # tags without a skill: skill_mult (MAGIC_TAGS: INT only)
            return (st["skill_mult_int"] if tg_ in MAGIC_TAGS else st["skill_mult_max"]) * dragon * (K["U_CLONE_DMG"] if tg_ == "u_clones" else 1.0)
        if tg_ == "lg_dance_step": return st["skill_mult_max"] * dragon
        if tg_ == "gungnir": return st["skill_mult_max"] * dragon * st.get("lance_mult", 1.0)
        if sid_or_tag.startswith("pet:") and sid_or_tag.count(":") >= 2:      # Thanatos echo "pet:thanatos:<skill>"
            sid_or_tag = sid_or_tag.rsplit(":", 1)[1]
        elif sid_or_tag.startswith("pet:"):
            return pet_km
        if sid_or_tag.startswith("proc:"):
            body = sid_or_tag[5:]
            return proc_kind(body.split("@")[0], body.endswith("@hit"))
        sid = sid_or_tag
        base = sid[:-2] if sid.endswith("_x") else sid
        if sid == "auto_counter": return st["basic_mult"]
        if sid == "blitz_beat":                                              # player.gd::own_auto_mult (0.2.13: half of the skill damage)
            bl = 1 + K["sniper.BLITZ_SKILL"] * max(0.0, st["amp"] - 1) if "sniper.BLITZ_SKILL" in K else 1.0
            return max(st["skill_mult_for"](sid), st["basic_mult"] * K["PROC_DMG"] * (1 + pp) * bl) * (1 + own_bonus.get(base, 0.0))
        # main.gd::damage_enemy: lance skills x MOUNT_LANCE when mounted and x SPEAR_LANCE with a spear
        lance = st.get("lance_mult", 1.0) if SK.get(sid, {}).get("lance") else 1.0
        summ = summ_mult() if sid in SUMMON_TAGS else 1.0
        return st["skill_mult_for"](sid) * dragon * (1 + own_bonus.get(base, 0.0)) * lance * summ

    weights = st["skill_weights"]

    def multi_chance(sid):
        w = weights(sid)
        pts = sum(float(w.get(k, 0)) * e_[k] for k in ("str", "int") if k in w)
        sage = 0.0; cap = K["INT_DOUBLE_MAX"]
        if eff.get("sage_double", 0) > 0 and jid in ("sage", "professor"):
            sage = eff["sage_double"] * (K["SAGE_DOUBLE_PROF"] if prof else 1.0); cap = math.inf
        return min(cap, K["INT_DOUBLE"] * pts) + eff.get("double_cast", 0) + sage

    def multi_casts(c):
        if c <= 0: return 0
        n = math.floor(c)
        if rng.random() < c - n: n += 1
        return min(n, K.get("MULTI_CAST_MAX_PROF", K["MULTI_CAST_MAX"]) if prof else K["MULTI_CAST_MAX"])

    combo_on = jid in _c(g, "COMBO_JOBS") or "elements" in st["pacts"]
    combo_dmg = eff.get("combo_dmg", 0.0)
    WEB_EL = set(_c(g, "WEB_ELEMENTS")); COMBO_EL = set(_c(g, "COMBO_ELEMENTS"))
    SCOMBO, SEL = G["STATUS_COMBO"], G["STATUS_ELEMENT"]
    coma_p = eff.get("u_coma", 0.0)
    status_plus = eff.get("status_chance", 0.0)
    full = st["vs"] * st["dmg_mult"] * dmul                                       # target-independent part of every hit
    ev = []          # (time, seq, kind, payload)
    seq = [0]

    def push(t, k, p):
        if t <= T:
            seq[0] += 1; heapq.heappush(ev, (t, seq[0], k, p))

    # ---- casting: every damaging active skill on its cooldown
    # skills.gd::cast returns false for combo_only (Chain Crush: Monk combo, festival.py) and stance (Taekwon kicks) outside their tag
    active = [sid for sid in skills if SK.get(sid, {}).get("type") in DAMAGE_TYPES and "damage" in SK[sid]
              and not SK[sid].get("combo_only") and not SK[sid].get("stance")]
    nxt = {sid: 0.0 for sid in active}; cut = {sid: 0.0 for sid in active}; due_at = {sid: -1.0 for sid in active}
    cdf = {sid: sv(g, sid, "cooldown", skills[sid]) * st["cd_mult"](float(weights(sid).get("int", 0))) for sid in active}
    if "lg_asura_haste" in eff and "ASURA_LG_MIN_CD" in K:               # player.gd::cd_for: Asura uses the whole haste, down to 1 s
        for sid in active:
            if not sid.startswith("asura_strike"): continue
            base_ = sv(g, sid, "cooldown", skills[sid])
            full_ = 1 / (1 + max(0.0, haste + K["AGI_SKILL_HASTE"] * e_["agi"] * (1 - float(weights(sid).get("int", 0))))) / (1 + mods.get("grade_haste", 0))
            cdf[sid] = base_ * (max(full_, K["ASURA_LG_MIN_CD"] / base_) if base_ > K["ASURA_LG_MIN_CD"] else 1.0)
    chain = eff.get("chain_cast", 0.0) * (1 - min(1.0, max(0.0, eff.get("spell_focus", 0.0))))
    for sid in active: push(0.0, "cast", (sid, skills[sid], sid, True))
    # ---- Hindsight on basic swings
    hs = eff.get("hindsight", 0.0)
    FEST_PROCS = {"heal", "envenom", "holy_light"}           # festival.py simulates these three
    procs = [q for q in st.get("procs", []) if q["skill"] not in FEST_PROCS]
    procs_hit = [q for q in st.get("procs_hit", []) if q["skill"] not in FEST_PROCS]
    proc_more = 1 + eff.get("proc_chance", 0)
    pw = st["power"]
    blows = st["blows"]
    # ---- Taekwon stance kicks (player.gd::on_basic_hit -> _roll_stance(false) -> main.gd::taekwon_kick) and Kick Fury streak
    kicks = [sid for sid in skills if SK[sid].get("stance") is True and not SK[sid].get("on_hit") and "damage" in SK[sid]]
    taek = (b.get("job") or [""])[0] == "taekwon"
    kick_p = {sid: sv(g, sid, "stance_chance", skills[sid]) + eff.get("stance", 0.0) for sid in kicks}
    cosmos_k = K.get("U_COSMOS_KICK", 0.0) if "u_cosmos" in eff and "union" in skills else 0.0
    if cosmos_k: cx["cosmos_k"] = cosmos_k; cx["cosmos_up"] = st.get("union_up", 0.0)
    for sid in kicks: cx["stance_over"][sid] = max(0.0, kick_p[sid] - 1) if "POISON_SPEED_POW" in K else 0.0      # stance_over: 0.2.15
    kick = {"free": 0.0, "n": 0, "until": -1.0}
    # ---- Monk spheres (player.gd::sphere_hit): one per SPHERE_HITS hits (half with Critical Explosion up), at most every SPHERE_GAIN_CD
    sph_max = int(mods.get("spheres", 0))
    if sph_max > 0:
        hits_s = sum(p for _, p in blows) / st["delay"]
        sph_gap = max(K["SPHERE_GAIN_CD"], K["SPHERE_HITS"] / max(1e-9, hits_s))
        sph = {"n": float(sph_max), "at": 0.0}

        def spheres(now, take=False):
            sph["n"] = min(float(sph_max), sph["n"] + (now - sph["at"]) / sph_gap); sph["at"] = now
            n = int(sph["n"])
            if take: sph["n"] -= n
            return n
        cx["spheres"] = spheres
    # ---- Kagerou kunai (main.gd::kunai_stick): every thrown skill hit sticks one, KUNAI_MAX, KUNAI_TIME after the last
    kun = {"n": 0, "until": -1.0}
    cx["kunai"] = lambda now: kun["n"] if kun["until"] > now else 0
    cx["kunai_spend"] = lambda: kun.update(n=0, until=-1.0)
    spear = {"n": 0, "until": -1.0}
    # ---- Doram animals (doram.gd::_spawn/update): MAX_PETS of each kind, more merge into the last one
    pets_ = []

    def spawn(now, sid, tag_, kind_, dmg, dur):
        s = SK[sid]; lv = skills.get(sid, 1)
        mine = [q for q in pets_ if q["kind"] == kind_ and q["end"] > now]
        if len(mine) >= MAX_PETS:
            old = mine[-1]; old["dmg"] += dmg * min(1.0, (old["end"] - now) / max(0.1, dur)); return
        every = float(s.get("tick", 0.8)) * st["summon_aspd"]
        q = dict(kind=kind_, sid=sid, tag=tag_, dmg=dmg * st["summon_hits"], end=now + dur, every=every, blows=0, dur=dur, gen=0)
        pets_.append(q)
        # cd 0.25, then the shot's flight (picky: from where it stands; both stay within SUMMON_RANGE of the target)
        push(now + (0.25 if kind_ == "picky" else 0.0), "animal", q)
        if float(s.get("burst", 0.0)) > 0: push(now + dur, "burst", q)
    cx["spawn"] = spawn
    # ---- Creator plants (summons.gd::plant/update): MAX_PLANTS; above it the oldest one is renewed
    plants = []

    def plant(now, sid, tag_, dmg, n, dur):
        for i in range(n):
            live = [q for q in plants if q["end"] > now]
            if len(live) >= int(K.get("summons.MAX_PLANTS", 14)):
                old = live[0]; old["end"] = max(old["end"], now + dur); plants.remove(old); plants.append(old); continue
            q = dict(sid=sid, tag=tag_, dmg=dmg * st["summon_hits"], end=now + dur, every=float(SK[sid].get("tick", 1.0)) * st["summon_aspd"])
            plants.append(q); push(now + 0.3 + 0.15 * i, "plant", q)
    cx["plant"] = plant
    sonic = {"cuts": 0, "until": -1.0}
    cross = {"until": -1.0}; fear = {"v": 0.0, "until": -1.0}
    blink = {"until": -1.0}       # player.blinking: a backstab chain is running (skills.gd "backstab": no new chain until it ends)
    fury = st.get("fury")
    # Falcon (player.gd::on_basic_hit auto_blitz -> Skills.cast blitz_beat -> main.gd::falcon_strike)
    bz_id = next((x for x in ("blitz_beat_x", "blitz_beat") if x in skills), None)
    bz_odds = eff.get("auto_blitz", 0.0) + K["AUTO_BLITZ_LUK"] * e_["luk"] if bz_id and eff.get("auto_blitz", 0.0) > 0 else 0.0
    bz = {"at": 0.0, "saved": 0}
    keep_p = eff.get("plag_proc", 0.0) if st.get("copies") else 0.0
    keep_at = [0.0]
    on_hit_kicks = [x for x in skills if SK[x].get("stance") is True and SK[x].get("on_hit") and "damage" in SK[x]]
    counter = eff.get("auto_counter", 0.0); counter_at = [0.0]
    if own_swings and (any(k.startswith("u_") for k in eff) or hs > 0 or procs or kicks or bz_odds > 0 or keep_p > 0): push(st["delay"], "swing", None)
    touch_gen = [0]
    refl = st["reflect"]
    touches = bool(procs_hit or on_hit_kicks or counter > 0 or "u_tiger" in eff or refl > 0)
    if touches: push(0.0, "touch", 0)
    SUMMON_TAGS = set(K.get("SUMMON_TAGS", None) or G.get("SUMMON_TAGS", []))
    p_next, p_saved, hit_cd = {}, {}, {}
    skipped = self.skipped; casts = self.casts
    # ---- pet
    pet = st.get("pet_skill")

    def pet_parts(sk):
        out = [sk]
        if sk.get("extra"): out += pet_parts(sk["extra"])
        return out
    if pet: push(pet_phase, "pet", None)

    mark = {"el": "", "until": -1.0}; hs_ready = 0.0
    win = {"at": -1.0, "n": 0}

    spawn_hooks = []

    def on_spawn(now):
        """A new Emperium: nothing that sat on the old one is left, and it touches you as it appears (enemy.gd::_touch_heroes)."""
        hunt["n"] = 0
        mark.update(el="", until=-1.0); kun.update(n=0, until=-1.0); sonic.update(cuts=0, until=-1.0)
        cross["until"] = -1.0; fear.update(v=0.0, until=-1.0)
        for f_ in spawn_hooks: f_(now)
        if touches: touch_gen[0] += 1; push(now, "touch", touch_gen[0])

    def kick_mult(t):                                                    # player.gd::kick_mult (boss: KICK_FURY_BOSS), basic and skill hits
        return 1 + eff.get("kick_fury", 0.0) * kick["n"] * K["KICK_FURY_BOSS"] if taek and kick["until"] > t else 1.0

    BASIC_TAGS = {"auto_counter", "u_scythe", "u_quake"}
    BASIC_ROWS = BASIC_TAGS | {"basic", "triple_attack", "chain_combo", "combo_finish", "mirror_image_x", "two_hand_mastery"}
    strip_ds = "lg_strip_arrow" in eff and jid == "stalker"
    fs_id = next((x for x in ("full_strip_x", "full_strip") if x in skills), None)
    loot_cap = int(SK[fs_id or "full_strip"].get("loot_max", 10)) + (int(K["thief_arts.LG_STRIP_LOOT"]) if "lg_strip_arrow" in eff else 0) \
        if "thief_arts.LOOT_DMG" in K and "full_strip" in SK else 0
    if jid == "stalker" and loot_cap: tg.loot_per = K["thief_arts.LOOT_DMG"]
    tg.fear_dot = jid == "stalker"                                       # thief_arts.gd::hit_mult: Intimidate also on the Stalker's DoTs

    def loot(t, n):
        if tg.loot_per: tg.loot_add(t, n, loot_cap, K["thief_arts.LOOT_TIME"])

    hunt = {"n": 0}                                                      # player.gd::hunt_mult (Throw Shuriken EX): consecutive hits on the same enemy

    sct = {"at": -1.0}
    faith = {"n": 0, "at": -1.0} if "faith" in st.get("rules", {}) else None
    FAITH_TAGS = {x[:-2] if x.endswith("_x") else x for x in (G.get("FAITH_TAGS") or {})}

    def sanct(t, base):
        """main.gd::damage_enemy -> _sanct_cross (0.3.0, High Priest Sanctified): one basic/skill hit every SANCT_EVERY s leaves a
        cross that bursts SANCT_DELAY s later with SANCT_SHARE of that hit's base (damage_enemy again, tag hp_sanct)."""
        if not st.get("sanctified") or t < sct["at"]: return
        sct["at"] = t + K["SANCT_EVERY"]
        push(t + K["SANCT_DELAY"], "call", lambda x: hit(x, base * K["SANCT_SHARE"], "neutral", "hp_sanct", False))

    def hit(t, base, el, tag, magic, sk_status=None, dot_tag=None, echo=False, row=None, crit_k=0, src=None):
        """main.gd::damage_enemy for a skill / proc / pet hit (source "skill"; Auto Counter is a basic hit)."""
        if not tg.alive: return
        b0 = base * st.get("job_mult", 1.0)                              # job_engines.gd::mult
        source = src or ("basic" if tag in BASIC_TAGS else "skill")
        if source == "skill": b0 *= float(SK.get(tag, {}).get("boss_dmg", 1.0))      # TI_BOSS
        if tag != "lg_dance_step": whip(t, base)
        if not tg.alive: return
        if tag == "throw_shuriken_x" and "HUNT_STEP" in K:
            hunt["n"] = min(K["HUNT_MAX"], hunt["n"] + 1); b0 *= 1 + K["HUNT_STEP"] * (hunt["n"] - 1)
        b0 *= umult(t, tag)                                            # Uniques.damage_mult, tiger_mult, Legends.damage_mult
        if strip_ds and tag.replace("proc:", "", 1).startswith("double_strafe") and tg.loot_until > t:   # job_engines.gd: Roguemaster's Bow
            b0 *= 1 + K["thief_arts.LG_STRIP_DS"] * tg.loot_n
        if jid == "paladin":                                             # paladin.gd::mult (armor part; provoke: average in job_mult)
            bs = tag[:-2] if tag.endswith("_x") else tag
            if bs in K["paladin.SKILLS"] or bs in (K.get("paladin.V2_SKILLS", []) or []):
                b0 *= 1 + K["paladin.ARMOR_PCT"] * max(0.0, armor(t))
            if bs == "martyrs_reckoning": b0 *= K.get("paladin.V2_MARTYR_DMG", 1.0)
        sk0 = SK.get(tag, {})
        if "AURA_SKILL_SHARE" in K and eff.get("aura_blade", 0.0) > 0 and sk0 and not sk0.get("lance") and sk0.get("type") not in ("passive", "buff"):
            b0 *= 1 + eff["aura_blade"] * K["AURA_SKILL_SHARE"]          # lord_knight.gd::aura_skill_mult (0.2.15)
        if eff.get("spear_stack", 0.0) > 0 and spear["until"] > t:       # lord_knight.gd::spear_mult (Spear Mastery charges)
            if sk0: b0 *= 1 + eff.get("spear_conc", 0.0) * spear["n"]
            if SK.get(tag.replace("proc:", "").split("@")[0], {}).get("lance"): b0 *= 1 + eff["spear_stack"] * spear["n"]
        if jid == "paladin" and cross["until"] > t:
            bs = tag[:-2] if tag.endswith("_x") else tag
            mk = max(eff.get("lg_cross_mark", 0.0), K.get("paladin.V2_HC_MARK", 0.0) if "holy_cross_x" in skills else 0.0)
            if bs in ("grand_cross", "shield_chain", "shield_boomerang"): b0 *= 1 + mk
        b0 *= kick_mult(t)
        vuln = 1 + fear["v"] if source == "skill" and fear["until"] > t else 1.0    # main.gd fear_vuln (Intimidate); in `again`, so not in the DoT base (a Stalker's DoTs get it on the tick: Target.hit)
        em, weak, _ = tg.element(t, el)
        if em <= 0: return
        if source == "skill" and combo_on and tag != "wiz_combo" and el in COMBO_EL and magic:
            # 0.2.13: react = base / again (target bonuses once); before it the reaction started from the full base
            once = "SKILL_DMG_FULL" in K and K["COMBO_MULT"] > 2
            wiz(t, el, b0 * weak * (1.0 if once else st["vs"] * tg.situ(t) * vuln))
        crit = st["critf_at"](K["BACKSTAB_X_CRIT"] * crit_k, K["BACKSTAB_X_CRIT_DMG"] ** crit_k) if crit_k else st["critf"]
        if tag == "auto_counter": crit = st["crit_dmg"]                   # main.gd::auto_counter: always a crit
        if fury and t % fury["per"] < fury["dur"]:
            crit *= fury["ratio"] * (1.0 if tag.startswith("proc:") else fury["ki"])
        km = kind(tag)
        tg.hit(t, b0 * vuln * full * crit * km, el, row or tag, source)
        if not tg.alive: uq.killed(tag)
        if tag != "hp_sanct": sanct(t, base)
        if faith is not None and (tag[:-2] if tag.endswith("_x") else tag) in FAITH_TAGS and t >= faith["at"]:
            # main.gd::damage_enemy -> player.gd::faith_hit / _glory (0.3.0 Paladin): one Faith per FAITH_GAP s; at FAITH_HITS a holy
            # burst of max HP x GLORY_HP + defense x GLORY_DEF (the Emperium's touches also give Faith: not counted)
            faith["at"] = t + K["FAITH_GAP"]; faith["n"] += 1
            if faith["n"] >= K["FAITH_HITS"]:
                faith["n"] = 0
                hit(t, st["hp_scale"] * K["GLORY_HP"] + armor(t) * K["GLORY_DEF"], "holy", "pal_glory", False)
        if "lg_quake" in eff and not echo and source == "skill" and not tag.startswith("proc:"):      # main.gd::_encyclo_echo
            q_ = tag.rsplit(":", 1)[-1]
            if (q_[:-2] if q_.endswith("_x") else q_) in ("earth_spike", "heavens_drive"):
                push(t + K["ENCYCLO_ECHO_DELAY"], "call", lambda x: hit(x, base * K["ENCYCLO_ECHO"], el, tag, magic, echo=True))
        if tag == "holy_cross_x" or (tag.startswith("shield_chain") and eff.get("lg_cross_mark")): cross["until"] = t + K["paladin.CROSS_TIME"]
        if not tg.alive: return
        if tag.startswith("back_stab") and eff.get("intimidate", 0.0) > 0:
            fear.update(v=max(fear["v"] if fear["until"] > t else 0.0, eff["intimidate"]), until=t + K["INTIMIDATE_TIME"])
            tg.fear = max(tg.fear if tg.fear_until > t else 0.0, eff["intimidate"]); tg.fear_until = t + K["INTIMIDATE_TIME"]
        if tag in ("sonic_blow", "sonic_blow_x") and eff.get("u_sonic"):  # uniques.gd::_sonic_cut/_sonic_swing
            sonic["cuts"] = (sonic["cuts"] if sonic["until"] > t else 0) + K["U_SB_PER_CAST"]; sonic["until"] = t + K["U_SB_MARK_TIME"]
            if sonic["cuts"] >= K["U_SB_CUTS"]: sonic["cuts"] = 0; push(t + 0.2, "sonic", None)
        if jid in _c(g, "KUNAI_JOBS") and SK.get(tag, {}).get("thrown"):
            kun["n"] = min(K["KUNAI_MAX"], (kun["n"] if kun["until"] > t else 0) + 1); kun["until"] = t + K["KUNAI_TIME"]
        # dots.gd::on_hit for skill hits (base / again: the target bonuses are applied again on each tick)
        if source == "basic":                                            # Scythe, Axe, Auto Counter: the basic attack's DoT chances and Meltdown
            if st.get("melt", 0) > 0: tg.acid_on(t, st["melt"], K["MELT_TIME"])
            if st["burn_hit"] > 0 and rng.random() < st["burn_hit"]:
                add, dur = tg.burn_add(b0 * weak); tg.burn_on(t, add, dur, "burn", st["basic_mult"], rng.random)
            if st["bleed_hit"] > 0 and rng.random() < st["bleed_hit"]:
                tg.bleed_on(t, b0 * weak, 1, st["basic_mult"])
                if tg.bleed_full(): tg.burst(t)
            return
        tag0, tag = tag, dot_tag or tag
        sk_ = SK.get(tag.replace("proc:", "").split("@")[0].rsplit(":", 1)[-1], {}) if tag.count(":") != 1 or not tag.startswith("pet:") else {}
        b_dot = b0 * weak
        bc = max(float(sk_.get("burn_chance", 0.0)), eff.get("skill_burn", 0.0))
        if bc > 0 and rng.random() < bc: burn_on(t, b_dot, tag, float(sk_.get("burn_long", 1.0)))
        lc = float(sk_.get("bleed_chance", 0.0))
        if sk_.get("lance"): lc = min(1.0, lc + eff.get("spear_bleed", 0.0))
        if lc > 0 and rng.random() < lc: bleed_on(t, b_dot, tag, int(sk_.get("bleed_stacks", 1)))
        tag = tag0
        # after the hit: Coma roll (uniques.gd:2876, magic skill hits only, not procs / hindsight / reactions)
        if coma_p > 0 and magic and tag in SK and SK[tag].get("magic") and t >= tg.coma_ready and rng.random() < coma_p:
            tg.coma_until = t + K["U_COMA_BOSS_TIME"]; tg.coma_ready = tg.coma_until + K["U_COMA_BOSS_CD"]
        if sk_status:
            st_kind, chance, st_time = sk_status
            if chance > 0: chance += status_plus
            if rng.random() < chance:
                d = st_time * st["duration_mult"]
                tg.bmark = st_kind; tg.bmark_until = t + min(d, K["STATUS_MAX_TIME"]) * 0.5

    tetra = {"kinds": {}, "ready": -9.0}

    def wiz(t, el, b0):
        if not mark["el"] or mark["until"] <= t or mark["el"] == el:
            mark["el"] = el; mark["until"] = t + K["COMBO_MARK_TIME"]; return
        pair = {mark["el"], el}
        if t - win["at"] > 0.1 or t < win["at"]: win["at"] = t; win["n"] = 0
        if win["n"] >= K["COMBO_CAP"]: return
        win["n"] += 1
        mark["el"] = ""; mark["until"] = -1.0
        kindr = "vapor" if pair == {"water", "fire"} else ("conduct" if "water" in pair else "blaze")
        if "earth" in pair: kindr = "lava" if "fire" in pair else ("mud" if "water" in pair else "sand")
        share = {"vapor": 1.0, "conduct": 0.8, "blaze": 0.6, "lava": K["COMBO_LAVA"], "mud": K["COMBO_SIDE"], "sand": K["COMBO_SIDE"]}[kindr]
        dmg = b0 * K["COMBO_MULT"] * (1 + combo_dmg) * share * st.get("rules", {}).get("limitless", 1.0)     # player.gd::combo_full_mult (0.3.0)
        push(t + 0.05, "react", (dmg, kindr))
        self.reactions += 1
        if "lg_tetra" in eff and "TETRA_KINDS" in K and t >= tetra["ready"]:     # legends.gd::tetra_note: 3 kinds in TETRA_WINDOW s
            note = b0 * K["COMBO_MULT"] * (1 + combo_dmg) * st.get("rules", {}).get("limitless", 1.0)      # main.gd passes dmg without the share
            tetra["kinds"] = {k_: v_ for k_, v_ in tetra["kinds"].items() if t - v_[0] <= K["TETRA_WINDOW"]}
            tetra["kinds"][kindr] = (t, note)
            if len(tetra["kinds"]) >= K["TETRA_KINDS"]:
                top = max(v_[1] for v_ in tetra["kinds"].values()); tetra["kinds"] = {}; tetra["ready"] = t + K["TETRA_CD"]
                for i_ in range(4): push(t + 0.25 + K["TETRA_STEP"] * i_, "hit", (top * K["TETRA_HIT"], "neutral", "lg_tetra", False, None, "hit"))

    # ---- DoTs from skills, procs and pets: into the target's pools, with the skill's own multiplier and row
    MAGIC_TAGS = set(_c(g, "MAGIC_TAGS"))

    def int_share(tag):
        if tag in MAGIC_TAGS: return 1.0
        sid = tag.replace("proc:", "").split("@")[0]
        if sid not in SK: return 0.0
        return float(weights(sid).get("int", 0.0))

    ninja = (b.get("job") or [""])[0] == "ninja" and "AURA_SKILL_SHARE" in K             # dots.gd::ninja_fire (0.2.15)

    def burn_on(t, base, tag, long=1.0):
        s_ = SK.get(tag, {})
        own = ninja and s_.get("ninjutsu") and s_.get("element") == "fire"               # burn_power does not feed Ninja fire
        add, dur = tg.burn_add(base, int_share(tag), long, 1.0 if own else None)
        tg.burn_on(t, add, dur, "burn:" + tag, kind(tag), rng.random)

    def poison_on(t, dps, dur, tag):              # main.gd::apply_poison
        tg.poison_on(t, dps, kind(tag), dur, 1)

    def bleed_on(t, base, tag, stacks=1):
        tg.bleed_on(t, base, stacks, kind(tag), "bleed:" + tag)
        if tg.bleed_full(): tg.burst(t)

    from .uniques import Uniques

    def item_cast(t, sid, lv, tag):
        """Skills.cast of an item (Kraken, Clone Blade): no double cast, no cooldown."""
        s = SK[sid]; stt = (s["status"], float(sv(g, sid, "status_chance", lv)), float(s.get("status_time", 2.0))) if s.get("status") else None
        for d, dmg, el, what in cast_hits(g, st, sid, lv, tag, rng=rng, cx=cx, t=t) or ():
            push(t + d, "hit", (dmg, el, tag, False, stt, what))
        casts[tag] = casts.get(tag, 0) + 1
    aux = []                                                             # the hero's skills without damage that are cast again and again
    for sid in skills:
        ty = SK[sid].get("type")
        if ty in ("buff", "signum") and not SK[sid].get("song"): aux.append((sid, max(0.15, sv(g, sid, "cooldown", skills[sid]) * st["cd_mult"](float(weights(sid).get("int", 0))))))
        elif ty == "buff": pass                                          # songs play by themselves (no cast)
        elif ty == "taunt" and st.get("provoke"): aux.append((sid, st["provoke"]["cd"]))
        elif ty in ("fury", "union", "steel_body", "sacrifice"): aux.append((sid, max(0.15, st["cycle"](sid)[1])))
    uq = self.uq = Uniques(g, st, b, tg, T, rng, lambda t, fn: push(t, "call", fn), lambda t, base, el, tag, magic: hit(t, base, el, tag, magic),
                           burn_on, item_cast, aux, own_swings)
    if uq.on: tg.after = lambda now, el, row, source, a: uq.after(now, el, row, source, a)

    def on_fury(t):                                                      # Ifrit's fury shortens the cooldowns already running
        for o in active:
            if due_at[o] > t: nxt[o] = due_at[o] = t + uq.cool(t, due_at[o] - t); push(due_at[o], "due", o)
    uq.on_fury = on_fury
    # Holy Wrath (High Priest rule, 0.3): player.gd::heal adds the cast amount (heal_amount x vit_heal, even at full HP) to a pool that
    # bursts every LIGHT_EVERY s as holy damage_enemy (row hp_light)
    wrath = {"pool": 0.0, "on": "holy_wrath" in st.get("rules", {})}

    def healed(t, lv):
        if not wrath["on"]: return
        a_ = sv(g, "heal", "amount", lv)
        cast_ = (a_ + st["max_hp"] * a_ * K["HEAL_HP_PCT"]) * (1 + eff.get("heal_power", 0.0)) * st["support"] * (1 + K["VIT_HEAL"] * e_["vit"])
        if wrath["pool"] <= 0: push(t + K["LIGHT_EVERY"], "call", wrath_burst)
        wrath["pool"] += cast_ * K["LIGHT_SHARE"]

    def wrath_burst(t):
        d_, wrath["pool"] = wrath["pool"], 0.0
        if d_ > 0 and tg.alive: hit(t, d_, "holy", "hp_light", False)
    self.healed = healed
    heal_own = skills.get("heal", 0)
    if heal_own and (st["lg_heal"] or "u_bishop" in eff):
        # skills.gd "heal": the hero's own Heal is cast on its cooldown when it smites (Quadrille) or blesses (Bible), full HP or not
        hper = max(0.15, sv(g, "heal", "cooldown", heal_own) * st["cd_mult"](float(weights("heal").get("int", 0))))

        def own_heal(t):
            if not tg.alive: push(t + 0.15, "call", own_heal); return
            if st["lg_heal"]:
                hit(t, sv(g, "heal", "amount", heal_own) * (1 + eff.get("heal_power", 0.0) * K.get("HEAL_POWER_DMG_SHARE", 1.0)) * st["support_dmg"] * K["LG_HEAL_DMG"],
                    "holy", "heal", False, row="heal_own")
            uq.heal_cast(t, heal_own); uq.cast(t, "heal"); healed(t, heal_own); push(t + uq.cool(t, hper), "call", own_heal)
        push(0.0, "call", own_heal)
    if "constellation" in st.get("rules", {}):
        # player.gd add_star / _fire_constellation / _orbital_strike (0.3.0 Star Gladiator rule, Miracle 0.3.3): a star per kill and
        # one every STAR_BOSS_EVERY s while hitting a boss; at STAR_MAX, Stellar Judgment: ORBITAL_SHARE of the damage dealt since the
        # first star (x (1 + miracle_dmg); the probe makes it land at that amount), ORBITAL_DELAY s later; no stars for ORBITAL_CD s.
        stars = {"n": 0, "from": 0.0, "ready": -9.0}

        def star(t, again=True):
            if t < stars["ready"] or stars["n"] >= K["STAR_MAX"]: return
            if stars["n"] == 0: stars["from"] = tg.total()
            stars["n"] += 1
            if stars["n"] >= K["STAR_MAX"]:
                amt = max(0.0, tg.total() - stars["from"]) * K["ORBITAL_SHARE"] * (1 + eff.get("miracle_dmg", 0.0))
                stars.update(n=0, ready=t + K["ORBITAL_CD"])
                push(t + K["ORBITAL_DELAY"], "call", lambda x: tg.flat(x, amt, "sg_orbital"))
            elif again and rng.random() < eff.get("miracle_star", 0.0): star(t, False)

        def boss_star(t):
            if tg.alive: star(t)
            push(t + K["STAR_BOSS_EVERY"], "call", boss_star)
        push(0.0, "call", boss_star)
        spawn_hooks.append(star)
    # Heal procs also bless (u_bishop); festival.py only casts them for their damage (lg_heal)
    from .procs import expected_casts
    bless_p = expected_casts(g, st, "heal") if "u_bishop" in eff else 0.0
    heal_lv = self.heal_lv = max([1, heal_own] + [int(q.get("level", 1)) for q in st.get("procs", []) if q["skill"] == "heal"])

    def ublow(t):
        uq.blow(t)
        if bless_p > 0 and tg.alive and rng.random() < bless_p: uq.heal_cast(t, heal_lv); healed(t, heal_lv) if not st["lg_heal"] else None
    pv = st.get("provoke")

    # ---- songs and dances: encore.gd (beat, Bis, notes, Tarot, whip) and job_engines.gd for a performer
    so = st.get("song"); bis = {"until": -1.0, "whip": 0}
    if so:
        sun_ = 1 + (K["TAROT_SUN_DMG"] if "TAROT_SUN_DMG" in K else float(SK.get("tarot_card", {}).get("dmg", 0.0))) / max(1e-9, 1 + mods.get("dmg", 0) + st["pet_power"].get("dmg", 0))

        def song_cast(t, sid, k=1.0):                                    # Skills.cast of the Bis: no double cast, no cooldown
            s = SK[sid]; stt = (s["status"], float(sv(g, sid, "status_chance", skills[sid])) * k, float(s.get("status_time", 2.0))) if s.get("status") else None
            cx["song_cast"] = k
            for d, dmg, el, what in cast_hits(g, st, sid, skills[sid], sid, rng=rng, cx=cx, t=t) or ():
                push(t + d, "hit", (dmg, el, sid, bool(s.get("magic")), stt, what))
            cx["song_cast"] = 1.0; casts[sid + " (Bis)"] = casts.get(sid + " (Bis)", 0) + 1

        def cut_all(t, sec):                                             # player.gd::cut_cooldowns(sec, capped)
            for o in active:
                if due_at[o] <= t: continue
                c_ = min(sec, max(0.0, cdf[o] * K["CHAIN_CUT_MAX"] - cut[o]))
                if c_ > 0: nxt[o] -= c_; cut[o] += c_; due_at[o] = max(t, nxt[o]); push(due_at[o], "due", o)

        def tarot(t, wheel=True):
            cards = [(k, float(c["w"])) for k, c in G["TAROT_CARDS"].items() if wheel or k != "wheel"]
            r = rng.random() * sum(w_ for _, w_ in cards); card = "tower"
            for k, w_ in cards:
                r -= w_
                if r <= 0: card = k; break
            casts["tarot " + card] = casts.get("tarot " + card, 0) + 1
            d0 = sv(g, "dissonance_x", "damage", skills["dissonance_x"]) * (1 + eff.get("song_dmg", 0.0)) * (1 + K["CHORUS_DMG"] * max(0, len(so["songs"]) - 1))
            te = "holy" if eff.get("holy_weapon") else "neutral"
            if card == "hanged_man":
                if tg.alive: tg.bmark = "freeze"; tg.bmark_until = t + min(K["TAROT_FREEZE"], K["STATUS_MAX_TIME"]) * 0.5
            elif card == "tower": hit(t, d0 * K["TAROT_TOWER_DMG"], te, "dissonance_x", False)
            elif card == "temperance": hit(t, d0 * 0.5, te, "dissonance_x", False)
            elif card == "devil":
                if tg.alive: tg.acid_on(t, K["TAROT_DEVIL_FRAIL"], K["TAROT_DEVIL_TIME"])
                hit(t, d0 * K["TAROT_DEVIL_DMG"], "shadow", "dissonance_x", False)
            elif card == "sun": tg.sun = sun_; tg.sun_until = t + K["TAROT_SUN_TIME"] * st["duration_mult"]
            else:
                for _ in range(2): tarot(t, False)

        def beat(t, n=1):
            on = n % so["every"] == 0
            if on: bis["until"] = t + K["BIS_TIME"]
            for x in so["songs"]:
                if x.startswith("service_for_you"): cut_all(t, sv(g, x, "relief", skills[x]) * st["support"] * (so["mult"] if on else 1.0))
            if on and tg.alive:
                if "dissonance_x" in so["songs"]: tarot(t)
                for x in so["songs"]:
                    if SK[x].get("type") == "aoe_self": song_cast(t, x, so["mult"])
                for base_ in ("musical_strike", "arrow_vulcan"):
                    x = next((i for i in (base_ + "_x", base_) if i in skills), None)
                    if x: song_cast(t, x)
            if on:
                if "lg_lyre" in eff: cut_all(t, K["LG_LYRE_CUT"])
                if "lg_whip" in eff: bis["whip"] = 1 + (len(so["songs"]) if so["dance"] else 0)
            push(t + K["BEAT_TIME"], "call", lambda x: beat(x, n + 1))
        push(0.0, "call", beat)

    def whip(t, base):                                                   # main.gd::damage_enemy -> Encore.whip_step (Dancer's Whip), before the hit itself
        if bis["whip"] <= 0 or t >= bis["until"] or base <= 0 or not tg.alive: return
        bis["whip"] -= 1; hit(t, base, "neutral", "lg_dance_step", False)
    self.whip = whip

    def performer(t, tag, source):                                       # job_engines.gd::mult of Bard / Clown (BARD_POWER is in job_mult), encore.gd::note_mult
        m = K["job_engines.BARD_BIS"] if t < bis["until"] else 1.0
        bs = tag[:-2] if tag.endswith("_x") else tag
        if bs == "arrow_vulcan": m *= 1 + K["job_engines.BARD_VULCAN"] * len(so["songs"])
        if source == "skill":
            live = tg.notes if t < tg.note_until else 0
            if bs == "musical_strike":
                if t >= tg.note_next: tg.notes = min(K["encore.NOTE_MAX"], live + 1); tg.note_until = t + K["encore.NOTE_TIME"]; tg.note_next = t + K["encore.NOTE_GAP"]
                m *= 1 + K["encore.SONG_STRIKE"] * len(so["songs"])
            elif bs in K["encore.NOTE_SKILLS"]: m *= 1 + K["encore.NOTE_DMG"] * live
        return m
    perf = bool(so and so["perf"] and "job_engines.BARD_BIS" in K)

    def umult(t, tag):
        m = uq.mult(t, tag)
        if perf: m *= performer(t, tag, "basic" if tag in BASIC_ROWS else "skill")
        return m * (1 + pv["paladin"]) if pv and pv["paladin"] and tg.taunt_until > t else m      # paladin.gd::mult: provoked by you
    # ---- armor with the powers on: Provoke's and Gospel's guard verse; Gospel's might, haste and frail verses
    pv_on = {"until": -1.0}; gos = st.get("gospel"); guard = {"until": -1.0}; hst = {"until": -1.0}

    def armor(t):
        return st["armor"] + (st["provoke_armor"] if pv_on["until"] > t else 0.0) + (gos["armor"] if gos and guard["until"] > t else 0.0)
    cx["armor"] = armor
    self.armor = armor; self.haste_until = lambda: hst["until"]; self.hp_scale = lambda: cx["hp"]
    self.gospel_hit = lambda t: gos["hit_proc"] if gos and cx.get("gospel", -1.0) > t else 0.0

    def verse(t, what):
        if what == "might": tg.might = gos["might"]; tg.might_until = max(tg.might_until, t + gos["time"])
        elif what == "guard": guard["until"] = max(guard["until"], t + gos["time"])
        elif what == "haste": hst["until"] = max(hst["until"], t + gos["time"])
        elif tg.alive: tg.gos_until = max(tg.gos_until, t + 4.0)
    charges = {"n": 0, "at": -99.0}

    def charge(t):                                                       # paladin.gd::charge: CHARGES reflected touches = Judgment
        if jid != "paladin" or "paladin.CHARGES" not in K or t < charges["at"] + K["paladin.CHARGE_GAP"]: return
        charges["at"] = t
        if "shield_chain_x" in skills: cx["chain_store"] = min(int(K["paladin.CHAIN_STORE"]), cx.get("chain_store", 0) + 1)
        charges["n"] += 1
        if charges["n"] >= K["paladin.CHARGES"]:
            charges["n"] = 0; hit(t, st["basic_atk"] * K["paladin.JUDGE_MULT"], "holy", "grand_cross", False)
    if pv:

        def taunt(t):                                                    # skills.gd::taunt
            if tg.alive: tg.taunt_until = max(tg.taunt_until, t + pv["time"]); tg.taunt_vuln = pv["vuln"]

        def provoke(t):
            if not tg.alive: push(t + 0.15, "call", provoke); return
            taunt(t)
            if pv_on["until"] <= t and pv["pulse"] > 0: push(t + pv["pulse"], "call", pulse)
            pv_on["until"] = max(pv_on["until"], t + pv["power"]); push(t + pv["cd"], "call", provoke)

        def pulse(t):                                                    # player.gd::_tick_provoke
            if t < pv_on["until"]: taunt(t); push(t + pv["pulse"], "call", pulse)
        push(0.0, "call", provoke)
    self.ublow = ublow; self.umult = umult

    def blow(t, bp):
        """player.gd::on_basic_hit, once per landed blow (bp = its power): falcon, Preserve, kicks, Hindsight, procs."""
        nonlocal hs_ready
        if bz_odds > 0:
            o_ = bz_odds * bp; n = min(int(o_) + (1 if rng.random() < o_ - int(o_) else 0), K["PROC_POWER_CASTS_MAX"])
            if n > 0 and t < bz["at"]: bz["saved"] = min(bz["saved"] + n, K["BLITZ_SAVED_MAX"])
            elif n > 0:
                m_ = 1 + min(bz["saved"] + n - 1, K["BLITZ_SAVED_MAX"]); bz.update(at=t + K["BLITZ_GAP"], saved=0)
                push(t + 0.3, "hit", (sv(g, bz_id, "damage", skills[bz_id]) * (1 + eff.get("falcon_dmg", 0.0)) * m_,
                                      SK[bz_id].get("element", "neutral"), "blitz_beat", False, None, "hit"))
        if keep_p > 0 and t >= keep_at[0] and rng.random() < keep_p * proc_more:      # Preserve
            keep_at[0] = t + K["PRESERVE_CD"]; push(t, "pcast", (rng.choice(st["copies"]), int(skills.get("preserve", 1)), False))
        if kicks and t >= kick["free"]:
            order = list(kicks); rng.shuffle(order)
            up_ = rng.random() < st.get("union_up", 0.0)
            got = next((x for x in order if rng.random() < kick_p[x] or up_), None)
            if got:
                kick["free"] = t + K["STANCE_BEAT"] + K["STANCE_REST"]
                if cosmos_k: cx["cosmos_now"] = cosmos_k if up_ else 1.0
                push(t + K["STANCE_BEAT"], "stance", got)
        if hs > 0 and t >= hs_ready and rng.random() < hs * proc_more:
            hs_ready = t + K["HINDSIGHT_CD"]
            push(t, "cast", (rng.choice(list(_c(g, "HINDSIGHT_SKILLS"))), max(1, int(skills.get("hindsight", 1))), "hindsight", False))
        for pr in procs:
            odds = float(pr["chance"]) * proc_more * bp * (K["LG_LYRE_PROCS"] if "lg_lyre" in eff and t < bis["until"] else 1.0)
            n = min(int(odds) + (1 if rng.random() < odds - int(odds) else 0), K["PROC_POWER_CASTS_MAX"])
            for _ in range(n): push(t, "pcast", (pr["skill"], int(pr.get("level", 1)), False))

    # Rebellion (rebel.gd): Crimson marks of the gun skills; on the boss one stack per cast, at CRIMSON_BOSS_STACKS the next gun-class cast
    # (DRAGON_TAIL_GAP s apart) blows Dragon Tail = its damage x DRAGON_TAIL_BOSS_MULT x stacks (fire). Six-Shooter (0.3 rule, two
    # weapons): every DRUM_SHOTS shots (swings, and gun-class casts worth damage x DRUM_SKILL_MULT) the 6th shot's worth x DRUM_MULT is
    # banked and fired (one bullet on the boss) at most every DRUM_GAP s
    rebel = None
    if (b.get("job") or [""])[0] == "gunslinger" and "CRIMSON_BOSS_STACKS" in K:
        lh_ = (b.get("gear") or {}).get("shield")
        rebel = {"stk": 0, "at": -99.0, "tail": -99.0, "n": 0, "bank": 0.0, "fire": -99.0,
                 "drum": "DRUM_SHOTS" in K and st.get("rule_open") and jid == "rebellion" and bool(lh_) and item_def(g, lh_)["slot"] == "weapon"}

    def gun_tag(sid):
        return sid.removesuffix("_x") in G["GUN_MARK_SKILLS"] or ("DRUM_SHOTS" in K and sid in st.get("copies", ()))     # copies: 0.3

    def drum(t, worth, src):
        if not rebel or not rebel["drum"]: return
        rebel["n"] += 1
        if rebel["n"] >= K["DRUM_SHOTS"]: rebel["n"] = 0; rebel["bank"] += worth * K["DRUM_MULT"]
        if rebel["bank"] <= 0 or t < rebel["fire"] + K["DRUM_GAP"] or not tg.alive: return
        d_, rebel["bank"], rebel["fire"] = rebel["bank"], 0.0, t
        hit(t + K["DRUM_FLY"] * 0, d_, basic_el(st, t), "drum", False, src=src)

    def rebel_cast(t, sid, lv):
        d_ = sv(g, sid, "damage", lv)
        if rebel["drum"]: drum(t, d_ * K["DRUM_SKILL_MULT"], "skill")
        if not gun_tag(sid): return
        if t - rebel["at"] > K["CRIMSON_TIME"]: rebel["stk"] = 0
        if rebel["stk"] >= K["CRIMSON_BOSS_STACKS"] and t >= rebel["tail"] + K["DRAGON_TAIL_GAP"] and tg.alive:
            rebel["tail"] = t
            hit(t, d_ * K["DRAGON_TAIL_BOSS_MULT"] * rebel["stk"], "fire", "dragon_tail", False); rebel["stk"] = 0
        rebel["stk"] = min(K["CRIMSON_BOSS_STACKS"], rebel["stk"] + 1); rebel["at"] = t          # this cast's hits mark the boss
    self.drum = drum

    # Stampede (Spirit Handler rule, 0.3, player.gd::stampede_cast / doram.gd::stampede): each own cast is a charge; with STAMPEDE_CHARGES
    # (STAMPEDE_MIN_GAP s apart), or STAMPEDE_EVERY s after the last, a herd (the kind cast most) runs at the boss: every animal whose lane
    # meets it hits once for the best doram skill damage x summon power x STAMPEDE_SHARE, x STAMPEDE_BOSS_MULT once per STAMPEDE_EVERY s
    herd = None
    if jid == "spirit_handler" and st.get("rule_open") and "STAMPEDE_CHARGES" in K:
        herd = {"n": 0, "last": 6.0 - K["STAMPEDE_EVERY"], "boss": -99.0, "kinds": {}, "count": 0}     # _stampede_t starts at 6 s
        hb_ = max([sv(g, "arclouse_dash", "damage", 10)] + [sv(g, x, "damage", skills[x]) for x in skills
                                                             if SK[x].get("type") == "doram" and "damage" in SK[x]])
        herd["dmg"] = hb_ * (1 + eff.get("summon_dmg", 0.0)) * K["STAMPEDE_SHARE"]

    def herd_run(t):
        ks_ = herd["kinds"]; hs_ = G["STAMPEDE_HERDS"]
        i_ = max(range(len(hs_)), key=lambda j: ks_.get(hs_[j]["kind"], 0)) if any(ks_.values()) else herd["count"] % len(hs_)
        h_ = hs_[i_]; herd.update(n=0, last=t, kinds={}); herd["count"] += 1
        at_boss = t >= herd["boss"] + K["STAMPEDE_EVERY"] - 1e-9
        if at_boss: herd["boss"] = t
        n_ = min(int(h_["count"]), K["STAMPEDE_MAX"]); waves = max(1, int(h_.get("waves", 1))); per = -(-n_ // waves)
        reach_ = float(h_["width"]) * math.sqrt(st.get("area_mult", 1.0)) + 0.7       # mob_grid.in_radius: radius + the Emperium's 0.7
        for i_ in range(n_):
            row = (i_ % per) / max(1, per - 1) - 0.5
            if abs(row * K["STAMPEDE_BAND"]) > reach_: continue
            d_ = 0.12 + 7.25 / float(h_["speed"]) + (i_ // per) * float(h_.get("wave_gap", 0.0)) / float(h_["speed"])
            push(t + d_, "hit", (herd["dmg"] * (K["STAMPEDE_BOSS_MULT"] if at_boss else 1.0), "neutral", "stampede", False, None, "hit"))
        push(t + K["STAMPEDE_EVERY"], "call", herd_due)

    def herd_due(t):
        if herd["last"] <= t - K["STAMPEDE_EVERY"] + 1e-6 and tg.alive: herd_run(t)

    def herd_cast(t, sid):
        herd["n"] += 1
        k_ = SK[sid].get("doram", "")
        if k_: herd["kinds"][k_] = herd["kinds"].get(k_, 0) + 1
        if herd["n"] >= K["STAMPEDE_CHARGES"] and t >= herd["last"] + K["STAMPEDE_MIN_GAP"] and tg.alive: herd_run(t)
    if herd is not None: push(6.0, "call", herd_due)

    # Kagerou charms (player.gd::_after_cast, main.gd::kaihou / charm_burst): each own ninjutsu cast (and, in 0.3, a copied fire / water /
    # wind one) leaves a charm of its element (CHARM_MAX, CHARM_MAX_EX with Mirror Image EX); ninjutsu hit x(1 + CHARM_DMG per charm);
    # Kaihou spends them (x CHARM_TRIPLE with fire + water + wind). 0.3: with the three elements held the charms burst at once (Kaihou
    # damage x CHARM_TRIPLE x(1 + CHARM_DMG per charm), fire); else a shadow (Mirror Image) may recast the skill at CHARM_COPY_DMG
    chm = None
    if jid in (G.get("KUNAI_JOBS") or ()) and "CHARM_MAX" in K:
        mi_ = next((x for x in ("mirror_image_x", "mirror_image") if x in skills), None)
        chm = {"c": [], "max": K["CHARM_MAX_EX"] if "mirror_image_x" in skills and "CHARM_MAX_EX" in K else K["CHARM_MAX"], "mirror": mi_}

    def copy_nj(sid):
        return "CHARM_COPY" in K and sid in st.get("copies", ()) and SK.get(sid.removesuffix("_x"), {}).get("element") in ("fire", "water", "wind")

    def kaihou(sid, lv):
        held = chm["c"]; chm["c"] = []
        d_ = sv(g, sid, "damage", lv) * (K["CHARM_TRIPLE"] if {"fire", "water", "wind"} <= set(held) else 1.0)
        return [(0.2 * k_, d_, el_, "hit") for k_, el_ in enumerate(held)]

    def charm_add(t, sid, lv):
        chm["c"].append(SK[sid].get("element", "fire")); chm["c"] = chm["c"][-chm["max"]:]
        if "CHARM_COPY" not in K: return
        if SK[sid].get("evolved"): lv = max(lv, K["MAX_SKILL_LEVEL"])
        if {"fire", "water", "wind"} <= set(chm["c"]):
            n_ = len(chm["c"]); chm["c"] = []
            hit(t, sv(g, "kaihou", "damage", lv) * K["CHARM_TRIPLE"] * (1 + (K["CHARM_DMG"] + eff.get("charm_dmg", 0.0)) * n_), "fire", "seal:kaihou", True)
        elif chm["mirror"] and rng.random() < min(K["CHARM_COPY_MAX"], K["CHARM_COPY"] * len(chm["c"])):
            cm_ = 1 + (K["CHARM_DMG"] + eff.get("charm_dmg", 0.0)) * len(chm["c"]) if SK[sid].get("ninjutsu") else 1.0
            for d, x, e, w in cast_hits(g, st, sid, int(skills.get(sid, lv)), sid, rng=rng, cx=cx, t=t) or ():
                push(t + K["CHARM_COPY_GAP"] + d, "hit", (x * K["CHARM_COPY_DMG"] * cm_, e, sid, bool(SK[sid].get("magic")), None, w))

    conclave = "conclave" in st.get("rules", {})
    hij = None
    if "hijutsu" in st.get("rules", {}):
        hij = {"n": 0, "ids": [x for x in skills if SK[x]["type"] not in ("passive", "buff", "heal", "shield") and "damage" in SK[x]
                                and not SK[x].get("combo_only")]}

    def step():
        t, _, k, p = heapq.heappop(ev)
        if not tg.alive and own_swings is False and k in ("due", "cast") and (k == "due" or p[3] is True):
            if k == "due" and abs(due_at[p] - t) > 1e-9: return              # nothing to aim at: the game's cast fails, tried again on the new one
            if k == "due": nxt[p] = due_at[p] = t + A["FRAME"]
            push(t + A["FRAME"], k, p); return
        if k == "cast":
            sid, lv, tag, own = p
            s = SK[sid]
            stt = (s["status"], float(sv(g, sid, "status_chance", lv)) if "status_chance" in s or "per_level" in s else 0.0,
                   float(s.get("status_time", 2.0))) if s.get("status") else None
            if s.get("type") == "backstab" and t < blink["until"] - 1e-9:
                # skills.gd "backstab": the cast fails while blinking; player.gd:1416 retries after min(0.15, blinking)
                if own is True: nxt[sid] = min(t + 0.15, blink["until"]); due_at[sid] = nxt[sid]; push(nxt[sid], "due", sid)
                return
            if s.get("lance") and eff.get("spear_stack", 0.0) > 0:       # lord_knight.gd::spear_cast
                spear.update(n=min(K["SPEAR_STACK_MAX"], (spear["n"] if spear["until"] > t else 0) + 1), until=t + K["SPEAR_STACK_TIME"])
            hits_ = cast_hits(g, st, sid, lv, tag, rng=rng, cx=cx, t=t)
            if chm is not None and s.get("type") == "kaihou":           # skills.gd "kaihou": needs CHARM_MAX charms
                hits_ = kaihou(sid, lv) if len(chm["c"]) >= K["CHARM_MAX"] else None
            elif chm is not None and chm["c"] and (s.get("ninjutsu") or copy_nj(sid)) and hits_:   # skills.gd: ninjutsu x(1 + CHARM_DMG per charm)
                cm_ = 1 + (K["CHARM_DMG"] + eff.get("charm_dmg", 0.0)) * len(chm["c"]); hits_ = [(d, x * cm_, e, w) for d, x, e, w in hits_]
            if hits_ and s.get("type") == "backstab":                   # main.gd::_blink_step: last stab, then blinking = min(blinking, 0.12)
                blink["until"] = t + max(d for d, _, _, w in hits_ if not (isinstance(w, tuple) and w[0] == "tag")) + 0.12
            if hits_ is None:                         # the game's cast fails (no spheres, few kunai, aura still on): try again soon
                if own is True: nxt[sid] = t + 0.1; due_at[sid] = nxt[sid]; push(nxt[sid], "due", sid)
                return
            ck_ = 1 + K["CONCLAVE_OVER"] * max(0.0, multi_chance(sid)) if conclave and s.get("magic") else 1.0     # player.gd::conclave_mult
            for d, dmg, el, what in hits_:
                push(t + d, "hit", (dmg * ck_, el, tag, bool(s.get("magic")), stt, what))
            casts[tag] = casts.get(tag, 0) + 1
            if rebel is not None and "damage" in s and not tag.startswith("proc:"): rebel_cast(t, sid, lv)
            if chm is not None and (tag == sid or own == "hijutsu") and (s.get("ninjutsu") or copy_nj(sid)): charm_add(t, sid, lv)
            if herd is not None and tag == sid: herd_cast(t, sid)
            if hij is not None and own != "hijutsu":
                # player.gd::_seal / _hijutsu (0.3.0 Kagerou / Oboro Secret Technique): every cast is a seal; at HIJUTSU_SEALS it casts
                # max_skills skills spread over the attack skills (with damage), HIJUTSU_GAP s apart; those casts give no seal
                hij["n"] += 1
                if hij["n"] >= K["HIJUTSU_SEALS"] and hij["ids"]:
                    hij["n"] = 0
                    for i in range(int(b.get("max_skills", 6))):
                        h_ = hij["ids"][i % len(hij["ids"])]
                        push(t + K["HIJUTSU_GAP"] * (i + 1), "cast", (h_, skills[h_], h_, "hijutsu"))
            # double / multi cast (player.gd::_double_cast), also for Hindsight casts
            extra = multi_casts(multi_chance(sid)) if own != "echo" else 0
            for i in range(extra):
                push(t + K["INT_DOUBLE_DELAY"] * (i + 1), "copy", (sid, lv, tag))
            if own is True:
                for o in active:          # cut_cooldowns(chain_cut(), capped) before this skill's own cooldown is set
                    if o == sid or chain <= 0: continue
                    room = cdf[o] * K["CHAIN_CUT_MAX"] - cut[o]
                    c = min(chain, max(0.0, room))
                    if c > 0 and due_at[o] > t:
                        nxt[o] -= c; cut[o] += c; due_at[o] = max(t, nxt[o]); push(due_at[o], "due", o)
                uq.cast(t, sid)
                cut[sid] = 0.0; nxt[sid] = t + uq.cool(t, cdf[sid]); due_at[sid] = nxt[sid]
                push(nxt[sid], "due", sid)
        elif k == "copy":
            sid, lv, tag = p
            s = SK[sid]
            if s.get("type") == "backstab" and t < blink["until"] - 1e-9: return     # the copy's Skills.cast fails while blinking
            stt = (s["status"], float(sv(g, sid, "status_chance", lv)), float(s.get("status_time", 2.0))) if s.get("status") else None
            ck_ = 1 + K["CONCLAVE_OVER"] * max(0.0, multi_chance(sid)) if conclave and s.get("magic") else 1.0
            for d, dmg, el, what in (cast_hits(g, st, sid, lv, tag, rng=rng, cx=cx, t=t) or ()):
                push(t + d, "hit", (dmg * ck_, el, tag, bool(s.get("magic")), stt, what))
            casts[tag + " (copy)"] = casts.get(tag + " (copy)", 0) + 1
        elif k == "stance":                       # main.gd::taekwon_kick: cast with tag "stance", double casts, then kick_landed
            push(t, "cast", (p, skills[p], p, False))
            push(t + 1e-6, "kicked", None)
        elif k == "kicked":                       # player.gd::kick_landed
            if eff.get("kick_fury", 0.0) > 0:
                cap = K["KICK_FURY_MAX"] + int(eff.get("kick_cap", 0))
                if jid == "soul_linker": cap = max(cap, K["KICK_FURY_MAX"] + K["KICK_CAP_FISTS"])
                kick["n"] = min(cap, (kick["n"] if kick["until"] > t else 0) + 1); kick["until"] = t + K["KICK_FURY_TIME"]
        elif k == "due":
            sid = p
            if abs(due_at[sid] - t) > 1e-9: return          # stale: chain cast moved it
            push(t, "cast", (sid, skills[sid], sid, True))
        elif k == "hit":
            dmg, el, tag, magic, stt, what = p
            if isinstance(what, tuple) and what[0] == "verse":
                if gos: verse(t, what[1])
                return
            if not tg.alive: return
            dot_tag = None
            if isinstance(what, tuple) and what[0] == "tag": _, tag, magic, what = what
            elif isinstance(what, tuple) and what[0] == "gungnir": dot_tag = what[1]; tag = "gungnir"; magic = False
            if what == "bleed_first" and tg.bstk > 0: tg.burst(t)
            if what == "strip_arrow":                    # thief_arts.gd::arrow_strip, before the arrow's damage
                fid = fs_id or "full_strip"; flv = skills.get(fid, K["MAX_SKILL_LEVEL"]); fresh = tg.strip_until <= t
                tg.strip_on(t, sv(g, fid, "duration", flv) * K["thief_arts.STRIP_BOSS"], sv(g, fid, "strip_taken", flv)); loot(t, 1 if fresh else 0)
            poisons = isinstance(what, tuple) and what[0] == "poison"
            if poisons and not tag.startswith("proc:") and SK.get(tag, {}).get("poison_burst") and tg.poisoned(t):
                tg.poison_burst(t, float(SK[tag]["poison_burst"]))             # skills.gd::_melee_arc: Envenom EX bursts the poison first
            stab = isinstance(what, tuple) and what[0] == "stab"
            hit(t, dmg, el, tag, magic and tag != "hindsight", stt, dot_tag, crit_k=what[1] if stab else 0)
            if stab and fs_id: loot(t, 1)                      # thief_arts.gd::stab_loot
            if isinstance(what, tuple) and what[0] == "strip": loot(t, 1)
            if not tg.alive: return
            if what == "bind": tg.bound_until = max(tg.bound_until, t + max(float(SK.get(tag, {}).get("slow", 0.0)), float(SK.get(tag, {}).get("mark_time", 0.0))))
            if what == "bleed_after" and tg.bstk > 0: tg.burst(t)
            elif isinstance(what, tuple) and what[0] == "strip":
                tg.strip_on(t, what[1], what[2])
            elif isinstance(what, tuple) and what[0] == "acid": tg.acid_on(t, what[1], what[2])
            if what == "web": tg.web_until = max(tg.web_until, t + K["WEB_FIRE_TIME"])
            elif poisons: poison_on(t, dmg * K["POISON_DPS"], what[1], tag)      # skills.gd::_melee_arc: apply_poison(dmg x POISON_DPS)
        elif k == "sonic":                        # uniques.gd::_sonic_burst
            if tg.poisoned(t): tg.poison_burst(t, min(K["U_SB_TICKS_MAX"], (tg.p_end - t) / 0.5) * K["U_SB_BURST"], "u_sonic")
            hit(t, K["U_BASE"] * K["U_SB_DMG"], "poison", "u_sonic", False)      # the seal's own hit (skill, poison)
        elif k == "call": p(t)                    # uniques.py timers and delayed hits
        elif k == "animal":                       # doram.gd::_tick_picky / _tick_tarou -> summons.gd::shoot
            if t >= p["end"]: return
            s = SK[p["sid"]]
            push(t + 0.1, "hit", (p["dmg"], s.get("element", "neutral"), p["tag"], bool(s.get("magic")), None, "hit"))
            p["blows"] += 1
            if p["kind"] == "tarou" and int(s.get("scar", 0)) > 0 and p["blows"] % int(s["scar"]) == 0:
                push(t + 0.1, "hit", (p["dmg"] * float(s["scar_dmg"]), s.get("element", "neutral"), p["tag"], bool(s.get("magic")), None, "hit"))
            push(t + max(1 / 60, p["every"]), "animal", p)
        elif k == "plant":                        # summons.gd::update: a shot every `tick` x aspd_share
            if t >= p["end"]: return
            push(t + 0.1, "hit", (p["dmg"], SK[p["sid"]].get("element", "neutral"), p["tag"], False, None, "hit"))
            push(t + max(1 / 60, p["every"]), "plant", p)
        elif k == "burst":                        # doram.gd::_burst: a Picky that runs out of time explodes (fire) if the target is near enough
            s = SK[p["sid"]]
            r_, a_ = rng.uniform(1.0, 2.2), rng.random() * 2 * math.pi        # _around(hero, 1.0, 2.2); it stays there (target within SUMMON_RANGE)
            dx = r_ * math.cos(a_) - (EMPERIUM_RADIUS + MELEE_GAP); dy = r_ * math.sin(a_)
            if dx * dx + dy * dy <= (float(sv(g, p["sid"], "area", skills.get(p["sid"], 1))) * math.sqrt(st["area_mult"]) + EMPERIUM_RADIUS) ** 2:
                hit(t, p["dmg"] * float(s["burst"]), "fire", p["tag"], bool(s.get("magic")))
            if "lg_picky_chain" in eff and p["kind"] == "picky" and p["gen"] < K["DORAM_PICKY_GENS"] \
                    and sum(1 for q in pets_ if q["kind"] == "picky" and q["end"] >= t) < MAX_PETS:            # doram.gd::_hatch
                y = dict(p, dmg=p["dmg"] * K["DORAM_PICKY_HATCH"], dur=p["dur"] * K["DORAM_PICKY_HATCH"], gen=p["gen"] + 1, blows=0)
                y["end"] = t + y["dur"]; pets_.append(y); push(t + 0.25, "animal", y); push(y["end"], "burst", y)
        elif k == "react":
            dmg, kindr = p
            hit(t, dmg, "neutral", "wiz_combo", False)
            if kindr == "blaze":                      # main.gd _wiz_react "blaze": marks what it hits with fire
                mark["el"] = "fire"; mark["until"] = t + K["COMBO_MARK_TIME"]
        elif k == "swing":                        # caster() alone; in a fight festival() calls on_blow
            uq.swing(t)
            for _, p_ in blows:
                if p_ >= 1 or rng.random() < p_: ublow(t); blow(t, pw)
            push(t + st["delay"], "swing", None)
        elif k == "touch":                        # enemy.gd::_touch_heroes -> player.gd::_autocast_when_hit
            if p != touch_gen[0] or not tg.alive: return
            uq.touch(t)
            if not tg.alive: return
            if refl > 0:                                                 # player.gd::_take_damage: a touch is reflected too (its damage is 1)
                hit(t, float(G["MONSTERS"]["item_emperium"].get("touch", 0.0)) * refl * (2.0 if jid == "paladin" and tg.taunt_until > t else 1.0), "neutral", "reflect_shield", False)
                if tg.alive: charge(t)
                if not tg.alive: return
            mult = 1 + eff.get("hit_proc", 0) + K["STEEL_HIT_PROC"] * st.get("steel_up", 0.0) + st["shield_hit"] + self.gospel_hit(t)
            if "retaliation" in st["pacts"]: mult += float(G["PACTS"]["retaliation"]["retaliate"]["chance"])
            if counter > 0 and t >= counter_at[0] and rng.random() < counter:             # player.gd::take_damage -> main.gd::auto_counter
                counter_at[0] = t + K["HIT_ICD"]
                hit(t, (st["basic_atk"] * (K["COUNTER_DMG"] + eff.get("counter_dmg", 0.0))) * (1 + max(0.0, counter - 1)), basic_el(st, t), "auto_counter", False)
            if on_hit_kicks and t >= kick["free"]:
                got = next((x for x in on_hit_kicks if rng.random() < sv(g, x, "stance_chance", skills[x]) + eff.get("stance", 0.0)), None)
                if got: kick["free"] = t + K["STANCE_BEAT"] + K["STANCE_REST"]; push(t + K["STANCE_BEAT"], "stance", got)
            for pr in procs_hit:
                key = pr["skill"]
                if t < hit_cd.get(key, 0.0): continue
                if rng.random() < float(pr["chance"]) * mult:
                    hit_cd[key] = t + K["HIT_ICD"]          # player.gd PROC_HIT_CD = GameData.HIT_ICD
                    push(t, "pcast", (key, int(pr.get("level", 1)), True))
                    if "hit_proc_twice" in eff: push(t, "pcast", (key, int(pr.get("level", 1)), True))     # Bloody Oath full (0.3)
            push(t + K["TOUCH_EVERY"], "touch", p)
        elif k == "pcast":                        # player.gd::_proc_cast
            skill, lv, when_hit = p
            cast_id = skill
            if skill + "_x" in skills: cast_id = skill + "_x"; lv = int(skills[cast_id])
            elif skill in skills: lv = max(lv, int(skills[skill]))
            sk = SK.get(cast_id, {})
            if sk.get("type") == "shield":                               # Kyrie Eleison of a card: scaling_hp for the rest of the fight
                am_ = (sv(g, cast_id, "amount", lv) * proc_level_mult(g, st["L"]) + st["max_hp"] * float(sk.get("amount_hp", 0.0))) * st["support"] * st["vit_shield"]
                if cx["hp"] - st["max_hp"] <= am_ * 0.5: cx["hp"] = st["hp_scale"] = st["max_hp"] + am_
                return
            if (sk.get("type") not in DAMAGE_TYPES and not sk.get("falcon_passive")) or "damage" not in sk:
                skipped.add(cast_id); return
            bake = 1.0
            if not when_hit:
                if t * 1000 < p_next.get(cast_id, -1):
                    p_saved[cast_id] = p_saved.get(cast_id, 0) + 1; return
                gap = K["PROC_GROUND_GAP_MS"] if sk.get("type") == "ground" and "heal_amount" not in sk else K["PROC_GAP_MS"]
                p_next[cast_id] = t * 1000 + gap
                bake = (1 + p_saved.get(cast_id, 0)) ** K.get("PROC_HELD_POW", 1.0); p_saved[cast_id] = 0
            tag = "proc:" + skill + ("@hit" if when_hit else "")
            stt = (sk["status"], float(sv(g, cast_id, "status_chance", lv)), float(sk.get("status_time", 2.0))) if sk.get("status") else None
            for d, dmg, el, what in (cast_hits(g, st, cast_id, lv, tag, bake, rng=rng, cx=cx, t=t) or ()):
                push(t + d, "hit", (dmg, el, tag, True, stt, what))
            casts[tag] = casts.get(tag, 0) + 1
        elif k == "pet":                          # main.gd::_pet_skill / _pet_hit, then sk.extra with it
            tag = "pet:" + str(b.get("pet"))
            for q in pet_parts(pet):
                kd = q.get("kind")
                if kd == "echo":                  # Thanatos: count of your attack skills (PET_ECHO_TYPES), own level, no double cast
                    ids = [i for i in skills if SK[i].get("type") in _c(g, "PET_ECHO_TYPES") and not SK[i].get("stance") and not SK[i].get("combo_only")]
                    rng.shuffle(ids); n_ok = 0
                    for i in ids:
                        if n_ok >= int(q.get("count", 1)): break
                        if SK[i].get("type") not in DAMAGE_TYPES: skipped.add("echo " + i); continue
                        push(t, "cast", (i, skills[i], tag + ":" + i, "echo")); n_ok += 1
                    continue
                if not tg.alive: break
                dmg = float(q.get("dmg", 0) or 0) * K["MVP_PET_DMG"] * (1 + K["MVP_PET_LEVEL_DMG"] * (st["L"] - 1))
                if kd in ("strikes", "nova") and dmg > 0: hit(t, dmg, q.get("element", "neutral"), tag, False)
                if not tg.alive: break
                dot = q.get("dot", "")
                if dot == "burn": burn_on(t, dmg * K["BURN_ONCE"], tag)
                elif dot == "bleed": bleed_on(t, dmg, tag)
                elif dot == "poison": poison_on(t, dmg * K["POISON_DPS"], K["PET_DOT_POISON_TIME"], tag)
                if q.get("mark"): tg.lex = t + A["LEX_PET_TIME"]; tg.lex_mult = float(q["mark"])      # main.gd::_pet_hit, after its own damage
                if q.get("frail"): tg.acid_on(t, float(q["frail"]), K["PET_FRAIL_TIME"])
                if q.get("judge"): tg.judge(t, int(q["judge"]))
            push(t + float(pet["every"]), "pet", None)

    self.hit = hit; self.kind = kind; self.cdf = cdf; self.sanct = sanct
    self.step = step; self.on_spawn = on_spawn; self.on_blow = blow; self.kick_mult = kick_mult
    self.next = lambda: ev[0][0] if ev else None
    self.dragon = dragon
