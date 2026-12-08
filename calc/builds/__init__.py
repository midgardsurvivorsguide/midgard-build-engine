"""Builds registradas. Cada uma expõe NAME, TITLE, LEVELS, DEFAULT_LEVEL, build(L), evaluate(g, L, quick), data_ids(g).
Builds com LEGACY = True ainda usam os modelos antigos (ver legacy.py)."""
from . import quadrille, quadrille_intermediate, hp_quadrille, hp_intermediate
from .legacy import champion_combo, kagerou_bleed, kagerou_bleed_122

REGISTRY = {m.NAME: m for m in (quadrille, quadrille_intermediate, hp_quadrille, hp_intermediate, champion_combo, kagerou_bleed, kagerou_bleed_122)}
