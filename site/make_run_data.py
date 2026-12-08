"""Game export (relay.midgardsurvivors.com/b/CODE) + the Build Lab's imported state -> site/run_data/CODE.json, read by content_runs.py.

    py -3.14 -X utf8 make_run_data.py <folder with exp_CODE.json and states*.json>
"""
import glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1]
states = {}
for f in sorted(glob.glob(os.path.join(src, "states*.json"))): states.update(json.load(open(f, encoding="utf-8")))
out = os.path.join(HERE, "run_data"); os.makedirs(out, exist_ok=True)
for code, st in states.items():
    p = os.path.join(src, "exp_%s.json" % code)
    if not os.path.exists(p): continue
    d = json.load(open(p, encoding="utf-8"))
    st = {k: v for k, v in st.items() if k not in ("gameCode", "gameSig")}
    h = d["hero"]
    json.dump({"code": code, "ver": d["ver"], "run": d["run"], "hero": {k: h[k] for k in ("class", "class_name", "job", "level", "title", "reborn")},
               "auto": d["auto"], "start": {g["slot"]: int((__import__("re").match(r"\+(\d+) ", g["item"]["title"]) or [0, 0])[1]) for g in d["start"]},
               "stats": [[s["id"], s["value"]] for s in d["stats"]],
               "skills": [[s["id"], s["lv"]] for s in d["skills"]],
               "dmg": [[r["label"], r["icon"], r["dmg"], r["boss"]] for r in d["dmg"]["rows"]], "state": st},
              open(os.path.join(out, code + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(code, h["title"], d["ver"])
