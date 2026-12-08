"""Empacota o motor para o planner do site: site/planner/calc.json = {version, hash, files{caminho: texto}}.
O planner baixa isso, grava num sistema de arquivos do Pyodide e importa calc.web. Chamado pelo site/build.py.

    py -3.14 calc/export_web.py [versão]       (padrão: a mais nova extraída)
"""
import hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.dirname(HERE)
OUT = os.path.join(MODEL, "site", "planner", "calc.json")


def export(version=None):
    sys.path.insert(0, MODEL)
    from calc.engine.game import latest_version
    v = version or latest_version()
    src = json.load(open(os.path.join(HERE, "sources.json"), encoding="utf-8"))[v]
    files = {}
    for rel in ["calc/__init__.py", "calc/web.py", "calc/assumptions.json"] + \
               ["calc/engine/" + f for f in sorted(os.listdir(os.path.join(HERE, "engine"))) if f.endswith(".py")]:
        files[rel] = open(os.path.join(MODEL, rel), encoding="utf-8").read()
    files["calc/sources.json"] = json.dumps({v: src})
    consts = json.load(open(os.path.join(HERE, "versions", v, "constants.json"), encoding="utf-8"))
    files["calc/versions/%s/constants.json" % v] = json.dumps(consts, separators=(",", ":"))
    data = json.load(open(os.path.join(MODEL, src["data"]), encoding="utf-8"))
    files[src["data"]] = json.dumps({"game_data": data["game_data"]}, separators=(",", ":"), ensure_ascii=False)
    body = json.dumps(files, sort_keys=True, ensure_ascii=False)
    h = hashlib.md5(body.encode()).hexdigest()[:8]
    out = {"version": v, "hash": h, "files": files}
    with open(OUT, "w", encoding="utf-8") as f: json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print("calc.json: versão %s, %d arquivos, %.0f KB, hash %s" % (v, len(files), os.path.getsize(OUT) / 1024, h))
    return out


if __name__ == "__main__":
    export(sys.argv[1] if len(sys.argv) > 1 else None)
