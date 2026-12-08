import json, html, copy, math, re, sys
sys.path.insert(0, r"<project>\builds\model")
from bleed_opt import *

M = r"<project>\builds\model"
OUT = r"<project>\builds\ninja-emperium-0.2.7.html"
IC = json.load(open(M + r"\bleed_icons.json"))
S = json.load(open(M + r"\bleed_530_glacial.json"))
LVT = json.load(open(M + r"\bleed_levels.json"))["levels"]
STYLE = re.search(r"<style>.*?</style>", open(M + r"\make_page.py", encoding="utf-8").read(), re.S).group(0).replace("{{", "{").replace("}}", "}")

# ---------- rebuild the final build and the friend's record build ----------
F = friend()
B = friend()
for s, (it, cards, tr, pot) in S["gear"].items():
    B["gear"][s] = dict(item=it, cards=list(cards), trait=tr, pot=list(pot), slots=0 if I[it].get("legendary") else 3)
B.update(soul=S["soul"], album=S["album"], pet=S["pet"], dishes=S["dishes"], pacts=S["pacts"], lv=dict(S["lv"]), run=dict(S["run"]))
f0, top = val(F), val(B)
D = dps(B, True); DF = dps(F, True)
f_dev = val(dict(F, pacts=["devotion", "agony", "grace"]))
emp = lambda x: math.log(x, 1.4)


def var(fn):
    b = copy.deepcopy(B); fn(b); return val(b) / top


ROWS = []
for slot, label in [("weapon", "Weapon"), ("offhand", "Off-hand"), ("head", "Headgear"), ("mid", "Upper face"), ("low", "Lower face"),
                    ("garment", "Garment"), ("acc2", "Second accessory"), ("wings", "Wings")]:
    fg = F["gear"][slot]; ng = B["gear"][slot]
    if (fg["item"], sorted(fg.get("cards", [])), fg.get("trait"), sorted(fg["pot"])) == (ng["item"], sorted(ng.get("cards", [])), ng.get("trait"), sorted(ng["pot"])): continue
    ROWS.append((f"Record's {label.lower()} (" + ", ".join([I[fg['item']]['name']] + sorted({C[c]['name'].replace(' Card', '') for c in fg.get('cards', [])})) + ")",
                 var(lambda b, s=slot: b["gear"].__setitem__(s, copy.deepcopy(F["gear"][s])))))
ROWS += [
    ("Record's level-ups and stats (Mirror 435, LHM 221, STR/INT picks)", var(lambda b: (b.__setitem__("lv", dict(F["lv"])), b.__setitem__("run", dict(F["run"]))))),
    ("Record's accessory (Earring 4× Vitata) instead of Glacial Heart", var(lambda b: b["gear"].__setitem__("acc1", copy.deepcopy(F["gear"]["acc1"])))),
    ("Record's whole setup: Earring, Grace, Mistress (no Glacial)", var(lambda b: (b["gear"].__setitem__("acc1", copy.deepcopy(F["gear"]["acc1"])), b.__setitem__("pacts", ["blood", "agony", "grace"]), b.__setitem__("pet", ["mistress"])))),
    ("Mistress pet instead of Knight of Windstorm", var(lambda b: b.__setitem__("pet", ["mistress"]))),
    ("Grace instead of Affinity (keeping Glacial)", var(lambda b: b.__setitem__("pacts", ["blood", "agony", "grace"]))),
    ("Devotion instead of Blood", var(lambda b: b.__setitem__("pacts", ["devotion", "agony", "affinity"]))),
    ("Death Sentence off", var(lambda b: b.__setitem__("doom", False))),
    ("Immortal Stew instead of Steamed Tongue", var(lambda b: b.__setitem__("dishes", ["immortal_stew", "desert_scorpions", "mastela_wine"]))),
    ("Soul of Huuma Giant Wheel instead of Diabolus Ring", var(lambda b: b.__setitem__("soul", "soul_huuma_giant_wheel"))),
    ("Angel's Kiss instead of Fish in Mouth (+1 life)", var(lambda b: b["gear"].__setitem__("low", dict(item="angel_kiss", cards=[], pot=list(B["gear"]["low"]["pot"]), slots=0)))),
    ("Osiris Ankh (revive every 150 s) instead of Glacial Heart; Grace and Mistress back", var(lambda b: (b["gear"].__setitem__("acc1", dict(item="osiris_ankh", cards=["vitata_card"] * 2, pot=["stats"] * 3, slots=0)), b.__setitem__("pacts", ["blood", "agony", "grace"]), b.__setitem__("pet", ["mistress"])))),
    ("+1 Hel Mark", var(lambda b: b.__setitem__("marks", b["marks"] + 1))),
    ("+1 Hel's Pact boon", var(lambda b: b.__setitem__("boons", b["boons"] + 1))),
    ("Run ends at level 450 instead of 530", var(lambda b: (b.__setitem__("lv", dict(LVT["450"]["lv"])), b.__setitem__("run", dict(LVT["450"]["run"]))))),
]


def img(key, cls="ic", alt=""):
    src = IC.get(key)
    return f'<img class="{cls}" src="{src}" alt="{html.escape(alt)}" width="32" height="32">' if src else '<span class="ic ph"></span>'


POT = {"stats": "+7% all stats", "dot": "+30% bleed power", "boss": "+15% vs bosses", "dmg": "+10% damage", "basic": "+24% basic damage",
       "crit_dmg": "+32% crit damage"}
TRAITN = {"hunter": "Huntress<div class='sub'>+10% vs bosses</div>", "serrated": "Serrated", "venom": "Venomous", None: "—"}
NOTE = {
    "weapon": "Argiope: basic attacks poison, +30% poison cap each. Nakurusa: <b>Wind</b>.",
    "offhand": "Everything on this dagger counts ×(0.5 + Left Hand Mastery) = ×%.1f: cards, grade, Star Potential mods." % D["share"],
    "head": "Each Kathryne Keyron: +1 blow per swing <i>and</i> +1 shadow.",
    "mid": "+16% vs MVPs (the Emperium counts).",
    "low": "",
    "armor": "Buff power ×1.5 → Ninja Aura's STR/INT.",
    "garment": "Beelzebub: +30% bleed chance each; Nine Tail: buff power.",
    "shoes": "Buff power; Eddga sets burn (a 3rd affliction for Agony).",
    "acc1": "Freezes keep the Emperium freeze-marked: Wind blows ×1.75 and the weak bonus on every stored cut.",
    "acc2": "Basic damage and attack speed; Vitata: buff power.",
    "wings": "MVP cards ×1.3 here. Vesper beats Satan Morroc (skill damage does nothing for bleed).",
}
SLOTN = {"weapon": "Weapon", "offhand": "Off-hand", "head": "Headgear", "mid": "Upper face", "low": "Lower face", "armor": "Armor",
         "garment": "Garment", "shoes": "Footgear", "acc1": "Accessory", "acc2": "Accessory", "wings": "Wings"}


def cardcell(cs):
    if not cs: return "—"
    cnt = collections.Counter(cs)
    return "".join(f'<span class="cd">{img("card_" + c.replace("_card", ""), "ci", C[c]["name"])}<span>{n}× {C[c]["name"].replace(" Card", "")}</span></span>'
                   for c, n in cnt.items())


def potcell(p):
    cnt = collections.Counter(p)
    return "<br>".join(f"{n}× {POT[k]}" for k, n in cnt.items())


def tag(it):
    d = I[it]
    return " <span class='b u'>Unique</span>" if d.get("unique") else (" <span class='b l'>Legendary</span>" if d.get("legendary") else "")


def ref(slot, it):
    d = I[it]
    if d.get("face"): return "Epic · no refine" + (" · 3+1" if slot != "low" else "")
    if slot == "wings": return "+10 · 0+1"
    if d.get("legendary"): return "+10 · S · 0+2"
    return "+10 · S · 3+1"


low_cost = [v for k, v in ROWS if k.startswith("Angel")][0]
NOTE["low"] = f"+16% vs MVPs and AGI. Angel's Kiss costs ×{low_cost:.2f} but adds a life for the run."
gear_rows = ""
for s, g in B["gear"].items():
    it = g["item"]
    gear_rows += (f'<tr><td class="slot">{SLOTN[s]}</td><td><div class="it">{img("item_" + it, "ic", I[it]["name"])}<div><b>{I[it]["name"]}</b>{tag(it)}'
                  f'<div class="sub">{ref(s, it)}</div></div></div></td><td class="cards">{cardcell(g["cards"])}</td><td>{TRAITN[g.get("trait")]}</td>'
                  f'<td class="pot">{potcell(g["pot"])}</td><td class="note">{NOTE[s]}</td></tr>')
gear_rows += (f'<tr><td class="slot">Soul</td><td><div class="it">{img("item_diabolus_ring", "ic", "Soul of Diabolus Ring")}<div><b>Soul of Diabolus Ring</b>{tag("diabolus_ring")}'
              f'<div class="sub">Malice</div></div></div></td><td class="cards">—</td><td>—</td><td class="pot">—</td><td class="note">Each poison stack: +2% damage taken instead of +1% (100 stacks → ×{D["corrode"]:.1f}).</td></tr>')


def skill(k, name, note="", t=""):
    return f'<li class="sk">{img("skill_" + k, "si", name)}<div><b>{name}</b>{f" <span class=\"tag\">{t}</span>" if t else ""}<div class="sub">{note}</div></div></li>'


LV = S["lv"]; RUN = S["run"]
SKILLS = "".join([
    skill("left_hand_mastery", "Left Hand Mastery", f"Everything left over goes here. Bleed damage +{D['BD']*100:.0f}%, off-hand ×{D['share']:.1f}, {D['double']:.0f} extra blows per swing. Lv {LV['lhm']}.", "main sink"),
    skill("mirror_image", "Mirror Image → EX", f"{D['shadows']} shadows (5 + count), each repeats every blow at 20% × over-level. Stop near Lv {LV['mirror']}: past that the over-level step drops to a quarter and LHM wins.", f"≈ {LV['mirror']}"),
    skill("signum_crucis", "Signum Crucis", f"Frailty ×{1+D['frail']:.0f} on the Emperium (grows with DEX and buff power). Grace does <b>not</b> reach it: it isn't a Ninja skill. Lv {LV['signum']}.", f"≈ {LV['signum']}"),
    skill("ninja_aura", "Ninja Aura → EX", f"+{D['aura']:.0f} STR and INT. STR counts twice: basic attack and basic damage. Lv {LV['aura']}.", f"≈ {LV['aura']}"),
    skill("first_aid", "First Aid", "Heal + barrier for the run. Lv 4 like the record.", "4"),
    skill("cicada_skin_shed", "Cicada Skin Shed", "Run survival. Lv 3.", "3"),
    skill("ninja_mastery", "Ninja Mastery", "Lv 1.", "1"),
    skill("right_hand_mastery", "Right Hand Mastery", "Lv 1: +10% bleed chance, which closes the gap to exactly 100% with Blood Pact and 2 Beelzebub.", "1"),
])
BANISH = "".join(f'<span class="bn">{img("skill_" + k, "bi", n)}{n}</span>' for k, n in [
    ("throw_shuriken", "Throw Shuriken"), ("throw_huuma", "Throw Huuma"), ("flaming_petals", "Flaming Petals"), ("kunai_explosion", "Kunai Explosion"),
    ("kunai_splash", "Kunai Splash"), ("cross_slash", "Cross Slash"), ("killing_strike", "Final Strike"), ("exploding_dragon", "Exploding Dragon"),
    ("huuma_storm", "Huuma Storm"), ("meikyou_shisui", "Meikyou Shisui"), ("shuriken_training", "Shuriken Training")]) + \
    "".join(f'<span class="bn stat">{s}</span>' for s in ["STR", "INT"]) + '<span class="bn stat">VIT after 53</span>'

lv_rows = "".join(f"<tr><td class='n'>{L}</td><td class='n'>{v['lv']['lhm']}</td><td class='n'>{v['lv']['mirror']}</td><td class='n'>{v['lv']['signum']}</td>"
                  f"<td class='n'>{v['lv']['aura']}</td><td class='n'>{v['run']['agi']}</td><td class='n'>{v['run']['dex']}</td><td class='n'>{v['run']['luk']}</td></tr>"
                  for L, v in sorted(LVT.items(), key=lambda kv: int(kv[0])))
def rvar(fn):
    c = copy.deepcopy(B); fn(c); return val(c) / top
RUNROWS = [
    ("+10 levels at the end (rebalanced)", rvar(lambda c: realloc(c, 3 * 540)), "Survive longer: every level is about +1.5%."),
    ("+1 Hel Mark", rvar(lambda c: c.__setitem__("marks", c["marks"] + 1)), "Open every Corrupt Chest; kill the demon fast so the next one spawns."),
    ("+1 Hel's Pact boon (one more Niflheim raid won)", rvar(lambda c: c.__setitem__("boons", c["boons"] + 1)), "+0.5 to the same pool as the altars."),
    ("+1 Valkyrie altar", rvar(lambda c: c.__setitem__("altar_risk", c["altar_risk"] + .2)), "+0.2 to that pool. The best altar for damage."),
    ("+1 Freyja altar", rvar(lambda c: (c["altar_mods"].__setitem__("crit", c["altar_mods"]["crit"] + .08), c["altar_mods"].__setitem__("crit_dmg", c["altar_mods"]["crit_dmg"] + .15))), "Crit is already over 100%; only the crit damage counts."),
    ("+1 Hel altar", rvar(lambda c: c.__setitem__("altar_risk", c["altar_risk"] + .1)), "+0.1 to the pool, but -15% max HP."),
    ("The record's 6 Odin altars taken as Valkyrie", rvar(lambda c: c.__setitem__("altar_risk", c["altar_risk"] + 1.2)), "Odin, Thor, Niflheim and Loki give nothing to bleeds."),
    ("VIT 0 instead of 53", rvar(lambda c: realloc(c, 3 * 530, fixed_vit=0)), "Only if you survive without it."),
    ("VIT 100 instead of 53", rvar(lambda c: realloc(c, 3 * 530, fixed_vit=100)), "The price of extra bulk."),
]
run_rows = "".join(f"<tr><td>{html.escape(k)}</td><td class='n {'up' if v > 1.001 else 'dn'}'>×{v:.2f}</td><td class='n {'up' if v > 1.001 else 'dn'}'>{emp(v):+.2f}</td><td class='sub'>{html.escape(n)}</td></tr>" for k, v, n in RUNROWS)
alt_rows = "".join(f"<tr><td>{html.escape(k)}</td><td class='n {'up' if v > 1.001 else 'dn' if v < .999 else ''}'>×{v:.2f}</td>"
                   f"<td class='n {'up' if v > 1.001 else 'dn' if v < .999 else ''}'>{emp(v):+.1f}</td></tr>" for k, v in sorted(ROWS, key=lambda kv: kv[1]))

ratio = top / f0; real = 117
_m, _f, _ = bm.gather(B)
_src = collections.Counter()
for _s, _g in B["gear"].items():
    for _c in _g.get("cards", []):
        if C[_c].get("mods", {}).get("count"): _src[SLOTN[_s].lower()] += 1
    if I[_g["item"]].get("mods", {}).get("count"): _src[I[_g["item"]]["name"]] += int(I[_g["item"]]["mods"]["count"])
for _c in B["album"]:
    if C[_c].get("mods", {}).get("count"): _src["album"] += 1
COUNTSRC = ", ".join(f"{n} {k}" for k, n in _src.items())
pred_f = emperiums(f0 * 60); pred_fd = emperiums(f_dev * 60); pred_b = emperiums(top * 60)
TITLE = "Kagerou Bleed Build"
page = f"""<meta charset="utf-8">
<title>{TITLE}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho+B1:wght@600;800&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@500&display=swap">
{STYLE}
<style>
.cmp td.n {{ text-align:right; }} .big {{ font:600 15px/1.4 var(--mono); }}
.fix li {{ margin-bottom:6px; }} .fix b {{ color:var(--warn); }}
</style>
<div class="wrap">
<header>
  <p class="eyebrow">Midgard Survivors 0.2.7 · Kagerou / Oboro · Emperium Festival</p>
  <h1>Kagerou Bleed Build</h1>
  <p class="lede">This starts from the rank-1 record: a Kagerou that broke <b>117 Emperiums</b> with basic-attack bleeds. Every mechanic in that write-up was checked against the decompiled 0.2.7 code. A model of the bleed engine reproduces the record: it predicts {pred_fd:.1f}–{pred_f:.1f} Emperiums for it, against {real} broken. The optimizer then reworked levels, gear, pacts and pet. For the <b>same run</b> (level 530, 14 Hel Marks, 11 Hel's Pact boons) it gets <b>×{ratio:.1f}</b> the damage, about <b>+{emp(ratio):.0f} Emperiums</b>. Most of that is free: it comes from how the level-ups are spent.</p>
</header>

<div class="formula">damage/s = 12.5 swings × <b>blows</b> (2·power + count·½·power + doubles + off-hand) × <b>(1 + {D['shadows']} shadows × {D['shadow_k']/D['shadows']:.2f})</b> × hit × <span class="w">(1 + 0.9 · bleed power {D['P']:.2f} · (1 + bleed dmg {D['BD']:.1f}))</span></div>

<div class="tiles">
  <div class="tile"><span class="v">{real} → ~{pred_b:.0f}</span><span class="l">Emperiums, record vs this build (model, same run)</span></div>
  <div class="tile"><span class="v">×{ratio:.1f}</span><span class="l">festival damage vs the record build</span></div>
  <div class="tile"><span class="v">×{D['B']:.0f}</span><span class="l">bleed multiplier on every blow ({D['bleed_share']*100:.0f}% of the damage)</span></div>
  <div class="tile"><span class="v">×{D['power']:.0f}</span><span class="l">swing power: attack speed past the 0.08 s floor</span></div>
</div>

<section>
  <h2>How the bleed engine really works</h2>
  <div class="grid2">
    <div class="plate"><h3>A cut stores the hit before multipliers</h3><p>Each cut stores 45% × bleed power of the blow's <i>base</i>. At 5 cuts it bursts for ×2 × (1 + bleed damage), and the burst goes through the whole damage formula: damage pool, basic multiplier, crit, boss, Signum, poison and Agony. So every blow comes back about <b>×{D['B']:.0f}</b> as bleed. Bleed power ({D['P']:.2f}) and bleed damage ({D['BD']:.1f}) multiply each other.</p></div>
    <div class="plate"><h3>Attack speed is not wasted</h3><p>You swing at most every 0.08 s. Past that, the extra speed turns into <b>power</b>: the 2 main blows and every Kathryne Keyron blow hit ×(swings that would fit ÷ 2). That is ×{D['power']:.0f} here, softened after 20. AGI and attack speed keep paying; only the double strikes and the off-hand blow ignore it.</p></div>
    <div class="plate"><h3>Left Hand Mastery multiplies the off-hand</h3><p>The off-hand dagger's <i>mods</i> count ×(0.5 + LHM's off-hand value), and that value over-levels with no cap. At Lv {LV['lhm']} it is ×{D['share']:.1f}: its damage, grade S, 4 cards and three "+7% all stats" lines all count {D['share']:.1f} times. LHM also adds bleed damage and double strikes. That is why it beats Mirror Image after ~145.</p></div>
    <div class="plate"><h3>Count is a blow and a shadow</h3><p>Mirror Image EX makes 5 + count shadows, and each shadow repeats every blow. One Kathryne Keyron or Angeling is +1 half-power blow per swing <i>and</i> +1 shadow: about +10% each. {D['count']} count here ({COUNTSRC}).</p></div>
    <div class="plate"><h3>Glacial Heart + Affinity + Knight of Windstorm</h3><p>Glacial Heart freezes on 6% of hits; a freeze can't stop a boss but leaves a <b>freeze mark</b>. Wind blows on a marked boss hit ×1.75, and the weak bonus (Affinity +50%, Knight of Windstorm +20%) multiplies the blow's base, which is what each cut stores. Bursts are neutral, so they keep only the weak bonus: ×{D['stored_el']:.2f}. The three only pay together: Glacial alone is a loss.</p></div>
    <div class="plate"><h3>Poison, Agony, Death Sentence</h3><p>Argiope ×4 + the album's Argiope raise the poison cap to {D['stacks']:.0f} stacks; Soul of Diabolus makes each +2% damage taken (×{D['corrode']:.1f}). Agony counts poison, bleed and Eddga's burn (×1.36). Death Sentence in the save settings is ×1.30 vs bosses, and the Emperium is a boss.</p></div>
  </div>
</section>

<section>
  <h2>Gear</h2>
  <div class="plate tw"><table class="gear"><thead><tr><th>Slot</th><th>Item</th><th>Cards</th><th>Trait</th><th>Star Potential</th><th>Note</th></tr></thead><tbody>{gear_rows}</tbody></table>
  <p class="sub" style="margin-top:10px">Album (saved with the build): Angeling, Kathryne Keyron, Argiope, Soldier Skeleton, the same as the record. Legendaries: Odin's Blessing, Boots of Odin, Glacial Heart (Unique), Soul of Diabolus Ring = 4 of 7. Bleed chance is exactly 100%: Blood Pact 30% + Beelzebub 2×30% + Right Hand Mastery 10%, so the traits go to Huntress instead of Serrated.</p></div>
</section>

<section class="grid2">
  <div class="plate"><h3>Skills (Lv 530 run)</h3><ul class="sks">{SKILLS}</ul></div>
  <div class="plate"><h3>Level-ups by final level</h3><p class="sub" style="margin-bottom:8px">3 picks per level. Skills first, stats split evenly; VIT 53 for survival, STR and INT never (Ninja Aura gives them).</p>
    <div class="tw"><table class="cmp"><thead><tr><th>Level</th><th>LHM</th><th>Mirror</th><th>Signum</th><th>Aura</th><th>AGI</th><th>DEX</th><th>LUK</th></tr></thead><tbody>{lv_rows}</tbody></table></div>
    <p class="sub" style="margin-top:8px">Upgrade priority: Mirror Image (limit ≈145), Signum Crucis (≈150), Ninja Aura (≈150–185), Left Hand Mastery (no limit), then AGI / DEX / LUK, First Aid 4, Cicada 3, Ninja Mastery 1, Right Hand Mastery 1, VIT to 53.</p></div>
</section>

<section class="grid2">
  <div class="plate"><h3>Banish</h3><div class="bns">{BANISH}</div>
    <p class="sub" style="margin-top:10px">The same idea as the record: no throws or ninjutsu, so level-ups only offer the basic-attack kit. Kunai: High Wind (wind). <b>Signum Crucis comes from Plagiarism</b>: a Thief, Rogue or Assassin copies it by defeating the Beholder Master (Rachel Sanctuary); pick it as your shared Plagiarism skill and it shows up in the Kagerou's level-ups.</p></div>
  <div class="plate"><h3>Pacts, pet, dishes, settings</h3><dl class="kv">
    <dt>Festival pacts</dt><dd><b>Blood, Agony, Affinity</b>. Blood is the bleed chance and +60% bleed power; Devotion does nothing for bleeds.</dd>
    <dt>Festival pet</dt><dd><b>Knight of Windstorm</b> (+20% weak bonus). Mistress is next best (×{[v for k,v in ROWS if k.startswith('Mistress')][0]:.2f}).</dd>
    <dt>Festival dishes</dt><dd><b>Steamed Tongue</b> (basic attack up to ×1.75, never breaks on a still target), <b>Desert Scorpions</b> (+50% bleed damage), <b>Mastela Wine</b> (buff power).</dd>
    <dt>Settings</dt><dd><b>Death Sentence on</b> for the festival.</dd>
    <dt>During the run</dt><dd>Pacts, pet and dishes are <i>not</i> saved with the build, so run with whatever keeps you alive (the record used Blood · Agony · Grace, Mistress, Immortal Stew) and switch before the festival.</dd>
  </dl></div>
</section>

<section class="grid2">
  <div class="plate fix"><h3>What the record write-up got wrong</h3><ul>
    <li><b>Left Hand Mastery</b> is not +10% bleed per level. Past level 5 it over-levels like every bonus (half steps to 145 over, then quarter steps): Lv 221 is +514% bleed damage, not +2,210%. It is still the best sink.</li>
    <li><b>"Attack speed is wasted"</b>: no. Past the 0.08 s floor the extra speed becomes per-blow power on the main and count blows.</li>
    <li><b>"+30% burn, bleed, poison" Star Potential</b> adds bleed <i>power</i> (stored per cut), the same pool as Blood Pact, not burst damage.</li>
    <li><b>Grace on Signum Crucis</b>: Signum is not a Ninja skill, so Grace's +50% debuff and buff share don't reach it.</li>
    <li><b>Bleed chance was 126%</b>: Serrated traits, Mistress and a third Beelzebub source were partly wasted.</li>
    <li><b>Satan Morroc in the wings</b>: +20% skill damage does nothing for basic-attack bleeds. Vesper there is ×{1/[v for k,v in ROWS if k.startswith("Record's wings")][0]:.2f}.</li>
  </ul></div>
  <div class="plate"><h3>Confirmed in the code</h3><ul>
    <li>Bleed store 45%, burst at 5 cuts ×2, burst crits, bursts use the basic multiplier.</li>
    <li>Shadows' blows are basic attacks and cut too.</li>
    <li>Hel's Pact: +50% damage per Niflheim raid won, added together (11 → ×6.5). Hel Marks ×1.08 each.</li>
    <li>Agony +12% per affliction, Diabolus 2% per poison stack, Death Sentence ×1.30 on bosses.</li>
    <li>Festival: pacts, pet and dishes from the current save; no Poise or stun; each Emperium resets stacks and Signum.</li>
  </ul></div>
</section>

<section>
  <h2>What each change costs</h2>
  <div class="plate tw"><table class="cmp"><thead><tr><th>Change from this build (level 530, 14 marks, 11 boons)</th><th>Damage</th><th>Emperiums</th></tr></thead><tbody>{alt_rows}</tbody></table></div>
</section>

<section>
  <h2>Min-max: the gear is done, the run is not</h2>
  <div class="plate"><p class="sub" style="margin-bottom:10px">A deeper search tried all 52 pets, every pact trio, every dish, soul and album card, and forced each of 60 Legendary and Unique pieces into its slot with the rest re-optimized. None beat this build; the closest is Angel's Kiss (×0.92, +1 life). What is left comes from the run that makes the saved build:</p>
  <div class="tw"><table class="cmp"><thead><tr><th>Run lever</th><th>Damage</th><th>Emperiums</th><th>How</th></tr></thead><tbody>{run_rows}</tbody></table></div>
  <p class="sub" style="margin-top:10px">Every god altar's damage goes into the same pool as the Hel's Pact boons (<code>risk_dmg</code>), which multiplies everything else. The Hypnotist (at 2:30, 5:30, 8:30, then every 3 min in Endless) moves all levels of a forgotten skill to another one: late in a run, First Aid or Cicada can go into Left Hand Mastery.</p></div>
</section>

<section class="plate">
  <h3>How this was worked out, and what to check</h3>
  <p class="sub">The 0.2.7 scripts were decompiled from the installed game and read directly: <code>_basic_attack</code> and <code>swing_hits</code>, <code>damage_enemy</code>, <code>bleed_on</code> and <code>burst</code>, the off-hand share in <code>equipment.mods</code>, Mirror Image EX, Glacial Heart's freeze mark, Signum, the pacts and the karma boons. The model gives expected damage per second on one still Emperium. Calibrated on the record build it lands within ×1.1–1.4 of the real 32.67Qi/s, depending on which pacts were active that day; the bleed share (95% vs 94%) and the shadow/basic split (≈57× vs 62×) match the meter. Not modelled: the ramp of poison and Signum on each new Emperium, overkill, Lightning Crash and burn ticks. In the training ground, press <b>M</b>: bleed should be ~96% and the Wind rows should show element ×1.75. Survival swaps (Angel's Kiss, Osiris Ankh, which is Unique like Glacial Heart) are priced in the table above.</p>
</section>
<p class="foot">Built on the rank-1 Kagerou record. Midgard Survivors 0.2.7.</p>
</div>
"""
open(OUT, "w", encoding="utf-8").write(page)
print(len(page) // 1024, "KB", "ratio %.2f" % ratio, "pred %.1f %.1f %.1f" % (pred_f, pred_fd, pred_b))
for r in sorted(ROWS, key=lambda kv: kv[1]): print("%-75s x%.3f %+.2f" % (r[0], r[1], emp(r[1])))
