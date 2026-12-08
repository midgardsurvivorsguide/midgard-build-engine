"""Extrai de uma versão do jogo tudo o que a calculadora usa, para comparar entre patches.

    py -3.14 calc/extract.py 0.2.8            (caminhos em calc/sources.json)
    py -3.14 calc/extract.py 0.2.9 --scripts game_src/scripts_029/scripts --data game_src/data_029.json

Gera calc/versions/<versão>/:
  constants.json    toda `const NOME: = número` dos .gd (core/ e autoload/), com arquivo:linha,
                    + literais do código listados em anchors.json (ou MISSING se a regex não casar mais)
  functions.json    corpo de TODAS as funções dos scripts de combate (para o diff achar o que mudou)
  data_digest.json  tabelas do game_data que afetam dano: skills, cartas, itens, sets, pactos, pets, pratos, classes...
"""
import argparse, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.dirname(HERE)

# scripts cujo código entra no diff de funções (combate / build)
COMBAT_FILES = ["autoload/game_data.gd", "core/player.gd", "core/main.gd", "core/skills.gd", "core/enemy.gd", "core/dots.gd",
                "core/festival_run.gd", "core/equipment.gd", "core/potential.gd", "core/uniques.gd", "core/legends.gd",
                "core/job_engines.gd", "core/stagger.gd", "core/souls.gd", "core/oaths.gd", "core/homunculus.gd",
                "core/lord_knight.gd", "core/paladin.gd", "core/pushcart.gd", "core/hel_tower.gd", "core/altars.gd", "core/karma.gd"]
# tabelas do game_data que importam para builds
DATA_TABLES = ["SKILLS", "CARDS", "ITEMS", "SETS", "PACTS", "PETS", "RECIPES", "CLASSES", "POTENTIAL_LINES", "PURPLE_TRAITS",
               "UPGRADES", "ALTARS", "WEAPON_KIND_ATTACK", "WEAPON_KINDS", "WEAPON_GRADES", "GEAR_GRADES", "ITEM_TIERS",
               "REFINE_RATES", "SKILL_SCALE", "PROC_SKILL_DMG", "UPGRADE_EFFECTS", "HARMONY_SHARE", "HARMONY_SLOTS",
               "OVERLEVEL_FIELDS", "OVERLEVEL_NEVER", "BUFF_POWER_DMG_KEYS", "SOLITUDE_FREE_TYPES", "HEL_WINGS_KEEP",
               "AMMO", "AMMO_DOT", "JOB_ASPD_BONUS", "_SCALE_MAGIC", "_SCALE_PHYS", "CARD_SKILL_CAST"]

CONST_RE = re.compile(r"^\s*const ([A-Z_][A-Z0-9_]*)\s*:?\s*=\s*(-?[0-9][0-9.e+-]*)\s*$")
FUNC_RE = re.compile(r"^(?:static )?func ([A-Za-z_][A-Za-z0-9_]*)\s*\(")


def load_sources():
    return json.load(open(os.path.join(HERE, "sources.json"), encoding="utf-8"))


def num(s):
    v = float(s)
    return int(v) if re.fullmatch(r"-?\d+", s) else v


def gd_files(root):
    for d in ("autoload", "core"):
        p = os.path.join(root, d)
        if not os.path.isdir(p): continue
        for f in sorted(os.listdir(p)):
            if f.endswith(".gd"): yield d + "/" + f, os.path.join(p, f)


def read(path):
    return open(path, encoding="utf-8", errors="replace").read().splitlines()


EXPR_RE = re.compile(r"^\s*const ([A-Z_][A-Z0-9_]*)\s*:?\s*=\s*([-0-9.+*/() ]+)$")
DICT_RE = re.compile(r"^\s*const ([A-Z_][A-Z0-9_]*)\s*:?\s*=\s*\{(.*)\}\s*$")
LIST_RE = re.compile(r'^\s*const ([A-Z_][A-Z0-9_]*)\s*:?\s*=\s*\[((?:\s*"[^"]*"\s*,?)*)\s*\]\s*$')
ENTRY_RE =re.compile(r'"([A-Za-z0-9_]+)"\s*:\s*([-0-9.+*/() ]+?)\s*(?:,|$)')


def _arith(s):
    s = s.strip()
    if not re.fullmatch(r"[-0-9.+*/() ]+", s) or not re.search(r"\d", s): return None
    try: return eval(s, {"__builtins__": {}}, {})
    except Exception: return None


def constants(root):
    out = {}
    for rel, path in gd_files(root):
        lines = read(path)
        for i, line in enumerate(lines, 1):
            if line.lstrip().startswith("const ") and (line.count("[") > line.count("]") or line.count("{") > line.count("}")):
                j = i                             # constante em várias linhas: junta até fechar
                while j < len(lines) and j - i < 400 and (line.count("[") > line.count("]") or line.count("{") > line.count("}")):
                    line += " " + lines[j].strip(); j += 1
            m = CONST_RE.match(line)
            val = num(m.group(2)) if m else None
            if not m:
                m = EXPR_RE.match(line)          # const X: = 1.0 / 3.0
                val = _arith(m.group(2)) if m else None
            if not m:
                m = LIST_RE.match(line)          # const X: =["a", "b"]  (listas de strings numa linha)
                val = re.findall(r'"([^"]*)"', m.group(2)) if m else None
            if not m:
                m = DICT_RE.match(line)          # const X: = { "crit_dmg": 1.0 / 3.0 }  (só dicts de números numa linha)
                if m:
                    ents = {k: _arith(v) for k, v in ENTRY_RE.findall(m.group(2))}
                    val = ents if ents and all(v is not None for v in ents.values()) else None
            if not m or val is None: continue
            name = m.group(1) if rel == "autoload/game_data.gd" else rel.split("/")[-1][:-3] + "." + m.group(1)
            out[name] = {"value": val, "at": "%s:%d" % (rel, i)}
    return out


def anchors(root):
    out = {}
    spec = json.load(open(os.path.join(HERE, "anchors.json"), encoding="utf-8"))
    for name, a in spec.items():
        if name.startswith("_"): continue
        path = os.path.join(root, a["file"])
        rx = re.compile(a["re"]); hit = None
        if os.path.exists(path):
            for i, line in enumerate(read(path), 1):
                m = rx.search(line)
                if m: hit = {"value": num(m.group(1)), "at": "%s:%d" % (a["file"], i), "anchor": True}; break
        out[name] = hit or {"value": None, "at": a["file"], "anchor": True, "missing": True}
    return out


def functions(root):
    """Corpo de cada função (decompilação indentada: a função termina na próxima linha sem recuo)."""
    out = {}
    for rel in COMBAT_FILES:
        path = os.path.join(root, rel)
        if not os.path.exists(path): continue
        lines = read(path); cur = None
        for i, line in enumerate(lines, 1):
            m = FUNC_RE.match(line)
            if m or (line and not line[0].isspace() and cur):
                if cur: out[cur["key"]] = cur
                cur = None
            if m:
                key = "%s::%s" % (rel, m.group(1))
                if key in out: key += "@%d" % i
                cur = {"key": key, "line": i, "body": [line]}
            elif cur is not None:
                cur["body"].append(line)
        if cur: out[cur["key"]] = cur
    res = {}
    for k, f in out.items():
        body = "\n".join(f["body"]).rstrip()
        res[k] = {"line": f["line"], "sha": hashlib.sha1(body.encode()).hexdigest()[:12], "body": body}
    return res


def data_digest(data_path):
    g = json.load(open(data_path, encoding="utf-8"))["game_data"]
    out = {t: g[t] for t in DATA_TABLES if t in g}
    out["_scalars"] = {k: v for k, v in g.items() if isinstance(v, (int, float)) and not isinstance(v, bool)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("version"); ap.add_argument("--scripts"); ap.add_argument("--data")
    a = ap.parse_args()
    src = load_sources().get(a.version, {})
    scripts = os.path.join(MODEL, a.scripts or src.get("scripts", ""))
    data = os.path.join(MODEL, a.data or src.get("data", ""))
    if not os.path.isdir(scripts) or not os.path.isfile(data):
        sys.exit("faltam fontes para %s: scripts=%s data=%s (rode decomp_ind.py / dumpdata.py e/ou registre em calc/sources.json)"
                 % (a.version, scripts, data))
    if a.version not in load_sources() or a.scripts or a.data:
        s = load_sources(); s[a.version] = {"scripts": os.path.relpath(scripts, MODEL).replace("\\", "/"),
                                            "data": os.path.relpath(data, MODEL).replace("\\", "/")}
        json.dump(s, open(os.path.join(HERE, "sources.json"), "w", encoding="utf-8"), indent=1)
    out = os.path.join(HERE, "versions", a.version); os.makedirs(out, exist_ok=True)
    k = constants(scripts); an = anchors(scripts)
    # o dump de dados também tem os escalares do game_data (vale quando a decompilação perde algum)
    for name, v in data_digest(data)["_scalars"].items():
        k.setdefault(name, {"value": v, "at": "data:game_data"})
    k.update(an)
    json.dump(k, open(os.path.join(out, "constants.json"), "w", encoding="utf-8"), indent=1, sort_keys=True)
    f = functions(scripts)
    json.dump(f, open(os.path.join(out, "functions.json"), "w", encoding="utf-8"), indent=0, sort_keys=True)
    d = data_digest(data)
    json.dump(d, open(os.path.join(out, "data_digest.json"), "w", encoding="utf-8"), ensure_ascii=False, sort_keys=True)
    miss = [n for n, v in an.items() if v.get("missing")]
    print("%s: %d constantes, %d funções, %d tabelas de dados -> %s" % (a.version, len(k), len(f), len(d) - 1, out))
    if miss: print("ATENÇÃO: literais não encontrados (fórmula mudou?):", ", ".join(miss))


if __name__ == "__main__":
    main()
