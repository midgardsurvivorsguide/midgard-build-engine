import json, copy
from bleed_opt import *
S = json.load(open("bleed_530_glacial.json"))
b = friend()
for s, (it, cards, tr, pot) in S["gear"].items():
    b["gear"][s] = dict(item=it, cards=list(cards), trait=tr, pot=list(pot), slots=0 if I[it].get("legendary") else 3)
b.update(soul=S["soul"], album=S["album"], pet=S["pet"], dishes=S["dishes"], pacts=S["pacts"])
out = {}
for L in (300, 400, 450, 530, 600):
    c = realloc(copy.deepcopy(b), 3 * L); out[L] = dict(lv=c["lv"], run=c["run"], dps=dps(c)); print(L, c["lv"], c["run"], "%.3e" % dps(c))
json.dump(dict(levels=out), open("bleed_levels.json", "w"), indent=1)
