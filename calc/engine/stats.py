"""Fórmulas básicas: nível de skill acima do máximo, proc_level_mult, haste suave, keep do ASPD, cap de atributo."""


def overlevel_steps(g, over):
    """game_data.gd::overlevel_steps"""
    K = g.K; full, half = K["OVERLEVEL_FULL"], K["OVERLEVEL_HALF"]
    if over <= full: return float(over)
    if over <= half: return full + (over - full) * 0.5
    return full + (half - full) * 0.5 + (over - half) * 0.25


def over_mult(g, s, field, over, step=None):
    """game_data.gd::over_mult (0.2.13): above the cap, damage grows x OVERLEVEL_DMG_K per step and everything else x OVERLEVEL_BUFF_K.
    Older versions do not have the constants (x1)."""
    K = g.K
    if step is None:
        step = s.get("over_dmg_step", s.get("over_step", K["OVERLEVEL_STEP"])) if field == "damage" else s.get("over_step", K["OVERLEVEL_STEP"])
        if step is None: step = K["BOLT_EX_STEP"]   # the data dump loses const refs: Fire/Cold Bolt EX and Soul Strike EX use BOLT_EX_STEP
    k = K.get("OVERLEVEL_DMG_K", 1.0) if field == "damage" else K.get("OVERLEVEL_BUFF_K", 1.0)
    return 1 + float(step) * k * overlevel_steps(g, over)


def skill_dmg_amp(g, sd):
    """game_data.gd::skill_dmg_amp (0.2.11): full up to SKILL_DMG_FULL, SKILL_DMG_MULT above. Before: x SKILL_DMG_MULT on everything."""
    K = g.K
    if sd <= 0: return max(0.1, 1 + sd)
    full = K.get("SKILL_DMG_FULL", 0.0)
    return 1 + min(sd, full) + max(0.0, sd - full) * K["SKILL_DMG_MULT"]


def skill_cap(g, sid):
    """game_data.gd::skill_cap"""
    return 1 if g.G["SKILLS"][sid].get("evolved") else g.K["MAX_SKILL_LEVEL"]


def mastery_rank(g, sid, lv):
    """game_data.gd::mastery_rank (0.3.0): ranks at shown level 25/50/100/150/200; an EX shows its level + 9."""
    shown = lv + 9 if g.G["SKILLS"][sid].get("evolved") else lv
    return sum(1 for a in g.G.get("MASTERY_AT") or () if shown >= a)


def stat_pct_soft(g, raw):
    """game_data.gd::stat_pct_soft (0.3.4): attribute % counts at most STAT_PCT_CAP."""
    cap = g.K.get("STAT_PCT_CAP", None)
    return raw if cap is None else min(raw, cap)


def card_star_value(g, k, v, star):
    """game_data.gd::card_star_value (0.3.0): positive card numbers x CARD_STAR_MULT[star], counts fixed."""
    m = g.G.get("CARD_STAR_MULT")
    if not m or not star: return v
    return v * m[max(0, min(int(star), len(m) - 1))] if v > 0 and k not in (g.G.get("CARD_STAR_FIXED") or ()) else v


_TIERS = {}


def card_awaken(g, c, star):
    """game_data.gd::card_awaken_mods / card_awaken_fx (0.3): a boss / MVP card at CARD_STAR_MAX stars gets its CARD_AWAKEN potential line
    at CARD_AWAKEN_AT[tier] (boss 1, MVP 3). Returns (mods, effects)."""
    G = g.G; aw = G.get("CARD_AWAKEN") or {}
    if not star or int(star) < int(G.get("CARD_STAR_MAX", 99)) or c not in aw or aw[c] not in G["POTENTIAL_LINES"]: return {}, {}
    if id(G) not in _TIERS:                                                  # game_data.gd::card_tier
        t_ = {}
        for d in G["MONSTERS"].values():
            cc = str(d.get("card", ""))
            if cc and cc not in t_: t_[cc] = "mvp" if d.get("mvp") else ("boss" if "boss" in d or d.get("elite") else "normal")
        _TIERS[id(G)] = t_
    at = (G.get("CARD_AWAKEN_AT") or {}).get(_TIERS[id(G)].get(c, "mvp"))
    if at is None: return {}, {}
    p = G["POTENTIAL_LINES"][aw[c]]; v = float(p["vals"][min(int(at), len(p["vals"]) - 1)])
    return ({p["mod"]: v} if "mod" in p else {}), {str(e): v for e in p.get("fx", [])}


def skill_value(g, sid, field, lv):
    """game_data.gd::skill_value"""
    s = g.G["SKILLS"][sid]; per = s.get("per_level") or {}
    top = skill_cap(g, sid)
    v = float(s.get(field, 0.0)) + float(per.get(field, 0.0)) * (min(lv, top) - 1)
    at = g.G.get("MASTERY_AT")
    if at and field == "damage" and lv >= at[0] - 9:      # 0.3.0 Skill Mastery: x MASTERY_DMG per rank (game_data.gd:11421)
        v *= g.K["MASTERY_DMG"] ** mastery_rank(g, sid, lv)
    if lv > top and field in (s.get("over_add") or {}): return v + s["over_add"][field] * (lv - top)
    if lv > top and field in (s.get("over_never") or []): return v
    if lv > top and field == "acid" and s.get("acid_grows") and "BUFF_LV_DMG" in g.K: return v * over_mult(g, s, field, lv - top)
    if lv > top and (field in g.G["OVERLEVEL_FIELDS"] or field in (s.get("bonus") or [])) and field not in g.G["OVERLEVEL_NEVER"]:
        v *= over_mult(g, s, field, lv - top)
    elif lv > top and field in g.G.get("OVERLEVEL_SHRINK", []):
        v /= 1 + g.K["OVERLEVEL_STEP"] * overlevel_steps(g, lv - top)
    return v


def proc_level_mult(g, L):
    """game_data.gd::proc_level_mult"""
    K = g.K; soft = K["PROC_LEVEL_SOFT"]
    return 1 + K["PROC_LEVEL_DMG"] * (min(L, soft) - 1) + K["PROC_LEVEL_DMG_LATE"] * max(0, L - soft)


def soft_haste(g, h):
    """game_data.gd::soft_haste"""
    return h / (1 + max(0.0, h) / g.K["HASTE_SOFT"])


def keep(g, c):
    """player.gd::_keep"""
    knee = g.K["KEEP_KNEE"]
    return 1 - c if c <= knee else (1 - knee) / (1 + g.K["KEEP_SLOPE"] * (c - knee))


def capped(g, v, cap):
    """player.gd::_capped: até o cap vale 1, acima vale OVERSTAT_EFF."""
    return min(v, cap) + max(0.0, v - cap) * g.K["OVERSTAT_EFF"]


def add(d, src, k=1.0):
    for a, v in (src or {}).items():
        if isinstance(v, (int, float)) and not isinstance(v, bool): d[a] = d.get(a, 0.0) + v * k


def ws_fortune(g, bank):
    """game_data.gd::ws_fortune (0.3.0): Whitesmith x (1 + 1.5 per x10 of stored zeny above 1M), up to 1,000M."""
    import math
    K = g.K
    return 1 + K["WS_FORTUNE_PER"] * max(0.0, math.log10(min(max(bank, K["WS_FORTUNE_FROM"]), K["WS_FORTUNE_CAP"]) / K["WS_FORTUNE_FROM"]))
