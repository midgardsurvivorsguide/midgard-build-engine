"""Compara duas versões extraídas e escreve calc/versions/<nova>/PATCH_DIFF.md.

    py -3.14 calc/diff.py 0.2.7 0.2.8

Seções: constantes (valor antigo -> novo), literais do código (anchors), funções do motor que mudaram (com diff),
outras funções de combate que mudaram, dados (skills/cartas/itens... campo a campo) e "Afeta quais builds".
"""
import difflib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass

MAX_FUNC_DIFF_LINES = 80        # por função do motor
MAX_OTHER_DIFF_LINES = 25       # por função que o motor não usa


def load(v, name):
    with open(os.path.join(HERE, "versions", v, name), encoding="utf-8") as f:
        return json.load(f)


def flat(x, pre=""):
    """dict/list aninhado -> {caminho: valor folha}."""
    out = {}
    if isinstance(x, dict):
        for k, v in x.items(): out.update(flat(v, "%s.%s" % (pre, k) if pre else str(k)))
    elif isinstance(x, list) and all(not isinstance(e, (dict, list)) for e in x):
        out[pre] = x
    elif isinstance(x, list):
        for i, v in enumerate(x): out.update(flat(v, "%s[%d]" % (pre, i)))
    else:
        out[pre] = x
    return out


def fmt(v):
    if isinstance(v, float): return ("%.6g" % v)
    return json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v


def diff_constants(a, b):
    ch, add, rem = [], [], []
    for k in sorted(set(a) | set(b)):
        if k not in b: rem.append(k)
        elif k not in a: add.append(k)
        elif a[k].get("value") != b[k].get("value"): ch.append(k)
    return ch, add, rem


def diff_functions(a, b):
    ch = [k for k in a if k in b and a[k]["sha"] != b[k]["sha"]]
    add = [k for k in b if k not in a]
    rem = [k for k in a if k not in b]
    return sorted(ch), sorted(add), sorted(rem)


def udiff(x, y, n):
    lines = list(difflib.unified_diff(x.splitlines(), y.splitlines(), lineterm="", n=1))[2:]
    more = len(lines) - n
    return lines[:n] + (["... (+%d linhas)" % more] if more > 0 else [])


def diff_data(a, b):
    """{tabela: [(id, [(campo, antigo, novo)]), ...]} + ids novos/removidos."""
    out = {}
    for t in sorted(set(a) | set(b)):
        if t == "_scalars": continue
        ta, tb = a.get(t), b.get(t)
        if not isinstance(ta, dict) or not isinstance(tb, dict):
            if ta != tb: out[t] = {"whole": (ta, tb)}
            continue
        rows, new, gone = [], sorted(set(tb) - set(ta)), sorted(set(ta) - set(tb))
        for i in sorted(set(ta) & set(tb)):
            if ta[i] == tb[i]: continue
            fa, fb = flat(ta[i]), flat(tb[i])
            fields = [(f, fa.get(f), fb.get(f)) for f in sorted(set(fa) | set(fb))
                      if fa.get(f) != fb.get(f) and not f.split(".")[-1] in ("desc", "name", "icon", "color")]
            if fields: rows.append((i, fields))
        if rows or new or gone: out[t] = {"rows": rows, "new": new, "gone": gone}
    return out


def build_usage(version):
    """Roda cada build registrada e registra o que ela toca: constantes lidas, funções espelhadas, ids de dados."""
    try:
        from calc.builds import REGISTRY
        from calc.engine.game import Game
    except Exception as e:
        return {}, "não foi possível importar as builds: %s" % e
    use = {}
    for name, mod in REGISTRY.items():
        if getattr(mod, "LEGACY", False):
            use[name] = {"legacy": True}; continue
        try:
            g = Game(version, track=True)
            mod.evaluate(g, quick=True)
            use[name] = {"constants": set(g.K.seen), "functions": set(g.sources), "ids": mod.data_ids(g)}
        except Exception as e:
            use[name] = {"error": str(e)}
    return use, None


def main():
    old, new = sys.argv[1], sys.argv[2]
    ka, kb = load(old, "constants.json"), load(new, "constants.json")
    fa, fb = load(old, "functions.json"), load(new, "functions.json")
    da, db = load(old, "data_digest.json"), load(new, "data_digest.json")
    cch, cadd, crem = diff_constants(ka, kb)
    fch, fadd, frem = diff_functions(fa, fb)
    dd = diff_data(da, db)
    from calc.engine import ENGINE_SOURCES
    eng_funcs = {f for fs in ENGINE_SOURCES.values() for f in fs}
    usage, uerr = build_usage(new)

    L = ["# Patch %s → %s: o que mudou para a calculadora" % (old, new), "",
         "Gerado por `calc/diff.py`. Leia só isto (e os trechos de código citados) para atualizar o motor.", ""]
    # ---- resumo
    eng_changed = [f for f in fch if f in eng_funcs]
    miss = [k for k, v in kb.items() if v.get("missing")]
    L += ["## Resumo", "",
          "- Constantes alteradas: **%d** (novas %d, removidas %d)" % (len(cch), len(cadd), len(crem)),
          "- Funções que o motor espelha e mudaram: **%d** ← exigem revisão manual" % len(eng_changed),
          "- Outras funções de combate alteradas: %d (novas %d, removidas %d)" % (len(fch) - len(eng_changed), len(fadd), len(frem)),
          "- Tabelas de dados com mudanças: %d" % len(dd)]
    if miss: L.append("- **Literais do código não encontrados (anchors.json):** %s ← a fórmula mudou de forma" % ", ".join(miss))
    L.append("")
    # ---- constantes
    used = set().union(set(), *[u.get("constants", set()) for u in usage.values()])
    L += ["## Constantes", "", "O motor lê estes valores do JSON da versão: mudança de valor **não** exige editar código.",
          "★ = lida por alguma build registrada (vem primeiro).", ""]
    short = lambda v: (lambda s: s if len(s) <= 120 else s[:117] + "...")(fmt(v))
    if cch:
        L += ["| constante | %s | %s | onde |" % (old, new), "|---|---|---|---|"]
        for k in sorted(cch, key=lambda k: (k not in used, k)):
            L.append("| %s`%s` | %s | %s | %s |" % ("★ " if k in used else "", k, short(ka[k]["value"]), short(kb[k]["value"]), kb[k]["at"]))
        L.append("")
    if cadd:
        L += ["Novas: " + ", ".join("%s`%s`=%s" % ("★ " if k in used else "", k, short(kb[k]["value"]))
                                    for k in sorted(cadd, key=lambda k: (k not in used, k))), ""]
    if crem: L += ["Removidas: " + ", ".join("`%s`" % k for k in crem), ""]
    # ---- funções do motor
    L += ["## Funções que o motor espelha (revisar)", ""]
    if not eng_changed: L += ["Nenhuma. O motor continua fiel ao código.", ""]
    for f in eng_changed:
        mods = [m for m, fs in ENGINE_SOURCES.items() if f in fs]
        L += ["### `%s` (linha %d) → módulo(s) %s" % (f, fb[f]["line"], ", ".join("`engine/%s.py`" % m for m in mods)), "", "```diff"]
        L += udiff(fa[f]["body"], fb[f]["body"], MAX_FUNC_DIFF_LINES) + ["```", ""]
    # ---- outras funções
    others = [f for f in fch if f not in eng_funcs]
    L += ["## Outras funções de combate alteradas", "",
          "O motor ainda não usa estas. Só importam se uma build depender da mecânica.", ""]
    for f in others:
        L += ["<details><summary><code>%s</code> (linha %d)</summary>" % (f, fb[f]["line"]), "", "```diff"]
        L += udiff(fa[f]["body"], fb[f]["body"], MAX_OTHER_DIFF_LINES) + ["```", "</details>", ""]
    if fadd: L += ["Funções novas: " + ", ".join("`%s`" % f for f in fadd), ""]
    if frem: L += ["Funções removidas: " + ", ".join("`%s`" % f for f in frem), ""]
    # ---- dados
    L += ["## Dados", ""]
    for t, d in dd.items():
        if "whole" in d:
            L += ["### %s" % t, "", "`%s` → `%s`" % (fmt(d["whole"][0])[:300], fmt(d["whole"][1])[:300]), ""]; continue
        L += ["### %s (%d alterados, %d novos, %d removidos)" % (t, len(d["rows"]), len(d["new"]), len(d["gone"])), ""]
        for i, fields in d["rows"]:
            L.append("- **%s**: " % i + "; ".join("%s %s → %s" % (f, fmt(x), fmt(y)) for f, x, y in fields[:12])
                     + (" (+%d campos)" % (len(fields) - 12) if len(fields) > 12 else ""))
        if d["new"]: L.append("- novos: " + ", ".join(d["new"][:60]) + (" ..." if len(d["new"]) > 60 else ""))
        if d["gone"]: L.append("- removidos: " + ", ".join(d["gone"]))
        L.append("")
    # ---- builds afetadas
    L += ["## Afeta quais builds", ""]
    if uerr: L += [uerr, ""]
    changed_ids = {(t, i) for t, d in dd.items() if "rows" in d for i, _ in d["rows"]}
    for name, u in usage.items():
        if u.get("legacy"):
            L.append("- **%s**: LEGADO (modelo antigo, não lê as constantes): reveja à mão ou porte para o motor." % name); continue
        if "error" in u: L.append("- **%s**: erro ao rodar (%s)" % (name, u["error"])); continue
        hits_c = sorted(set(cch + crem + cadd) & u["constants"])
        hits_f = sorted(set(eng_changed) & u["functions"])
        hits_d = sorted("%s/%s" % ti for ti in changed_ids & u["ids"])
        if not (hits_c or hits_f or hits_d): L.append("- **%s**: nada do que mudou é usado." % name); continue
        L.append("- **%s**:" % name)
        if hits_c: L.append("  - constantes: " + ", ".join("`%s`" % c for c in hits_c))
        if hits_f: L.append("  - fórmulas a revisar: " + ", ".join("`%s`" % f for f in hits_f))
        if hits_d: L.append("  - dados: " + ", ".join(hits_d[:40]))
    L.append("")
    path = os.path.join(HERE, "versions", new, "PATCH_DIFF.md")
    open(path, "w", encoding="utf-8").write("\n".join(L))
    print("%s → %s: %d constantes, %d funções do motor, %d outras funções, %d tabelas -> %s"
          % (old, new, len(cch), len(eng_changed), len(others), len(dd), path))


if __name__ == "__main__":
    main()
