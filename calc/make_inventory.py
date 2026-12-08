import sys
import json, collections, os
M = r"<project>\builds\model"
G = json.load(open(os.path.join(M, "game_src", "data_0215.json"), encoding="utf-8"))["game_data"]
S, C = G["SKILLS"], G["CLASSES"]
owner = {}
def walk(node, who):
    for k in ("skills", "passives", "start"):
        v = node.get(k)
        for s in ([v] if isinstance(v, str) else (v or [])): owner.setdefault(s, set()).add(who)
for cid, c in C.items():
    walk(c, cid)
    for j in ("job2", "job2_alt"):
        jj = c.get(j)
        if jj:
            walk(jj, jj.get("id"))
            if jj.get("trans"): walk(jj["trans"], jj["trans"].get("id"))
def who(s):
    o = owner.get(s) or owner.get(s[:-2] if s.endswith("_x") else s)
    return "/".join(sorted(o)) if o else "-"

sys.path.insert(0, M)
from calc.engine.caster import DAMAGE_TYPES
CASTER = set(DAMAGE_TYPES)
FEST = {"heal", "envenom", "holy_light"}       # festival.py handles these as procs
L = []
w = L.append
w("# Damage inventory (game 0.2.15)\n")
w("Every place the game deals damage, from `game_src/scripts_0215` (decompiled) and `game_src/data_0215.json`.")
w("Goal: the engine (`calc/engine`) simulates all of it on the Emperium. Built 2026-11-25; regenerate the lists with")
w("`py -3.14 calc/make_inventory.py` (searches `damage_enemy(`, `Skills.cast(`, `burn_on/bleed_on/apply_poison`, zones, bolts, projectiles).\n")
w("Legend: **[x]** in the engine (native) · **[~]** partial or legacy model only · **[ ]** missing.\n")
w("Engine files: `festival.py` (basic attack, Heal/Envenom/Holy Light procs, Lex, Signum, Melt, Judgment, poison/bleed/burn from")
w("basic hits, Vengeance/Agony, Ymir), `caster.py` (active skills of types bolt/aoe_target/projectile/soul_strike/ground, double")
w("cast, Hindsight, Dragonology, Elemental/Status Combo, Spider Web, Coma, pet hits). Legacy (not native): `combo_model`")
w("(Champion combo), `bleed_model` (Kagerou).\n")

w("## 1. The damage pipeline: `main.gd::damage_enemy` (line 4533)\n")
w("Every hit goes through it. Multipliers in order (target = Emperium: neutral, is_boss, meta festival, never stunned):\n")
pipe = [
 ("x", "boss_dmg of the skill on bosses (SKILLS[tag].boss_dmg)", "caster hit(), by tag (not on procs)"),
 ("~", "temper element / poison weapon element switch", "weapon element only"),
 ("x", "vs_boss, Doom, vs_mvp (base and again)", "st['vs']"),
 ("~", "martyr (Paladin basic = HP x martyr_pct)", "festival (the hit loses vs_boss/Doom/vs_mvp, again = 1)"),
 ("[~]", "throw_shuriken_x hunt streak, kick streak (Taekwon)", "kick streak (Kick Fury) done; hunt streak not"),
 ("[ ]", "boss stunned: BROKEN_DMG + PUNISH (not in festival: no stagger)", "n/a on Emperium"),
 ("x", "Uniques.damage_mult(element), Uniques.tiger_mult", "engine/uniques.py mult()"),
 ("x", "Vengeance, Agony (pacts)", "target.py (every hit)"),
 ("x", "poison corrode", "target.py"),
 ("~", "Legends.damage_mult [x] (uniques.py); JobEngines.mult (Soul Linker, Smith forge, Paladin, Lord Knight, Stalker loot, Bard/Dancer)", ""),
 ("[ ]", "trap_vuln, strip (Stalker), prey (Sniper), hunter mark (arrows), acid frail, fear, night (gloom)", "strip, Drop charges, fear, gloom, prey done; trap_vuln and hunter mark not"),
 ("x", "Signum frail (x2 undead/shadow), acid_frail (Melt, pet, Acid Terror: max)", "target.py"),
 ("x", "element table, web x2, status combo (boss mark), weak_bonus", "target.py"),
 ("[ ]", "status_vuln (needs e.status; boss in festival only stun) ", "n/a"),
 ("x", "Judgment (any holy hit)", "target.py"),
 ("x", "_wiz_combo trigger, [ ] Soul Strike detonate (soul_detonate)", "caster"),
 ("[ ]", "kunai stick, forge heat", ""),
 ("x", "crit (expected), [~] lethal/assassinate, ultra crit", "critf"),
 ("~", "kind_mult: basic_mult / skill_mult_for / own_proc_mult / own_auto_mult (blitz) / AUTOCAST_TAGS / u_bone / u_clones / summons", "skills + Heal/Envenom/Holy Light procs only"),
 ("[ ]", "lance (mount/spear), weapon_perfection on bosses, summon boss dmg + swing overflow", ""),
 ("[ ]", "thor stacks, tower/danger, encore hit_mult, taunt_vuln (pet mark/eswoo)", ""),
 ("x", "Lex Aeterna, [x] Coma (Lich's Bone Wand)", "target.py (Lex: any skill hit; Coma: every hit)"),
 ("[ ]", "sleep crit bonus, kyrie soak (enemy), shell crack (enemy trait)", "n/a"),
 ("[ ]", "after the hit: stagger.on_hit (thor_bolt), dots.on_hit (DoTs from skill hits), Mirror Image shadows", ""),
]
for mark, what, note in pipe:
    m = mark if mark.startswith("[") else "[%s]" % mark
    w("- %s %s%s" % (m, what, (" — " + note) if note else ""))
w("")

w("## 2. Skills by cast type (`skills.gd::cast` match)\n")
w("Damage skills grouped by `type`. Class line in parentheses. caster.py covers the types marked [x].\n")
bytype = collections.defaultdict(list)
for k, v in S.items():
    if "damage" in v or v.get("type") == "summon": bytype[v.get("type")].append(k)
for t in sorted(bytype):
    mark = "[x]" if t in CASTER else "[ ]"
    w("- %s **%s** (%d): %s" % (mark, t, len(bytype[t]), ", ".join("%s (%s)" % (s, who(s)) for s in bytype[t])))
w("\nNotes: `aoe_target`/`ground` on a lone target hit once per cast (spread). `bolt` folds count above BOLTS_MAX into each bolt.")
w("Evolved `_x` skills: `over_dmg_step` null in the data dump means BOLT_EX_STEP.\n")

w("## 3. Class mechanics outside `Skills.cast` (main.gd / player.gd / class files)\n")
mech = [
 ("Monk/Champion", "monk_combo -> Raging Trifecta/Quadruple (combo_only skills via Skills.cast tag combo), _combo_finish, _combo_hits, Chain Crush charges, _asura_hits / Asura echo, _ki_chain (Critical Explosion), spheres", "[~] combo chain native in festival.py (Trifecta, Quadruple, Thrust + line share, Chain Crush, charges); Asura, spheres, Critical Explosion, combo on_basic_hit procs: not yet"),
 ("Priest/High Priest", "aspersio_burst, _asp_bounce, Lex (festival), _holy_burst (lg_heal), gospel (_tick_gospel), magnus/sanctuary zones", "[~] Heal/Lex/Aspersio mark native; bursts/bounce [ ]"),
 ("Paladin/Crusader", "judgment (grand_cross), martyr_wave (other enemies only), _chain_strike, reflect_shield (take_damage: touches), shield_chain, shield in scaling_hp, Provoke and Gospel powers", "[x] (blocked hits never happen on the Emperium)"),
 ("Lord Knight/Knight", "_lane (aura_blade), riposte (parrying), spear_boomerang, gungnir_strike, spiral_drill, charge", "[ ]"),
 ("Assassin/Cross", "backstab_hit, _blink_step, _flush_lethal (lethal/assassinate), sonic blow/envenom (melee_arc), poison_burst", "[~] envenom proc + poison"),
 ("Rogue/Stalker", "steal, full_strip, thief_arts (_soul_land, loot_mult, strip_arrow), Plagiarism 3+1 copies, Preserve, Raid finisher, Intimidate", "[x] 2026-12-02"),
 ("Wizard/High Wizard", "_wiz_react (combo), jupitel, gravitation, sightrasher, meteor/storm gust (aoe_target), lord of vermilion (aoe_self)", "[~] combo + aoe types"),
 ("Sage/Professor", "double cast, hindsight, dragonology, spider web, _encyclo_echo, soul strike detonate", "[~] caster (no echo/detonate)"),
 ("Hunter/Sniper", "falcon_strike, blitz_beat (auto + proc), traps (_update_traps, _snare), line_shot, hitscan/pierce_shot", "[ ]"),
 ("Bard/Dancer/Clown/Gypsy", "encore.gd (_bis, whip_step lg_dance_step, tarot dissonance_x), songs, arrow_vulcan", "[x] solo (GAME_DOCS table); ensembles out"),
 ("Blacksmith/Whitesmith", "forge.gd molten, forge_break (forge_blast), axe_tornado, _cannon_boom (cart cannon), _cart_ram", "[ ]"),
 ("Alchemist/Creator", "acid_hit (acid terror/demonstration), summons (bio_cannibalize), homunculus.gd, homun_combo.gd, _final_experiment", "[ ]"),
 ("Ninja/Kagerou", "kunai_explosion, kaihou, _update_orbits, throw_shuriken_x hunt streak, _masamune_iai, _tick_foxfire, kunai charms", "[~] legacy bleed_model"),
 ("Taekwon/Star Gladiator/Soul Linker", "taekwon_kick stances, kicks, star_fall, sun/moon/stars warmth auras, Mild Wind [x] 2026-12-02; soul_linker.gd (ka_kaite, kaite_wave, spirits)", "[~] Soul Linker spirits missing"),
 ("Gunslinger", "rebel.gd dragon_tail, destroyer_grenades, desperado (aoe_self)", "[ ]"),
 ("Doram (Spirit Handler)", "doram.gd (_burst, _tick_dash, _carrot_beat, sea_wave)", "[ ]"),
 ("Super Novice", "(skills of all lines)", "[ ]"),
 ("Generic player", "_basic_attack, pool_basic/_flush_basic, _flush_splash (splash), _flush_shadows (Mirror Image), dash_landed, _tick_dash, auto_counter, _grasshopper_counter (dish), _kaizel, _revive (yggdrasil), _shield_broke, _tick_one_aura", "[x] basic; rest [ ]"),
]
for cls, what, mark in mech:
    w("- %s **%s**: %s" % (mark.split(" ")[0], cls, what) + ((" — " + mark[4:].strip()) if len(mark) > 3 else ""))
w("")

w("## 4. Procs\n")
w("- Card procs on basic hit (`player.gd::on_basic_hit` -> `_proc_cast`, tag `proc:<skill>`, gap PROC_GAP_MS, held power) and")
w("  when hit (`_autocast_when_hit`, tag `proc:<skill>@hit`). Engine: [x] heal, envenom, holy_light (festival.py); [x] any other skill whose cast")
w("  type caster.py knows (bolt, aoe_target, projectile, soul_strike, ground), with gap/held bake, proc kind mult, combos; [ ] the rest wait")
w("  for their cast type (caster reports them in `skipped`: bash, magnum_break, lord_of_vermilion, bowling_bash, ignition_break, frost_diver,")
w("  jupitel_thunder, blitz_beat, storm_gust/meteor_storm are aoe_target [x]).")
procs = collections.defaultdict(list)
for k, v in G["CARDS"].items():
    for key in ("proc", "proc_hit"):
        if v.get(key): procs[key].append("%s->%s %.0f%%" % (k, v[key]["skill"], 100 * float(v[key]["chance"])))
for key in procs: w("  - %s (%d): %s" % (key, len(procs[key]), ", ".join(procs[key])))
iproc = ["%s->%s" % (k, v["proc"]["skill"]) for k, v in G["ITEMS"].items() if v.get("proc")]
w("- Item procs (%d): %s — [ ] except heal/holy_light" % (len(iproc), ", ".join(iproc)))
w("- Autocasts / other: Hindsight [x], Plagiarism preserve (plag_proc) [ ], Blitz Beat auto (AUTO_BLITZ_LUK) [ ], AUTOCAST_TAGS")
w("  (%s) [ ], Uniques after_damage u_owl (jupitel) [ ], card own-skill merge CARD_OWN_SKILL_DMG [x]." % ", ".join(G.get("AUTOCAST_TAGS", [])))
w("")

w("## 5. Uniques (u_*) and legendary powers (lg_*)\n")
ik = collections.defaultdict(list)
for k, v in G["ITEMS"].items():
    for e in (v.get("effects") or {}): ik[e].append(k)
u = sorted(e for e in ik if e.startswith("u_")); lg = sorted(e for e in ik if e.startswith("lg_"))
from calc.engine import leftout as _lo
def fxmark(e): return " [x]" if e in _lo.HANDLED_FX else (" (nothing on the Emperium)" if e in _lo.NONE_FX else (" (no damage)" if e in _lo.NO_DAMAGE_FX else " [ ]"))
w("- Uniques (%d): %s" % (len(u), ", ".join("%s (%s)%s" % (e, ik[e][0], fxmark(e)) for e in u)))
w("  Code: `uniques.gd` (damage_mult, tiger_mult, _burst, _fissures u_quake, _rail, _holy u_bishop, tick u_kraken/u_clones,")
w("  _eruption u_volcano, _tick_flies/_plague_burst u_flies, _bulwark_hit, _excal_shot, _sonic_burst, after_damage u_owl, _queen_strike).")
w("- Legendary (%d): %s — `legends.gd::damage_mult` + per-skill hooks (engine/uniques.py, caster.cast_hits). Left: lg_firewall (position), lg_molten (forge)." % (len(lg), ", ".join(e + fxmark(e) for e in lg)))
w("- LEGEND_POWERS (%d): %s [ ]" % (len(G["LEGEND_POWERS"]), ", ".join(G["LEGEND_POWERS"])))
w("")

w("## 6. Pets (`main.gd::_pet_skill`, `_pet_hit`)\n")
pets = ["%s (%s %s%s)" % (k, v["skill"].get("kind"), v["skill"].get("element", ""), (", dot " + v["skill"]["dot"]) if v["skill"].get("dot") else "")
        for k, v in G["PETS"].items() if v.get("skill") and float(v["skill"].get("dmg", 0) or (v["skill"].get("extra") or {}).get("dmg", 0) or 0) > 0]
w("- [x] strike/nova hit, burn/bleed/poison DoTs, `extra` parts (Moonlight, Turtle General, Osiris...), Thanatos echo (your skills, no double")
w("  cast), frail (Gloom, Randgris: acid_frail = max with Meltdown, PET_FRAIL_TIME), mark (Fallen Bishop) and judge (Reginleif) in festival.py,")
w("  PET_POWERS War Cry / Moonlight as average uptime in player.py. n/a on the Emperium: status on non-bosses, execute, coins, push/pull, splash.")
w("- Damaging pets (%d): %s" % (len(pets), ", ".join(pets)))
w("")

w("## 7. DoTs (`dots.gd`, main.gd poison)\n")
w("- [x] poison from basic hits / Envenom, [x] bleed from basic hits, [x] burn from basic hits (festival.py)")
w("- [x] DoTs from skill and proc hits (`dots.on_hit`: burn_chance / skill_burn, bleed_chance + bleed_stacks, burn_long) and pet burn/bleed")
w("  (caster.py: burn pool with heat, ticks every 0.5 s, bleed store + burst). [x] one pool per target (target.py),")
w("  the same the basic hits use (dots.gd tags: last cut, main/rest ignition). [x] pet poison. [ ] ammo DoTs, uniques that ignite (u_volcano, u_excalibur, u_quake).")
w("- [x] One target for every source (target.py): Signum, frail, corrode, Agony, Vengeance, Strip per hit; Lex and Judgment on skill hits; reset per Emperium.")
w("- [ ] burst_many, _spread (burn spread), _jump (burn jump), detonate, bleed chain/splash, poison jump/spill, poison_burst (Envenom EX) partly")
w("")

w("## 8. Pacts, dishes, cards with damage effects\n")
w("- Pacts with effects: " + ", ".join("%s %s" % (k, json.dumps(v.get("effects"))) for k, v in G["PACTS"].items() if v.get("effects")))
w("- Dishes with effects: " + ", ".join("%s %s" % (k, json.dumps(v.get("effects"))) for k, v in G["RECIPES"].items() if v.get("effects")))
ck = collections.Counter(e for v in G["CARDS"].values() for e in (v.get("effects") or {}))
w("- Card effect keys: " + ", ".join("%s(%d)" % kv for kv in sorted(ck.items())))
w("")

w("## 9. Not player damage (ignore)\n")
w("- main.gd `_*_test`, `_skill_tour`, `_raid_tour`, `_gameplay_reel`, `_job_shots`, `net_fx`, `_net_projectile`, web_tour.gd (debug / replay / net)")
w("- tower_traps.gd (Endless Tower traps), `_update_props` (props), hell_late.gd toys (`toy_abyss_rain`, `toy_rift`: Hell oath toys; check if they hit for the player)")
w("- `nine_tail_reflect`, `aegis_burst`, `reflect_shield` (touches reflected in caster.py; blocked hits never happen on the Emperium)")
w("")
w("## 10. Second pass: damage outside damage_enemy and effects the engine never reads\n")
w("- [x] Flat hits that skip damage_enemy (only the meter): `uniques.gd::_flat_hit` used by `_overload_shot` (u_overload) and")
w("  `_excal_shot` (u_excalibur). No multipliers from the pipeline: power is computed inside uniques.gd.")
w("- (ignore) pet `execute` (Lord of Death pet, never on bosses), `mob_traits` blast and world_boss share: enemy side.")
w("- Buff tables that add damage mods while active (engine reads none of them yet):")
w("  - [ ] SKILL_POWERS: union (+30% dmg, aspd, crit), spirit_* links from Soul Linker (spirit_wizard +30% skill dmg, spirit_knight +20% dmg,")
w("    spirit_monk, spirit_star, spirit_blacksmith crit dmg, spirit_sage haste/area...), temper_fire/water/wind/earth (weapon element),")
w("    over_thrust_x, heat_barrel, warmth auras, mild_wind")
w("  - [x] PET_POWERS: pet_war_cry (+20% dmg, Orc Hero pet), pet_moonlight (aspd) — average uptime")
w("  - [ ] POWER_DROPS: berserk_potion (+100% dmg, aspd, haste) and other run drops; TOWER_BLESSINGS (Endless Tower only)")
w("  - [~] HEXES (enemy debuffs on you), MORROC_TOYS (Hell oath toys: abyss_rain, rift hit monsters; check in Festival)")
w("- Effect keys in the data (CARDS, ITEMS, SETS, PACTS, PETS, RECIPES, UPGRADES, ALTARS) that the engine never reads:")
w("  - [ ] procs / autocasts: auto_blitz, auto_counter + counter_dmg, falcon_dmg, arrow_dmg, homun_power, homun_extra, summon_boss,")
w("    summon_count, summon_leech, kaite_power, soul_double, soul_time, spirit_seek, mirror_extra, plant_chain, odin_wind, freya,")
w("    wind_step, valhalla, thor, thor_bolt")
w("  - [ ] damage multipliers: status_dmg (Kafra upgrade), status_vuln, trap_vuln, eswoo_vuln, vs_undead, song_dmg, bis_faster,")
w("    kick_cap, targets (pact), pride (mvp_pride upgrade: e.meta pride), curse, tower_dmg")
w("  - [ ] DoT spread: bleed_chain, burn_blast, burn_jumps, poison_jumps, bounce, splash")
w("  - [ ] stagger (no stagger in the Festival, matters for MVP): stagger_hit, stagger_debuff, stagger_elites, stun_hit, wing_stun, wing_break_cd")
w("  - [x] legendary / unique: section 5 has the mark of every lg_* and u_* key")
w("  - (ignore) not damage: aegis, block, hit_heal, hit_shield, kill_heal, lifesteal, last_stand, undead_guard, bleed_heal, grace_heal,")
w("    magnet, move, proj_speed, reach, revive, drop_find, zeny_discount, altar run effects (enemy_*, spawn,")
w("    guardians, elite, legend, mvp_hp), tower_hp")
w("")
# ---------- automatic sections (exhaustive scans) ----------
import re as _re
ROOT = os.path.join(M, "game_src", "scripts_0215", "scripts")
SINKS = ["damage_enemy(", "_flat_hit(", "apply_poison(", "burn_on(", "bleed_on(", "poison_burst(", "delayed_aoe(", "ground_zone(", "drop_bolt(",
         "hitscan(", "spawn_projectile(", "pierce_shot(", "place_trap(", "soul_missile(", "_pet_hit(", "Skills.cast(", "_proc_cast(", ".hurt("]
TEST = _re.compile(r"_test$|^_skill_tour$|^_raid_tour$|^_gameplay_reel$|^_job_shots$|^net_fx$|^_net_projectile$|^_quick_mvp_tick$")
ENEMY = {"tower_traps.gd", "mob_traits.gd", "world_boss.gd", "web_tour.gd", "mvp_raid.gd"}
DONE = {"_bolt": "[x]", "_aoe_target": "[x]", "_projectile": "[~]", "_soul_strike": "[~]", "_ground": "[x]", "_wall": "[~]", "_wiz_react": "[x]",
        "_pet_skill": "[x]", "_pet_hit": "[~]", "_double_cast": "[x]", "_holy_burst": "[x]", "on_basic_hit": "[~]", "_basic_attack": "[x]",
        "pool_basic": "[x]", "_flush_basic": "[x]", "_proc_cast": "[x]", "_poison_hit": "[x]", "update": "[~]", "on_hit": "[~]", "delayed_aoe": "[x]",
        "_update_zones": "[~]", "_bolt_impact": "[x]", "_hitscan_hit": "[x]", "hitscan": "[x]", "drop_bolt": "[x]", "cast": "[~]", "tick": "[~]", "_autocast_when_hit": "[x]", "burn_on": "[x]", "bleed_on": "[x]", "burst": "[~]", "_pet_skill": "[x]", "_pet_hit": "[x]",
        "monk_combo": "[x]", "_combo_hits": "[x]", "_combo_finish": "[x]", "jupitel": "[x]", "sightrasher": "[x]", "gravitation": "[x]", "spiral_drill": "[x]",
        "ice_trail": "[x]", "_cannon_boom": "[~]", "_blink_step": "[~]", "_melee_arc": "[~]", "_aoe_self": "[~]", "line_shot": "[x]", "falcon_strike": "[~]", "spear_boomerang": "[~]", "_charge_landed": "[x]",
        "axe_tornado": "[~]", "kunai_explosion": "[x]", "_update_orbits": "[~]", "_asura_hits": "[x]", "_meteor_assault": "[x]", "_soul_land": "[x]", "full_strip": "[x]",
        "_chain_strike": "[~]", "_tick_gospel": "[x]", "_tick_one_aura": "[x]", "acid_hit": "[x]", "_huuma_storm": "[x]", "_petal_rain": "[x]", "_radial": "[x]", "_kick": "[~]", "_tornado": "[x]", "_steal": "[x]", "taekwon_kick": "[~]", "soul_breaker": "[x]", "_flush_shadows": "[x]", "_ki_chain": "[x]", "auto_counter": "[x]", "two_hand_swing": "[x]",
        "plant": "[x]", "_sonic_burst": "[x]", "_scythe": "[x]", "_blood_moon": "[x]", "_quake": "[x]", "_great_quake": "[x]", "_fissures": "[x]", "_blood_pool": "[x]", "_tiger_roar": "[x]",
        "_holy": "[x]", "_gift": "[x]", "_eruption": "[x]", "_shatter": "[x]", "_flush_shatter": "[x]", "_tick_flies": "[x]", "_plague_burst": "(no plague on the Emperium)", "_bulwark_hit": "[x]", "_overload_shot": "[x]",
        "_excal_shot": "[x]", "_queen_strike": "[x]", "after_damage": "[x]", "_final_experiment": "[x]", "lasting_field": "[x]", "gungnir_strike": "[x]", "destroyer_grenades": "[x]", "_echo_fall": "[x]", "arrow_rain": "[x]",
        "_arrow_shower": "[x]", "spear_meteor": "[x]", "catnip_powder": "[x]", "_hatch": "[x]", "raid_finisher": "[x]", "_flat_hit": "[x]", "_bone_general": "(never on the Emperium)", "_aegis": "(never on the Emperium)", "_rail": "(no item)", "_tick_dash": "[x]", "_burst": "[~]", "_carrot_beat": "[x]"}
found = collections.OrderedDict()
for d, _, fs in os.walk(ROOT):
    if os.path.basename(d) == "ui": continue
    for f in sorted(fs):
        if not f.endswith(".gd"): continue
        p = os.path.join(d, f); rel = os.path.relpath(p, ROOT).replace("\\", "/")
        func, line0 = "?", 0
        for i, line in enumerate(open(p, encoding="utf-8", errors="ignore"), 1):
            m = _re.match(r"(static\s+)?func\s+(\w+)", line)
            if m: func, line0 = m.group(2), i
            if _re.match(r"\s*(static\s+)?func\s", line): continue
            for s in SINKS:
                if s in line:
                    key = (rel, func)
                    found.setdefault(key, [line0, set()])[1].add(s.rstrip("(").lstrip("."))
w("## 12. Every function that deals damage (automatic scan, %d functions)\n" % len(found))
w("Sinks searched: %s. Marks: [x]/[~] engine, [ ] missing, (test) debug only, (enemy) not player damage.\n" % ", ".join("`%s`" % s for s in SINKS))
byfile = collections.defaultdict(list)
for (rel, func), (ln, ss) in found.items(): byfile[rel].append((func, ln, ss))
for rel in sorted(byfile):
    items = []
    for func, ln, ss in byfile[rel]:
        base = os.path.basename(rel)
        mark = "(test)" if TEST.search(func) else ("(enemy)" if base in ENEMY else DONE.get(func, "[ ]"))
        items.append("%s %s:%d (%s)" % (mark, func, ln, "/".join(sorted(ss))))
    w("- **%s**: %s" % (rel, "; ".join(items)))
w("")
w("## 13. Hooks that run after every hit or on kill (`damage_enemy` tail, main.gd ~4840-4930)\n")
w("On the Festival main.gd::_kill returns early (meta festival): only hooks called by damage_enemy after it run per Emperium (Legends.on_kill); Uniques.on_kill, player.on_kill, plague death do not.\n")
for mark, t in [("[ ]", "Critical Explosion chain `_ki_chain` (crit + fury_chain + power critical_explosion)"),
                ("[ ]", "`skill_burst` effect: `_skill_burst` splash to other enemies (n/a on a lone Emperium, counts on MVP adds)"),
                ("[x]", "lg_quake: `_encyclo_echo` after Earth Spike / Heaven's Drive"),
                ("[ ]", "`_lethal_crit` and `_assassinate` extra hits after a lethal crit"),
                ("[~]", "`Legends.after_hit` [x], `Rebel.after_hit` (Dragon Tail marks) [ ], `sphere_hit` (Monk spheres) [x], `Uniques.after_damage` [x]"),
                ("[ ]", "`stagger.on_hit` (thor_bolt; no stagger in the Festival), `dots.on_hit` (DoTs from skill hits)"),
                ("[ ]", "Mirror Image shadows `_flush_shadows` after basic hits"),
                ("[~]", "on kill: `Legends.on_kill` [x], `Uniques.on_kill` (never on a festival enemy), `hell_late.on_kill` (toys rift), `encore.on_kill`, `player.on_kill`, `karma.on_kill`, Soul Linker `on_kill` (lg_soul_chain), aspersio burst (not on the Festival)")]:
    w("- %s %s" % (mark, t))
w("")
w("## 14. Skill-specific damage fields (SKILLS data, automatic)\n")
w("Fields besides `damage` that change a skill's damage. [~] = the engine code names the field (automatic text search in calc/engine: read somewhere,")
w("not proof that every skill using it is right); [ ] = the engine never names it, so check it there first, then treat it as missing.\n")
ENG = "\n".join(open(os.path.join(M, "calc", "engine", f), encoding="utf-8").read() for f in sorted(os.listdir(os.path.join(M, "calc", "engine"))) if f.endswith(".py"))
sk = collections.defaultdict(list)
for k, v in S.items():
    for f, x in v.items():
        if isinstance(x, (int, float)) and f != "damage" and _re.search(r"dmg|power|mult|hp_|_hp|burst|blast|echo|splash|bounce|chain|tank|zeny|crush|frail|vuln", f):
            sk[f].append(k)
for f in sorted(sk): w("- %s `%s` (%d): %s" % ("[~]" if '"%s"' % f in ENG else "[ ]", f, len(sk[f]), ", ".join(sk[f])))
w("\nSkills that deal damage without a `damage` field: " + ", ".join("%s (%s)" % (k, v.get("type")) for k, v in S.items()
  if "damage" not in v and v.get("type") in ("fury", "heat", "mirror", "sacrifice", "union", "steel_body", "soul_link", "mild_wind")))
w("")
for mod in ("legends.gd", "uniques.gd", "rebel.gd", "dots.gd", "encore.gd", "paladin.gd", "lord_knight.gd", "thief_arts.gd", "soul_linker.gd", "doram.gd", "homunculus.gd", "homun_combo.gd", "summons.gd", "forge.gd", "hell_late.gd", "job_engines.gd", "sniper.gd"):
    p = os.path.join(ROOT, "core", mod)
    if os.path.exists(p):
        fns = _re.findall(r"^(?:static\s+)?func\s+(\w+)", open(p, encoding="utf-8", errors="ignore").read(), _re.M)
        w("- `%s` functions (%d): %s" % (mod, len(fns), ", ".join(fns)))
w("")
w("## 15. Order of work (proposal)\n")
w("See GAME_DOCS.md, section Próximos passos (the only list that is kept up to date). What 0.2.11-0.2.15 added: PATCH_0.2.15.md.")
open(os.path.join(M, "DAMAGE_INVENTORY.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print(len(L), "lines")
