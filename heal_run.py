"""Driver: start from the rank-1 sheet with the user's account, optimize at a given level, save heal_<L>.json."""
import sys, json, copy, time
sys.path.insert(0, r"<project>\builds\model")
import heal_model as hm, heal_rank1 as r1, heal_opt as ho

ACT = ["heal", "blessing", "steel_body", "signum_crucis_x", "meltdown", "increase_agi"]
PAS = ["divine_judgment", "call_spirits"]


def start(L):
    acct, sb = r1.user_account()
    b = r1.rank1(L=L, acct=acct)
    b["base"] = dict(sb["base_stats"])
    return b


if __name__ == "__main__":
    L = int(sys.argv[1]); mode = sys.argv[2] if len(sys.argv) > 2 else "full"
    t0 = time.time()
    b = start(L)
    ho.realloc(b, L, ACT + PAS)
    print("rank-1 gear, re-split levels at %d: %.2f  (%.0fs)" % (L, ho.sim(b), time.time() - t0), b["skills"], b["stats"]); sys.stdout.flush()
    json.dump(ho.summary(b), open(ho.hm.ROOT + r"\heal_r1gear_%d.json" % L, "w"), indent=1)
    if mode == "levels": sys.exit()

    SETS = [
        (ACT, PAS),
        (ACT, PAS + ["iron_hand"]),
        (["heal", "blessing", "steel_body", "signum_crucis_x", "meltdown", "critical_explosion"], PAS + ["iron_hand"]),
        (["heal", "blessing", "steel_body", "signum_crucis_x", "meltdown", "increase_agi"], ["divine_judgment", "iron_hand"]),
    ]
    best_all = None
    for rnd in range(3):
        ho.opt_gear(b, rounds=1)
        ho.opt_discrete(b)
        res = []
        for act, pas in SETS:
            c = copy.deepcopy(b); ho.realloc(c, L, act + pas, chunk=12); res.append((ho.sim(c), act, pas, c))
            print("   set %s + %s: %.2f" % (act[-1], pas, res[-1][0])); sys.stdout.flush()
        s, act, pas, c = max(res, key=lambda x: x[0])
        b = c; ho.realloc(b, L, act + pas, chunk=6)
        sc = ho.sim(b)
        print("round %d: %.2f (%.0fs)" % (rnd, sc, time.time() - t0)); sys.stdout.flush()
        out = ho.summary(b); out["build"] = b
        json.dump(out, open(ho.hm.ROOT + r"\heal_%d.json" % L, "w"), indent=1, default=str)
        if best_all is not None and sc <= best_all + 0.05: break
        best_all = sc
    print(json.dumps(ho.summary(b), indent=1, default=str))
