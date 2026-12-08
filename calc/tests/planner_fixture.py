"""Converte uma build do motor para o formato do planner (o inverso de calc.web.planner_to_build), para testar a ponte."""
import collections


def build_to_planner(b, cls="champion"):
    gear = {}
    for slot, it in b["gear"].items():
        if not it: continue
        g = {"id": "hel_wings" if it.get("hel") else it["id"], "cards": list(it.get("cards", [])), "slots": it.get("slots", 0),
             "refine": it.get("refine", 0), "grade": it.get("grade", 0), "trait": it.get("trait"), "extra": it.get("extra_slots", 0),
             "pot": [{"k": l["k"], "t": 4 if l.get("p") else l.get("t", 3)} for l in (it.get("pot") or {}).get("lines", [])]}
        gear[slot] = g
    a = b["acct"]
    return {"cls": cls, "reborn": len(b["job"]) >= 3, "towerTop": int(round(a.get("tower_power", 0) / .1)) * 20 - 10 if a.get("tower_power") else 0,
            "gear": gear, "album": b["album"], "pet": b["pet"], "dishes": b["dishes"], "chef": 3, "pacts": b["pacts"],
            "lv": b["L"], "base": b["base"], "run": {k: b["stats"][k] - b["base"].get(k, 0) for k in b["stats"]}, "skl": {(k[:-2] if k.endswith("_x") else k): (v + 4 if k.endswith("_x") else v) for k, v in b["skills"].items()},
            "plag": [b["plag"]] if b.get("plag") else [],
            "acct": {"marks": a["marks"], "boons": a["boons"], "gods": dict(collections.Counter(a["gods"])), "upFull": False,
                     "ups": a["upgrades"], "stew": b.get("stew_hp", 0)}}
