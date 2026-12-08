"""card id -> stages where its monster spawns (+ quest rewards)."""
import re, json
SCR = r"<home>\AppData\Local\Temp\claude\1224b3864cac2da5\e2b42803-8d04-432d-8def-8f279efc09bb\scratchpad"
src = open(SCR + r"\src\scripts\autoload\game_data.gd", encoding="utf-8").read()
G = json.load(open(SCR + r"\data.json", encoding="utf-8"))["game_data"]
def _body(start):
    i = src.index("[", start); d = 0
    for j in range(i, len(src)):
        if src[j] == "[": d += 1
        elif src[j] == "]":
            d -= 1
            if d == 0: return src[i:j + 1]
TABLES = {m.group(1).rsplit("_", 1)[0].lower(): _body(m.end()) for m in re.finditer(r"const ([A-Z_]+_(?:SPAWNS|EVENTS))\s*:", src)}
STAGE_OF_TABLE = {t: t for t in TABLES}
CARD_SRC = {}
for mid, m in G["MONSTERS"].items():
    c = m.get("card")
    if not c: continue
    st = sorted({t for t, b in TABLES.items() if re.search(r'"%s"' % mid, b)} & set(G["STAGES"]))
    CARD_SRC.setdefault(c, {"monsters": [], "stages": set(), "quest": []})
    CARD_SRC[c]["monsters"].append(mid); CARD_SRC[c]["stages"].update(st)
for q, v in G["QUESTS"].items():
    c = (v.get("reward") or {}).get("card")
    if c: CARD_SRC.setdefault(c, {"monsters": [], "stages": set(), "quest": []})["quest"].append(q)
def available(stages):
    stages = set(stages)
    return {c for c, s in CARD_SRC.items() if s["stages"] & stages or set(s["quest"]) & stages}
