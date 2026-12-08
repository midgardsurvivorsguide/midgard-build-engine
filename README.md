# Midgard Survivors - build engine and guides

Open-source damage engine and guides site for the game **Midgard Survivors**. A fan project, not affiliated with
the game's developers. Game names, data and art belong to their owners.

- `calc/` - damage engine (Python 3.14): simulates a build against the Emperium boss, numbers taken from the game's
  own constants (`calc/versions/<version>/`). One folder per game version.
- `site/` - source of the guides site and the Build Lab planner (`site/build.py`).
- `share-worker/` - Cloudflare Worker for public builds and feedback (set your own ids and secrets).
- Root scripts (`*_model.py`, `*_opt.py`) - older one-off models, kept for reference.

## Start here
Read `HANDOFF.md` (state of the work and what to do next), then `GAME_DOCS.md` and the docs in `docs/`.

Tests: `py -3.14 -m unittest calc.tests.test_regression`

This repository has no game code. To port a new game version you need your own copy of the game and your own decompile,
then `calc/extract.py` and `calc/diff.py` (see `calc/README.md`).

## Credits
- Phenom - Quadrille Champion build.
- Mochi - High Priest Heal Smite x Lex build.

## License
Code: MIT (see `LICENSE`). Game data, names and images are not covered by this license.
