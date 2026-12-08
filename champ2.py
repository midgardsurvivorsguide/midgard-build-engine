"""Champion Asura build, recalibrated (2026-11-21) with what the Kagerou record taught us:
- Hel's Pact boons: risk_dmg +0.5 per boon (friend: 11 boons), god altars risk +0.8, crit +0.4, crit_dmg +0.75
- Doom (Sentencia de muerte) x1.3 vs bosses
- Thor x1.4 removed: the build has no Megingjard, and stacks expire (6 s) on the long last Emperiums anyway
Then a 60 s festival simulation with discrete Asura hits (overkill is lost: banked += max_hp)."""
import sys, json, math, copy, collections
sys.path.insert(0, r"<project>\builds\model")
import champ_model as cm
cm.THOR = 1.0
from run_champ import Build, allocate
from champ_model import dps, lvm, capped

PAGE = json.load(open(r"<project>\builds\model\champ_400.json"))
HP0, GROW, TIME = 6000.0, 1.4, 60.0


def emperiums(total):
    return math.log(.4 * total / 6000 + 1, 1.4)


def page_build(L=400, marks=15, flat_hp=11000):
    B = Build(L, marks, flat_hp)
    for k in ("gear", "soul", "cards", "album", "pet", "dishes", "lv", "run"):
        setattr(B, k, copy.deepcopy(PAGE[k]))
    B.pot = [p for p, n in PAGE.get("pot", {"stats": 33}).items() for _ in range(n)]
    return B


def account(b, boons=11, altar=True, doom=True):
    """Account-level multipliers the old model missed. Same values as the calibrated Kagerou record."""
    b = copy.deepcopy(b)
    if altar:
        b["mods"]["crit"] = b["mods"].get("crit", 0) + .4
        b["mods"]["crit_dmg"] = b["mods"].get("crit_dmg", 0) + .75
    risk = 1 + .5 * boons + (.8 if altar else 0)
    return b, risk * (1.3 if doom else 1.0)


def numbers(B, boons=11, altar=True, doom=True):
    b, _, _ = B.b()
    b, k = account(b, boons, altar, doom)
    d = dps(b, True)
    hit = d["hit"] * k
    no_lex = hit / d["lex"] / (1 + d["signum"])  # fresh Emperium before Lex/Signum land
    # basic swings + Monk combo at passive Lv 1 (the page keeps them at 1): rough, same multipliers minus Lex
    basic = 0.0
    return dict(hit=hit, no_lex=no_lex, T=d["T"], dps_ideal=d["dps"] * k, d=d, basic=basic)


def festival(hit, T, ghost=.5, ghost_cd=3.0, no_lex=None, lex_delay=1.0, side_dps=0.0, dt=.01):
    """Event sim: Asura every T s (lands 0.45 s later), ghost at `ghost` x every 3 s (fires 3 s after),
    side_dps = continuous basic/combo damage. Lex/Signum need `lex_delay` s on a new Emperium."""
    t, k, hp, born, banked = 0.0, 0, HP0, 0.0, 0.0
    events = []  # (time, mult)
    nxt_cast, ghost_free = 0.0, 0.0
    while nxt_cast < TIME:
        events.append((nxt_cast + .45, 1.0))
        if nxt_cast >= ghost_free:
            events.append((nxt_cast + .45 + ghost_cd, ghost)); ghost_free = nxt_cast + ghost_cd
        nxt_cast += T
    events.sort()
    ei = 0
    while t < TIME:
        t2 = t + dt
        dmg = side_dps * dt
        while ei < len(events) and events[ei][0] < t2:
            fresh = (events[ei][0] - born) < lex_delay
            h = (no_lex if (fresh and no_lex is not None) else hit) * events[ei][1]
            dmg += h; ei += 1
        while dmg > 0:
            if dmg >= hp:
                dmg -= hp; banked += hp; k += 1; hp = HP0 * GROW ** k; born = t2
                dmg = min(dmg, side_dps * dt)  # big hits do not carry over; side damage does (tiny)
                if dmg <= 0: break
            else:
                hp -= dmg; dmg = 0
        t = t2
    partial = (HP0 * GROW ** k - hp)
    return k, banked + partial


if __name__ == "__main__":
    B = page_build()
    for boons in (0, 11):
        n = numbers(B, boons)
        k, tot = festival(n["hit"], n["T"], no_lex=n["no_lex"])
        k2, tot2 = festival(n["hit"], n["T"])
        print(f"boons={boons}: hit {n['hit']:.3e} T={n['T']} ideal 60s {emperiums(n['dps_ideal']*60):.1f} | sim (Lex delay) {k} emp, {tot:.3e} | sim (Lex always) {k2}")
