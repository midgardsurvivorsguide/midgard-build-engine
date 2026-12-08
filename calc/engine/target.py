"""The one target of a fight (Emperium or a standing MVP): HP, debuffs, marks and DoT pools, shared by every damage source.

festival.py (basic attack, Heal/Envenom/Holy Light procs, Lex, Signum) and caster.py (skills, procs, pets, summons) both hit this
object, so everything the game keeps on the enemy exists once and dies with it: a new Emperium starts clean.

Mirrors main.gd::damage_enemy for a lone boss, in the game's order:
  again mults (applied to direct hits and again on each DoT tick): Vengeance, Agony, poison corrode, Full Strip EX, acid_frail
  (Meltdown / pet frail / Acid Terror share one value: the highest, until it runs out), Signum (x2 on undead / shadow);
  element table, boss status mark (Status Combo), weak_bonus, Spider Web, Judgment (element holy), Ymir;
  Lex Aeterna (only source "skill", spends the mark), Lich's Bone Wand Coma (every hit, DoTs too), then HP (overkill is lost).
  After the hit: a holy hit adds one Judgment (JUDGMENT_RATE per second, gone after JUDGMENT_FADE without a holy hit).
dots.gd: one burn pool (the biggest ignition is the main tag, one rest tag), one blood pool (a burst belongs to the last cut),
  one poison (main.gd::apply_poison keeps the strongest dose). The tick uses the tag's own damage multiplier.
"""


def el_mult(g, att, tgt):
    """main.gd::damage_enemy el_mult: ELEMENT_TABLE[attack element][target element index in ELEMENT_ORDER]."""
    row = g.G["ELEMENT_TABLE"].get(att or "neutral") or g.G["ELEMENT_TABLE"]["neutral"]
    return float(row[g.G["ELEMENT_ORDER"].index(tgt or "neutral")])


class Target:
    def __init__(self, g, st, base, grow, tel="neutral", ymir=None, dmul=1.0):
        K = self.K = g.K; G = g.G
        self.g, self.st, self.tel, self.BASE, self.GROW = g, st, tel, base, grow
        self.ymir = ymir
        fx = self.fx = st.get("effects", {})
        self.nc = st["dmg_mult"] * st["vs"] * dmul                  # DoT without crit and without the kind multiplier
        self.critf = st["critf"]
        self.undead = tel in ("undead", "shadow")
        self.sig_f = st["signum"] * (K["SIGNUM_UNDEAD"] if self.undead and "SIGNUM_UNDEAD" in K else 1.0)
        self.gos_f = 0.2 * (K["SIGNUM_UNDEAD"] if self.undead and "SIGNUM_UNDEAD" in K else 1.0)
        self.vs_undead = 1 + fx.get("vs_undead", 0.0) if self.undead else 1.0        # direct hits only (not on DoT ticks)
        self.weak = fx.get("weak_bonus", 0.0)
        self.amp = st["poison_amp"]; self.cap = st["poison_cap"]
        # main.gd::forge_heat: every basic / skill hit (not the forge blast) heats the forge, at most once per FORGE_HIT_GAP
        self.forge_gap = K.get("FORGE_HIT_GAP", 0.12) if st.get("forge_on") else None; self.forge_t = -1e9
        self.forge_gain = {"basic": 0, "skill": 0}
        self.most = st["judgment"]; self.judg_gap = 1.0 / K["JUDGMENT_RATE"]
        self.agony = G["PACTS"]["agony"]["per_ill"] if "agony" in st["pacts"] else 0
        self.ven_per = G["PACTS"]["vengeance"]["vengeance"]["per"]
        self.ven = 0
        self.p_top = K["POISON_GROW_MAX"] * (1 + K["POISON_GROW_PER_CAP"] * fx.get("poison_cap", 0))
        self.p_growth = K["POISON_GROWTH"] + fx.get("poison_growth", 0)
        self.p_pow = 1 + fx.get("poison_dmg", 0)
        self.p_doses = 1 + int(fx.get("poison_stack", 0))
        self.b_at = max(1, K["BLEED_BURST_AT"] - int(fx.get("bleed_at", 0)))
        self.b_pow = 1 + fx.get("bleed_power", 0); self.b_dmg = 1 + fx.get("bleed_dmg", 0)
        self.f_len = K["BURN_TIME"] * (1 + fx.get("burn_time", 0)); self.f_pow = 1 + fx.get("burn_power", 0)
        self.f_start = int(fx.get("burn_heat_start", 0))
        self.crowd = 1 + min(K["BURN_CROWD_MAX"], K["BURN_CROWD"])          # one burning target
        self.SCOMBO = G.get("STATUS_COMBO", {}); self.SEL = G.get("STATUS_ELEMENT", {})
        try: we = G["WEB_ELEMENTS"]
        except KeyError: we = K["WEB_ELEMENTS"]
        self.WEB_EL = set(we); self.web_x = K["WEB_FIRE"]
        self.coma_x = K.get("U_COMA_BOSS_MULT", 2.0)
        self._el = {}
        self.after = None                        # caster.py: Uniques.after_damage / Legends.after_hit, after every hit that is not a DoT tick
        self.loot_n, self.loot_until, self.loot_per = 0, -1.0, 0.0        # thief_arts.gd Drop charges (the hero's, not reset by a break)
        self.fear_dot = False                    # thief_arts.gd::hit_mult: a Stalker's DoTs (source "poison") x (1 + fear_vuln)
        self.gloom = K.get("U_GLOOM_BOSS", 0.0)
        self.gallop = 1 + st.get("gallop", 0.0)   # Sleipnir (main.gd: amount x (1 + gallop_bonus), every hit and DoT tick)
        self.might_until, self.might = -1.0, 1.0  # Gospel's might verse: the hero's damage sum
        self.sun_until, self.sun = -1.0, 1.0      # The Sun (Tarot): the hero's damage, not the target's
        self.parts, self.k, self.banked = {}, 0, 0.0
        self.first_death = None; self.dead_at = -1.0
        self.sig_on = False
        self.spawn(0.0)

    # ---- life
    def spawn(self, now):
        """A new target: full HP of the k-th Emperium and nothing of the old one's debuffs."""
        self.hp = self.BASE * self.GROW ** self.k; self.alive = True
        self.sig_on = False
        self.lex = 0.0; self.lex_mult = 1.0
        self.judg = 0; self.judg_at = -9.0; self.judg_seen = -99.0
        self.touch_next = now
        self.gos_until = -1.0                    # Gospel's frail verse (main.gd::signum_crucis 0.2, 4 s)
        self.acid = 0.0; self.acid_until = -1.0
        self.strip = 0.0; self.strip_until = -1.0
        self.fear = 0.0; self.fear_until = -1.0  # Intimidate (enemy.gd fear_vuln / fear_until), set by caster.py's Back Stab
        self.poison = 0; self.p_end = -1.0; self.p_tick = now + 0.5; self.p_dps = 0.0; self.p_kind = 1.0; self.p_eff = 0.0
        self.blood = 0.0; self.bstk = 0.0; self.b_end = -1.0; self.b_kind = 1.0; self.b_row = "bleed"
        self.f_pool = 0.0; self.f_end = -1.0; self.f_tick = 0.0; self.heat = 0; self.heat_at = 0.0; self.heat_from = 0.0
        self.f_top = 0.0; self.f_main = ("burn", 1.0); self.f_rest = None
        self.web_until = -1.0; self.bmark = ""; self.bmark_until = -1.0
        self.coma_until = -1.0; self.coma_ready = 0.0
        self.notes, self.note_until, self.note_next = 0, -1.0, -1.0      # Musical Strike's notes (encore.gd)
        self.night_until = -1.0                  # Dark Rune (u_gloom)
        self.track_until = -1.0                  # Crimson Bolt (lg_track)
        self.bound_until = -1.0                  # Eswoo (lg_soul_chain)
        self.taunt_until, self.taunt_vuln = -1.0, 0.0      # Provoke (Enemy.taunt)

    def _die(self, now):
        self.banked += self.BASE * self.GROW ** self.k; self.k += 1; self.alive = False; self.dead_at = now
        if self.first_death is None: self.first_death = now

    def total(self):
        return self.banked + (self.BASE * self.GROW ** self.k - self.hp if self.alive else 0)

    # ---- multipliers
    def acid_on(self, now, frail, time):
        """acid_frail = max while it lasts (main.gd::_core_melt, _pet_hit, skills.gd::acid_hit)."""
        self.acid = max(self.acid if self.acid_until > now else 0.0, frail); self.acid_until = max(self.acid_until, now + time)

    def situ(self, now):
        """The part of damage_enemy that goes into `again`: on direct hits and again on each DoT tick."""
        m = 1.0
        if self.sig_on or self.gos_until > now: m *= 1 + max(self.sig_f if self.sig_on else 0.0, self.gos_f if self.gos_until > now else 0.0)
        if self.acid_until > now: m *= 1 + self.acid
        poisoned = self.poison and self.p_end > now
        if poisoned: m *= 1 + self.K["POISON_CORRODE"] * self.poison * (1 + self.amp)
        if self.agony: m *= 1 + self.agony * ((1 if poisoned else 0) + (1 if self.bstk > 0 else 0) + (1 if self.f_end > now else 0))
        if self.ven: m *= 1 + self.ven_per * self.ven
        if self.strip_until > now: m *= 1 + self.strip
        if self.night_until > now: m *= 1 + self.gloom
        if self.loot_per and self.loot_until > now: m *= 1 + self.loot_per * self.loot_n
        return m

    def strip_on(self, now, dur, taken):
        """thief_arts.gd::strip"""
        self.strip = max(taken, self.strip) if self.strip_until > now else taken; self.strip_until = max(now + dur, self.strip_until)

    def loot_add(self, now, n, cap, time):
        """thief_arts.gd::add_loot"""
        self.loot_n = min(cap, (self.loot_n if self.loot_until > now else 0) + n); self.loot_until = now + time

    def el(self, e):
        x = self._el.get(e)
        if x is None: x = self._el[e] = el_mult(self.g, e, self.tel)
        return x

    def element(self, now, e):
        """(element mult with boss mark and web, weak_bonus mult, Status Combo share of the hit)."""
        em = own = self.el(e); share = 0.0; weak = 1.0
        combo = self.bmark and self.bmark_until > now and self.SCOMBO.get(self.bmark, "") == e
        if combo:
            em = max(em, el_mult(self.g, e, self.SEL[self.bmark]))
            if em > max(0.0, own) + 0.01: share = 1 - max(0.0, own) / em
        if self.weak > 0 and (own > 1.01 or combo): weak = 1 + self.weak
        if self.web_until > now and em > 0 and e in self.WEB_EL: em *= self.web_x
        return em, weak, share

    def holy_mult(self, now, e):
        if e == "holy" and self.judg and now - self.judg_seen < self.K["JUDGMENT_FADE"]: return 1 + self.K["JUDGMENT_PER"] * self.judg
        return 1.0

    def judge(self, now, n=0):
        """main.gd::_judge: one mark per holy hit at most JUDGMENT_RATE per second; n > 0 = a pet's `judge` (no rate limit)."""
        if not self.most: return
        if now - self.judg_seen >= self.K["JUDGMENT_FADE"]: self.judg = 0
        self.judg_seen = now
        if n: self.judg = min(self.most, self.judg + n); self.judg_at = now
        elif self.judg < self.most and now - self.judg_at >= self.judg_gap: self.judg += 1; self.judg_at = now

    # ---- damage
    def hit(self, now, amount, e, row, source):
        """amount: everything but the target's part (vs_boss etc. in st["vs"] included). source: basic / skill / dot."""
        if not self.alive or amount <= 0: return 0.0
        em, weak, share = self.element(now, e)
        if em <= 0: return 0.0
        a = amount * self.situ(now) * em * weak * self.holy_mult(now, e)
        if self.vs_undead != 1.0 and source != "dot": a *= self.vs_undead
        if self.ymir is not None: a *= self.ymir(now)
        if self.sun_until > now: a *= self.sun
        if self.might_until > now: a *= self.might
        a *= self.gallop
        if self.taunt_until > now: a *= 1 + self.taunt_vuln          # main.gd: `vuln`, on every hit and DoT tick
        if source == "dot" and self.fear_dot and self.fear_until > now: a *= 1 + self.fear   # thief_arts.gd::hit_mult (Stalker only)
        lex = coma = 0.0
        if source == "skill" and self.lex > now:
            lex = a * (self.lex_mult - 1); a *= self.lex_mult; self.lex = 0.0
        if self.coma_until > now: coma = a * (self.coma_x - 1); a *= self.coma_x
        dealt = min(a, self.hp); self.hp -= dealt
        # damage meter (main.gd::_core_meter): the Lex and Coma extras and the Status Combo share have their own rows
        landed = dealt / a; P = self.parts; rest = dealt
        if lex or coma or share:
            lexed = min(lex * landed, dealt); comaed = min(coma * landed, dealt - lexed); rest = dealt - lexed - comaed
            if lexed: P["lex"] = P.get("lex", 0.0) + lexed
            if comaed: P["u_coma"] = P.get("u_coma", 0.0) + comaed
            if share and source != "dot":
                P["status_combo"] = P.get("status_combo", 0.0) + rest * share; rest *= 1 - share
        P[row] = P.get(row, 0.0) + rest
        if self.forge_gap is not None and source in ("basic", "skill") and row != "forge_blast" and now - self.forge_t >= self.forge_gap - 1e-9:
            self.forge_t = now; self.forge_gain[source] += 1
        if self.hp <= 0: self._die(now)
        elif e == "holy" and self.most and source != "dot": self.judge(now)
        if self.after is not None and source != "dot": self.after(now, e, row, source, a)
        return dealt

    def flat(self, now, amount, row):
        """uniques.gd::_flat_hit: straight to the HP, no multiplier, no hook."""
        if not self.alive or amount <= 0: return 0.0
        dealt = min(amount, self.hp); self.hp -= dealt
        self.parts[row] = self.parts.get(row, 0.0) + dealt
        if self.hp <= 0: self._die(now)
        return dealt

    # ---- poison
    def poison_on(self, now, dps, kind, dur, doses):
        """main.gd::apply_poison on a lone target."""
        if dps <= 0 or not self.alive or doses <= 0: return
        on = self.p_end > now
        n = doses * self.p_doses
        self.poison = min(self.cap, self.poison + n) if on else min(self.cap, n)
        eff = dps * kind
        if not on or eff >= self.p_eff: self.p_dps, self.p_kind, self.p_eff = dps, kind, eff
        self.p_end = max(self.p_end, now + dur)

    def poisoned(self, now):
        return self.alive and self.p_end > now and self.poison > 0

    def poison_hit(self, now, ticks, top, flat=None, row="poison"):
        """main.gd::_poison_hit (0.2.10: flat = POISON_FLAT on ticks, POISON_BURST_FLAT on bursts)."""
        stk = min(top, self.p_top, self.p_growth ** max(0.0, self.poison - 1))
        f = self.K["POISON_FLAT"] if flat is None else flat
        self.hit(now, self.p_dps * f * 0.5 * stk * ticks * self.p_pow * self.p_kind * self.nc, "poison", row, "dot")

    def poison_burst(self, now, ticks, row="poison"):
        self.poison_hit(now, ticks, self.K["POISON_BURST_GROW_MAX"], self.K.get("POISON_BURST_FLAT", self.K["POISON_FLAT"]), row)

    # ---- bleed
    def bleed_on(self, now, base, stacks, kind, row="bleed"):
        self.blood += base * self.K["BLEED_STORE"] * stacks * self.b_pow
        self.bstk += stacks; self.b_end = now + self.K["BLEED_TIME"]; self.b_kind = kind; self.b_row = row

    def bleed_full(self):
        return self.bstk >= self.b_at - 1e-9

    def burst(self, now):
        dmg = self.blood * self.K["BLEED_BURST_MULT"] * self.b_dmg
        self.blood = 0.0; self.bstk = 0.0; self.b_end = -1.0
        self.hit(now, dmg * self.b_kind * self.nc * self.critf, "neutral", self.b_row, "dot")

    # ---- burn
    def heat_gap(self, now):
        gp = self.K["BURN_HEAT_EVERY"] + self.K["BURN_HEAT_EVERY_PER"] * self.heat
        return gp * (self.K["WEB_HEAT_EVERY"] if self.web_until > now else 1.0)

    def burn_add(self, base, magic=0.0, long=1.0, power=None):
        """(pool this ignition adds, how long it burns)."""
        t = self.f_len * long
        return base * self.K["BURN_IGNITE"] * (1 + self.K["BURN_MAGIC"] * magic) * (self.f_pow if power is None else power) * t / self.K["BURN_TIME"], t

    def burn_on(self, now, add, dur, row, kind, rnd):
        """dots.gd::burn_on. rnd: random() for the rest tag (the biggest ignition keeps the main tag)."""
        if add <= 0: return
        K = self.K
        lit = self.f_end > now
        if not lit:
            self.f_pool = 0.0; self.heat = self.f_start; self.f_top = 0.0; self.f_rest = None
            self.heat_at = now + self.heat_gap(now); self.heat_from = now; self.f_tick = now + 0.5
        elif now >= self.heat_at:
            self.heat += 1; self.heat_at = now + self.heat_gap(now); self.heat_from = now
        else:
            gp = self.heat_gap(now)
            self.heat_at = max(self.heat_from + gp / K["BURN_HEAT_HASTE"], self.heat_at - gp * K["BURN_HEAT_PUSH"])
        top = self.f_top; rest = max(0.0, self.f_pool - top) if lit else 0.0
        tag = (row, kind)
        if add >= top:
            if lit and self.f_main[0] != row and top > 0 and rnd() < top / (top + rest): self.f_rest = self.f_main
            self.f_top = add; self.f_main = tag
        elif rnd() < add / (rest + add): self.f_rest = tag
        self.f_pool += add; self.f_end = max(self.f_end, now + dur)

    def _burn_tick(self, at):
        rest = self.f_end - at
        share = min(1.0, 0.5 / max(0.5, rest + 0.5))
        part = self.f_pool * share; self.f_pool -= part
        top_part = min(part, self.f_top * share); self.f_top -= top_part
        self.f_tick = at + 0.5
        hot = (1 + self.K["BURN_HEAT"] * self.heat) * self.crowd * self.nc
        if self.f_rest is None or self.f_rest[0] == self.f_main[0] or part - top_part <= 0:
            self.hit(at, part * hot * self.f_main[1], "fire", self.f_main[0], "dot")
        else:
            r = self.f_rest
            self.hit(at, top_part * hot * self.f_main[1], "fire", self.f_main[0], "dot")
            self.hit(at, (part - top_part) * hot * r[1], "fire", r[0], "dot")
        if rest <= 1e-9: self.f_pool = 0.0; self.f_end = -1.0; self.f_top = 0.0

    # ---- clock of the DoTs
    def next_dot(self):
        """(time, kind) of the next poison tick (0), burn tick (1) or blood burst by time (2); None when there is none."""
        if not self.alive: return None
        best = None
        if self.poison > 0 and self.p_end >= self.p_tick: best = (self.p_tick, 0)
        if self.f_pool > 0 and self.f_end > -1:
            x = (min(self.f_tick, self.f_end), 1)
            if best is None or x < best: best = x
        if self.bstk > 0:
            x = (self.b_end, 2)
            if best is None or x < best: best = x
        return best

    def run_dot(self, ev):
        at, kind = ev
        if kind == 0:
            self.p_tick += 0.5; self.poison_hit(at, 1.0, 1e9)
        elif kind == 2: self.burst(at)
        else: self._burn_tick(at)
