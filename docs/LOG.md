# Push log and pending (moved from the main doc 2026-12-01)

## Push log and pending (update at every push)
- 2026-12-08 (LOCAL): missing 0.3 items: Bare Blade crit, Tetra Vortex, Holy Wrath (HP Quadrille 109.74), Rebellion Crimson/Dragon Tail + Six-Shooter, Stampede, Kagerou charms, card ★5 lines, Horizon/Brawl, Terrain. Tests NOT rerun after the last edits (user stopped); see PATCH_0.3.x.md and HANDOFF.md.
- 2026-12-08 (LOCAL): 0.3 uniques and sets ported (Metal Bow, Crimson Huuma, Great Talisman cannons; Kraken legs, Queen storm, Ifrit, Maya acid/queen, Skeleton General on the boss, Star of Blessing kicks, Santa Hat, Scythe 40 souls, Bloody Oath); tests 130 OK (TestUniques03). Details in PATCH_0.3.x.md.
- 2026-12-08 (LOCAL): class rules with events ported (Sanctified, Constellation, Secret Technique, Glory, Elite Marksman, Limitless, Conclave, Lethal, double Asura); tests 127 OK; HP Quadrille 134.43 -> 108.99.
- 2026-12-07 (LOCAL, not pushed): patch notes 0.3.0-0.3.4.1 saved (patches_raw) and summarized (PATCH_0.3.x.md); game code 0.3.4.1
  downloaded (official patch, user OK), decrypted, decompiled; engine ported (general rules), tests 125 OK. Quadrille 140.67 -> 121.62.
  Pending: NOT PORTED list in PATCH_0.3.x.md, GAME_ITEMS + planner data 0.3.4.1, site rebuild and version 0.3.4.1, guides' numbers.
- NOT PUSHED (2026-12-02, Stalker check): engine Intimidate on Stalker DoTs + Back Stab blink lock (only planner/calc.json is pending in guides-site; ask before
  pushing). The planner.js pet import by name went out inside e17d147. Follow-up: re-run calc/optimize.py stalker (the old build was picked under the wrong rules).
- PUSHED e17d147 (2026-12-02): verified public builds (9, "verified in game") simulated: forge added to the engine (engine/forge.py; Whitesmith WEDE7KHU
  103.44 -> 104.44), left-out: forge gap gone, Kagerou "charms" only when the build casts ninjutsu, Blitz Beat proc test updated; planner.js label
  pt_forge_blast. 124 tests OK. Results in docs/ENGINE.md "Forge".
- PUSHED e17d147 (2026-12-02): Plagiarism cap 3 + 1 for Rogue/Stalker in planner.js; engine: Mild Wind, Blitz Beat card procs, plag caps (calc.json
- LOCAL ONLY (draft=True in build.py, hidden from guides.json; user 2026-12-02: hold until it beats rank 1 Stalker Feyua 145 Emp, build with SHOW_DRAFTS=1 to see it): local page stalker/advanced "Ifrit Mask Stalker" (129.52 sim, untested in game). Simulated pages = content_runs RUNS entry + site/run_data/SIM-*.json with "sim": true (generator: optimizer state -> export shape; prio/banish hand-made, stat limit = target stat value).
- PUSHED e17d147 (2026-12-02): 8 cards had no art in the game (Orc Shaman, Salamander, Golem, Randgris, Lord of Death, Minorous, Bomb Poring, Bloody Knight); make_planner_data.py now draws them like ro_assets.gd::card_art (gradient card + first sprite frame, all layers), also for NO_CLIENT_ART (Zherlthsh, Khalitzburg, Ktullanux). Its game_files path now points to "Midgard Editor"; run it with py -3.14 + scratchpad pylib (PIL).
  needs a site build). Stalker / Star Gladiator optimizer builds waiting for the user's in-game test.
- Pushed 9a4e4ac (2026-12-01, user approved): Paladin buffs, shields, Sleipnir, Left Hand Mastery in the totals. Only assets/planner.js, planner/calc.json, planner/data.json and planner/index.html;
  still local and not pushed: the beginner pages, icons.css and guides.json of another session, plus the data-v of the other pages.
- Pushed 76d59b2 (2026-12-01, user approved; live Gypsy test 39.09 = local): missing hits + Bard / Clown / Dancer / Gypsy (engine, planner data.json with the two dances and their icons). Checked in the local preview (Gypsy with Dancer's Whip).
- Pushed 9243e84 (2026-12-01, user): top bar is a grid, .pl-go = Import + Publish with a big Simulate DPS under them in all 4 languages (before, a flex row wrapped by text width and PT/ES pushed
  Simulate alone to the left). Under 1080 px it goes below the tools, full width. Live checked in the 4 languages.
- Pushed 7c08bb9 (2026-12-01, user approved): item 4 (uniques and legendary powers, Lab fields bank / Mysteltainn kills, box lines). Built and checked in the local preview (YGYPAV3M 60.16; a Whitesmith
  with Maya, Axe, Flies, Tiger...: rows, icons, box, bank field, console clean). Backup of calc before it: builds/archive/calc_backup_2026-12-01_preuniques.
- 2026-11-30 6fed60c: DPS meter fix, engine/planner data 0.2.15. 570e226: every damage skill of every class, one poison pool, "not in this number" box.
  58fed0a: max HP from the game's sheet. All three checked on the live site.
- 2026-11-30 acdd186 (user approved): the one-loop merge + MVP targets out of the simulator. Checked in the local preview (JSDEQ89C, XPGDSCCS, KB376VKY) and live (JSDEQ89C 63.88). Nothing waiting for a push.
  Backup of calc before the merge: builds/archive/calc_backup_2026-11-30_premerge.
- kagerou/advanced (2026-11-25 rewrite) is live since f59268c: no longer left out of pushes.
- Every build.py run changes the planner.js hash in all pages; champion/high_priest advanced show the calculator number (140.7 / 0.2.15).
- IMPORTER READS doc.auto: DONE 2026-12-01, PUSHED 402215c (user approved; live check JSDEQ89C 14 / 11 / 2, console clean). Change: (only site/planner.js: impAuto(), called by impBuild after the plagiarism copies; the built site differs from
  HEAD ee70331 only by assets/planner.js, planner/index.html and the data-v hash of every page).
  Rule (same as content_runs.auto / run_guide, by id so any export language works): rows = priority in order {id, lim, ban}; banished = rows with out + gone by icon, minus the ones with "banish at
  the limit"; a banished upgrade leaves the priority; favs by icon; fill. ban only counts with a limit (as in auto_pick.gd). Only ids of the class pool (own + imported plagiarism + stats); the rest is
  dropped silently. auto.custom === false (player set nothing: rows are just what the hero has) imports no priority, only the banishes. No auto / broken auto = the defaults. Holy Water stays at max (20).
  Limits of the export: skills the hero never had, where the player's own list ends, order of the stat banishes (they come first), the Holy Water level. gone entries without icon (stats) come from rows.
  Checked: XPGDSCCS 15 priority / 8 banishes / 2 favs, KB376VKY 14 / 9 / 0, RY8F516F 14 / 10 / 1, JSDEQ89C 14 / 11 / 2, all four identical to the guide pages' states (guides.json); round trip of the
  share payload and of the publish payload (POSTs intercepted, nothing sent) reopens identical; imported builds stay verifiable (pub-ver, game_code sent; payload ~1.3 KB of 16 KB). Variants of
  KB376VKY: no auto, null, broken rows, custom false, foreign skill, 3 favs (cut to 2), fill off, other names. Desktop 1520x760 and phone 375: tab filled, no sideways scroll. Console: only
  "prompt() is not supported" (the pane has no clipboard / prompt; Copy link fallback, old code).
  Public builds published BEFORE this keep their empty tab (the stored payload has no priority); the verified ones have game_code, so they could be filled from the relay (not done, not approved).
- CARDS WITHOUT ICON (2026-12-01, PUSHED 9b9dc43, user approved; live: RY8F516F imports 4 weapon cards, no Not imported, 14 / 10, console clean): 8 cards have no icon file in the game (data.json ic null: salamander, bloody_knight, randgris, orc_shaman, bomb_poring,
  minorous, golem, lord_of_death), so build_card.gd::_file_icon exports them with icon "" and the importer (icon only) dropped them ("Not imported: weapon: Salamander Card").
  planner.js impCard(): icon, else the English name, else the description in any language (only a unique match). The three Whitesmith exports (RY8F516F, YGYPAV3M, Z94PX5RM) had a 4th
  weapon card, Salamander, missing from site/run_data/*.json (their states came from the old importer); added there (backup of run_data before: scratchpad run_data_before). No other card
  of the 7 run exports was missing. Engine, estimate off: 58.03 -> 58.00, 60.95 -> 61.03, 59.53 -> 59.46 (+10% damage is additive to x31, Fire Wall proc small; within seed noise).
  Checked locally: whitesmith/intermediate shows Salamander (gear and cards), guide's Lab button and imports of the 3 codes have it, no "Not imported", still verified, console clean;
  guide_audit unchanged (only high-priest-advanced).
- YouTube builds (channel @furinguito = the user), approved 2026-12-01: 8 pages built, pushed f59268c (2026-12-01, with kagerou/advanced: user said "enviar tudo"). Paladin intermediate (JSDEQ89C, A1B86Z75; Lpv4MQ99nTQ), Whitesmith beginner
  (bVS4m9SFWwc) and intermediate (RY8F516F, Z94PX5RM, YGYPAV3M; uEnzSsWkS8w + fX2DXEsJkdk), Assassin Cross beginner (aqhEUiJSenI + mNOpxZXipWg) and intermediate (KB376VKY; mNOpxZXipWg),
  Stalker beginner (mg16k7_rDNk), Creator beginner (EUT0HJJr8XI), Spirit Handler advanced (XPGDSCCS; EmSQLoOI1p8).
  site/content_runs.py = all 8 (RUNS = pages from exports, BEG = beginner pages; VIDEOS = chapters); site/run_data/CODE.json made by make_run_data.py; build.py entries have per_id=True;
  guide_builds.run_guide makes the Build Lab states with priority, banishes and favourites of the export. Icons the site did not have come from planner/icons (icons.css).
  Data: exports, the author's chapters/descriptions and the game's own texts; no tips or DPS numbers of ours.
- PUSHED 3b0ec2f (2026-12-01, user: "arrume pra ficar igual a build do priest, monk"): the 4 beginner pages from videos (Assassin Cross, Stalker, Whitesmith, Creator) have the same 11 sections as
  Champion / High Priest. New site/content_beg_kits.py (K = per class data, sections() = s6-s11); content_runs.body_beg renders s1-s5 and the video (unnumbered, on top). Source: the video transcripts, which DO work
  through the TubeAlfred connector (youtube_video_transcript, 15 credits left), plus the exports KB376VKY / RY8F516F for the Hell 15 kits. Stalker and Creator have NO Part 2 video: no Hell 15 kit on purpose, add it
  when the video is out. Caption "soul of Arens" = Soul of Eremes Guile (soul_infiltrator). guide_builds.run_beginner = Lab kits (early, hell15); guide_audit PATH has the 4. Audit: all PASS except
  high-priest-advanced (pre-existing). A weapon in the shield slot is labelled Left hand (content_runs.slot_name). Checked in the local preview (PT, desktop, phone, Lab). Not checked: the other 3 languages by eye. planner.js and calc.json match HEAD at this build (only guides.json, icons.css and pages change).
  Whitesmith Oath: the video title says 22, the export and the description say 23; the page uses 23. Checked in the local preview (PT, desktop and phone, Build Lab buttons).
  Page shows refine at the start -> end of the run (export start / gear).
- THE BUILD LAB IS BETA (user, 2026-12-01): the game's export and code are the reference; when they disagree with the Lab, fix the Lab, never call the real build wrong.
- Pushed 767f325 (2026-12-01): theme.css .gp-acts, the Build Lab buttons of pages with several runs no longer overflow the side panel (seen live on whitesmith/intermediate).
- Lab fixes 2026-12-01, pushed f59268c (found with the exports): (1) lower-face items count 3 slots (tower_run.gd::_face_drop: stats x2, trait), no card sockets; legendary
  ones 0 (planner.js natSlots, web._nat_slots, guide_builds, planner_audit). Paladin 63.85 -> 64.04 / 65.09 -> 65.30; High Priest planner 134.13 -> 134.30. (2) Oridecon Research: refine cap
  10 + 2 x level (max 5) in the Lab (player.gd::ore_refine_cap); it only lasts for the run. (3) Whitesmith can wear a shield (worn from the start as Merchant; SHIELD_NO_JOBS only stops
  equipping/finding one after the job change, fix_hands does not take it off). (4) planner_audit read data_028: now data_0215. After this guide_audit only fails high-priest-advanced
  (album texts not on the page, pre-existing); kagerou-advanced passes. Tests 54 OK.
- Kafra: the import keeps ALL Kafra upgrades at max on purpose (user, 2026-12-01: easy to get). Not a gap; do not read it from the export or raise it again.
- Site version (user, 2026-12-01: change it at every game update with the commit, do not ask): build.py GAME_VERSION = planner data.json "v", so header and footer follow the data; the home highlight says Featured (no version). Pushed f24b3e7.
