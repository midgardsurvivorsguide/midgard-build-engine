"""Basin hop: start the gear search from a build without the Odin Mask / Odin's Blessing (epic head 4x Katrinn, epic armor 4x Angeling)."""
import sys, json, copy, time
sys.path.insert(0, r"<project>\builds\model")
import heal_model as hm, heal_opt as ho, heal_run as hr
L = int(sys.argv[1]); src = sys.argv[2]; tag = sys.argv[3]
b = json.load(open(src))["build"]
heads = [k for k in ho.cands("head") if not hm.I[k].get("legendary")]
arms = [k for k in ho.cands("armor") if not hm.I[k].get("legendary")]
best = None
for h in heads:
    c = copy.deepcopy(b); c["gear"]["head"] = ho.new_item("head", h); c["gear"]["head"]["cards"] = ["katrinn_card"] * 4; ho.fill_keep = None
    v = ho.proxy(c)
    if best is None or v > best[0]: best = (v, h)
b["gear"]["head"] = ho.new_item("head", best[1]); b["gear"]["head"]["cards"] = ["katrinn_card"] * 4
best = None
for a in arms:
    c = copy.deepcopy(b); c["gear"]["armor"] = ho.new_item("armor", a); c["gear"]["armor"]["cards"] = ["angeling_card"] * 4
    v = ho.proxy(c)
    if best is None or v > best[0]: best = (v, a)
b["gear"]["armor"] = ho.new_item("armor", best[1]); b["gear"]["armor"]["cards"] = ["angeling_card"] * 4
for s in ("head", "armor"):
    it = b["gear"][s]; cards = list(it["cards"]); ho.fill(b, s); it["cards"] = cards
print("start variant:", b["gear"]["head"]["id"], b["gear"]["armor"]["id"], "%.2f" % ho.sim(b)); sys.stdout.flush()
t0 = time.time()
for r in range(2):
    ho.opt_gear(b, rounds=1); ho.opt_discrete(b)
    acts = [k for k in b["skills"] if hm.SK[k]["type"] != "passive"]; pas = [k for k in b["skills"] if hm.SK[k]["type"] == "passive"]
    ho.realloc(b, L, acts + pas, chunk=8)
    print("variant round %d: %.2f (%.0fs)" % (r, ho.sim(b), time.time() - t0)); sys.stdout.flush()
    out = ho.summary(b); out["build"] = b
    json.dump(out, open(hm.ROOT + r"\heal_%d_%s.json" % (L, tag), "w"), indent=1, default=str)
print(json.dumps(ho.summary(b), indent=1, default=str))
