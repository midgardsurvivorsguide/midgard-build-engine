"""Blacksmith / Whitesmith forge (0.2.15): main.gd::forge_heat / forge_up / forge_break, player.gd forge_* and recompute,
forge.gd::vent (Over Thrust EX, "Maximum Power Thrust").

The forge lives through the whole run, so the 60 s fight sees its steady state. plan() runs the forge for FORGE_SIM s of game
time on the heat gains the fight measured (Target counts basic / skill hits, one per FORGE_HIT_GAP) and returns:
  forge  time-average levels above the weapon's refine (player.state b["forge"]: weapon mods + FORGE_SKILL / forge_basic),
  mpt    time-average Maximum Power Thrust power (player.gd: dmg_mult x (1 + mpt_power) while over_thrust_x is up),
  blasts per second and the mean FORGE_BLAST + FORGE_BLAST_PER x level of a break (main.gd::forge_break: basic_atk() x that).
Rules:
  heat per gain = FORGE_HEAT_BASIC (basic) or FORGE_HEAT_SKILL (skill) / (1 + FORGE_HEAT_GROWTH x level), level = refine + forge;
  heat 1 -> +1 level; going to `to` breaks with step x (to - safe) (clamp 0..0.9), step FORGE_BREAK_WS / FORGE_BREAK, x MPT_BREAK
  while Over Thrust EX is up; safe = refine_safe, or max(refine_safe, weapon refine) with Oridecon Research.
  A break: blast, forge back to the floor max(refine_safe, refine), heat 0. Cap forge_max: FORGE_MAX_WS / FORGE_MAX, with
  Oridecon max(FORGE_MAX_WS, refine + FORGE_TEMP_FULL); at the cap heat stays 1.
  Over Thrust EX casts only with temp levels (level - floor + heat) >= MPT_MIN: power MPT_PER x min(temp, MPT_CAP) for
  MPT_TIME s, forge back to the floor. Its cooldown starts at the cast.
Approximation: the gains come at the fight's average rate (exponential gaps), the mix basic / skill kept."""
import random
from .gear import refine_safe
from .stats import skill_value as sv

FORGE_SIM = 3600.0


def plan(g, st, b, runs):
    K = g.K
    t_ = sum(r["forge_gain"]["time"] for r in runs) or 1.0
    rb = sum(r["forge_gain"]["basic"] for r in runs) / t_
    rs = sum(r["forge_gain"]["skill"] for r in runs) / t_
    w = b["gear"]["weapon"]; wr = int(w.get("refine", 0)); safe_it = refine_safe(g, w)
    ori = "oridecon_research" in st["skills"]; ws = st["forge_job"] == "whitesmith"
    fmax = max(K["FORGE_MAX_WS"], wr + int(K["FORGE_TEMP_FULL"])) if ori else (K["FORGE_MAX_WS"] if ws else K["FORGE_MAX"])
    floor = max(safe_it, wr); safe_b = max(safe_it, wr) if ori else safe_it
    step = K["FORGE_BREAK_WS"] if ws else K["FORGE_BREAK"]
    mpt_cd = None
    if "over_thrust_x" in st["skills"]:
        mpt_cd = sv(g, "over_thrust_x", "cooldown", st["skills"]["over_thrust_x"]) * st["cd_mult"]()
    out = dict(forge=0.0, mpt=0.0, blasts=0.0, blast_k=0.0, rate=rb + rs, floor=floor, max=fmax)
    R = rb + rs
    if R <= 0: return out
    rng = random.Random(7)
    t = 0.0; lv = floor; heat = 0.0; mpt_until = -1.0; mpt_pow = 0.0; cd_at = 0.0
    acc_lv = acc_mpt = 0.0; nb = 0; kb = 0.0

    def temp(): return lv - floor + min(heat, 1.0)

    while t < FORGE_SIM:
        dt = rng.expovariate(R); dt = min(dt, FORGE_SIM - t)
        # Over Thrust EX: tried every frame once the cooldown is over; it fires as soon as the forge is hot enough
        acc_lv += (lv - wr) * dt
        acc_mpt += (mpt_pow if t < mpt_until else 0.0) * min(dt, max(0.0, mpt_until - t))
        t += dt
        if mpt_cd is not None and t >= cd_at and temp() >= K["MPT_MIN"]:
            mpt_pow = K["MPT_PER"] * min(temp(), K["MPT_CAP"]); mpt_until = t + K["MPT_TIME"]; cd_at = t + mpt_cd
            lv = floor; heat = 0.0
            continue
        if lv >= fmax:
            heat = 1.0; continue
        heat += (K["FORGE_HEAT_BASIC"] if rng.random() < rb / R else K["FORGE_HEAT_SKILL"]) / (1.0 + K["FORGE_HEAT_GROWTH"] * lv)
        if heat >= 1.0:
            heat = 0.0; to = lv + 1
            p = min(0.9, max(0.0, step * (0.5 if (mpt_cd is not None and t < mpt_until) else 1.0) * (to - safe_b)))
            if rng.random() < p:
                nb += 1; kb += K["FORGE_BLAST"] + K["FORGE_BLAST_PER"] * lv; lv = floor
            else:
                lv = to
    out.update(forge=acc_lv / FORGE_SIM, mpt=acc_mpt / FORGE_SIM, blasts=nb / FORGE_SIM, blast_k=kb / nb if nb else 0.0)
    return out
