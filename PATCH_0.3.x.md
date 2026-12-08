# Patches 0.3.0 to 0.3.4.1 (2026-12-04 to 2026-12-06)

Source: official notes on midgardsurvivors.com/news (saved in `patches_raw/news_<ver>.txt`, full text) and the game code 0.3.4.1
(`game_src/scripts_0341`, `game_src/data_0341.json`, diff in `calc/versions/0.3.4.1/PATCH_DIFF.md`).
How the code was obtained (2026-12-07): the local updater had stopped at 0.3.1. The official `patch_0.3.4.1.bin` (manifest at
updates.midgardsurvivors.com/manifest.json, sha256 checked) is a Godot encrypted file: AES-256-CFB, key = md5 hex of
`updater.gd::PATCH_KEY`, header GDEC + md5 + u64 length + IV. Decrypted with `builds/model/gdec.ps1` (RijndaelManaged CFB128; `-In x.bin -Out x.pck -Pass <PATCH_KEY>`),
then layered on base + bridge + patch_0.3.1 with `py -3.14 run_with_patch.py <pck> decomp_ind.py game_src/scripts_0341` (and `dumpdata.py game_src/data_0341.json`; it monkeypatches `game_files.pack_paths`, Midgard Editor/game_files.py). Copy kept in `game_src/dl_0341/`.

## Engine status (calc, latest version = 0.3.4.1)
PORTED 2026-12-07 (tests 125 OK; old versions unchanged):
- Skill Mastery: attack skill damage x1.12 per rank at shown Lv 25/50/100/150/200 (EX shows level + 9). `stats.py::mastery_rank`.
- Attribute % cap: STR/AGI/VIT/INT/DEX/LUK % (own + all stats) count at most +60% (0.3.4). `stats.py::stat_pct_soft`.
- Card stars: positive card numbers x1.15/1.3/1.5/1.75/2 at ★1-★5 (counts fixed). Input `b["card_stars"] = {card: star}`;
  planner states do not carry stars yet, so they count as ★0 (x1). ★5 awakening lines NOT ported.
- Buffs v2: damage keys of own buffs and DEX_POWERS grow x(1 + 0.008 x base level) instead of DEX; aura_stats only buff power.
- Heal hit (Quadrille / lg_heal): x(1 + 0.008 x base level) instead of DEX, and heal power counts x0.25 (healing itself still uses DEX).
- Steel Body autocast power x(1 + 0.008 x Lv) x2. Monk combo hits (Trifecta, Quadruple, Thrust, Chain Crush) x1.3.
  Asura Strike x3 and scales with full STR.
- Class rules (input `b["rule_open"]`, default on = class has its first Rebirth): Ashura Avatar (Champion, x2.2 for 7 s after every
  15 s, averaged = x1.38), Sacraments (High Priest, +10% per own blessing skill of the 7), Double Edge (Lord Knight with a weapon in
  the shield slot, x1.25), Fortune (Whitesmith, needs the bank input), Metronome (Clown with songs, assumed full Rhythm x1.60).
- Plagiarism 2.0: one attack + one support copy per class; Stalker two of each; only the Stalker's copies hit x2 (ROGUE_COPY_DMG).
- Pact of the Arsenal (+30% skill damage, +15% haste when every skill slot holds an attack skill); Pact of the Bare Blade (no card /
  gear autocasts, basic x proc_level_mult x1.5).
- Paladin v2 skill weights: main stat x1, max HP x1.5; job dmg_more v2 (Paladin 1.2, Whitesmith 1.3).
- Everything that is data (cards, items, sets, pets, pacts, potential lines, altars, skills, constants) comes from the new JSON.

PORTED 2026-12-08, class rules with their own events (tests 127 OK, TestClassRules03; rule on vs off in a 300-level kit):
- Sanctified (High Priest, 4+ blessings): one basic/skill hit per 0.25 s leaves a cross, 0.4 s later 100% of that hit's base
  through damage_enemy again (row hp_sanct; caster.sanct, festival passes its basic / Heal hits). Sacraments + crosses: x1.75.
- Ashura Avatar double Asura: the first Asura of each Ashura window fires again 0.05 s later (spheres spent). The Asura cooldown reset
  and sphere refill at the window start are NOT modelled.
- Constellation (Star Gladiator): star per Emperium break and every 2 s on the boss, Miracle second star chance; at 7, Stellar
  Judgment = 35% of the damage since the first star x (1 + miracle_dmg), flat (the probe makes it land at that amount); 8 s
  without stars. Row sg_orbital. x1.18 in the kit.
- Secret Technique (Kagerou / Oboro): every cast is a seal; at 6, max_skills casts spread over the attack skills, 0.07 s apart,
  giving no seal (cast own="hijutsu": double casts yes, cooldown no). x1.29.
- Shield of Faith (Paladin): Faith per hit of Grand / Holy Cross, Shield Chain / Boomerang (one per 0.1 s); at 15, Glory = max HP x2
  + defense x800, holy (row pal_glory). The Emperium's touches also give Faith in the game: not counted. x2.3.
- Elite Marksman (Sniper): ASSUMPTION distance 10 m (input b["range_m"]): x1.40 damage and a 0.42 s cooldown cut per second on a
  boss (cd x1/1.42). x1.87.
- Limitless Magic (High Wizard, 7 attack skills with max_skills 7): Elemental Combo reactions x1.25. Arcane Conclave (Professor):
  spells x(1 + 0.1 x double cast chance), casts and copies.
- Lethal Crits: Assassin Cross lethal x2.5, Assassinate x5 + x1 per x1 crit damage past 3.5 (up to x10) in critf.

PORTED 2026-12-08, uniques and sets (tests 130 OK, TestUniques03; old versions unchanged: every 0.3 rule is gated on U_SPEED_REF):
- Metal Bow (u_kiel): arrow hits (basic, or skill with uses_arrows; not procs / u_*) give a charge (one per 0.12 s) and their peak per
  skill per 0.3 s goes to the energy; 8 levels (12-60 hits), x1-x10; R = 4 + level bombs, flat. Row u_kiel.
- Crimson Huuma Shuriken (u_seals): skill hits charge (one per 0.15 s); peaks go to their seal (hit element if fire/water/wind/earth/
  shadow, else U_SEAL_SKILLS, else shadow); a strike per seal x level mult, plus (seal bonus - 1) x total with 2+ seals (x1.2-x2).
- Great Talisman (u_spirits): peaks go to Chul-ho (physical) / Hyun-rok (magic) / Ki-sul (U_SPIRIT_SKILLS); casting a Ki-sul skill
  wakes Ki-sul (+40% of the other two) and charges; all three x1.5. Flat hits.
- Assumption for the three cannons (same as Railgun / Excalibur): R when the shot breaks the Emperium, and once 1.6 s before the end.
- Huuma Kraken: throw period x clamp(attack delay / 0.5, 0.5, 1) (uniques.gd::quicker, also Clone Blade); a leg by the boss after each
  throw (max 6, 6 s, a hit per 0.6 s, x(1 + 0.1 per leg holding)); 4 legs holding = the Kraken rises (150 x U_BASE per leg, every 12 s).
- Wings of the Queen: during the storm each wind hit (one per 0.1 s) adds 0.1 s (max +2 s, a strike per 0.25 s); a boss takes every
  strike again at x2 (U_QUEEN_BOSS).
- Ifrit Mask: in the fury Ifrit throws a fireball per own cast (one per 0.35 s, 40 x U_BASE + burn), and at the end Hellfire
  (150 + 20 per fireball) x U_BASE with a double burn.
- Crown of Maya: no kills on the Emperium, so no eggs and rank 0; each ant bite on the boss adds formic acid (+1.5%, max +30% damage
  taken, 3 s) and every 50 bites (at most every 15 s) Maya hits for 600 x U_BASE x summon power. x1.30 over the old logic in a kit.
- Bone Helm: the Skeleton General now goes for the festival boss (the festival check was removed): one every 8 s, 16 s, 4x skeleton
  damage. u_bone is no longer "does nothing" in 0.3.
- Star of Blessing: kicks during Union x2.2; each kick extends Union (up to +50% of its time, assumed reached). x1.54 in a kick kit.
- Santa Hat: gift period x clamp(cooldown mult, 0.5, 1); gift damage uses the support damage of Buffs v2.
- Crescent Scythe: fires at 20 souls, spends 20 and keeps the rest, cap 40.
- Bloody Oath: when-hit card damage x(1 + hit_proc_power) (x1.6), full set casts each when-hit card twice (also Quadrille heal_hit).
  The dodge/block/parry autocast never happens on the Emperium (its touch skips them).
- Nothing on the Emperium, by the code: Aegis wave / Aegis fury (charges on block/parry), Treasures of the Gods (stacks per kill),
  Book of the Dead (souls per kill), Ankh (+10% per resurrection: no deaths), Lunar Bow leaps (lone target), Night stagger.

PORTED 2026-12-08 (third block, "missing items"). The full test suite was NOT rerun after the Kagerou / ★5 / pacts / Terrain
edits: the user stopped the work there. Last full run: 130 OK, taken after Holy Wrath / Tetra / Rebellion / Stampede and before the
Six-Shooter old-version fix, the test updates (HP Quadrille 109.74, charms no longer left out), Kagerou charms, ★5 lines, position
pacts and Terrain. FIRST THING TO DO: run the tests, fix what breaks, then re-measure the Kagerou builds (charms now simulated in every version).
- Pact of the Bare Blade: basic attack crits x BARE_BLADE_CRIT 1.25 (main.gd::damage_enemy, thresholds on plain crit damage).
  festival.py `bare_ck` on the "basic" deal. Verified by reading only.
- Tetra Vortex (lg_tetra, Wizardy Staff): 3 kinds of Elemental Combo reaction within TETRA_WINDOW 10 s -> 4 neutral blasts 0.3 s
  apart, each TETRA_HIT x5 the biggest reaction (without the share), cooldown 2 s. caster.py `wiz()` / `tetra`. Not smoke-tested.
- Holy Wrath (High Priest rule): every heal CAST on the hero (own Heal, Heal procs that smite, when-hit Heal, Bible procs) adds
  heal_amount x vit_heal to a pool that bursts every LIGHT_EVERY 0.5 s as holy damage_enemy (row hp_light). Regen does not count
  (player.gd regen does not call heal()). caster.py `healed()` / `wrath_burst`, festival.py calls cs.healed. HP Quadrille 108.99 -> 109.74.
- Rebellion (rebel.gd, also 0.2.15): Crimson marks of the gun skills (GUN_MARK_SKILLS; 0.3 also copies): one stack per cast on the
  boss, at CRIMSON_BOSS_STACKS 5 the next gun cast (DRAGON_TAIL_GAP 0.6 s) blows Dragon Tail = its damage x 2 x stacks, fire.
  Six-Shooter (0.3 rule, two weapons = a weapon in the shield slot): every DRUM_SHOTS 6 shots (swings worth basic x power x mains,
  gun-class casts worth damage x 0.5) the 6th shot's worth x1.5 is banked and fired at most every 0.7 s (row drum).
  JOB_GAPS "rebellion" removed. Kit: one weapon 190.7M (tail 34M), two weapons 299.2M (drum 67M, tail 43M).
- Stampede (Spirit Handler rule): own casts are charges; at 8 (4 s apart) or 20 s after the last (first at 6 s) a herd (kind cast
  most) runs at the boss; the animals whose lane meets the boss (width + 0.7) hit once each for best doram damage x summon power x 90,
  x20 once per 20 s. Kit +43% rule on vs off.
- Kagerou charms (also 0.2.15 for the base part): own ninjutsu casts (0.3: copied fire / water / wind too) leave a charm (3; 5 with
  Mirror Image EX); ninjutsu hits x(1 + 0.1 per charm); Kaihou needs 3, one hit per charm 0.2 s apart, x1.6 with fire+water+wind.
  0.3: with the three elements the charms burst (Kaihou damage x1.6 x(1 + 0.1 per charm), fire, tag seal:kaihou), else a Mirror Image
  shadow recasts the skill at x0.5 with chance min(0.75, 0.15 per charm) after 0.15 s. "kaihou" added to DAMAGE_TYPES; JOB_GAPS
  "kagerou" removed. NOT TESTED. Assumption: Mirror Image counts as up whenever the skill is in the build.
- Card ★5 awakening lines: a boss / MVP card at CARD_STAR_MAX 5 gets its CARD_AWAKEN potential line at CARD_AWAKEN_AT (boss vals[1],
  MVP vals[3]); mods and effects, album and sockets. stats.py `card_awaken`. Socket cards now also get card stars (item_mods(g, it,
  stars)); before only album cards did. NOT TESTED; planner states still carry no stars.
- Pacts of the Horizon / Brawl (player.gd::pos_mult) in job_more like Elite Marksman. ASSUMPTION: without b["range_m"] the hero
  stands at the pact's best distance (Horizon 15 m = +60%, Brawl 3 m = +60%, both 3 m). NOT TESTED.
- Pact of the Terrain (ground zones, main.gd::ground_zone): x(1 + zone_dmg) x(1 + zone_stack per own zone already there, max 4; a
  merged zone of the same skill is one), duration x(1 + zone_time). caster.py cast_hits "ground". JUST WRITTEN, NEVER RUN.
  Not done: lasting fields (zone_time only) and traps (zone_dmg) paths.
- Water on a frozen monster x1.75 (High Wizard frost_combo) / Professor stone_combo: nothing on the Emperium (a boss is never
  frozen or petrified, it only gets the boss mark). Professor earth_slow (slowed enemy +25%) NOT ported: needs slow tracking
  (Mud reaction COMBO_MUD_SLOW does slow bosses).

STILL NOT PORTED: Pact of the Bastion (shields absorbing touches -> wave every 3 s, 4x basic + 1 per 2% max HP, cap 24; touch
absorption untested), Union of Souls (Soul Linker), Second soul (Creator), Super Novice rule pick, Rhythm as a choice, MVP signatures
of copied attacks, Dissonance as a pulse song, Meltdown EX and Signum + acid adding, Twins extra shots bounce, Druid / Karnos (whole
class), Hall of the Einherjar and map album bonuses (account inputs), Ashura cooldown reset / sphere refill, Faith from touches.

OLDER LIST (items above in this file are done):
NOT PORTED yet (each needs its game function read and a test):
- Bare Blade crit x1.25 on the real basic attack; Holy Wrath (heals as holy damage around the healed hero; matters in party/self-heal);
  Ashura extra jabs visuals only; Kagerou 3-element charms / Triple charm / shadow copies; Tetra Vortex (Wizardy Staff); Water on
  frozen x1.75; Six-Shooter (Rebellion); Stampede (Spirit Handler); Union of Souls; Second soul (Creator); Super Novice rule pick;
  Rhythm as a choice (assumed full); MVP signatures of copied attacks; Dissonance as a pulse song; Meltdown EX and Signum+acid
  adding; Pact of the Horizon / Brawl / Terrain / Bastion; Twins extra shots bounce (guns); Druid / Karnos (whole class); Hall of the
  Einherjar bonuses (account input); map album bonus; card ★5 awakening lines.
- Optimizer (`calc/optimize.py`) results from 0.2.15 (Stalker 142.74 etc.) are OBSOLETE; rerun only when the user asks.

Measured: Quadrille Champion (calc/builds/quadrille) 140.67 -> 121.62 (dark 40 min 121.15). Main cause: the Heal hit now uses
base level (x(1+0.008 x 550) = x5.4 against DEX support) with heal power at a quarter, and the +60% attribute cap.
The patch notes measured Champion autocast Heal x0.14.
High Priest Quadrille (calc/builds/hp_quadrille) 134.43 -> 108.99. Both builds were extreme 0.2.15 DEX builds (+168% to +244%
attribute %, DEX 1,055-1,168): the cap cuts DEX to ~500 and Buffs v2 moves the Heal hit and buff damage from DEX (support x54-59)
to base level (x5.5); decomposition (HP): stat cap ~-4, Buffs v2 ~-12 to -17, heal power share ~-1.3, data ~-4.5. The notes'
x0.79 for High Priest was a lighter build. Heal builds must be re-optimized for 0.3 (DEX no longer feeds damage).

## What changed, by system (all versions)

### Classes and rules (0.3.0, each advanced class gets a rule after its first Rebirth)
- Limitless Magic (High Wizard: 7 skill slots, full slots = Elemental Combo +25%; Water on frozen x1.75), Wizardy Staff + Tetra
  Vortex (0.3.4: 3 reactions in 10 s, x5 the strongest reaction, cd 2 s).
- Refine +30 (Whitesmith, +4 refine per ore), Fortune x(1 + 1.5 per x10 zeny above 1M, cap 1,000M), own mult 1.5 -> 1.3, Pushcart
  grows like a skill, forge tempering never makes a hit worse.
- Second soul (Creator). Lethal Crits (Assassin Cross: lethal x2.5, Assassination x5 + x1 per x1 crit dmg past 3.5, up to x10).
- Plagiarism (Stalker: 2 attack + 2 support copies, copies x2; Double Strafe fear + Loot; Double Attack / Snatcher with a bow).
- Union of Souls (Soul Linker), Wild Bond (Druid/Karnos: two pets), Secret Technique (Kagerou/Oboro: 6 seals cast every attack
  skill; 0.3.4 Mirror Image twice as fast, EX 6 shadows), Holy Wrath + Sacraments + Sanctified (High Priest), Stampede (Spirit
  Handler), Arcane Conclave (Professor: +10% per 100% double cast), Shield of Faith / Glory (Paladin), Constellation (Star
  Gladiator), Ashura Avatar (Champion), Own Set / Jack of All Trades (Super Novice), Double Barrel + Six-Shooter (Rebellion),
  Double Edge (Lord Knight), Accelerando / Hypnotic Dance + Metronome (Clown / Gypsy), Elite Marksman (Sniper: +6%/m from 2 m up
  to +40%; 0.3.4 Guardian Falcon).
- Buffs v2: own buff damage grows 0.8% per base level (not DEX); Signum Crucis + Meltdown/acid from one hero add; Meltdown 12%+4%/lv,
  Meltdown EX; Provoke frailty grows like buffs; Heal hit and Santa Hat gifts by base level, heal power counts x0.25.
- Champion compensation: Steel Body autocasts by base level x2, combo hits +30%, Asura full STR x3.
- Lord Knight: Double Edge, Aura Blade / Berserk / Spear Mastery grow like buffs, Masamune 0.2 s, Two-Hand parry 0.3 s.
- Assassin: Shadow Flee (Improve Dodge), Cloaking half of hits miss.
- 0.3.1: Plagiarism copies are the carrying class's own skills (every class bonus applies; per class list in news_0.3.1.txt),
  Bare Blade x1.5 and crits x1.25, Union of the Sun, Moon and Stars grows past the cap, Angeling / Kathryne Keyron stars.
- 0.3.2: Karnos Wild Cycle (x2.25 per charge, x57.7 at 5) and skills by base level; Creator plants guard, Chemical Protection;
  gun extra shots bounce; monster speed cap; Pact of the Arsenal.
- 0.3.3: Star Gladiator Warmth of the Moon + Solar/Lunar/Stellar Miracle; Rebellion Platinum Altar (+5%/lv vs Crimson Marker);
  Clown Metronome +7.5% per Rhythm (x1.60), own x1.30, wider Dissonance; 4 position pacts (Terrain, Bastion, Horizon, Brawl).
- 0.3.4: attribute % cap +60% (compensation in Star Crumbs); Energy Coat damage cut 20-30%; barriers cap 3x max HP; Cursed Blood
  heals x0.75 and cap 25%/s; Pact of the Arsenal also -15% damage taken.

### Gear, cards, Star Potential
- Card stars ★1-★5 (x1.15/1.3/1.5/1.75/2), ★5 awakening line on boss (Epic) and MVP (perfect Legendary) cards; per-map album bonus.
- Cards moved slots (weapon 54 -> 34 cards; 26 -> 16 skill procs on weapons), many reworked; elemental shield cards -15% taken
  and +5% dealt vs their element; card chance now boosts boss/MVP cards, LUK 2% -> 0.8% per point.
- Star Potential: all stats 2/3/4/5%; damage 6/9/12/15; vs boss/MVP 9/15/18/22; skill 12/18/22/27; basic and proc 15/24/30/36;
  DoTs and summons 18/30/38/45; crit dmg 18/30/39/48; double cast 6/9/12/15; cooldown 8/12/15/18; new +% defense, +% EXP.
- New uniques: Metal Bow, Crimson Huuma Shuriken, Great Talisman (charge 8 levels, discharge with R). Reworked: Huuma Kraken,
  Wings of the Queen, Ifrit Mask, Crown of Maya, Star of Blessing; buffed: Ankh, Crescent Scythe, Book of the Dead, Clone Blade,
  Santa's Hat, Orc Hero Helm, Moonlight Dagger, Owl Baron's Storm Bow.
- Sets: Bloody Oath, Aegis (5 charges), Treasures of the Gods, Diabolus Arcane (+25/+40%), Dream of Morpheus; Odin's Grace buffs
  +40% / +30% (was +50/+50).
- Pacts: Bare Blade (new), Ashes skills burn, Venom spread, Obsession 100%, Yoke, Counter wave, Retaliation on dodge; Arsenal (0.3.2),
  Terrain / Bastion / Horizon / Brawl (0.3.3).
- MVP pets reworked, 3 new (Kiel D-01, Evil Snake Lord, Incantation Samurai). Altars: one role per god, weighted by build; new
  Freyr, Ullr, Eir, Skadi, Vidarr; Aruna's Temple (prayers).
- Level-up picks x2 from Lv 1, x3 from 99, x4 from 200, x5 from 300. Rebirth uncapped; Hall of the Einherjar (account bonuses up to
  Swordsman +30% HP, Mage +15% skill dmg, Archer +15% aspd, Gunslinger +40% crit dmg, Ninja +12% recharge, Taekwon +20% vs MVP...).

### Modes and world
- Horde Mode, MVP Rush (weekly rankings), Hell 16 (Eyes of Odin), maps Amatsu / Gonryun / Kiel, Druid -> Karnos class,
  elites charge and slam, heal-per-second caps, rankings weekly. Horde retuned in 0.3.1-0.3.4.1 (Fury, Descent, HP x0.8).
- Danger 1-3 extra damage only vs bosses (0.3.2); Danger 2-14 regular monsters tougher.
