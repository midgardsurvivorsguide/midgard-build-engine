"""0.2.8: gear search with the held^0.75-aware proxy, starting from a saved build. Run via run028.py."""
import sys, json, copy, time
sys.path.insert(0, r"<project>\builds\model")
import heal_model as hm, heal_opt as ho, heal_run as hr
L = int(sys.argv[1]); src = sys.argv[2]; tag = sys.argv[3]
b = json.load(open(src))["build"]; b["L"] = L
t0 = time.time(); best = ho.sim(b); print("start %.2f" % best); sys.stdout.flush()
for rnd in range(3):
    ho.opt_gear(b, rounds=2); ho.opt_discrete(b)
    res = []
    for act, pas in [(hr.ACT, hr.PAS), (hr.ACT, hr.PAS + ["iron_hand"]), (["heal", "blessing", "steel_body", "signum_crucis_x", "meltdown", "increase_agi"], ["divine_judgment", "iron_hand"])]:
        c = copy.deepcopy(b); ho.realloc(c, L, act + pas, chunk=12); res.append((ho.sim(c), c))
    s, b = max(res, key=lambda x: x[0]); ho.realloc(b, L, list(b["skills"].keys()), chunk=6); s = ho.sim(b)
    print("round %d: %.2f (%.0fs)" % (rnd, s, time.time() - t0)); sys.stdout.flush()
    out = ho.summary(b); out["build"] = b
    json.dump(out, open(hm.ROOT + r"\heal_%d_%s.json" % (L, tag), "w"), indent=1, default=str)
    if s <= best + 0.05: break
    best = s
