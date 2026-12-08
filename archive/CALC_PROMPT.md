# Prompt: montar a calculadora de dano do Midgard Survivors (rodar uma vez)

Cole o texto abaixo numa sessão nova do Claude Code aberta em `Ragnarok Survivor`.

---

Quero montar uma calculadora de dano unificada para o Midgard Survivors em `builds/model/calc/`.
Hoje cada build tem seu próprio modelo (`heal_model_028.py`, `champ_model.py`, `ninja_model.py`,
`bleed_model.py`, `combo_model.py`), e as constantes do jogo estão copiadas à mão em cada arquivo.
O objetivo é que um patch novo exija reler só o que mudou, não o jogo inteiro.

## Fontes de verdade
- Código descompilado: `builds/model/game_src/scripts_<versão>/` (gerado por `decomp.py` / `decomp_ind.py`;
  `decomp_ind.py` lê o patch instalado em AppData/Godot/app_userdata/Ragnarok Survivors/patches).
- Dados: `builds/model/game_src/data_<versão>.json` (`["game_data"]`).
- Fórmulas já mapeadas: `builds/model/NOTES.md` e `builds/model/PATCH_0.2.8.md`.
- Modelos atuais (referência e números validados): os `*_model*.py` acima.
- Rodar Python com `py -3.14`.

## O que construir
1. **`calc/extract.py <versão>`** lê os `.gd` e o `data_<versão>.json` e gera `calc/versions/<versão>/`:
   - `constants.json`: toda `const` numérica dos scripts relevantes (main.gd, player.gd, procs, skills,
     status/DoT etc.), com arquivo e linha de origem.
   - `formulas/`: o corpo das funções-chave copiado como texto, para comparar depois:
     `damage_enemy`, `recompute` do player, `_counters`, cooldown/haste, double cast, procs (gap, held pow,
     proc_level_mult), DoT (peso por swing), skill_value/overlevel, cap de atributo.
   - `data_digest.json`: skills, cartas, equipamentos, únicas, pactos, mascotes, classes, só com os campos
     numéricos que afetam dano/cooldown/proc.
2. **`calc/diff.py <versão_antiga> <versão_nova>`** gera `calc/versions/<nova>/PATCH_DIFF.md`, que lista:
   - constantes alteradas, adicionadas e removidas (valor antigo → novo, arquivo:linha);
   - funções-chave cujo corpo mudou, com diff unificado;
   - entradas de dados alteradas (skill X: dmg 68 → 81).
   No fim, uma seção "Afeta quais builds" cruzando o que mudou com o que cada build em `calc/builds/` usa.
3. **`calc/engine/`** é o motor único. Toda constante vem de `versions/<versão>/constants.json`,
   nenhum número de jogo escrito no código. Módulos:
   - `stats.py`: atributo efetivo com cap (10 + wing_stat_cap, depois meio), % de atributo, auras.
   - `player.py`: dmg_mult, skill_mult, crit / crit_dmg / ultra / letal, haste suave, área, double cast, contagem extra.
   - `damage.py`: cadeia do `damage_enemy` (vs_boss, vs_mvp, elemento e marcas de boss, Thor, broken, spread etc.).
   - `procs.py`: chance, gap de 100 ms, `(1+saved)^PROC_HELD_POW`, proc_level_mult, cartas de skill própria (`CARD_OWN_SKILL_DMG`).
   - `dot.py`: veneno, sangramento e queimadura, peso `golpes^DOT_SWING_POW`, munição com DoT.
   - `festival.py`: HP 6000·1.4^k, conversão DPS → Emperiums em 60 s.
   Cada fórmula leva um comentário com `arquivo.gd:linha` de onde veio.
4. **`calc/builds/*.py`**: as builds atuais viram configurações (classe, nível, atributos, skills e níveis,
   equipamento e refinos, cartas, potenciais incluindo Wings of Hel +10 7★, pactos, pratos, mascote, alvo).
   Comece por: Quadrille Champion (Heal proc), Champion combo, Champion Asura, Kagerou bleed, Ninja shuriken.
5. **`calc/tests/test_regression.py`** fixa os números já validados no 0.2.8 e no 0.2.7. Antes de escrever os
   testes, confirme cada número rodando o modelo antigo. Exemplos: Quadrille 550/565/580 → 140.6/141.4/142.0;
   Champion combo ≈113.5; Asura ≈96–101. A tolerância é ±0.3 Emperium.
6. **`calc/cli.py`**: `py -3.14 calc/cli.py <build> [--level N] [--version 0.2.8]` imprime DPS, Emperiums e a
   decomposição dos multiplicadores (quanto cada fator contribui).
7. Os otimizadores (`*_opt.py`) passam a chamar o motor. Eles devem buscar em todos os slots, inclusive
   o potencial das asas.

## Regras
- Não apague nem altere os modelos antigos; eles são o gabarito. Só depois que o motor bater os números,
  me pergunte se podemos aposentá-los.
- Quando o motor e o modelo antigo divergirem, investigue no `.gd` qual está certo e me diga.
- Nada de número mágico: se a constante não existe no jogo (ex.: suposição de uptime), ela vai em
  `calc/assumptions.json` com uma justificativa.
- No fim, rode os testes e me mostre a saída real, inclusive o que falhar.
