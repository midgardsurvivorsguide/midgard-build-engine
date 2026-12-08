"""Local search on the full festival simulation (not the proxy): one change at a time (card, trait, potential line, item, album card,
pact, dish, pet, soul), keep it if the 60 s score goes up; re-split levels between passes."""
import sys, json, copy, time, itertools
sys.path.insert(0, r"<project>\builds\model")
import heal_model as hm, heal_opt as ho

L = int(sys.argv[1]); src = sys.argv[2]; tag = sys.argv[3] if len(sys.argv) > 3 else "polish"
b = json.load(open(src))["build"]; b["L"] = L
f = lambda x: ho.sim(x)
t0 = time.time()


def try_set(apply_fns, label):
    global b
    best, bv = None, f(b)
    for fn, name in apply_fns:
        c = copy.deepcopy(b)
        try:
            fn(c)
        except Exception:
            continue
        v = f(c)
        if v > bv + 1e-6: best, bv = (c, name), v
    if best:
        b = best[0]; print("  %-10s -> %s  %.3f" % (label, best[1], bv)); sys.stdout.flush()
        return True
    return False


def card_moves(slot, i):
    it = b["gear"][slot]
    pool = ho.POOL["wings"] if slot == "wings" else ho.POOL.get(ho.CARD_TYPE.get(slot), [])
    if hm.I[it["id"]].get("face") and slot == "mid": pool = ho.POOL["head"]
    def mk(c):
        def fn(x): x["gear"][slot]["cards"][i] = c
        return fn
    return [(mk(c), c) for c in pool if c != it["cards"][i]]


def item_moves(slot):
    out = []
    for iid in ho.cands(slot):
        if iid == b["gear"][slot]["id"]: continue
        def fn(x, iid=iid):
            x["gear"][slot] = ho.new_item(slot, iid); ho.fill(x, slot)
            if not ho.legal(x): raise ValueError
        out.append((fn, iid))
    return out


for p in range(4):
    changed = False
    for slot in ho.SLOTS + ["wings"]:
        it = b["gear"].get(slot)
        if not it: continue
        for i in range(len(it["cards"])):
            changed |= try_set(card_moves(slot, i), f"{slot}[{i}]")
        if slot not in ("low", "wings") and not hm.I[it["id"]].get("legendary"):
            changed |= try_set([((lambda x, t=t: x["gear"][slot].__setitem__("trait", t)), t) for t in ho.TRAITS], f"{slot} trait")
        # every slot, wings included (Wings of Hel carry Legendary Star Potential too)
        if not (it.get("pot") or {}).get("lines"):
            it["pot"] = {"tier": 3, "lines": [dict(k="stats", t=3, p=True) for _ in range(3)]}
        for j in range(3):
            def mk(k, j=j):
                def fn(x):
                    x["gear"][slot]["pot"]["lines"][j] = dict(k=k, t=3, p=True)
                return fn
            changed |= try_set([(mk(k), k) for k in ho.LINES], f"{slot} pot{j}")
    for i in range(4):
        def mk(c, i=i):
            def fn(x):
                if c in x["album"]: raise ValueError
                x["album"][i] = c
            return fn
        changed |= try_set([(mk(c), c) for c in ho.ALBUM_POOL], f"album[{i}]")
    changed |= try_set([((lambda x, q=q: x.__setitem__("pet", q)), q) for q in ho.PETS], "pet")
    changed |= try_set([((lambda x, d=d: x.__setitem__("dishes", list(d))), str(d)) for d in itertools.combinations(ho.DISHES, 3)], "dishes")
    changed |= try_set([((lambda x, q=q: x.__setitem__("pacts", list(q))), str(q)) for q in itertools.combinations(ho.PACTS, 3)], "pacts")
    changed |= try_set([((lambda x, s=s: x["gear"].__setitem__("soul", ho.new_item("soul", s) if s else None)), str(s)) for s in ho.SOULS], "soul")
    for slot in ho.SLOTS:
        changed |= try_set(item_moves(slot), f"{slot} item")
    ho.refine_levels(b, log=print)
    print("pass %d: %.3f (%.0fs)" % (p, f(b), time.time() - t0)); sys.stdout.flush()
    out = ho.summary(b); out["build"] = b
    json.dump(out, open(hm.ROOT + r"\heal_%d_%s.json" % (L, tag), "w"), indent=1, default=str)
    if not changed: break
print(json.dumps(ho.summary(b), indent=1, default=str))
