# Patch 0.2.8 → 0.2.10 (0.2.9 e 0.2.10, 2026-11-23) — o que muda para as builds

Fontes: notas oficiais (`updates.midgardsurvivors.com/manifest.json`), código em `game_src/scripts_0210/scripts`,
dados em `game_src/data_0210.json`, diff da calculadora em `calc/versions/0.2.10/PATCH_DIFF.md`.

## Impacto medido (calc, `py -3.14 calc/cli.py <build> --compare 0.2.8`)
| build | 0.2.8 | 0.2.10 | por quê |
|---|---|---|---|
| Quadrille Champion (Nv 565) | 141.36 | 141.36 | Heal agora é skill de INT, mas o proc do Champion usa o caminho do ataque básico (STR), que já era maior |
| Quadrille Champion intermediário (Nv 367) | 96.9 | 96.9 | idem (Hell 15: o Immortal Stew dá mais vida, ver abaixo) |
| High-Priest Quadrille, Mochi (Nv 555) | 131.40 | 131.85 | Heal passa a somar `proc_int_basic` (INT acima do atributo do básico) no proc |
| High Priest intermediário (Nv 367) | 98.26 | 98.26 | INT baixa, o bônus não aparece |
| Champion combo, Kagerou bleed | — | — | LEGADO: o motor não mede. O veneno ×2 favorece a Kagerou (Venom Knife); porte antes de confiar |

## Mudanças no motor (com arquivo:linha)
- `SKILL_SCALE.heal = {int: 1}` (novo): o castigo da Quadrille escala com INT, não com STR. O motor já lia a tabela.
  Com isso `proc_by_int("heal")` fica verdadeiro e o proc ganha `proc_int_basic` / `proc_int_hit` (player.gd:1160/1196, `proc_kind_mult` 2432). **Implementado.**
- `player.gd::basic_stat`: com Mace Mastery o ataque básico usa max(STR, INT). **Já era assim no jogo e faltava no motor.** Corrigir isso
  mudou o High Priest também no 0.2.8: 126.8 → 131.4 (sem Lex 118.0 → 122.6). O teste foi atualizado; esse número nunca foi validado no jogo.
- `skill_value`: `over_dmg_step` para o campo damage (falcão, armadilhas, EX do Archer). Implementado em `engine/stats.py`.
- `_counters`: Dragonology (`effects.dragon`) é um multiplicador próprio. Implementado em `engine/player.py`.
- Não portados (nenhuma build registrada usa): Assassinato, Presa, Detonador, Bone Helm (muralha), Recognized Spell, marcas do Rebellion, Shield Chain, Full Strip, Soul Destroyer.

## O que importa para as builds
- **Quadrille (Champion e High Priest):** castigo do Heal com INT. Champion não muda (proc pelo básico de STR). High Priest +0.45.
- **Veneno ×2** (`POISON_FLAT 2 → 4`): todo tique de veneno dobra. Explosões (Envenom EX lançado, Infiltrator) não mudam.
- **Diabolus (set):** veneno +40% (2 peças) / +60% (4), e passa para 2 monstros ao morrer. **Anéis de Chama:** proc_power ×1.4 / ×1.8 (multiplicador à parte, antes somava ao básico).
- **Immortal Stew:** +1 de vida por abate até 2000 (antes 1500), depois +2 a cada 5 (antes +1 a cada 3). Ajuda todas as builds de Hell 15 que usam o prato.
- **Asura Strike EX:** escala com vida máxima 1 + 0.013·vida^0.68 (antes 0.023·vida^0.6): melhor com muita vida.
- **dmg_more novo:** Assassin Cross/Stalker ×1.4, Creator ×1.4, High Wizard ×1.3, Sniper ×1.3, Spirit Handler 1.35 → 1.5, Clown/Gypsy ×1.15, Rebellion ×1.15.
- **Professor:** Dragonology (+15% a +43%, multiplicador à parte), Double Casting ×2, lançamento quíntuplo acima de 300%.
- **Wizard/HW:** Recognized Spell (recarga vira dano de skill); combos elementais ×1.35 (antes ×1.2).
- **Falcão e armadilhas** deixam de escalar com o Nv base e passam a escalar com o nível da skill (iguais nos níveis habituais).
- **Bone Helm:** refeita (muralha de esqueletos que absorve golpes e aumenta a vida máxima).
- **Cartas:** Mistress −20% recarga e +20% dano de skill; Orc Lord −10% recarga.
- **Builds salvas:** nível mínimo 80 (Torre, Festival, Chefe do Mundo); toda partida normal com Nv 80+ salva a build.
- Novo juramento Feridas abertas (cura reduzida); juramentos máximos somam 40 pontos.

## Planner e simulador (2026-11-24)
- Planner passou para 0.2.10: `make_planner_data.py` lê `data_0210.json` (371 itens, 4 novos); o motor empacotado (`planner/calc.json`) já seguia a versão mais nova.
  O extrator não pegou `SAGE_UPGRADES` no 0.2.10 (tem `10.0 / 3.0` dentro); o planner usa o máximo do Holy Water (20, igual) como padrão.
- DoTs no motor: no 0.2.10 a explosão do Envenom EX (`poison_burst`) usa `POISON_BURST_FLAT` = 2, e os tiques usam `POISON_FLAT` = 4 (main.gd::_poison_hit ganhou o parâmetro `flat`). Implementado em festival.py.
- Constantes usadas pelo medidor e pelas lutas de MVP (Ymir, RAID_TANK, MVP_TIME, ENDLESS_*) e pelos DoTs (DOT_SWING_POW, BLEED_*, BURN_*) não mudaram.
- Simulador no planner: Quadrille Champion, 40 min Hel = 141.32 no 0.2.10 (igual ao 0.2.8).
- Export de build do jogo (novo no 0.2.10, `core/build_card.gd`): "MSB1." + base64url(gzip(JSON)), código curto em `relay.midgardsurvivors.com/b/<código>` (CORS aberto). Base para o import público no planner.
