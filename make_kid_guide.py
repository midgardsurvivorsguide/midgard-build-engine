import json, html
M = r"<project>\builds\model"
OUT = r"<project>\builds\kagerou-bleed-guide.html"
IC = json.load(open(M + r"\bleed_icons.json"))


def im(key, cls="ic"):
    return f'<img class="{cls}" src="{IC[key]}" alt="">' if key in IC else ""


def cards(*cs):
    return "".join(f'<span class="cd">{im("card_" + c, "ci")}<b>{n}×</b> {name}</span>' for c, n, name in cs)


GEAR = [
    ("Weapon", "kamaitachi", "Kamaitachi", "+10 · grade S · Wind", cards(("argiope", 4, "Argiope")), "Huntress",
     "3× +30% bleed", "Poisons the Emperium on every hit."),
    ("Left hand", "kamaitachi", "Kamaitachi", "+10 · grade S · Wind", cards(("thanatos", 3, "Thanatos"), ("apocalips", 1, "Vesper")), "Huntress",
     "3× +7% all stats", "The secret weapon: Left Hand Mastery makes this dagger count about 8 times!"),
    ("Head", "apple_of_archer", "Apple of Archer", "+10 · grade S", cards(("katrinn", 4, "Kathryne Keyron")), "Huntress",
     "2× +30% bleed, 1× vs bosses", "Each Kathryne = 1 more hit AND 1 more shadow."),
    ("Upper face", "sunglasses", "Sunglasses", "4 slots", cards(("katrinn", 4, "Kathryne Keyron")), "Huntress",
     "2× +30% bleed, 1× vs bosses", "More hits, more shadows."),
    ("Lower face", "fish_in_mouth", "Fish in Mouth", "no cards", "—", "Huntress", "1× vs bosses, 2× +7% all stats",
     "Extra damage on the Emperium."),
    ("Armor", "odin_blessing", "Odin's Blessing", "+10 · grade S · Legendary", cards(("angeling", 2, "Angeling")), "—",
     "3× +7% all stats", "Makes Ninja Aura give you way more STR."),
    ("Cape", "pauldron", "Pauldron", "+10 · grade S", cards(("beelzebub", 2, "Beelzebub"), ("nine_tail", 2, "Nine Tail")), "Huntress",
     "3× +7% all stats", "Beelzebub = more bleeding."),
    ("Shoes", "odin_boots", "Boots of Odin", "+10 · grade S · Legendary", cards(("eddga", 1, "Eddga"), ("kukre", 1, "Kukre")), "—",
     "3× +7% all stats", "Eddga sets the target on fire."),
    ("Accessory", "glacial_heart", "Glacial Heart", "+10 · Unique", cards(("vitata", 2, "Vitata")), "—",
     "3× +7% all stats", "Freezes the Emperium so your Wind hits do almost double!"),
    ("Accessory", "bow_thimble", "Bow Thimble", "+10 · grade S", cards(("vitata", 4, "Vitata")), "Huntress",
     "3× +7% all stats", "Vitata = stronger Ninja Aura."),
    ("Wings", "sword_wings", "Sword Wings", "+10", cards(("apocalips", 2, "Vesper")), "—", "3× +7% all stats",
     "Vesper = more damage and speed."),
    ("Soul", "diabolus_ring", "Soul of Diabolus Ring", "Legendary soul", "—", "—", "—",
     "Poison makes the Emperium take double extra damage."),
]
gear_html = "".join(
    f'<div class="g"><div class="gh">{im("item_" + k, "gi")}<div><div class="slot">{s}</div><div class="gn">{n}</div><div class="gs">{r}</div></div></div>'
    f'<div class="gc">{c}</div><div class="gt"><span>Trait:</span> {t} &nbsp; <span>Star Potential:</span> {p}</div><div class="why">💡 {w}</div></div>'
    for s, k, n, r, c, t, p, w in GEAR)

page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Kagerou Bleed Guide</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="An easy guide to the Kagerou basic-attack bleed build for the Midgard Survivors Emperium Festival (game 0.2.7): gear, cards, skills, stats, pacts and dishes.">
<meta property="og:title" content="Kagerou Bleed Build: the easy guide">
<meta property="og:description" content="Gear, cards, skills, stats, pacts and dishes for the Kagerou bleed build in Midgard Survivors 0.2.7.">
<meta name="theme-color" content="#7a1020">
<style>
@page {{ size:A4; margin:12mm; }}
* {{ box-sizing:border-box; }}
body {{ font-family:"Segoe UI", Arial, sans-serif; color:#1d2433; margin:0; font-size:12.5px; line-height:1.45; }}
.pg {{ page-break-after:always; }} .pg:last-child {{ page-break-after:auto; }}
h1 {{ font-size:34px; margin:0; color:#7a1020; }} h2 {{ font-size:22px; margin:0 0 8px; color:#7a1020; }}
h3 {{ font-size:15px; margin:12px 0 6px; }}
.sub {{ color:#5a6474; }}
.hero {{ background:linear-gradient(135deg,#7a1020,#c23a2b); color:#fff; border-radius:16px; padding:22px; display:flex; gap:18px; align-items:center; }}
.hero h1 {{ color:#fff; }} .hero p {{ margin:6px 0 0; font-size:14px; }}
.hero img {{ width:72px; height:72px; image-rendering:pixelated; }}
.steps {{ display:flex; gap:10px; margin:16px 0; }}
.st {{ flex:1; border:2px solid #f0c9c4; border-radius:14px; padding:12px; background:#fff7f5; text-align:center; }}
.st .n {{ font-size:28px; }} .st b {{ display:block; font-size:15px; margin:4px 0; color:#7a1020; }}
.box {{ border-radius:12px; padding:12px 14px; margin:10px 0; background:#f3f6fb; border:1px solid #dbe3ef; }}
.box.y {{ background:#fff8e1; border-color:#f3dd9b; }} .box.g {{ background:#eefaf1; border-color:#bfe5c9; }} .box.r {{ background:#fdeeee; border-color:#f3c2c2; }}
.ic {{ width:28px; height:28px; image-rendering:pixelated; vertical-align:middle; }}
.grid {{ display:grid; grid-template-columns:1fr 1fr; gap:8px; }}
.g {{ border:1px solid #dbe3ef; border-radius:12px; padding:8px 10px; break-inside:avoid; background:#fff; }}
.gh {{ display:flex; gap:10px; align-items:center; }} .gi {{ width:36px; height:36px; image-rendering:pixelated; }}
.slot {{ font-size:10.5px; text-transform:uppercase; letter-spacing:.06em; color:#8a5a00; font-weight:700; }}
.gn {{ font-weight:700; font-size:14px; }} .gs {{ color:#5a6474; font-size:11px; }}
.gc {{ margin:6px 0 2px; }} .cd {{ display:inline-flex; align-items:center; gap:4px; margin-right:8px; font-size:11.5px; }}
.ci {{ width:16px; height:23px; object-fit:cover; border-radius:2px; }}
.gt {{ font-size:11px; color:#333; }} .gt span {{ color:#8a5a00; font-weight:600; }}
.why {{ font-size:11.5px; margin-top:4px; color:#0f6b3e; }}
table {{ border-collapse:collapse; width:100%; }} td,th {{ padding:6px 8px; border-bottom:1px solid #e3e8f0; text-align:left; vertical-align:middle; }}
th {{ font-size:11px; text-transform:uppercase; color:#5a6474; letter-spacing:.05em; }}
.bar {{ height:12px; border-radius:6px; background:#c23a2b; display:inline-block; vertical-align:middle; }}
.pill {{ display:inline-block; background:#eceff5; border-radius:20px; padding:3px 10px; margin:2px; font-size:11.5px; }}
.pill.x {{ text-decoration:line-through; color:#8a2a2a; background:#fbe4e4; }}
.two {{ display:grid; grid-template-columns:1fr 1fr; gap:10px; }}
.big {{ font-size:15px; font-weight:700; }}
.chk li {{ margin:4px 0; }}
.foot {{ color:#8a93a3; font-size:10px; margin-top:10px; }}
@media screen {{
  html {{ background:#eef1f5; }}
  body {{ max-width:860px; margin:0 auto; padding:16px; font-size:14px; }}
  .pg {{ background:#fff; border-radius:16px; padding:20px; margin:0 0 18px; box-shadow:0 1px 3px rgba(0,0,0,.08); }}
  .foot {{ font-size:12px; }}
}}
/* dark theme (screen only; print and PDF stay light) — warm grays, not black */
@media screen {{
  html.dark {{ background:#262624; color-scheme:dark; }}
  html.dark body {{ color:#e8e6e1; }}
  html.dark .pg {{ background:#30302e; box-shadow:none; border:1px solid #3e3e3b; }}
  html.dark h1, html.dark h2 {{ color:#f08a76; }} html.dark .hero h1 {{ color:#fff; }}
  html.dark .sub, html.dark th, html.dark .gs {{ color:#a9a7a0; }}
  html.dark .st {{ background:#3a302d; border-color:#5b403a; }} html.dark .st b {{ color:#f4a596; }}
  html.dark .box {{ background:#363633; border-color:#4a4945; }}
  html.dark .box.y {{ background:#3a3425; border-color:#5f5331; }}
  html.dark .box.g {{ background:#2b382e; border-color:#43604b; }}
  html.dark .box.r {{ background:#3e2b2b; border-color:#654343; }}
  html.dark .g {{ background:#353532; border-color:#4a4945; }}
  html.dark .slot, html.dark .gt span {{ color:#e3b45c; }} html.dark .gt {{ color:#d3d1cb; }}
  html.dark .why {{ color:#82d39e; }}
  html.dark td, html.dark th {{ border-bottom-color:#46453f; }}
  html.dark .pill {{ background:#42413d; color:#e8e6e1; }} html.dark .pill.x {{ background:#4b2e2e; color:#f2a5a5; }}
  html.dark .foot {{ color:#8f8d86; }}
  .theme {{ position:fixed; top:12px; right:12px; z-index:5; border:1px solid #c9ced8; background:#fff; color:#1d2433; border-radius:20px;
           padding:6px 12px; font:600 12px "Segoe UI", Arial, sans-serif; cursor:pointer; }}
  html.dark .theme {{ background:#3a3a37; color:#e8e6e1; border-color:#55544f; }}
}}
@media print {{ .theme {{ display:none; }} }}
@media screen and (max-width:640px) {{
  .steps, .two, .grid {{ display:block; }} .st, .two > .box, .g {{ margin-bottom:8px; }}
  h1 {{ font-size:26px; }} .hero {{ padding:16px; }} .hero img {{ width:52px; height:52px; }}
  table {{ display:block; overflow-x:auto; }} .bar {{ max-width:90px; }}
}}
</style>
<script>
(function () {{
  var t = null; try {{ t = localStorage.getItem("theme"); }} catch (e) {{}}
  if (t === "dark") document.documentElement.classList.add("dark");
}})();
function toggleTheme() {{
  var d = document.documentElement.classList.toggle("dark");
  try {{ localStorage.setItem("theme", d ? "dark" : "light"); }} catch (e) {{}}
  document.getElementById("themebtn").textContent = d ? "Light mode" : "Dark mode";
}}
</script></head><body>
<button class="theme" id="themebtn" onclick="toggleTheme()">Light mode</button>
<script>if (!document.documentElement.classList.contains("dark")) document.getElementById("themebtn").textContent = "Dark mode";</script>

<section class="pg">
  <div class="hero">{im("skill_left_hand_mastery")}<div><h1>Kagerou Bleed Build</h1>
  <p>The easy guide to breaking tons of Emperiums in the festival.</p></div></div>

  <h2 style="margin-top:18px">How it works (the short version)</h2>
  <div class="steps">
    <div class="st"><div class="n">⚔️</div><b>1. Hit super fast</b>Your basic attack hits many, many times every second. Your shadows copy every hit.</div>
    <div class="st"><div class="n">🩸</div><b>2. Every hit cuts</b>Each hit makes the target bleed. The bleed "saves up" damage.</div>
    <div class="st"><div class="n">💥</div><b>3. BOOM!</b>After 5 cuts, all the saved damage explodes at once. That's 96% of your damage!</div>
  </div>

  <div class="box y"><span class="big">The 3 golden rules</span>
  <ol style="margin:6px 0 0; padding-left:20px">
    <li><b>Left Hand Mastery is your best skill.</b> Put almost every level-up into it.</li>
    <li><b>Only basic attacks.</b> Banish all the throwing and ninja skills so the game never offers them.</li>
    <li><b>The run makes your festival build.</b> The stronger you finish the run (level, Hel Marks), the more Emperiums you break.</li>
  </ol></div>

  <h3>Why these pieces work together</h3>
  <div class="two">
    <div class="box">{im("item_kamaitachi")} <b>Two daggers.</b> The dagger in your left hand gets stronger with every Left Hand Mastery level. At high levels it counts like 8 daggers!</div>
    <div class="box">{im("card_katrinn")} <b>Kathryne Keyron + Angeling cards</b> give +1 hit per swing <i>and</i> +1 shadow. More shadows = more hits = more bleeding.</div>
    <div class="box">{im("item_glacial_heart")} <b>Glacial Heart</b> keeps freezing the Emperium. Your Wind daggers hit frozen targets much harder.</div>
    <div class="box">{im("item_diabolus_ring")} <b>Argiope cards + Diabolus Ring</b> poison the target. Every poison stack makes it take more damage from everything.</div>
  </div>
</section>

<section class="pg">
  <h2>Your gear</h2>
  <p class="sub" style="margin:0 0 8px">Everything is +10 and grade S where it can be. "Star Potential" lines should be perfect (Legendary).</p>
  <div class="grid">{gear_html}</div>
  <div class="box" style="margin-top:8px">📒 <b>Album cards:</b> {im("card_angeling","ci")} Angeling · {im("card_katrinn","ci")} Kathryne Keyron · {im("card_argiope","ci")} Argiope · {im("card_skel_soldier","ci")} Soldier Skeleton</div>
</section>

<section class="pg">
  <h2>Skills: where your level-ups go</h2>
  <p class="sub" style="margin:0 0 6px">Every level-up gives you picks. This is roughly how a level 400 run should end up:</p>
  <table>
    <tr><th>Skill</th><th>Target level</th><th></th><th>Why</th></tr>
    <tr><td>{im("skill_left_hand_mastery")} <b>Left Hand Mastery</b></td><td><b>~460 (no limit!)</b></td><td><span class="bar" style="width:150px"></span></td><td>Bigger bleed explosions, stronger left dagger, more double hits.</td></tr>
    <tr><td>{im("skill_ninja_aura")} <b>Ninja Aura EX</b></td><td>~150</td><td><span class="bar" style="width:50px"></span></td><td>Free STR (STR = more damage).</td></tr>
    <tr><td>{im("skill_mirror_image")} <b>Mirror Image EX</b></td><td>~140 then stop</td><td><span class="bar" style="width:46px"></span></td><td>Shadows copy your hits. After ~145 it gets weak, so stop.</td></tr>
    <tr><td>{im("skill_signum_crucis")} <b>Signum Crucis</b></td><td>~140 then stop</td><td><span class="bar" style="width:46px"></span></td><td>Makes the Emperium take way more damage.</td></tr>
    <tr><td>{im("skill_first_aid")} First Aid</td><td>4</td><td></td><td>Heals you during the run.</td></tr>
    <tr><td>{im("skill_cicada_skin_shed")} Cicada Skin Shed</td><td>3</td><td></td><td>Dodges a hit sometimes.</td></tr>
    <tr><td>{im("skill_right_hand_mastery")} Right Hand Mastery</td><td>1</td><td></td><td>Level 1 is enough.</td></tr>
  </table>

  <h3>Stats</h3>
  <div class="two">
    <div class="box g"><b>✅ Put points in:</b> AGI, DEX and LUK, about the same in each (around 80–90 each at level 400). VIT about 50–70 if you need to survive.</div>
    <div class="box r"><b>❌ Never:</b> STR and INT. Ninja Aura already gives you tons of both. Banish them at the start of the run!</div>
  </div>

  <div class="box">{im("skill_signum_crucis")} <b>How do I get Signum Crucis?</b> It is not a Ninja skill: you copy it with Plagiarism. Play a Thief (or Rogue / Assassin) run in Rachel Sanctuary and defeat the Beholder Master. Then pick Signum as your shared Plagiarism skill, and it shows up in your Ninja's level-ups.</div>

  <h3>Banish these (Holy Water)</h3>
  <div>{"".join(f'<span class="pill x">{n}</span>' for n in ["Throw Shuriken","Throw Huuma","Flaming Petals","Kunai Explosion","Kunai Splash","Cross Slash","Final Strike","Exploding Dragon","Huuma Storm","Meikyou Shisui","Shuriken Training","STR","INT"])}</div>
  <div class="box y" style="margin-top:10px">⚙️ <b>Upgrade priority tip:</b> put <b>Left Hand Mastery above the stats</b>, and give Mirror Image and Signum a level limit (~145). Otherwise the game spends too many picks on stats.</div>
</section>

<section class="pg">
  <h2>During the run</h2>
  <div class="two">
    <div class="box"><b>Pacts for the run</b><br>{im("pact_blood")} Blood &nbsp; {im("pact_agony")} Agony &nbsp; {im("pact_grace")} Grace<br><span class="sub">Grace helps you heal and survive.</span></div>
    <div class="box"><b>Dishes for the run</b><br>{im("dish_desert_scorpions")} Desert Scorpions &nbsp; {im("dish_mastela_wine")} Mastela Wine &nbsp; + Immortal Stew<br><span class="sub">Stew gives HP for every kill.</span></div>
  </div>
  <div class="box g"><b>Go to Niflheim (dark path) and do this:</b>
    <ul style="margin:4px 0 0; padding-left:20px">
      <li>📦 <b>Open every Corrupt Chest</b> = 1 Hel Mark = +8% damage forever in that build.</li>
      <li>👹 <b>Win the Niflheim MVP raids</b>: each win = a big damage boost (but you also take more damage, careful!).</li>
      <li>⏱️ <b>Survive to 40:00</b>: more time = more levels = more damage.</li>
    </ul></div>
  <div class="box"><b>Which god altars to pray at?</b>
    <table style="margin-top:4px">
      <tr><td>🟢 <b>Valkyrie</b></td><td>Best one! +damage that multiplies everything. Always take it.</td></tr>
      <tr><td>🟢 <b>Freyja</b></td><td>Good: more critical damage.</td></tr>
      <tr><td>🟡 <b>Hel</b></td><td>A little damage, but costs 15% max HP.</td></tr>
      <tr><td>🔴 <b>Odin, Thor, Niflheim, Loki</b></td><td>Skip them: they don't help bleeding at all, but you still get their bad side.</td></tr>
    </table></div>

  <h2 style="margin-top:14px">Before the Emperium Festival</h2>
  <div class="box r"><b>Important:</b> the festival uses your pacts, pet and dishes from <i>right now</i>, not from the run. Change them before you go!</div>
  <div class="two">
    <div class="box y"><b>Festival pacts</b><br>{im("pact_blood")} Blood &nbsp; {im("pact_agony")} Agony &nbsp; {im("pact_affinity")} Affinity<br><span class="sub">Break Grace, take Affinity (Elements tab).</span></div>
    <div class="box y"><b>Festival dishes</b><br>{im("dish_steamed_tongue")} Steamed Tongue &nbsp; {im("dish_desert_scorpions")} Desert Scorpions &nbsp; {im("dish_mastela_wine")} Mastela Wine</div>
  </div>
  <ul class="chk">
    <li>☐ Pet: <b>Knight of Windstorm</b> {im("card_knight_of_windstorm","ci")}</li>
    <li>☐ <b>Death Sentence ON</b> in settings (+30% vs bosses, and the Emperium is a boss)</li>
    <li>☐ Save the pacts and dishes as a set called "Festival", so switching is one click next time</li>
    <li>☐ After the festival, switch back to your run set (Grace + Immortal Stew)</li>
  </ul>
  <p class="foot">Made for Midgard Survivors 0.2.7. Every ×1.4 more damage = 1 more Emperium broken. The numbers come from the game's 0.2.7 files; your result depends on your account (level, Hel Marks, refines). Good luck!</p>
</section>
</body></html>"""
open(OUT, "w", encoding="utf-8").write(page)
import os
SITE = os.path.join(os.path.dirname(OUT), "site", "index.html")
os.makedirs(os.path.dirname(SITE), exist_ok=True)
open(SITE, "w", encoding="utf-8").write(page)
print(len(page) // 1024, "KB")
