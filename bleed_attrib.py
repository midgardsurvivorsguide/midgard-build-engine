import json, copy, math
from bleed_opt import *
F = friend(); f0 = val(F)
S = json.load(open("bleed_530.json"))
def apply_gear(b, slot):
    it, cards, trait, pot = S["gear"][slot]
    b["gear"][slot] = dict(item=it, cards=list(cards), trait=trait, pot=list(pot), slots=0 if I[it].get("legendary") else 3)
def best_levels(b):
    b = copy.deepcopy(b); b["lv"] = dict(S["lv"]); b["run"] = dict(S["run"]); return b
OPT = copy.deepcopy(F)
for s in S["gear"]: apply_gear(OPT, s)
OPT["album"] = S["album"]; OPT = best_levels(OPT)
top = val(OPT)
print("friend %.3e  optimum %.3e  x%.3f  (+%.2f Emp)" % (f0, top, top / f0, math.log(top / f0, 1.4)))
rows = []
# one change at a time on top of the optimum (how much you lose by keeping the friend's choice)
L = best_levels(F); rows.append(("levels only (friend gear, new levels)", val(L) / f0))
for slot in S["gear"]:
    b = copy.deepcopy(OPT); b["gear"][slot] = copy.deepcopy(F["gear"][slot])
    rows.append(("keep friend's " + slot, val(b) / top))
b = copy.deepcopy(OPT); b["lv"], b["run"] = dict(F["lv"]), dict(F["run"]); rows.append(("keep friend's levels+stats", val(b) / top))
for name, change in [
    ("Devotion instead of Blood", lambda b: b.__setitem__("pacts", ["devotion", "agony", "grace"])),
    ("Death Sentence off", lambda b: b.__setitem__("doom", False)),
    ("no Steamed Tongue (Immortal Stew)", lambda b: b.__setitem__("dishes", ["immortal_stew", "desert_scorpions", "mastela_wine"])),
    ("Soul of Huuma Giant Wheel instead of Diabolus", lambda b: b.__setitem__("soul", "soul_huuma_giant_wheel")),
    ("Angel's Kiss instead of Fish (extra life)", lambda b: b["gear"].__setitem__("low", dict(item="angel_kiss", cards=[], pot=["stats", "stats", "boss"], slots=0))),
    ("+1 Hel mark", lambda b: b.__setitem__("marks", b["marks"] + 1)),
    ("+1 Hel's Pact boon", lambda b: b.__setitem__("boons", b["boons"] + 1)),
    ("Knight of Windstorm pet", lambda b: b.__setitem__("pet", ["knight_of_windstorm"])),
]:
    b = copy.deepcopy(OPT); change(b); rows.append((name, val(b) / top))
# Glacial Heart + Affinity + Knight of Windstorm (joint)
for acc in ("acc1",):
    b = copy.deepcopy(OPT); b["gear"][acc] = dict(item="glacial_heart", cards=["vitata_card"] * 2, pot=["stats"] * 3, slots=0)
    rows.append(("Glacial Heart (acc), same pacts/pet", val(b) / top))
    b2 = copy.deepcopy(b); b2["pacts"] = ["blood", "agony", "affinity"]; rows.append(("Glacial + Affinity (drop Grace)", val(b2) / top))
    b3 = copy.deepcopy(b2); b3["pet"] = ["knight_of_windstorm"]; rows.append(("Glacial + Affinity + Knight of Windstorm", val(b3) / top))
for r in rows: print("%-50s x%.3f  (%+.2f Emp)" % (r[0], r[1], math.log(r[1], 1.4)))
json.dump(dict(rows=rows, f0=f0, top=top), open("bleed_attrib.json", "w"), indent=1)
