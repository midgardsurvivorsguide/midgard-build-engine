import sys
OLD = r"<home>\AppData\Local\Temp\claude\1224b3864cac2da5\e2b42803-8d04-432d-8def-8f279efc09bb\scratchpad"
sys.path.insert(0, OLD)
import run_model as rm
from ninja_model import dps, add
G = 2.5  # refine growth +10 (item has a refine key)
BR = {  # Bradium piece mods (legendary, tier 1.0, 2 sockets)
    "helm": ({"dmg": .08 * G, "weak_bonus": .2, "grade_haste": .1}, "head"),
    "armor": ({"weak_bonus": .2}, "armor"),
    "earring": ({"skill_dmg": .12, "dmg": .06, "haste": .06, "weak_bonus": .2}, "acc"),
}
orig = rm.gear
def gear(variant):
    swap = variant.get("brad", ())
    mods, slots, n_pot, n_off, share, v = orig({k: x for k, x in variant.items() if k != "brad"})
    if "helm" in swap:  # Ribbon out
        add(mods, rm.piece({"skill_dmg": .05}), -1); add(mods, {"grade_haste": .1}, -1)
        add(mods, BR["helm"][0]); i = slots.index(("head", 4, 1)); slots[i] = ("head", 2, 1)
        add(mods, {"double_cast": .06}, -1)  # loses one Echo trait (legendary has no trait)
    if "armor" in swap:  # Silk Robe out
        add(mods, rm.piece({"skill_dmg": .06, "haste": .03}), -1); add(mods, BR["armor"][0])
        i = slots.index(("armor", 4, 1)); slots[i] = ("armor", 2, 1); add(mods, {"double_cast": .06}, -1)
    if "earring" in swap:  # Megingjard out
        add(mods, {"dmg": .25 * G}, -1); add(mods, BR["earring"][0]); v.pop("thor", None)
    return mods, slots, n_pot, n_off, share, v
rm.gear = gear
P = ["affinity", "grace", "devotion"]
base = None
for swap in [(), ("helm",), ("armor",), ("earring",), ("helm", "armor"), ("helm", "armor", "earring")]:
    f, cards, pet, pot = rm.build({"mid": "monocle", "low": "fish", "brad": swap}, P, "signum", 400, 15)
    d = dps(f, True); base = base or d["dps"]
    print("%-28s x%.3f count=%d elem_wb pet=%s" % ("+".join(swap) or "current", d["dps"] / base, d["count"], pet))
