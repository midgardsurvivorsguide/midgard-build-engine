"""Average run boons for a run of N minutes on a path, from the game's own timers (estimates, not a replay).

Espelha:
  altars.gd::_rise/spawn       a god altar every ALTAR_EVERY s (uniform), god drawn by weight "w" (no npc / karma altars)
  karma.gd::tick                karma altar (Hel or Baldur, 50/50) every KARMA_ALTAR_EVERY s from KARMA_ALTAR_FROM;
                                corrupt demon every KARMA_DEMON_EVERY s from KARMA_DEMON_FROM -> chest -> open = 1 Hel Mark
  karma.gd::route_won           each path raid won = 1 boon; mvp_raid.gd::open_portal resets won_here, so every MVP raid
                                won opens one route portal (_spawn_kportal) -> one route raid per MVP
  main.gd::mvp_at               first (stage) MVP at MVP_TIME minus altars mvp_early (Valkyrie: -60 s each)
  main.gd::continue_endless     endless: first event at +ENDLESS_EVERY/2, an MVP every ENDLESS_MVP_EVERY events of ENDLESS_EVERY s
  main.gd:3543 frozen           the run clock stops while a raid is on (mvp_raid.gd::freezes_time), so raid fights add no clock time
Assumptions (assumptions.json): which gods the player prays at (PRAY_GODS), the player continues into endless and wins every
MVP and route raid (RAID_WIN_ALL),
on Niflheim every Corrupt Chest is opened (Hel Mark), on Valhalla they are purified (no marks).
"""


def _mean(pair):
    return (float(pair[0]) + float(pair[1])) / 2.0


def raid_times(g, T, gods=None):
    """Run-clock times of the MVP raids that start before T (each one won = 1 route raid = 1 boon)."""
    K, G, A = g.K, g.G, g.A
    if not A.get("RAID_WIN_ALL", True): return []
    t1 = float(K["MVP_TIME"])
    early = float(G["ALTARS"].get("valkyrie", {}).get("mods", {}).get("mvp_early", 0.0))
    if gods and "valkyrie" in gods and T > 0:                 # Valkyries prayed before the stage MVP bring it earlier
        rate = gods["valkyrie"] / T                             # Valkyrie altars per second of run clock
        for _ in range(8): t1 = max(0.0, float(K["MVP_TIME"]) - early * rate * t1)
    out, ev = [], float(K["ENDLESS_EVERY"])
    t = t1
    if t <= T: out.append(t)
    t = t1 + ev * 0.5 + ev * (int(K["ENDLESS_MVP_EVERY"]) - 1)    # continue_endless: events at +20, +60, +100, MVP on the 4th
    while t <= T:
        out.append(t); t += ev * int(K["ENDLESS_MVP_EVERY"])
    return out


def estimates(g, minutes, path="dark"):
    g.use("run")
    K, A, G = g.K, g.A, g.G
    def c(name):                      # scalars live in constants.json, lists (timers) in the data tables
        try: return K[name]
        except KeyError: return G[name]
    T = max(0.0, float(minutes) * 60.0)
    al = G["ALTARS"]
    pool = [k for k, v in al.items() if "npc" not in v and "karma" not in v]
    tot_w = sum(float(al[k].get("w", 1.0)) for k in pool)
    offered = T / _mean(c("ALTAR_EVERY"))
    gods = {k: offered * float(al[k].get("w", 1.0)) / tot_w for k in A["PRAY_GODS"] if k in al}
    karma_n = max(0.0, T - c("KARMA_ALTAR_FROM")) / _mean(c("KARMA_ALTAR_EVERY"))
    light = path == "light"
    karma = {("baldur" if light else "hel"): karma_n / 2.0}
    marks = 0.0 if light else max(0.0, T - c("KARMA_DEMON_FROM")) / _mean(c("KARMA_DEMON_EVERY"))
    boons = float(len(raid_times(g, T, gods)))
    return {"minutes": float(minutes), "path": "light" if light else "dark", "altars_offered": offered,
            "gods": gods, "karma_altars": karma, "marks": marks, "boons": boons}


def to_acct(est):
    """Whole counts for the engine (round half up)."""
    r = lambda x: int(x + 0.5)
    gods = [k for k, n in est["gods"].items() for _ in range(r(n))]
    kalt = [k for k, n in est["karma_altars"].items() for _ in range(r(n))]
    return {"path": est["path"], "marks": r(est["marks"]), "boons": r(est["boons"]), "gods": gods, "karma_altars": kalt}
