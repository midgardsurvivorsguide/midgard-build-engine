# Handoff - Midgard Survivors build engine and guides site

State on 2026-12-08, game version 0.3.4.1. Written for whoever continues this work.

## What this is
- `calc/` - a damage engine (Python) that simulates a build fighting the Emperium boss and gives a score in
  Emperiums. All numbers come from the game's own constants (`calc/versions/<ver>/constants.json`, `data_digest.json`),
  no hand-tuned models. One folder per game version; the engine runs any of them.
- `site/` - source of the guides site (static, built by `site/build.py`): build guides, Build Lab (planner),
  public builds and feedback (backed by the Cloudflare Worker in `share-worker/`).
- Old one-off model scripts at the root (`*_model.py`, `*_opt.py`, json outputs) - legacy, kept for reference.

## Read first
1. `GAME_DOCS.md` - main doc, house rules and the doc map.
2. `PATCH_0.3.x.md` - what changed in 0.3, what is ported to the engine and what is NOT.
3. `docs/ENGINE.md` (engine internals), `docs/MECHANICS.md` (verified game mechanics), `docs/BUILDS.md`,
   `docs/SITE.md`, `docs/LOG.md` (history and pending work).
4. `calc/README.md` - engine commands.

## Commands (Windows, Python 3.14)
- Tests: `cd builds/model && py -3.14 -m unittest calc.tests.test_regression` (~65 s).
- Run one build: see `calc/README.md` (`calc/cli.py`).
- Optimizer: `calc/optimize.py` (use `--jobs 3`, it is heavy).
- New game version: `calc/extract.py <ver> --scripts <decompiled scripts dir> --data <game data json>`, then
  `calc/diff.py <old> <new>` lists every changed constant / function / data row to port. You need your own copy of
  the game and your own decompile; game code is NOT in this package.

## Engine layout (calc/engine)
| File | What |
|---|---|
| game.py | loads a version (constants K, data tables) |
| player.py | hero state, stats, class rules, job multipliers |
| caster.py | event heap of skill casts, hit(), elemental reactions, class rules with events |
| festival.py | basic swings, procs, deal() |
| uniques.py / gear.py / stats.py | unique items, sets, item mods, cards (stars, awakening) |
| leftout.py | list of what the engine knowingly does not model (JOB_GAPS, HANDLED_FX) |
| run.py | the fight loop and the Emperium score |

Version gating: features of a newer version are switched on by the presence of its constants in K
(e.g. `"U_SPEED_REF" in K` = 0.3 uniques). `Consts.get` needs a default.

## STATE OF THE 0.3.4.1 PORT - IMPORTANT
- Ported and tested (130 tests OK): general 0.3 rules, class rules with events, uniques and sets.
- Ported on 2026-12-08 but the full tests were NOT rerun after the last edits (work stopped):
  Bare Blade crit, Tetra Vortex, Holy Wrath, Rebellion Crimson / Dragon Tail + Six-Shooter, Stampede,
  Kagerou charms, card 5-star awakening lines, Horizon / Brawl pacts, Terrain pact.
  Details, assumptions and the never-run parts are in `PATCH_0.3.x.md` (section "PORTED 2026-12-08").
- FIRST TASK: run the tests, fix what breaks (Terrain was never executed), then re-check the Kagerou builds.
- Still not ported: see "STILL NOT PORTED" in `PATCH_0.3.x.md` (Bastion, Union of Souls, Second soul,
  Super Novice pick, Rhythm choice, MVP signatures, Dissonance pulse, Meltdown EX / Signum acid, Twins bounce,
  Druid / Karnos, Einherjar and map album, Professor earth_slow, Ashura reset, Faith from touches).
- Not done: `GAME_ITEMS_0.3.4.1.md` and planner data regeneration (`make_planner_data.py`, `calc/export_web.py`),
  site rebuild to 0.3.4.1. Planner data is still 0.2.15.

## Rules kept by the project
- Credit Phenom (Quadrille Champion) and Mochi (High Priest Heal Smite x Lex) wherever their builds appear.
- Site text in EN / PT / ES / zh-TW. No emojis. Item, card and skill names in English.
- Never commit secrets (the Worker admin key, Turnstile secret, Cloudflare tokens). They live only in env / local
  gitignored files. `share-worker/wrangler.toml` holds placeholders; set your own database id.
- Intermediate builds are judged on clearing Hell 15, advanced builds on Emperium score.
