"""Uniques (u_*) and legendary powers (lg_*) on one standing target, run by caster.py on the fight's event heap.

Mirrors uniques.gd, legends.gd and their call sites (0.2.15), each power in the hook where the game runs it:
  before the hit   Uniques.damage_mult / tiger_mult, Legends.damage_mult       -> mult()      (direct hits only; it stays in the DoT base)
  after the hit    Uniques.after_damage, Legends.after_hit                     -> after()     (Target.after, every hit that is not a DoT tick)
  on basic hit     Uniques.on_basic_hit                                        -> blow()
  on swing         Uniques.overload_swing                                      -> swing()
  after a cast     Uniques.after_cast (the hero's own skills on their cooldown) -> cast()
  when touched     Uniques.after_hurt                                          -> touch()
  every frame      Uniques.tick                                                -> timers pushed by start()
  on kill          Legends.on_kill                                             -> killed()
The flat hits (uniques.gd::_flat_hit: u_overload, u_excalibur) skip every multiplier: Target.flat().

What never happens on the Emperium, by the game code:
  - its touch is `touch` damage: player.gd::_take_damage skips dodge, block, parry, Uniques.hurt and the Bulwark gain for it (lg_masamune,
    lg_muramasa, u_aegis, u_turtle, u_goldbug give no hit); after_hurt (u_tiger) does run;
  - main.gd::_kill returns early on a festival enemy: no Uniques.on_kill (u_reaper souls, u_bone skeletons), no plague death (u_flies brood);
    Legends.on_kill runs (it is called by damage_enemy);
  - uniques.gd::_bone_boss skips enemies with meta festival; a boss is never stunned by Carrot Beat; Flying Side Kick needs distance.
Assumptions (the player's choices): R is pressed when the shot breaks the Emperium, and once more just before the time ends (Railgun, Excalibur);
Imperial Guard is pressed at every level (best damage per charge). Every charge starts the fight at zero. Timers that run during the
preparation start at a random phase; Dark Rune (ready after 4 s) starts with the fight."""
import math

# festival.py rows that are card/item procs (main.gd tag "proc:<skill>")
PROC_ROWS = {"heal", "heal_hit", "envenom", "holy_light"}
RADIUS = 0.7; GAP = 0.5          # MONSTERS.item_emperium.radius, standing distance (caster.MELEE_GAP)


def bank_mult(g, bank):
    """game_data.gd::bank_mult"""
    K = g.K
    return 1 + min(K["BANK_POWER_MAX"], K["BANK_POWER"] * max(0.0, math.log10(max(1.0, bank) / K["MERCHANT_BANK_FROM"])))


def zeny_mult(g, st, sid, lv):
    """skills.gd::_zeny_mult in the Festival: main.gd::start_run leaves run_zeny at 0 and the build does not bring it, so a skill that costs
    zeny is always short of it (MAMMONITE_BROKE) and zeny_power is x1; bank_power and Golden Axe use the zeny saved in the account."""
    from .stats import skill_value as sv
    s, fx, K = g.G["SKILLS"][sid], st["effects"], g.K
    m = 1.0; bank = float(st.get("bank", 0.0))
    if "MERCHANT_BANK_FROM" not in K: return 1.0
    if "lg_mammon" in fx and sid.startswith("mammonite"): m = bank_mult(g, bank)
    elif "zeny_cost" in s:
        if round(sv(g, sid, "zeny_cost", lv) * max(0.0, 1 - fx.get("zeny_discount", 0.0))) > 0: m = K["MAMMONITE_BROKE"]
    if s.get("bank_power"): m *= bank_mult(g, bank)
    return m


def double_hits(g, fx):
    """player.gd::double_hits: expected extra hits, with Sucsamad's chain (each one has lg_chain_double to bring another, at most 9)."""
    c = max(0.0, fx.get("double", 0.0)); p = fx.get("lg_chain_double", 0.0); top = int(g.K.get("player.DOUBLE_MAX_HITS", 9))
    if p <= 0: return min(top, c)
    n = int(c); e = lambda k: 0.0 if k <= 0 else min(top, k) + sum(p ** j for j in range(1, top - k + 1))
    return (1 - (c - n)) * e(n) + (c - n) * e(n + 1)


class Uniques:
    def __init__(self, g, st, b, tg, T, rng, push, hit, burn_on, cast_hits, aux, own_swings=False):
        """push(t, fn): call fn(t) at t. hit(t, base, element, tag, magic): main.gd::damage_enemy. aux: list of (skill, period) of the
        hero's skills that deal no damage and are recast (they also call after_cast)."""
        K, fx = g.K, st["effects"]
        self.g, self.st, self.tg, self.T, self.rng, self.push, self.hit, self.burn_on = g, st, tg, T, rng, push, hit, burn_on
        self.fx, self.K = fx, K
        self.on = any(k.startswith(("u_", "lg_")) for k in fx) and "U_BASE" in K
        self.base = K["U_BASE"] if "U_BASE" in K else 0.0
        self.sam = math.sqrt(st.get("area_mult", 1.0))
        self.plants = []
        if not self.on: return
        self.cast_hits = cast_hits
        self.crit = min(1.0, st["crit"])
        # ---- before the hit
        self.orc = min(K.get("U_ORC_MAX", 0.0), fx["u_orc"]) if "u_orc" in fx else 0.0         # one enemy in U_ORC_RADIUS
        self.tiger = 0; self.tiger_at = -9.0; self.tiger_cd = -9.0; self.tiger_gain = 0
        self.bash_n = float(st.get("bash_kills", 0))
        # ---- counters
        self.scythe_n = self.souls = 0
        self.quake_n = self.rage = 0
        self.blood_cd = self.owl_cd = self.queen_cd = self.freeze_cd = self.shat_cd = -9.0
        self.owl_held = 0; self.queen = 0; self.queen_until = -1.0
        self.heat = 0; self.heat_gap = -9.0; self.fury_until = -1.0
        self.gift_cd = self.bishop_cd = -9.0
        self.v3 = "U_SPEED_REF" in K                                     # 0.3 uniques (quicker timers, legs, Ifrit, Maya queen...)
        self.legs = []; self.rise_at = -9.0                              # Kraken legs (0.3)
        self.q_strikes = 0; self.q_ext = self.q_acc = 0.0                # Queen storm (0.3: wind hits extend it)
        self.ifrit_n = 0; self.ifrit_gap = -9.0; self.fury_from = -1.0  # Ifrit (0.3)
        self.bites = 0; self.mqueen_at = -9.0; self.macid = 0.0          # Maya queen and acid (0.3)
        self.held = {}; self.kl_at = self.sl_at = -9.0; self.awake = False   # Metal Bow / Crimson Huuma / Great Talisman (0.3)
        # ---- cannons
        self.gun = next((n for k, n in (("u_excalibur", "excal"), ("u_overload", "rail"), ("u_bulwark", "bulwark"), ("u_kiel", "kiel"),
                                        ("u_seals", "seals"), ("u_spirits", "spirits")) if k in fx), "")          # uniques.gd::cannon
        self.ov_t = 0.0; self.ov_gap = -9.0; self.energy = 0.0; self.bare = 0.0; self.peaks = {}; self.ex_at = -9.0
        tab = {"excal": ("U_EX_STAGE_CASTS", "U_EX_MULT"), "rail": ("U_OV_STAGE_SWINGS", "U_OV_MULT"), "bulwark": ("U_BW_STAGE_STEPS", "U_BW_MULT"),
               "kiel": ("U_KL_STAGE_HITS", "U_KL_MULT"), "seals": ("U_SL_STAGE_HITS", "U_SL_MULT"), "spirits": ("U_SL_STAGE_HITS", "U_SL_MULT")}
        self.steps, self.mults = [list(g.G[k]) for k in tab[self.gun]] if self.gun else ([], [])
        self.start(aux)

    # ---------------------------------------------------------------- timers (Uniques.tick)
    def every(self, first, gap, fn):
        def run(t):
            fn(t); self.push(t + gap, run)
        self.push(first, run)

    def start(self, aux):
        K, fx, rng, U = self.K, self.fx, self.rng, self.base
        ph = lambda gap: rng.random() * gap
        if "u_flies" in fx:                                              # _tick_flies: every fly stings (the Emperium's death is no plague death)
            n = int(fx["u_flies"])
            self.every(ph(K["U_FLY_EVERY"]), K["U_FLY_EVERY"], lambda t: [self.hit(t, U * K["U_FLY_DMG"], "wind", "u_flies", False) for _ in range(n)])
        if "u_maya" in fx: self.every(ph(K["U_MAYA_EVERY"]), K["U_MAYA_EVERY"], self.maya)
        if "u_bishop" in fx:
            def pray(t):
                self.bishop_cd = -9.0; self.heal(t, self.st["max_hp"] * K["U_BISHOP_PRAYER_HEAL"])
            self.every(ph(K["U_BISHOP_PRAYER"]), K["U_BISHOP_PRAYER"], pray)
        if "u_gift" in fx:                                               # 0.3: the period shrinks with cooldown reduction
            gap = K["U_GIFT_EVERY"] * (min(1.0, max(K["U_SPEED_FLOOR"], self.st["cd_mult"]())) if self.v3 else 1.0)
            self.every(ph(gap), gap, self.gifts)
        if "u_bone" in fx and self.v3:                                   # 0.3: _bone_boss no longer skips the festival enemy
            self.every(ph(K["U_BONE_GENERAL_EVERY"]), K["U_BONE_GENERAL_EVERY"], self.general)
        if "u_kraken" in fx:
            def kraken(t):
                self.skill(t, "kraken_huuma", "u_kraken")
                if self.tg.alive and self.v3: self.leg(t)
                self.push(t + (self.quicker(float(fx["u_kraken"])) if self.tg.alive else 0.3), kraken)
            self.push(ph(0.3), kraken)
        if "u_clones" in fx:
            self.bag = []
            self.push(ph(0.5), self.clone)
        if "u_gloom" in fx:                                              # _tick_night: ready when the fight starts
            self.night_from = -1e9
            def night(t):
                if not self.tg.alive: self.push(t + 0.05, night); return
                self.night_from = t; self.pulse(t + 1 / 60); self.push(t + K["U_GLOOM_EVERY"], night)
            self.push(0.0, night)
        if self.gun == "bulwark":
            self.every(0.0, 0.05, self.bulwark)
        if self.gun in ("excal", "rail"):
            self.push(max(0.0, self.T - (K["U_EX_WINDUP"] if self.gun == "excal" else K["U_OV_WINDUP"]) - 1 / 60), lambda t: self.fire(t, True))
        if self.gun in ("kiel", "seals", "spirits"):                     # the last bomb / seal / spirit lands ~1.5 s after R
            self.push(max(0.0, self.T - 1.6), lambda t: self.fire(t, True))
        if self.cast_needed():                                           # skills without damage that the hero recasts (buffs, Signum...)
            for sid, per in aux: self.every(0.0, per, lambda t, s=sid: self.cast(t, s))

    def cast_needed(self):
        return any(k in self.fx for k in ("u_volcano", "u_excalibur", "u_gift", "u_spirits"))

    def quicker(self, base):
        """uniques.gd::quicker (0.3): base x clamp(attack_delay / U_SPEED_REF, U_SPEED_FLOOR, 1)."""
        K = self.K
        return base * min(1.0, max(K["U_SPEED_FLOOR"], self.st["delay"] / K["U_SPEED_REF"])) if self.v3 else base

    def pulse(self, t):
        if t >= self.night_from + self.K["U_GLOOM_TIME"]: return
        self.tg.night_until = max(self.tg.night_until, t + 0.45)
        self.push(t + 0.3, self.pulse)

    # ---------------------------------------------------------------- before the hit
    def mult(self, t, tag):
        if not self.on: return 1.0
        m = 1 + self.orc
        if self.tiger and t < self.tiger_at + self.K["U_TIGER_FURY_TIME"] * self.st["duration_mult"]: m *= 1 + self.K["U_TIGER_FURY_DMG"] * self.tiger
        if "lg_track" in self.fx and self.tg.track_until > t: m *= 1 + self.fx["lg_track"]
        if "lg_bash" in self.fx and tag.replace("proc:", "", 1).startswith("bash"):
            m *= 1 + (max(0.0, self.bash_n) / self.K["LG_BASH_AT"]) ** self.K["LG_BASH_POW"]
        if "lg_soul_chain" in self.fx and self.tg.bound_until > t and tag in self.K["soul_linker.SPIRIT_TAGS"]: m *= 1 + self.fx["lg_soul_chain"]
        return m

    def killed(self, tag):
        """Legends.on_kill (Mysteltainn)."""
        if self.on and "lg_bash" in self.fx and tag.replace("proc:", "", 1).startswith("bash"): self.bash_n += 1

    # ---------------------------------------------------------------- on basic hit
    def blow(self, t):
        """Uniques.on_basic_hit, once per landed blow (the Scythe and the Axe count it even when it broke the target)."""
        if not self.on: return
        K, fx, U = self.K, self.fx, self.base
        if "u_scythe" in fx:
            self.scythe_n += 1
            if self.scythe_n >= int(fx["u_scythe"]): self.scythe_n = 0; self.scythe(t)
        if "u_quake" in fx:
            self.quake_n += 1
            if self.quake_n >= int(fx["u_quake"]): self.quake_n = 0; self.quake(t)
        if not self.tg.alive: return
        if "u_moon" in fx and self.rng.random() < fx["u_moon"]: self.hit(t, U * K["U_MOON_DMG"], "holy", "u_moon", False)

    def scythe(self, t):
        """uniques.gd::_scythe / _blood_moon (source basic, shadow)."""
        K = self.K
        dmg = self.base * K["U_SCYTHE_DMG"] * (1 + K["U_SCYTHE_SOUL_DMG"] * self.souls)
        if self.souls >= K["U_SCYTHE_SOULS"]:                        # 0.3: spends U_SCYTHE_SOULS, keeps the rest
            self.souls = self.souls - K["U_SCYTHE_SOULS"] if "U_SCYTHE_SOULS_MAX" in K else 0
            for i in range(3): self.push(t + K["U_SCYTHE_MOON_GAP"] * i, lambda x: self.hit(x, dmg * K["U_SCYTHE_MOON_K"], "shadow", "u_scythe", False))
            return
        if self.tg.alive:
            self.hit(t, dmg, "shadow", "u_scythe", False)
            self.souls = min(K.get("U_SCYTHE_SOULS_MAX", K["U_SCYTHE_SOULS"]), self.souls + K["U_SCYTHE_BOSS_SOULS"])

    def quake(self, t):
        """uniques.gd::_quake / _great_quake / _fissures (source basic). Stun never lands on a boss."""
        K, U = self.K, self.base
        self.rage += 1; great = self.rage >= K["U_QUAKE_RAGE"]
        if great: self.rage = 0
        k = K["U_QUAKE_GREAT_K"] if great else 1.0
        self.hit(t, U * K["U_QUAKE_DMG"] * k, "earth", "u_quake", False)
        n = K["U_QUAKE_GREAT_FISSURES"] if great else K["U_QUAKE_FISSURES"]
        length = K["U_QUAKE_FISSURE_LEN"] * (K["U_QUAKE_GREAT_R"] if great else 1.0) * self.sam
        dmg = U * K["U_QUAKE_FISSURE_DMG"] * (K["U_QUAKE_GREAT_K"] * 0.5 if great else 1.0)
        turn = self.rng.random() * 2 * math.pi; dist = RADIUS + GAP; reach = K["U_QUAKE_FISSURE_W"] + RADIUS
        for f in range(int(n)):
            a = turn + 2 * math.pi * f / n + self.rng.uniform(-0.2, 0.2)
            s = next((s for s in range(7) if math.hypot(math.cos(a) * length * (s + 1) / 7 - dist, math.sin(a) * length * (s + 1) / 7) <= reach), None)
            if s is None: continue

            def land(x):
                self.hit(x, dmg, "fire" if great else "earth", "u_quake", False)
                if great and self.tg.alive: self.burn_on(x, U * K["U_QUAKE_LAVA_BURN"] * K["BURN_ONCE"], "u_quake")
            self.push(t + 0.05 * (s + 1), land)

    # ---------------------------------------------------------------- after the hit (Uniques.after_damage, Legends.after_hit)
    def after(self, t, el, tag, source, amount):
        fx, K, rng, tg = self.fx, self.K, self.rng, self.tg
        if "lg_track" in fx and tag.startswith("tracking") and tg.alive: tg.track_until = t + K["LG_TRACK_TIME"]
        if "u_shatter" in fx and tag != "u_shatter" and tg.alive: self.ice(t, el)
        if self.gun == "rail" and source == "basic": self.energy += amount * float(fx["u_overload"]); self.fire(t)
        if self.gun == "excal" and source == "skill" and not tag.startswith(("proc:", "u_")) and tag not in PROC_ROWS: self.peak(t, tag, amount)
        if self.gun == "kiel" and source in ("basic", "skill") and not tag.startswith(("proc:", "u_")) and tag not in PROC_ROWS and self.arrow(tag):
            self.peak(t, tag, amount, None, False)
            if t >= self.kl_at: self.kl_at = t + K["U_KL_GAP"]; self.ov_t += 1
            self.fire(t)
        if self.gun in ("seals", "spirits") and source == "skill" and not tag.startswith(("proc:", "u_")) and tag not in PROC_ROWS:
            self.peak(t, tag, amount, self.seal_of(tag, el) if self.gun == "seals" else self.spirit_of(tag), False)
            if t >= self.sl_at: self.sl_at = t + K["U_SL_GAP"]; self.ov_t += 1
            self.fire(t)
        if "u_blood" in fx and tag != "u_blood" and t >= self.blood_cd and rng.random() < self.crit:
            self.blood_cd = t + K["U_BLOOD_CD"]; self.blood(t)
        if "u_owl" in fx and source == "basic" and rng.random() < self.crit:
            if t < self.owl_cd: self.owl_held = min(K["U_OWL_HELD_MAX"], self.owl_held + 1)
            else: self.owl(t)
        if "u_queen" in fx and el == "wind" and tag != "u_queen": self.wind(t)

    def ice(self, t, el):
        """uniques.gd::_ice on a boss: the freeze leaves its boss mark (wind: Status Combo) and shatters, at most every U_SHATTER_BOSS_CD."""
        K, tg = self.K, self.tg
        if t < self.freeze_cd or self.rng.random() >= (K["U_SHATTER_WATER"] if el == "water" else K["U_SHATTER_FREEZE"]): return
        self.freeze_cd = t + K["U_SHATTER_GAP"]
        tg.bmark = "freeze"; tg.bmark_until = t + min(K["U_SHATTER_FREEZE_TIME"], K["STATUS_MAX_TIME"]) * 0.5
        if t >= self.shat_cd:
            self.shat_cd = t + K["U_SHATTER_BOSS_CD"]
            self.push(t, lambda x: self.hit(x, self.base * K["U_SHATTER_DMG"], "neutral", "u_shatter", False))

    def blood(self, t):
        K, U = self.K, self.base
        self.push(t, lambda x: self.hit(x, U * K["U_SPEAR_DMG"], "shadow", "u_blood", False))
        for i in range(int(K["U_BLOOD_TICKS"])): self.push(t + 0.5 * (i + 1), lambda x: self.hit(x, U * K["U_BLOOD_DMG"], "shadow", "u_blood", False))

    def owl(self, t):
        """A Jupitel Thunder (level 5) and U_OWL_LONE more at U_OWL_CHAIN_DMG on a lone target; crits held during the wait add U_OWL_HELD each."""
        from .stats import skill_value as sv
        K = self.K; held = 1 + K["U_OWL_HELD"] * self.owl_held
        self.owl_cd = t + K["U_OWL_CD"]; self.owl_held = 0
        if not self.tg.alive: return
        d = sv(self.g, "jupitel_thunder", "damage", 5) * held; n = int(sv(self.g, "jupitel_thunder", "hits", 5))
        fly = max(0.06, math.hypot(RADIUS + GAP, 1.1) / 34)
        for m in [1.0] + [K["U_OWL_CHAIN_DMG"]] * int(K["U_OWL_LONE"]):
            for k in range(n): self.push(t + fly + 0.075 * k, lambda x, v=d * m: self.hit(x, v, "wind", "u_owl", False))

    def wind(self, t):
        """uniques.gd::queen_wind / _tick_queen / _queen_strike (standing still: only the wind hits charge it). 0.3: during the storm every wind
        hit (at most one per 0.1 s) adds U_QUEEN_EXT_HIT s, up to U_QUEEN_EXT_MAX (a strike per U_QUEEN_TICK added), and a boss takes the strike
        again at x U_QUEEN_BOSS."""
        K = self.K
        if self.q_strikes > 0:
            if self.q_ext < K.get("U_QUEEN_EXT_MAX", 0.0) and t >= self.queen_cd:
                self.queen_cd = t + 0.1; self.q_ext += K["U_QUEEN_EXT_HIT"]; self.q_acc += K["U_QUEEN_EXT_HIT"]
                if self.q_acc >= K["U_QUEEN_TICK"] - 1e-9: self.q_acc -= K["U_QUEEN_TICK"]; self.q_strikes += 1
            return
        if t < self.queen_cd: return
        self.queen_cd = t + K["U_QUEEN_WIND_GAP"]; self.queen += 1
        if self.queen < K["U_QUEEN_CHARGE"]: return
        self.queen = 0; self.q_strikes = round(K["U_QUEEN_STORM"] / K["U_QUEEN_TICK"]); self.q_ext = self.q_acc = 0.0
        dmg = self.base * K["U_QUEEN_DMG"]; boss = K.get("U_QUEEN_BOSS", 0.0)

        def strike(x):
            if self.q_strikes <= 0: return
            self.q_strikes -= 1
            self.hit(x, dmg, "wind", "u_queen", False)
            if boss and self.tg.alive: self.hit(x, dmg * boss, "wind", "u_queen", False)
            if self.q_strikes > 0: self.push(x + K["U_QUEEN_TICK"], strike)
        strike(t)

    # ---------------------------------------------------------------- when touched
    def touch(self, t):
        if not self.on or "u_tiger" not in self.fx or t < self.tiger_cd: return
        K = self.K; self.tiger_cd = t + K["U_TIGER_CD"]
        up = self.tiger and t < self.tiger_at + K["U_TIGER_FURY_TIME"] * self.st["duration_mult"]
        self.tiger = min(K["U_TIGER_FURY_MAX"], (self.tiger if up else 0) + 1); self.tiger_at = t
        self.tiger_gain = self.tiger_gain + 1 if up else 1
        if self.tiger_gain % K["U_TIGER_ROAR_EVERY"] == 0: self.hit(t, self.base * K["U_TIGER_ROAR"], "neutral", "u_tiger", False)

    # ---------------------------------------------------------------- after a cast of the hero's own
    def cast(self, t, sid):
        if not self.on: return
        K, fx, U = self.K, self.fx, self.base
        if "u_volcano" in fx and t >= self.heat_gap:
            fury = t < self.fury_until
            self.heat_gap = t + K["U_VOLCANO_GAP"] * (K["U_VOLCANO_FURY_HEAT"] if fury else 1.0); self.heat += 1
            if self.heat >= int(fx["u_volcano"]):
                self.heat = 0
                if not fury:
                    self.fury_until = t + K["U_VOLCANO_FURY_TIME"]; self.on_fury(t)
                    if self.v3: self.fury_from = t; self.ifrit_n = 0; self.push(self.fury_until + 1 / 60 + 0.5, self.hellfire)
                self.hit(t, U * K["U_VOLCANO_DMG"], "fire", "u_volcano", False)
                if self.tg.alive: self.burn_on(t, U * K["U_VOLCANO_BURN"] * K["BURN_ONCE"], "u_volcano")
                for i in range(int(K["U_VOLCANO_TICKS"])):
                    self.push(t + 0.5 * (i + 1), lambda x: self.hit(x, U * K["U_VOLCANO_LAVA_DMG"], "fire", "u_volcano", False))
        if self.v3 and t > self.fury_from and t < self.fury_until and t >= self.ifrit_gap:   # uniques.gd::ifrit_cast (Ifrit comes the frame after)
            self.ifrit_gap = t + K["U_IFRIT_GAP"]; self.ifrit_n += 1

            def ball(x):
                self.hit(x, U * K["U_IFRIT_BALL"], "fire", "u_volcano", False)
                if self.tg.alive: self.burn_on(x, U * K["U_VOLCANO_BURN"] * K["BURN_ONCE"], "u_volcano")
            self.push(t + 0.3, ball)
        if self.gun == "spirits" and self.spirit_of(sid) == "ki_sul":       # uniques.gd::spirit_cast
            self.awake = True; self.held.setdefault("ki_sul", 0.0)
            if t >= self.sl_at: self.sl_at = t + K["U_SL_GAP"]; self.ov_t += 1
        if self.gun == "excal" and t >= self.ex_at:
            self.ex_at = t + K["U_EX_CAST_GAP"]; self.ov_t += 1; self.fire(t)
        if "u_gift" in fx and self.g.G["SKILLS"].get(sid, {}).get("type") in self.g.G["SUPPORT_TYPES"] and t >= self.gift_cd:
            self.gift_cd = t + K["U_GIFT_CD"]; self.gifts(t)

    def on_fury(self, t): pass                       # caster.py: shortens the cooldowns already running

    def cool(self, t, left):
        """How long a cooldown of `left` s takes from t (Ifrit's fury: Player.cut_cooldowns(delta x U_VOLCANO_HASTE) while it lasts)."""
        if not self.on or t >= self.fury_until: return left
        k = 1 + self.K["U_VOLCANO_HASTE"]; w = self.fury_until - t
        return left / k if left <= w * k else w + left - w * k

    def hellfire(self, t):
        """uniques.gd::_ifrit_hellfire when the fury ends: U_IFRIT_FINAL + U_IFRIT_FINAL_PER per fireball, and a double burn."""
        K, U = self.K, self.base
        self.hit(t, U * (K["U_IFRIT_FINAL"] + K["U_IFRIT_FINAL_PER"] * self.ifrit_n), "fire", "u_volcano", False)
        if self.tg.alive: self.burn_on(t, U * K["U_VOLCANO_BURN"] * 2.0 * K["BURN_ONCE"], "u_volcano")

    def gifts(self, t):
        K = self.K; dmg = self.base * K["U_GIFT_DMG"] * (self.st.get("support_dmg", self.st["support"]) if self.v3 else self.st["support"])
        for i in range(int(self.fx["u_gift"])): self.push(t + 0.08 * i + 0.45, lambda x: self.hit(x, dmg, "holy", "u_gift", False))

    # ---------------------------------------------------------------- heals (u_bishop)
    def heal(self, t, amount):
        """Player.heal -> Uniques.on_heal / _holy (every heal cast, also at full HP)."""
        if not self.on or "u_bishop" not in self.fx or t < self.bishop_cd: return
        K = self.K; self.bishop_cd = t + K["U_BISHOP_CD"]
        real = min(amount * (1 + K["VIT_HEAL"] * self.st["eff"]["vit"]), self.st["max_hp"] * K["U_BISHOP_HEAL_CAP"])
        self.hit(t, max(real * self.fx["u_bishop"], self.base * K["U_BISHOP_MIN"]) * (1.35 if self.tg.undead else 1.0), "holy", "u_bishop", False)

    def heal_cast(self, t, lv):
        """skills.gd "heal" on the hero: amount + max HP x amount x HEAL_HP_PCT."""
        from .stats import skill_value as sv
        a = sv(self.g, "heal", "amount", lv)
        self.heal(t, (a + self.st["max_hp"] * a * self.K["HEAL_HP_PCT"]) * (1 + self.fx.get("heal_power", 0.0)) * self.st["support"])

    # ---------------------------------------------------------------- summons and skills of the items
    def maya(self, t):
        K, U, st = self.K, self.base, self.st
        self.plants = [x for x in self.plants if x > t]
        if not self.tg.alive or len(self.plants) >= int(self.fx["u_maya"]): return
        end = t + K["U_MAYA_TIME"]; self.plants.append(end)
        dmg = U * K["U_MAYA_DMG"] * (1 + self.fx.get("summon_dmg", 0.0)) * K["SUMMON_POWER"] * st["summon_hits"]
        gap = (float(self.g.G["U_MAYA_RANK_TICK"][0]) if self.v3 else 0.8) * st["summon_aspd"]      # no kills: no eggs, rank 0

        def bite(x):
            if x >= end: return
            self.push(x + 0.1, self.maya_bite if self.v3 else lambda y: self.hit(y, dmg, "earth", "u_maya", False)); self.push(x + gap, bite)
        self.maya_dmg = dmg
        self.push(t + 0.3, bite)
        self.hit(t, U * K["U_MAYA_BURST"], "earth", "u_maya", False)

    def maya_bite(self, t):
        """summons.gd::_land -> uniques.gd::maya_bite (0.3): acid on the boss (+U_MAYA_ACID per bite, up to U_MAYA_ACID_CAP, U_MAYA_ACID_KEEP s)
        and Maya herself every U_MAYA_QUEEN_BITES bites (at most every U_MAYA_QUEEN_GAP s)."""
        K, tg = self.K, self.tg
        if not tg.alive: return
        self.hit(t, self.maya_dmg, "earth", "u_maya", False)
        if not tg.alive: return
        self.macid = min(K["U_MAYA_ACID_CAP"], (self.macid if tg.acid_until > t else 0.0) + K["U_MAYA_ACID"])
        tg.acid_on(t, self.macid, K["U_MAYA_ACID_KEEP"])
        self.bites += 1
        if self.bites >= K["U_MAYA_QUEEN_BITES"] and t >= self.mqueen_at:
            self.bites = 0; self.mqueen_at = t + K["U_MAYA_QUEEN_GAP"]
            q = self.base * K["U_MAYA_QUEEN"] * (1 + self.fx.get("summon_dmg", 0.0)) * K["SUMMON_POWER"]
            self.push(t + 0.35, lambda x: self.hit(x, q, "earth", "u_maya", False))

    def general(self, t):
        """uniques.gd::_bone_general (0.3): a Skeleton General next to the hero for U_BONE_GENERAL_TIME s, bites every 0.8 s."""
        K, st = self.K, self.st
        if not self.tg.alive: return
        end = t + K["U_BONE_GENERAL_TIME"]; gap = 0.8 * st["summon_aspd"]
        dmg = self.base * K["U_BONE_DMG"] * K["U_BONE_GENERAL_DMG"] * (1 + self.fx.get("summon_dmg", 0.0)) * K["SUMMON_POWER"] * st["summon_hits"]

        def bite(x):
            if x >= end: return
            self.push(x + 0.1, lambda y: self.hit(y, dmg, "shadow", "u_bone", False)); self.push(x + gap, bite)
        self.push(t + 0.3, bite)

    def leg(self, t):
        """uniques.gd::_kraken_leg_out / _tick_kraken / _kraken_rise (0.3): a leg by the boss after each throw (at most U_KR_LEGS, U_KR_LEG_TIME s),
        hitting every U_KR_LEG_EVERY s for U_KR_LEG_DMG x (1 + U_KR_HOLD per leg holding the boss); with U_KR_GRAB legs on it (every
        U_KR_RISE_GAP s) the held legs go and the Kraken rises: U_KR_CRUSH per leg."""
        K = self.K
        self.legs = [l for l in self.legs if l["end"] > t and l["on"]]
        if len(self.legs) >= K["U_KR_LEGS"]: return
        l = {"end": t + K["U_KR_LEG_TIME"], "on": True}; self.legs.append(l)

        def strike(x):
            if not l["on"] or x >= l["end"] or not self.tg.alive:
                l["on"] = l["on"] and x < l["end"]
                if l["on"] and not self.tg.alive: self.push(x + 0.2, strike)
                return
            held = [m for m in self.legs if m["on"] and m["end"] > x]
            self.hit(x, self.base * K["U_KR_LEG_DMG"] * (1 + K["U_KR_HOLD"] * len(held)), "water", "u_kraken", False)
            if len(held) >= K["U_KR_GRAB"] and x >= self.rise_at:
                self.rise_at = x + K["U_KR_RISE_GAP"]
                for m in held: m["on"] = False
                n = len(held)
                self.push(x + 0.45, lambda y: self.hit(y, self.base * K["U_KR_CRUSH"] * max(1, n), "water", "u_kraken", False))
                return
            self.push(x + K["U_KR_LEG_EVERY"], strike)
        self.push(t + 0.3, strike)

    def skill(self, t, sid, tag):
        self.cast_hits(t, sid, 5, tag)

    def clone(self, t):
        """uniques.gd tick u_clones: one skill of the bag twice, every u_clones s; Heal only as the last one (full HP: no damage); all six at once
        when the bag is empty."""
        K = self.K
        if not self.tg.alive: self.push(t + 0.5, self.clone); return
        if not self.bag: self.bag = list(K["U_CLONE_SKILLS"]); self.rng.shuffle(self.bag)
        sid = next((s for s in self.bag if s != "heal"), "heal"); self.bag.remove(sid)
        if sid != "heal":
            self.skill(t, sid, "u_clones"); self.push(t + K["U_CLONE_AGAIN"], lambda x: self.skill(x, sid, "u_clones"))
        if not self.bag:
            for s in K["U_CLONE_SKILLS"]:
                if s != "heal": self.skill(t, s, "u_clones")
        self.push(t + self.quicker(float(self.fx["u_clones"])), self.clone)

    # ---------------------------------------------------------------- cannons
    def stage(self):
        t, n = self.ov_t, 0
        for need in self.steps:
            if t < float(need): break
            t -= float(need); n += 1
        return n

    def swing(self, t):
        """Uniques.overload_swing: one charge per attack, at most one every U_OV_SWING_GAP."""
        if self.on and self.gun == "rail" and t >= self.ov_gap: self.ov_gap = t + self.K["U_OV_SWING_GAP"] - 1e-9; self.ov_t += 1

    def peak(self, t, tag, amount, key=None, fire=True):
        """The strongest hit of each skill in windows of U_EX_PEAK_WINDOW (crits and the 0.9-1.1 roll are drawn here: it is a maximum).
        key: the seal (element) or the spirit the hit feeds (Crimson Huuma / Great Talisman)."""
        K, st, rng = self.K, self.st, self.rng
        hit = amount / st["critf"] * rng.uniform(0.9, 1.1)
        if rng.random() < self.crit: hit *= st["crit_roll"](rng)
        pk = self.peaks.setdefault(tag, [t, 0.0, 0.0, key])
        if t - pk[0] >= K["U_EX_PEAK_WINDOW"]: self.bank(t); pk = self.peaks.setdefault(tag, [t, 0.0, 0.0, key])
        if hit > pk[1]: pk[1] = hit; pk[2] = hit / max(1.0, st["vs_core"] * self.tg.situ(t))
        if fire: self.fire(t)

    def bank(self, t, all_=False):
        """_ex_bank / _kl_bank / _sl_bank."""
        k = float(self.fx.get({"excal": "u_excalibur", "kiel": "u_kiel", "seals": "u_seals", "spirits": "u_spirits"}.get(self.gun, ""), 1.0))
        for tag in list(self.peaks):
            pk = self.peaks[tag]
            if all_ or t - pk[0] >= self.K["U_EX_PEAK_WINDOW"]:
                if self.gun in ("seals", "spirits"): self.held[pk[3]] = self.held.get(pk[3], 0.0) + pk[1] * k
                else: self.energy += pk[1] * k; self.bare += pk[2] * k
                del self.peaks[tag]
        if self.gun in ("seals", "spirits"): self.energy = sum(self.held.values())

    def arrow(self, tag):
        """main.gd::_arrow_tag: the basic attack, or a skill with uses_arrows."""
        if tag == "basic": return True
        s = self.g.G["SKILLS"].get(tag.split("@")[0].split(":")[-1])
        return bool(s and s.get("uses_arrows"))

    def seal_of(self, tag, el):
        """uniques.gd::seal_of: the hit's element when it is a seal, else the skill's seal (shadow by default)."""
        if el in self.K["U_SEALS"]: return el
        return str(self.g.G["U_SEAL_SKILLS"].get(tag.replace("proc:", "", 1).removesuffix("_x"), "shadow"))

    def spirit_of(self, tag):
        base = tag.replace("proc:", "", 1).removesuffix("_x"); sp = self.g.G.get("U_SPIRIT_SKILLS", {})
        if base in sp: return str(sp[base])
        return "hyun_rok" if self.g.G["SKILLS"].get(base, {}).get("magic") else "chul_ho"

    def mult_at(self, n):
        return float(self.mults[min(n, len(self.mults) - 1)])

    def power(self, n):
        """overload_power (neutral ammo: arrow_bonus 1)."""
        if n <= 0: return 0.0
        K = self.K; e = max(self.energy, self.st["basic_atk"] * 4)
        if self.gun == "seals":
            return e * self.mult_at(n) * float(self.g.G["U_SEAL_BONUS"][min(len(self.held), len(self.g.G["U_SEAL_BONUS"]) - 1)])
        if self.gun == "spirits":
            if self.awake: e += (self.held.get("chul_ho", 0.0) + self.held.get("hyun_rok", 0.0)) * K["U_SPIRIT_SEA"]
            return e * self.mult_at(n) * (K["U_SPIRIT_COMMUNION"] if len(self.held) >= 3 else 1.0)
        return e * self.mult_at(n)

    def fire(self, t, last=False):
        """overload_fire / excalibur_fire: R when the shot breaks the Emperium, or the last chance before the end."""
        n = self.stage()
        if n < 1 or not self.tg.alive: return
        K = self.K
        if self.gun == "excal":
            e = self.energy + sum(p[1] for p in self.peaks.values()) * float(self.fx["u_excalibur"])
            if not last and max(e, 1.0) * float(self.mults[min(n, len(self.mults) - 1)]) < self.tg.hp: return
            self.bank(t, True)
        if self.gun in ("kiel", "seals", "spirits"):
            self.bank(t, True)
            p = self.power(n)
            if not last and p < self.tg.hp: return
            return self.volley(t, n, p)
        p = self.power(n)
        if not last and p < self.tg.hp: return
        k = min(1.0, max(0.0, self.bare / self.energy)) if self.energy > 0 else 1.0
        self.energy = self.bare = self.ov_t = 0.0
        row = "u_excalibur" if self.gun == "excal" else "u_overload"

        def shot(x):
            self.tg.flat(x, p, row)
            if row == "u_excalibur" and self.tg.alive:
                st = self.st; sc = max(1.0, st["dmg_mult"] * st["skill_mult_max"])
                self.burn_on(x, p * k * K["U_EX_BURN"] / sc, row)
        self.push(t + (K["U_EX_WINDUP"] if self.gun == "excal" else K["U_OV_WINDUP"]), shot)

    def volley(self, t, n, p):
        """kiel_fire / seals_fire / spirits_fire on one target: every piece is a flat hit (_flat_hit)."""
        K = self.K; parts = []
        if self.gun == "kiel":
            c = int(K["U_KL_BOMBS"]) + n
            parts = [(0.15 + i * K["U_KL_BEAT"] + 0.18, p / c) for i in range(c)]
        else:
            floor_e = self.st["basic_atk"] * 4; held = dict(self.held); e = sum(held.values()); m = self.mult_at(n)
            if self.gun == "seals":
                keys = [k for k in K["U_SEALS"] if k in held]
                if not keys: keys, held = ["shadow"], {"shadow": floor_e}
                elif e < floor_e: held = {k: held[k] * floor_e / max(e, 1.0) for k in keys}
                bonus = float(self.g.G["U_SEAL_BONUS"][min(len(keys), len(self.g.G["U_SEAL_BONUS"]) - 1)])
                parts = [(0.3 + K["U_SEAL_BEAT"] * i, held[k] * m) for i, k in enumerate(keys)]
                if len(keys) >= 2: parts.append((0.3 + K["U_SEAL_BEAT"] * len(keys) + 0.15, sum(a for _, a in parts) * (bonus - 1)))
            else:
                if e < floor_e:
                    held = {"chul_ho": floor_e} if not held else {k: (floor_e / len(held) if e <= 0 else v * floor_e / e) for k, v in held.items()}
                if self.awake: held["ki_sul"] = held.get("ki_sul", 0.0) + (held.get("chul_ho", 0.0) + held.get("hyun_rok", 0.0)) * K["U_SPIRIT_SEA"]
                keys = [k for k in K["U_SPIRITS"] if held.get(k, 0.0) > 0]
                if not keys: keys, held = ["chul_ho"], {"chul_ho": floor_e}
                km = m * (K["U_SPIRIT_COMMUNION"] if len(keys) >= 3 else 1.0); d0 = 0.7 if len(keys) >= 3 else 0.0
                parts = [(d0 + 0.25 * i + 0.45, held[k] * km) for i, k in enumerate(keys)]
        self.held = {}; self.awake = False; self.energy = self.bare = self.ov_t = 0.0
        row = "u_" + self.gun
        for d, a in parts: self.push(t + d, lambda x, a=a: self.tg.flat(x, a, row))

    def bulwark(self, t):
        """The Emperium's touch gives no Bulwark charge: only the idle gain (1 per U_BW_IDLE s). One damage_enemy hit in the core band."""
        K = self.K
        if self.ov_t < sum(self.steps): self.ov_t += 0.05 / K["U_BW_IDLE"]
        n = self.stage()
        if n < 1 or not self.tg.alive: return
        self.ov_t = 0.0; p = self.base * float(self.mults[n]) * K["U_BW_CORE_MULT"]
        self.push(t + K["U_BW_WINDUP"], lambda x: self.hit(x, p, "neutral", "u_bulwark", False))
