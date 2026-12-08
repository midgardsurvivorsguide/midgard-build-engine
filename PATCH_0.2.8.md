# Patch 0.2.7 → 0.2.8 (2026-11-22) — o que muda para as builds

Fontes: notas oficiais (`updates.midgardsurvivors.com/manifest.json`, `notes[0]`), código descompilado em
`game_src/scripts_028/scripts`, dados em `game_src/data_028.json`, diff da calculadora em `calc/versions/0.2.8/PATCH_DIFF.md`.

## Procs (Quadrille Champion e qualquer build de proc)
- `PROC_HELD_POW = 0.75` (player.gd `_proc_cast`): os lançamentos guardados no intervalo de 100 ms valem `(1+saved)^0.75`,
  não mais `1+saved`. Isso inclui o Heal (o tipo heal passa pelo intervalo). **É a maior perda da Quadrille.**
- `PROC_LEVEL_DMG_LATE 0.01 → 0.0075`: no Nv 565 o proc_level_mult vai de 8.125 para 6.963. No Heal proc ele conta duas vezes
  (amount e kind_mult). Também vale para armadilhas, Blitz Beat e autocast de únicas.
- Fire Wall de proc: no máximo `PROC_ZONE_STACK = 2` muros por monstro.
- Carta que lança uma skill que você já tem (ou o EX): não lança mais, dá `+5 × chance` de dano na sua skill.
  Heal/shield/buff/summon e Stone Curse continuam lançando, então **Mastering e Vitata não mudam.**
- Envenom EX: o poison_burst não acontece em lançamentos de proc.

### Quadrille Champion, medido (heal_model_028 = calc, 141.40 no Nv 565)
| | Nv 550 | Nv 565 | Nv 580 |
|---|---|---|---|
| 0.2.7 | 146.6 | 147.6 | 148.3 |
| 0.2.8, mesma build | 140.6 | 141.4 | 142.0 |
| 0.2.8, reotimizada (publicada) | 140.6 | 141.5 | 142.1 |
Só a regra do nível dá −0.9; o `^0.75` responde pelo resto (−5.3). Reotimização: polimento pelo sim 141.49, reotimização
do equipamento 140.49, do zero 140.93. Mudanças: Guard → Shield (4 Maya), álbum Angeling → Vitata, níveis re-divididos.
Saídas em `out028/`; para rodar qualquer `heal_*.py` com as regras 0.2.8: `py -3.14 run028.py <script> args`.
(A versão anterior desta nota dizia −0.9 / 146.7: ela só aplicava a regra do nível.)

## DoT do ataque básico e munição
- Veneno e sangramento de vários golpes do mesmo ataque no mesmo monstro pesam `golpes^0.75` (`DOT_SWING_POW`).
- Munição nova, toda Neutra (pega o elemento da arma): sangramento 20%, queimadura 25%, veneno 30% (0.03 × golpe/s, 6 s).
  Ninja: Thorn Needle Shuriken / Rusty Shuriken / Explosive Kunai. Archer: Sharp / Poison / Flaming Arrow. Gunslinger: Bloody Shell / Poison Bullet / Flare Sphere.

## Classes
- Knight/LK: skills ×1.35, Charge ×1.6. Nova skill **Ignition Break** (o EX detona e espalha queimaduras). Parrying empurra 10%.
- Double Casting: cópias vão para outros alvos (num MVP todas acertam ele), Hindsight duplica, a INT do Sage/Prof não tem mais teto de 25%.
- Merchant: Embryo dá Homúnculo, Pushcart atropela, Cart Revolution com mais alcance, Mammonite ×2 no começo.
- Invocações: Maya 3 → 9 (burst 6 → 18), Bone 2.4 → 7.2, Beelzebub 3 → 4.5, clones ×1.5. Osiris Card +40% de dano de invocação.
- Elemental Combo e Spirit of Sea escalam com INT. Rogue/Stalker recebem também o Plágio "para todas as classes".
- Kagerou bleed (iniciante / intermediário / avançado): nada do que essas builds usam mudou.

## Modos e ranking
- **Rankings por 2ª classe** em todos os modos, inclusive o Emperium Festival (Champion → Monk, Kagerou/Oboro → Kagerou).
- Títulos semanais de campeão por classe (+5% de drop). Coração de Ymir acelera até ×2. Altares: HP do MVP no máximo ×2.
- Endless Tower: as mortes pedidas param no andar 120. Monstros simultâneos 160 → 120 (fundidos).

## Site e planner
Dados do planner re-exportados de data_028.json + patch_0.2.8.pck; a auditoria de 400 builds continua batendo (1 caso impossível).
