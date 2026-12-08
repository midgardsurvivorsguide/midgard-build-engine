"""Overnight chain (2026-12-02, user: use all cores until morning): every finished Stalker optimizer run is restarted
from its own result until it stops improving (< 0.05), the best reaches TARGET, or STOP_AT. Log: out_opt/night_chain.log,
best so far: out_opt/night_best.txt. Runs at normal priority, at most MAX_JOBS workers in total."""
import json, os, subprocess, time, datetime, re

HERE = os.path.dirname(os.path.abspath(__file__)); MODEL = os.path.dirname(HERE)
TARGET, MAX_JOBS, STOP_AT = 150.0, 11, datetime.time(23, 0)   # 2026-12-03 morning: 140 reached, user: keep going
# name -> (jobs, start score); the four runs already going
live = {"st630haz": 2, "st630chakra": 2, "st630bow": 3, "st630chbow": 4}
start_of = {}
procs = {}


def log(s):
    line = f"{time.strftime('%H:%M:%S')} {s}"
    print(line, flush=True)
    open(os.path.join(HERE, "night_chain.log"), "a", encoding="utf-8").write(line + "\n")


def done(name):
    p = os.path.join(HERE, name + ".out")
    return os.path.exists(p) and "saved" in open(p, encoding="utf-8", errors="ignore").read()


def crashed(name):
    p = os.path.join(HERE, name + ".err")
    return os.path.exists(p) and "Traceback" in open(p, encoding="utf-8", errors="ignore").read()


def result(name):
    d = json.load(open(os.path.join(HERE, name + ".json"), encoding="utf-8")); return d["emperiums"], d["state"]


def first_score(name):
    m = re.search(r"\s([\d.]+)\s+evals\s+1\s+start", open(os.path.join(HERE, name + ".out"), encoding="utf-8", errors="ignore").read())
    return float(m.group(1)) if m else 0.0


def launch(name, src_state, jobs, ban=""):
    sp = os.path.join(HERE, name + "_seed.json"); json.dump(src_state, open(sp, "w", encoding="utf-8"), ensure_ascii=False)
    args = ["py", "-3.14", "-X", "utf8", "calc/optimize.py", "stalker", "--start", sp, "--out", f"out_opt/{name}.json",
            "--lv", "630", "--rounds", "3", "--jobs", str(jobs)] + (["--ban", ban] if ban else [])
    procs[name] = subprocess.Popen(args, cwd=MODEL, stdout=open(os.path.join(HERE, name + ".out"), "w"),
                                   stderr=open(os.path.join(HERE, name + ".err"), "w"), creationflags=0x08000000 | 0x00004000)   # no window, BELOW_NORMAL: the 24 h livestream (OBS) keeps priority
    live[name] = jobs; log(f"start {name} ({jobs} jobs){' ban ' + ban if ban else ''}")


best = (133.181, "st630bs_r3")
while True:
    now = datetime.datetime.now().time()
    for name in list(live):
        if crashed(name):
            log(f"CRASH {name}"); live.pop(name); continue
        if not done(name): continue
        jobs = live.pop(name); sc, st = result(name); s0 = first_score(name)
        log(f"done {name}: {s0:.3f} -> {sc:.3f}")
        if sc > best[0]:
            best = (sc, name)
            open(os.path.join(HERE, "night_best.txt"), "w", encoding="utf-8").write(f"{sc:.3f} {name}\n")
        if sc >= TARGET or now >= STOP_AT: continue
        base = re.sub(r"_r\d+$", "", name); k = int(re.search(r"_r(\d+)$", name).group(1)) + 1 if re.search(r"_r(\d+)$", name) else 2
        if sc - s0 >= 0.05 and sum(live.values()) + jobs <= MAX_JOBS:
            launch(f"{base}_r{k}", st, jobs)
        else:
            log(f"{name} converged at {sc:.3f}")
            w = (st.get("gear", {}).get("weapon") or {}).get("id", "")
            if w and "_ban" not in name and best[1] == name and sum(live.values()) + jobs <= MAX_JOBS:        # the best lineage: try once more without its weapon
                launch(f"{base}_ban_r2", st, jobs, w)
    if not live:
        log(f"nothing left; best {best[0]:.3f} ({best[1]})"); break
    if best[0] >= TARGET:
        log(f"TARGET reached: {best[0]:.3f} ({best[1]})")
    time.sleep(60)
