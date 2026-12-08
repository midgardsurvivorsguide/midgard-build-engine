"""Pull the icons the Quadrille Champion guide needs from the game .pck into heal_icons.json (data URIs, same format as the others).
Usage: py -3.14 make_heal_icons.py item:stunner card:mastering skill:heal pact:overload dish:lutie_pancake pet:fallen_bishop ..."""
import sys, json, os, base64
sys.path.insert(0, r"<project>\esqueminhas")
import game_files as gf

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "heal_icons.json")
P = gf.Packs(r"<project>\MidgardSurvivors.pck")
G = json.load(open(os.path.join(HERE, "game_src", "data_028.json"), encoding="utf-8"))["game_data"]


def find(kind, key):
    """Return the pack resource path for an icon."""
    if kind == "card":
        cands = [f"assets/ro/ui/skin/cards/{key}_card.png", f"assets/ro/ui/skin/cards/{key}.png"]
    elif kind == "item":
        icon = (G["ITEMS"].get(key) or {}).get("icon", key)
        cands = [f"assets/ro/ui/skin/item_icons/{icon}.png", f"assets/ro/ui/skin/item_icons/{key}.png"]
    elif kind == "dish":
        icon = (G["RECIPES"].get(key) or {}).get("icon", key)
        cands = [f"assets/ro/ui/skin/item_icons/{icon}.png", f"assets/ro/ui/skin/item_icons/{key}.png", f"assets/ro/ui/skin/skill_icons/{icon}.png"]
    elif kind == "pact":
        cands = [f"assets/ro/ui/skin/skill_icons/pact_{key}.png"]
    elif kind == "pet":
        egg = (G["PETS"].get(key) or {}).get("tame", "")
        cands = [f"assets/ro/ui/skin/item_icons/{egg}.png", "assets/ro/ui/skin/item_icons/pet_egg.png"]
    else:
        cands = [f"assets/ro/ui/skin/skill_icons/{key}.png"]
    for c in cands:
        if c + ".import" in P.files:
            return c
    return None


def main(specs):
    out = json.load(open(OUT)) if os.path.exists(OUT) else {}
    for s in specs:
        kind, key = s.split(":", 1)
        res = find(kind, key)
        if not res:
            print("missing", s); continue
        b, ext = P.image(res)
        out[f"{kind}_{key}"] = f"data:image/{ext};base64," + base64.b64encode(b).decode()
    json.dump(out, open(OUT, "w"), indent=0)
    print(len(out), "icons in", OUT)


if __name__ == "__main__":
    main(sys.argv[1:])
