"""Testes de regressão da calculadora.

    py -3.14 -m unittest calc.tests.test_regression -v        (rodar em builds/model)

Números fixados (tolerância ±0.3 Emperium):
- Quadrille 0.2.7: 146.6 / 147.5 / 148.3 (Nv 550/565/580): resultado publicado no guia (heal_model.py)
- Quadrille 0.2.8: 140.6 / 141.4 / 142.0: impacto do patch medido em PATCH_0.2.8.md (heal_model_028.py)
- Champion combo Nv 425: 110.2 (combo_425_14_11.json) | Kagerou bleed do recorde: 118.3 (recorde real: 117)
Quando um patch mudar um número de propósito, atualize aqui com o valor antigo → novo no comentário.
"""
import copy, json, math, os, sys, unittest

MODEL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, MODEL)
from calc.engine.game import Game, latest_version
from calc.builds import REGISTRY, quadrille

TOL = 0.3
QUADRILLE = {"0.2.7": {550: 146.6, 565: 147.5, 580: 148.3},
             "0.2.8": {550: 140.6, 565: 141.4, 580: 142.0}}
LEGACY = {"champion_combo": (425, 110.2), "kagerou_bleed": (None, 118.3), "kagerou_bleed_122": (None, 122.7)}


class Quadrille(unittest.TestCase):
    def test_emperiums(self):
        for v, exp in QUADRILLE.items():
            g = Game(v)
            for L, e in exp.items():
                with self.subTest(version=v, level=L):
                    self.assertAlmostEqual(quadrille.evaluate(g, L)["emperiums"], e, delta=TOL)

    def test_matches_old_models(self):
        """O motor tem de dar os mesmos números internos que os modelos antigos (gabarito) para a mesma build."""
        import heal_model, heal_model_028
        for v, old in (("0.2.7", heal_model), ("0.2.8", heal_model_028)):
            g = Game(v); b = quadrille.build(565)
            new, ref = quadrille.state(g, copy.deepcopy(b)), old.state(copy.deepcopy(b))
            for k in ("dmg_mult", "critf", "crit_dmg", "heal_unit", "kind_heal", "kind_heal_hit", "basic_mult", "delay", "power",
                      "signum", "vs", "max_hp", "steel", "proc_more"):
                with self.subTest(version=v, field=k):
                    self.assertTrue(math.isclose(new[k], ref[k], rel_tol=1e-9), "%s: motor %r vs modelo %r" % (k, new[k], ref[k]))
            self.assertEqual(len(new["procs"]), len(ref["procs"]))


class PlannerBridge(unittest.TestCase):
    """O planner do site (calc/web.py) tem de chegar no mesmo estado que o motor, inclusive a evolução para EX."""

    def test_quadrille_round_trip(self):
        from calc import web
        from calc.tests.planner_fixture import build_to_planner
        for v in QUADRILLE:
            g = Game(v); b = quadrille.build(565)
            p = json.loads(json.dumps(build_to_planner(b)))
            self.assertIn("signum_crucis", p["skl"])          # o planner só conhece a skill base
            b2 = web.planner_to_build(g, p)
            self.assertEqual(b2["skills"].get("signum_crucis_x"), b["skills"]["signum_crucis_x"])
            s1, s2 = quadrille.state(g, copy.deepcopy(b)), quadrille.state(g, b2)
            for k in ("dmg_mult", "critf", "heal_unit", "kind_heal", "delay", "signum", "max_hp"):
                with self.subTest(version=v, field=k):
                    self.assertTrue(math.isclose(s1[k], s2[k], rel_tol=1e-9))

    def test_every_class_runs(self):
        from calc import web
        for c in json.load(open(os.path.join(MODEL, "site", "planner", "data.json"), encoding="utf-8"))["classes"]:
            for reborn in (False, True):
                r = json.loads(web.sheet(json.dumps({"cls": c["id"], "reborn": reborn, "gear": {}, "lv": 100, "run": {"str": 30}})))
                with self.subTest(cls=c["id"], reborn=reborn):
                    self.assertTrue(r["ok"], r.get("error"))


class PlayerLex(unittest.TestCase):
    """Lex Aeterna do jogador (High-Priest Quadrille do Mochi). Número do motor, ainda não validado no jogo:
    131.4 no Nv 555 (0.2.8); sem Lex 122.6. (2026-11-24: 127.0 -> 131.4 e 118.0 -> 122.6 ao portar player.gd::basic_stat:
    com Mace Mastery o ataque básico usa max(STR, INT); antes o motor usava só STR.)"""

    def test_lex_values(self):
        from calc.builds import hp_quadrille
        g = Game("0.2.8"); lex = hp_quadrille.state(g, hp_quadrille.build(555))["lex"]
        self.assertAlmostEqual(lex["mult_basic"], 20.52, places=2)          # 2.0 + 0.1×4, overlevel até 152
        self.assertAlmostEqual(lex["mult_cast"], 1 + 19.52 * 1.5, places=2)  # Grace: grace_debuff 0.5 no que passa de ×1
        self.assertEqual(lex["every"], 4)

    def test_lex_score(self):
        from calc.builds import hp_quadrille
        g = Game("0.2.8"); b = hp_quadrille.build(555)
        self.assertAlmostEqual(hp_quadrille.evaluate(g, 555)["emperiums"], 131.61, delta=0.1)   # 131.55 -> 131.61 (2026-11-30): Aspersio basic hits are Holy and stack Judgment
        b["skills"].pop("lex_aeterna")
        self.assertAlmostEqual(hp_quadrille.evaluate(g, 555, b=b)["emperiums"], 122.90, delta=0.1)   # 122.6 -> 122.90: Judgment from the Holy basic hits (player.gd::basic_element, holy_weapon); 118.0 antes do basic_stat; 118.3 antes dos DoTs (veneno do Envenom agora vence em 4 s)


class Legacy(unittest.TestCase):
    def test_legacy_builds(self):
        g = Game()
        for name, (L, e) in LEGACY.items():
            with self.subTest(build=name):
                self.assertAlmostEqual(REGISTRY[name].evaluate(g, L)["emperiums"], e, delta=TOL)


class Extraction(unittest.TestCase):
    def test_constants_present(self):
        g = Game(latest_version())
        for k in ("PROC_LEVEL_DMG", "FESTIVAL_GROW", "HASTE_SOFT", "player.EFFECT_BONUS", "REFINE_SLOW_GROWTH"):
            with self.subTest(const=k):
                self.assertIn(k, g.K)

    def test_no_missing_anchors(self):
        k = json.load(open(os.path.join(MODEL, "calc", "versions", latest_version(), "constants.json"), encoding="utf-8"))
        miss = [n for n, v in k.items() if v.get("missing")]
        self.assertEqual(miss, [], "literais do código que sumiram (fórmula mudou): %s" % miss)

    def test_engine_sources_exist(self):
        """Toda função que o motor diz espelhar existe no código extraído (senão o diff não a vigia)."""
        from calc.engine import ENGINE_SOURCES
        f = json.load(open(os.path.join(MODEL, "calc", "versions", latest_version(), "functions.json"), encoding="utf-8"))
        gone = [x for xs in ENGINE_SOURCES.values() for x in xs if x not in f]
        self.assertEqual(gone, [], "funções não encontradas: %s" % gone)


class TestPaladinBuffs(unittest.TestCase):
    """Shield in scaling_hp, powers of Provoke and Gospel, reflected touches (Paladin), Sleipnir's gallop (0.2.15, 2026-12-01)."""
    def kit(self, job, skills, pacts=(), pet=None, gear=None, **stats):
        from calc.engine.player import state
        g, b, st = TestCastTypes().kit(job, skills, gear=gear, **stats); b["pacts"] = list(pacts); b["pet"] = pet; st = state(g, b); st["weapon_el"] = "neutral"
        return g, b, st

    def fight(self, st, g, b, hp=1e30):
        from calc.engine.caster import Caster
        from calc.engine.target import Target
        tg = Target(g, st, hp, 1.4); return tg, Caster(g, st, b, tg, 60.0, seed=1)

    def test_shield_amount(self):
        """Endure EX: (150 + 20% max HP) x support x (1 + grace_shield) x (1 + 0.005 x VIT); the current shield counts in scaling_hp."""
        g, b, st = self.kit("paladin", {"endure_x": 1}); vit = 1 + 0.005 * st["eff"]["vit"]
        self.assertAlmostEqual(st["shield_hp"], (150 + 0.2 * st["max_hp"]) * st["support"] * vit); self.assertAlmostEqual(st["hp_scale"], st["max_hp"] + st["shield_hp"])
        g, b, s2 = self.kit("paladin", {"endure_x": 1}, ["grace"]); gs = g.G["PACTS"]["grace"]["effects"]["grace_shield"]; self.assertGreater(gs, 0)
        self.assertAlmostEqual(s2["shield_hp"] / ((150 + 0.2 * s2["max_hp"]) * s2["support"]), vit * (1 + gs))
        self.assertEqual(st["shield_hit"], 1.0); self.assertAlmostEqual(st["reflect"], 1.0); self.assertEqual(self.kit("champion", {})[2]["shield_hp"], 0.0)

    def test_shield_order_and_pet(self):
        """A shield cast fails while the old one is over half of the new one; a pet's shield only raises it."""
        from calc.engine.stats import skill_value as sv
        g, b, st = self.kit("high_priest", {"kyrie_eleison": 5, "assumptio": 5})
        k, a = (sv(g, x, "amount", 5) * st["support"] * st["vit_shield"] for x in ("kyrie_eleison", "assumptio"))
        self.assertAlmostEqual(st["shield_hp"], a if k <= a / 2 else k)
        g, b, st = self.kit("champion", {}, pet="turtle_general"); self.assertAlmostEqual(st["shield_hp"], st["max_hp"] * 0.18 * st["vit_shield"]); self.assertEqual(st["shield_hit"], 0.0)

    def test_shield_scales(self):
        """hp_stat (Paladin weights), the when-hit proc HP root, Gospel EX tank_hp and Asura EX use max HP + shield."""
        from calc.engine.caster import cast_hits
        g, b, st = self.kit("paladin", {"endure_x": 1, "grand_cross": 1, "gospel_x": 1}); g, b, s0 = self.kit("paladin", {"grand_cross": 1, "gospel_x": 1}); K = g.K
        hs = lambda s: s["hp_scale"] ** K["HP_STAT_POW"] / K["HP_STAT_DIV"] * K["INT_SKILL_DMG"] * s["amp"]
        self.assertAlmostEqual(st["skill_mult_plain"]("grand_cross") - s0["skill_mult_plain"]("grand_cross"), hs(st) - hs(s0))
        self.assertAlmostEqual(cast_hits(g, st, "gospel_x", 1, "gospel_x", cx={})[0][1], (260 + 0.0255 * (st["max_hp"] + st["shield_hp"]) + 9 * st["armor"]) * 0.25)
        root = K["PROC_HIT_HP_ROOT"]; self.assertAlmostEqual(st["kind_heal_hit"] / s0["kind_heal_hit"], (1 + st["hp_scale"] ** .5 * root) / (1 + s0["hp_scale"] ** .5 * root))
        g, b, s = self.kit("champion", {"asura_strike_x": 1}); d = lambda: cast_hits(g, s, "asura_strike_x", 1, "asura_strike_x", cx={"spheres": lambda t, take: 5})[0][1]
        x0 = d(); h0 = s["hp_scale"]; s["hp_scale"] = h0 * 4; f = lambda h: 1 + h ** K["ASURA_X_HP_POW"] * K["ASURA_X_HP_K"]; self.assertAlmostEqual(d() / x0, f(h0 * 4) / f(h0))

    def test_martyr_uses_shield_and_provoke_armor(self):
        """Martyr EX: (26% + 0.3% x armor with Provoke EX's power) x (max HP + shield); the Paladin's x (1 + 1.5% x armor) x 2 follows the armor of the moment."""
        g, b, st = self.kit("paladin", {"endure_x": 1, "provoke_x": 1, "martyrs_reckoning_x": 1}); dex = st["eff"]["dex"]
        pa = 14 * (1 + g.K["DEX_SUPPORT"] * dex); self.assertAlmostEqual(st["provoke_armor"], pa)
        self.assertAlmostEqual(st["martyr"]["base"], (st["max_hp"] + st["shield_hp"]) * (0.26 + 0.003 * (st["armor"] + pa)))
        tg, cs = self.fight(st, g, b); self.assertAlmostEqual(cs.armor(0.0), st["armor"])
        while cs.next() <= 0.0: cs.step()
        self.assertAlmostEqual(cs.armor(0.1), st["armor"] + pa); self.assertAlmostEqual(cs.armor(7 * st["duration_mult"] ** 2 - 0.01), st["armor"] + pa)
        self.assertAlmostEqual(st["martyr"]["mult_at"](100.0), (1 + 0.015 * 100) * 2)

    def test_power_mult(self):
        """player.gd::power_mod_mult: armor takes the whole buff power (Grace only on an own skill's power) and the whole DEX; damage 25% and 50%."""
        g, b, st = self.kit("paladin", {"provoke_x": 1, "gospel_x": 1}, ["grace"]); K = g.K; gr = g.G["PACTS"]["grace"]["effects"]["grace_buff"]; dex = st["eff"]["dex"]
        self.assertAlmostEqual(st["provoke_armor"], 14 * (1 + gr) * (1 + K["DEX_SUPPORT"] * dex)); gos = st["gospel"]
        self.assertAlmostEqual(gos["armor"], 6 * (1 + K["DEX_SUPPORT"] * dex)); self.assertAlmostEqual(gos["dmg"], 0.25 * (1 + K["DEX_SUPPORT"] * dex * 0.5))
        self.assertAlmostEqual(gos["aspd"], gos["dmg"]); self.assertAlmostEqual(gos["time"], 5 * st["duration_mult"])
        g, b, st = self.kit("lord_knight", {"provoke": 1}); self.assertAlmostEqual(st["provoke_armor"], 6 * (1 + K["DEX_SUPPORT"] * st["eff"]["dex"]))
        g, b, st = self.kit("paladin", {"provoke_x": 1}, gear={"head": {"id": "odin_mask", "cards": [], "refine": 0, "grade": 0}}); bp = st["effects"]["buff_power"]
        self.assertGreater(bp, 0); self.assertAlmostEqual(st["provoke_armor"], 14 * (1 + bp) * (1 + K["DEX_SUPPORT"] * st["eff"]["dex"]))

    def test_gospel_verses(self):
        """One verse of 8 each `every` s: might x (1 + dmg / (1 + damage sum)) on everything, guard armor, haste's faster swing, frail 0.2 for 4 s (Signum's value is kept)."""
        import random as rnd
        from calc.engine.caster import cast_hits
        g, b, st = self.kit("paladin", {"gospel_x": 1}); tg, cs = self.fight(st, g, b); gos = st["gospel"]
        n = {}
        for s in range(60):
            for d, dm, el, w in cast_hits(g, st, "gospel_x", 1, "gospel_x", rng=rnd.Random(s), cx={}):
                k = w[1] if isinstance(w, tuple) else w; n[k] = n.get(k, 0) + 1
        per = len(cast_hits(g, st, "gospel_x", 1, "gospel_x", cx={})) * 60 / 8
        for k in ("might", "guard", "haste", "frail"): self.assertAlmostEqual(n[k] / per, 1, delta=0.3)
        self.assertAlmostEqual(n["hit"] / per, 2, delta=0.4)
        self.assertAlmostEqual(gos["might"], 1 + gos["dmg"] / (1 + st["mods"].get("dmg", 0)))
        tg.might, tg.might_until = gos["might"], 5.0; self.assertAlmostEqual(tg.hit(1, 100, "neutral", "x", "dot"), 100 * gos["might"]); self.assertAlmostEqual(tg.hit(6, 100, "neutral", "x", "dot"), 100)
        tg.gos_until = 10.0; self.assertAlmostEqual(tg.hit(7, 100, "neutral", "x", "dot"), 120); tg.sig_on = True; tg.sig_f = 0.5; self.assertAlmostEqual(tg.hit(8, 100, "neutral", "x", "dot"), 150)
        self.assertLessEqual(st["swing_haste"][0], st["delay"]); self.assertAlmostEqual(sum(p for p, _ in st["swing_at"](0.0)[2]), sum(p for p, _ in st["blows"]))
        while cs.next() <= 0.0: cs.step()
        self.assertEqual(cs.gospel_hit(1.0), 0.5); self.assertEqual(cs.gospel_hit(1e9), 0.0)

    def test_reflect_and_judgment(self):
        """The Emperium's touch (1 damage) is reflected; each one is a charge, five make the Judgment (basic attack x 8, holy) and Shield Chain EX keeps a hop each."""
        from calc.engine.caster import cast_hits
        g, b, st = self.kit("paladin", {"endure_x": 1}); tg, cs = self.fight(st, g, b)
        while cs.next() < 5.9: cs.step()
        self.assertGreater(tg.parts["reflect_shield"], 0); self.assertNotIn("grand_cross", tg.parts)
        while cs.next() < 6.1: cs.step()
        self.assertAlmostEqual(tg.parts["grand_cross"], st["basic_atk"] * 8 * st["skill_mult_for"]("grand_cross") * st["vs"] * st["dmg_mult"] * st["critf"] * (1 + 0.015 * st["armor"]))
        g, b, st = self.kit("paladin", {"shield_chain_x": 1}); cx = {"chain_store": 3}; a = len(cast_hits(g, st, "shield_chain_x", 1, "shield_chain_x", cx=cx))
        self.assertEqual(a - len(cast_hits(g, st, "shield_chain_x", 1, "shield_chain_x", cx=cx)), 3)

    def test_gallop(self):
        """Sleipnir: 10% per 100% of move speed (3% per AGI + mods), at most 40%, on every hit and DoT; none with Heat Barrel (stand still)."""
        from calc.engine.leftout import left_out
        shoes = {"shoes": {"id": "sleipnir", "cards": [], "refine": 0, "grade": 0}}
        g, b, st = self.kit("champion", {}, gear=shoes); mv = 0.03 * st["eff"]["agi"] + st["mods"]["move"]; self.assertAlmostEqual(st["gallop"], min(0.4, 0.1 * mv)); self.assertGreater(st["gallop"], 0)
        tg, cs = self.fight(st, g, b); self.assertAlmostEqual(tg.hit(0, 100, "neutral", "x", "dot"), 100 * (1 + st["gallop"]))
        self.assertIn(["move", "sleipnir"], left_out(g, st, b)); g, b, st = self.kit("rebellion", {"heat_barrel": 1}, gear=shoes); self.assertEqual(st["gallop"], 0.0)
        self.assertEqual(self.kit("champion", {})[2]["gallop"], 0.0)
        g, b, st = self.kit("paladin", {}); self.assertEqual([x for x in left_out(g, st, b) if x[0] == "class"], [])

    def test_left_hand_totals(self):
        """The Lab's totals (planner_audit = planner.js offhandShare): the left weapon at 50% + Left Hand Mastery, like the engine's player.py."""
        import planner_audit as pa
        from calc.engine.stats import skill_value as sv
        g = Game("0.2.15"); d = {"slot": "weapon"}
        for lv in (0, 1, 5, 6, 20, 200): self.assertAlmostEqual(pa.offhand_share({"skl": {"left_hand_mastery": lv}}, d), 0.5 + (sv(g, "left_hand_mastery", "offhand", lv) if lv else 0))
        self.assertEqual(pa.offhand_share({"skl": {}}, g.G["ITEMS"]["assassin_dagger"]), 1.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)


class TestRunSimulator(unittest.TestCase):
    """Simulate DPS panel (2026-11-24): run estimate from the game timers, path boons, MVP target."""

    def test_estimate_40_min(self):
        from calc.engine.game import Game
        from calc.engine.run import estimates, to_acct
        g = Game("0.2.8")
        a = to_acct(estimates(g, 40, "dark"))
        self.assertEqual((a["marks"], a["boons"], len(a["gods"]), len(a["karma_altars"])), (17, 13, 29, 6))   # raids: MVP_TIME then every 160 s (clock stops in raids); prays at every altar
        b = to_acct(estimates(g, 40, "light"))
        self.assertEqual((b["marks"], b["karma_altars"][0]), (0, "baldur"))

    def test_quadrille_paths(self):
        import json
        from calc import web
        from calc.builds import quadrille as Q
        from calc.tests.planner_fixture import build_to_planner
        s = json.dumps(build_to_planner(Q.build(), "champion"))
        emp = lambda o, v="0.2.15": json.loads(web.simulate(s, json.dumps(o), version=v))
        # 0.3.4.1 (2026-12-07): Heal hit by base level with heal power x0.25, attribute % cap +60%, Skill Mastery, Ashura Avatar,
        # combo x1.3, Asura x3 by STR, Steel Body x2 by base level: 140.67 -> 121.62
        self.assertAlmostEqual(emp({"estimate": False}, "0.3.4.1")["emperiums"], 121.62, delta=0.05)
        self.assertAlmostEqual(emp({"path": "dark", "minutes": 40}, "0.3.4.1")["emperiums"], 121.15, delta=0.05)
        self.assertAlmostEqual(emp({"estimate": False})["emperiums"], 140.69, delta=0.05)   # 140.60 -> 140.69 (one loop): the pet marks at its own time and its damage counts          # the build's own account; 141.25 -> 140.60 in 0.2.15 (buffs above the cap x0.95)
        self.assertAlmostEqual(emp({"path": "dark", "minutes": 40})["emperiums"], 140.87, delta=0.05)   # 140.80 -> 140.87 (2026-12-01): the hero's own Heal casts
        self.assertAlmostEqual(emp({"path": "light", "minutes": 40})["emperiums"], 134.77, delta=0.05)
        mvp = emp({"path": "dark", "minutes": 40, "target": "dark_lord"})
        self.assertTrue(mvp["ok"] and mvp["el"] == "undead" and mvp["dps"] > 0)


class TestDots(unittest.TestCase):
    """DoTs num dummy parado (dots.gd / main.gd): base = golpe cru, peso por golpe, estouro do sangue, calor do fogo."""

    def setUp(self):
        from calc.builds import quadrille as Q
        from calc.engine.player import state
        self.g = Game("0.2.8")
        st = state(self.g, Q.build(565))
        st.update(lg_heal=False, procs=[], procs_hit=[], lex=None, pet_skill=None, signum=0, melt=0,
                  pacts=[p for p in st["pacts"] if p not in ("agony", "vengeance")], poison_amp=-1)
        self.st = st

    def go(self, **kv):
        from calc.engine.festival import festival
        s = dict(self.st); s.update(kv)
        return festival(self.g, s, detail=True, touch=False, target={"el": "neutral"})["parts"]

    def test_bleed_matches_formula(self):
        K, st = self.g.K, self.st
        pw = [st["power"]] * int(round(st["mains"])) + [st["power"] * K["BASIC_EXTRA_DMG"]] * st["extra"]
        w = [(i + 1) ** K["DOT_SWING_POW"] - i ** K["DOT_SWING_POW"] for i in range(len(pw))]
        fx = st["effects"]
        want = K["BLEED_STORE"] * K["BLEED_BURST_MULT"] * (1 + fx.get("bleed_power", 0)) * (1 + fx.get("bleed_dmg", 0)) \
            * sum(a * c for a, c in zip(pw, w)) / sum(pw)
        p = self.go(poison_hit=0, bleed_hit=1.0, burn_hit=0)
        self.assertAlmostEqual(p["bleed"] / p["basic"], want, delta=want * .005)

    def test_burn_heats_up(self):
        fx, st = self.st["effects"], self.st
        cold = (1 + fx.get("burn_power", 0)) * (1 + fx.get("burn_time", 0)) * (1 + self.g.K["BURN_CROWD"]) / st["critf"]
        p = self.go(poison_hit=0, bleed_hit=0, burn_hit=1.0)
        self.assertGreater(p["burn"] / p["basic"], 3 * cold)        # calor sem teto: ~x4 em 60 s de ataque contínuo

    def test_poison_ticks(self):
        p = self.go(poison_hit=0.25, bleed_hit=0, burn_hit=0)
        self.assertGreater(p["poison"], 0)
        self.assertEqual(self.go(poison_hit=0, bleed_hit=0, burn_hit=0)["poison"], 0)


class TestMvpFight(unittest.TestCase):
    """MVP parado até morrer: vida = DPS medido x 1,3 x RAID_TANK x boss_hp (mvp_raid.gd::_spawn_boss), Ymir após 40 s."""

    def test_quadrille_kills(self):
        import json
        from calc import web
        from calc.builds import quadrille as Q
        from calc.tests.planner_fixture import build_to_planner
        s = json.dumps(build_to_planner(Q.build(), "champion"))
        f = lambda tg: json.loads(web.simulate(s, json.dumps({"path": "dark", "minutes": 40, "target": tg})))
        b = f("baphomet")
        self.assertTrue(b["ok"] and b["killed"] is not None and 15 < b["killed"] < 30)   # 46 s -> 20.8 s (2026-11-30): Baphomet is Shadow, so Signum counts x SIGNUM_UNDEAD (main.gd)
        self.assertAlmostEqual(b["total"], b["boss_hp"], delta=b["boss_hp"] * 1e-9)
        r = f("reginleif")["killed"]                          # Heal é Sagrado; 0.2.13: Sagrado x Sagrado 10% -> 25%, agora morre (96 s)
        self.assertTrue(r is not None and r > 1.5 * b["killed"])


class TestLowDamage(unittest.TestCase):
    """Builds with small damage (beginner kits): the MVP still gets a health bar and dies (the 1e30 dummy lost precision)."""

    def test_beginner_kit_mvp(self):
        import json, os, sys
        from calc import web
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "site"))
        import guide_builds as gb
        s = json.dumps(gb.GUIDES["champion-beginner"]()[0]["state"])
        r = json.loads(web.simulate(s, json.dumps({"path": "dark", "minutes": 40, "target": "baphomet"})))
        self.assertTrue(r["ok"] and r["boss_hp"] > 0 and r["dps"] > 0)
        self.assertIsNotNone(r["killed"])


class TestCaster(unittest.TestCase):
    """engine/caster.py: active skills on a lone target (Professor test build from the HP Quadrille gear)."""
    def build(self, pacts):
        from calc.builds import hp_quadrille
        b = hp_quadrille.build()
        b["job"] = ["mage", "job2_alt", "trans"]; b["album"] = []; b["pacts"] = pacts; b["pet"] = "mistress"; b["L"] = 550
        b["gear"]["weapon"] = dict(b["gear"]["weapon"], id="lich_wand", cards=[]); b["gear"]["soul"] = None
        b["skills"] = {"fire_bolt_x": 150, "cold_bolt_x": 150, "heavens_drive_x": 150, "earth_spike_x": 150, "spider_web_x": 150,
                       "volcano_x": 150, "double_casting": 150, "hindsight": 150, "dragonology": 150, "advanced_book": 150, "sp_recovery": 150}
        b["stats"] = {"str": 2, "agi": 2, "vit": 3, "int": 700, "luk": 50, "dex": 300}
        return b

    def test_professor(self):
        from calc.engine.player import state
        from calc.engine.caster import caster
        g = Game("0.2.10")
        b = self.build(["elements"]); st = state(g, b)
        r = caster(g, st, b, seed=0)
        P = r["parts"]; S = sum(P.values())
        self.assertGreater(S, 0)
        self.assertTrue(0.25 < P["u_coma"] / S < 0.5)          # Lich's Bone Wand Coma on the Emperium
        self.assertGreater(P.get("wiz_combo", 0), 0)              # Elements Pact turns on Elemental Combo
        self.assertGreater(r["dragon"], 1.0)                      # Dragonology haste -> skill damage
        b2 = self.build([]); r2 = caster(g, state(g, b2), b2, seed=0)
        self.assertEqual(r2["parts"].get("wiz_combo", 0), 0)      # no combos without the pact (Professor is not a COMBO_JOB)

    def test_champion_unchanged(self):
        from calc.engine.player import state
        from calc.engine.caster import caster
        g = Game("0.2.10"); b = quadrille.build(); r = caster(g, state(g, b), b, seed=0)
        self.assertEqual({k for k in r["parts"] if not k.startswith("pet:")}, {"proc:lord_of_vermilion", "lex", "heal_own"})   # 2026-12-01: + the Champion's own Heal, which smites with Quadrille; pet + Thanatos card; "lex" = the Fallen Bishop mark, now spent by the proc (one target, 2026-11-30)

    def test_card_procs(self):
        """Generic card procs (player.gd::_proc_cast): any skill of a cast type caster.py knows, tag proc:<skill>."""
        from calc.engine.player import state
        from calc.engine.caster import caster
        g = Game("0.2.10"); b = quadrille.build()
        b["album"] = list(b["album"]) + ["elder_willow_card", "vadon_card", "venatu_card", "iron_fist_card", "rideword_card", "vagabond_wolf_card"]
        r = caster(g, state(g, b), b)
        for k in ("proc:fire_bolt", "proc:cold_bolt", "proc:earth_spike"):
            self.assertGreater(r["parts"].get(k, 0), 0)
        self.assertGreater(r["parts"].get("proc:bash", 0), 0)       # melee_arc
        self.assertGreater(r["parts"].get("proc:jupitel_thunder", 0), 0)
        self.assertGreater(r["parts"].get("proc:blitz_beat", 0), 0); self.assertEqual(r["skipped"], [])      # Blitz Beat procs simulated

    def test_skill_dots(self):
        """dots.gd from skill hits and pets: Fire Bolt EX burn (burn_chance 0.5), Mistress bleed."""
        from calc.engine.player import state
        from calc.engine.caster import caster
        g = Game("0.2.10"); b = TestCaster().build(["elements"])
        r = caster(g, state(g, b), b)
        self.assertGreater(r["parts"].get("burn:fire_bolt_x", 0), 0)
        self.assertGreater(r["parts"].get("bleed:pet:mistress", 0), 0)


class TestMonkCombo(unittest.TestCase):
    """main.gd::monk_combo natively in festival.py (rolled per landed blow, steps on the game's clock)."""
    def run_combo(self, crush):
        from calc.engine.festival import festival
        g = Game("0.2.15"); b = quadrille.build(565)
        for k in ("triple_attack", "chain_combo", "combo_finish"): b["skills"][k] = 10
        if crush: b["skills"]["chain_crush_x"] = 10
        st = quadrille.state(g, b)
        return g, st, festival(g, st, detail=True, target={"el": "neutral"})

    def test_proportions(self):
        """Quadruple (4 x chain_combo) vs Trifecta (3 x 1): the ratio follows the hits, up to charges and a cut last combo."""
        g, st, r = self.run_combo(False); p = r["parts"]
        want = 4 * st["effects"]["chain_combo"] / 3
        self.assertTrue(0.8 * want < p["chain_combo"] / p["triple_attack"] < 1.35 * want)
        self.assertEqual(p["chain_crush"], 0)

    def test_crush_multiplier(self):
        """Chain Crush uses the skill multiplier (tag = the skill), not the proc one, so it stays the size of the other steps."""
        g, st, r = self.run_combo(True); p = r["parts"]
        self.assertGreater(p["chain_crush"], 0)
        self.assertLess(p["chain_crush"], p["combo_finish"])


class TestPatch0215(unittest.TestCase):
    def test_builds(self):
        """0.2.15 numbers (2026-11-30): buffs above the cap grow 5% less."""
        from calc.builds import hp_quadrille
        g = Game("0.2.15")
        self.assertAlmostEqual(quadrille.evaluate(g, 565)["emperiums"], 140.75, delta=0.1)
        self.assertAlmostEqual(hp_quadrille.evaluate(g, 555)["emperiums"], 131.52, delta=0.05)   # 131.46 -> 131.52: Aspersio basic hits are Holy (Judgment)

    def test_overlevel(self):
        """game_data.gd::over_mult: Bash Lv 41 vs 40 = one half step: +5% of base before, +10% in 0.2.13+."""
        from calc.engine.stats import skill_value as sv
        for v, step in (("0.2.10", 0.05), ("0.2.15", 0.10)):
            g = Game(v); base = sv(g, "bash", "damage", 5)
            self.assertAlmostEqual((sv(g, "bash", "damage", 41) - sv(g, "bash", "damage", 40)) / base, step, places=6)

    def test_skill_dmg(self):
        """skill_dmg_amp: full up to +100%, half above (patch notes: +40% x1.4, +200% x2.5, +500% x4.0)."""
        from calc.engine.stats import skill_dmg_amp
        g = Game("0.2.15")
        for sd, x in ((0.4, 1.4), (2.0, 2.5), (5.0, 4.0)): self.assertAlmostEqual(skill_dmg_amp(g, sd), x)
        self.assertAlmostEqual(skill_dmg_amp(Game("0.2.10"), 0.3), 1.15)

    def test_timeline_emperiums(self):
        """DPS meter: the Emperium counter of the last frame counts skills too, like the total."""
        from calc.engine.player import state
        from calc.engine.festival import festival, emperiums
        g = Game("0.2.15"); b = TestCaster().build(["elements"]); st = state(g, b)
        r = festival(g, st, b=b, detail=True, timeline=0.25); last = r["timeline"]["frames"][-1]
        self.assertEqual(last[1], r["emperiums"]); self.assertEqual(r["emperiums"], int(emperiums(g, r["total"])))
        self.assertAlmostEqual(sum(last[2:]) / r["total"], 1.0, places=6)       # one loop: rows add up to the score, skills included


class TestCastTypes(unittest.TestCase):
    """Every class: cast types added 2026-11-30, hand numbers from the game formulas (lone target)."""
    def kit(self, job, skills, gear=None, **stats):
        from calc.engine.player import state, job_path
        g = Game("0.2.15"); base = {k: 20 for k in ("str", "agi", "vit", "int", "dex", "luk")}
        b = dict(job=job_path(g, job), gear=gear or {}, album=[], pet=None, dishes=[], pacts=[], skills=skills, base=base,
                 stats=dict({k: 120 for k in base}, **stats), L=200,
                 acct=dict(path="dark", marks=0, boons=0, gods=[], karma_altars=[], upgrades={}, tower_power=0))
        st = state(g, b); st["weapon_el"] = "neutral"
        return g, b, st

    def hits(self, job, sid, lv, cx=None, **kw):
        from calc.engine.caster import cast_hits
        g, b, st = self.kit(job, {sid: lv}, **kw)
        return g, st, cast_hits(g, st, sid, lv, sid, cx=cx)

    def test_every_class_skill_hits(self):
        """Every damage skill with a rule deals damage in a fight; the only zeros are the two that need distance."""
        from calc.engine.caster import caster, DAMAGE_TYPES
        g = Game("0.2.15"); S = g.G["SKILLS"]
        for cid, c in g.G["CLASSES"].items():
            for br in [k for k in ("job2", "job2_alt") if c.get(k)]:
                t = c[br].get("trans") or {}; jid = t.get("id") or c[br]["id"]
                ids = dict.fromkeys(list(c.get("skills", [])) + list(c[br].get("skills", [])) + list(t.get("skills", [])))
                pas = list(c.get("passives", [])) + list(t.get("passives", []))
                sk = {i: 5 for i in list(ids) + pas if i in S}
                g, b, st = self.kit(jid, sk); p = caster(g, st, b, seed=1)["parts"]
                for i in sk:
                    s = S[i]
                    if "damage" in s and s["type"] in DAMAGE_TYPES and not s.get("combo_only") and not s.get("on_hit") and i not in ("flying_kick", "ruwach"):
                        with self.subTest(cls=jid, skill=i): self.assertGreater(p.get(i, 0), 0)

    def test_asura(self):
        g, st, h = self.hits("champion", "asura_strike", 5, cx={"spheres": lambda t, take: 5})
        self.assertEqual(len(h), 1)
        self.assertAlmostEqual(h[0][1], (520 + 170 * 4) * (0.25 + 0.15 * 5))
        self.assertIsNone(self.hits("champion", "finger_offensive", 5, cx={"spheres": lambda t, take: 0})[2])

    def test_meteor_and_soul(self):
        _, _, h = self.hits("assassin_cross", "meteor_assault_x", 1)
        self.assertEqual([round(x[1], 3) for x in h], [360, 252])
        cx = {"souls": 8}; _, _, h = self.hits("assassin_cross", "soul_breaker_x", 1, cx=cx)
        self.assertEqual((len(h), cx["souls"]), (3 + 8, 3))
        self.assertAlmostEqual(sum(x[1] for x in h), 900 * 3 + 900 * .5 * 8)

    def test_shield_chain(self):
        _, st, h = self.hits("paladin", "shield_chain", 5, gear={"shield": {"id": "shield", "cards": [], "refine": 7, "grade": 0}})
        sm = 1 + 0.1 * 7 + 0.15 * (2 - 1); self.assertEqual(len(h), 4)
        for i, x in enumerate(h): self.assertAlmostEqual(x[1], (64 + 22 * 4) * sm * (1 + 0.15 * i))

    def test_sharp_shooting_falcon(self):
        _, _, h = self.hits("sniper", "sharp_shooting_x", 1)
        self.assertEqual([x[1] for x in h], [610 * 2.5] * 2)                        # SHARP_FOCUS; boss_dmg x2 is applied per hit, by tag (TestUniques.test_boss_dmg_by_tag)
        _, _, h = self.hits("sniper", "falcon_assault_x", 1)
        self.assertEqual([round(x[1], 3) for x in h], [820 * 1.5, 820 * 1.5 * .6, 820 * 1.5 * .6])

    def test_axe_and_charge(self):
        self.assertEqual(len(self.hits("whitesmith", "axe_tornado", 5)[2]), 2)
        self.assertEqual(len(self.hits("whitesmith", "axe_tornado_x", 1)[2]), 10)   # ceil(3.0 / 0.3)
        self.assertAlmostEqual(self.hits("lord_knight", "charge_attack_x", 1)[2][0][1], 512 * (1 + 1.2 / 11))

    def test_lance_and_class_mults(self):
        g, _, st = self.kit("lord_knight", {"peco_riding": 5}, gear={"weapon": {"id": "pike", "cards": [], "refine": 0, "grade": 0}})
        self.assertAlmostEqual(st["lance_mult"], 1.2 * 1.5)
        self.assertEqual(self.kit("whitesmith", {})[2]["job_mult"], 2.0)
        self.assertEqual(self.kit("clown", {})[2]["job_mult"], 1.6)
        self.assertEqual(self.kit("champion", {})[2]["job_mult"], 1.0)

    def test_left_out(self):
        from calc.engine.leftout import left_out
        g, b, st = self.kit("spirit_handler", {"picky_peck": 5, "silvervine_stem_spear": 5}, gear={"soul": {"id": "beelzebub_wing", "cards": []}})
        lo = left_out(g, st, b, ["bash"])
        self.assertNotIn(["skill", "picky_peck"], lo); self.assertNotIn(["skill", "silvervine_stem_spear"], lo)
        self.assertNotIn(["item", "beelzebub_wing"], lo); self.assertIn(["proc", "bash"], lo)      # 2026-12-01: the flies are simulated
        for it, kind in (("mighty_staff", "item"), ("reaper_ledger", "none")):
            g, b, st = self.kit("spirit_handler", {}, gear={"soul": {"id": it, "cards": []}}); self.assertIn([kind, it], left_out(g, st, b))
        self.assertNotIn(["class", "forge"], left_out(*(lambda k: (k[0], k[2], k[1]))(self.kit("whitesmith", {}))))      # forge.py, 2026-12-02
        self.assertNotIn(["class", "charms"], left_out(*(lambda k: (k[0], k[2], k[1]))(self.kit("kagerou", {}))))           # no ninjutsu, no charm
        self.assertNotIn(["class", "charms"], left_out(*(lambda k: (k[0], k[2], k[1]))(self.kit("kagerou", {"flaming_petals": 5}))))   # simulated 2026-12-08

    def test_animals(self):
        """doram.gd: Arclouse EX fan and return; Pickies: count + summon_count, SUMMON_POWER, MAX_PETS and merging, summon multipliers."""
        from calc.engine.caster import caster, cast_hits
        g, b, st = self.kit("spirit_handler", {"arclouse_dash_x": 1})
        h = cast_hits(g, st, "arclouse_dash_x", 1, "arclouse_dash_x")
        self.assertEqual(len(h), 12)                                      # 6 dashes, each hits out and back (the fan is wider than it needs)
        self.assertAlmostEqual(h[0][1], 138 * st["move_share"])
        got = []
        g, b, st = self.kit("spirit_handler", {"picky_peck_x": 1, "spirit_of_life": 5})
        cast_hits(g, st, "picky_peck_x", 1, "picky_peck_x", cx={"spawn": lambda *a: got.append(a)})
        self.assertEqual(len(got), 6 + 4)                                 # count 6 + Spirit of Life 1 + 0.75 x 4
        self.assertAlmostEqual(got[0][4], 96.7 * (1 + 0.1 + 0.05 * 4) * 1.5)
        # doram.gd::summon_hits = (speed x SUMMON_ASPD_MIN) ^ SUMMON_HITS_POW, attack interval floor SUMMON_ASPD_MIN
        bare = (200 - float(g.G["CLASSES"]["doram"]["basic"]["aspd"])) * 0.02; spd = bare / (st["delay"] / max(1, st["flow"]))
        self.assertAlmostEqual(st["summon_hits"], max(1.0, (spd * 0.6)) ** 0.75)
        self.assertGreater(caster(g, st, b, seed=0)["parts"]["picky_peck_x"], 0)

    def fest(self, st, g, **kw):
        from calc.engine.festival import festival
        return festival(g, st, detail=True, target={"el": "neutral"}, touch=False, **kw)["parts"]

    def test_mirror_shadows(self):
        """Mirror Image EX lv 1: 5 shadows x SHADOW_STRIKE 0.2 = the basic damage once more."""
        g, b, st = self.kit("kagerou", {"mirror_image_x": 1}); p = self.fest(st, g)
        self.assertAlmostEqual(st["shadows"], 5 * 0.2)
        self.assertAlmostEqual(p["mirror_image_x"] / p["basic"], 1.0, delta=0.12)      # pooled per swing, power shares aside

    def test_two_hand(self):
        g, b, st = self.kit("lord_knight", {"two_hand_mastery": 5}, gear={"weapon": {"id": "katzbalger", "cards": [], "refine": 0, "grade": 0}})
        self.assertAlmostEqual(st["th_share"], 0.7); self.assertGreater(self.fest(st, g)["two_hand_mastery"], 0)

    def test_martyr(self):
        """While it lasts the basic hit is max(basic, HP x pct) x armor x V2_MARTYR_DMG."""
        g, b, st = self.kit("paladin", {"martyrs_reckoning_x": 1}, vit=150); m = st["martyr"]
        self.assertAlmostEqual(m["base"], st["max_hp"] * (0.26 + st["armor"] * 0.003))
        self.assertAlmostEqual(m["mult"], (1 + 0.015 * st["armor"]) * 2)
        with_ = self.fest(st, g)["basic"]; st["martyr"] = None; without = self.fest(st, g)["basic"]
        up = m["dur"] / m["per"]; ratio = max(1, m["base"] / st["basic_atk"] / st["vs_core"]) * m["mult"]
        self.assertAlmostEqual(with_ / without, 1 - up + up * ratio, delta=0.15 * ratio)

    def test_fury(self):
        g, b, st = self.kit("champion", {"critical_explosion": 5}); f = st["fury"]
        self.assertGreater(f["ratio"], 1); self.assertGreater(f["ki"], 1)
        a = self.fest(st, g)["basic"]; st["fury"] = None; c = self.fest(st, g)["basic"]
        self.assertAlmostEqual(a / c, 1 + (f["ratio"] * f["ki"] - 1) * f["dur"] / f["per"], delta=0.1 * f["ratio"])

    def test_plants_blitz_counter_preserve(self):
        from calc.engine.caster import caster
        g, b, st = self.kit("creator", {"bio_cannibalize_x": 1}); self.assertGreater(caster(g, st, b, seed=0)["parts"]["bio_cannibalize_x"], 0)
        g, b, st = self.kit("sniper", {"blitz_beat": 5}); self.assertGreater(caster(g, st, b, seed=0)["parts"]["blitz_beat"], 0)
        g, b, st = self.kit("lord_knight", {"auto_counter": 5}); self.assertGreater(caster(g, st, b, seed=0)["parts"]["auto_counter"], 0)
        g, b, st = self.kit("stalker", {"preserve": 5, "bash": 5}); b["plag"] = ["bash"]
        from calc.engine.player import state
        st = state(g, b); st["weapon_el"] = "neutral"
        self.assertTrue(st["rogue_copy"]); self.assertGreater(caster(g, st, b, seed=0)["parts"].get("proc:bash", 0), 0)

    def test_infiltrator(self):
        """Infiltrator: 8 cuts (2 per Sonic Blow) burst the target's poison, in the same pool the basic hits poison."""
        g, b, st = self.kit("assassin_cross", {"sonic_blow_x": 1, "enchant_poison": 5}, gear={"weapon": {"id": "infiltrator", "cards": [], "refine": 0, "grade": 0}})
        p = self.fest(st, g, b=b); self.assertGreater(p["u_sonic"], 0)
        b["gear"] = {}; from calc.engine.player import state
        self.assertNotIn("u_sonic", self.fest(dict(state(g, b), weapon_el="neutral"), g, b=b))

    def test_envenom_ex_burst(self):
        """skills.gd::_melee_arc: every Envenom EX cast (not its procs) bursts the poison already on the target, in the shared pool."""
        g, b, st = self.kit("assassin_cross", {"envenom_x": 1, "enchant_poison": 5})
        with_ = self.fest(st, g, b=b)["poison"]
        old = g.G["SKILLS"]["envenom_x"].pop("poison_burst"); without = self.fest(st, g, b=b)["poison"]
        g.G["SKILLS"]["envenom_x"]["poison_burst"] = old
        self.assertGreater(with_, without)

    def test_sheet_hp(self):
        """Max HP from the game's sheet becomes flat extra HP: the total matches and the flat part alone gives it back."""
        from calc.engine.player import state
        g, b, st = self.kit("paladin", {"grand_cross_x": 5}); hp0 = st["max_hp"]
        b["hp_sheet"] = hp0 * 6; s2 = state(g, b); self.assertAlmostEqual(s2["max_hp"], hp0 * 6, delta=1)
        b["hp_sheet"] = 0; b["stew_hp"] = s2["hp_extra"]; self.assertAlmostEqual(state(g, b)["max_hp"], hp0 * 6, delta=1)
        self.assertGreater(s2["skill_mult_for"]("grand_cross_x"), st["skill_mult_for"]("grand_cross_x"))


class TestOneTarget(unittest.TestCase):
    """engine/target.py: the fight has one target. Hand numbers from main.gd::damage_enemy / dots.gd (0.2.15)."""
    def tg(self, tel="neutral", hp=1e30, grow=1.0, **kv):
        from calc.engine.target import Target
        g, b, st = TestCastTypes().kit("champion", {})
        fx = kv.pop("effects", {}); st = dict(st, **kv); st["effects"] = dict(st["effects"], **fx)
        return g, st, Target(g, st, hp, grow, tel)

    def test_lex_is_spent_by_the_first_skill_hit(self):
        """Basic hits and DoTs keep the mark; the first skill hit takes x lex_mult and spends it; the extra goes to the lex row."""
        _, _, t = self.tg(); t.lex = 5.0; t.lex_mult = 3.0
        for row, src in (("basic", "basic"), ("burn", "dot"), ("bash", "skill"), ("bash", "skill")): t.hit(1, 100, "neutral", row, src)
        self.assertAlmostEqual(t.parts["basic"], 100); self.assertAlmostEqual(t.parts["burn"], 100)
        self.assertAlmostEqual(t.parts["bash"], 200); self.assertAlmostEqual(t.parts["lex"], 200)

    def test_judgment_on_any_holy_hit(self):
        """+JUDGMENT_PER per mark on holy hits; 2 marks per second at most; gone JUDGMENT_FADE s after the last holy hit."""
        g, _, t = self.tg(judgment=10); per = g.K["JUDGMENT_PER"]
        for now in (0.0, 0.1, 0.6): t.hit(now, 100, "holy", "grand_cross", "skill")       # marks after: 1, 1 (too soon), 2
        self.assertEqual(t.judg, 2); self.assertAlmostEqual(t.parts["grand_cross"] / t.el("holy"), 100 * (1 + (1 + per) + (1 + per)))
        self.assertAlmostEqual(t.hit(0.7, 100, "fire", "x", "skill"), 100 * t.el("fire"))
        self.assertAlmostEqual(t.hit(0.6 + g.K["JUDGMENT_FADE"], 100, "holy", "y", "skill"), 100 * t.el("holy"))

    def test_acid_frail_is_one_value(self):
        """Meltdown 0.10 over a pet frail 0.15: max, not product; undead takes Signum x SIGNUM_UNDEAD."""
        _, _, t = self.tg(); t.acid_on(0, 0.15, 4); t.acid_on(1, 0.10, 3)
        self.assertAlmostEqual(t.situ(2), 1.15); self.assertEqual(t.situ(4.5), 1.0)
        g, _, t = self.tg(tel="undead", signum=0.2); t.sig_on = True; self.assertAlmostEqual(t.situ(0), 1 + 0.2 * g.K["SIGNUM_UNDEAD"])

    def test_emperium_break_resets(self):
        """Overkill is lost, the next Emperium has HP x grow and none of the old one's marks, poison, blood, fire or Coma."""
        _, _, t = self.tg(hp=1000.0, grow=1.4); t.poison_on(0, 10, 1.0, 6, 3); t.bleed_on(0, 10, 2, 1.0); t.burn_on(0, 50, 4, "burn", 1.0, lambda: 1.0)
        t.lex = t.coma_until = t.web_until = t.bmark_until = 9; t.judg = 3; t.acid_on(0, .5, 9); t.bmark = "stone"
        t.hit(1, 1e9, "neutral", "bash", "skill"); self.assertFalse(t.alive); self.assertAlmostEqual(sum(t.parts.values()), 1000); self.assertEqual(t.total(), 1000)
        self.assertEqual(t.hit(1, 5, "neutral", "bash", "skill"), 0); t.spawn(1.02)
        self.assertAlmostEqual(t.hp, 1400); self.assertEqual((t.poison, t.bstk, t.f_pool, t.lex, t.judg, t.situ(1.1)), (0, 0, 0, 0, 0, 1.0))
        self.assertIsNone(t.next_dot()); self.assertAlmostEqual(t.hit(1.1, 100, "fire", "x", "skill"), 100 * t.el("fire"))

    def test_bleed_pool_belongs_to_the_last_cut(self):
        """dots.gd::bleed_on / burst: every cut adds to one pool, the burst uses the last cut's tag (row and multiplier)."""
        g, st, t = self.tg(critf=1.0); K = g.K
        for _ in range(t.b_at - 1): t.bleed_on(0, 10, 1, 1.0)
        self.assertFalse(t.bleed_full()); t.bleed_on(0, 10, 1, 7.0, "bleed:bash"); self.assertTrue(t.bleed_full()); t.burst(0)
        want = 10 * t.b_at * K["BLEED_STORE"] * t.b_pow * K["BLEED_BURST_MULT"] * t.b_dmg * 7 * t.nc
        self.assertAlmostEqual(t.parts["bleed:bash"] / want, 1.0); self.assertNotIn("bleed", t.parts)

    def test_burn_main_and_rest(self):
        """dots.gd::burn_on: the biggest ignition keeps the main tag; the rest of the pool burns under the other tag's multiplier."""
        g, st, t = self.tg(); one = lambda: 0.0
        t.burn_on(0, 100, 4, "burn", 2.0, one); t.burn_on(0.1, 300, 4, "burn:fire_bolt", 5.0, one)
        self.assertEqual((t.f_main[0], t.f_rest[0]), ("burn:fire_bolt", "burn")); t.run_dot((0.5, 1))
        self.assertAlmostEqual(t.parts["burn:fire_bolt"] / t.parts["burn"], 300 * 5 / (100 * 2))

    def test_coma_doubles_everything(self):
        _, _, t = self.tg(); t.coma_until = 4
        self.assertAlmostEqual(t.hit(1, 100, "neutral", "basic", "basic"), 200); self.assertAlmostEqual(t.parts["u_coma"], 100)

    def test_martyr_dot_share(self):
        """main.gd: base = martyr, again = 1.0: the hit loses vs_boss/Doom/vs_mvp, the DoT base does not divide by them.
        So with more vs_boss the martyr hit stays the same and the bleeding grows in proportion."""
        from calc.engine.festival import festival
        g, b, st = TestCastTypes().kit("paladin", {"martyrs_reckoning_x": 1}, vit=200); st["bleed_hit"] = 1.0
        st["martyr"] = dict(st["martyr"], base=st["basic_atk"] * 1e4, dur=1e9, per=1e10)      # the martyr hit always wins

        def go(vs):
            z = dict(st, vs=st["vs"] / st["vs_core"] * vs, vs_core=vs)
            return festival(g, z, detail=True, touch=False, target={"el": "neutral"})["parts"]
        p1, p3 = go(1.0), go(3.0)
        self.assertAlmostEqual(p3["basic"] / p1["basic"], 1.0, places=6); self.assertAlmostEqual(p3["bleed"] / p1["bleed"], 3.0, places=6)

    def test_lower_face_slots(self):
        """tower_run.gd::_face_drop: a non-legendary face drops with 3 slots, so a Pipe gives 3% x 2 to all stats and can hold a trait
        (export JSDEQ89C: +6% to every attribute, Huntress +10%... on it); legendary ones keep 0."""
        from calc import web
        from calc.engine.gear import item_mods
        g = Game("0.2.15"); web.ITEMS.update(g.G["ITEMS"])
        self.assertAlmostEqual(item_mods(g, web._item({}, {"id": "pipe"}))["all_pct"], 0.06)
        self.assertEqual(web._item({}, {"id": "angel_kiss"})["slots"], 0)

    def test_every_class_fights_in_one_loop(self):
        """web.simulate's fight for every class and version: the rows add up to the score."""
        from calc import web
        skl = {"bash": 5, "fire_bolt": 5, "cold_bolt": 5, "envenom": 3, "signum_crucis": 5}
        for c in json.load(open(os.path.join(MODEL, "site", "planner", "data.json"), encoding="utf-8"))["classes"]:
            for v in ("0.2.7", "0.2.10", "0.2.15"):
                try: web.job_path(web.game(v), c["id"], True)
                except KeyError: continue
                r = json.loads(web.simulate(json.dumps({"cls": c["id"], "reborn": True, "gear": {}, "lv": 100, "run": {"str": 30}, "skl": skl}), "{}", v))
                with self.subTest(cls=c["id"], v=v):
                    self.assertTrue(r["ok"], r.get("trace")); self.assertAlmostEqual(sum(r["parts"].values()) / max(1e-9, r["total"]), 1.0, places=6)


class TestUniques(unittest.TestCase):
    """engine/uniques.py: u_* and lg_* powers on a lone Emperium, hand numbers from uniques.gd / legends.gd / skills.gd (0.2.15)."""
    def rig(self, job="lord_knight", skills=None, fx=None, hp=1e30, **kv):
        from calc.engine.caster import Caster
        from calc.engine.target import Target
        g, b, st = TestCastTypes().kit(job, skills or {}, **kv)
        st["effects"] = dict(st["effects"], **(fx or {}))
        tg = Target(g, st, hp, 1.4); cs = Caster(g, st, b, tg, 60.0, seed=1)
        return g, st, tg, cs

    def run_to(self, cs, T):
        while cs.next() is not None and cs.next() <= T: cs.step()

    def full(self, st):                      # everything of a hit but base, kind multiplier and target
        return st["vs"] * st["dmg_mult"] * st["critf"] * st["job_mult"]

    def auto(self, g, st, magic=False):      # main.gd::damage_enemy, AUTOCAST_TAGS
        from calc.engine.stats import proc_level_mult
        return (st["proc_mult"] + (g.K["STR_DMG"] * max(0, st["eff"]["int"] - st["eff"]["str"]) if magic else 0)) * proc_level_mult(g, st["L"])

    def test_scythe(self):
        """Every 7 blows 20 x 7 (basic, shadow); the Emperium gives 4 souls (+4% each); with 20 the next one is three cuts x2, 0.22 s apart."""
        g, st, tg, cs = self.rig(fx={"u_scythe": 7.0})
        one = 140 * self.auto(g, st) * self.full(st) * tg.el("shadow")
        for i in range(7): cs.ublow(0.1)
        self.assertAlmostEqual(tg.parts["u_scythe"] / one, 1.0)
        for i in range(28): cs.ublow(0.2)
        self.assertAlmostEqual(tg.parts["u_scythe"] / one, 1 + 1.16 + 1.32 + 1.48 + 1.64, places=6); self.assertEqual(cs.uq.souls, 20)
        for i in range(7): cs.ublow(0.3)
        self.run_to(cs, 1.0); self.assertAlmostEqual(tg.parts["u_scythe"] / one, 6.6 + 3 * 1.8 * 2, places=6); self.assertEqual(cs.uq.souls, 0)

    def test_quake(self):
        """Every 6 blows 20 x 3.5 earth + 4 fissures of 20 x 2.5; the 5th is x4 with 8 lava fissures x2 (fire) that ignite."""
        g, st, tg, cs = self.rig("whitesmith", fx={"u_quake": 6.0}); k = self.auto(g, st) * self.full(st); cs.uq.sam = 1.0      # area x1: with a big area the lava starts beyond the target
        for i in range(6): cs.ublow(0.0)
        self.run_to(cs, 0.5); n = tg.parts["u_quake"] / k - 70 * tg.el("earth")
        self.assertAlmostEqual(n / (50 * tg.el("earth")), round(n / (50 * tg.el("earth"))), places=6)      # whole fissures, at most 4
        self.assertTrue(0 <= n <= 200.01 * tg.el("earth")); self.assertEqual(tg.f_pool, 0)
        for i in range(24): cs.ublow(1.0)
        self.run_to(cs, 2.0); self.assertIn("burn:u_quake", (tg.f_main[0],)); self.assertEqual(cs.uq.rage, 0)

    def test_moon_and_orc(self):
        """Moonlight Dagger: 20 x 6 holy at 35% per blow, with the INT part; Orc Hero Helm: one enemy around = +8% on direct hits."""
        g, st, tg, cs = self.rig("assassin_cross", fx={"u_moon": 1.0, "u_orc": 0.08}, int=300)
        cs.ublow(0.0); self.assertAlmostEqual(tg.parts["u_moon"] / (120 * 1.08 * self.auto(g, st, True) * self.full(st) * tg.el("holy")), 1.0)
        self.assertAlmostEqual(cs.umult(0.0, "basic"), 1.08)

    def test_tiger(self):
        """One Fury per touch, +5% each up to 10, gone 6 s x duration after the last; the 5th gain roars 20 x 15. +35% attack speed."""
        g, st, tg, cs = self.rig(fx={"u_tiger": 1.0})
        for i in range(12): cs.uq.touch(i * 1.5)
        self.assertAlmostEqual(cs.umult(16.6, "x"), 1.5); self.assertAlmostEqual(cs.umult(16.5 + 6 * st["duration_mult"] + .01, "x"), 1.0)
        want = 300 * self.auto(g, st) * self.full(st); self.assertAlmostEqual(tg.parts["u_tiger"] / want, 1.25 + 1.5)
        from calc.engine.player import state
        _, b, s0 = TestCastTypes().kit("lord_knight", {}); b["gear"] = {"shoes": {"id": "tiger_footskin", "cards": [], "refine": 0, "grade": 0}}
        self.assertAlmostEqual(state(g, b)["aspd_bonus"] - s0["aspd_bonus"], 0.35 + float(g.G["ITEMS"]["tiger_footskin"].get("mods", {}).get("aspd", 0)))

    def test_flies_and_gift(self):
        """4 flies sting 20 x 4.5 wind every 0.4 s; Santa's Hat: 3 gifts of 20 x 25 x support every 3 s."""
        from calc.engine.stats import proc_level_mult
        g, st, tg, cs = self.rig(fx={"u_flies": 4.0}); self.run_to(cs, 39.999)
        k = st["basic_mult"] * proc_level_mult(g, 200) * g.K["PROC_DMG"]
        self.assertAlmostEqual(tg.parts["u_flies"] / (4 * 90 * k * self.full(st) * tg.el("wind")), 100, delta=1)
        g, st, tg, cs = self.rig("high_priest", fx={"u_gift": 3.0}); self.run_to(cs, 60)
        self.assertAlmostEqual(tg.parts["u_gift"] / (500 * st["support"] * st["skill_mult_max"] * self.full(st) * tg.el("holy")), 60, delta=3)

    def test_owl(self):
        """A basic crit drops a level 5 Jupitel and two more x0.75 on a lone target; crits during the 0.2 s wait add 10% each to the next."""
        g, st, tg, cs = self.rig("sniper", fx={"u_owl": 1.0}, luk=3000); self.assertEqual(st["crit"], 1.0); fx = cs.uq
        fx.after(0.0, "neutral", "basic", "basic", 1.0)
        for i in range(3): fx.after(0.1, "neutral", "basic", "basic", 1.0)
        self.run_to(cs, 1.0); d = (27.6 + 6.9 * 4) * 7 * 2.5
        from calc.engine.stats import proc_level_mult
        k = (st["basic_mult"] + st["proc_int_basic"]) * proc_level_mult(g, 200) * g.K["PROC_DMG"] * float(g.G["PROC_SKILL_DMG"].get("jupitel_thunder", 1.0))
        self.assertAlmostEqual(tg.parts["u_owl"] / (d * k * self.full(st) * tg.el("wind")), 1.0); self.assertEqual(fx.owl_held, 3)
        fx.after(1.0, "neutral", "basic", "basic", 1.0); self.assertEqual(fx.owl_held, 0); self.run_to(cs, 2.0)
        self.assertAlmostEqual(tg.parts["u_owl"] / (d * k * self.full(st) * tg.el("wind")), 2.3)

    def test_queen(self):
        """20 wind charges (one per 0.5 s) -> 12 strikes of 20 x 10 wind, 0.25 s apart; no charge during the storm."""
        g, st, tg, cs = self.rig("professor", fx={"u_queen": 1.0}, int=400)
        for i in range(400): cs.uq.after(i * 0.025, "wind", "x", "skill", 1.0); self.run_to(cs, i * 0.025)
        self.run_to(cs, 20); n = tg.parts["u_queen"] / (200 * self.auto(g, st, True) * self.full(st) * tg.el("wind")); self.assertAlmostEqual(n, 12)

    def test_blood_and_shatter(self):
        """Corrupted Spear: a crit every second at most: 20 x 16 shadow + 6 ticks of 20 x 4. Glacial Heart: 20 x 7 neutral every 2 s at most,
        and its freeze leaves the boss mark for Status Combo."""
        g, st, tg, cs = self.rig(fx={"u_blood": 1.0}, luk=3000); cs.uq.after(0.0, "neutral", "basic", "basic", 1.0)
        for i in range(9): cs.uq.after(0.1 * i, "neutral", "basic", "basic", 1.0)
        self.run_to(cs, 0.95 + 0.05); self.run_to(cs, 4)
        one = st["skill_mult_max"] * self.full(st) * tg.el("shadow")
        self.assertAlmostEqual(tg.parts["u_blood"] / one, 320 + 6 * 80)
        g, st, tg, cs = self.rig(fx={"u_shatter": 1.0})
        for i in range(400): cs.uq.after(i * 0.01, "water", "x", "skill", 1.0); self.run_to(cs, i * 0.01)
        self.run_to(cs, 5); n = tg.parts["u_shatter"] / (140 * st["skill_mult_max"] * self.full(st)); self.assertIn(round(n, 6), (2.0, 3.0))
        self.assertEqual(tg.bmark, "freeze")

    def test_gloom(self):
        """x1.15 on a boss, 6 s of every 15 s, on DoT ticks too (it is in `again`); a new Emperium gets it at the next pulse."""
        g, st, tg, cs = self.rig(fx={"u_gloom": 1.0}); self.run_to(cs, 1.0); self.assertAlmostEqual(tg.situ(1.0), 1.15)
        self.run_to(cs, 10.0); self.assertAlmostEqual(tg.situ(10.0), 1.0); self.run_to(cs, 16.0); self.assertAlmostEqual(tg.situ(16.0), 1.15)

    def test_maya(self):
        """Every 2.5 s an ant bursts (20 x 18) and bites 20 x 9 x SUMMON_POWER every 0.8 s x speed for 18 s; INT, base level and summon boss bonus."""
        from calc.engine.stats import proc_level_mult
        g, st, tg, cs = self.rig(fx={"u_maya": 8.0}); K = g.K
        self.run_to(cs, 60); bites = 60 / 0.8 / st["summon_aspd"] * 18 / 2.5        # upper bound: all ants alive all the time
        k = st["skill_mult_int"] * proc_level_mult(g, 200) * (1 + K["SUMMON_BOSS_DMG"]) * max(1, st["flow"]) ** K["SUMMON_OVERFLOW_POW"] * self.full(st) * tg.el("earth")
        n = (tg.parts["u_maya"] / k - 24 * 360) / (180 * K["SUMMON_POWER"] * st["summon_hits"]); self.assertTrue(0.75 * bites < n < bites, (n, bites))

    def test_bishop(self):
        """Prayer every 3.5 s heals 4% of max HP: the burst is 3 x the heal (+3% per VIT), at least 20 x 6, capped at 20% of max HP."""
        g, st, tg, cs = self.rig("high_priest", fx={"u_bishop": 3.0}); self.run_to(cs, 35)
        real = min(st["max_hp"] * .04 * (1 + g.K["VIT_HEAL"] * st["eff"]["vit"]), st["max_hp"] * .2)
        n = tg.parts["u_bishop"] / (max(real * 3, 120) * st["skill_mult_max"] * self.full(st) * tg.el("holy")); self.assertAlmostEqual(n, 10, delta=1)

    def test_volcano(self):
        """12 casts 0.3 s apart erupt (20 x 30 fire, MAGIC_TAGS: INT) and leave 16 ticks of 20 x 3; for 6 s cooldowns run x1.5."""
        g, st, tg, cs = self.rig("professor", fx={"u_volcano": 12.0}, int=400); uq = cs.uq
        for i in range(12): uq.cast(i * 0.31, "x")
        self.run_to(cs, 20); k = st["skill_mult_int"] * cs.dragon * self.full(st) * tg.el("fire")
        self.assertAlmostEqual(tg.parts["u_volcano"] / k, 600 + 16 * 60); self.assertEqual(tg.f_main[0], "burn:u_volcano")
        t0 = 11 * 0.31; self.assertAlmostEqual(uq.cool(t0, 3.0), 2.0); self.assertAlmostEqual(uq.cool(t0, 12.0), 6 + 3.0); self.assertAlmostEqual(uq.cool(t0 + 7, 3), 3)

    def test_clones(self):
        """Clone Blade: 5 attack skills twice each and Heal (nothing at full HP), one per 1.5 s, then the six at once: 15 casts in 9 s."""
        g, st, tg, cs = self.rig("super_novice", fx={"u_clones": 1.5}); self.run_to(cs, 8.9)
        self.assertEqual(cs.casts["u_clones"], 15)
        self.assertGreater(tg.parts["u_clones"], 0)

    def test_flat_hits(self):
        """Railgun: each swing charges (10 + 15 + ... swings per level), all basic damage is energy, the shot is energy x level and skips every
        multiplier; R when it breaks the Emperium."""
        g, st, tg, cs = self.rig("rebellion", fx={"u_overload": 1.0}, hp=1e4); uq = cs.uq
        for i in range(25): uq.swing(i * 0.2)
        self.assertEqual(uq.stage(), 2); tg.strip = 9.0; tg.strip_until = 99
        uq.energy = 6000.0; uq.after(5.0, "neutral", "basic", "basic", 100.0)               # 6100 x 1.5 = 9150 < 1e4: keeps charging
        self.assertEqual(uq.stage(), 2); uq.after(5.0, "neutral", "basic", "basic", 600.0)  # 6700 x 1.5 = 10050
        self.assertEqual((uq.stage(), uq.energy), (0, 0.0)); self.run_to(cs, 5.0 + g.K["U_OV_WINDUP"])
        self.assertAlmostEqual(tg.parts["u_overload"], 1e4); self.assertFalse(tg.alive)
        g, st, tg, cs = self.rig("rebellion", fx={"u_overload": 1.0}, hp=1e9); cs.uq.energy = 5e4; cs.uq.ov_t = 250.0
        self.assertEqual(cs.uq.stage(), 8); cs.uq.fire(10.0, True); self.run_to(cs, 11); self.assertAlmostEqual(tg.parts["u_overload"], 5e5)

    def test_excalibur(self):
        """One charge per own cast (0.25 s apart at most), the strongest hit of each skill in 0.3 s windows; procs and u_ hits do not count;
        the wave burns for bare energy x 12%."""
        g, st, tg, cs = self.rig("lord_knight", fx={"u_excalibur": 1.0}); uq = cs.uq
        for i in range(5): uq.cast(i * 0.1, "bash")
        self.assertEqual(uq.ov_t, 2)                                     # 0.0 and 0.3 (0.1, 0.2 and 0.4 are within 0.25 s)
        uq.after(1.0, "neutral", "proc:bash", "skill", 1e9); uq.after(1.0, "neutral", "u_blood", "skill", 1e9); self.assertEqual(uq.peaks, {})
        for d in (0, .1, .2): uq.after(1.0 + d, "neutral", "bash", "skill", 1000.0 * st["critf"])
        top = uq.peaks["bash"][1]; self.assertGreaterEqual(top, 900); uq.after(1.4, "neutral", "bash", "skill", 1.0); self.assertAlmostEqual(uq.energy, top)
        uq.ov_t = 9.0; uq.bank(2.0, True); e = uq.energy; uq.fire(2.0, True); self.run_to(cs, 3.0)
        self.assertAlmostEqual(tg.parts["u_excalibur"], e * 1.5); self.assertEqual(tg.f_main[0], "burn:u_excalibur")

    def test_sonic_seal_hit(self):
        """Infiltrator's seal also hits 20 x 15 poison after the poison burst (and without poison)."""
        g, st, tg, cs = self.rig("assassin_cross", {"sonic_blow_x": 1}, fx={"u_sonic": 1.0}); self.run_to(cs, 60)
        n = tg.parts["u_sonic"] / (300 * st["skill_mult_max"] * self.full(st) * tg.el("poison")); self.assertAlmostEqual(n, round(n), places=6); self.assertGreater(n, 1)

    def test_bulwark(self):
        """Imperial Guard: the Emperium's touch gives no charge; idle 1 per 2 s: level 1 (5) each 10 s, 20 x 30 x 1.5 in the core."""
        g, st, tg, cs = self.rig("paladin", fx={"u_bulwark": 1.0}); self.run_to(cs, 60)
        n = tg.parts["u_bulwark"] / (600 * 1.5 * st["skill_mult_max"] * self.full(st)); self.assertIn(round(n, 6), (5.0, 6.0))

    def test_hindsight_is_an_autocast_tag(self):
        """main.gd: kind_mult of AUTOCAST_TAGS overrides the skill's: hindsight (AUTOCAST_INT_TAGS) = skill_mult_int x base level."""
        from calc.engine.stats import proc_level_mult
        g, st, tg, cs = self.rig("professor", {"hindsight": 5}, int=400, str=900); cs.uq.rng.random = lambda: 0.0
        self.assertAlmostEqual(cs.kind("hindsight"), st["skill_mult_int"] * cs.dragon * proc_level_mult(g, 200))

    def test_boss_dmg_by_tag(self):
        """SKILLS[tag].boss_dmg: Sharp Shooting x2 on a boss when the tag is the skill, not on a proc of it."""
        g, st, tg, cs = self.rig("sniper", {"sharp_shooting": 5}); cs.hit(0, 100, "neutral", "sharp_shooting", False); cs.hit(0, 100, "neutral", "proc:sharp_shooting", False)
        self.assertAlmostEqual(tg.parts["sharp_shooting"] / cs.kind("sharp_shooting") / (tg.parts["proc:sharp_shooting"] / cs.kind("proc:sharp_shooting")), 2.0)

    # ---- legendary powers
    def lg(self, job, sid, lv, fx, cx=None, skills=None, tag=None):
        from calc.engine.caster import cast_hits
        g, b, st = TestCastTypes().kit(job, dict(skills or {}, **{sid: lv})); out = []
        for f in ({}, fx):
            z = dict(st, effects=dict(st["effects"], **f)); out.append(cast_hits(g, z, sid, lv, tag or sid, cx=dict(cx or {})))
        return g, st, out[0], out[1]

    def test_lg_double_strafe(self):
        """Ballista: EX has 4 arrows, pierce 2 + 5 bounces on the lone target, x1.18 each; as a proc they fold in one shot and fade x0.85."""
        g, _, h0, h = self.lg("sniper", "double_strafe_x", 1, {"lg_ds": 1.0}); self.assertEqual([x[1] for x in h0], [36.0] * 4)
        self.assertEqual(len(h), 4 * 8); self.assertAlmostEqual(sum(x[1] for x in h), 4 * sum(36 * 1.18 ** j for j in range(8)))
        _, _, _, h = self.lg("sniper", "double_strafe_x", 1, {"lg_ds": 1.0}, tag="proc:double_strafe")
        self.assertAlmostEqual(sum(x[1] for x in h), sum(36 * 4 * 0.85 ** j for j in range(8)))

    def test_lg_backstab(self):
        """Ginnungagap: 5 + level stabs (12 EX), repeats x0.8. Raid follows with the last stab's multiplier."""
        _, _, h0, h = self.lg("stalker", "back_stab", 3, {"lg_backstab": 1.0}); self.assertEqual(len(h), 8); d = h[0][1]
        for i, x in enumerate(h): self.assertAlmostEqual(x[1], d * (1 + .18 * i) * (.8 if i else 1))
        g, st, h0, h = self.lg("stalker", "back_stab", 3, {"lg_backstab": 1.0}, skills={"raid": 5}); r = [x for x in h if x[3][0] == "tag"]
        self.assertEqual((len(r), r[0][3][1]), (1, "raid")); from calc.engine.stats import skill_value
        self.assertAlmostEqual(r[0][1], skill_value(g, "raid", "damage", 5) * (1 + .18 * 7) * .8)

    def test_lg_gungnir_grenades_mirror(self):
        g, _, h0, h = self.lg("lord_knight", "spear_boomerang", 5, {"lg_gungnir": 1.0}); self.assertAlmostEqual(sum(x[1] for x in h) / sum(x[1] for x in h0), 3.5 / 2)
        g, _, h0, h = self.lg("lord_knight", "spiral_pierce", 5, {"lg_gungnir": 1.0}); self.assertAlmostEqual(h[0][1], (81 + 24 * 4) * 1.5); self.assertEqual(h[0][3], ("gungnir", "spiral_pierce"))
        g, _, h0, h = self.lg("rebellion", "desperado", 5, {"lg_grenades": 1.0}); self.assertAlmostEqual(h[1][1] / h[0][1], 1.2); self.assertEqual(h[1][2], "fire")
        g, st, h0, h = self.lg("kagerou", "throw_shuriken", 1, {"lg_mirror": 1.0}, skills={"mirror_image_x": 1})
        self.assertAlmostEqual(sum(x[1] for x in h) - sum(x[1] for x in h0), 5 * 0.6 * 2 * h0[0][1])

    def test_lg_rudra(self):
        """Arrow Shower: max_hits 2 per rain on one target; Rudra Bow: three rains, Holy with a neutral arrow."""
        g, _, h0, h = self.lg("sniper", "arrow_shower", 5, {"lg_rudra": 1.0}); self.assertEqual((len(h0), len(h)), (2, 6))
        self.assertEqual({x[2] for x in h}, {"holy"}); self.assertAlmostEqual(h[0][1], 17 + 6 * 4)

    def test_lg_doram(self):
        """Leaf Talisman: 6 ticks of 10% earth per meteor; Magic Foxtail: a Catnip Meteor per spear, 0.9 s apart at most."""
        g, st, h0, h = self.lg("spirit_handler", "catnip_meteor", 5, {"lg_catnip_powder": 1.0}); self.assertEqual(len(h) - len(h0), 6); self.assertAlmostEqual(h[1][1], h[0][1] * .1)
        g, st, h0, h = self.lg("spirit_handler", "silvervine_stem_spear", 5, {"lg_spear_meteor": 1.0}, skills={"catnip_meteor": 5})
        self.assertAlmostEqual(h[1][1], 70 + 18 * 4); self.assertEqual(h[1][3][:2], ("tag", "catnip_meteor"))

    def test_lg_marks(self):
        """Crimson Bolt: x1.35 on everything for 8 s after a Tracking hit, gone with the Emperium. Mysteltainn: Bash x (1 + sqrt(kills / 300)),
        one kill per Emperium broken by Bash. Chained Souls: x1.3 of the spirits on a bound target."""
        g, st, tg, cs = self.rig("rebellion", {"tracking": 1}, fx={"lg_track": 0.35}); cs.uq.after(1.0, "neutral", "tracking", "skill", 1.0)
        self.assertAlmostEqual(cs.umult(8.9, "basic"), 1.35); self.assertAlmostEqual(cs.umult(9.1, "basic"), 1.0); tg.spawn(2.0); self.assertAlmostEqual(cs.umult(2.1, "basic"), 1.0)
        g, st, tg, cs = self.rig("lord_knight", {"bash": 1}, fx={"lg_bash": 1.0}, hp=1.0); cs.uq.bash_n = 299
        cs.hit(0, 1e6, "neutral", "bash", False); self.assertAlmostEqual(cs.umult(1, "proc:bash"), 2.0); self.assertAlmostEqual(cs.umult(1, "basic"), 1.0)
        g, st, tg, cs = self.rig("soul_linker", {"eswoo": 1}, fx={"lg_soul_chain": 0.3}); tg.bound_until = 4
        self.assertAlmostEqual(cs.umult(1, "esma_x"), 1.3); self.assertAlmostEqual(cs.umult(1, "basic"), 1.0); self.assertAlmostEqual(cs.umult(5, "esma_x"), 1.0)

    def test_lg_quake(self):
        """Encyclopedia: Earth Spike and Heaven's Drive hit again 0.5 s later for 60% (not as a proc, and the echo does not echo)."""
        g, st, tg, cs = self.rig("professor", {"earth_spike": 1}, fx={"lg_quake": 1.0}); cs.hit(0, 100, "earth", "earth_spike", True); a = tg.parts["earth_spike"]
        cs.hit(0, 100, "earth", "proc:earth_spike", True); p = tg.parts["proc:earth_spike"]; before = tg.parts["earth_spike"]
        echo = [x for x in (cs.next(),)]; own = self.rig("professor", {"earth_spike": 1})[3]
        self.assertAlmostEqual(before, a); cs2_total = None
        g, st, tg, cs = self.rig("professor", {}, fx={"lg_quake": 1.0}); cs.hit(0, 100, "earth", "earth_spike", True); a = tg.parts["earth_spike"]; self.run_to(cs, 3)
        self.assertAlmostEqual(tg.parts["earth_spike"] / a, 1.6)

    def test_lg_berserk(self):
        """Berserk Knuckle: +5% per combo hit on the combo, up to x2 (20 hits)."""
        from calc.engine.festival import festival
        g, b, st = TestCastTypes().kit("champion", {"triple_attack": 5, "chain_combo": 5, "combo_finish": 5}); r = {}
        for k in ({}, {"lg_berserk": 1.0}):
            z = dict(st, effects=dict(st["effects"], triple=99.0, **k)); r[len(k)] = festival(g, z, detail=True, touch=False, target={"el": "neutral"})["parts"]
        self.assertAlmostEqual(r[1]["chain_combo"] / r[0]["chain_combo"], 2.0, delta=0.06); self.assertAlmostEqual(r[1]["basic"], r[0]["basic"])

    def test_lg_double_attack_chain(self):
        """Sucsamad: each extra hit has 35% to bring another, up to 9; a guaranteed double = 1 + .35 + .35^2 + ..."""
        from calc.engine.uniques import double_hits
        g = Game("0.2.15"); self.assertAlmostEqual(double_hits(g, {"double": 1.0, "lg_chain_double": .35}), sum(.35 ** k for k in range(9)))
        self.assertAlmostEqual(double_hits(g, {"double": .15, "lg_chain_double": .35}), .15 * sum(.35 ** k for k in range(9))); self.assertEqual(double_hits(g, {"double": .3}), .3)

    def test_zeny(self):
        """The Festival starts with no run zeny: a skill with a cost hits x0.85; Golden Axe pays nothing and uses the bank (100k x1.5, 1M x2), and
        Mammonite EX adds its own bank power."""
        from calc.engine.uniques import zeny_mult, bank_mult
        g, b, st = TestCastTypes().kit("whitesmith", {"mammonite": 5, "mammonite_x": 1}); self.assertAlmostEqual(bank_mult(g, 1e5), 1.5); self.assertAlmostEqual(bank_mult(g, 1e6), 2.0)
        self.assertAlmostEqual(zeny_mult(g, st, "mammonite", 5), 0.85); self.assertAlmostEqual(zeny_mult(g, dict(st, bank=1e6), "mammonite_x", 1), 0.85 * 2)
        gold = dict(st, bank=1e6, effects=dict(st["effects"], lg_mammon=1.0)); self.assertAlmostEqual(zeny_mult(g, gold, "mammonite", 5), 2.0); self.assertAlmostEqual(zeny_mult(g, gold, "mammonite_x", 1), 4.0)

    def test_lg_strip_arrow_and_loot(self):
        """Roguemaster's Bow: each Double Strafe arrow strips (boss: half the time) before it hits, a fresh strip gives one Drop charge;
        Drop: +4% per charge on everything (DoTs too) for a Stalker, and +30% per charge on Double Strafe."""
        g, st, tg, cs = self.rig("stalker", {"double_strafe": 5}, fx={"lg_strip_arrow": 1.0}); cs.hit(0, 100, "neutral", "double_strafe", False); a = tg.parts["double_strafe"]
        tg.loot_add(0, 3, 15, 8.0); cs.hit(0, 100, "neutral", "double_strafe", False); self.assertAlmostEqual(tg.parts["double_strafe"] / a, 1 + 1.12 * 1.9)
        self.assertAlmostEqual(tg.situ(1), 1.12); self.assertAlmostEqual(tg.situ(9), 1.0)
        g, st, tg, cs = self.rig("stalker", {"double_strafe": 5}, fx={"lg_strip_arrow": 1.0}); self.run_to(cs, 0.3)
        self.assertEqual(tg.loot_n, 1); self.assertAlmostEqual(tg.strip, 0.15 + .015 * 4)

    def test_lg_asura_haste_and_cosmos(self):
        """Hurricane Fury: Asura ignores the soft haste cap, down to 1 s. Star of Blessing: Union x3 time, then half the cooldown from its end."""
        g, st, tg, cs = self.rig("champion", {"asura_strike": 5}, fx={"lg_asura_haste": 1.0}, dex=900); K = g.K
        base = 1.0; from calc.engine.stats import skill_value; base = skill_value(g, "asura_strike", "cooldown", 5)
        h = K["DEX_HASTE"] * st["eff"]["dex"] + K["AGI_SKILL_HASTE"] * st["eff"]["agi"]; self.assertAlmostEqual(cs.cdf["asura_strike"], max(1.0, base / (1 + h)))
        from calc.engine.player import state
        g, b, st = TestCastTypes().kit("star_gladiator", {"union": 5}); b["gear"] = {"acc1": {"id": "star_blessing", "cards": [], "refine": 0, "grade": 0}}; s2 = state(g, b)
        d = (9 + 4) * s2["duration_mult"] ** 2 * 3; self.assertAlmostEqual(s2["union_up"], d / (d + (34 - 8) * s2["cd_mult"]() * .5), places=3)

    def test_nothing_missing_is_silent(self):
        """Every u_/lg_ effect of the game is either simulated, declared as giving nothing on the Emperium, or in the red box."""
        from calc.engine import leftout as L
        g = Game("0.2.15"); fx = {k for d in g.G["ITEMS"].values() for k in (d.get("effects") or {}) if k.startswith(("u_", "lg_"))}
        self.assertEqual(fx - L.HANDLED_FX - L.NONE_FX - L.NO_DAMAGE_FX, {"lg_firewall", "lg_molten"})


class TestPowerDurations(unittest.TestCase):
    """Player.add_power multiplies by duration_mult what skills.gd v("duration") already multiplied (0.2.8 to 0.2.15)."""
    def test_cycle(self):
        """Critical Explosion 5: 8 + 0.5 x 4 = 10 s x dm x dm; Martyr's Reckoning EX 9 s; recast when it ends and the cooldown is over."""
        g, b, st = TestCastTypes().kit("champion", {"critical_explosion": 5}); dm = st["duration_mult"]; self.assertGreater(dm, 1.05)
        d, per, up = st["cycle"]("critical_explosion"); self.assertAlmostEqual(d, 10 * dm * dm)
        self.assertAlmostEqual(per, max(d, (20 - 4) * st["cd_mult"]())); self.assertAlmostEqual(up, min(1, d / per)); self.assertAlmostEqual(st["fury"]["dur"], d)
        g, b, st = TestCastTypes().kit("paladin", {"martyrs_reckoning_x": 1}); self.assertAlmostEqual(st["martyr"]["dur"], 9 * st["duration_mult"] ** 2)

    def test_steel_body_uptime(self):
        """Steel Body is a power: its proc bonus and +1 when-hit chance count for the time it is up."""
        from calc.engine.player import state
        g, b, st = TestCastTypes().kit("champion", {"steel_body": 1}); self.assertAlmostEqual(st["steel"], 0.05)      # 6 s x dm x dm covers the cooldown
        sk = g.G["SKILLS"]["steel_body"]; sk["cooldown"] = 400.0; st = state(g, b); d, per, up = st["cycle"]("steel_body"); self.assertLess(up, 1)
        self.assertAlmostEqual(st["steel"], 0.05 * up); self.assertAlmostEqual(st["hit_mult"], 1 + up)

    def test_pet_power(self):
        """main.gd::_pet_skill "power" -> add_power(time): x duration_mult once (Moonlight)."""
        from calc.engine.player import state
        g, b, _ = TestCastTypes().kit("champion", {}); pet = next(k for k, p in g.G["PETS"].items() if (p.get("skill") or {}).get("power") == "pet_moonlight")
        b["pet"] = pet; st = state(g, b); sk = g.G["PETS"][pet]["skill"]
        self.assertAlmostEqual(st["pet_power"]["aspd"], g.G["PET_POWERS"]["pet_moonlight"]["mods"]["aspd"] * min(1, float(sk["time"]) * st["duration_mult"] / float(sk["every"])))

    def test_warmth_and_gospel(self):
        from calc.engine.caster import cast_hits
        for job, sid in (("star_gladiator", "warmth"), ("paladin", "gospel")):
            G = Game("0.2.15").G["SKILLS"]; sid = next((k for k, v in G.items() if v.get("type") == sid), None)
            g, b, st = TestCastTypes().kit(job, {sid: 1}); h = cast_hits(g, st, sid, 1, sid, cx={}); s = g.G["SKILLS"][sid]
            first = 0.1 if s["type"] == "warmth" else 0.3; dur = s["duration"] * st["duration_mult"] ** 2
            self.assertEqual(len(h), math.ceil((dur - first) / float(s["every"]) - 1e-9))

    def test_provoke(self):
        """Provoke on a boss: v("duration") x TAUNT_BOSS on the enemy (x dm once), every hit and DoT x (1 + vuln), gone with the Emperium; EX marks it
        again every 1.5 s; a Paladin's own hits x1.25 on it."""
        g, st, tg, cs = TestUniques().rig("paladin", {"provoke_x": 1}); cs.step()
        self.assertAlmostEqual(tg.taunt_until, 7 * st["duration_mult"] * 0.75); self.assertAlmostEqual(tg.taunt_vuln, 0.2)
        self.assertAlmostEqual(tg.hit(0.1, 100, "neutral", "x", "dot"), 120); self.assertAlmostEqual(cs.umult(0.1, "basic"), 1.25)
        tg.spawn(0.5); self.assertAlmostEqual(tg.hit(0.6, 100, "neutral", "x", "dot"), 100); TestUniques().run_to(cs, 1.6); self.assertGreater(tg.taunt_until, 1.5)
        g, st, tg, cs = TestUniques().rig("lord_knight", {"provoke": 1}); cs.step(); self.assertAlmostEqual(tg.taunt_until, 4 * st["duration_mult"] * 0.75); self.assertAlmostEqual(cs.umult(0.1, "basic"), 1.0)


class TestMissingHits(unittest.TestCase):
    """Hits the engine did not count until 2026-12-01 (player.gd::_basic_attack, skills.gd, main.gd 0.2.15)."""
    def st(self, job, skills=None, **kw):
        return TestCastTypes().kit(job, skills or {}, **kw)

    def test_blows(self):
        """Between 1 and MAX_SWING_HITS blows per swing the fraction is a chance."""
        from calc.engine.player import state
        g, b, st = self.st("champion"); seen = False
        for agi in range(20, 900, 10):
            b["stats"]["agi"] = agi; s = state(g, b); n = sum(p for _, p in s["blows"])
            self.assertAlmostEqual(n, min(g.K["MAX_SWING_HITS"], s["flow"])); seen |= 1.1 < n < 1.9
        self.assertTrue(seen)

    def test_fractional_double(self):
        """A 0.3 double chance deals 0.3 of a basic hit on average."""
        from calc.engine.festival import festival
        g, b, st = self.st("champion")
        go = lambda z: festival(g, z, detail=True, touch=False, target={"el": "neutral"})["parts"]["basic"]
        self.assertAlmostEqual(go(dict(st, blows=st["blows"] + [(1.0, 0.3)])) / go(st), 1 + 0.3 / sum(pw * p for pw, p in st["blows"]))

    def test_left_hand(self):
        """A dual class's left weapon hits once per swing with 0.5 + Left Hand Mastery (the KB376VKY export shows "Off-hand 138%" = 1.377 at level 61
        in 0.2.12); Assassin Dagger x1; no left hit with a shield."""
        from calc.engine.stats import skill_value
        sh = lambda i: {"shield": {"id": i, "cards": [], "refine": 0, "grade": 0}}
        st = self.st("assassin_cross", gear=sh("venom_knife"))[2]; self.assertAlmostEqual(st["left"], 0.5); self.assertEqual(st["blows"][-1], (0.5, 1.0))
        self.assertAlmostEqual(self.st("assassin_cross", {"left_hand_mastery": 5}, gear=sh("venom_knife"))[2]["left"], 0.5 + 0.1 + 0.06 * 4)
        self.assertAlmostEqual(self.st("assassin_cross", gear=sh("assassin_dagger"))[2]["left"], 1.0)
        self.assertEqual(self.st("assassin_cross", gear=sh("shield"))[2]["left"], 0.0)
        self.assertAlmostEqual(skill_value(Game("0.2.10"), "left_hand_mastery", "offhand", 61), 1.377)

    def test_ranged(self):
        """Arrows: no double hits and no melee_hits extras; bullets double."""
        import calc.engine.player as P
        real = P.item_fx
        for job, dbl in (("sniper", 0.0), ("rebellion", 0.4), ("champion", 0.4)):
            g, b, _ = self.st(job); up = next(k for k, u in g.G["UPGRADES"].items() if "melee_hits" in (u.get("mods") or {}))
            b["acct"]["upgrades"] = {up: 2}; b["gear"] = {"acc1": {"id": "osiris_ankh", "cards": [], "refine": 0, "grade": 0}}
            P.item_fx = lambda g_, it, w: {"double": 0.4}
            try: st = P.state(g, b)
            finally: P.item_fx = real
            self.assertEqual(st["extra"], 2 if job == "champion" else 0); self.assertAlmostEqual(st["double"], dbl)

    def test_ninja_skills(self):
        """skills.gd v(): thrown skills x (1 + shadows x mult) with Mirror Image EX, fire ninjutsu x (1 + burn_power); not on procs."""
        from calc.engine.caster import cast_hits
        g, b, st = self.st("kagerou", {"throw_shuriken": 1, "mirror_image_x": 1}); h = cast_hits(g, st, "throw_shuriken", 1, "throw_shuriken")
        self.assertEqual(len(h), 2); self.assertAlmostEqual(h[0][1], 18 * (1 + st["shadows"]))
        self.assertAlmostEqual(cast_hits(g, st, "throw_shuriken", 1, "proc:throw_shuriken")[0][1], 18)
        g, b, st = self.st("kagerou", {"flaming_petals": 1}); st["effects"] = dict(st["effects"], burn_power=0.5); h = cast_hits(g, st, "flaming_petals", 1, "flaming_petals")
        self.assertAlmostEqual(h[0][1] / g.G["SKILLS"]["flaming_petals"]["damage"], 1.5); self.assertEqual(len(h), 3)

    def test_projectiles(self):
        """All `count` shots hit a lone target; boomerangs hit again on the way back; Arrow Vulcan grows 8% per arrow and ends x1.5; acid of Acid Terror EX."""
        hits = TestCastTypes().hits
        self.assertEqual(len(hits("sniper", "charge_arrow_x", 1)[2]), 2); self.assertEqual(len(hits("high_priest", "holy_light_x", 1)[2]), 3)
        h = hits("paladin", "shield_boomerang_x", 1)[2]; self.assertEqual(len(h), 4); self.assertEqual(len({round(x[1], 6) for x in h}), 1)
        h = hits("clown", "arrow_vulcan", 1)[2]; self.assertAlmostEqual(sum(x[1] for x in h), 40 * (sum(1 + .08 * i for i in range(8)) + (1 + .08 * 8) * 1.5))
        h = hits("creator", "acid_terror_x", 1)[2]; self.assertEqual(len(h), 4); self.assertEqual(h[0][3][0], "acid")

    def test_ring(self):
        """Shots from 0.75 ahead, TAU / n apart, target at 1.2: 0 is aimed; at 30 degrees the path passes 1.2 sin 30 = 0.60; at 60 (cos x 1.2 < 0.75) the
        nearest point is the start, 1.05 away; at 90 it is 1.42."""
        from calc.engine.caster import ring_hits
        self.assertEqual([ring_hits(12, 0.98), ring_hits(12, 1.06), ring_hits(12, 1.45), ring_hits(1, 0.1)], [3, 5, 7, 1])

    def test_hunt_streak(self):
        """Throw Shuriken EX: +4% per consecutive hit, at most 20 (x1.76); a new Emperium starts again."""
        g, st, tg, cs = TestUniques().rig("kagerou", {"throw_shuriken_x": 1}); out = []
        for i in range(25):
            b = tg.parts.get("throw_shuriken_x", 0); cs.hit(0, 100, "neutral", "throw_shuriken_x", False); out.append(tg.parts["throw_shuriken_x"] - b)
        self.assertAlmostEqual(out[1] / out[0], 1.04); self.assertAlmostEqual(out[24] / out[0], 1 + .04 * 19); cs.on_spawn(1); b = tg.parts["throw_shuriken_x"]
        cs.hit(1, 100, "neutral", "throw_shuriken_x", False); self.assertAlmostEqual(tg.parts["throw_shuriken_x"] - b, out[0], delta=out[0] * 1e-9)

    def test_backstab_crit(self):
        """Back Stab EX: stab k (up to 7) crits 10 points more per k, for x1.12^k more."""
        from calc.engine.caster import cast_hits
        g, b, st = self.st("stalker", {"back_stab_x": 1})
        h = cast_hits(g, st, "back_stab_x", 1, "back_stab_x"); self.assertEqual([x[3][1] for x in h], [min(i, 7) for i in range(len(h))])
        c = min(1, st["crit"] + .3); cd = st["crit_dmg"]; lethal = 1 + g.K["LETHAL_CRIT_CHANCE"] * (g.K["LETHAL_CRIT_BONUS"] - 1) if cd >= g.K["LETHAL_CRIT_AT"] else 1
        ul = g.K["ULTRA_CRIT_BONUS"] if cd >= g.K["ULTRA_CRIT_AT"] else 1
        self.assertAlmostEqual(st["critf_at"](.3, 1.12 ** 3), (1 - c) + c * cd * 1.12 ** 3 * ul * lethal)
        g, st, tg, cs = TestUniques().rig("stalker", {"back_stab_x": 1}); cs.hit(0, 100, "neutral", "back_stab_x", False); a = tg.parts["back_stab_x"]
        cs.hit(0, 100, "neutral", "back_stab_x", False, crit_k=3); self.assertAlmostEqual((tg.parts["back_stab_x"] - a) / a, st["critf_at"](.3, 1.12 ** 3) / st["critf"])

    def test_proc_fire_wall(self):
        """At most PROC_ZONE_STACK (2) walls of a proc hit per tick, however many are down; a wall's first tick is its own."""
        from calc.engine.caster import cast_hits
        g, b, st = self.st("champion"); cx = {}; n = [len(cast_hits(g, st, "fire_wall", 1, "proc:fire_wall", cx=cx, t=0.0)) for _ in range(5)]
        self.assertEqual(n[0], n[1]); self.assertEqual(n[2:], [1, 1, 1])
        self.assertLessEqual(abs(n[0] - len(cast_hits(g, st, "fire_wall", 1, "fire_wall", cx={}))), 1)


class TestSongs(unittest.TestCase):
    """Bard / Clown and Dancer / Gypsy: player.gd::_tick_songs, encore.gd, job_engines.gd (0.2.15)."""
    GY = {"musical_strike_x": 1, "dissonance_x": 1, "service_for_you_x": 1, "arrow_vulcan_x": 1, "scream_x": 1}

    def rig(self, sk=None, fx=None, **kv):
        return TestUniques().rig("clown", sk or self.GY, fx, **kv)

    def test_state(self):
        """SONG_ORDER, EX first; the Bis is 0.5 s of every 4 beats of 0.5 s; the dances are own skills; the whip adds 25% per dance to the Bis."""
        g, b, st = TestCastTypes().kit("clown", self.GY); so = st["song"]
        self.assertEqual(so["songs"], ["dissonance_x", "service_for_you_x", "scream_x"]); self.assertEqual((so["every"], so["mult"], so["up"], so["dance"]), (4, 2.0, 0.25, True))
        self.assertIn("scream", st["own_ids"])
        from calc.engine.player import state
        b["gear"] = {"weapon": {"id": "dancer_whip", "cards": [], "refine": 0, "grade": 0}}; self.assertAlmostEqual(state(g, b)["song"]["mult"], 2 + 0.25 * 3)
        g, b, st = TestCastTypes().kit("clown", {"poem_of_bragi": 5}); g2, b2, s2 = TestCastTypes().kit("clown", {}); self.assertFalse(st["song"]["dance"])
        self.assertAlmostEqual(st["mods"]["haste"] - s2["mods"].get("haste", 0), (0.08 + 0.03 * 4) * (1 + g.K["DEX_SUPPORT"] * st["eff"]["dex"]) * 1.25)

    def test_chorus_and_song_dmg(self):
        """Dissonance / Scream: x (1 + song_dmg) x (1 + 40% per other song)."""
        from calc.engine.caster import cast_hits
        g, b, st = TestCastTypes().kit("clown", self.GY); st["effects"] = dict(st["effects"], song_dmg=0.35)
        self.assertAlmostEqual(cast_hits(g, st, "dissonance_x", 1, "dissonance_x")[0][1], 200 * 1.35 * 1.8); self.assertAlmostEqual(cast_hits(g, st, "scream_x", 1, "scream_x")[0][1], 170 * 1.35 * 1.8)

    def test_vulcan(self):
        """Arrow Vulcan: +1 arrow and +40% damage per Bragi / Sunset / Service / Scream playing (at most 2)."""
        from calc.engine.caster import cast_hits
        g, b, st = TestCastTypes().kit("clown", self.GY); h = cast_hits(g, st, "arrow_vulcan_x", 1, "arrow_vulcan_x"); self.assertEqual(len(h), 12)
        self.assertAlmostEqual(sum(x[1] for x in h), 158 * 1.8 * (sum(1 + .1 * i for i in range(11)) + (1 + .1 * 11) * 2))

    def test_notes(self):
        """Musical Strike: a note per hit (0.1 s apart, 5 at most, 6 s) and +30% per song; Dissonance, Scream and Arrow Vulcan +25% per note; Arrow Vulcan
        +25% per song on top; the notes go with the Emperium."""
        g, st, tg, cs = self.rig(); cs.next(); w = cs.umult
        self.assertAlmostEqual(w(0.7, "dissonance_x"), 1.0); self.assertAlmostEqual(w(0.7, "musical_strike_x"), 1.9); self.assertAlmostEqual(w(0.75, "musical_strike_x"), 1.9); self.assertEqual(tg.notes, 1)
        for i in range(9): w(0.9 + i * .11, "musical_strike_x")
        self.assertEqual(tg.notes, 5); self.assertAlmostEqual(w(1.9, "scream_x"), 2.25); self.assertAlmostEqual(w(1.9, "arrow_vulcan_x"), 2.25 * 1.75); self.assertAlmostEqual(w(1.9, "basic"), 1.0)
        tg.spawn(2.0); self.assertAlmostEqual(w(2.1, "scream_x"), 1.0)

    def test_bis(self):
        """First Bis at the 4th beat (1.5 s), 0.5 s long: every hit x2.5; Dissonance, Scream (x2), Musical Strike and Arrow Vulcan are cast again, and a Tarot card."""
        g, st, tg, cs = self.rig(); TestUniques().run_to(cs, 1.49); self.assertFalse(any("Bis" in k for k in cs.casts))
        TestUniques().run_to(cs, 1.51); self.assertEqual({k for k in cs.casts if "Bis" in k}, {x + " (Bis)" for x in ("dissonance_x", "scream_x", "musical_strike_x", "arrow_vulcan_x")})
        self.assertEqual(sum(v for k, v in cs.casts.items() if k.startswith("tarot")) >= 1, True); self.assertAlmostEqual(cs.umult(1.6, "basic"), 2.5); self.assertAlmostEqual(cs.umult(2.01, "basic"), 1.0)
        TestUniques().run_to(cs, 59.9); self.assertEqual(cs.casts["scream_x (Bis)"], 30)

    def test_service_for_you(self):
        """Each beat moves the cooldowns on by relief x support (x2 on the Bis), at most 35% of each cooldown: more casts than without it."""
        a = self.rig()[3]; sk = dict(self.GY); sk.pop("service_for_you_x"); b = self.rig(sk)[3]
        for c in (a, b): TestUniques().run_to(c, 59)
        self.assertGreater(a.casts["arrow_vulcan_x"], b.casts["arrow_vulcan_x"] * 1.05); self.assertLess(a.casts["arrow_vulcan_x"], b.casts["arrow_vulcan_x"] / (1 - 0.35) + 2)

    def test_whip(self):
        """Dancer's Whip: in the Bis, 1 + dances hits drop a step with the hit's own base (neutral, skill multiplier without a skill)."""
        g, st, tg, cs = self.rig(fx={"lg_whip": 1.0}); TestUniques().run_to(cs, 1.501)
        for i in range(9): cs.whip(1.6, 100.0)
        one = 100 * st["skill_mult_max"] * cs.dragon * st["vs"] * st["dmg_mult"] * st["critf"] * st["job_mult"] * 2.5 * (tg.situ(1.6))
        n = tg.parts["lg_dance_step"] / one; self.assertGreater(n, 0); self.assertLessEqual(n, 4 * 100)
        before = tg.parts["lg_dance_step"]; cs.whip(1.6, 100.0); self.assertEqual(tg.parts["lg_dance_step"], before); cs.whip(2.2, 100.0); self.assertEqual(tg.parts["lg_dance_step"], before)

    def test_sun(self):
        """The Sun: +40% added to the damage sum for 6 s x duration."""
        g, st, tg, cs = self.rig(); tg.sun = 1.4 / 1.0; tg.sun_until = 5; a = tg.hit(1, 100, "neutral", "x", "dot"); self.assertAlmostEqual(a, 140)

    def test_lyre(self):
        """Bragi's Lyre: 1 s off every cooldown on the Bis (capped at 35%)."""
        a = self.rig(fx={"lg_lyre": 1.0})[3]; b = self.rig()[3]
        for c in (a, b): TestUniques().run_to(c, 59)
        self.assertGreaterEqual(a.casts["scream_x"], b.casts["scream_x"])


class TestStalkerStar(unittest.TestCase):
    """Stalker Plagiarism caps and Star Gladiator Mild Wind (2026-12-02, 0.2.15)."""

    def test_plag_caps(self):
        """player.gd::_copied_now: Rogue/Stalker 3 active + 1 shared pick; other classes 1; own skills are never copies;
        game_data.gd::plag_mult_trim: at most 2 multiplier copies; keep_build_copies drops a cut copy from the skills."""
        from calc.engine.player import plag_copies, state
        g, b, st = TestCastTypes().kit("stalker", {"back_stab": 5})
        self.assertEqual(plag_copies(g, dict(b, plag=["sonic_blow", "meteor_storm", "storm_gust", "fire_bolt", "bash"])),
                         ["sonic_blow", "meteor_storm", "storm_gust", "fire_bolt"])
        self.assertEqual(plag_copies(g, dict(b, plag=["edp", "over_thrust", "aura_blade", "sonic_blow"])), ["edp", "over_thrust", "sonic_blow"])
        s2 = state(g, dict(b, plag=["edp", "over_thrust", "aura_blade"], skills={"back_stab": 5, "aura_blade": 5}))
        self.assertNotIn("aura_blade", s2["skills"])
        self.assertEqual(plag_copies(g, dict(b, plag=["double_attack", "sonic_blow"])), ["sonic_blow"])      # Thief's own passive
        g, b, st = TestCastTypes().kit("assassin_cross", {})
        self.assertEqual(plag_copies(g, dict(b, plag=["sonic_blow", "meteor_storm", "storm_gust"])), ["meteor_storm"])

    def test_stalker_copies_in_fight(self):
        """4 damage copies: Preserve casts any of them, and the Stalker's own casts of them deal x (1 + ROGUE_COPY_DMG)."""
        from calc.engine.festival import festival
        sk = {"back_stab": 5, "preserve": 5, "meteor_storm": 5, "storm_gust": 5, "sonic_blow": 5, "fire_bolt": 5}
        g, b, st = TestCastTypes().kit("stalker", sk); b["plag"] = ["meteor_storm", "storm_gust", "sonic_blow", "fire_bolt"]
        from calc.engine.player import state
        st = state(g, b); st["weapon_el"] = "neutral"
        self.assertEqual(len(st["copies"]), 4); self.assertTrue(st["rogue_copy"])
        r = festival(g, st, b=b, detail=True)
        for c in b["plag"]: self.assertTrue(any(k.startswith(c) or k.startswith("proc:" + c) for k in r["parts"]), c)

    def test_mild_wind(self):
        """skills.gd::best_element (first best of MILD_ELEMENTS) replaces the basic element while the power lasts; the
        Emperium has no element (neutral), so Mild Wind changes nothing there."""
        from calc.engine.festival import festival
        out = {}
        for tel in ("neutral", "water", "undead"):
            for mw in (0, 5):
                sk = {"tornado_kick": 5, "heel_drop": 5}
                if mw: sk["mild_wind"] = mw
                g, b, st = TestCastTypes().kit("star_gladiator", sk)
                out[tel, mw] = (festival(g, st, b=b, target={"el": tel})["total"], st.get("mild_el"))
        self.assertEqual(out["neutral", 5][1], "earth"); self.assertAlmostEqual(out["neutral", 5][0], out["neutral", 0][0], delta=out["neutral", 0][0] * 1e-9)
        self.assertEqual(out["water", 5][1], "wind"); self.assertGreater(out["water", 5][0], out["water", 0][0] * 1.5)
        self.assertEqual(out["undead", 5][1], "holy")
        d, per = st["mild"]; self.assertGreaterEqual(d, per)        # lv 5: always up

    def test_intimidate_on_stalker_dots(self):
        """thief_arts.gd::hit_mult: for a Stalker, DoT hits (source "poison": bleed bursts, poison) of an intimidated
        enemy get x (1 + fear_vuln). Back Stab EX bleeds on every stab (bleed_chance 1, 2 stacks), so a Back Stab EX
        Stalker is mostly bleed (in-game 4CC4NF3H, 2026-12-02: ~83%)."""
        from calc.engine.festival import festival
        g, b, st = TestCastTypes().kit("stalker", {"back_stab_x": 1, "intimidate": 20, "full_strip": 5})
        r = festival(g, st, b=b, detail=True); P = r["parts"]
        self.assertGreater(P.get("bleed:back_stab_x", 0.0) / sum(P.values()), 0.3)
        # skills.gd "backstab": no new chain (own cast or double cast) while blinking; player.gd:1416 retries after min(0.15, blinking).
        # 8 stabs = 7 x BLINK_GAP + 0.12 s -> at most ~66 chains in 60 s (before the fix the engine cast every cooldown: 480 + 367 copies)
        self.assertLessEqual(r["casts"].get("back_stab_x", 0), 70)
        self.assertEqual(r["casts"].get("back_stab_x (copy)", 0), 0)
        from calc.engine.target import Target
        g, b, st = TestCastTypes().kit("stalker", {"back_stab": 5})
        tg = Target(g, st, 1e30, 1.4); tg.fear, tg.fear_until = 3.0, 10.0
        a = tg.hit(0.0, 100.0, "neutral", "bleed:x", "dot"); tg.fear_dot = True
        self.assertAlmostEqual(tg.hit(0.0, 100.0, "neutral", "bleed:x", "dot") / a, 4.0, places=6)
        self.assertAlmostEqual(tg.hit(0.0, 100.0, "neutral", "back_stab", "skill") / a, 1.0, places=6)   # direct hits: in the caster's vuln


class TestForge(unittest.TestCase):
    """Blacksmith / Whitesmith forge (2026-12-02, 0.2.15): main.gd::forge_heat / forge_up / forge_break, forge.gd::vent."""

    def kit(self, sk, forge=0.0):
        from calc.engine.player import state
        g, b, st = TestCastTypes().kit("whitesmith", sk, gear={"weapon": {"id": "axe", "cards": [], "refine": 10, "grade": 0}})
        b["forge"] = forge; st = state(g, b); st["weapon_el"] = "neutral"
        return g, b, st

    def test_state(self):
        """Each forge level: skill_dmg + FORGE_SKILL and the weapon's refine mods; level = weapon refine + forge."""
        g, b, s0 = self.kit({"cart_revolution": 5})
        _, _, s2 = self.kit({"cart_revolution": 5}, 2.0)
        self.assertTrue(s0["forge_on"]); self.assertEqual(s0["forge_lv"], 10); self.assertEqual(s2["forge_lv"], 12)
        self.assertAlmostEqual(s2["amp"] - s0["amp"], 2 * g.K["FORGE_SKILL"]); self.assertGreater(s2["dmg_mult"], s0["dmg_mult"])   # skill_dmg; axe refine mods
        self.assertFalse(TestCastTypes().kit("champion", {})[2].get("forge_on"))

    def test_plan(self):
        """The fight counts heat gains (one per FORGE_HIT_GAP); the plan heats the forge, breaks it now and then and vents it
        with Over Thrust EX (power MPT_PER x temp, only from MPT_MIN temp)."""
        from calc.engine import forge as F
        from calc.web import fights
        g, b, st = self.kit({"cart_revolution": 5, "over_thrust_x": 1})
        runs = fights(g, st, b); gain = runs[0]["forge_gain"]
        self.assertGreater(gain["basic"] + gain["skill"], 0); self.assertLessEqual((gain["basic"] + gain["skill"]) * g.K["FORGE_HIT_GAP"], gain["time"] + 1e-6)
        p = F.plan(g, st, b, runs)
        self.assertEqual(p["floor"], 10); self.assertEqual(p["max"], g.K["FORGE_MAX_WS"])
        self.assertGreater(p["forge"], 0); self.assertLess(p["forge"], p["max"] - p["floor"])
        self.assertGreater(p["mpt"], 0); self.assertLessEqual(p["mpt"], g.K["MPT_PER"] * g.K["MPT_CAP"])
        _, _, s1 = self.kit({"cart_revolution": 5})
        self.assertEqual(F.plan(g, s1, b, fights(g, s1, b))["mpt"], 0.0)


class TestClassRules03(unittest.TestCase):
    """0.3.0 class rules (rule_open on vs off, game 0.3.4.1): each one raises the fight and the event rules have their meter row."""

    def fight(self, job, sk, ro, **kw):
        from calc.engine.game import Game
        from calc.engine.player import state, job_path
        from calc.engine.festival import festival
        g = Game("0.3.4.1"); base = {k: 20 for k in ("str", "agi", "vit", "int", "dex", "luk")}
        b = dict(job=job_path(g, job), gear={}, album=[], pet=None, dishes=[], pacts=[], skills=dict(sk), base=base,
                 stats={k: 120 for k in base}, L=300, rule_open=ro,
                 acct=dict(path="dark", marks=0, boons=0, gods=[], karma_altars=[], upgrades={}, tower_power=0), **kw)
        st = state(g, b); st["weapon_el"] = "neutral"
        return st, festival(g, st, b=b, detail=True)

    def test_rules(self):
        cases = [("high_priest", {"holy_light": 5, "blessing": 5, "increase_agi": 5, "magnificat": 5, "kyrie_eleison": 5}, "hp_sanct", 1.5),
                 ("star_gladiator", {}, "sg_orbital", 1.05), ("paladin", {"grand_cross": 5, "holy_cross": 5}, "pal_glory", 1.5),
                 ("kagerou", {"throw_shuriken": 5, "throw_kunai": 5}, None, 1.1), ("sniper", {"double_strafe": 5}, None, 1.4),
                 ("champion", {"asura_strike": 5, "finger_offensive": 5}, None, 1.2)]
        for job, sk, row, at_least in cases:
            _, off = self.fight(job, sk, False); st, on = self.fight(job, sk, True)
            self.assertGreater(on["total"] / off["total"], at_least, job)
            if row: self.assertGreater(on["parts"].get(row, 0), 0, job)
        self.assertAlmostEqual(st["rules"]["ashura"], 1 + 1.2 * 7 / 22)

    def test_quadrille_hp_03(self):
        """Heal-hit builds in 0.3.4.1: attribute % +60% cap and Buffs v2 (base level, not DEX): 134.43 -> 108.99; Holy Wrath -> 109.74."""
        import json
        from calc import web
        from calc.builds import hp_quadrille as H
        from calc.tests.planner_fixture import build_to_planner
        s = json.dumps(build_to_planner(H.build(), "high_priest"))
        self.assertAlmostEqual(json.loads(web.simulate(s, json.dumps({"estimate": False}), version="0.3.4.1"))["emperiums"], 109.74, delta=0.05)


class TestUniques03(unittest.TestCase):
    """0.3 uniques on the Emperium (game 0.3.4.1): new cannons (Metal Bow, Crimson Huuma), reworked Kraken / Ifrit / Maya / Queen / Star of
    Blessing / Santa Hat, the Skeleton General now on the festival boss; each one has its meter row and nothing is flagged as left out."""

    def fight(self, job, sk, gear):
        from calc.engine.game import Game
        from calc.engine.player import state, job_path
        from calc.engine.festival import festival
        from calc.engine.leftout import left_out
        g = Game("0.3.4.1"); base = {k: 20 for k in ("str", "agi", "vit", "int", "dex", "luk")}
        b = dict(job=job_path(g, job), gear={s: {"id": i, "refine": 10} for s, i in gear.items()}, album=[], pet=None, dishes=[], pacts=[],
                 skills=dict(sk), base=base, stats={k: 120 for k in base}, L=300, rule_open=True,
                 acct=dict(path="dark", marks=0, boons=0, gods=[], karma_altars=[], upgrades={}, tower_power=0))
        st = state(g, b); st["weapon_el"] = "neutral"
        return festival(g, st, b=b, detail=True), left_out(g, st, b)

    def test_rows(self):
        cases = [("sniper", {"double_strafe": 5, "sharp_shooting": 5}, {"weapon": "kiel_bow"}, "u_kiel"),
                 ("kagerou", {"throw_shuriken": 5, "throw_kunai": 5, "flaming_petals": 5}, {"weapon": "crimson_huuma"}, "u_seals"),
                 ("kagerou", {"throw_shuriken": 5, "throw_kunai": 5}, {"weapon": "huuma_kraken"}, "u_kraken"),
                 ("high_wizard", {"jupitel_thunder": 5, "lord_of_vermilion": 5}, {"garment": "queen_wings"}, "u_queen"),
                 ("high_wizard", {"fire_bolt": 5, "cold_bolt": 5}, {"head": "ifrit_mask"}, "u_volcano"),
                 ("sniper", {"double_strafe": 5}, {"head": "bone_helm"}, "u_bone"),
                 ("champion", {"asura_strike": 5}, {"weapon": "crescent_scythe"}, "u_scythe")]
        for job, sk, gear, row in cases:
            r, lo = self.fight(job, sk, gear)
            self.assertGreater(r["parts"].get(row, 0), 0, row)
            self.assertFalse([x for x in lo if x[0] in ("item", "none")], row)

    def test_maya_acid_queen(self):
        import calc.engine.uniques as U
        r3, _ = self.fight("sniper", {"double_strafe": 5}, {"head": "maya_crown"})
        orig = U.Uniques.start
        U.Uniques.start = lambda self, aux: (setattr(self, "v3", False), orig(self, aux))
        try: r2, _ = self.fight("sniper", {"double_strafe": 5}, {"head": "maya_crown"})
        finally: U.Uniques.start = orig
        self.assertGreater(r3["parts"]["u_maya"] / r2["parts"]["u_maya"], 1.25)

    def test_cosmos(self):
        sk = {"tornado_kick": 5, "heel_drop": 5, "roundhouse_kick": 5, "union": 5}
        r1, _ = self.fight("star_gladiator", sk, {"acc": "star_blessing"}); r0, _ = self.fight("star_gladiator", sk, {})
        self.assertGreater(r1["total"] / r0["total"], 1.4)
