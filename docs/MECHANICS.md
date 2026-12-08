# Game mechanics from the code, any class (moved from the main doc 2026-12-01)

> 0.3.x NOTE (2026-12-07): this file was read from game 0.2.15. Patches 0.3.0-0.3.4.1 changed: level-up picks (x2 from Lv 1,
> x3 from 99, x4 from 200, x5 from 300), Plagiarism (2.0: one attack + one support copy, Stalker two of each, copies count as own
> skills), Stalker Double Strafe (fear, Loot, extra arrows), Kagerou charms (3 types, 5 with Mirror Image EX, Triple charm),
> Star Gladiator (Constellation, Union grows past the cap), Forge tempering (never makes a hit worse), card chance (LUK 0.8%/pt),
> attribute % cap +60%. Details: PATCH_0.3.x.md and patches_raw/news_0.3.*.txt. Recheck a section against scripts_0341 before using it.

## Proc / auto-cast mechanics (from player.gd 0.2.15; any class)
- Preserve (Rogue/Stalker passive, player.gd ~2356): on a basic blow, chance plag_proc x (1 + effects.proc_chance); plag_proc 0.08 + 0.03/level.
  Casts a RANDOM copied (Plagiarism) skill that has "damage" (copied buffs are never cast, they are always on). Cooldown PRESERVE_CD 0.4 s.
  Goes through _proc_cast with the Preserve level; uses the skill's _x (EX) version and level if owned, else max(Preserve lv, skill lv).
  => proc_chance (gear, Odin altar) also raises Preserve. Desc: its damage grows with the basic attack.
- Hindsight: chance hindsight x (1+proc_chance), cd HINDSIGHT_CD, random of HINDSIGHT_SKILLS.
- _proc_cast (player.gd 2552): per-skill gap PROC_GAP_MS 100 ms, ground skills PROC_GROUND_GAP_MS 600 ms; blocked procs are saved and
  the next cast is baked by (1+saved)^PROC_HELD_POW. Tag "proc:<skill>". Several different proc skills beat one repeated.
- basic_stat() (player.gd 1993): STR; max(STR, INT) only with mace_mastery.
- Proc-related effects in item data: proc_chance (basic-attack procs more often), proc_dmg (procs hit harder), hit_proc (when-hit procs
  more often), double_cast, chain_cast, weak_bonus, status_vuln, status_chance, burn_power. Top ones: ring_flame_lord and phoenix_ring
  (proc_chance +.5, proc_dmg .2), flame_lord_crown (proc_chance +.25), phoenix_mantle (proc_dmg .25 all procs).
- Pacts for procs: echo (basic-attack procs +60% more often, Hindsight and Preserve too), overload (card/gear procs +90% dmg),
  twin (extra blows also roll procs), frenzy (+40% basic ASPD). Altars: Odin proc_chance +.3 / hit_proc +.3 each.
- Rogue/Stalker job2 (game_data.gd:582): skills back_stab, raid, reject_sword, full_strip, double_strafe; passives snatcher, intimidate,
  gangster_paradise (cards/gear cast much more often and what casts by itself, Preserve too, hits harder), preserve, vultures_eye.

## Souls (equipment.gd / player.gd 0.2.15; any class)
- A soul gives ONLY the source item's `effects` dict (equipment.gd:259 item_effects) and its `proc` / `proc_hit` (player.gd:1207). NO mods/stats, no refine.
  => a soul of an item whose bonus is in `mods` gives nothing for that bonus (e.g. soul_phoenix_mantle: proc_dmg is a mod, effects {} -> empty soul).
- soul_active (equipment.gd:268): off if the source item is worn (has_item), off if soul_open is false; weapon souls need a weapon usable by the class line; class/job-locked items only for that class/job.
- Proc souls worth noting: soul of ring_flame_lord / phoenix_ring (proc_chance +.5), flame_lord_crown (+.25), flame_armor (burn_power +1.0), bradium_* (weak_bonus), morpheus_bracelet (status_vuln .15), bloody_knight_shield (hit_proc .3).

## Stalker / Rogue (thief_arts.gd, player.gd, skills.gd 0.2.15; checked 2026-12-02)
- PLAGIARISM COPIES (player.gd::_copied_now, keep_build_copies; game_data.gd PLAGIARISM_ACTIVE 3, PLAGIARISM_ANY 1, plag_mult_trim):
  a Rogue/Stalker has the 3 active copies of the album (Save.plagiarism_active) PLUS the 1 shared pick every class has (Save.plagiarism_pick)
  = up to 4 copies; any other class only the pick (1). It is the only class with more than one copy.
  At most PLAGIARISM_MULT_MAX 2 copies may be "multiplier" skills (sn_mult: bonus in SN_MULT_FIELDS dmg/basic_dmg/skill_dmg/crit_dmg/double/
  kick_fury/vs_boss/throw_dmg/arrow_dmg/arrow_skill_dmg/aura_blade/melt, a vuln skill or its EX, or a Signum): e.g. EDP, Over Thrust, Aura Blade,
  Blessing, Double Attack, Meltdown, Signum Crucis. A copy cut by that cap leaves the skill list too. Own skills are never copies
  (Double Attack is a Thief passive: no copy needed).
- What copies get: they are in the skill/passive pools (they take a normal skill or passive slot when taken), scale with the higher of STR/INT
  (player.gd::skill_weights), get Grace (grace_on), copied Double Casting gets SAGE_DOUBLE_COPIED. A Rogue/Stalker's own casts of a copy deal
  x (1 + ROGUE_COPY_DMG 1.0) = x2 (not procs). Preserve (plag_proc) casts a random DAMAGE copy from ALL copies, even ones not taken as skills.
- Drop / loot (thief_arts.gd): each stripped enemy (Full Strip), each Back Stab (stab_loot, with Full Strip owned) and each new Strip Arrow strip
  adds 1 loot charge (cap loot_max of Full Strip, +5 with lg_strip_arrow), 8 s (LOOT_TIME); the Stalker deals + 4% (LOOT_DMG) per charge on
  everything (job_engines.mult, also poison via hit_mult). Strip: + strip_taken on the target, half duration on bosses (EX only strips bosses).
  Raid finisher: Back Stab chains of >= 2 stabs cast Raid with st_raid_boost. Intimidate: own_growth on ROGUE_OWN skills + fear (skill hits).
  All of this is in the engine (caster.py loot/strip/fear/raid, target.py loot).
- A Blitz Beat cast by a card proc (Vagabond Wolf Card) works for ANY class: skills.gd "passive" + falcon_passive -> _falcon -> falcon_strike,
  one dive on a lone target (engine since 2026-12-02; before it was skipped).

## Emperium Festival build = a saved run snapshot (main.gd::start_festival, run_save.gd::hero_snapshot; checked 2026-12-02)
- The Festival does not start from zero: you pick one of the saved run builds (Save.tower_builds, max 10, saved at run end with
  hero_snapshot). It keeps the run's level, skill levels, run stats, gear, cards, album, Plagiarism, gods (altars taken), Hel marks,
  karma, Immortal Stew HP, root kills, feathers, soul bonds and endless time; only pacts/dishes/pet can be re-picked (_build_picks).
  Festival: danger 1, 60 s (FESTIVAL_TIME), full HP. So the Festival score depends on how far the 40-min run went (level reached,
  boons, marks, stew), not only on the build. The engine models this with run.py::estimates(minutes, path) (default 40 min, dark).
- Thief line Intimidate on DoTs: thief_arts.gd::hit_mult gives a STALKER's DoT hits (source "poison": bleed bursts, poison ticks)
  x (1 + fear_vuln) on an intimidated enemy (and x loot). Direct skill hits get fear_vuln in damage_enemy (source "skill").
  Back Stab EX bleeds on every stab (bleed_chance 1.0, bleed_stacks 2). In the engine since 2026-12-02 (Target.fear_dot).

## Star Gladiator / Taekwon (main.gd, player.gd, skills.gd 0.2.15; checked 2026-12-02)
- Kicks: stance roll per landed blow (STANCE_BEAT, STANCE_REST), Kick Fury streak cap KICK_FURY_MAX + kick_cap (Star Fists / Fists +10),
  Union = every hit also rolls a stance kick; Flying Side Kick only dashes at an enemy farther than 2.5 (0 on a target in melee).
- Warmth of the Sun: aura hit every 0.35 s on enemies in range (fire, burn_chance). Warmth of the Stars: every 0.45 s a star_fall
  (delayed_aoe, 0.22 s, holy) on a random enemy in range. Hatred of the Stars: vs_boss 0.1 + 0.06/lv. Comfort: armor/dodge only.
- MILD WIND (skills.gd::_mild_wind, best_element; player.gd::basic_element): the basic element (and every skill without its own element:
  the kicks) becomes the best of MILD_ELEMENTS [earth, wind, water, fire, ghost, shadow, holy] against nearby enemies (bosses weigh 12),
  ties -> the first; it wins over Aspersio. Duration 10 + 1.5/lv, cooldown 16 - 1/lv; recast only when < 2 s are left -> always up from Lv 3.
  THE EMPERIUM HAS NO ELEMENT (MONSTERS.item_emperium: neutral), so Mild Wind picks earth and changes nothing on the Emperium; it matters on
  MVPs (water -> wind, undead -> holy...). In the engine since 2026-12-02 (player.py st["mild"], festival/caster basic_el).

## Run XP and level curve (game_data.gd xp_to_next, danger_xp, mob_norm; player.gd add_xp/recompute; main.gd _drop_xp; 0.2.15, checked 2026-12-03)
- XP to next level: int((4 + 5(L-1) + 1.2(L-1)^1.6) x (1 + (L-1)/40)) (XP_CURVE_STEP 40, XP_EARLY_BONUS 0). Lv100 8.2k, Lv200 40k, Lv496 362k per level.
  Total to reach Lv454 38.7M, Lv475 45.1M, Lv496 52.4M, Lv550 74.7M, Lv600 101M. Level grows ~ total XP^(1/3.6): x2 XP = ~x1.21 level.
- Mob XP = base xp x mob_norm.z (each map's spawn average scaled to Prontera, so maps give about the same) x danger_xp = sqrt(1.13^(d-1)).
  Elites/bosses give much more than trash, so kills are not XP. pace_xp 1.0, coop has no cut.
- xp_mult = 1 + mods.xp + mods.curse x CURSE_XP 0.7. Sources: Spore Card xp 0.1 (+magnet 0.15), Orc Baby Card 0.08, shop Battle Manual 0.06/lv (max +30%),
  Bloody Branch curse 0.1/lv (= +7% XP/lv, +35% max). The Oath "Curse -X% HP" on the HUD is oath_curse (max HP only), NOT xp.
- XP goes straight to the player (wisps, _xp_batch) unless the dev flag --gems is on: magnet does nothing for XP.
- Real check (3 Hell 15 prints at 29:20, user 2026-12-03): 126k KO Lv496 = 415 XP/kill, 112k KO Lv454 = 343, 86k KO Lv475 = 522.
  Same XP/kill as Lv496 with 200k KO -> ~Lv567; +80% XP (8 Spore) -> ~Lv588 from 52.4M.
- KILLS ARE NOT XP (main.gd spawn_enemy ~4792, kill ~10325): with enemies >= CROWD_FUSE_AT 0.25 x cap, plain mobs FUSE (4 to CROWD_FUSE_MAX 30 in one,
  hp and xp x fuse) and a fused kill counts as 1 kill outside towers; at the cap, plain spawns are skipped (debt). Faster clear -> fewer fused -> more kills, less XP each.
- Dead Branch (drop 0.25%): 12 mobs with xp x (2 + t/120) (x17 at 30 min); Bloody Branch boss xp x (1 + t/120). Mob trait leader xp x6, risen xp /2.
- Light route (Valhalla): each Valkyrie +15% XP (altar_mods) AND +1 free level (karma._level_up). Dark route (Hel pact): no XP.
- Sleipnir's "all EXP flies to you" and the magnet do nothing for XP (no gems without --gems).
- 7 real exports of user "scholar" (Professor, Hell 15 endless 40 min, 2026-12-03): Lv 499-630 for 131k-281k kills. Same map/route/mult (pay_cave light):
  172k KO -> Lv589 (94.7M XP), 281k KO -> Lv630 (119.5M): +63% kills = only +26% XP (fusion). Base XP/kill (XP / (1+EXP bonus+Valhalla)) ~90-145.
  Full table, decoded exports, export-decoding recipe and the PT-BR PDF: records/xp_runs_2026-12-03/RECORD.md.
- LEVERS TO LEVEL MORE IN A RUN (user goal 2026-12-03: use this to improve leveling during runs). Total XP = sum(mob xp x fuse) x xp_mult, + free levels.
  1. xp_mult is additive: Spore 0.10 / Orc Baby 0.08 per card, Battle Manual +30%, Bloody Branch shop +35% (also +10% mobs/lv -> more spawns/fusion), pet.
  2. Light route: Valkyries early (each +15% for the rest of the run + 1 free level). Dark route gives none.
  3. Dead Branch late: 12 mobs x (2 + t/120) xp -> keep them for the end (x17 at 30 min, x22 at 40 min); Bloody Branch boss x (1 + t/120).
  4. Endless past 30 min keeps danger_xp; more time = more XP, the curve makes each level costlier.
  5. Kill count is not the goal: fused mobs carry the XP. At the cap, skipped plain spawns become fuse debt, but debt is capped at
     CROWD_FUSE_MAX 30 and reset to 0 when a fused mob spawns, so spawns past 30 are lost: a screen stuck at the cap wastes XP. Not measured in a run.
  Not yet measured: XP over time in a run, fused-kill share, branch use. Next step if needed: read run_save mid-run or log HUD level every 5 min.

## Level-up points (player.gd gain_level_pick, _roll_rarity; game_data.gd CHOICE_RARITY 0.2.15)
- Each level banks 1 pick (2 from Lv 99, 3 from Lv 200: pick_levels); a pick's value = banked levels; each option rolls a rarity:
  common 1 step (w 70), rare 2 (22), epic 3 (7), legendary 3 + all stats (1), x the value; LUK moves weight off common
  (CHOICE_LUK_SHIFT 1.2 per LUK, until common weighs 20). So skill levels + run stats are NOT a fixed budget. The optimizer
  (calc/optimize.py) uses 2.69 points per level, the ratio of the two reference Emperium builds (Champion 1510 at Lv 565, HP 1499 at Lv 555).
  2026-12-02: real Stalker exports spend more: Haz 1781 at Lv 522 (LUK 201, 3.42/lv), Chakra 2047 at Lv 668 (LUK 88, 3.07/lv).
  optimize.py budget = (2.69 + 0.0037 x run LUK, LUK capped 250) x (lv - 1), an empirical fit (LUK timing in the run is not modeled);
  a seed state is fitted to the budget at start (spare -> DEX, excess scaled down).

## Forge (main.gd forge_heat / forge_up / forge_break, player.gd recompute, forge.gd::vent; 0.2.15, checked 2026-12-02)
- Jobs FORGE_JOBS (Blacksmith, Whitesmith) with a weapon. Level = weapon refine + forge. Each level: skill_dmg FORGE_SKILL 0.03, basic_dmg forge_basic,
  and the weapon's refine mods as if refined to that level.
- Heat per gain: FORGE_HEAT_BASIC 0.09 (basic hit) / FORGE_HEAT_SKILL 0.06 (skill hit), divided by (1 + FORGE_HEAT_GROWTH 0.08 x level); at most one
  gain per FORGE_HIT_GAP 0.12 s. Heat 1 -> +1 level.
- Going up to `to` breaks with chance step x (to - safe), clamp 0..0.9; step FORGE_BREAK_WS 0.045 (Whitesmith) / FORGE_BREAK 0.06; x MPT_BREAK 0.5 while
  Over Thrust EX is up. safe = item refine_safe; with Oridecon Research max(refine_safe, weapon refine).
- Break: blast basic_atk x (FORGE_BLAST 3 + FORGE_BLAST_PER 0.8 x level), forge back to the floor max(refine_safe, refine), heat 0.
- Cap: FORGE_MAX_WS 20 / FORGE_MAX 15; with Oridecon max(20, refine + FORGE_TEMP_FULL 5). At the cap heat stays full.
- Over Thrust EX (over_thrust_x, forge.gd::vent, cooldown 12): only with temp (level - floor + heat) >= MPT_MIN 3; power MPT_PER 0.125 x min(temp,
  MPT_CAP 8) as dmg_mult x (1 + power) for MPT_TIME 15 s, then the forge goes back to the floor.

## Kagerou / Oboro charms (player.gd::_after_cast)
- Only your own ninjutsu casts add a charm (cards and procs give none), max CHARM_MAX 3; ninjutsu damage x (1 + (0.1 + charm_dmg) x charms);
  Kaihou spends them. A Kagerou with no ninjutsu skill gets nothing from charms (the 3 verified public Kagerou builds of 2026-12-02 cast none).
