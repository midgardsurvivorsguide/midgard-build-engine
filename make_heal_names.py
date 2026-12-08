"""English / Portuguese / zh-TW display names for the ids used by the Champion guide, from the game's own .po files
(the game's source strings are Spanish). Writes heal_names.json: {"item:morning_star": {"en":..., "pt":..., "es":..., "zh":...}}."""
import sys, json, os
sys.path.insert(0, r"<project>\esqueminhas")
import game_files as gf

HERE = os.path.dirname(os.path.abspath(__file__))
P = gf.Packs(r"<project>\MidgardSurvivors.pck")
G = json.load(open(os.path.join(HERE, "game_src", "data.json"), encoding="utf-8"))["game_data"]


def unq(s):
    return json.loads('"' + s + '"')


def po(lang):
    out, mid = {}, None
    for line in P.get(f"locale/{lang}.po").decode("utf-8", "replace").splitlines():
        if line.startswith("msgid "):
            mid = unq(line[7:-1])
        elif line.startswith("msgstr ") and mid is not None:
            out[mid] = unq(line[8:-1]); mid = None
    return out


D = {"en": po("en"), "pt": po("pt"), "zh": po("zh_TW")}
SRC = {"item": G["ITEMS"], "card": G["CARDS"], "skill": G["SKILLS"], "pact": G["PACTS"], "dish": G["RECIPES"], "pet": G["PETS"]}


def name(kind, key):
    es = SRC[kind][key]["name"]
    return {"en": D["en"].get(es, es), "pt": D["pt"].get(es, es), "es": es, "zh": D["zh"].get(es, es)}


if __name__ == "__main__":
    out = {}
    for s in sys.argv[1:]:
        k, v = s.split(":", 1)
        out[s] = name(k, v)
    json.dump(out, open(os.path.join(HERE, "heal_names.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(out), "names")
