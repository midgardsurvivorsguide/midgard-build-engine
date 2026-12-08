# Ninja build research notes (game 0.2.7, decompiled to scratchpad/src via decomp.py, run with `py -3.14`)

Goal: Emperium Festival #1 (single static boss target, 60 s, HP 6000*1.4^k, ranking = emperiums broken; +1 emperium per x1.4 DPS)
plus Hell 15 + Oath 37 survival for 40 min (the festival uses a SAVED BUILD from a run: level, skills, stats).
User is #3 (106) with Kagerou Nv399; #1 jun 117, #2 Zero 111 (Oboro Nv654). Need ~x1.4^12 = 57x to beat 117.

## damage_enemy (main.gd:4407)
amount = base * dmg_mult * kind_mult * el_mult * spread(0.9-1.1, 1.1 if weapon_perfection) * (crit_dmg if crit) * (1.25 if ultra: crit_dmg>=2.5)
 * lethal 1.5 (25% of crits if crit_dmg>=5) * (1+0.01*thor_stacks) * lex ...
base multipliers: vs_boss (effects), vs_mvp (mods, also applies to festival emperium), Uniques.damage_mult, vengeance, agony(+per_ill each poison/burn/bleed), poison corrode,
 Legends.damage_mult, JobEngines.mult, acid, signum frail, status_vuln, boss broken (stun) 1+BROKEN_DMG.
throw_shuriken_x: base *= hunt_mult: +4%/hit same target up to 20 -> x1.76.
el_mult: boss_mark (status applied to boss -> stagger + mark for min(dur,4)*0.5 s): freeze mark + wind = 1.75, stone mark + fire = 1.5. weak_bonus effect adds.
Emperium: neutral element, is_boss, has_meta festival (vs_mvp applies), static.

## player (player.gd recompute 832, _counters 1122)
dmg_mult = (1+dmg+0.02*coins) * (1+risk_dmg) * (1+grade_mult) * job dmg_more(Kagerou 1.2) * 1.08^hel_marks
crit = 0.03 + 0.03*LUK + crit ; crit_dmg = 1.5 + crit_dmg + 0.025*LUK ; crit over 100% -> +1.0 crit_dmg per 1.0
ultra at crit_dmg>=2.5 (x1.25), lethal at >=5 (25% x1.5)
skill_mult (phys, str): (1+area_over*0.5 + 0.15*STR) * (1 + 0.5*skill_dmg)
eff_stat = (cap(base)+cap(run+aura)) * (1+stat_pct+all_pct); cap: 10 (+wing_stat_cap) then half.
Ninja Aura EX: aura_stats 30 (overlevels) added to STR and INT run stats (before cap!).
cooldown cd_mult = 1/(1+soft_haste(h))/(1+grade_haste); h = 0.035*DEX + haste + 0.02*AGI; soft_haste(h)=h/(1+h/4)
area_mult = 1+min(2.5, 0.06*max(STR,INT)+area); overflow*0.5 -> skill base
extra_count = int(mods.count); count fields add extra_count.
double cast = min(0.25, 0.004*STR) + double_cast effects (multi up to 3)
Kagerou: hp_bonus 0.45, dmg_bonus 0.3, dmg_more 1.2, extra_passives 1. KUNAI_JOBS = kagerou only (Oboro female same id). Charms (ninjutsu casts) +10%/charm (max 3) to ninjutsu dmg.
skill_value overlevel: cap 5 (evolved cap 1); damage x(1+0.1*steps), steps full to 5 over, half to 145, quarter after.

## Throw Shuriken EX: dmg 48, count 6, cd 0.5, hunt (all shots on toughest target), thrown, uses_arrows(kunai ammo element), scales STR.
 arrow_mult = arrow_bonus (non-neutral kunai: (1+arrow_dmg)*(1.25 if weapon element == kunai element)) * (1+throw_dmg)
 Murasame (lg_mirror): each shadow throws one extra shot = damage*0.6*count. -> per cast count*(1+0.6*shadows).
 Huuma EX: dmg150 count1 cd1.8 boomerang pierce99; spreads when count>targets (misses on single target).
Shuriken Training throw_dmg 0.1 +0.06/lv (bonus -> overlevels). Ninja mastery haste .04+.055/lv.
KUNAI ammo: shuriken neutral, heat_wave fire, icicle water, high_wind wind, black_earth earth, fell_poison poison.

## defense
hit_resist = min(0.5, 0.01*VIT); dmg reduction armor/(armor+30); vit_cut min(.25,.005*VIT); flee cap .65 (.015/AGI); perfect dodge .25 (.01 LUK)
max_hp = (160 + 50*VIT + max_hp) * (1+max_hp_pct+0.03*VIT) * (1+grade_hp) * 1.06^feathers

## Quadrille Champion (Heal procs) — 2026-11-22
- game_src/scripts_ind: 0.2.7 scripts re-decompiled WITH indentation (decomp_ind.py: indent = column-1). Use these; game_src/scripts lost nesting.
- heal_model.py (state + 60 s discrete festival sim), heal_rank1.py (rank-1 sheet + your save account), heal_opt.py (proxy gear search,
  realloc, refine_levels), heal_polish.py (sim local search), heal_finalize.py -> heal_final.json (site data). Site module: site/content_champion_heal.py.
- Key code facts: Heal proc amount x proc_level_mult AND kind_mult x proc_level_mult; proc odds capped at 12 casts per card per blow
  (cap reached ~ power 70 => AGI/aspd/proc_chance past that are worthless); every extra blow (count, melee_hits, double, combo) rolls procs;
  a blow that kills ends the swing; a gated cast with no target loses its bundle; Emperium touches you every 1.5 s (Vengeance, when-hit);
  Grace does NOT reach Blessing/Meltdown/AGI (pacts added after the skill-bonus loop) but does reach Signum (x1.5 + buff share).
- Score is a staircase in damage near 60 s: always use heal_model.smooth_score (average over one x1.4 cycle).
- Results (your account, 2.5 steps/level ESTIMATE): 145.4 / 146.4 / 147.2 at Nv 550 / 565 / 580. Rank-1 sheet with your account: 131 (544), 134 (577).
