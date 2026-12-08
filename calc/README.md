# Calculadora de dano — Midgard Survivors

Rodar tudo em `builds/model` com `py -3.14`.

| comando | o que faz |
|---|---|
| `py -3.14 calc/cli.py` | lista builds e versões |
| `py -3.14 calc/cli.py quadrille --level 580` | Emperiums + decomposição dos multiplicadores |
| `py -3.14 calc/cli.py quadrille --compare 0.2.7` | mesma build em duas versões |
| `py -3.14 calc/extract.py 0.2.9` | extrai constantes, funções e dados de uma versão |
| `py -3.14 calc/diff.py 0.2.8 0.2.9` | gera `versions/0.2.9/PATCH_DIFF.md` |
| `py -3.14 -m unittest calc.tests.test_regression -v` | testes de regressão |

## Como funciona

- **`versions/<v>/constants.json`**: toda `const` do código (números, listas, dicts simples), com `arquivo:linha`,
  + escalares do dump de dados + literais do código definidos em `anchors.json`.
- **`engine/`**: o motor. Nenhum número do jogo escrito no código: tudo vem de `g.K[...]` (constantes) e `g.G[...]` (tabelas).
  Regras que só existem a partir de uma versão usam `g.K.get(nome, padrão)`. Ex.: `PROC_HELD_POW` não existe no 0.2.7, então vale 1.0.
  Por isso a mesma build dá 147.6 no 0.2.7 e 141.4 no 0.2.8 sem mudar código.
- **`engine/__init__.py: ENGINE_SOURCES`**: quais funções do jogo cada módulo espelha. Se o corpo de uma delas muda,
  o diff manda revisar o módulo.
- **`assumptions.json`**: o que não é do jogo (semente, fases do pet, passos de suavização, estimativas de survival).
- **`builds/`**: cada build é dados (`builds/data/*.json`) + `evaluate()`. `REGISTRY` em `builds/__init__.py`.

## No site (planner)

- O painel "Ficha do personagem" do planner roda **este mesmo motor** no navegador via Pyodide.
- `site/build.py` chama `calc/export_web.py`, que empacota `engine/`, `web.py`, as constantes e os dados da versão mais nova
  em `site/planner/calc.json` (~900 KB). Ele é baixado só quando a pessoa clica em calcular.
- `calc/web.py` converte o estado do planner para o formato do motor. Isso inclui Wings of Hel, potencial Perfeito e a
  evolução para EX (`player.gd::evolve`): no planner a pessoa digita o total de níveis da skill base.
- Patch novo: depois de atualizar o motor e rodar os testes, é só rodar `py -3.14 site/build.py`. O planner já sai na versão nova.

## Fluxo de patch novo

1. Descompilar (`decomp_ind.py`) e despejar dados (`dumpdata.py`). Registrar os caminhos em `sources.json`
   (ou passar `--scripts/--data` para o extract).
2. `extract.py <nova>` e depois `diff.py <antiga> <nova>`. Ler só o `PATCH_DIFF.md`.
3. Para cada item:
   - constante: nada a fazer;
   - função do motor alterada: atualizar o módulo indicado;
   - literal MISSING: a fórmula mudou de forma, então reler aquele trecho.
4. Rodar os testes. Para mudança legítima, atualizar o número esperado (antigo → novo) no teste.

## Estado (2026-11-23)

| build | motor | validado |
|---|---|---|
| quadrille | **nativo** | 0.2.7: 146.6/147.5/148.3 · 0.2.8: 140.6/141.4/142.0 (Nv 550/565/580); números internos idênticos aos de heal_model/heal_model_028 |
| hp_quadrille | **nativo** (Lex Aeterna do jogador) | 0.2.8: 127.0 no Nv 555 (só motor, não validado no jogo); sem Lex 118.3 |
| hp_intermediate | **nativo** (mecânica do hp_quadrille) | build de Hell 15 (não Emperium); Nv 367, sobrevivência 0.6 golpes (Champion intermediário: 2.6). Rascunho, não validado no jogo |
| champion_combo | legado (combo_model, 0.2.7) | 110.2 no Nv 425 |
| kagerou_bleed | legado (bleed_model, 0.2.7) | 118.3 (recorde real 117) |
| kagerou_bleed_122 | legado (bleed_model.record122, 0.2.7) | 122.7 (recorde real 122, rank 1 Ninja; records/kagerou_122) |

A pendência é portar combo, bleed, Asura e Ninja para o motor. Os otimizadores (`*_opt.py`) ainda chamam os modelos antigos.
O `bleed_model.py` e o `champ_model.py` leem `data.json` de um scratchpad antigo (caminho `SCR`): se ele sumir, eles quebram.
