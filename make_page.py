import json, html
S = r"<home>\AppData\Local\Temp\claude\1224b3864cac2da5\e2b42803-8d04-432d-8def-8f279efc09bb\scratchpad"
OUT = r"<project>\builds\ninja-emperium-0.2.7.html"
IC = json.load(open(S + r"\icons.json"))
R = json.load(open(S + r"\final.json"))
D = R["400"]["detail"]; LV = R["400"]["lv"]; RUN = R["400"]["run"]; REL = R["rel"]


def img(key, cls="ic", alt=""):
    src = IC.get(key)
    return f'<img class="{cls}" src="{src}" alt="{html.escape(alt)}" width="32" height="32">' if src else '<span class="ic ph"></span>'


def cards(*cs):
    return "".join(f'<span class="cd">{img("card_" + c, "ci", n)}<span>{n}</span></span>' for c, n in cs)


GEAR = [
    ("Weapon", "item_venom_knife", "Venom Knife", "+10 · S · 3+1", cards(("thanatos", "4× Thanatos")), "Echo", "3× +7% all stats", "Nakurusa: <b>Wind</b>"),
    ("Off-hand", "item_venom_knife", "Venom Knife", "+10 · S · 3+1", cards(("thanatos", "2× Thanatos"), ("vanberk", "2× Vanberk")), "Echo", "2× +7% all stats, 1× +10% double cast", "Counts ×(0.5 + Left Hand Mastery)"),
    ("Headgear", "item_ribbon", "Ribbon", "+10 · S · 3+1", cards(("katrinn", "4× Kathryne Keyron")), "Echo", "3× +7% all stats", "+1 shuriken and +1 shadow per card"),
    ("Upper face", "item_monocle", "Monocle", "Epic · 3+1", cards(("katrinn", "4× Kathryne Keyron")), "Echo", "3× +7% all stats", "LUK +12%, +10% vs MVP (Emperium counts)"),
    ("Lower face", "item_fish_in_mouth", "Fish in Mouth", "Epic · no cards", "—", "—", "3× +7% all stats", "+16% vs MVP"),
    ("Armor", "item_silk_robe", "Silk Robe", "+10 · S · 3+1", cards(("angeling", "4× Angeling")), "Echo", "3× +7% all stats", ""),
    ("Garment", "item_heavenly_maiden_robe", "Heavenly Maiden Robe", "+10 · S · 3+1", cards(("necromancer", "4× Necromancer")), "Echo", "3× +7% all stats", "+5% double cast per card"),
    ("Footgear", "item_crystal_pumps", "Crystal Pumps", "+10 · S · 3+1", cards(("eddga", "4× Eddga")), "Echo", "3× +7% all stats", ""),
    ("Accessory", "item_glacial_heart", "Glacial Heart <span class='b u'>Unique</span>", "+10 · 0+2", "2× Orc Shaman", "—", "3× +7% all stats", "Freezes mark the Emperium: Wind hits ×1.75"),
    ("Accessory", "item_megingjard", "Megingjard <span class='b l'>Legendary</span>", "+10 · 0+2", "2× Orc Shaman", "—", "3× +7% all stats", "Thor stacks ×1.40 (Emperium breaks are kills)"),
    ("Wings", "item_sword_wings", "Sword Wings (Hel) ", "+10", cards(("satan_morroc", "2× Satan Morroc")), "—", "3× +7% all stats", "+1 count, stat cap 19, MVP cards ×1.3"),
    ("Soul", "item_murasame", "Soul of Murasame <span class='b l'>Legendary</span>", "—", "—", "—", "—", "Every shadow throws your volley at 60%"),
]

gear_rows = "".join(
    f'<tr><td class="slot">{s}</td><td><div class="it">{img(k, "ic", n)}<div><b>{n}</b><div class="sub">{r}</div></div></div></td>'
    f'<td class="cards">{c}</td><td>{t}</td><td class="pot">{p}</td><td class="note">{note}</td></tr>'
    for s, k, n, r, c, t, p, note in GEAR)


def skill(k, name, note="", tag=""):
    return f'<li class="sk">{img("skill_" + k, "si", name)}<div><b>{name}</b>{f" <span class=\"tag\">{tag}</span>" if tag else ""}<div class="sub">{note}</div></div></li>'


ACTIVES = "".join([
    skill("throw_shuriken", "Throw Shuriken → EX", f"The only attack. All shots on one target, +4% per hit up to ×1.76. Target ≈ Lv {LV['shuriken']}.", "no limit"),
    skill("signum_crucis", "Signum Crucis", f"Plagiarism (Beholder Master). Not an attack, so it keeps Devotion's free slots. Target ≈ Lv {LV['plag']}.", "no limit"),
    skill("ninja_aura", "Ninja Aura → EX", f"Adds STR and INT to run stats (x1.4 with Grace). Target ≈ Lv {LV['aura']}.", "no limit"),
    skill("mirror_image", "Mirror Image → EX", "5 + count shadows (21 here). Levels past EX add nothing: count doesn't scale.", "limit EX 1"),
    skill("first_aid", "First Aid", "Heal and barrier for the run. Not an attack.", "limit 5"),
    '<li class="sk empty"><span class="ic ph"></span><div><b>Slot 6: leave empty</b><div class="sub">An empty slot is a free slot for Devotion. Throw Huuma EX here costs ×0.958 if you want crowd clear.</div></div></li>',
])
PASSIVES = "".join([
    skill("left_hand_mastery", "Left Hand Mastery", f"Off-hand share 0.5 + this. Over-levels with no cap: the single best pick after Lv ~250. Target ≈ Lv {LV['lhm']}.", "no limit"),
    skill("shuriken_training", "Shuriken Training", f"Evolves Throw Shuriken. Throw damage over-levels. Target ≈ Lv {LV['training']}.", "no limit"),
    skill("cicada_skin_shed", "Cicada Skin Shed", "Evolves Mirror Image. Dodges per minute for the run.", "limit 5"),
    skill("ninja_mastery", "Ninja Mastery", "Evolves Ninja Aura. Haste is already near the soft cap.", "limit 5"),
    skill("right_hand_mastery", "Right Hand Mastery", "Filler (basic attacks).", "limit 1"),
    skill("meikyou_shisui", "Meikyou Shisui", "Filler.", "limit 1"),
])
BANISH = "".join(f'<span class="bn">{img("skill_" + k, "bi", n)}{n}</span>' for k, n in [
    ("kunai_explosion", "Kunai Explosion"), ("kunai_splash", "Kunai Splash"), ("moonlight_fantasy", "Moonlight Fantasy"), ("cross_slash", "Cross Slash"),
    ("killing_strike", "Final Strike"), ("exploding_dragon", "Exploding Dragon"), ("huuma_storm", "Huuma Storm"), ("throw_huuma", "Throw Huuma"),
    ("flaming_petals", "Flaming Petals")]) + "".join(f'<span class="bn stat">{s}</span>' for s in ["STR", "INT", "AGI"])

PRIO = [("Throw Shuriken", "No limit"), ("Shuriken Training", "No limit"), ("Mirror Image", "1 (after EX)"), ("Cicada Skin Shed", "5"),
        ("Ninja Aura", "No limit"), ("Ninja Mastery", "5"), ("Signum Crucis", "No limit"), ("Left Hand Mastery", "No limit"),
        ("First Aid", "5"), ("VIT", "17 run points"), ("DEX", "No limit"), ("LUK", "No limit"), ("Right Hand Mastery", "1"), ("Meikyou Shisui", "1")]
prio_rows = "".join(f"<tr><td class='n'>{i + 1}</td><td>{a}</td><td>{b}</td></tr>" for i, (a, b) in enumerate(PRIO))

alt_rows = "".join(
    f"<tr><td>{html.escape(k)}</td><td class='n {'up' if v > 1.001 else 'dn' if v < .999 else ''}'>×{v:.2f}</td></tr>"
    for k, v in sorted(REL.items(), key=lambda kv: -kv[1]))

EFF = D["eff"]
TITLE = "Kagerou Emperium Build"
page = f"""<meta charset="utf-8">
<title>{TITLE}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho+B1:wght@600;800&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@500&display=swap">
<style>
/* Layout: one reading column of plates; the formula strip is the hero, the gear ledger is the centrepiece. */
:root {{
  --bg:#eef1f4; --paper:#ffffff; --ink:#18202b; --muted:#5a6676; --line:#d5dce5;
  --indigo:#2b3a8c; --wind:#0f8f7e; --gold:#a66d00; --warn:#b33a2e; --chip:#e7ecf3;
  --display:"Shippori Mincho B1", Georgia, serif; --body:"Inter", system-ui, sans-serif; --mono:"JetBrains Mono", Consolas, monospace;
}}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{
  --bg:#0f1319; --paper:#171d26; --ink:#e4e9f0; --muted:#97a3b4; --line:#29323f;
  --indigo:#9aa8ff; --wind:#4fd6c2; --gold:#e8b44a; --warn:#ff8b7d; --chip:#212a36; color-scheme:dark }} }}
:root[data-theme="dark"] {{
  --bg:#0f1319; --paper:#171d26; --ink:#e4e9f0; --muted:#97a3b4; --line:#29323f;
  --indigo:#9aa8ff; --wind:#4fd6c2; --gold:#e8b44a; --warn:#ff8b7d; --chip:#212a36; color-scheme:dark }}
body {{ background:var(--bg); color:var(--ink); font:15px/1.55 var(--body); }}
.wrap {{ max-width:1120px; margin:0 auto; padding-left:max(16px, env(safe-area-inset-left,0px)); padding-right:max(16px, env(safe-area-inset-right,0px)); padding-block:28px 48px; display:grid; gap:22px; }}
h1,h2 {{ font-family:var(--display); font-weight:800; margin:0; text-wrap:balance; letter-spacing:.01em; }}
h1 {{ font-size:clamp(28px,5vw,44px); }} h2 {{ font-size:24px; }} h3 {{ font-size:15px; margin:0 0 8px; }}
p {{ margin:0; }} .lede {{ color:var(--muted); max-width:72ch; }}
.eyebrow {{ font:600 12px/1 var(--mono); letter-spacing:.14em; text-transform:uppercase; color:var(--wind); }}
header {{ display:grid; gap:10px; }}
.formula {{ font:500 clamp(13px,2.2vw,17px)/1.6 var(--mono); background:var(--paper); border:1px solid var(--line); border-radius:10px; padding:14px 16px; overflow-x:auto; white-space:nowrap; }}
.formula b {{ color:var(--indigo); }} .formula .w {{ color:var(--wind); }}
.tiles {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:10px; }}
.tile {{ background:var(--paper); border:1px solid var(--line); border-radius:10px; padding:12px 14px; display:grid; gap:2px; }}
.tile .v {{ font:600 22px/1.15 var(--mono); font-variant-numeric:tabular-nums; color:var(--indigo); }}
.tile .l {{ font-size:12.5px; color:var(--muted); }}
section {{ display:grid; gap:12px; }}
.plate {{ background:var(--paper); border:1px solid var(--line); border-radius:10px; padding:16px; min-width:0; }}
.grid2 {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:14px; }}
.tw {{ overflow-x:auto; }}
table {{ border-collapse:collapse; width:100%; font-size:13.5px; }}
th,td {{ text-align:left; padding:8px; border-bottom:1px solid var(--line); vertical-align:middle; }}
th {{ font:600 11px/1.2 var(--mono); text-transform:uppercase; letter-spacing:.08em; color:var(--muted); }}
td.slot {{ color:var(--muted); white-space:nowrap; font-size:12.5px; }}
.it {{ display:flex; gap:10px; align-items:center; min-width:190px; }}
.ic {{ width:32px; height:32px; image-rendering:pixelated; flex:none; }}
.ph {{ display:inline-block; width:32px; height:32px; border-radius:6px; background:var(--chip); }}
.sub {{ color:var(--muted); font-size:12.5px; }}
.cards {{ min-width:180px; }} .cd {{ display:inline-flex; gap:6px; align-items:center; margin:2px 8px 2px 0; }}
.ci {{ width:22px; height:32px; object-fit:cover; border-radius:3px; flex:none; }}
td.pot {{ color:var(--gold); font-size:12.5px; min-width:140px; }} td.note {{ font-size:12.5px; color:var(--muted); min-width:170px; }}
.b {{ font:600 10.5px/1 var(--mono); border:1px solid currentColor; border-radius:4px; padding:2px 4px; margin-left:4px; }}
.b.u {{ color:var(--warn); }} .b.l {{ color:var(--gold); }}
ul.sks {{ list-style:none; margin:0; padding:0; display:grid; gap:10px; }}
.sk {{ display:flex; gap:10px; align-items:flex-start; }} .si {{ width:28px; height:28px; image-rendering:pixelated; flex:none; }}
.sk.empty b {{ color:var(--muted); }}
.tag {{ font:600 10.5px/1 var(--mono); color:var(--wind); border:1px solid currentColor; border-radius:4px; padding:2px 5px; }}
.bns {{ display:flex; flex-wrap:wrap; gap:6px; }}
.bn {{ display:inline-flex; align-items:center; gap:6px; background:var(--chip); border-radius:6px; padding:3px 8px 3px 4px; font-size:13px; text-decoration:line-through; text-decoration-color:var(--warn); }}
.bn.stat {{ padding-left:8px; font-family:var(--mono); }} .bi {{ width:20px; height:20px; image-rendering:pixelated; }}
td.n {{ font-family:var(--mono); font-variant-numeric:tabular-nums; white-space:nowrap; }}
td.n.up {{ color:var(--wind); }} td.n.dn {{ color:var(--warn); }}
.kv {{ display:grid; grid-template-columns:150px 1fr; gap:6px 12px; }} .kv dt {{ color:var(--muted); font-size:13px; }} .kv dd {{ margin:0; }}
@media (max-width:560px) {{ .kv {{ grid-template-columns:1fr; }} }}
ol.steps {{ margin:0; padding-left:20px; display:grid; gap:6px; }}
.warn h3 {{ color:var(--warn); }}
.foot {{ color:var(--muted); font-size:12.5px; }}
code {{ font-family:var(--mono); font-size:12.5px; background:var(--chip); padding:0 4px; border-radius:3px; }}
</style>
<div class="wrap">
<header>
  <p class="eyebrow">Midgard Survivors 0.2.7 · Kagerou / Oboro · Emperium Festival + Hell 15 Oath 37</p>
  <h1>Kagerou Emperium Build</h1>
  <p class="lede">One attack, Throw Shuriken EX, thrown by you and 21 shadows at a single freeze-marked Emperium with Wind kunai. Built from the game's own 0.2.7 code: the damage formula, the Ninja skills, Murasame, the boss freeze mark, Signum, Devotion and every item, card, pact, dish and pet. In the model it does <b>×{R['ratio_old']:.0f}</b> the damage of the old page's Ninja on the Emperium, which is about <b>+{__import__('math').log(R['ratio_old'])/__import__('math').log(1.4):.0f} Emperiums</b> (each ×1.4 is one more).</p>
</header>

<div class="formula">damage/s = <b>(6+C)·(1+0.6·(5+C))</b> shots × <b>{D['casts_s']:.0f}</b> casts/s × hunt ×1.76 × <span class="w">Wind on freeze mark ×1.75·(1+0.7)</span> × Signum (1+{D['frail']:.0f}) × crit ×{D['crit_dmg']:.0f}·1.41 × …</div>

<div class="tiles">
  <div class="tile"><span class="v">{D['shots']:.0f}</span><span class="l">shuriken per cast (16 count, 21 shadows)</span></div>
  <div class="tile"><span class="v">{D['cd']:.2f} s</span><span class="l">cooldown, ×{1+D['dc']:.2f} casts from double cast</span></div>
  <div class="tile"><span class="v">×2.98</span><span class="l">Wind vs freeze mark with Affinity and the Windstorm pet</span></div>
  <div class="tile"><span class="v">×{R['ratio_old']:.0f}</span><span class="l">vs the old page's Ninja, same model</span></div>
</div>

<section>
  <h2>Why it works</h2>
  <div class="grid2">
    <div class="plate"><h3>Count is squared</h3><p>Throw Shuriken EX throws 6 + count shuriken, all at the same target. Soul of Murasame makes each Mirror Image shadow throw the whole volley again at 60%, and you get 5 + count shadows. So one count card adds a shuriken <i>and</i> a shadow: ×1.10 per card. That is why head, upper face, armor and album are all count cards (16 total with the wings).</p></div>
    <div class="plate"><h3>Freeze mark + Wind</h3><p>The Emperium is a boss, so it can't be frozen, but a freeze still puts a <b>freeze mark</b> on it for 1 s. Wind hits on a marked boss count as hitting Water: <b>×1.75</b>. Glacial Heart freezes on 6% of hits (one try every 0.08 s), and you land thousands of hits per second, so the mark is up all the time. The mark also turns on <b>weak bonus</b>: Affinity +50% and the Knight of Windstorm pet +20%. Without Glacial Heart the build drops to <b>×{REL.get('Osiris Ankh instead of Glacial Heart (no freeze mark)',0.34):.2f}</b>.</p></div>
    <div class="plate"><h3>The off-hand has no ceiling</h3><p>A Kagerou can dual wield. The off-hand dagger counts at 0.5 + Left Hand Mastery's off-hand value, and that value over-levels like any bonus, with no cap. By Lv ~{LV['lhm']} the second Venom Knife counts several times over: its damage, grade, cards and Star Potential lines all multiply. Past level ~250 it is the best place for picks.</p></div>
    <div class="plate"><h3>Signum Crucis, not Weapon Perfection</h3><p>Signum's frailty over-levels too, grows with DEX, and Grace makes it ×1.5. At Lv {LV['plag']} it is ×{1+D['frail']:.0f} damage taken on the Emperium. Weapon Perfection in the same slot is ×{REL.get('Plagiarism Weapon Perfection',0.13):.2f}. Signum isn't an attack, so Devotion still sees 5 free slots.</p></div>
  </div>
</section>

<section>
  <h2>Gear</h2>
  <div class="plate tw"><table class="gear"><thead><tr><th>Slot</th><th>Item</th><th>Cards</th><th>Trait</th><th>Star Potential</th><th>Note</th></tr></thead><tbody>{gear_rows}</tbody></table>
  <p class="sub" style="margin-top:10px">Album: 3× Kathryne Keyron. Legendaries used: 2 of 7 (Soul of Murasame, Megingjard), Unique: Glacial Heart. "+7% all stats" won 32 of 33 lines in the optimizer; the off-hand's third line is double cast.</p></div>
</section>

<section class="grid2">
  <div class="plate"><h3>Actives (6)</h3><ul class="sks">{ACTIVES}</ul></div>
  <div class="plate"><h3>Passives (6)</h3><ul class="sks">{PASSIVES}</ul></div>
</section>

<section class="grid2">
  <div class="plate"><h3>Banish (Holy Water)</h3><div class="bns">{BANISH}</div>
    <p class="sub" style="margin-top:10px">Banishing every Kagerou attack makes the job change start Signum Crucis instead of Kunai Explosion, so Throw Shuriken EX stays your only attack (Devotion counts 5 free slots). STR and INT come from Ninja Aura; AGI does nothing here.</p></div>
  <div class="plate"><h3>Upgrade priority</h3><p class="sub" style="margin-bottom:8px">Tick "Slots and evolutions first". "Pick at random" takes the rarest offer, then the higher row.</p>
    <div class="tw"><table><thead><tr><th>#</th><th>Upgrade</th><th>Level limit</th></tr></thead><tbody>{prio_rows}</tbody></table></div></div>
</section>

<section class="grid2">
  <div class="plate"><h3>Stats</h3><dl class="kv">
    <dt>Permanent points</dt><dd>LUK to 19 first, then DEX, VIT 1–2.</dd>
    <dt>Run picks</dt><dd><b>VIT 17</b> first (effective VIT ≥ 50 caps a hit at half your HP), then about <b>DEX {RUN.get('dex',0)} : LUK {RUN.get('luk',0)}</b> by level 400. Never STR, INT or AGI.</dd>
    <dt>At level 400 (model)</dt><dd><code>STR {EFF['str']} · INT {EFF['int']} · DEX {EFF['dex']} · LUK {EFF['luk']} · VIT {EFF['vit']}</code> effective; crit 100%, crit damage ×{D['crit_dmg']:.0f}.</dd>
  </dl></div>
  <div class="plate"><h3>Everything else</h3><dl class="kv">
    <dt>Pacts (festival)</dt><dd><b>Affinity, Grace, Devotion</b>. Obsession + Affinity + Grace is a tie (×{REL.get('pacts obsession + affinity + grace',0.99):.2f}) but breaks if you add a second attack.</dd>
    <dt>Pet</dt><dd><b>Knight of Windstorm</b> (+20% weak bonus). Next best: Fallen Bishop, Dark Lord (×0.94).</dd>
    <dt>Dishes</dt><dd>Twin Spice Skewers, Hwergelmir's Tonic, Lucky Soup.</dd>
    <dt>Kunai</dt><dd><b>High Wind Kunai</b> on the Emperium. Every run starts with all 6 kunai since 0.2.6.</dd>
    <dt>Nakurusa</dt><dd>Both daggers <b>Wind</b> (1,000,000 z each): Wind kunai on a Wind weapon hit ×1.25.</dd>
    <dt>Karma route</dt><dd><b>Niflheim</b>. Open every corrupted chest: each Hel Mark is ×1.08 damage forever in that build, with no cap (20 marks = ×{REL.get('20 Hel marks instead of 15',1.47):.2f} over 15).</dd>
  </dl></div>
</section>

<section class="grid2">
  <div class="plate"><h3>Before you enter the festival</h3><ol class="steps">
    <li>The saved build keeps your level, skills, stats, gear and Hel Marks from the run. It does <b>not</b> store pacts, pet or dishes: those come from your current setup, so set Affinity / Grace / Devotion, Knight of Windstorm and the three dishes before talking to nearQ.</li>
    <li>Load the build in the training ground and press <b>M</b>: on a Throw Shuriken EX row, check element ×1.75 (freeze mark), "situ" well above 1000 and crit ×{D['crit_dmg']:.0f}.</li>
    <li>Stand next to the Emperium so Signum Crucis reaches it; every new Emperium needs a fresh Signum.</li>
  </ol></div>
  <div class="plate warn"><h3>Surviving Hell 15 + Oath 37</h3><ul>
    <li>Oaths raise the plain-hit cap to 298% of max HP. What saves you is the 21 shadows: each one eats a whole hit (half of it when the hit is over 25% max HP), and Mirror Image EX recasts in under 1 s.</li>
    <li>Throw Shuriken EX hunts the toughest monster in range. The crowd dies to Glacial Heart's shatter chains, not to the shuriken. Keep moving.</li>
    <li>Each Hel Mark also makes monsters hit 6% harder and costs 25% HP when you open the chest. Open them when your shadows are up.</li>
    <li>If runs end early: put Throw Huuma EX in slot 6 (×0.96), Angel's Kiss in the lower face (×0.93, +1 life), or a Vampiric trait on two pieces.</li>
  </ul></div>
</section>

<section>
  <h2>What each change costs</h2>
  <div class="plate tw"><table><thead><tr><th>Change from this build (level 400, 15 Hel Marks)</th><th>Festival damage</th></tr></thead><tbody>{alt_rows}</tbody></table></div>
</section>

<section class="plate">
  <h3>How this was worked out</h3>
  <p class="sub">The game's 0.2.7 scripts were decompiled from the installed pack and read directly: <code>damage_enemy</code>, the player's recompute, Throw Shuriken EX and Murasame's shadow volleys, the freeze mark on bosses, Glacial Heart, Signum, Devotion, Left Hand Mastery's off-hand share, equipment refine and tier rules, and the festival (Emperium HP 6,000 × 1.4ⁿ, 60 s). A model of the expected damage per second on the Emperium then picked cards, Star Potential lines, pet, pacts and level-up picks greedily. Assumed: about 3 level-up points per level, Poise broken 30% of the time, freeze mark up 97%. Not modelled: monsters in the run, frame-rate limits on casts, basic attacks and kunai sticks. Treat the numbers as comparisons between choices; the absolute damage depends on your account (tower power, levels, marks).</p>
</section>
<p class="foot">Made for the Midgard Survivors Emperium Festival, game version 0.2.7.</p>
</div>
"""
open(OUT, "w", encoding="utf-8").write(page)
print(len(page) // 1024, "KB")
