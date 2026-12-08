"""Deeper search around the saved bleed build: joint pacts x pet, every legendary/unique forced into its slot."""
import json, copy, math, itertools, sys, time
from bleed_opt import *

S = json.load(open("bleed_530_glacial.json"))


def from_saved():
    b = friend()
    for s, (it, cards, tr, pot) in S["gear"].items():
        b["gear"][s] = dict(item=it, cards=list(cards), trait=tr, pot=list(pot), slots=0 if I[it].get("legendary") else 3)
    b.update(soul=S["soul"], album=S["album"], pet=S["pet"], dishes=S["dishes"], pacts=S["pacts"], lv=dict(S["lv"]), run=dict(S["run"]))
    return b


def joint(b):
    best = (val(b), b["pacts"], b["pet"])
    for p in itertools.combinations(PACTS, 3):
        b["pacts"] = list(p)
        for pet in PETS:
            b["pet"] = [pet]; v = val(b)
            if v > best[0]: best = (v, list(p), [pet])
    b["pacts"], b["pet"] = best[1], best[2]


def round_(b, frozen=(), L=530):
    for slot in ITEM_SLOT:
        if slot in frozen: fill(b, slot); continue
        best = None
        for iid in CANDS[slot]:
            keep = copy.deepcopy(b["gear"][slot])
            b["gear"][slot] = dict(item=iid, cards=[], pot=[], trait=None, slots=0 if I[iid].get("legendary") else 3)
            if not legend_ok(b): b["gear"][slot] = keep; continue
            fill(b, slot); v = val(b)
            if best is None or v > best[0]: best = (v, copy.deepcopy(b["gear"][slot]))
            b["gear"][slot] = keep
        if best: b["gear"][slot] = best[1]
    fill(b, "wings")
    b["soul"] = max(SOULS, key=lambda s: (b.__setitem__("soul", s), val(b))[1])
    b["album"] = []
    for _ in range(4):
        b["album"].append(max([c for c in ALBUM_POOL if c not in b["album"]], key=lambda c: (b["album"].append(c), val(b), b["album"].pop())[1]))
    b["dishes"] = list(max(itertools.combinations(DISHES, 3), key=lambda d: (b.__setitem__("dishes", list(d)), val(b))[1]))
    joint(b)
    realloc(b, 3 * L)
    return val(b)


if __name__ == "__main__":
    t0 = time.time()
    base = from_saved(); realloc(base, 3 * 530); v0 = val(base)
    print("saved build (fixed altars): %.3e  %.2f Emp" % (v0, emperiums(v0 * 60)), flush=True)
    b = copy.deepcopy(base)
    for r in range(3):
        v = round_(b); print("free round %d: x%.4f" % (r, v / v0), b["pacts"], b["pet"], b["dishes"], flush=True)
    best = (val(b), copy.deepcopy(b), "free")
    results = []
    for slot in ITEM_SLOT:
        for iid in CANDS[slot]:
            if not (I[iid].get("legendary") or I[iid].get("unique")) or b["gear"][slot]["item"] == iid: continue
            c = copy.deepcopy(b)
            c["gear"][slot] = dict(item=iid, cards=[], pot=[], trait=None, slots=0)
            if I[iid].get("unique"):  # only one Unique: drop Glacial elsewhere if needed
                for s2, g in c["gear"].items():
                    if s2 != slot and g and I[g["item"]].get("unique"):
                        c["gear"][s2] = dict(item=CANDS[s2][0], cards=[], pot=[], trait=None, slots=3)
            if not legend_ok(c): continue
            v = round_(c, frozen=(slot,))
            results.append((v / val(b), slot, iid, c["pacts"], c["pet"]))
            print("force %-8s %-24s x%.4f %s %s" % (slot, iid, v / val(b), c["pacts"], c["pet"][0]), flush=True)
            if v > best[0]: best = (v, copy.deepcopy(c), f"{slot}={iid}")
    print("BEST", best[2], "x%.4f vs free, x%.4f vs saved" % (best[0] / val(b), best[0] / v0), "%.1fs" % (time.time() - t0))
    s = summary(best[1]); s["vs_saved"] = best[0] / v0; s["forced"] = best[2]
    json.dump(dict(best=s, forced=sorted(results, reverse=True)[:40], free=summary(b)), open("bleed_deep.json", "w"), indent=1, default=str)
