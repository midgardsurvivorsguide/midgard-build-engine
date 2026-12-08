import json, copy, math
from bleed_opt import *
import bleed_attrib as A
b = copy.deepcopy(A.OPT)
b["gear"]["acc1"] = dict(item="glacial_heart", cards=["vitata_card"] * 2, pot=["stats"] * 3, slots=0)
b["pacts"] = ["blood", "agony", "affinity"]; b["pet"] = ["knight_of_windstorm"]
fill(b, "acc1")
b = opt(b, rounds=3)
s = summary(b); s["vs_friend"] = val(b) / A.f0
for k, v in s["gear"].items(): print(k, *v)
print(s["soul"], s["album"], s["pet"], s["dishes"], s["pacts"], s["lv"], s["run"], round(s["vs_friend"], 3), "%.2f Emp" % emperiums(val(b) * 60))
json.dump(s, open("bleed_530_glacial.json", "w"), indent=1, default=str)
