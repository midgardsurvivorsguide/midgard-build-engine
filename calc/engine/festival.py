"""Emperium Festival: 60 s contra um Emperium parado, HP FESTIVAL_BASE_HP × FESTIVAL_GROW^k, overkill perdido,
um Emperium novo no frame seguinte. Simulação golpe a golpe para builds de ataque básico + procs (Heal/Envenom/Holy Light).

Espelha: main.gd::damage_enemy (vs_boss, Doom, vs_mvp, vingança, agonia, corrosão do veneno, Meltdown, Signum,
marcas do Julgamento, crítico/ultra/letal, Lex), skills.gd (Heal com lg_heal → _holy_burst), player.gd::_proc_cast
(gap de 100 ms e held), enemy.gd::_touch_heroes (o Emperium te toca ao surgir e a cada TOUCH_EVERY s).
Lex Aeterna do jogador (0.2.8): main.gd:4826 (Lex + Aspersio: a cada LEX_BASIC_EVERY golpes básicos num alvo sem marca,
marca com o mult da skill), skills.gd:293 (lançamento ativo no cooldown, mult com Grace via debuff_mult) e main.gd:4667
(o próximo golpe de skill gasta a marca). O golpe do pet também é "skill" (main.gd::_pet_hit) e gasta a marca.

DoTs num alvo parado (dots.gd, main.gd):
- Base do DoT = dano cru do golpe dividido pelos mults que entram em "again" (main.gd:4747): no básico, basic_atk x peso do golpe.
- Peso por golpe do mesmo ataque: swing_dot_weight (player.gd:2229) = (k+1)^DOT_SWING_POW - k^DOT_SWING_POW.
- Veneno: on_basic_hit (player.gd:2205) aplica dps = basic_atk x poison_hit com chance = peso; Envenom (skills.gd:502)
  dps = dano x POISON_DPS, doses = proc_stack. apply_poison (main.gd:6032): doses x (1+poison_stack), teto de cargas, fica o
  dps de maior efeito. Tick a cada 0,5 s (main.gd:6375): dps x POISON_FLAT x 0,5 x min(teto, growth^(cargas-1)) x (1+poison_dmg),
  elemento veneno, sem crítico. Envenom_x: poison_burst (main.gd:6471) com teto POISON_BURST_GROW_MAX.
- Sangramento: bleed_on (dots.gd) guarda base x BLEED_STORE x cargas x (1+bleed_power); estoura com BLEED_BURST_AT - bleed_at
  cargas ou BLEED_TIME s sem corte novo: sangue x BLEED_BURST_MULT x (1+bleed_dmg), neutro, pode critar.
- Queimadura: burn_on (dots.gd) soma base x BURN_IGNITE x (1+burn_power) x t/BURN_TIME ao pool, calor a cada heat_gap;
  tick a cada 0,5 s: parte = pool x min(1, 0,5/max(0,5, resto+0,5)) x (1+BURN_HEAT x calor) x multidão, fogo.
- Morte do alvo: o sangue guardado se perde (burst só bate em alvo vivo, dots.gd::burst); veneno e fogo somem com ele.
"""
import math, random
from .stats import skill_value as sv
from .procs import expected_casts, held as held_mult
from .target import Target, el_mult


def emperiums(g, total):
    """Placar contínuo: quantos Emperiums um dano total quebra (soma geométrica de FESTIVAL_GROW)."""
    K = g.K; gr = K["FESTIVAL_GROW"]
    return math.log((gr - 1) * total / K["FESTIVAL_BASE_HP"] + 1, gr)


def damage_for_emperiums(g, n):
    K = g.K; gr = K["FESTIVAL_GROW"]
    return K["FESTIVAL_BASE_HP"] * (gr ** n - 1) / (gr - 1)


def festival(g, st, T=None, detail=False, touch=True, pet_phase=0.0, dmul=1.0, seed=None, target=None, timeline=None, b=None, cseed=0):
    """One event loop and one target (target.py) for the whole build.
    target=None: the Emperium Festival (neutral, a new Emperium each break). target={"el": element}: one standing boss that does
    not die during T (DPS test), with "hp" the fight ends when it dies.
    b (the build): also runs its skills, other procs, pet, summons (caster.py) on the same target, in time order with the swings.
    Without b: basic attacks, Heal/Envenom/Holy Light procs, Lex, Signum and the pet's debuffs only (optimizers)."""
    g.use("festival")
    K, A = g.K, g.A
    BASE, GROW = K["FESTIVAL_BASE_HP"], K["FESTIVAL_GROW"]
    mvp = target is not None
    if mvp: BASE, GROW = float(target.get("hp") or 1e30), 1.0   # MVP parado: com "hp" a luta acaba quando ele morre
    YT, YD, YA, YM = (K.get("RAID_YMIR_TIME", 40.0), K.get("RAID_YMIR_HERO_DMG", 0.0), K.get("RAID_YMIR_ACCEL_TIME", 60.0),
                      K.get("RAID_YMIR_ACCEL_MAX", 2.0))

    def ymir_mult(now):
        """mvp_raid.gd::_tick_ymir: depois de RAID_YMIR_TIME s, ymir += dt × ymir_rate (1 → ACCEL_MAX em ACCEL_TIME s);
        main.gd::damage_enemy amount *= 1 + RAID_YMIR_HERO_DMG × ymir (todo dano do herói, DoT incluso)."""
        if now <= YT: return 1.0
        x = now - YT; a = YM - 1
        y = x + a * x * x / (2 * YA) if x <= YA else YA + a * YA / 2 + YM * (x - YA)
        return 1 + YD * y
    tg = Target(g, st, BASE, GROW, (target or {}).get("el", "neutral"), ymir_mult if target and target.get("ymir") else None, dmul)
    T = K["FESTIVAL_TIME"] if T is None else T
    GAP = K["PROC_GAP_MS"] / 1000.0
    FRAME = A["FRAME"]
    rng = random.Random(A["SEED"] if seed is None else seed)
    rng2 = random.Random(A["SEED"] + 7 + cseed)                          # DoT rolls (burn's rest tag; burn/bleed chances with b)
    PACTS = g.G["PACTS"]
    fx = st.get("effects", {}); sks = st.get("skills", {})
    # player.gd::basic_element: Aspersio (holy_weapon) over the weapon's element
    wel = "holy" if fx.get("holy_weapon") else st.get("weapon_el", "neutral")
    if st.get("mild"):                                                   # skills.gd::best_element: the first of MILD_ELEMENTS with the best mult
        best, sc = "", -1e9
        for e_ in K["skills.MILD_ELEMENTS"]:
            if tg.el(e_) > sc + 0.001: best, sc = e_, tg.el(e_)
        st["mild_el"] = best
    wel0 = wel
    ELM = {"heal": "holy", "heal_hit": "holy", "holy_light": "holy", "envenom": "poison"}
    power, mains, extra, dbl = st["power"], st["mains"], st["extra"], st["double"]
    blows = st["blows"]                                                   # (power, chance): fractional mains and doubles are expected values
    heal_e = expected_casts(g, st, "heal") if st["lg_heal"] else 0.0
    ven_e = expected_casts(g, st, "envenom")
    hl_e = expected_casts(g, st, "holy_light")
    common = st["dmg_mult"] * st["critf"] * st["vs"] * dmul
    U = st["heal_unit"] * st["kind_heal"] * common
    jm = st.get("job_mult", 1.0)                                         # job_engines.gd::mult (Smith, Bard): basic and skill hits
    U *= jm; B = st["basic_atk"] * st["basic_mult"] * common * jm
    V = sv(g, "envenom", "damage", 1) * common * jm
    H = sv(g, "holy_light", "damage", 1) * st["kind_mult"]("holy_light") * common * jm
    hl_n = max(1, int(sv(g, "holy_light", "count", 1)) + int(st["mods"].get("count", 0)))      # skills.gd::_projectile: every shot goes to the lone target
    UH = st["heal_unit"] * st["kind_heal_hit"] * common * jm                  # Heal ao ser tocado, held 1
    sig_f, sig_cd = st["signum"], st["signum_cd"]
    melt = st["melt"]; most = st["judgment"]
    vg = PACTS["vengeance"]["vengeance"]
    vmax = vg["max"] if "vengeance" in st["pacts"] else 0
    pet = st["pet_skill"]; pet_every = float(pet["every"]) if pet else 1e9
    t = 0.0
    nxt = {"heal": 0.0, "env": 0.0, "hl": 0.0}
    saved = {"heal": 0.0, "env": 0.0, "hl": 0.0}
    sig_next = 0.0
    ven, ven_at, ven_last = 0, -9.0, -9.0
    pet_next = pet_phase
    hit_heal_next = 0.0
    parts = tg.parts
    parts.update({"heal": 0.0, "basic": 0.0, "envenom": 0.0, "holy_light": 0.0, "heal_hit": 0.0, "lex": 0.0,
                  "poison": 0.0, "bleed": 0.0, "burn": 0.0})
    # ---- Monk combo (main.gd::monk_combo / _combo_hits / _combo_finish, player.gd basic swing roll)
    tri = fx.get("triple", 0.0) * (K["LG_FURY_START"] if "lg_berserk" in fx else 1.0)
    tri *= 1 + K["COMBO_ASPD_START"] * max(0.0, st.get("aspd_bonus", 0.0))
    cmb = dict(on=tri > 0, chance=min(1.0, tri), chain=fx.get("chain_combo", 0.0), finish=fx.get("combo_finish", 0.0),
               gen=None, next=0.0, n=0, charges=0, charge_at=-99.0, fury=0, fury_until=-9.0,
               swing=max(1.0, st.get("flow", 1.0)) ** K["COMBO_SWING_POW"],
               crush=("chain_crush_x" if "chain_crush_x" in sks else ("chain_crush" if "chain_crush" in sks else "")))
    if cmb["on"]:
        for p_ in ("triple_attack", "chain_combo", "combo_finish", "chain_crush"): parts[p_] = 0.0
    # ---- DoTs (ver docstring; os pools ficam em target.py)
    bm = st["basic_mult"]
    SWP = K.get("DOT_SWING_POW", 1.0)          # 0.2.7: sem peso por golpe (cada golpe rola cheio)
    swing_w = lambda i: (i + 1) ** SWP - i ** SWP
    p_hit = st["poison_hit"]
    SKD = g.G["SKILLS"]
    ven_id = "envenom_x" if "envenom_x" in sks else "envenom"
    ven_time = float(SKD.get(ven_id, {}).get("poison", 4.0))
    ven_burst = float(SKD.get(ven_id, {}).get("poison_burst", 0.0))
    ven_raw = sv(g, "envenom", "damage", 1)
    ven_kind = st["kind_mult"]("envenom")
    b_hit = st["bleed_hit"]; f_hit = st["burn_hit"]
    pet_mark = float(pet.get("mark", 1.0)) if pet and pet.get("mark") else 0.0
    pet_frail = float(pet.get("frail", 0.0)) if pet else 0.0
    pet_hits = bool(pet and float(pet.get("dmg", 0)) > 0)
    lex = st.get("lex")                      # Lex Aeterna do jogador (None se a build não tem)
    lex_hits = 0                             # player.gd lex_hits: contador por jogador, não por alvo
    lex_cast_next = 0.0
    B0 = B                                   # p.basic_atk() through damage_enemy "basic"
    cs = None
    if b is not None:
        from .caster import Caster
        cs = Caster(g, st, b, tg, T, seed=cseed, pet_phase=pet_phase, dmul=dmul)

    def combo_charges(now):                  # main.gd::_combo_charges: charges fade COMBO_CHARGE_KEEP s after the last one
        if now - cmb["charge_at"] > K["COMBO_CHARGE_KEEP"]: cmb["charges"] = 0
        return cmb["charges"]

    def combo_charge(now):
        cmb["charges"] = min(K["COMBO_CHARGE_MAX"], combo_charges(now) + 1); cmb["charge_at"] = now

    def fury_hit():                          # Legends.damage_mult on LG_FURY_TAGS (Berserk Knuckle)
        return 1 + K["LG_FURY_STEP"] * cmb["fury"] if cmb["fury"] else 1.0

    def fury_add():
        if "lg_berserk" in fx: cmb["fury"] = min(K["LG_FURY_MAX"], cmb["fury"] + 1)

    def combo_run():
        if cmb["fury"] and t > cmb["fury_until"]: cmb["fury"] = 0          # Legends.fury_start / fury_end
        yield from monk_combo()
        if "lg_berserk" in fx: cmb["fury_until"] = t + K["LG_FURY_WINDOW"]

    CV2 = K.get("COMBO_V2", 1.0)                                         # main.gd::_combo_v2 (0.3.0): every combo hit x1.3

    def monk_combo():
        """main.gd::monk_combo as a generator: yields the seconds to wait (await timers). Raging Trifecta 3 hits x1, Raging
        Quadruple 4 x chain_combo (0.09 s after each hit, COMBO_GAP between steps), Raging Thrust (finish x charged on the target
        + RAGING_LINE_SHARE: the lone target is on the line), Chain Crush at >= COMBO_CRUSH_AT charges (no cooldown check in
        monk_combo), x (1 + COMBO_CRUSH_PER x charges) x swing^COMBO_SWING_POW, skill multiplier (tag = the skill, not a proc).
        Each Trifecta/Quadruple hit and the Thrust call on_basic_hit. A broken Emperium does not end it (_combo_next)."""
        for mult, n, tag in ((1.0, 3, "triple_attack"), (cmb["chain"], 4, "chain_combo")):
            if mult <= 0: return
            if tag == "chain_combo": yield K["COMBO_GAP"]
            for j in range(n):
                m = mult * CV2 * (1 + K["COMBO_CHARGE_DMG"] * combo_charges(t)) * cmb["swing"] * fury_hit()
                deal(B0 * m, tag); combo_charge(t); fury_add()
                if tg.alive: on_hit(len(blows) + cmb["n"], m, 1.0, False)
                cmb["n"] += 1
                yield 0.09
        if cmb["finish"] <= 0: return
        yield K["COMBO_GAP"]
        m = cmb["finish"] * CV2 * (1 + K["COMBO_CHARGE_DMG"] * combo_charges(t)) * cmb["swing"] * fury_hit()
        deal(B0 * m, "combo_finish")
        if tg.alive: deal(B0 * m * K["RAGING_LINE_SHARE"], "combo_finish")
        combo_charge(t)
        if tg.alive: on_hit(len(blows) + cmb["n"], m, 1.0, False)
        fury_add()
        n = combo_charges(t)
        if cmb["crush"] and n >= K["COMBO_CRUSH_AT"]:
            yield K["COMBO_GAP"] + 0.1
            cid = cmb["crush"]; lv = sks[cid]
            own = 1 + st["own_skill_bonus"].get("chain_crush", 0.0)
            deal(sv(g, cid, "damage", lv) * CV2 * (1 + K["COMBO_CRUSH_PER"] * n) * cmb["swing"] * st["skill_mult_for"](cid) * own * common * fury_hit(),
                 "chain_crush", "skill")
            fury_add()
            cmb["charges"] = 0

    def dots_on_hit(raw, w, frac=1.0):
        """dots.gd::on_hit for a basic hit. Alone (no b): expected values; with skills in the fight the chances are rolled, as in the
        game, because the pool belongs to the last cut / the biggest ignition."""
        if f_hit > 0:
            p = min(1.0, f_hit) * frac
            if cs is None or rng2.random() < p:
                add, dur = tg.burn_add(raw * (p if cs is None else 1.0))
                tg.burn_on(t, add, dur, "burn", bm, rng2.random)
        if b_hit > 0:
            p = min(1.0, b_hit * w) * frac
            if cs is None: tg.bleed_on(t, raw, p, bm)
            elif rng2.random() < p: tg.bleed_on(t, raw, 1, bm)
            if tg.bleed_full(): tg.burst(t)

    def on_hit(i, pw, frac, basic=True, pw_dot=None):
        """One landed basic hit after its damage: dots.gd on_hit (raw hit) + player.gd::on_basic_hit (poison, Lex, Meltdown, procs)."""
        nonlocal lex_hits
        if tg.alive:
            raw = st["basic_atk"] * (pw if pw_dot is None else pw_dot) * jm * (cs.umult(t, "basic") if cs is not None else 1.0)      # base do DoT: golpe cru (main.gd base/again)
            dots_on_hit(raw, swing_w(i), frac)
        if tg.alive and p_hit > 0:
            tg.poison_on(t, st["basic_atk"] * p_hit, bm, K["POISON_HIT_TIME"], min(1.0, swing_w(i)) * frac)
        if lex and lex["basic"] and basic and tg.alive and tg.lex <= t:      # main.gd: only tag "basic" hits count for Lex
            lex_hits += frac
            if lex_hits >= lex["every"]:
                lex_hits = 0; tg.lex = t + lex["dur"]; tg.lex_mult = lex["mult_basic"]
        if melt > 0 and tg.alive: tg.acid_on(t, melt, K["MELT_TIME"])
        for key, e_n in (("heal", heal_e * frac), ("env", ven_e * frac), ("hl", hl_e * frac)):
            if e_n <= 0: continue
            if t >= nxt[key] and e_n >= 1:
                h = held_mult(g, saved[key]); saved[key] = e_n - 1; nxt[key] = t + GAP
                if not tg.alive: continue        # lançamento sem alvo: o pacote se perde
                if key == "heal":
                    deal(U * h, "heal", "skill")
                    if cs is not None: cs.healed(t, cs.heal_lv)            # Holy Wrath: the smiting Heal heals too
                elif key == "env":
                    if ven_burst and tg.poisoned(t): tg.poison_burst(t, ven_burst * h)     # skills.gd:494, antes do golpe
                    if tg.alive: deal(V * st["kind_mult"]("envenom", stack=h), "envenom", "skill")
                    if tg.alive: tg.poison_on(t, ven_raw * K["POISON_DPS"], ven_kind, ven_time, int(h))
                else:
                    for _ in range(hl_n):
                        if tg.alive: deal(H * h, "holy_light", "skill")
            else:
                saved[key] += e_n

    fury, mart, shadows, th_sh = st.get("fury"), st.get("martyr"), st.get("shadows", 0.0), st.get("th_share", 0.0)
    vs_core = st.get("vs_core", 1.0) * tg.vs_undead
    if shadows: parts["mirror_image_x"] = 0.0
    if th_sh: parts["two_hand_mastery"] = 0.0
    # Pact of the Bare Blade (0.3): main.gd::damage_enemy, the basic attack's crits x BARE_BLADE_CRIT (thresholds on the plain crit damage)
    bare_ck = st["critf_at"](0.0, K["BARE_BLADE_CRIT"]) / st["critf"] if "bare_blade" in st["effects"] and "BARE_BLADE_CRIT" in K else 1.0
    KI_PARTS = {"basic", "triple_attack", "chain_combo", "combo_finish", "chain_crush", "mirror_image_x", "two_hand_mastery"}

    def deal(amount, part, source="basic"):
        if fury and t % fury["per"] < fury["dur"]: amount *= fury["ratio"] * (fury["ki"] if part in KI_PARTS else 1.0)
        if cs is not None:
            amount *= cs.umult(t, part)                                  # Uniques / Legends damage_mult
            if source == "basic": amount *= cs.kick_mult(t)
        out = tg.hit(t, amount, ELM.get(part, st["mild_el"] if st.get("mild_el") and t % st["mild"][1] < st["mild"][0] else wel0), part, source)
        if cs is not None and st.get("sanctified") and tg.alive:      # the cross takes damage_enemy's base: undo what deal() had on top
            dv_ = {"heal": st["kind_heal"], "holy_light": st["kind_mult"]("holy_light"), "envenom": st["kind_mult"]("envenom")}.get(part, st["basic_mult"])
            cs.sanct(t, amount / max(1e-9, dv_ * common * jm))
        return out

    delay = st["delay"]
    normal, haste = (delay, power, blows), (st.get("swing_haste") if cs is not None else None)      # Gospel's haste verse
    frames, snap = [], 0.0                     # timeline: o medidor do jogo atualiza a cada 0,25 s (damage_meter.gd:_process)

    def shots(now):
        nonlocal snap
        while snap <= now and snap <= T:
            frames.append((round(snap, 3), tg.k, dict(parts))); snap += timeline

    def respawn(now):
        tg.spawn(now)
        if cs is not None: cs.on_spawn(now)

    def advance(now):
        """Everything due until `now` in time order: DoT ticks, skill hits, procs, pet, summons. A broken Emperium comes back one frame
        later; what lands in between hits nothing."""
        while True:
            d = tg.next_dot(); c = cs.next() if cs is not None else None
            if d is None and c is None: return
            dot = d is not None and (c is None or d[0] <= c)
            x = d[0] if dot else c
            if x > now: return
            if timeline: shots(x - 1e-9)
            if not tg.alive:
                if mvp: return
                if x >= tg.dead_at + FRAME: respawn(tg.dead_at + FRAME); continue
            if dot: tg.run_dot(d)
            else: cs.step()

    killed = None
    while t < T:
        advance(t)
        if mvp and not tg.alive:            # o MVP morreu: fim da luta
            killed = tg.first_death; break
        if timeline: shots(t)
        if not tg.alive: respawn(t)
        if sig_f and t >= sig_next:
            tg.sig_on = True; sig_next = t + sig_cd
        if pet and cs is None and t >= pet_next:                        # with b the pet's hit itself does all this (caster.py)
            pet_next = t + pet_every
            if lex and pet_hits and tg.lex > t: tg.lex = 0.0     # o golpe do pet (skill) gasta a marca do jogador
            if pet_mark: tg.lex = t + A["LEX_PET_TIME"]; tg.lex_mult = pet_mark
            if pet.get("judge") and most: tg.judge(t, int(pet["judge"]))
            if pet_frail: tg.acid_on(t, pet_frail, K["PET_FRAIL_TIME"])
        if lex and lex["cast"] and t >= lex_cast_next and tg.lex <= t:   # skills.gd "lex": só alvo sem marca
            tg.lex = t + lex["dur"]; tg.lex_mult = lex["mult_cast"]; lex_cast_next = t + lex["cd"]
        if touch and t >= tg.touch_next:
            tg.touch_next = t + K["TOUCH_EVERY"]
            if vmax and t - ven_at >= .5:
                ven = min(vmax, (ven if t - ven_last < vg["time"] else 0) + 1); ven_at = t
            ven_last = t; tg.ven = ven
            for ph in st["procs_hit"]:
                if ph["skill"] == "heal" and st["lg_heal"] and t >= hit_heal_next and rng.random() < ph["chance"] * (st["hit_mult"] + (cs.gospel_hit(t) if cs is not None else 0.0)):
                    hit_heal_next = t + A["HIT_HEAL_GAP"]
                    deal(UH, "heal_hit", "skill")
                    if cs is not None: cs.healed(t, cs.heal_lv)
                    if "hit_proc_twice" in st["effects"] and tg.alive: deal(UH, "heal_hit", "skill"); cs.healed(t, cs.heal_lv) if cs is not None else None     # Bloody Oath full (0.3)
                    if not tg.alive: break
            if not tg.alive:
                t += FRAME; continue
        sw_raw = 0.0
        if cs is not None:
            cs.uq.swing(t)
            if haste is not None: delay, power, blows = haste if cs.haste_until() > t else normal
        if cs is not None and tg.alive: cs.drum(t, st["basic_atk"] * power * st["mains"], "basic")     # rebel.gd::drum_shot (Six-Shooter)
        for i, (pw, frac) in enumerate(blows):
            if not tg.alive: break
            pw0 = pw; pw_dot = None
            if mart and t % mart["per"] < mart["dur"]:
                # main.gd: martyr > base (base already has vs_boss/Doom/vs_mvp/vs_undead) -> base = martyr, again = 1: the hit loses those
                # bonuses, its DoTs get them on each tick. Then paladin.gd::_mult_v2 on tag basic (armor, V2_MARTYR_DMG).
                m_ = (mart["base"] if cs is None else cs.hp_scale() * mart["pct"]) / st["basic_atk"]
                mm = mart["mult"] if cs is None else mart["mult_at"](cs.armor(t))
                if m_ > pw * vs_core: pw, pw_dot = m_ / vs_core * mm, m_ * mm
                else: pw *= mm
            if cs is not None: cs.whip(t, st["basic_atk"] * pw)
            deal(B * pw * frac * bare_ck, "basic")
            if cs is not None: pw_dot = (pw if pw_dot is None else pw_dot) * cs.kick_mult(t)       # kick streak is not in `again`
            on_hit(i, pw, frac, pw_dot=pw_dot)
            if cs is not None and (not cs.uq.on or frac >= 1 or rng2.random() < frac): cs.ublow(t)
            if cs is not None and tg.alive and (frac >= 1 or rng2.random() < frac): cs.on_blow(t, power)      # player.gd _hit_power: the swing's power for every blow
            sw_raw += pw0 * frac
            # player.gd::on_basic_hit, once per landed blow: not _combo_busy and randf() < triple
            if cmb["on"] and tg.alive and cmb["gen"] is None and rng.random() < cmb["chance"] * frac:
                cmb["gen"] = combo_run(); cmb["next"] = t; cmb["n"] = 0
        for tag_, k_ in (("mirror_image_x", shadows * sw_raw), ("two_hand_mastery", th_sh * power)):
            if k_ <= 0 or not tg.alive: continue
            deal(B * k_, tag_)                                   # one pooled hit; dots.gd on_hit runs on it (source basic), no on_basic_hit
            if tg.alive: dots_on_hit(st["basic_atk"] * k_ * jm, swing_w(len(blows)))
        # combo steps due since the last swing (their timers), at the swing's resolution
        while cmb["gen"] is not None and tg.alive and cmb["next"] <= t + 1e-9:
            try: cmb["next"] += next(cmb["gen"])
            except StopIteration: cmb["gen"] = None
        t += delay
    if cs is not None and killed is None and not (mvp and not tg.alive): advance(T)
    if mvp and killed is None and not tg.alive: killed = tg.first_death if tg.first_death is not None else min(t, T)
    end = killed if killed is not None else T
    total = tg.total()
    if mvp: total = sum(parts.values())   # dummy of 1e30 HP: "max - left" loses all precision for small damage
    out = dict(total=total, emperiums=tg.k, score=emperiums(g, total) if not mvp else 0.0, dps=total / max(1.0, end), killed=killed)
    if tg.forge_gap is not None: out["forge_gain"] = dict(tg.forge_gain, time=end)
    if cs is not None:
        out["skipped"] = sorted(cs.skipped); out["casts"] = cs.casts
        out["skills_total"] = sum(parts[k] for k in parts if k not in FEST_ROWS)
    if detail: out.update(parts=dict(parts), heal_per_swing=heal_e * sum(p for _, p in blows), blows=len(blows))
    if timeline:
        shots(end + 1e-9)
        if killed is not None and frames[-1][0] < killed - 1e-9: frames.append((round(killed, 3), tg.k, dict(parts)))
        PK = list(parts)
        out["timeline"] = dict(dt=timeline, keys=PK, frames=[[a, n] + [p.get(x, 0.0) for x in PK] for a, n, p in frames])
    return out


# rows of the basic attack side (everything else comes from caster.py)
FEST_ROWS = {"heal", "basic", "envenom", "holy_light", "heal_hit", "lex", "poison", "bleed", "burn", "triple_attack", "chain_combo",
             "combo_finish", "chain_crush", "mirror_image_x", "two_hand_mastery"}


def smooth_score(g, st, **kw):
    """Placar esperado tirando a média da 'escada' do fim da luta: média de score(dano×m) − log(m) num ciclo ×GROW."""
    n = g.A["SMOOTH_STEPS"]; gr = g.K["FESTIVAL_GROW"]
    ms = [gr ** (i / n) for i in range(n)]
    return sum(festival(g, st, dmul=m, **kw)["score"] - math.log(m, gr) for m in ms) / n


def run(g, st, **kw):
    res = [festival(g, st, pet_phase=ph, **kw) for ph in g.A["PET_PHASES"]]
    tot = sum(r["total"] for r in res) / len(res)
    T = kw.get("T") or g.K["FESTIVAL_TIME"]
    return dict(total=tot, score=emperiums(g, tot), emperiums=sum(r["emperiums"] for r in res) / len(res), dps=tot / T, runs=res)
