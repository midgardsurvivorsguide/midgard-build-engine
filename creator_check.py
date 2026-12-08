"""Compare the build creator's screenshots (2026-11-22) with our final build: wings potential, wing cards, rosary lines."""
import sys, json, copy
sys.path.insert(0, r"<project>\builds\model")
import heal_model as hm, heal_opt as ho, heal_rank1 as r1
f = lambda b: hm.smooth_score(hm.state(b))
S7 = ("stats", 3, True)
b0 = json.load(open(hm.ROOT + r"\heal_final.json"))["build"]
print("ours 565: %.2f" % f(b0))
b1 = copy.deepcopy(b0); b1["gear"]["wings"]["pot"] = r1.P(S7, S7, S7)
print("ours + wings pot 7/7/7: %.2f" % f(b1))
for l in ho.LINES:
    b2 = copy.deepcopy(b1); b2["gear"]["wings"]["pot"] = r1.P(S7, S7, (l, 3, True)); print("   wings 3rd line", l, "%.2f" % f(b2))
mvp = sorted(set(ho.MVP) | {"satan_morroc_card", "reginleif_card"})
print("wing card pairs (with 7/7/7 pot):")
res = []
for i, a in enumerate(mvp):
    for c in mvp[i:]:
        b2 = copy.deepcopy(b1); b2["gear"]["wings"]["cards"] = [a, c]
        try: res.append((f(b2), a, c))
        except Exception as e: pass
for v, a, c in sorted(res, reverse=True)[:8]: print("   %.2f %s %s" % (v, a, c))
b2 = copy.deepcopy(b1); b2["gear"]["wings"]["cards"] = ["satan_morroc_card", "reginleif_card"]; print("   creator pair satan+reginleif: %.2f" % f(b2))
st = hm.state(b1)
print("heal kind: proc-side %.1f  (skill amp %.3f)" % (st["kind_heal"], st["amp"]))
# creator's sheet build with screenshot potentials and wings
for L in (544, 577):
    c = r1.rank1(L)
    base = f(c)
    c["gear"]["wings"] = r1.it("sword_wings", ["satan_morroc_card", "reginleif_card"], slots=0, extra=1, refine=10, grade=0, hel=True, pot=r1.P(S7, ("stats", 2), S7))
    c["gear"]["acc1"]["pot"] = r1.P(("stats", 3), ("stats", 2), ("stats", 2))
    c["gear"]["acc2"]["pot"] = r1.P(("basic", 3, True), ("boss", 3, True), ("stats", 2))
    c["gear"]["head"]["pot"] = r1.P(("stats", 3), S7, ("haste", 3))
    print("creator Nv %d: sheet %.2f  screenshots %.2f" % (L, base, f(c)))
