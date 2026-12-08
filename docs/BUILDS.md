# Build notes not on the site

> 2026-12-07: every Emperium number in this file is from engine 0.2.15. Game 0.3.x changed the Heal hit, buffs, stat %,
> Plagiarism and class rules (PATCH_0.3.x.md): recompute before reusing any of them. Optimizer results are obsolete.

## Stalker auto-cast (chat only, user 2026-12-01; not a site build, not simulated)
Reference was a Discord screenshot of another player (no export code): Orc Dungeon H15 Hard, Lv 504, 43 min; damage Meteor Storm auto 25%
+ burn 21%, Gravitation Field 17%, LoV 14%, Status Combo 10%, Storm Gust 9%; STR 75 AGI 69 VIT 67 INT 169 DEX 292 LUK 70.
Open question: which stat raises Preserve damage (code says basic = STR, the player had DEX 292). Next if asked: Stalker build in calc.
Soul (chat 2026-12-01): Soul of Morpheus Bracelet (status_vuln .15; SG freezes, Meteor burns); Soul of Bradium Shield if no shield; Soul of Flame Armor if Bloody Knight Armor is worn. Alternative: Soul of Flame Lord Crown (+.25 proc chance) and a Valkyrie Helm on the head. Wearing the item turns its soul off; Phoenix Mantle soul gives nothing.
Plagiarism copy list + source boss: Midgard Editor/catalog_base.json "plagiarism" (check there whether Meteor Storm / Gravitation Field can be copied).

## Engine Emperium builds, Stalker and Star Gladiator (2026-12-02, calc/optimize.py, NOT tested in game yet)
Lv 565, 1517 level points (2.69/level), Wings of Hel +10, everything +10 grade S, every potential line Perfect, account = 40 min dark-path
estimate (site default). Optimizer local optimum on a deterministic simulation; the user will test in game and report.
Links: local Build Lab http://localhost:8765/planner/#z=<payload in builds/model/out_opt/links.json>; the live site needs the 3+1 Plagiarism push first.
States: builds/model/out_opt/<name>_state.json. Logs: out_opt/*.log.

### Stalker: Back Stab EX + bleed, 4 Plagiarism copies: 128.23 Emperiums (damage: bleed:back_stab_x 58%, back_stab_x 42%)
- weapon: Ginnungagap | cards: Lord of the Dead Card, Argiope Card | trait: - | pots: dot/stats/stats
- shield: Mirror Shield | cards: Clock Card, Clock Card, Clock Card, Clock Card | trait: echo | pots: boss/boss/boss
- head: Ribbon | cards: Agav Card, Agav Card, Agav Card, Agav Card | trait: hunter | pots: boss/stats/stats
- mid: Ifrit's Eye | cards: Agav Card, Agav Card | trait: - | pots: stats/stats/stats
- low: Fish in Mouth | cards: - | trait: hunter | pots: stats/stats/stats
- armor: Diabolus Robe | cards: Christmas Cookie Card, Satan Morroc Card | trait: - | pots: stats/stats/stats
- garment: Diabolus Manteau | cards: Nine Tail Card, Necromancer Card | trait: - | pots: stats/stats/stats
- shoes: Tiger Footskin | cards: Eddga Card, Moonlight Flower Card | trait: - | pots: stats/stats/stats
- acc1: Diabolus Ring | cards: Vitata Card, Vitata Card | trait: - | pots: stats/stats/stats
- acc2: Diabolus Ring | cards: Smokie Card, Vitata Card | trait: - | pots: stats/stats/stats
- wings: Wings of Hel | cards: Moonlight Flower Card, Moonlight Flower Card | trait: - | pots: stats/stats/stats
- soul: Soul of Odin's Blessing | cards: - | trait: - | pots: -
- pacts: vengeance, grace, agony | dishes: mastela_wine, desert_scorpions, twin_skewer | pet: fallen_bishop
- album: Wolf Card, Argiope Card, Vanberk Card, Agav Card | plagiarism: signum_crucis, meltdown, weapon_perfection, poem_of_bragi
- skills: {'full_strip': 5, 'gangster_paradise': 3, 'intimidate': 105, 'back_stab': 150, 'envenom': 5, 'vultures_eye': 5, 'signum_crucis': 150, 'meltdown': 150, 'weapon_perfection': 155, 'poem_of_bragi': 10}
- run stats: {'str': 160, 'agi': 5, 'vit': 0, 'int': 0, 'dex': 450, 'luk': 164} (base {'str': 2, 'agi': 2, 'vit': 3, 'int': 4, 'dex': 2, 'luk': 26})
- IN-GAME TEST (user, 2026-12-02, code midgardsurvivors.com/build/#4CC4NF3H): 119 Emperiums at Lv 490 (engine 128.23 is at Lv 565), rank 164/2988.
  Damage: Back Stab EX bleed 3.2Sx (~83%), Back Stab EX 669.3Qi (~17%), basic 19.7Qi, Lex Aeterna 5.4Qi, Envenom 2.7Qi, Full Strip EX 2.5Qi.
  The bleed comes from Back Stab EX itself (SKILLS.back_stab_x: bleed_chance 1.0, bleed_stacks 2), so the bleed cards (Agav x6 = bleed_power
  + bleed_dmg, Wolf in the album = bleed_dmg) are right. The user had asked why bleed cards with no bleed source: answer = Back Stab EX bleeds on every stab.
  Engine bleed share was 58% vs game ~83%: FIXED 2026-12-02, the engine left out Intimidate on the Stalker's DoTs (thief_arts.gd::hit_mult).
  After the fix the engine build (out_opt/stalker_state.json, run stats scaled by level): Lv 490 128.13, Lv 565 131.36 (was 128.23), Lv 630 133.68; bleed 86%.
  Engine totals are still not compared with the export's own build (different skills/gear: Assassin Cross of Sunset copy, Meltdown 120, WP 89):
  DONE 2026-12-02: imported 4CC4NF3H -> engine 121.30 (game 119) after the Back Stab blink-lock fix (docs/ENGINE.md). This engine build re-scores 123.57 at Lv 565.
  Rank 1 Rogue line Dec 2026: Feyua 145 Emperiums, 27.28Sp, Stalker Nv 630 (no export code).

### Star Gladiator: bleed basics x Kick Fury (no Maya): 116.86 Emperiums (damage: bleed 88%, basic 11%, bleed:pet:mistress 1%)
- weapon: Star Fists | cards: Hornet Card, Argiope Card, Argiope Card, Argiope Card | trait: - | pots: stats/stats/stats
- shield: Mirror Shield | cards: Shelter Card, Shelter Card, Shelter Card, Shelter Card | trait: serrated | pots: stats/stats/stats
- head: Apple of Archer | cards: Agav Card, Agav Card, Agav Card, Agav Card | trait: serrated | pots: stats/stats/stats
- mid: Ifrit's Eye | cards: Agav Card, Kathryne Keyron Card | trait: - | pots: stats/stats/stats
- low: Fish in Mouth | cards: - | trait: serrated | pots: stats/stats/stats
- armor: Tights | cards: Angeling Card, Angeling Card, Angeling Card, Angeling Card | trait: serrated | pots: stats/stats/stats
- garment: Diabolus Manteau | cards: Beelzebub Card, Nine Tail Card | trait: - | pots: stats/stats/stats
- shoes: Tiger Footskin | cards: Eddga Card, Eddga Card | trait: - | pots: stats/stats/stats
- acc1: Diabolus Ring | cards: Vitata Card, Vitata Card | trait: - | pots: stats/stats/stats
- acc2: Diabolus Ring | cards: Vitata Card, Vitata Card | trait: - | pots: stats/stats/stats
- wings: Wings of Hel | cards: Beelzebub Card, Beelzebub Card | trait: - | pots: stats/stats/stats
- soul: Soul of Sleipnir | cards: - | trait: - | pots: -
- pacts: vengeance, blood, agony | dishes: desert_scorpions, mastela_wine, lucky_soup | pet: mistress
- album: Argiope Card, Agav Card, Wolf Card, Beelzebub Card | plagiarism: meltdown
- skills: {'peaceful_break': 150, 'union': 1, 'heel_drop': 1, 'hatred_stars': 126, 'meltdown': 150, 'warmth_sun': 5}
- run stats: {'str': 398, 'agi': 134, 'vit': 0, 'int': 0, 'dex': 482, 'luk': 70} (base {'str': 2, 'agi': 2, 'vit': 3, 'int': 4, 'dex': 2, 'luk': 26})

### Star Gladiator: Crown of Maya ants (INT): 126.93 Emperiums (damage: u_maya 100%)
- weapon: Star Fists | cards: Hornet Card, Argiope Card, Argiope Card, Argiope Card | trait: - | pots: stats/stats/stats
- shield: Mirror Shield | cards: Bigfoot Card, Bigfoot Card, Bigfoot Card, Bigfoot Card | trait: hunter | pots: stats/stats/stats
- head: Crown of Maya | cards: Mistress Card, Mistress Card | trait: - | pots: stats/stats/stats
- mid: Ifrit's Eye | cards: Mistress Card, Mistress Card | trait: - | pots: stats/stats/stats
- low: Fish in Mouth | cards: - | trait: hunter | pots: stats/stats/stats
- armor: Silk Robe | cards: Christmas Cookie Card, Christmas Cookie Card, Christmas Cookie Card, Christmas Cookie Card | trait: hunter | pots: stats/stats/stats
- garment: Diabolus Manteau | cards: Nine Tail Card, Nine Tail Card | trait: - | pots: stats/stats/stats
- shoes: Sleipnir | cards: Eddga Card, Matyr Card | trait: - | pots: stats/stats/stats
- acc1: Diabolus Ring | cards: Vitata Card, Vitata Card | trait: - | pots: stats/stats/stats
- acc2: Diabolus Ring | cards: Vitata Card, Vitata Card | trait: - | pots: stats/stats/stats
- wings: Wings of Hel | cards: Beelzebub Card, Osiris Card | trait: - | pots: stats/stats/stats
- soul: Soul of Odin's Blessing | cards: - | trait: - | pots: -
- pacts: vengeance, agony, bond | dishes: honey_pastry, mastela_wine, hwergelmir_tonic | pet: orc_lord
- album: Argiope Card, Hydra Card, Osiris Card, Vitata Card | plagiarism: meltdown
- skills: {'peaceful_break': 150, 'union': 1, 'heel_drop': 1, 'hatred_stars': 150, 'kihop': 5, 'meltdown': 150}
- run stats: {'str': 0, 'agi': 195, 'vit': 0, 'int': 197, 'dex': 551, 'luk': 117} (base {'str': 2, 'agi': 2, 'vit': 3, 'int': 4, 'dex': 2, 'luk': 26})

## Stalker community exports (Discord #stalker, 2026-12-02, engine 0.2.15, Build Lab sim with the export's own account)
Ranking 2026-12-02 (Rogue/Stalker solo): Feyua 145 (Nv 630), trueb 133, Chakra 128, risuchi 124; user #9.
| Code | Player | Lv | Sim | Plagiarism |
|---|---|---|---|---|
| 4YNMQ956 | Chakra (rank 3, 128 in game) | 668 | 125.69 | signum/meltdown/grand_cross/faith |
| Q2S5Q4HJ | Haz | 522 | 121.10 | meltdown/adrenaline_rush/weapon_perfection/signum |
| Q2J7BH2K | Chakra | 616 | 117.95 | meltdown/mystical_amp/signum/weapon_perfection |
| SYZBF55G / QDMGPSR2 / BVQ2G735 | Moon | 556/537/502 | 111.29/110.44/105.52 | meltdown/venom_splasher/weapon_perfection/signum |
| CR9WCDKS | Niha | 609 | 107.95 | adrenaline_rush/meltdown/lex_aeterna/signum |
| S45GCRP5 | Haz | 535 | 107.63 | |
| 4EH7S439 / BH7JD78Z / 92YXZMH5 | Bulalu | 553/551/531 | 104.59/99.51/98.42 | poison rings (Diabolus Ring + Vitata) |
| AC5KGDVQ Vasha 669 102.0; A3FVJQ6K 101.57; AYDPA9TE 489 97.81; 0WNJ9F0S Yoink 602 81.28 | | | | |
- Check: Chakra 4YNMQ956 sim 125.7 vs 128 in game (-2.3): the engine is close on a real Stalker.
- Top builds are Double Strafe + Roguemaster's Bow (Soul of Ballista, Orc Baby cards, Spore cards, Elven Ears/Pipe hunter), not Back Stab bleed.
  With the optimizer's 40-min account estimate: Chakra 123.74 (Lv 668), Haz 121.40 (Lv 522) -> Haz is the most level-efficient seed.
- States: out_opt/st_chakra_4YNMQ956.json, out_opt/st_haz_Q2S5Q4HJ.json. Optimizer runs at Lv 630: st630a (from the Ifrit page), st630haz (from Haz).
- Discord talk: "poison rings tech" (Diabolus Ring x Argiope corrosion), Stalker "held up by Plagiarism", common copies Signum Crucis + Meltdown.
- Overnight 2026-12-02/03 (Lv 630, LUK points budget, 40-min account estimate): Double Strafe from Haz seed (st630haz) 140.99 at 06:18 and climbing;
  no-Roguemaster run picked hunter_bow 137.58; Chakra seed 137.19; Back Stab lineage converged at 133.18 (st630bs_r3). Chain: out_opt/night_chain.py
  (target raised to 150, runs until 23:00 on 2026-12-03, max 10 workers).

## High Priest intermediate, Hell 15 (chat only, 2026-11-24; NOT tested in game, no site page)
Rules of the Champion intermediate: everything +7, no grade, no Star Potential, no wings, no MVP cards or pets. Mechanic = Mochi's Heal Smite x Lex
(credit Mochi on any page). Calc build `hp_intermediate` (calc/builds/hp_intermediate.py + data/hp_intermediate.json, Lv 367, 1143 points = the
Champion intermediate's). Judged on Hell 15, not Emperium (user).
- Gear: Morning Star 4x Mastering (Blessed); Odin Mask (Kathryne Keyron), Odin's Blessing (Angeling), Odin's Mantle (Nine Tail), Boots of Odin (Thief Bug);
  Guard 4x Thief Bug Egg (Blessed; 4x Clock = same damage); 2x Belt 4x Vitata (Blessed); Soul of Quadrille.
- Album Mastering, Angeling, Argiope, Kathryne Keyron. Pet Christmas Cookie. Pacts Overload, Vengeance, Grace. Dishes Mastela Wine, Immortal Stew, Lutie Pancake.
- Skills: Signum Crucis, Meltdown, Lex Aeterna, Heal 150; Blessing 50; Increase AGI 20; Judgment of Asgard, Aspersio, Mace Mastery 1; Assumptio 5 (EX).
  Stats LUK 100, VIT 50, rest DEX; banish STR, AGI, INT (engine: INT 100 costs ~3 vs DEX at this gear).
- Weak spot: no Steel Body. survival.py estimate 0.6 hits to die vs Champion intermediate 2.6 (estimate ignores Assumptio shield and self-heal).
  If it dies: Clock instead of Thief Bug Egg, more VIT. Next: the user tests a Hell 15 run, then a guide page in the Champion intermediate layout.

## Head card answer: Errende Ebecee vs Kathryne Keyron (YouTube comment, 2026-11-25)
On the Champion intermediate (Lv 367, 0.2.8 and 0.2.10): Kathryne 96.88 vs Errende 96.72 (-0.2%), HP 191,082 vs 192,327, same survival 2.56.
Errende's +15% healing adds only ~4% per explosion (the build already has ~+270% heal power); Kathryne's extra half hit = one more Mastering roll.
Answer given: basically tied, use the one you have; Errende for a little more safety.
- STOPPED 2026-12-07 (user: the game got big updates, stop where it is). Last logged bests on 0.2.15 (Lv 630, 40-min account estimate):
  Double Strafe from Haz seed 142.74 (st630haz, 2026-12-03 13:42), Hunter Bow 137.61, Chakra seed 137.59, Chakra no-Roguemaster 137.56,
  Back Stab 133.18 (st630bs_r3.json, the only saved state). The 142.74 state was never saved (the processes ended with the session before
  their final save); only its log out_opt/st630haz.out remains. Redo on the new patch after the engine is ported.
