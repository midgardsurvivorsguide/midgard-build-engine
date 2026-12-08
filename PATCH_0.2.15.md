# Patch 0.2.10 → 0.2.15 (0.2.11 a 0.2.15, 24 a 29/11/2026)

Fontes: notas oficiais (`updates.midgardsurvivors.com/manifest.json`), código em `game_src/scripts_0215/scripts` (o combate roda em C++ desde
a 0.2.13, mas o GDScript equivalente continua no pacote e é o que o motor espelha), dados em `game_src/data_0215.json`, diff em
`calc/versions/0.2.15/PATCH_DIFF.md`.

## Impacto medido (calc)
| build | 0.2.10 | 0.2.15 |
|---|---|---|
| Quadrille Champion (Nv 565) | 141.36 | 140.75 |
| Quadrille intermediário (Nv 367) | 96.88 | 96.24 |
| High-Priest Quadrille (Nv 555) | 132.02 (era 131.85 antes de corrigir weapon_feel) | 131.46 |
| High Priest intermediário (Nv 367) | 98.66 (era 98.26, idem) | 98.01 |
| combo, bleed, bleed_122 | legado, não leem a versão | — |

Causa principal: níveis além do teto rendem x0.95 em tudo que não é dano de skill (buffs, Heal).

## Portado para o motor
over_mult (dano x2, resto x0.95), skill_dmg_amp, duração excedente -> skill_base, magnet_area, weapon_feel relativo à arma própria do job
(antes sempre knuckle: erro antigo), needs_kind / job_only, evolução com `alt`, two_hand por item, poison_speed, own_as_proc
(Gunslinger/Taekwon), own_growth (Rogue/Stalker com Intimidate), skill_mult_plain nos procs, Killing Strike hp_k, reação elemental sem
contar os bônus do alvo duas vezes, tabela de elementos (Sagrado x Sagrado 25%).

## Não portado
dream_vuln, aegis_wave, burn_core, Thor's Wrath; Spear/Two-Hand mastery (cargas, th_share), Berserk, Aura Blade nas skills; Paladin v2 (multiplicadores e pesos);
notas do Bard; sniper (Sharp Shooting x2.5, armadilhas, blitz_amp); cópias do Rogue x2 e limite de 2 cópias multiplicadoras;
Mirror Image EX e fogo do Ninja; Walking Kafra; Plagiarism; hp/poções de VIT; power_dex_mult (Union, espíritos).
