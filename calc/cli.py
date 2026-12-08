"""Calculadora de dano do Midgard Survivors.

    py -3.14 calc/cli.py                       lista as builds
    py -3.14 calc/cli.py quadrille             Emperiums no nível padrão, versão mais nova
    py -3.14 calc/cli.py quadrille --level 580 --version 0.2.7
    py -3.14 calc/cli.py quadrille --compare 0.2.7     mesma build em duas versões
"""
import argparse, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass
from calc.engine.game import Game, latest_version
from calc.builds import REGISTRY


def breakdown(st):
    """Quanto cada fator multiplica o dano (em Emperiums: log1.4 do fator)."""
    rows = [("dmg_mult (dano%, marcas, Hel pact, classe)", st["dmg_mult"]), ("crítico (crit × crit_dmg, ultra, letal)", st["critf"]),
            ("vs boss / Doom / vs MVP", st["vs"]), ("Signum Crucis (fragilidade)", 1 + st["signum"]), ("Meltdown", 1 + st["melt"]),
            ("unidade do Heal (amount × nível × heal_power × DEX × 3)", st["heal_unit"]), ("kind_mult do Heal proc", st["kind_heal"]),
            ("ataque básico (atk × basic_mult)", st["basic_atk"] * st["basic_mult"])]
    out = []
    for name, v in rows:
        out.append("  %-58s ×%-12.4g %+6.1f Emp" % (name, v, math.log(v, 1.4) if v > 0 else float("nan")))
    return out


def show(name, version, L):
    m = REGISTRY[name]; g = Game(version)
    L = L or m.DEFAULT_LEVEL
    r = m.evaluate(g, L)
    head = "%s | versão %s%s" % (m.TITLE, version, (" | Nv %d" % L) if L else "")
    print(head); print("-" * len(head))
    print("Emperiums: %.2f" % r["emperiums"] + ("   (LEGADO: modelo antigo, ignora a versão)" if r.get("legacy") else ""))
    if "st" in r:
        st = r["st"]
        print("ataques: delay %.3f s, golpes/ataque %.2f (poder %.2f), Heal esperado por golpe %.2f"
              % (st["delay"], st["flow"], st["power"], sum(p["chance"] for p in st["procs"] if p["skill"] == "heal") * st["proc_more"] * st["power"]))
        print("crit %.0f%%  crit_dmg %.2f  | atributos %s" % (st["crit"] * 100, st["crit_dmg"], {k: round(v) for k, v in st["eff"].items()}))
        print("multiplicadores:"); print("\n".join(breakdown(st)))
        if "parts" in r:
            tot = sum(r["parts"].values()) or 1
            print("dano por fonte: " + ", ".join("%s %.1f%%" % (k, 100 * v / tot) for k, v in r["parts"].items() if v))
        if "survival" in r:
            s = r["survival"]; print("sobrevivência (Hell 15 / Juramento 20): %.1f golpes para morrer, HP %.0f" % (s["hits_to_die"], s["max_hp"]))
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build", nargs="?"); ap.add_argument("--level", type=int); ap.add_argument("--version")
    ap.add_argument("--compare", help="outra versão para comparar")
    a = ap.parse_args()
    if not a.build:
        print("builds:"); [print("  %-16s %s" % (k, m.TITLE)) for k, m in REGISTRY.items()]
        print("versões extraídas: %s (mais nova: %s)" % (", ".join(sorted(os.listdir(os.path.join(os.path.dirname(__file__), "versions")))), latest_version()))
        return
    v = a.version or latest_version()
    r = show(a.build, v, a.level)
    if a.compare:
        print(); r2 = show(a.build, a.compare, a.level)
        print("\nDiferença %s → %s: %+.2f Emperiums" % (a.compare, v, r["emperiums"] - r2["emperiums"]))


if __name__ == "__main__":
    main()
