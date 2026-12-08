# Damage engine (moved from the main doc 2026-12-01)

> 2026-12-07: engine runs game 0.3.4.1 by default (calc/versions/0.3.4.1). Older versions still selectable (`version=`), their
> numbers unchanged. 0.3.x rules ported and missing: PATCH_0.3.x.md. New state inputs: `rule_open` (class rule, default on),
> `card_stars` {card: star}. New st keys: rules, ashura_up, sanctified, support_dmg, stat_pct_raw.

## Damage engine (calc)
- GOAL: every damage source of the game, generic from game_src (no per-build models, no outside runs as targets).
- DAMAGE_INVENTORY.md = the checklist of every damage source in the game code with engine coverage ([x]/[~]/[ ]).
  Regenerate with `py -3.14 calc/make_inventory.py` (exhaustive scans: every function with a damage sink, post-hit/on-kill
  hooks, skill damage fields, unread effect keys). Update DONE/marks in the script as mechanics land. Section 15 = order of work.
  Focus: Emperium damage in our simulator. Must include every damage type in the code (all classes' skills, card procs,
  item procs, uniques, pets, DoTs, combos). Known missing for Monk/Champion: Raging Trifecta/Quadruple Blow, Critical
  Explosion, Asura Strike EX. Reference: in-game Damage details window (Base x target x Damage x kind x Variance x Run).
- festival.py: DoTs (poison, bleed, burn...), timeline, MVP target HP, Ymir; target mode sums parts (fixed a 0-HP precision bug).
- run.py: raid_times, Emperium estimates. web.py: simulate, mvp_fight, mvp_hp, evolve (respects noEvo).
- Native builds: Quadrille (Champion), HP Quadrille; combo and bleed paths are legacy.
- Reference numbers 0.2.15: Quadrille Champion 140.75 Emperium, High Priest 131.52 (0.2.10: 141.36 / 132.02).
- guide_audit.py (builds/model) checks every guide kit; high-priest-advanced FAILS (album/trait/proc totals), pre-existing.
- Real records: `records/<id>/RECORD.md` + source PDF. kagerou_122 = rank 1 Ninja, 122 Emperium
  (0.2.7), calc legacy build `kagerou_bleed_122` (bleed_model.record122) gives 122.7. Since 2026-11-25 the Kagerou advanced
  guide (content_advanced.py + guide_builds.kagerou_advanced, PRIO list in content_advanced) follows it, with Wings of Hel.
- engine/caster.py (2026-11-25): active skills on a lone target, event by event. `caster_avg(g, st, b, T, target)` is added
  to festival() in web.simulate (Emperium total/emperiums, MVP dps). Covers: cooldown loop + SP Recovery chain cast,
  Double Casting / multi cast (Professor x2 sage_double, uncapped, up to 4 copies, +0.2 s each), Hindsight on basic swings
  (tag "hindsight" scales with STR, no combo/Coma), Dragonology haste->skill damage, bolt/aoe_target/projectile/soul_strike/ground
  hit timing, Spider Web (x2 to fire/water/earth/wind for 6 s), boss Status Combo (freeze->wind, stone->fire),
  Elemental Combo (wizard/high wizard or the Elements Pact; COMBO_CAP 10 per 0.1 s; reactions re-enter damage_enemy),
  Lich's Bone Wand Coma (x2 on the boss for 4 s, cd 3 s), pet skill hits (were missing for every class).
  Card/item procs of any skill (2026-11-25): on_basic_hit per landed blow (chance x (1+proc_chance) x blow power, cap
  PROC_POWER_CASTS_MAX), _proc_cast gap 100 ms (600 ground) with held bake^PROC_HELD_POW, proc kind mult (own_proc_mult),
  when-hit procs every TOUCH_EVERY with HIT_ICD; Heal/Envenom/Holy Light stay in festival.py. Procs whose cast type is not
  in caster yet come back in `skipped` (e.g. Quadrille's Thanatos card -> lord_of_vermilion, aoe_self).
  DoTs from skills/procs/pets (2026-11-25): dots.gd on_hit after each skill hit (burn_chance or skill_burn, bleed_chance,
  bleed_stacks, burn_long), burn pool with heat (WEB_HEAT_EVERY under Spider Web), ticks 0.5 s with the igniting skill's
  kind mult and no crit; bleed store x BLEED_STORE, burst at BLEED_BURST_AT cuts or after BLEED_TIME, can crit; pet burn
  (dmg x BURN_ONCE) and bleed. Rows "burn:<tag>", "bleed:<tag>". LIMIT: separate pool from festival.py's basic-hit DoTs.
  Pets complete (2026-11-25): every part incl. `extra`, poison (apply_poison doses/cap/growth), Thanatos echo
  ("pet:thanatos:<skill>", own skill mult, no double cast), frail (Gloom/Randgris, max with Meltdown, also in festival.py),
  PET_POWERS (War Cry dmg, Moonlight aspd) as average uptime in player.state (st["pet_power"]). caster.py also applies
  Meltdown's acid_frail to skill hits now (basic swings keep it up).
  Shared target (2026-11-25, step 1 of the merge): festival() returns situ_avg (hit-weighted mean of Signum, Meltdown/pet
  frail, poison corrode, Agony, Vengeance, Ymir) and web.simulate passes it to caster_avg(shared=...), so skill hits see the
  same target debuffs as basic hits. STILL SEPARATE: DoT pools (basic vs skill), Lex marks consumed by skill hits,
  Judgment on holy skills. Full merge = one event loop for both modules.
  melee_arc + aoe_self (2026-11-25): one hit on a lone target, melee_element (weapon element if the skill has none),
  melee_arc poison (apply_poison dmg x POISON_DPS). Still not: zeny cost/power (mult 1), Ignition detonate, Bowling packed,
  Envenom EX poison_burst in caster (festival has it).
  Also (2026-11-25): backstab (blink_chain on a lone target, BS_REPEAT, escalate growth; no lg_backstab / escalate crit),
  issen (Killing Strike + HP x hp_power), jupitel (hits 0.075 s), sightrasher (waves), gravity (0.3 s ticks + implode),
  drill (hits x boss_mult), ice_trail (Frost Diver), cart_cannon (one blast; forge heat not yet). (the rest of the types came on 2026-11-30, below).
  Monk combo chain native (festival.py monk_combo, rewritten 2026-11-30): rolled per LANDED BLOW (on_basic_hit), not per swing; a generator
  runs the steps on the game's clock; each hit runs on_basic_hit (procs, DoTs); Chain Crush uses skill_mult_for (not the proc
  multiplier) and has no cooldown check. The first version (pushed 2026-11-25) had those three wrong. Not yet: lg_berserk fury beyond
  its start chance. champion_combo still uses combo_model.
- Test build (tests TestCaster): Professor from the HP Quadrille gear + Lich's Bone Wand, Elements Pact, Mistress:
  Coma ~37%, Elemental Combo ~3% (reactions sit at the 10/0.1 s cap). The engine follows the game code;
  no outside run is used as a target (user, 2026-11-25).
- READ TRAP: DAMAGE_INVENTORY marks are coarse. Before telling the user something is missing, check it with the engine (build a state with
  and without it). On 2026-11-26 EDP and Katar Mastery were wrongly reported as missing: `bonus` fields of every skill are read generically.
- player.weapon_feel (2026-11-30): relative to the job's own weapon kind (was always knuckle, wrong for every non-Monk class).
- web.add_log(tl, log, g): merges caster hits into the meter timeline; with g it also recounts the Emperiums per frame.
- Cast types added 2026-11-30 (caster.cast_hits, one lone target in melee, formulas from skills.gd/main.gd, tests TestCastTypes): line, finger, asura,
  meteor, soul_breaker, full_strip, steal, charge, boomerang, axe_tornado, shield_chain, falcon_assault, kunai_boom, acid_terror, warmth, gospel, orbit,
  radial, huuma_storm, petal_rain, kick (stance rolls per landed blow + Kick Fury streak), flying_kick (never cast at a target in melee: 0).
  Fight state in `cx` (spheres, kunai, souls, echo, auras). cast_hits returns None when the game's cast fails; the caller retries in 0.1 s.
  Approximations: forge from engine/forge.py (2026-12-02, below), neutral ammo, hero standing 0.5 + 0.7 from the target (Ruwach's orbs pass outside it), Gospel only smites,
  spheres do not change basic_mult while spent, Kick Fury not on festival basics, blocked hits never happen.
- Also 2026-11-30: skill_weights (copied skills and HIGHER_STAT_SKILLS use the higher stat; Paladin hp weight via hp_stat), tank_hp/tank_def, armor, lance_mult
  (mount, spear), Weapon Perfection (x(1+wp) x1.1 roll), Spiral Pierce refine, boss_dmg, shield_mult, Assassin Cross lethal/Assassinate in critf, AMP_AREA_MAX,
  basic_atk with max(STR, INT) for Mace Mastery, job_mult (Smith x2, Bard x1.6), Aura Blade on skills, Spear Mastery charges, Paladin armor multiplier.
- engine/leftout.py: what a simulation leaves out (skills, item powers, procs, class mechanics) -> web.simulate left_out -> red box in the planner (pl-lo, texts lo_*).
  When a mechanic lands, remove it from JOB_GAPS / add it to HANDLED_FX there. An empty list means no KNOWN gap, not "exact".
- Doram animals (2026-11-30, caster.py typ "doram" + spawn/animal/burst events, player.summon_hits/summon_aspd/move_share, _core_summon): Picky Peck,
  Scar of Tarou, Arclouse Dash, Lunatic Carrot Beat. Check (not a target, nothing was tuned): the user's Spirit Handler XPGDSCCS went 80.2 -> 120.34
  Emperiums; their video shows 120 on 0.2.13. Not yet: lg_picky_chain, lg_spear_meteor, lg_carrot_stun, lg_catnip_powder, sea_wave (Spirit of Sea).
- Not read by the engine: player titles with effects (TITLES), Homunculus auras.
- Rest of the damage skills (2026-11-30): Bio Cannibalize plants, Blitz Beat (auto_blitz), Preserve copies, Rogue copy x2, Counter Kick and Auto Counter (on each
  touch), Martyr's Reckoning, Mirror Image EX shadows, Two-Hand Mastery swing, Critical Explosion (crit + ki chain), Union, Heat Barrel (standing still, full
  coins), Provoke, Holy Cross mark, Intimidate fear, Sniper prey, Infiltrator (u_sonic), Envenom EX burst. Powers = player.cycle (duration / recast).
- One poison pool (first step of the merge): caster(ext=True) returns `ext` (poison doses, Envenom EX and Infiltrator bursts) and festival(ext=...) runs them on
  the target's poison; web.simulate does festival -> caster -> festival. Bleed and burn pools are still separate.
- Check against the meter inside the game export (doc.dmg, rows and bosses; only to see WHICH sources exist, never to tune): the user's Paladin A1B86Z75 on MVPs
  basic 67 / bleed 28 / burn 2 %, engine 81 / 18 / 1 %. Both old doubts were explained 2026-11-30: Grand Cross (auto) = the build's max HP (Immortal Stew was not imported);
  Infiltrator = 1 to 53 % per MVP in the export itself (few bursts per fight), and the code formula gives the engine's 49 % on a still target.
- The game export's sheet (doc.sheet) checks the engine's STATE exactly, same version needed: Spirit Handler XPGDSCCS damage +404K%, crit x14.35, skills
  x125.23 / x253.13, support +2199%, cooldowns all equal. Skill cards (doc.skills[].card.lines Damage) = skill damage x skill multiplier x damage.
  Use it first whenever a build looks wrong. Max HP of the sheet is imported (acct.hp -> acct.stew at the first simulation).
- A friend's Professor (wander) did 124 Emperiums on 2026-11-24 (0.2.10/0.2.11): Elemental Combo 61 %, Coma 39 %. His build is not available; before 0.2.13 combos
  counted the target bonuses twice, so that number may not be reachable now (hypothesis, not tested).
- STILL MISSING: class systems (Soul Linker spirits, Edge/parry/riposte, Royal Guard blocks and reflected damage, weapon
  marks, homunculus, traps and hunter mark, charms); most uniques and legendary powers (Golden Axe, Glacial Heart...); Spirit of Sea wave;
  on-kill hooks; titles; burn_core; the 0.2.15 list in PATCH_0.2.15.md (some of it is done: Spear/Two-Hand mastery, Aura Blade
  on skills, Paladin weights and armor, Holy Cross mark, Sharp Shooting, blitz_amp, Rogue copies, Mirror Image EX shadows, Union DEX). Exact list: DAMAGE_INVENTORY.md.
- ONE EVENT LOOP, ONE TARGET (2026-11-30, step C / Proximos passos item 3; supersedes every note above about "shared", `ext`, caster_avg, situ_avg, separate pools):
  engine/target.py `Target` = HP, marks, debuffs and DoT pools, per hit in the game's order (main.gd::damage_enemy); festival(b=build) is the one loop and drives
  caster.py's `Caster` (next/step/on_blow/on_spawn) in time order with swings and DoT ticks. Without b festival() is the basic-attack side only (optimizers; Quadrille
  140.75 identical). `caster()` alone still exists for tests. web.simulate = 3 whole fights (pet phases + seeds) averaged; parts are their mean, the timeline is the first.
  Rules now shared: Lex spent by any skill/proc/pet hit; Judgment from any Holy hit (2/s, fades after JUDGMENT_FADE); acid_frail one value (max of Meltdown, pet, Acid Terror);
  Signum x SIGNUM_UNDEAD and vs_undead on undead/shadow; Full Strip, Status Combo, web, weak_bonus on every hit; Coma on every hit and DoT; one blood pool (burst = last cut's
  tag and multiplier), one burn pool (dots.gd main/rest tag); kick streak on basic hits; Aspersio basics are Holy (basic_element); overkill of skills is lost and each Emperium
  break resets marks, DoTs, heat, Coma, kunai, web, frail; a new Emperium one frame later, hits in between are lost, later ones (bolts retarget) hit the new one; the pet
  marks/frails/judges at its own time. Burn/bleed chances are rolled when skills are in the fight (the tag matters). Also: spear_bleed on lance skills, Ninja fire without burn_power.
  Martyr's Reckoning (explains the Paladin bleeding): main.gd does base = martyr, again = 1.0 AFTER vs_boss/Doom/vs_mvp, so the hit loses those bonuses (x2.26 here) while the
  bleed tick gets them; the engine was giving them to the hit as well (st["vs_core"]). Approximations left: touch of the Vengeance pact and Signum recast at swing resolution.
- Reference numbers before -> after the merge (0.2.15, Emperium): Quadrille evaluate 140.75 -> 140.75 (planner round trip 140.60 -> 140.69: pet mark at its own time, pet/proc damage counted);
  High Priest 131.46 -> 131.52 (Holy basics stack Judgment; planner 133.98 -> 134.13); Spirit Handler 120.34 -> 120.89 (Coma row 36 -> 42 %: its cooldown sits on the enemy, so it is ready again on each new Emperium;
  breaks cost ~1.0); Paladin JSDEQ89C 65.39 -> 63.85 and A1B86Z75 66.91 -> 65.09 (Martyr rule alone -1.6 / -1.8; bleeding 16.4 -> 28.6 % and 17.7 -> 31.6 %);
  Whitesmith 57.56 -> 57.44 (overkill and resets); Assassin Cross 65.46 -> 66.08 (skill poison at its own times; breaks cost ~1.7); Professor A5PFLZ56 92.80 -> 92.60 (burn 17 -> 6 %:
  heat restarts at each break; Coma up, also on DoTs). Causes marked by ablation only for High Priest, Paladin and the cost of breaks; the rest is read from the rows.
- UNIQUES AND LEGENDARY POWERS (2026-12-01, Proximos passos item 4): engine/uniques.py `Uniques`, driven by caster.py on the same event heap ("call" events), hooks in the
  game's places: mult() before the hit (direct hits; stays in the DoT base), Target.after (Uniques.after_damage / Legends.after_hit, every non-DoT hit, also festival.py's),
  ublow() per landed blow, swing(), cast() after the hero's own casts (damage skills, Heal, buffs, Signum, powers: `aux`), touch(), timers, killed(). Flat hits = Target.flat.
  Target state (reset per Emperium): night_until (Dark Rune), track_until (Crimson Bolt), bound_until (Eswoo). Drop charges (Stalker) sit on Target.loot_* but belong to the hero.
  kind(): AUTOCAST_TAGS / _MAGIC / _INT, MAGIC_TAGS, u_owl / u_flies (proc_kind_mult), gungnir, u_clones, in main.gd's order. This also fixed Hindsight (it is in AUTOCAST_INT_TAGS:
  skill_mult_int x base level; the engine used the plain skill multiplier) and boss_dmg (by tag: not on procs of Sharp Shooting).
  61 effects: 23 u_ + 23 lg_ simulated, 9 give nothing on the Emperium, 2 deal no damage, 4 out. List = leftout.HANDLED_FX; test TestUniques.test_nothing_missing_is_silent fails when a new patch adds an effect nobody classified.
  GAME FACTS (do not re-derive): the Emperium's touch is `touch` damage, _take_damage skips dodge, block, parry, Uniques.hurt and the Bulwark gain for it, but after_hurt (Tiger) runs;
  main.gd::_kill returns early for a festival enemy, so Uniques.on_kill / plague / player.on_kill never run there, only Legends.on_kill; _bone_boss skips festival enemies. So
  NONE_FX (nothing on the Emperium, shown in the box as "No effect on the Emperium"): u_reaper, u_bone, u_aegis, u_goldbug, lg_masamune, lg_muramasa, lg_carrot_stun, lg_fkick, lg_kaiser.
  The Festival starts with run_zeny 0 (start_run) and the build does not bring it: a skill with a zeny cost hits x0.85 (MAMMONITE_BROKE); bank_power / Golden Axe use the account's bank.
  New account fields in the Lab (Character tab): acct.bank (shown with Mammonite), acct.bash_kills (shown with Mysteltainn); empty ones appear in the box as "Fill in".
  ASSUMPTIONS: R is pressed when the shot breaks the Emperium and once before the end (Railgun, Excalibur), at each level for Imperial Guard (only its idle charge exists there); every
  charge starts at 0; standing still (Wings of the Queen charge only from wind hits); timers start at a random phase, Dark Rune with the fight.
  STILL OUT: lg_firewall (ring that follows the hero: depends on where you stand; Fire Wall counts as the normal one), lg_lyre / lg_whip (need songs and Bis), lg_molten (forge.gd::molten ground zone, still out; flagged as an item).
  Arrow Shower rewritten (max_hits 2 per rain on one target, EX 2 rains; the engine counted every arrow, far too much). Silvervine Stem Spear rolls its element. Raid finisher after
  Back Stab. Own Heal casts when it smites (row heal_own).
  Not checked against a real run: Crown of Maya (u_maya) is by far the strongest on a lone target by the code (INT multiplier x base level x summon hits), no export has it.
- Reference numbers before -> after item 4 (estimate off, the build's own account): Quadrille evaluate 140.75 = (no build loop), planner 140.69 = (path estimate 140.80 -> 140.87: own Heal);
  High Priest 131.52 =; Spirit Handler XPGDSCCS 120.89 =; Paladin 64.04 / 65.30 = (no such item); Whitesmith RY8F516F 57.44 = (Golden Axe pays no zeny; bank 0; with bank 100k 59.65,
  1M 61.08), Z94PX5RM 58.92 =, YGYPAV3M 60.59 -> 60.16 (Glacial Heart +0.05..0.07, zeny rule x0.85 -0.50); Assassin Cross KB376VKY 66.08 -> 66.10 (the Infiltrator seal's own hit);
  Professor A5PFLZ56 with the 40 min estimate 92.60 -> 93.23, own account 88.70 -> 89.28 (Encyclopedia soul: Earth Spike echo). Causes by ablation for YGYPAV3M; single change for the others.
- POWER DURATIONS (2026-12-01, item 5 start; every version 0.2.7-0.2.15 has it): Player.add_power multiplies by duration_mult what skills.gd v("duration") already multiplied. player.cycle =
  duration x dm^2 (Union, Critical Explosion, Martyr's Reckoning, Steel Body); Warmth auras and Gospel too (caster.cast_hits); pet powers (War Cry, Moonlight) time x dm. Steel Body counts by
  its uptime (st["steel_up"], 100% on Quadrille). Provoke is now an event on the target, not an average in st["vs"]: v("duration") x TAUNT_BOSS 0.75 (dm once, it is on the enemy),
  x (1 + vuln) on every hit and DoT, gone with each Emperium; EX marks again every 1.5 s while its power lasts; a Paladin's own hits x1.25 on it (caster umult). Tests TestPowerDurations.
  Reference numbers: Quadrille, High Priest, Spirit Handler, Whitesmiths, Assassin Cross, Professor unchanged (no such skill, or already up 100%); Paladin A1B86Z75 65.30 -> 65.15 and JSDEQ89C
  64.04 -> 63.99 (Provoke lost at each break; their Martyr was already up the whole fight: 144 s -> 361 s of power). Measured on bare kits (DEX 20 and 120): the duration itself changes no score, all of these powers were already up 100%; only Provoke moves (-0.05 to -0.13). Pushed cdff1ef (2026-12-01, user approved).
- MISSING HITS, DONE 2026-12-01 (all 8 below are in the engine, tests TestMissingHits; pushed 76d59b2; backup before: builds/archive/calc_backup_2026-12-01_prehits). st["blows"] = [(power, chance)].
  Numbers before -> after: Whitesmith RY8F516F 57.44 -> 58.03, YGYPAV3M 60.16 -> 60.95, Z94PX5RM 58.92 -> 59.53 (procs roll with the swing's power on extra blows too); Assassin Cross KB376VKY
  66.10 -> 66.49 (left blow +0.26, its mods at the mastery's share the rest); Paladin JSDEQ89C 63.99 -> 63.97, A1B86Z75 65.15 =; Quadrille, High Priest, Spirit Handler, Professor =.
  The KB376VKY export confirms the left hand ("Off-hand 138%" = 0.2.12 formula, uncapped overlevel). The Lab's TOTALS panel has the mastery too since 2026-12-01 (offhandShare).
  1. festival.py/caster.py `blows` -> list of (power, probability): mains floor(flow) + a (power, fraction) blow when 1 < flow < MAX_SWING_HITS (today int(round(mains))); doubles with their fraction as
     probability; DoT doses/chances x probability (not raw x fraction); the last-blow trick `frac = pw0` also wrongly treats a 0.5 extra as a half chance. on_blow gets st["power"] (player.gd
     _hit_power is the swing's power for mains, extras, doubles and left hand), not the blow's own power.
  2. Left-hand weapon: melee classes only, one more basic hit per swing, basic_atk x offhand_mult (item offhand_full 1.0, else 0.5 + left_hand_mastery "offhand"), + on_basic_hit. The same share
     scales the left weapon's mods (player.py uses .5 always; equipment.gd:418 uses offhand_mult). Planner totals use rules.offhandShare.
  3. Ranged (def.basic.ranged): extras = extra_count (mods.count) only, no melee_hits; arrows have no double hits, bullets do.
  4. skills.gd v() for a Ninja, not procs: thrown skills x (1 + mirrors x mult) with mirror_image_x (= 1 + st["shadows"]); fire ninjutsu x (1 + burn_power). Not in 0.2.8/0.2.10.
  5. Projectiles on a lone target: all `count` shots hit (fan 0.12 rad, size + 0.7 radius; muzzle 0.75 ahead); `boomerang` hits again on the way back; arrow_vulcan crescendo (1 + c x i) and finale on the
     last; acid_terror_x leaves its raw `acid` (main.gd::_shot_land); huuma_form dmg on throw_huuma; Holy Light procs (festival.py) hit int(count) times; throw_shuriken_x hunt streak +HUNT_STEP per hit, HUNT_MAX.
  6. radial: every shot whose path passes within 0.7 + size x sqrt(area) (angle TAU i / count, start 0.75 ahead), not only the first. orbit: huuma_form dmg, count, range, speed.
  7. Back Stab EX escalate: k = min(i, 7): crit +0.1 k, crit damage x 1.12^k (crit_bonus / crit_dmg_bonus in damage_enemy; thresholds use the plain crit damage). Not on the raid finisher.
  8. proc Fire Wall: zones tick on one grid (zone clock); at most PROC_ZONE_STACK 2 hits per tick and enemy (first tick of each zone at 0.05 s on its own). Not merged (knock 4).
- BARD / CLOWN AND DANCER / GYPSY (2026-12-01, user asked to check every skill and interaction; pushed 76d59b2). Game facts: one class (id clown, name_f Gypsy); the book (songs or dances) is the
  hero's gender or choice (performer()); skills_dance in CLASSES. Checked one by one, engine = game code now:
  | Thing | Rule (code) | Where |
  |---|---|---|
  | Songs / dances | all owned ones (SONG_ORDER, EX first) play during the fight, no cast; buff songs (Bragi haste, Sunset aspd) x bis_mult on the Bis: averaged (25% of the time) | player.state st["song"] |
  | Beat / Bis | beat every 0.5 s from t = 0; Bis every 4 beats (bis_faster lowers it, min 2), 0.5 s long | caster beat() |
  | Bis damage | every direct hit x2.5 (BARD_BIS), basic too; in the DoT base, not on ticks | caster performer() via umult |
  | Bis casts | Dissonance and Scream at song_cast x2 (bis_mult), Musical Strike and Arrow Vulcan once more; no double cast, no cooldown | song_cast() |
  | Song power | Dissonance / Scream x (1 + song_dmg) x (1 + 40% per other song or dance) | cast_hits v() |
  | Notes | Musical Strike: a note per hit (0.1 s gap, 5 max, 6 s, lost with the Emperium), x (1 + 30% per song); Dissonance, Scream, Arrow Vulcan +25% per note | Target.notes |
  | Arrow Vulcan | +1 arrow and +40% per Bragi / Sunset / Service / Scream (max 2); x (1 + 25% per song); crescendo 8 / 10% per arrow; finale x1.5 / x2 | cast_hits, performer() |
  | Service for You | each beat moves cooldowns by relief x support (x bis_mult on the Bis), capped CHAIN_CUT_MAX 35% of each | cut_all() |
  | Tarot (Dissonance EX, each Bis) | Hanged Man freeze mark; Tower x5; Temperance x0.5; Devil frail 30% 6 s + x2 shadow; Sun +40% damage sum 6 s x duration; Wheel two more | tarot() |
  | Dancer's Whip (lg_whip) | bis_mult +25% per dance; 1 + dances hits of each Bis drop a step with the hit's base (neutral, tag lg_dance_step) | whip() |
  | Bragi's Lyre (lg_lyre) | Bis: 1 s off cooldowns, basic-hit procs x2 | beat(), blow() |
  | Scream stun / knock | never on a boss | - |
  Out: Ensembles (need a Bard and a Dancer together), songs from party members, ammo elements (neutral arrow assumed for every archer), range of the dances.
  Lab: Service for You and Scream were missing from the class (make_planner_data own_skills now adds skills_dance). Bare kit Gypsy 27.12 -> 35.11 Emperium, Clown 35.16. Tests TestSongs.
  JOB_GAPS has no clown / bard line any more; lg_whip / lg_lyre handled. Still out of uniques / legends: lg_firewall, lg_molten.
- Data dump caveat: game_data fields that point to a const come out as null (e.g. over_dmg_step: BOLT_EX_STEP);
  stats.skill_value maps that one.

## How to check the engine against a real build (2026-11-30)
- Decode a game code: GET https://relay.midgardsurvivors.com/b/CODE -> "MSB1." + base64url(gzip(JSON)). Useful blocks: sheet (state numbers), skills[].card
  (per skill damage, cooldown, bonuses), dmg (whole-run meter: rows, bosses with tags), auto (priority/banishes), run, gear, ver.
- Order: 1) sheet vs state(); 2) skill cards; 3) dmg.bosses rows to see which SOURCES exist (never tune to the amounts: run levels, MVP elements, movement).
  Only exports of the engine's version compare exactly.
- The planner state of an imported build is localStorage["msg-planner-current"]; run it with web.simulate in Python to see every row.
- Videos: frames of a LOCAL video can be read (<home>/Videos/ffmpeg-7.1.1-full_build/bin/ffmpeg, use -nostdin); YouTube videos cannot be watched,
  only title, description and links.
- Reference builds: XPGDSCCS Spirit Handler (engine 120.89, the user's video 120), JSDEQ89C / A1B86Z75 Paladin 0.2.15 (68.2 / 68.7), E45SDPPZ Paladin (120.8), RY8F516F Whitesmith (57.4),
  KB376VKY Assassin Cross (66.1), public A5PFLZ56 Professor by Aerith (92.6 with the average run). Quadrille Champion 140.75.
- Closed 2026-11-30: Paladin bleeding lower than the export = the Martyr rule above (code, not tuned; now ~27-31 %).

## Paladin buffs, shields and Sleipnir: DONE 2026-12-01 (engine and Lab; tests TestPaladinBuffs; pushed 9a4e4ac; backup before: builds/archive/calc_backup_2026-12-01_prepaladin)
| Thing | Rule (code, 0.2.15; buff_v2 is a debug switch, off; paladin_v2 is on) | Where |
|---|---|---|
| Shield | skills.gd "shield": (amount + amount_hp x max HP) x support_mult x (1 + grace_shield) x (1 + 0.5% x VIT) (Kaite x kaite_power); First Aid's bandage; pet shields. A cast fails while the shield is over half of the new one. The Emperium's touch skips it, so it never drops | player.state shield_hp / shield_src / hp_scale |
| scaling_hp | max HP + shield: Martyr base (every hit), hp_stat (Paladin weights), when-hit proc HP root, tank_hp, Asura EX, Killing Strike hp_k. A Kyrie proc (Solider Card) raises it in the fight | st["hp_scale"], caster cx["hp"] |
| Endure EX up | when-hit procs +100% (SHIELD_X hit_proc), reflect +100%; Gospel up: when-hit procs +50% | shield_hit, caster.gospel_hit |
| Provoke power | +6 / +14 armor x (1 + buff power + Grace if the skill is own) x (1 + DEX_SUPPORT x DEX), v("duration") x dm (cycle): caster.armor(t) -> paladin 1.5% per point, tank_def; Martyr EX 0.3% per point | st["provoke_armor"] |
| Martyr | martyr_pct fixed at the cast. ASSUMPTION: Provoke is cast before Martyr (player's choice, off/hold buttons); the other order costs ~4.5 on E45SDPPZ | st["martyr"] pct, mult_at |
| Gospel | a verse of 8 each `every` s from 0.3: might / guard / haste = 5 s x dm, mods x power_mult (no Grace; damage 25% buff power, 50% DEX); frail = Signum value 0.2, 4 s, max with Signum, gone with the Emperium; heal and slow nothing; smite x2 | caster verse(), Target.might / gos_until, st["swing_haste"] |
| Reflected touch | player.gd::_take_damage reflects touches (damage 1), x2 on a monster provoked by a Paladin; each is a Royal Guard charge: 5 = Judgment (basic_atk x 8, holy, grand_cross) and Shield Chain EX keeps a hop each (max 5) | caster touch event, charge() |
| Sleipnir | main.gd: every hit and DoT x (1 + gallop_bonus), min(40%, 10% x (3% x AGI + move mods)) while moving + 1 s. Moving costs nothing in the Festival (any stick input counts), so it is counted; Heat Barrel (stand still) sets it to 0. Grey line under the result (left_out kind "move", text lo_move) | st["gallop"], Target.gallop |
- JOB_GAPS has no paladin any more: blocked hits and martyr_wave / spear_line (other enemies only) give nothing on the Emperium. Union uses the same power_mult (power_boost = gear, sets, cards, dishes).
- Lab totals: planner.js offhandShare() = OFFHAND_SHARE + Left Hand Mastery with over-level growth, offhand_full items 100% (rules.leftHand, rules.offhandFull from make_planner_data; same rule in
  planner_audit.offhand_share). KB376VKY (mastery 61): left weapon 50% -> 183%.
- Numbers before -> after (estimate off), cause by ablation: Paladin JSDEQ89C 63.97 -> 68.21 and A1B86Z75 65.15 -> 68.69 (Provoke's armor +314 / +216; no shield skill; reflect 0.00); E45SDPPZ 94.54 ->
  120.80 (game 119-126; the link has stew 0): without the shield 111.73, without Provoke's armor 112.16, without Gospel 117.53, haste 0 (Martyr ignores the swing's power), reflect ~0. With everything off it
  gives 94.99: the Solider Card's Kyrie (+13% base). Its three runs go 119.0 to 121.0 (Gospel's verses are random). Professor E2CDCX2F 104.71 -> 105.63 (gallop +37.3%; shield 0.00), 106.16 with the run
  average (the user's screenshots: 106). Quadrille 140.75, High Priest 131.52, Spirit Handler 120.89, Whitesmiths 58.03 / 60.95 / 59.53, Assassin Cross 66.49: unchanged.
- E2CDCX2F: the gallop is the missing x1.36-1.40 of the pet, Spider Web and Stone Curse rows (+37.3% here). That closes the old doubt; the rest of the absolute gap was not checked.
- Found, not fixed (out of scope): st["hit_mult"] and kind_heal_hit (festival.py's Heal when touched) have no Retaliation pact (chance and HP root); caster.py's when-hit procs have both.
- Tests 119 OK; guide_audit only high-priest-advanced fails (argiope_card, cookie_xmas_card: pre-existing). Checked in the local preview (E45SDPPZ 120.8, E2CDCX2F 106.16 and its line, totals of the
  Assassin Cross), console clean. The built site also holds other sessions' pages (beginner pages, icons.css): look at the diff before a push.

## Stalker and Star Gladiator complete (2026-12-02)
Audit of every damage path of both classes against the 0.2.15 code (details in docs/MECHANICS.md "Stalker / Rogue", "Star Gladiator"):
- Stalker: Back Stab, Raid (+ finisher), Double Strafe, Envenom, Throw Stone, Steal, Full Strip (strip + loot), Drop loot (+4%/charge on all hits
  and poison), Intimidate (own growth + fear), Preserve, Rogue copy x2, Strip Arrow, Soul Breaker were already in. ADDED: player.py
  plag_copies() = 3 active + 1 shared copy for Rogue/Stalker (1 for others), at most 2 multiplier copies (sn_mult), cut copies leave the
  skill list; Blitz Beat from a card proc (cast_hits "passive" + falcon_passive; pcast no longer skips it). Build Lab: Plagiarism cap
  3 + 1 for Rogue/Stalker (planner.js plagCap, importer), note text in 4 languages.
- Star Gladiator: kicks, stances, Kick Fury, Union, Warmth Sun/Stars, Hatred, Star Fists kick_cap, Star of Blessing were already in.
  ADDED: Mild Wind (player.py st["mild"] = (duration, period); festival.py picks st["mild_el"] = first best of skills.MILD_ELEMENTS
  vs the target; caster.basic_el(st, t) replaces every weapon_el use; web row_el basic shows it; leftout no longer lists it).
  On the Emperium (neutral) it changes nothing, as in the game.
- Tests: TestStalkerStar (plag caps, 4 copies in a fight, Mild Wind on neutral / water / undead). 122 + 3 OK.
- Optimizer: calc/optimize.py (any class; Build Lab rules ported; see its docstring). Results in builds/model/out_opt/<class>.json/.log.

- 2026-12-02: Stalker DoTs x (1 + Intimidate fear_vuln) (thief_arts.gd::hit_mult): Target.fear / fear_until / fear_dot, set by caster's Back Stab. Test TestStalkerStar.test_intimidate_on_stalker_dots.
  Engine Stalker 128.23 -> 131.36 at Lv 565, bleed 58% -> 86% (game 4CC4NF3H ~83%). Full suite 125 OK after the other session updated the Blitz Beat test (e17d147).

## Forge (Blacksmith / Whitesmith), 2026-12-02
- engine/forge.py `plan()`: the forge lives through the whole run, so the 60 s fight sees its steady state. Target counts heat gains in the fight (basic /
  skill hits, one per FORGE_HIT_GAP 0.12 s, festival.py `forge_gain`); plan runs 3600 s of forge on those rates (exponential gaps, seed 7) with breaks and
  Over Thrust EX vents. web.simulate: b["forge"] = time-average levels over the weapon refine -> player.state (weapon refine mods at refine + forge,
  interpolated; skill_dmg FORGE_SKILL 0.03 and basic_dmg forge_basic per level of refine + forge), dmg_mult x (1 + time-average mpt power),
  part `forge_blast` = blasts/s x 60 x mean (3 + 0.8 x level) x basic_atk x dmg_mult x critf x vs (label pt_forge_blast in planner.js).
- Approximations: rates are averages (no burst timing); the blast is post-hoc (not in the timeline, about 0 % of damage: 1 break per ~60 s); lg_molten
  and tempers (forge.gd::temper) still out. Test: TestForge.
- Check (public build WEDE7KHU, Whitesmith claimed 110 in game): 103.44 without forge -> 104.44 with it (forge +0.99 over +20, mpt 0.27). The rest of the
  gap is most likely the Mammonite EX bank (an input the export does not carry).
- 2026-12-02: Back Stab chains block each other (skills.gd "backstab": cast fails while player.blinking; player.gd:1416 retries after min(0.15, blinking);
  main.gd::_blink_step ends with blinking = min(blinking, 0.12)). caster.py `blink`: no own cast and no double cast until last stab + 0.12 s. Before, the engine
  cast Back Stab EX every cooldown (0.36 s): 480 casts + 367 copies in 60 s instead of ~41 -> totals ~25x too high. Checked on the real export 4CC4NF3H
  (Stalker Lv 490, own run boons): game 119 Emperiums / 3.86Sx, bleed 83% / Back Stab 17%; engine now 121.30 / 7.96e21, 81.8% / 17.5% (before both fixes 130.78 / 1.94e23).
  The remaining ~2x is spread evenly over every row (basic, Lex, Envenom, Full Strip, Back Stab): a common multiplier, not found yet.
  Engine Stalker build out_opt/stalker_state.json Lv 565: 128.23 -> 123.57. The optimizer picked it under the old rules: re-run calc/optimize.py stalker.
