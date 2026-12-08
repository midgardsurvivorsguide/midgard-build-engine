# Damage inventory (game 0.2.15)

Every place the game deals damage, from `game_src/scripts_0215` (decompiled) and `game_src/data_0215.json`.
Goal: the engine (`calc/engine`) simulates all of it on the Emperium. Built 2026-11-25; regenerate the lists with
`py -3.14 calc/make_inventory.py` (searches `damage_enemy(`, `Skills.cast(`, `burn_on/bleed_on/apply_poison`, zones, bolts, projectiles).

Legend: **[x]** in the engine (native) · **[~]** partial or legacy model only · **[ ]** missing.

Engine files: `festival.py` (basic attack, Heal/Envenom/Holy Light procs, Lex, Signum, Melt, Judgment, poison/bleed/burn from
basic hits, Vengeance/Agony, Ymir), `caster.py` (active skills of types bolt/aoe_target/projectile/soul_strike/ground, double
cast, Hindsight, Dragonology, Elemental/Status Combo, Spider Web, Coma, pet hits). Legacy (not native): `combo_model`
(Champion combo), `bleed_model` (Kagerou).

## 1. The damage pipeline: `main.gd::damage_enemy` (line 4533)

Every hit goes through it. Multipliers in order (target = Emperium: neutral, is_boss, meta festival, never stunned):

- [x] boss_dmg of the skill on bosses (SKILLS[tag].boss_dmg) — caster hit(), by tag (not on procs)
- [~] temper element / poison weapon element switch — weapon element only
- [x] vs_boss, Doom, vs_mvp (base and again) — st['vs']
- [~] martyr (Paladin basic = HP x martyr_pct) — festival (the hit loses vs_boss/Doom/vs_mvp, again = 1)
- [~] throw_shuriken_x hunt streak, kick streak (Taekwon) — kick streak (Kick Fury) done; hunt streak not
- [ ] boss stunned: BROKEN_DMG + PUNISH (not in festival: no stagger) — n/a on Emperium
- [x] Uniques.damage_mult(element), Uniques.tiger_mult — engine/uniques.py mult()
- [x] Vengeance, Agony (pacts) — target.py (every hit)
- [x] poison corrode — target.py
- [~] Legends.damage_mult [x] (uniques.py); JobEngines.mult (Soul Linker, Smith forge, Paladin, Lord Knight, Stalker loot, Bard/Dancer)
- [ ] trap_vuln, strip (Stalker), prey (Sniper), hunter mark (arrows), acid frail, fear, night (gloom) — strip, Drop charges, fear, gloom, prey done; trap_vuln and hunter mark not
- [x] Signum frail (x2 undead/shadow), acid_frail (Melt, pet, Acid Terror: max) — target.py
- [x] element table, web x2, status combo (boss mark), weak_bonus — target.py
- [ ] status_vuln (needs e.status; boss in festival only stun)  — n/a
- [x] Judgment (any holy hit) — target.py
- [x] _wiz_combo trigger, [ ] Soul Strike detonate (soul_detonate) — caster
- [ ] kunai stick; [x] forge heat (engine/forge.py, 2026-12-02)
- [x] crit (expected), [~] lethal/assassinate, ultra crit — critf
- [~] kind_mult: basic_mult / skill_mult_for / own_proc_mult / own_auto_mult (blitz) / AUTOCAST_TAGS / u_bone / u_clones / summons — skills + Heal/Envenom/Holy Light procs only
- [ ] lance (mount/spear), weapon_perfection on bosses, summon boss dmg + swing overflow
- [ ] thor stacks, tower/danger, encore hit_mult, taunt_vuln (pet mark/eswoo)
- [x] Lex Aeterna, [x] Coma (Lich's Bone Wand) — target.py (Lex: any skill hit; Coma: every hit)
- [ ] sleep crit bonus, kyrie soak (enemy), shell crack (enemy trait) — n/a
- [ ] after the hit: stagger.on_hit (thor_bolt), dots.on_hit (DoTs from skill hits), Mirror Image shadows

## 2. Skills by cast type (`skills.gd::cast` match)

Damage skills grouped by `type`. Class line in parentheses. caster.py covers the types marked [x].

- [x] **acid_terror** (1): acid_terror (alchemist/creator)
- [x] **aoe_self** (20): magnum_break (swordsman), ignition_break (lord_knight), lord_of_vermilion (high_wizard/wizard), magnum_break_x (swordsman), desperado_x (gunslinger), ignition_break_x (lord_knight), desperado (gunslinger), lightning_crash (-), lightning_crash_x (-), dissonance (bard/clown), scream (-), raid (rogue/stalker), cart_revolution (merchant), hammer_fall (blacksmith/whitesmith), cart_revolution_x (merchant), hammer_fall_x (blacksmith/whitesmith), lord_of_vermilion_x (high_wizard/wizard), dissonance_x (bard/clown), scream_x (-), raid_x (rogue/stalker)
- [x] **aoe_target** (40): thunder_storm (mage), storm_gust (high_wizard/wizard), land_mine (hunter/sniper), meteor_storm (high_wizard), venom_dust (assassin/assassin_cross), stone_curse (mage), ankle_snare (hunter/sniper), sandman (hunter/sniper), storm_gust_x (high_wizard/wizard), heavens_drive_x (professor/sage), fire_rain_x (rebellion), spread_attack (gunslinger), fire_rain (rebellion), hammer_of_god (rebellion), exploding_dragon (kagerou), exploding_dragon_x (kagerou), estin (soul_linker), esma (soul_linker), eswoo (soul_linker), silvervine_stem_spear (doram), catnip_meteor (doram), silvervine_root_twist (spirit_handler), silvervine_stem_spear_x (doram), silvervine_root_twist_x (spirit_handler), catnip_meteor_x (doram), esma_x (soul_linker), pressure (-), heavens_drive (professor/sage), spider_web (professor), thunder_storm_x (mage), stone_curse_x (mage), meteor_storm_x (high_wizard), spider_web_x (professor), land_mine_x (hunter/sniper), ankle_snare_x (hunter/sniper), sandman_x (hunter/sniper), spread_attack_x (gunslinger), hammer_of_god_x (rebellion), pressure_x (-), venom_dust_x (assassin/assassin_cross)
- [x] **asura** (2): asura_strike (champion/monk), asura_strike_x (champion/monk)
- [x] **axe_tornado** (2): axe_tornado (blacksmith/whitesmith), axe_tornado_x (blacksmith/whitesmith)
- [x] **backstab** (4): back_stab_x (rogue/stalker), shadow_slash (-), shadow_slash_x (-), back_stab (rogue/stalker)
- [x] **bolt** (6): fire_bolt (mage), cold_bolt (mage), arrow_shower (archer), fire_bolt_x (mage), cold_bolt_x (mage), arrow_shower_x (archer)
- [x] **boomerang** (2): spear_boomerang (knight/lord_knight), spear_boomerang_x (knight/lord_knight)
- [x] **cart_cannon** (2): cart_cannon (blacksmith/whitesmith), cart_cannon_x (blacksmith/whitesmith)
- [x] **charge** (2): charge_attack (knight/lord_knight), charge_attack_x (knight/lord_knight)
- [x] **doram** (8): picky_peck (doram), scar_of_tarou (doram), arclouse_dash (spirit_handler), lunatic_carrot_beat (spirit_handler), scar_of_tarou_x (doram), arclouse_dash_x (spirit_handler), lunatic_carrot_beat_x (spirit_handler), picky_peck_x (doram)
- [x] **drill** (2): spiral_pierce (lord_knight), spiral_pierce_x (lord_knight)
- [x] **falcon_assault** (2): falcon_assault (hunter/sniper), falcon_assault_x (hunter/sniper)
- [x] **finger** (2): finger_offensive (-), finger_offensive_x (-)
- [x] **flying_kick** (2): flying_kick (taekwon), flying_kick_x (taekwon)
- [x] **full_strip** (2): full_strip (stalker), full_strip_x (stalker)
- [x] **gospel** (2): gospel (paladin), gospel_x (paladin)
- [x] **gravity** (2): gravitation_field (high_wizard), gravitation_field_x (high_wizard)
- [x] **ground** (16): fire_wall (mage), magnus_exorcismus (high_priest/priest), sanctuary (high_priest/priest), fire_wall_x (mage), grand_cross_x (crusader/paladin), quagmire_x (high_wizard/wizard), magnus_exorcismus_x (high_priest/priest), quagmire (high_wizard/wizard), grand_cross (crusader/paladin), volcano (professor/sage), demonstration (alchemist/creator), acid_demonstration (creator), volcano_x (professor/sage), sanctuary_x (high_priest/priest), demonstration_x (alchemist/creator), acid_demonstration_x (creator)
- [x] **huuma_storm** (2): huuma_storm (kagerou), huuma_storm_x (kagerou)
- [x] **ice_trail** (2): frost_diver (-), frost_diver_x (-)
- [x] **issen** (2): killing_strike (kagerou), killing_strike_x (kagerou)
- [x] **jupitel** (2): jupitel_thunder (high_wizard/wizard), jupitel_thunder_x (high_wizard/wizard)
- [ ] **kaihou** (1): kaihou (-)
- [x] **kick** (5): tornado_kick (taekwon), heel_drop (taekwon), roundhouse_kick (-), counter_kick (-), tornado_kick_x (taekwon)
- [x] **kunai_boom** (2): kunai_explosion (kagerou), kunai_explosion_x (kagerou)
- [ ] **leap** (1): leap (-)
- [x] **line** (4): sharp_shooting (sniper), investigate_x (champion/monk), investigate (champion/monk), sharp_shooting_x (sniper)
- [x] **melee_arc** (20): bash (swordsman), bowling_bash (knight/lord_knight), brandish_spear (-), envenom (thief), sonic_blow (assassin/assassin_cross), envenom_x (thief), bash_x (swordsman), bowling_bash_x (knight/lord_knight), sonic_blow_x (assassin/assassin_cross), cross_slash (kagerou), cross_slash_x (kagerou), holy_cross (crusader/paladin), chain_crush (champion), mammonite (merchant), cart_termination (whitesmith), mammonite_x (merchant), brandish_spear_x (-), holy_cross_x (crusader/paladin), chain_crush_x (champion), cart_termination_x (whitesmith)
- [x] **meteor** (2): meteor_assault (assassin_cross), meteor_assault_x (assassin_cross)
- [x] **orbit** (4): ruwach (acolyte), moonlight_fantasy (-), moonlight_fantasy_x (-), ruwach_x (acolyte)
- [ ] **passive** (2): blitz_beat (hunter/sniper), blitz_beat_x (hunter/sniper)
- [x] **petal_rain** (1): flaming_petals_x (ninja)
- [x] **projectile** (37): double_strafe (archer/rogue/stalker), charge_arrow (archer), throw_stone (thief), holy_light (acolyte), throw_stone_x (thief), holy_light_x (acolyte), double_strafe_x (archer/rogue/stalker), tracking_x (gunslinger), musical_strike_x (bard/clown), triple_action (-), tracking (gunslinger), banishing_buster (rebellion), slug_shot (-), throw_shuriken (ninja), throw_kunai (-), throw_huuma (ninja), kraken_huuma (-), throw_zeny (-), flaming_petals (ninja), freezing_spear (-), throw_shuriken_x (ninja), throw_kunai_x (-), throw_huuma_x (ninja), throw_zeny_x (-), freezing_spear_x (-), shield_boomerang (crusader/paladin), earth_spike (professor/sage), musical_strike (bard/clown), arrow_vulcan (clown), acid_terror_x (alchemist/creator), earth_spike_x (professor/sage), charge_arrow_x (archer), arrow_vulcan_x (clown), triple_action_x (-), banishing_buster_x (rebellion), slug_shot_x (-), shield_boomerang_x (crusader/paladin)
- [x] **radial** (2): kunai_splash (kagerou), kunai_splash_x (kagerou)
- [x] **shield_chain** (2): shield_chain (paladin), shield_chain_x (paladin)
- [x] **sightrasher** (2): sightrasher (-), sightrasher_x (-)
- [x] **soul_breaker** (2): soul_breaker (assassin_cross), soul_breaker_x (assassin_cross)
- [x] **soul_strike** (2): soul_strike (mage), soul_strike_x (mage)
- [x] **steal** (1): steal (thief)
- [x] **summon** (2): bio_cannibalize (alchemist/creator), bio_cannibalize_x (alchemist/creator)
- [x] **warmth** (3): warmth_sun (star_gladiator), warmth_stars (star_gladiator), warmth_sun_x (star_gladiator)

Notes: `aoe_target`/`ground` on a lone target hit once per cast (spread). `bolt` folds count above BOLTS_MAX into each bolt.
Evolved `_x` skills: `over_dmg_step` null in the data dump means BOLT_EX_STEP.

## 3. Class mechanics outside `Skills.cast` (main.gd / player.gd / class files)

- [~] **Monk/Champion**: monk_combo -> Raging Trifecta/Quadruple (combo_only skills via Skills.cast tag combo), _combo_finish, _combo_hits, Chain Crush charges, _asura_hits / Asura echo, _ki_chain (Critical Explosion), spheres — combo chain native in festival.py (Trifecta, Quadruple, Thrust + line share, Chain Crush, charges); Asura, spheres, Critical Explosion, combo on_basic_hit procs: not yet
- [~] **Priest/High Priest**: aspersio_burst, _asp_bounce, Lex (festival), _holy_burst (lg_heal), gospel (_tick_gospel), magnus/sanctuary zones — Heal/Lex/Aspersio mark native; bursts/bounce [ ]
- [x] **Paladin/Crusader**: judgment (grand_cross), martyr_wave (other enemies only), _chain_strike, reflect_shield (take_damage: touches), shield_chain, shield in scaling_hp, Provoke and Gospel powers — (blocked hits never happen on the Emperium)
- [ **Lord Knight/Knight**: _lane (aura_blade), riposte (parrying), spear_boomerang, gungnir_strike, spiral_drill, charge
- [~] **Assassin/Cross**: backstab_hit, _blink_step, _flush_lethal (lethal/assassinate), sonic blow/envenom (melee_arc), poison_burst — envenom proc + poison
- [x] **Rogue/Stalker**: steal, full_strip, thief_arts (_soul_land, loot_mult, strip_arrow), Plagiarism 3+1 copies, Preserve, Raid finisher, Intimidate — 2026-12-02
- [~] **Wizard/High Wizard**: _wiz_react (combo), jupitel, gravitation, sightrasher, meteor/storm gust (aoe_target), lord of vermilion (aoe_self) — combo + aoe types
- [~] **Sage/Professor**: double cast, hindsight, dragonology, spider web, _encyclo_echo, soul strike detonate — caster (no echo/detonate)
- [ **Hunter/Sniper**: falcon_strike, blitz_beat (auto + proc), traps (_update_traps, _snare), line_shot, hitscan/pierce_shot
- [x] **Bard/Dancer/Clown/Gypsy**: encore.gd (_bis, whip_step lg_dance_step, tarot dissonance_x), songs, arrow_vulcan — solo (GAME_DOCS table); ensembles out
- [ **Blacksmith/Whitesmith**: forge.gd molten, forge_break (forge_blast), axe_tornado, _cannon_boom (cart cannon), _cart_ram
- [ **Alchemist/Creator**: acid_hit (acid terror/demonstration), summons (bio_cannibalize), homunculus.gd, homun_combo.gd, _final_experiment
- [~] **Ninja/Kagerou**: kunai_explosion, kaihou, _update_orbits, throw_shuriken_x hunt streak, _masamune_iai, _tick_foxfire, kunai charms — legacy bleed_model
- [~] **Taekwon/Star Gladiator/Soul Linker**: taekwon_kick stances, kicks, star_fall, sun/moon/stars warmth auras, Mild Wind [x] 2026-12-02; soul_linker.gd (ka_kaite, kaite_wave, spirits) — Soul Linker spirits missing
- [ **Gunslinger**: rebel.gd dragon_tail, destroyer_grenades, desperado (aoe_self)
- [ **Doram (Spirit Handler)**: doram.gd (_burst, _tick_dash, _carrot_beat, sea_wave)
- [ **Super Novice**: (skills of all lines)
- [x] **Generic player**: _basic_attack, pool_basic/_flush_basic, _flush_splash (splash), _flush_shadows (Mirror Image), dash_landed, _tick_dash, auto_counter, _grasshopper_counter (dish), _kaizel, _revive (yggdrasil), _shield_broke, _tick_one_aura — basic; rest [ ]

## 4. Procs

- Card procs on basic hit (`player.gd::on_basic_hit` -> `_proc_cast`, tag `proc:<skill>`, gap PROC_GAP_MS, held power) and
  when hit (`_autocast_when_hit`, tag `proc:<skill>@hit`). Engine: [x] heal, envenom, holy_light (festival.py); [x] any other skill whose cast
  type caster.py knows (bolt, aoe_target, projectile, soul_strike, ground), with gap/held bake, proc kind mult, combos; [ ] the rest wait
  for their cast type (caster reports them in `skipped`: bash, magnum_break, lord_of_vermilion, bowling_bash, ignition_break, frost_diver,
  jupitel_thunder, blitz_beat, storm_gust/meteor_storm are aoe_target [x]).
  - proc (26): mastering_card->heal 8%, elder_willow_card->fire_bolt 10%, vagabond_wolf_card->blitz_beat 10%, bloody_knight_card->meteor_storm 2%, rideword_card->jupitel_thunder 5%, dullahan_card->frost_diver 5%, vadon_card->cold_bolt 6%, marina_card->frost_diver 8%, freezer_card->cold_bolt 10%, heater_card->fire_bolt 10%, turtle_general_card->magnum_break 7%, andre_card->heavens_drive 8%, iron_fist_card->bash 5%, hornet_card->envenom 6%, owl_baron_card->thunder_storm 8%, venatu_card->earth_spike 10%, garm_card->frost_diver 6%, knight_of_windstorm_card->storm_gust 5%, thanatos_card->lord_of_vermilion 5%, l_seyren_card->bowling_bash 8%, salamander_card->fire_wall 6%, kasa_card->ignition_break 6%, ifrit_card->meteor_storm 6%, gloom_card->soul_strike 8%, gazeti_card->cold_bolt 6%, furious_snowier_card->frost_diver 6%
  - proc_hit (11): horong_card->fire_bolt 8%, banshee_card->stone_curse 5%, flame_skull_card->heavens_drive 6%, disguise_card->holy_light 6%, gibbet_card->frost_diver 8%, dark_lord_card->meteor_storm 5%, marine_sphere_card->magnum_break 10%, solider_card->kyrie_eleison 6%, vitata_card->heal 8%, steel_chocho_card->thunder_storm 6%, reginleif_card->magnus_exorcismus 6%
- Item procs (19): fire_brand->fire_bolt, ice_falchion->cold_bolt, arc_wand->thunder_storm, gakkung_bow->double_strafe, rudra_bow->heal, stunner->holy_light, mjolnir->thunder_storm, lever_action_rifle->tracking, great_axe->cart_revolution, tomahawk->mammonite, kamaitachi->lightning_crash, huuma_fluttering_snow->freezing_spear, huuma_blaze->flaming_petals, huuma_giant_wheel->throw_huuma, golden_mace->demonstration, holy_avenger->grand_cross, electric_guitar->thunder_storm, sucsamad->raid, kaiser_knuckle->investigate — [ ] except heal/holy_light
- Autocasts / other: Hindsight [x], Plagiarism preserve (plag_proc) [ ], Blitz Beat auto (AUTO_BLITZ_LUK) [ ], AUTOCAST_TAGS
  (hindsight, u_owl, u_kraken, u_moon, u_scythe, u_quake, u_tiger, u_bone, u_ankh, u_maya, u_flies, u_queen) [ ], Uniques after_damage u_owl (jupitel) [ ], card own-skill merge CARD_OWN_SKILL_DMG [x].

## 5. Uniques (u_*) and legendary powers (lg_*)

- Uniques (29): u_aegis (aegis_reginleif) (nothing on the Emperium), u_ankh (osiris_ankh) (no damage), u_bishop (bishop_bible) [x], u_blood (corrupt_spear) [x], u_bone (bone_helm) (nothing on the Emperium), u_bulwark (imperial_guard) [x], u_clones (clone_blade) [x], u_coma (lich_wand) [x], u_cosmos (star_blessing) [x], u_excalibur (sacred_excalibur) [x], u_flies (beelzebub_wing) [x], u_gift (santa_hat) [x], u_gloom (dark_rune) [x], u_goldbug (golden_bug_shell) (nothing on the Emperium), u_kraken (huuma_kraken) [x], u_maya (maya_crown) [x], u_moon (moonlight_dagger) [x], u_orc (orc_hero_helm) [x], u_overload (juperos_railgun) [x], u_owl (storm_bow) [x], u_quake (orcish_axe) [x], u_queen (queen_wings) [x], u_reaper (reaper_ledger) (nothing on the Emperium), u_scythe (crescent_scythe) [x], u_shatter (glacial_heart) [x], u_sonic (infiltrator) [x], u_tiger (tiger_footskin) [x], u_turtle (turtle_shell) (no damage), u_volcano (ifrit_mask) [x]
  Code: `uniques.gd` (damage_mult, tiger_mult, _burst, _fissures u_quake, _rail, _holy u_bishop, tick u_kraken/u_clones,
  _eruption u_volcano, _tick_flies/_plague_burst u_flies, _bulwark_hit, _excal_shot, _sonic_burst, after_damage u_owl, _queen_strike).
- Legendary (32): lg_asura_echo [x], lg_asura_haste [x], lg_backstab [x], lg_bash [x], lg_berserk [x], lg_carrot_stun (nothing on the Emperium), lg_catnip_powder [x], lg_chain [x], lg_chain_double [x], lg_cross_mark [x], lg_ds [x], lg_falken [x], lg_firewall [ ], lg_fkick (nothing on the Emperium), lg_grenades [x], lg_gungnir [x], lg_heal [x], lg_kaiser (nothing on the Emperium), lg_lyre [x], lg_mammon [x], lg_masamune (nothing on the Emperium), lg_mirror [x], lg_molten [ ], lg_muramasa (nothing on the Emperium), lg_picky_chain [x], lg_quake [x], lg_rudra [x], lg_soul_chain [x], lg_spear_meteor [x], lg_strip_arrow [x], lg_track [x], lg_whip [x] — `legends.gd::damage_mult` + per-skill hooks (engine/uniques.py, caster.cast_hits). Left: lg_firewall (position), lg_molten (forge).
- LEGEND_POWERS (15): steel_body, critical_explosion, martyr, gospel, provoke, provoke_x, gospel_might, gospel_guard, gospel_haste, tiger_rush, wind_step, sleipnir_gallop, kafra_emperium, kafra_star, valhalla_rage [ ]

## 6. Pets (`main.gd::_pet_skill`, `_pet_hit`)

- [x] strike/nova hit, burn/bleed/poison DoTs, `extra` parts (Moonlight, Turtle General, Osiris...), Thanatos echo (your skills, no double
  cast), frail (Gloom, Randgris: acid_frail = max with Meltdown, PET_FRAIL_TIME), mark (Fallen Bishop) and judge (Reginleif) in festival.py,
  PET_POWERS War Cry / Moonlight as average uptime in player.py. n/a on the Emperium: status on non-bosses, execute, coins, push/pull, splash.
- Damaging pets (23): baphomet (nova shadow), eddga (nova fire, dot burn), moonlight (power ), orc_lord (nova earth), dark_lord (strikes fire, dot burn), fallen_bishop (strikes shadow), beelzebub (nova poison, dot poison), golden_bug (strikes fire), kraken (strikes water), turtle_general (shield ), osiris (heal ), maya (strikes earth), mistress (strikes wind, dot bleed), owl_baron (strikes wind), lord_of_death (nova shadow), apocalips (strikes neutral), knight_of_windstorm (nova water), l_seyren (strikes fire), ifrit (nova fire, dot burn), gloom (strikes ghost), ktullanux (nova water), reginleif (strikes holy), randgris_fallen (nova shadow)

## 7. DoTs (`dots.gd`, main.gd poison)

- [x] poison from basic hits / Envenom, [x] bleed from basic hits, [x] burn from basic hits (festival.py)
- [x] DoTs from skill and proc hits (`dots.on_hit`: burn_chance / skill_burn, bleed_chance + bleed_stacks, burn_long) and pet burn/bleed
  (caster.py: burn pool with heat, ticks every 0.5 s, bleed store + burst). [x] one pool per target (target.py),
  the same the basic hits use (dots.gd tags: last cut, main/rest ignition). [x] pet poison. [ ] ammo DoTs, uniques that ignite (u_volcano, u_excalibur, u_quake).
- [x] One target for every source (target.py): Signum, frail, corrode, Agony, Vengeance, Strip per hit; Lex and Judgment on skill hits; reset per Emperium.
- [ ] burst_many, _spread (burn spread), _jump (burn jump), detonate, bleed chain/splash, poison jump/spill, poison_burst (Envenom EX) partly

## 8. Pacts, dishes, cards with damage effects

- Pacts with effects: twin {"double": 0.6}, echo {"proc_chance": 0.6}, overload {"proc_power": 0.9}, shepherd {"summon_dmg": 1.2, "falcon_dmg": 1.2}, bond {"summon_boss": 0.6, "summon_leech": 0.001}, pack {"summon_count": 1.0, "homun_extra": 1.0, "auto_blitz": 0.15, "summon_dmg": 0.25, "falcon_dmg": 0.25}, venom {"poison_hit": 0.3, "poison_dmg": 0.4}, blood {"bleed_hit": 0.3, "bleed_power": 0.6}, ashes {"burn_hit": 0.25, "burn_power": 0.6, "burn_time": 0.3}, elements {"combo_dmg": 0.25}, affinity {"weak_bonus": 0.5}, glacial {"status_chance": 0.15, "status_time": 0.5, "status_vuln": 0.2}, counter {"auto_counter": 0.25, "counter_dmg": 4.0}, hammer {"stagger_hit": 0.5, "stagger_elites": 1.0}, yoke {"wing_fill": 0.6, "stagger_debuff": 2.0, "stagger_elites": 1.0, "stagger_grow": 0.25}, rupture {"wing_broken": 0.5, "wing_stun": 1.0, "wing_break_cd": 0.2, "stagger_elites": 1.0}, grace {"grace_buff": 0.4, "grace_heal": 0.4, "grace_shield": 0.4, "grace_debuff": 0.5}, chorus {"song_dmg": 0.8, "bis_faster": 1.0}
- Dishes with effects: nine_tail_dish {"block": 0.05}, twin_skewer {"double_cast": 0.1}, desert_scorpions {"poison_dmg": 0.5, "bleed_dmg": 0.5, "burn_power": 0.5, "status_time": 0.3}, honey_pastry {"summon_dmg": 0.5, "homun_power": 0.5, "falcon_dmg": 0.5}, mastela_wine {"heal_power": 0.4, "buff_power": 0.25}, siroma_tea {"status_time": 0.25, "wing_fill": 0.5}
- Card effect keys: bleed_dmg(2), bleed_hit(1), bleed_power(2), block(2), buff_power(4), burn_hit(2), burn_power(2), burn_time(1), double_cast(12), heal_power(3), lifesteal(1), poison_cap(1), poison_dmg(3), poison_hit(3), reflect(2), status_chance(2), status_time(2), status_vuln(2), stun_hit(2), summon_dmg(9), undead_guard(2), vs_boss(1), wing_broken(2), wing_fill(10)

## 9. Not player damage (ignore)

- main.gd `_*_test`, `_skill_tour`, `_raid_tour`, `_gameplay_reel`, `_job_shots`, `net_fx`, `_net_projectile`, web_tour.gd (debug / replay / net)
- tower_traps.gd (Endless Tower traps), `_update_props` (props), hell_late.gd toys (`toy_abyss_rain`, `toy_rift`: Hell oath toys; check if they hit for the player)
- `nine_tail_reflect`, `aegis_burst`, `reflect_shield` (touches reflected in caster.py; blocked hits never happen on the Emperium)

## 10. Second pass: damage outside damage_enemy and effects the engine never reads

- [x] Flat hits that skip damage_enemy (only the meter): `uniques.gd::_flat_hit` used by `_overload_shot` (u_overload) and
  `_excal_shot` (u_excalibur). No multipliers from the pipeline: power is computed inside uniques.gd.
- (ignore) pet `execute` (Lord of Death pet, never on bosses), `mob_traits` blast and world_boss share: enemy side.
- Buff tables that add damage mods while active (engine reads none of them yet):
  - [ ] SKILL_POWERS: union (+30% dmg, aspd, crit), spirit_* links from Soul Linker (spirit_wizard +30% skill dmg, spirit_knight +20% dmg,
    spirit_monk, spirit_star, spirit_blacksmith crit dmg, spirit_sage haste/area...), temper_fire/water/wind/earth (weapon element),
    over_thrust_x, heat_barrel, warmth auras, mild_wind
  - [x] PET_POWERS: pet_war_cry (+20% dmg, Orc Hero pet), pet_moonlight (aspd) — average uptime
  - [ ] POWER_DROPS: berserk_potion (+100% dmg, aspd, haste) and other run drops; TOWER_BLESSINGS (Endless Tower only)
  - [~] HEXES (enemy debuffs on you), MORROC_TOYS (Hell oath toys: abyss_rain, rift hit monsters; check in Festival)
- Effect keys in the data (CARDS, ITEMS, SETS, PACTS, PETS, RECIPES, UPGRADES, ALTARS) that the engine never reads:
  - [ ] procs / autocasts: auto_blitz, auto_counter + counter_dmg, falcon_dmg, arrow_dmg, homun_power, homun_extra, summon_boss,
    summon_count, summon_leech, kaite_power, soul_double, soul_time, spirit_seek, mirror_extra, plant_chain, odin_wind, freya,
    wind_step, valhalla, thor, thor_bolt
  - [ ] damage multipliers: status_dmg (Kafra upgrade), status_vuln, trap_vuln, eswoo_vuln, vs_undead, song_dmg, bis_faster,
    kick_cap, targets (pact), pride (mvp_pride upgrade: e.meta pride), curse, tower_dmg
  - [ ] DoT spread: bleed_chain, burn_blast, burn_jumps, poison_jumps, bounce, splash
  - [ ] stagger (no stagger in the Festival, matters for MVP): stagger_hit, stagger_debuff, stagger_elites, stun_hit, wing_stun, wing_break_cd
  - [x] legendary / unique: section 5 has the mark of every lg_* and u_* key
  - (ignore) not damage: aegis, block, hit_heal, hit_shield, kill_heal, lifesteal, last_stand, undead_guard, bleed_heal, grace_heal,
    magnet, move, proj_speed, reach, revive, drop_find, zeny_discount, altar run effects (enemy_*, spawn,
    guardians, elite, legend, mvp_hp), tower_hp

## 12. Every function that deals damage (automatic scan, 186 functions)

Sinks searched: `damage_enemy(`, `_flat_hit(`, `apply_poison(`, `burn_on(`, `bleed_on(`, `poison_burst(`, `delayed_aoe(`, `ground_zone(`, `drop_bolt(`, `hitscan(`, `spawn_projectile(`, `pierce_shot(`, `place_trap(`, `soul_missile(`, `_pet_hit(`, `Skills.cast(`, `_proc_cast(`, `.hurt(`. Marks: [x]/[~] engine, [ ] missing, (test) debug only, (enemy) not player damage.

- **core/doram.gd**: [~] _burst:215 (damage_enemy); [x] _tick_dash:254 (damage_enemy); [x] _carrot_beat:287 (damage_enemy); [ ] _carrot_rain:340 (damage_enemy); [x] spear_meteor:352 (delayed_aoe); [x] catnip_powder:371 (damage_enemy); [ ] sea_wave:391 (damage_enemy)
- **core/dots.gd**: [~] on_hit:9 (apply_poison/bleed_on/burn_on); [~] burst:161 (bleed_on/damage_enemy); [ ] burst_many:204 (bleed_on/damage_enemy); [~] update:247 (damage_enemy); [ ] _spread:312 (burn_on); [ ] _core:330 (damage_enemy); [ ] _jump:351 (burn_on/damage_enemy); [ ] detonate:377 (burn_on/damage_enemy)
- **core/encore.gd**: [ ] _bis:70 (Skills.cast); [ ] whip_step:97 (damage_enemy); [ ] tarot:113 (damage_enemy)
- **core/forge.gd**: [ ] molten:226 (ground_zone)
- **core/hell_late.gd**: [ ] _toy_rain:958 (damage_enemy); [ ] on_kill:973 (apply_poison/bleed_on/damage_enemy)
- **core/homun_combo.gd**: [ ] _land:151 (damage_enemy/ground_zone)
- **core/homunculus.gd**: [~] tick:46 (damage_enemy/ground_zone); [ ] _special:123 (damage_enemy/ground_zone)
- **core/kafra_walk.gd**: [ ] _tick_star:176 (damage_enemy)
- **core/lord_knight.gd**: [ ] _lane:87 (damage_enemy); [ ] riposte:295 (damage_enemy); [ ] _muramasa_cut:319 (damage_enemy); [x] two_hand_swing:379 (damage_enemy)
- **core/main.gd**: (test) net_fx:2326 (drop_bolt/ground_zone/place_trap/soul_missile); (test) _net_projectile:2543 (spawn_projectile); [ ] damage_enemy:4957 (hurt); [x] pool_basic:5627 (damage_enemy); [x] _flush_basic:5646 (damage_enemy); [x] _flush_shadows:5666 (damage_enemy); [x] _flush_shatter:5698 (damage_enemy); [ ] _flush_lethal:5727 (damage_enemy); [x] _ki_chain:5752 (damage_enemy); [ ] aspersio_burst:5783 (damage_enemy); [ ] _asp_bounce:5815 (damage_enemy); [x] auto_counter:5978 (damage_enemy); [~] taekwon_kick:5993 (Skills.cast); [ ] dash_landed:6062 (damage_enemy); [ ] star_fall:6099 (delayed_aoe); [x] monk_combo:6170 (Skills.cast); [x] _combo_finish:6243 (damage_enemy); [x] _combo_hits:6348 (damage_enemy); [ ] layered_hit:6440 (damage_enemy); [x] destroyer_grenades:6465 (damage_enemy); [ ] _skill_burst:6487 (damage_enemy); [ ] _poison_jump:6854 (apply_poison); [ ] _poison_spill:6884 (apply_poison); [x] _poison_hit:7293 (damage_enemy); [ ] backstab_hit:7314 (damage_enemy); [~] _blink_step:7364 (damage_enemy); [ ] _blast_fall:7727 (apply_poison/damage_enemy/ground_zone); [ ] _snare:7812 (bleed_on/damage_enemy); [ ] _update_traps:7898 (delayed_aoe); [x] _charge_landed:8169 (damage_enemy); [~] spear_boomerang:8210 (damage_enemy); [x] gungnir_strike:8268 (damage_enemy); [x] _wiz_react:8348 (damage_enemy); [x] sightrasher:8471 (damage_enemy); [x] gravitation:8490 (damage_enemy); [x] kunai_explosion:8580 (damage_enemy); [ ] kaihou:8617 (damage_enemy); [ ] forge_break:8720 (damage_enemy); [~] axe_tornado:8749 (damage_enemy); [~] _cannon_boom:8862 (damage_enemy/ground_zone); [x] spiral_drill:8889 (damage_enemy); [x] jupitel:8917 (damage_enemy); [~] _update_zones:9128 (burn_on/damage_enemy); [ ] _zone_effects:9263 (apply_poison); [~] _update_orbits:9436 (damage_enemy); [x] _bolt_impact:9592 (damage_enemy); [x] arrow_rain:9642 (drop_bolt); [x] hitscan:9696 (hitscan); [ ] pierce_shot:9716 (damage_enemy/pierce_shot); [x] ice_trail:10009 (damage_enemy); [~] falcon_strike:10165 (damage_enemy); [x] line_shot:11119 (damage_enemy); [ ] _shot_land:11313 (damage_enemy); [ ] _flush_splash:11393 (damage_enemy); [ ] _layered:11558 (damage_enemy); [ ] _update_props:12052 (damage_enemy); [ ] nine_tail_reflect:12131 (damage_enemy); [ ] aegis_burst:12143 (damage_enemy); [ ] aegis_wave:12158 (damage_enemy); [x] _pet_skill:12410 (Skills.cast/_pet_hit); [x] _pet_hit:12487 (apply_poison/bleed_on/burn_on/damage_enemy); [x] _asura_hits:13295 (damage_enemy); (test) _quick_mvp_tick:14746 (damage_enemy); [ ] _ui_tour:15603 (hurt); (test) _skill_tour:16000 (Skills.cast); (test) _asura_test:16153 (Skills.cast); (test) _train_test:16853 (apply_poison); (test) _hell_test:17102 (damage_enemy); (test) _wiz_test:17195 (Skills.cast); (test) _sl_test:17255 (Skills.cast); (test) _kage_test:17321 (Skills.cast); (test) _smith_test:17359 (Skills.cast); (test) _alch_test:17429 (Skills.cast); (test) _dmg_test:17498 (Skills.cast/damage_enemy/place_trap); (test) _evo_test:17641 (Skills.cast); (test) _raid_tour:17752 (damage_enemy); (test) _gameplay_reel:18004 (damage_enemy); (test) _job_shots:18120 (Skills.cast); (test) _beam_test:18364 (pierce_shot)
- **core/mob_traits.gd**: (enemy) _burst:459 (hurt)
- **core/paladin.gd**: [ ] block_reflect:77 (damage_enemy); [ ] judgment:139 (damage_enemy); [ ] martyr_wave:173 (damage_enemy); [~] _chain_strike:252 (damage_enemy)
- **core/player.gd**: [ ] use_hold:780 (Skills.cast); [~] tick:1282 (Skills.cast); [x] _double_cast:1509 (Skills.cast); [ ] _cart_ram:1917 (damage_enemy); [x] _basic_attack:2101 (damage_enemy/hitscan/spawn_projectile); [~] on_basic_hit:2339 (Skills.cast/_proc_cast/apply_poison); [ ] _shield_broke:2457 (damage_enemy); [x] _proc_cast:2552 (Skills.cast); [x] _autocast_when_hit:2719 (_proc_cast); [ ] _take_damage:2792 (damage_enemy/hurt); [ ] _doom_fall:3100 (hurt); [ ] _revive:3125 (damage_enemy); [x] _tick_dash:3232 (damage_enemy); [x] _tick_one_aura:3265 (damage_enemy); [ ] _kaizel:3311 (damage_enemy); [ ] _grasshopper_counter:3360 (damage_enemy); [ ] _tick_foxfire:3369 (damage_enemy); [ ] _masamune_iai:3412 (damage_enemy); [x] _tick_gospel:3536 (damage_enemy)
- **core/rebel.gd**: [ ] dragon_tail:61 (damage_enemy)
- **core/skills.gd**: [~] _melee_arc:506 (apply_poison/damage_enemy/poison_burst); [ ] _bowl_chain:594 (damage_enemy); [ ] _melee_wave:629 (damage_enemy); [x] _meteor_assault:678 (damage_enemy); [~] _aoe_self:820 (damage_enemy); [ ] _ignition:860 (damage_enemy); [~] _projectile:888 (hitscan/pierce_shot/spawn_projectile); [x] _radial:992 (spawn_projectile); [x] _huuma_storm:1086 (delayed_aoe); [x] _petal_rain:1117 (delayed_aoe/ground_zone); [x] _aoe_target:1143 (delayed_aoe/place_trap/soul_missile); [x] acid_hit:1276 (damage_enemy/ground_zone); [x] _ground:1341 (ground_zone); [~] _wall:1374 (ground_zone); [ ] _fire_ring:1389 (ground_zone); [x] _bolt:1421 (drop_bolt); [~] _soul_strike:1461 (damage_enemy/soul_missile); [x] _steal:1672 (damage_enemy); [~] _kick:1731 (damage_enemy); [x] _tornado:1790 (damage_enemy); [x] _holy_burst:1871 (damage_enemy)
- **core/soul_linker.gd**: [~] tick:37 (Skills.cast); [ ] ka_kaite:196 (damage_enemy/soul_missile); [ ] kaite_wave:275 (damage_enemy); [ ] after_hit:305 (soul_missile); [ ] on_kill:319 (delayed_aoe/soul_missile); (test) shots_test:402 (Skills.cast/damage_enemy)
- **core/stagger.gd**: [ ] _thor:52 (damage_enemy); [ ] _storm:93 (damage_enemy)
- **core/summons.gd**: [ ] _land:73 (damage_enemy)
- **core/thief_arts.gd**: [x] _soul_land:81 (damage_enemy); [x] full_strip:374 (damage_enemy); [x] raid_finisher:464 (Skills.cast)
- **core/tower_traps.gd**: (enemy) _boulder:160 (spawn_projectile)
- **core/uniques.gd**: [~] _burst:16 (damage_enemy); [~] on_basic_hit:33 (hitscan); [x] _fissures:161 (burn_on/damage_enemy); (no item) _rail:195 (damage_enemy); [ ] hurt:430 (damage_enemy); [x] _holy:524 (damage_enemy); [~] tick:582 (Skills.cast); [x] _final_experiment:681 (Skills.cast); [x] _eruption:849 (burn_on); [x] _tick_flies:1076 (damage_enemy); (no plague on the Emperium) _plague_burst:1202 (damage_enemy); [x] _bulwark_hit:1553 (damage_enemy); [x] _overload_shot:1746 (_flat_hit); [x] _flat_hit:1808 (hurt); [x] _excal_shot:2186 (_flat_hit/burn_on); [x] _sonic_burst:2744 (apply_poison/damage_enemy/poison_burst); [x] after_damage:2847 (Skills.cast); [x] _queen_strike:2962 (damage_enemy)
- **core/web_tour.gd**: (enemy) _run:19 (damage_enemy)

## 13. Hooks that run after every hit or on kill (`damage_enemy` tail, main.gd ~4840-4930)

On the Festival main.gd::_kill returns early (meta festival): only hooks called by damage_enemy after it run per Emperium (Legends.on_kill); Uniques.on_kill, player.on_kill, plague death do not.

- [ ] Critical Explosion chain `_ki_chain` (crit + fury_chain + power critical_explosion)
- [ ] `skill_burst` effect: `_skill_burst` splash to other enemies (n/a on a lone Emperium, counts on MVP adds)
- [x] lg_quake: `_encyclo_echo` after Earth Spike / Heaven's Drive
- [ ] `_lethal_crit` and `_assassinate` extra hits after a lethal crit
- [~] `Legends.after_hit` [x], `Rebel.after_hit` (Dragon Tail marks) [ ], `sphere_hit` (Monk spheres) [x], `Uniques.after_damage` [x]
- [ ] `stagger.on_hit` (thor_bolt; no stagger in the Festival), `dots.on_hit` (DoTs from skill hits)
- [ ] Mirror Image shadows `_flush_shadows` after basic hits
- [~] on kill: `Legends.on_kill` [x], `Uniques.on_kill` (never on a festival enemy), `hell_late.on_kill` (toys rift), `encore.on_kill`, `player.on_kill`, `karma.on_kill`, Soul Linker `on_kill` (lg_soul_chain), aspersio burst (not on the Festival)

## 14. Skill-specific damage fields (SKILLS data, automatic)

Fields besides `damage` that change a skill's damage. [~] = the engine code names the field (automatic text search in calc/engine: read somewhere,
not proof that every skill using it is right); [ ] = the engine never names it, so check it there first, then treat it as missing.

- [~] `aftershock_dmg` (1): meteor_assault_x
- [~] `amount_hp` (6): endure_x, energy_coat_x, assumptio_x, kaite_x, tuna_party_x, reject_sword_x
- [ ] `arrow_dmg` (2): making_arrow, owls_eye
- [~] `arrow_skill_dmg` (1): owls_eye
- [ ] `asp_bounces` (1): aspersio
- [ ] `asp_burst` (1): aspersio
- [~] `bank_power` (1): mammonite_x
- [~] `basic_dmg` (9): right_hand_mastery, sword_mastery, owls_eye, katar_mastery, mace_mastery, snake_eye, iron_hand, weaponry_research, axe_mastery
- [ ] `berserk_dmg` (1): lk_berserk
- [~] `bleed_dmg` (3): left_hand_mastery, spear_mastery, venom_splasher
- [~] `boss_dmg` (2): sharp_shooting, sharp_shooting_x
- [~] `boss_frail` (1): signum_crucis_x
- [~] `boss_mult` (2): spiral_pierce, spiral_pierce_x
- [~] `burn_power` (3): ninja_mastery, venom_splasher, endow_blaze
- [~] `burst` (2): picky_peck, picky_peck_x
- [~] `chain` (1): charge_attack_x
- [~] `chain_cast` (1): sp_recovery
- [~] `chain_combo` (1): chain_combo
- [ ] `charm_dmg` (1): meikyou_shisui
- [ ] `cleave_dmg` (1): sword_mastery
- [ ] `cloud_dmg` (2): venom_dust, venom_dust_x
- [ ] `coin_dmg` (1): heat_barrel
- [~] `combo_dmg` (1): soul_drain
- [~] `crit_dmg` (4): vultures_eye, spear_quicken, spear_quicken_x, critical_explosion
- [~] `dmg` (12): edp, blessing, improve_concentration, gatling_fever, heat_barrel, bunch_of_shrimp, bunch_of_shrimp_x, loud_exclamation, over_thrust, over_thrust_x, ens_drum, tarot_card
- [~] `falcon_dmg` (1): steel_crow
- [ ] `focus_dmg` (1): recognized_spell
- [~] `frail` (2): signum_crucis, signum_crucis_x
- [~] `heal_power` (2): power_of_sea, learning_potion
- [~] `homun_power` (1): bioethics
- [ ] `hp_cost` (4): killing_strike, killing_strike_x, martyrs_reckoning, martyrs_reckoning_x
- [~] `hp_dmg` (2): martyrs_reckoning, martyrs_reckoning_x
- [~] `hp_k` (2): killing_strike, killing_strike_x
- [~] `ki_chain` (1): critical_explosion
- [~] `kunai_dmg` (1): meikyou_shisui
- [~] `max_hp_pct` (5): cicada_skin_shed, power_of_sea, shield_mastery, faith, skin_tempering
- [~] `mult` (1): lex_aeterna
- [~] `over_dmg_step` (12): blitz_beat, land_mine, ankle_snare, sandman, double_strafe_x, arrow_shower_x, falcon_assault_x, blitz_beat_x, charge_arrow_x, land_mine_x, ankle_snare_x, sandman_x
- [~] `poison_burst` (1): envenom_x
- [~] `poison_dmg` (1): venom_splasher
- [~] `proc_power` (2): gangster_paradise, steel_body
- [~] `puddle_dmg` (1): acid_terror
- [~] `scar_dmg` (1): scar_of_tarou_x
- [~] `shield_hp` (1): first_aid
- [~] `skill_dmg` (5): izayoi, kihop, power_of_land, intimidate, advanced_book
- [ ] `speed_dmg` (1): cart_revolution_x
- [~] `sphere_power` (1): call_spirits
- [ ] `splash` (5): throw_stone_x, throw_huuma, throw_huuma_x, throw_zeny_x, kunai_explosion_x
- [ ] `spread_bounce` (2): earth_spike, earth_spike_x
- [~] `summon_dmg` (3): power_of_life, spirit_of_life, bunch_of_shrimp_x
- [~] `tank_def` (6): grand_cross_x, killing_strike, killing_strike_x, gospel_x, shield_chain_x, holy_cross_x
- [~] `tank_def_pct` (1): martyrs_reckoning_x
- [~] `tank_hp` (6): grand_cross_x, killing_strike, killing_strike_x, gospel_x, shield_chain_x, holy_cross_x
- [~] `throw_dmg` (1): shuriken_training
- [ ] `trap_dmg` (1): beast_bane
- [ ] `trap_vuln` (1): beast_bane
- [~] `vuln` (2): provoke, provoke_x
- [ ] `zeny` (1): steal
- [~] `zeny_cost` (6): throw_zeny, throw_zeny_x, mammonite, cart_termination, mammonite_x, cart_termination_x
- [~] `zeny_discount` (1): discount
- [ ] `zeny_power` (2): cart_termination, cart_termination_x

Skills that deal damage without a `damage` field: heat_barrel (heat), mirror_image_x (mirror), mirror_image (mirror), mild_wind (mild_wind), union (union), soul_link (soul_link), critical_explosion (fury), steel_body (steel_body), martyrs_reckoning (sacrifice), martyrs_reckoning_x (sacrifice)

- `legends.gd` functions (9): _is_bash, damage_mult, fury_start, fury_hit, fury_end, after_hit, mark, on_kill, _nearest
- `uniques.gd` functions (146): _say, _burst, _restore, on_basic_hit, _scythe, _blood_moon, _quake, _great_quake, _fissures, _rail, _beam, _beam_part, _helix, _shock_ring, _sparks, _scorch, on_kill, _bone_boss, _bone_general, bone_guard, bone_bite, hurt, _aegis, _blood_pool, after_hurt, _tiger_roar, tiger_mult, on_heal, _holy, try_ankh, ankh_ready, _ankh_judgement, tick, _final_experiment, orb_sets, _draw_orbs, _tick_souls, on_kick, after_cast, _gifts, _gift, _heat, _eruption, _tick_volcano, _embers, net_look, draw_puppet, _ice, _shatter, _shatter_look, _shatter_say, _tick_night, _night_kill, _tick_flies, _puppet_flies, fly_count, _fly_visual, _orbit_flies, _infested, _infest, plague_death, _plague_bursts, _plague_burst, _plague_swarm, _plague_marks, _tick_overload, overload_swing, excal_cast, _ex_bank, charge_steps, overload_stage_at, overload_part, overload_power, overload_ready, cannon, _is_excal, _is_bulwark, overload_net_fx, _short, overload_fire, bulwark_gain, bulwark_power, _bulwark_level, bulwark_fire, _bulwark_slam, _bulwark_hit, _bulwark_tex, _bulwark_raise_fx, _bulwark_raise_draw, _bulwark_slam_fx, _bulwark_wave, _bulwark_slam_draw, _bulwark_wall, _ov_length, _ov_target, muzzle_of, _overload_shot, _flat_hit, _overload_warm, _overload_charge_fx, _overload_beam, _ribbon, _band_texture, draw_overload, _excal_level, excalibur_fire, _ex_half, _ex_k, _ex_aim, _ex_local, _excal_charge_fx, _excal_charge_draw, _excal_shot, _excal_wave_fx, _excal_wave_draw, _ex_beam, _ex_sword_h, _ex_sword, _ex_alpha, _ex_sweep, _ex_rising_sword, _ex_motes, _ex_light, _ex_sword_texture, _ex_band, _ex_band_texture, _sonic_cut, _sonic_swing, _sonic_clear, _sonic_ring, _seal_radius, _seal_place, _tick_sonic, _sonic_burst, _slash_texture, damage_mult, coma_hit, coma_look, after_damage, queen_state, queen_wind, _queen_add, _tick_queen, _queen_storm, _queen_strike, _queen_sparks
- `rebel.gd` functions (9): gun_tag, after_hit, on_cast, mark, marks_of, unmark, dragon_tail, _sights, _sight_texture
- `dots.gd` functions (22): on_hit, ninja_fire, burn_on, heat_gap, bleed_on, _int_share, _burn_mark, burst_at, burst, burst_many, _pool_splash, _gore, update, _spread, _core, _jump, detonate, _fx_ok, _count, count_clear, forget, clear
- `encore.gd` functions (38): _shot, note_mult, notes, _note, beat, _service, _bis, whip_step, tarot, _draw_card, card_show, note_tex, _card_texture, _card_look, clear, _pair, _flat, tick, _start, _announce, _pop, _end, _give, inside, chaos_has, hit_mult, fill_mult, on_kill, siegfried_save, net_event, client_tick, _show, _hide, _draw, _siegfried_test, _tether, test_build, _jobwin_shot
- `paladin.gd` functions (25): v2_weights, on, charges, mult, _mult_v2, block_reflect, spear_line, provoked_by, charge, judgment, judgment_fx, martyr_wave, shield_chain, _chain_fly, _chain_land, _chain_step, _chain_next, _chain_strike, chain_hit_fx, chain_burst_fx, shield_fly, _chain_link, _chain_beam, _cross_flash, draw
- `lord_knight.gd` functions (33): on, stacks, _set_stacks, tick, pierce_hit, mult, _slash, _lane, draw, slash_fx, _crescent, edge, parry_chance, parry, two_handed, approach_tick, credit, _parried, riposte, _muramasa_cut, edge_mult, edge_taken, edge_tick, draw_edge, two_hand_swing, berserk_k, berserk_aspd, berserk_tick, draw_berserk, spear_cast, spear_stacks, spear_mult, aura_skill_mult
- `thief_arts.gd` functions (27): _strongest_n, soul_breaker, _soul_fly, _soul_land, souls_now, reaper_skill, reap, on_kill, soul_hit_fx, soul_fx, _smoke, _soul_ghost, _soul_burst, strip_fx, loot_fly, _sparkle, full_strip, arrow_strip, strip, hit_mult, add_loot, loot_now, loot_cap, loot_mult, own_growth, stab_loot, raid_finisher
- `soul_linker.gd` functions (21): _stat, is_spirit, bound, next_spirits, start_wheel, tick, show_spirit, _say, net_spirit, after_cast, ka_kaite, kaite_cast, kaite_absorb, kaite_wave, damage_mult, after_hit, on_kill, sim_build, sim_report, shots_test, bench
- `doram.gd` functions (33): cast, _speed, aspd_share, summon_hits, move_share, _around, _spawn, update, _tick_picky, _tick_tarou, toughest, hero_of, _fair, _walled, _nearest, _flat, _step, _burst, _hatch, _arclouse_dash, _tick_dash, _carrot_beat, _carrot_rain, spear_meteor, catnip_powder, sea_wave, count, clear, _vanish, _track, _untrack, net_news, net_in
- `homunculus.gd` functions (15): setup, _look, _def, _power, tick, _prey, _special, _follow, _net_swing_out, net_key, net_keys, net_sync, puppets_tick, net_swing, net_promote
- `homun_combo.gd` functions (7): tick, busy, _target, _homs, start, _land, _shot
- `summons.gd` functions (13): plant, count, count_kind, guard_for, drop, shoot, _land, update, net_event, client_tick, _walk, clear, _wither
- `forge.gd` functions (14): pick, temper, temper_word, temper_look, _particles, vent, vent_look, slam, molten, molten_look, on_molten, _fx_begin, _fx_end, net_event
- `hell_late.gd` functions (68): _init, reset, level, tick, _away, _fog_quiet, draw_tick, _tick_shadows, _shadow_mechs, _shadow_spawn, _shadow_cast, _hit, shadow_down, profane, dress, profane_down, _tick_fog, _fog_spot, in_light, _fog_mark, _fog_arrow, _fog_send, _fog_news, _send, catch_up, net_promote, net_event, shown_radius, _fog_show, _fog_shader, _tick_game, dance_ring, game_text, _game_start, _game_news, calm, _game_send_state, _game_state, _gfx_build, _gfx_clear, _panel_build, _gfx_tick, _fail, _game_end, _toy_offer, give_toy, _tick_toys, _toy_rain, on_kill, _tick_mark, _hero_of, _mark_show, _mark_lock, _marks_off, _mark_clear, _mark_disc, _floor_mat, _mark_burst, _mark_burst_look, _mark_draw, _ground, _decal, _party_dps, _standing, _party_center, _later, _dir, _flat
- `job_engines.gd` functions (2): mult, resonance
- `sniper.gd` functions (8): blitz_amp, sharp, dives, trap_prey, corner, stacks, corner_mult, rearms

## 15. Order of work (proposal)

See GAME_DOCS.md, section Próximos passos (the only list that is kept up to date). What 0.2.11-0.2.15 added: PATCH_0.2.15.md.
