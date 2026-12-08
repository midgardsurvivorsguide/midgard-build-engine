import json, html, re, math
S = r"<home>\AppData\Local\Temp\claude\1224b3864cac2da5\e2b42803-8d04-432d-8def-8f279efc09bb\scratchpad"
NINJA = r"<project>\builds\ninja-emperium-0.2.7.html"
OUT = r"<project>\builds\champion-emperium-0.2.7.html"
IC = json.load(open(S + r"\champ_icons.json"))
B = json.load(open(S + r"\champ_400.json")); D = B["detail"]; LV = B["lv"]; RUN = B["run"]
REL = json.load(open(S + r"\champ_rel.json")); RATIO = REL.pop("__ratio_old")
style = re.search(r"<style>.*?</style>", open(NINJA, encoding="utf-8").read(), re.S).group(0)
style = style.replace("--wind:#0f8f7e", "--wind:#0f8f7e")  # same palette as the Ninja page (series look)


def img(key, cls="ic", alt=""):
    src = IC.get(key)
    return f'<img class="{cls}" src="{src}" alt="{html.escape(alt)}" width="32" height="32">' if src else '<span class="ic ph"></span>'


def cards(*cs):
    return "".join(f'<span class="cd">{img("card_" + c, "ci", n)}<span>{n}</span></span>' for c, n in cs)


L = "<span class='b l'>Legendary</span>"; U = "<span class='b u'>Unique</span>"
GEAR = [
    ("Weapon", "item_hurricane_fury", f"Hurricane Fury {L}", "+10 · S · 0+2", cards(("vanberk", "2× Vanberk")), "—", "3× +7% all stats", "Asura cooldown uses all your haste, floor 1 s; a ghost Asura at 50% every 3 s. Nakurusa: <b>Wind</b>"),
    ("Shield", "item_bradium_shield", f"Bradium Shield {L}", "+10 · S · 0+2", cards(("golden_bug", "2× Golden Thief Bug")), "—", "3× +7% all stats", "+40% weak bonus, set with the earring"),
    ("Headgear", "item_bradium_helm", f"Bradium Helm {L}", "+10 · S · 0+2", cards(("moonlight", "2× Moonlight Flower")), "—", "3× +7% all stats", "+20% weak bonus"),
    ("Upper face", "item_ifrit_eye", f"Ifrit Eye {L}", "0+2", cards(("katrinn", "2× Kathryne Keyron")), "—", "3× +7% all stats", "+30% vs MVP (the Emperium counts). The 2 count cards keep the freeze mark up"),
    ("Lower face", "item_fish_in_mouth", "Fish in Mouth", "Epic · no cards", "—", "—", "3× +7% all stats", "+16% vs MVP"),
    ("Armor", "item_silk_robe", "Silk Robe", "+10 · S · 3+1", cards(("satan_morroc", "4× Satan Morroc")), "Echo", "3× +7% all stats", ""),
    ("Garment", "item_heavenly_maiden_robe", "Heavenly Maiden Robe", "+10 · S · 3+1", cards(("nine_tail", "4× Nine Tail")), "Echo", "3× +7% all stats", "+15% buff power per card (Signum, Blessing, Critical Explosion)"),
    ("Footgear", "item_crystal_pumps", "Crystal Pumps", "+10 · S · 3+1", cards(("eddga", "4× Eddga")), "Echo", "3× +7% all stats", ""),
    ("Accessory", "item_glacial_heart", f"Glacial Heart {U}", "+10 · 0+2", cards(("vitata", "2× Vitata")), "—", "3× +7% all stats", "Freezes mark the Emperium: Wind Asura ×1.75"),
    ("Accessory", "item_bradium_earring", f"Bradium Earring {L}", "+10 · 0+2", cards(("vitata", "2× Vitata")), "—", "3× +7% all stats", "Bradium set: +10% damage, +30% weak bonus"),
    ("Wings", "item_sword_wings", "Sword Wings (Hel)", "+10", cards(("satan_morroc", "2× Satan Morroc")), "—", "3× +7% all stats", "+1 count, stat cap 19, MVP cards ×1.3"),
    ("Soul", "item_odin_blessing", f"Soul of Odin's Blessing {L}", "—", "—", "—", "—", "+50% buff power"),
]
gear_rows = "".join(
    f'<tr><td class="slot">{s}</td><td><div class="it">{img(k, "ic", re.sub("<.*?>", "", n))}<div><b>{n}</b><div class="sub">{r}</div></div></div></td>'
    f'<td class="cards">{c}</td><td>{t}</td><td class="pot">{p}</td><td class="note">{note}</td></tr>' for s, k, n, r, c, t, p, note in GEAR)


def skill(k, name, note="", tag=""):
    t = f' <span class="tag">{tag}</span>' if tag else ""
    return f'<li class="sk">{img("skill_" + k, "si", name)}<div><b>{name}</b>{t}<div class="sub">{note}</div></div></li>'


ACT = "".join([
    skill("asura_strike", "Asura Strike → EX", f"The only attack. One huge hit per second on the Emperium, ×(1 + 0.023·HP^0.6). Target ≈ Lv {LV['asura']}.", "no limit"),
    skill("signum_crucis", "Signum Crucis → EX", f"Bosses take ×1.5 frailty; DEX, buff power and Grace raise it. Target ≈ Lv {LV['signum']}.", "no limit"),
    skill("lex_aeterna", "Lex Aeterna", f"Plagiarism (Fallen Bishop). Multiplies the next skill hit, so every Asura. Target ≈ Lv {LV['lex']}.", "no limit"),
    skill("blessing", "Blessing", f"+damage, over-levels. Target ≈ Lv {LV['blessing']}.", "no limit"),
    skill("critical_explosion", "Critical Explosion", "Crit +10%, crit damage +70% at Lv 5, and doubles sphere charge per hit.", "limit 10"),
    skill("steel_body", "Steel Body", "Survival in the run: up to 75% less damage taken, grows with DEX. Not an attack.", "limit 5"),
])
PAS = "".join([
    skill("call_spirits", "Call Spirits", "Evolves Asura; 5 spirit spheres.", "limit 5"),
    skill("divine_judgment", "Divine Judgment", "Evolves Signum Crucis.", "limit 5"),
    skill("triple_attack", "Raging Trifecta Blow", "Combo hits count as basic attacks: they charge spheres and roll freezes without spending Lex.", "limit 1"),
    skill("chain_combo", "Raging Quadruple Blow", "More combo hits.", "limit 1"),
    skill("combo_finish", "Raging Thrust", "More combo hits.", "limit 1"),
    skill("iron_hand", "Iron Fists", "Filler.", "limit 1"),
])
BAN = "".join(f'<span class="bn">{img("skill_" + k, "bi", n)}{n}</span>' for k, n in [
    ("holy_light", "Holy Light"), ("heal", "Heal"), ("ruwach", "Ruwach"), ("increase_agi", "Increase AGI"), ("investigate", "Occult Impaction"), ("chain_crush", "Chain Crush Combo")])
PRIO = [("Asura Strike", "No limit"), ("Signum Crucis", "No limit"), ("Lex Aeterna", "No limit"), ("Call Spirits", "5"), ("Divine Judgment", "5"),
        ("Blessing", "No limit"), ("Critical Explosion", "10"), ("Steel Body", "5"), ("AGI", "5 run points"), ("DEX", "No limit"),
        ("STR", "No limit"), ("LUK", "No limit"), ("VIT", "No limit"), ("INT", "20 run points"), ("Raging Trifecta Blow", "1"),
        ("Raging Quadruple Blow", "1"), ("Raging Thrust", "1"), ("Iron Fists", "1")]
prio_rows = "".join(f"<tr><td class='n'>{i + 1}</td><td>{a}</td><td>{b}</td></tr>" for i, (a, b) in enumerate(PRIO))
alt_rows = "".join(f"<tr><td>{html.escape(k)}</td><td class='n {'up' if v > 1.001 else 'dn' if v < .999 else ''}'>×{v:.2f}</td></tr>"
                   for k, v in sorted(REL.items(), key=lambda kv: -kv[1]))
EFF = D["eff"]; emp = math.log(RATIO) / math.log(1.4)

page = f"""<meta charset="utf-8">
<title>Champion Emperium Build</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho+B1:wght@600;800&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@500&display=swap">
{style}
<div class="wrap">
<header>
  <p class="eyebrow">Midgard Survivors 0.2.7 · Monk → Champion (reborn) · Emperium Festival + Hell 15 Oath 37</p>
  <h1>Champion Emperium Build</h1>
  <p class="lede">One Asura Strike EX every second on a freeze-marked Emperium, with Lex Aeterna and Signum Crucis on every hit and a full Bradium weak-element set. Worked out from the game's own 0.2.7 code, the same way as the Kagerou build. In the model it does <b>×{RATIO:.0f}</b> the Emperium damage of the old page's Acolyte, about <b>+{emp:.0f} Emperiums</b>.</p>
</header>
<div class="formula">Asura = 2160·Lv × <b>(0.25+0.15·spheres)</b> × <b>(1+0.023·HP<sup>0.6</sup>)</b> × Lex ×{D['lex']:.0f} × Signum ×{1 + D['signum']:.0f} × <span class="w">Wind on freeze mark ×1.75·(1+{D['weak_bonus']:.1f})</span> × crit ×{D['crit_dmg']:.0f}·1.41 × … every <b>{D['T']:.0f} s</b></div>
<div class="tiles">
  <div class="tile"><span class="v">1.0 s</span><span class="l">Asura cooldown (Hurricane Fury floor)</span></div>
  <div class="tile"><span class="v">×{D['hpf']:.0f}</span><span class="l">from {D['hp'] / 1000:.0f}k max HP</span></div>
  <div class="tile"><span class="v">×{D['elem']:.1f}</span><span class="l">Wind vs freeze mark with +{D['weak_bonus'] * 100:.0f}% weak bonus ({D['freeze_up'] * 100:.0f}% uptime)</span></div>
  <div class="tile"><span class="v">×{RATIO:.0f}</span><span class="l">vs the old page's Acolyte, same model</span></div>
</div>

<section>
  <h2>Why it works</h2>
  <div class="grid2">
    <div class="plate"><h3>One Asura per second</h3><p>Since 0.2.6 Hurricane Fury lets Asura Strike use all your cooldown speed with no diminishing returns, down to 1 s. Asura eats every spirit sphere: 0.25 + 0.15 per sphere. Spheres come back at most one per 0.35 s, so a 1 s Asura fires with about 2.9 spheres. Waiting for 5 spheres is worse: 1.0 every 1.75 s against 0.68 every second. The ghost Asura (50%, once per 3 s) adds about ×1.17.</p></div>
    <div class="plate"><h3>Lex on every Asura</h3><p>Lex Aeterna multiplies the next <i>skill</i> hit on the target and is gone. Asura is your only skill hit: the Monk combos count as basic attacks and leave the mark alone. Banish Chain Crush and Occult Impaction, which are skills and would steal it. Over-levelled, Lex is ×{D['lex']:.0f} with Grace, recast in under a second.</p></div>
    <div class="plate"><h3>Freeze mark + Bradium</h3><p>Asura strikes with the weapon's element, so Hurricane Fury goes Wind at Nakurusa. Glacial Heart freezes on 6% of your hits; on a boss that's a 1 s freeze mark, and Wind on it counts as hitting Water (×1.75). The mark also turns on weak bonus: Bradium Shield +40%, Helm +20%, Earring +20%, the set +30%, Affinity +50%. Basic swings land 2 hits plus 1 per count card, so two Kathryne Keyron and the wings keep the mark at about {D['freeze_up'] * 100:.0f}%.</p></div>
    <div class="plate"><h3>HP is damage</h3><p>Asura EX multiplies by 1 + 0.023·HP<sup>0.6</sup>. Immortal Stew's HP per kill is saved in the build, so run with it, then swap to damage dishes before the festival. VIT, Golden Thief Bug cards and Sword Wings feed it. With {D['hp'] / 1000:.0f}k HP Asura is ×{D['hpf']:.0f}.</p></div>
  </div>
</section>

<section><h2>Gear</h2>
  <div class="plate tw"><table class="gear"><thead><tr><th>Slot</th><th>Item</th><th>Cards</th><th>Trait</th><th>Star Potential</th><th>Note</th></tr></thead><tbody>{gear_rows}</tbody></table>
  <p class="sub" style="margin-top:10px">Album: 3× Vanberk. Legendary slots: all 7 (Hurricane Fury, Bradium Shield, Helm and Earring, Ifrit Eye, Soul of Odin's Blessing, plus Glacial Heart as the Unique). "+7% all stats" won all 33 Star Potential lines.</p></div>
</section>

<section class="grid2">
  <div class="plate"><h3>Actives (6)</h3><ul class="sks">{ACT}</ul></div>
  <div class="plate"><h3>Passives (6)</h3><ul class="sks">{PAS}</ul></div>
</section>
<section class="grid2">
  <div class="plate"><h3>Banish (Holy Water)</h3><div class="bns">{BAN}</div>
    <p class="sub" style="margin-top:10px">Holy Light out so the start skill is Signum Crucis. Chain Crush and Occult Impaction are skill hits that would spend Lex before Asura lands. Asura is your only attack, so Devotion counts 5 free slots.</p></div>
  <div class="plate"><h3>Upgrade priority</h3><p class="sub" style="margin-bottom:8px">Tick "Slots and evolutions first". Over-level returns drop to a quarter after 145 levels past the cap, so past Lv ~146 the picks go to stats.</p>
    <div class="tw"><table><thead><tr><th>#</th><th>Upgrade</th><th>Level limit</th></tr></thead><tbody>{prio_rows}</tbody></table></div></div>
</section>
<section class="grid2">
  <div class="plate"><h3>Stats</h3><dl class="kv">
    <dt>Permanent points</dt><dd>Spread STR, INT, LUK, DEX to the base cap; 1–2 VIT.</dd>
    <dt>Run picks (Lv 400)</dt><dd><b>AGI 5</b> first (attack delay reaches its 0.08 s floor), then about <b>DEX {RUN.get('dex', 0)} · LUK {RUN.get('luk', 0)} · STR {RUN.get('str', 0)} · VIT {RUN.get('vit', 0)} · INT {RUN.get('int', 0)}</b>.</dd>
    <dt>Effective at Lv 400</dt><dd><code>STR {EFF['str']} · INT {EFF['int']} · DEX {EFF['dex']} · LUK {EFF['luk']} · VIT {EFF['vit']} · AGI {EFF['agi']}</code>; crit 100%, crit damage ×{D['crit_dmg']:.0f}, haste {D['haste']:.0f} (Asura needs about 7.3 for the 1 s floor).</dd>
  </dl></div>
  <div class="plate"><h3>Everything else</h3><dl class="kv">
    <dt>Pacts (festival)</dt><dd><b>Affinity, Grace, Devotion</b>. Obsession is worse here (×{REL.get('pacts obsession + affinity + grace', .87):.2f}): a double-cast Asura fires with no spheres and no Lex.</dd>
    <dt>Pet</dt><dd><b>Fallen Bishop</b> (skill +6%, +12% vs bosses); Knight of Windstorm is a near tie.</dd>
    <dt>Dishes</dt><dd>Run: <b>Immortal Stew</b> (its HP stays in the build). Festival: Hwergelmir's Tonic, Lucky Soup, Mastela Fruit Wine.</dd>
    <dt>Nakurusa</dt><dd>Hurricane Fury → <b>Wind</b> (1,000,000 z).</dd>
    <dt>Karma route</dt><dd><b>Niflheim</b>; open every corrupted chest (each Hel Mark ×1.08).</dd>
  </dl></div>
</section>
<section class="grid2">
  <div class="plate"><h3>Before you enter the festival</h3><ol class="steps">
    <li>The saved build keeps level, skills, stats, gear, Hel Marks and Immortal Stew HP. Pacts, pet and dishes come from your current setup: set Affinity / Grace / Devotion, Fallen Bishop and the three damage dishes first.</li>
    <li>Training ground, <b>M</b> on the Asura row: element ×1.75 (freeze mark), Lex in the breakdown, cooldown 1.0 s.</li>
    <li>Signum and Lex need a fresh cast on every new Emperium; stay in range.</li>
  </ol></div>
  <div class="plate warn"><h3>Surviving Hell 15 + Oath 37</h3><ul>
    <li>Steel Body caps at 75% less damage since 0.2.6 and grows with DEX; this build has far more DEX than it needs.</li>
    <li>{D['hp'] / 1000:.0f}k HP and VIT {EFF['vit']} (hit resist at its 50% cap). Asura's leap gives 0.55 s of guard against non-pierce hits.</li>
    <li>Asura jumps into the biggest pack every second; steer away from telegraphed meteors and rifts.</li>
    <li>Kyrie Eleison and Lex Divina are the oaths that hurt this build most. Each Hel Mark makes monsters hit 6% harder.</li>
    <li>If you need a safer run: Osiris's Ankh instead of Glacial Heart costs ×{REL.get('Osiris Ankh (Unique, survival) instead of Glacial Heart', .31):.2f} in the festival, so it's better to use Angel's Kiss (×{REL.get("Angel's Kiss (+1 life) instead of Fish in Mouth, Sunglasses in the upper face", .89):.2f}).</li>
  </ul></div>
</section>
<section><h2>What each change costs</h2>
  <div class="plate tw"><table><thead><tr><th>Change from this build (level 400, 15 Hel Marks, 11,000 Stew HP)</th><th>Festival damage</th></tr></thead><tbody>{alt_rows}</tbody></table></div>
</section>
<section class="plate"><h3>How this was worked out</h3>
  <p class="sub">From the decompiled 0.2.7 scripts: <code>asura_strike</code> (sphere factor, HP factor, target choice), Hurricane Fury's cooldown rule and ghost, <code>take_spheres</code>/<code>sphere_hit</code> (14 hits per sphere, doubled under Critical Explosion, one per 0.35 s), the Lex and Signum casts, basic swings (2 damage events per swing plus count, 0.08 s floor), Monk combos (basic-attack hits), Glacial Heart's freeze roll and the boss freeze mark, Bradium items and set, and the festival rules (the Emperium is a boss, takes vs-MVP damage, never takes Poise). A greedy optimizer then picked gear per slot, cards, Star Potential, soul, pet, dishes and level-up picks. Assumed: about 3 level-up points per level, 11,000 flat HP from Immortal Stew (about 30,000 kills), Lex recast before every Asura. Treat the numbers as comparisons between choices.</p>
</section>
<p class="foot">Made for the Midgard Survivors Emperium Festival, game version 0.2.7.</p>
</div>
"""
open(OUT, "w", encoding="utf-8").write(page)
print(len(page) // 1024, "KB")
