"""Sobrevivência aproximada: um golpe comum em Hell `hell` / Juramento `oath` como fração do HP máximo, depois de todos os cortes
(player.gd::take_damage). Menor é mais seguro. Os passos por Hell/Juramento são estimativas (assumptions.json)."""


def survival(g, st, b, hell=15, oath=20):
    g.use("survival")
    K, A = g.K, g.A
    m, e, vit = st["mods"], st["effects"], st["eff"]["vit"]
    cap = 1.0 + max(0, hell - 10) * A["SURV_HELL_STEP"] + A["SURV_OATH_STEP"] * oath
    resist = min(.5, .01 * vit)
    grade = min(.5, m.get("grade_hit", 0))
    pact = 1 + K["HEL_PACT_TAKEN"] * b["acct"].get("boons", 0)
    steel = .75 if b["skills"].get("steel_body") else 0
    armor = 2.0 + m.get("armor", 0)
    dr = armor / (armor + 30); vcut = min(K["VIT_DMG_CUT_MAX"], K["VIT_DMG_CUT"] * vit)
    f = cap * (1 - resist) * (1 - grade) * pact * (1 - steel) * (1 - dr) * (1 - vcut)
    flee = min(.65, m.get("dodge", 0) + K["AGI_FLEE"] * st["eff"]["agi"])
    return dict(hit=f, hits_to_die=1 / f if f > 0 else 99, max_hp=st["max_hp"], flee=flee, lives=e.get("lives", 0))
