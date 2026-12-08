import sys, json, math, copy, itertools, collections
sys.path.insert(0, r"<home>\AppData\Local\Temp\claude\1224b3864cac2da5\e2b42803-8d04-432d-8def-8f279efc09bb\scratchpad")
from champ_model import *

SOULS = {"none": {}, "soul_odin_blessing": {"buff_power": .5}, "soul_bradium_shield": {"weak_bonus": .4},
         "soul_bradium_armor": {"weak_bonus": .2}, "soul_bradium_helm": {"weak_bonus": .2}, "soul_bradium_earring": {"weak_bonus": .2}}
POOLS = {s: card_pool(CARD_TYPE[s]) for s in CARD_TYPE}
ALB = {**POOLS["head"], **POOLS["armor"], **POOLS["garment"], **POOLS["shoes"], **POOLS["acc1"], **POOLS["weapon"], **POOLS["shield"]}
N_POT = 33


class Build:
    def __init__(s, L=400, marks=15, flat_hp=11000):
        s.gear = {k: v[0] for k, v in CAND.items()}
        s.soul = "soul_odin_blessing"
        s.cards = {k: [] for k in CARD_TYPE}; s.album = []
        s.pot = ["stats"] * N_POT; s.pet = "knight_of_windstorm"; s.dishes = ["hwergelmir_tonic", "lucky_soup", "mastela_wine"]
        s.pacts = ["affinity", "grace", "devotion"]
        s.lv = dict(asura=1, signum=1, lex=5, ce=5, blessing=5, agi_up=1); s.run = {}
        s.base = dict(str=6, int=6, luk=6, dex=6, vit=1); s.L = L; s.marks = marks; s.flat_hp = flat_hp; s.freeze_up = .9

    def mods(s, skip=None):
        m = {}; legs = 0; uni = 0
        worn = set(s.gear.values()) | {s.soul.replace("soul_", "")}
        for slot, iid in s.gear.items():
            mm, so, leg, un = item_mods(iid, KIND[slot])
            if iid == "sword_wings": mm = {"dmg": .45, "haste": .3, "max_hp_pct": .45}
            add(m, mm); legs += leg; uni += un
        add(m, SOULS[s.soul]); legs += s.soul != "none"
        for sid, st in SETS.items():
            its = st.get("items") or []
            if its and all(x in set(s.gear.values()) for x in its):
                add(m, st.get("mods")); add(m, {k: v for k, v in (st.get("effects") or {}).items() if k in KEYS})
        for slot, cl in s.cards.items():
            for c in cl: add(m, POOLS[slot][c], 1.3 if slot == "wings" else 1.0)
        for c in s.album: add(m, ALB[c])
        for p in s.pot: add(m, LINES[p])
        add(m, PETS[s.pet])
        for d in s.dishes: add(m, DISHES[d])
        return m, legs, uni

    def b(s):
        m, legs, uni = s.mods()
        return dict(mods=m, lv=dict(s.lv), run=dict(s.run), base=s.base, pacts=s.pacts, marks=s.marks, flat_hp=s.flat_hp, freeze_up=s.freeze_up, glacial="glacial_heart" in s.gear.values()), legs, uni

    def val(s):
        b, legs, uni = s.b()
        if legs > 7 or uni > 1: return 0
        return dps(b)


def sockets(iid):
    return item_mods(iid, "x")[1]


def opt(B, rounds=4):
    for r in range(rounds):
        # gear per slot
        for slot, cands in CAND.items():
            best = None
            for c in cands:
                B.gear[slot] = c; n = sockets(c) if slot != "low" else 0
                B.cards[slot] = (B.cards.get(slot) or [])[:n]
                fill_cards(B, slot)
                v = B.val()
                if best is None or v > best[0]: best = (v, c, list(B.cards[slot]))
            B.gear[slot] = best[1]; B.cards[slot] = best[2]
        # soul
        B.soul = max(SOULS, key=lambda so: (setattr(B, "soul", so), B.val())[1])
        # cards everywhere
        for slot in CARD_TYPE: fill_cards(B, slot)
        B.album = []
        for i in range(3):
            B.album.append(max(ALB, key=lambda c: (B.album.append(c), B.val(), B.album.pop())[1]))
        # pot
        B.pot = []
        for i in range(N_POT):
            B.pot.append(max(LINES, key=lambda p: (B.pot.append(p), B.val(), B.pot.pop())[1]))
        B.pet = max(PETS, key=lambda p: (setattr(B, "pet", p), B.val())[1])
        B.dishes = list(max(itertools.combinations(DISHES, 3), key=lambda d: (setattr(B, "dishes", list(d)), B.val())[1]))
        allp = ["affinity", "grace", "devotion", "obsession", "glacial", "elements"]
        B.pacts = list(max(itertools.combinations(["affinity", "grace", "devotion"], 3), key=lambda p: 0))  # fixed set, compared separately
        b, _, _ = B.b(); b["lv"] = dict(asura=1, signum=1, lex=5, ce=5, blessing=5, agi_up=1); b["run"] = {}
        a = allocate(b, int(3 * B.L)); B.lv, B.run = a["lv"], a["run"]
    return B


def fill_cards(B, slot):
    if slot not in B.gear: return
    n = 0 if B.gear[slot] in ("angel_kiss",) else (2 if slot == "wings" else sockets(B.gear[slot]))
    B.cards[slot] = []
    for i in range(n):
        B.cards[slot].append(max(POOLS[slot], key=lambda c: (B.cards[slot].append(c), B.val(), B.cards[slot].pop())[1]))


if __name__ == "__main__":
    L = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    B = opt(Build(L))
    b, legs, uni = B.b(); d = dps(b, True)
    print("%.3e" % d["dps"], legs, uni)
    print(B.gear, B.soul); print(B.cards); print(B.album, B.pet, B.dishes)
    print(collections.Counter(B.pot)); print(B.lv, B.run)
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items()})
    json.dump(dict(gear=B.gear, soul=B.soul, cards=B.cards, album=B.album, pet=B.pet, dishes=B.dishes, pot=dict(collections.Counter(B.pot)),
                   lv=B.lv, run=B.run, detail={k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items()}),
              open(SCR + rf"\champ_{L}.json", "w"), indent=1)
