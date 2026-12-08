"""What the simulation of a build does NOT include, so the site can say it (a number with a hole must not look exact)."""
from .caster import DAMAGE_TYPES
from .player import job_def
from .gear import item_fx

# item powers (effects u_* / lg_*) the engine applies
HANDLED_FX = {"u_coma", "lg_heal", "lg_asura_echo", "lg_falken", "lg_chain", "lg_cross_mark", "u_sonic",
              "u_scythe", "u_moon", "u_orc", "u_quake", "u_tiger", "u_bishop", "u_flies", "u_kraken", "u_maya", "u_gift", "u_cosmos", "u_volcano",
              "u_shatter", "u_gloom", "u_blood", "u_bulwark", "u_clones", "u_excalibur", "u_overload", "u_owl", "u_queen",
              "u_kiel", "u_seals", "u_spirits", "lg_tetra",
              "lg_asura_haste", "lg_backstab", "lg_bash", "lg_berserk", "lg_catnip_powder", "lg_chain_double", "lg_ds", "lg_grenades", "lg_gungnir",
              "lg_mammon", "lg_mirror", "lg_picky_chain", "lg_quake", "lg_rudra", "lg_soul_chain", "lg_lyre", "lg_whip", "lg_spear_meteor", "lg_strip_arrow", "lg_track"}
# item powers that give nothing on a lone Emperium, by the game code (uniques.py docstring): its touch skips dodge, block, parry and Uniques.hurt, its break
# is not a kill for Uniques.on_kill, it is never stunned, it is alone and next to you
NONE_FX = {"u_reaper", "u_bone", "u_aegis", "lg_masamune", "lg_muramasa", "lg_carrot_stun", "lg_fkick", "lg_kaiser", "u_goldbug"}
# item powers that never deal or raise damage (Turtle's Magnum Break is a when-hit proc, simulated)
NO_DAMAGE_FX = {"u_ankh", "u_turtle"}
# still out: lg_firewall (the ring follows the hero: it depends on where you stand), lg_molten (forge)
# skill types without "damage" that change damage and are not simulated
SYSTEM_TYPES = {"soul_link"}            # mild_wind: in player.py / festival.py since 2026-12-02
# class mechanics not simulated yet (class id -> short key, texts in planner.js lo_*). Paladin has none on the Emperium: it only touches,
# a touch is never blocked or parried, and reflected touches (with the Judgment charges and the Shield Chain EX hops they give) are in caster.py
# forge (Blacksmith / Whitesmith): forge.py since 2026-12-02 (lg_molten still out, flagged as an item)
JOB_GAPS = {"soul_linker": "spirits",
            "lord_knight": "lk", "creator": "homun", "alchemist": "homun",
            "sniper": "falcon"}
COMBO = {"chain_crush", "chain_crush_x"}
NATIVE = {"heal", "envenom", "holy_light"}


def left_out(g, st, b, skipped=()):
    """List of [kind, id]: kind "skill" | "item" | "proc" | "class" | "none" | "input" | "move" (counted, but only while you move: Sleipnir)."""
    S, out = g.G["SKILLS"], []
    for sid in st["skills"]:
        s = S[sid]
        if "damage" in s:
            if sid in COMBO or s.get("type") == "heal": continue
            if s.get("type") not in DAMAGE_TYPES and not sid.startswith("blitz_beat"): out.append(["skill", sid])
        elif s.get("type") in SYSTEM_TYPES: out.append(["skill", sid])
    worn = {it["id"] for it in (b.get("gear") or {}).values() if it}
    none_fx = NONE_FX - {"u_bone"} if "U_SPEED_REF" in g.K else NONE_FX     # 0.3: the Skeleton General goes for the festival boss
    handled = HANDLED_FX | ({"u_bone"} if "U_SPEED_REF" in g.K else set())
    for it in (b.get("gear") or {}).values():
        if not it: continue
        fx = item_fx(g, it, worn)                        # souls carry the power of their item
        if any(k.startswith(("u_", "lg_")) and k not in handled and k not in NO_DAMAGE_FX and k not in none_fx for k in fx) and ["item", it["id"]] not in out:
            out.append(["item", it["id"]])
        elif any(k in none_fx for k in fx) and ["none", it["id"]] not in out: out.append(["none", it["id"]])
        if "gallop" in fx and st.get("gallop", 0.0) > 0 and ["move", it["id"]] not in out: out.append(["move", it["id"]])
        elif "gallop" in fx and "heat_barrel" in st["skills"]: out.append(["none", it["id"]])      # you stand still for Heat Barrel
    # account numbers the engine cannot know: the zeny in the bank (Golden Axe, Mammonite EX) and Mysteltainn's kills
    efx = st["effects"]
    if not st.get("bank") and ("lg_mammon" in efx and any(x.startswith("mammonite") for x in st["skills"]) or any(S[x].get("bank_power") for x in st["skills"])):
        out.append(["input", "bank"])
    if "lg_bash" in efx and not st.get("bash_kills") and any(x.startswith("bash") for x in st["skills"]): out.append(["input", "bash"])
    for x in skipped:
        x = x.replace("echo ", "")
        if x not in NATIVE and "damage" in S.get(x, {}) and ["proc", x] not in out: out.append(["proc", x])
    jid = str(job_def(g, b)[1].get("id", ""))
    # player.gd::_after_cast: a charm comes only from your own ninjutsu casts (cards / procs give none); without one it changes nothing
    charms = any(S.get(x, {}).get("ninjutsu") or S.get(x, {}).get("type") == "kaihou" for x in st["skills"])
    if jid in JOB_GAPS and (JOB_GAPS[jid] != "charms" or charms): out.append(["class", JOB_GAPS[jid]])
    return out
