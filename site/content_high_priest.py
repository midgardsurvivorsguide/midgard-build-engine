"""High-Priest Quadrille guide (EN / PT / ES / zh-TW): Heal smite x Lex Aeterna, build by Mochi (Discord thread, patch 0.2.8).
Gear, priority, pacts and notes from Mochi's post and replies; mechanics checked against the 0.2.8 game code
(see builds/high-priest-quadrille-thread.md). A Hell 15 / Glast Heim build: no Emperium Festival numbers on this page."""
import json, os

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NM = json.load(open(os.path.join(M, "heal_names.json"), encoding="utf-8"))


def ico(key, cls=""):
    return f'<i class="ico i-{key} {cls}"></i>'


def T(en, pt, es, zh):
    return {"en": en, "pt": pt, "es": es, "zh": zh}


def nm(kind, key, fallback=None):
    return NM.get(f"{kind}:{key}", {}).get("en", fallback or key.replace("_", " ").title())


def cards(*cs):
    return "".join(f'<span class="cd">{ico("card_" + c, "cardic")}<b>{n}×</b> {name}</span>' for c, n, name in cs)


SLOT = {"weapon": T("Weapon", "Arma", "Arma", "武器"), "shield": T("Shield", "Escudo", "Escudo", "盾牌"),
        "head": T("Head", "Cabeça", "Cabeza", "頭部"), "mid": T("Face", "Rosto", "Cara", "臉部"), "low": T("Mouth", "Boca", "Boca", "嘴部"),
        "armor": T("Armor", "Armadura", "Armadura", "鎧甲"), "garment": T("Cape", "Capa", "Capa", "披肩"),
        "shoes": T("Shoes", "Sapatos", "Zapatos", "鞋子"), "acc": T("Accessory ×2", "Acessório ×2", "Accesorio ×2", "飾品 ×2"),
        "wings": T("Wings", "Asas", "Alas", "翅膀"), "soul": T("Soul", "Alma", "Alma", "靈魂")}
RES = "Resonant"
LEG = T("Legendary", "Lendária", "Legendaria", "傳說")

GEAR = [
    ("weapon", "morning_star", "Morning Star", "", cards(("mastering", 4, "Mastering")), RES,
     T("The engine: each Mastering gives an 8% chance to cast Heal on a basic attack, and the Soul of Quadrille turns that Heal into a holy explosion.",
       "O motor: cada Mastering dá 8% de chance de lançar Heal no ataque básico, e a Soul of Quadrille transforma esse Heal numa explosão sagrada.",
       "El motor: cada Mastering da un 8% de probabilidad de lanzar Heal con el ataque básico, y la Soul of Quadrille convierte ese Heal en una explosión sagrada.",
       "核心：每張 Mastering 讓普攻有 8% 機率施放治療，Quadrille 之魂把治療變成神聖爆炸。")),
    ("head", "flame_lord_crown", "Crown of the Flame Lord", LEG, cards(("katrinn", 2, "Kathryne Keyron")), "—",
     T("Legendary: basic-attack procs trigger 25% more often. With the Flame Lord rings it also counts toward the flame set.",
       "Lendária: os procs do ataque básico saem 25% mais vezes. Com os anéis Flame Lord também conta para o set de chamas.",
       "Legendaria: los procs del ataque básico salen un 25% más a menudo. Con los anillos Flame Lord también cuenta para el set de llamas.",
       "傳說：普攻觸發機率 +25%。與 Flame Lord 戒指一起計入火焰套裝。")),
    ("mid", "elven_ears", "Elven Ears", "", cards(("katrinn", 4, "Kathryne Keyron")), RES,
     T("+5% DEX and +5% INT, the two damage stats of this build.", "+5% de DEX e +5% de INT, os dois atributos de dano desta build.",
       "+5% de DEX y +5% de INT, los dos atributos de daño de esta build.", "+5% DEX 與 +5% INT，本流派的兩個傷害屬性。")),
    ("low", "pipe", "Pipe", "", "—", RES,
     T("+3% to all stats.", "+3% em todos os atributos.", "+3% a todos los atributos.", "全屬性 +3%。")),
    ("armor", "odin_blessing", "Odin's Blessing", LEG, cards(("angeling", 2, "Angeling")), "—",
     T("Legendary: buffs 50% stronger (Blessing, Increase AGI). Angeling: +1 basic-attack hit each.",
       "Lendária: buffs 50% mais fortes (Blessing, Increase AGI). Angeling: +1 golpe no ataque básico cada.",
       "Legendaria: buffs un 50% más fuertes (Blessing, Increase AGI). Angeling: +1 golpe al ataque básico cada una.",
       "傳說：增益效果 +50%（Blessing、Increase AGI）。每張 Angeling：普攻 +1 擊。")),
    ("shield", "golden_bug_shell", "Golden Thief Bug Shell", T("Unique", "Única", "Única", "唯一"), cards(("turtle_champion", 2, "Turtle Champion")), "—",
     T("Survival: blocks 60% of projectile, spell and mechanic damage. Turtle Champion adds block; 2× Golden Thief Bug works too.",
       "Sobrevivência: bloqueia 60% do dano de projéteis, magias e mecânicas. A Turtle Champion soma bloqueio; 2× Golden Thief Bug também serve.",
       "Supervivencia: bloquea el 60% del daño de proyectiles, hechizos y mecánicas. Turtle Champion suma bloqueo; 2× Golden Thief Bug también sirve.",
       "生存：擋下 60% 的投射物、法術與機制傷害。Turtle Champion 增加格擋；2 張 Golden Thief Bug 也可以。")),
    ("garment", "phoenix_mantle", "Phoenix Mantle", LEG, cards(("nine_tail", 2, "Nine Tail")), "—",
     T("Legendary: all your procs hit 25% harder. Part of the flame set with the Flame Lord pieces. Nine Tail adds buff power.",
       "Lendária: todos os seus procs batem 25% mais forte. Faz parte do set de chamas com as peças Flame Lord. A Nine Tail soma buff power.",
       "Legendaria: todos tus procs pegan un 25% más fuerte. Forma parte del set de llamas con las piezas Flame Lord. Nine Tail suma poder de buff.",
       "傳說：所有觸發傷害 +25%。與 Flame Lord 裝備組成火焰套裝。Nine Tail 增加增益效果。")),
    ("shoes", "odin_boots", "Boots of Odin", LEG, cards(("hodremlin", 1, "Hodremlin"), ("eddga", 1, "Eddga")), "—",
     T("Hodremlin poisons and Eddga burns: two ailments that feed the Pact of Agony (+12% damage each).",
       "A Hodremlin envenena e a Eddga queima: dois males que alimentam o Pact of Agony (+12% de dano cada).",
       "Hodremlin envenena y Eddga quema: dos males que alimentan el Pact of Agony (+12% de daño cada uno).",
       "Hodremlin 中毒、Eddga 燃燒：兩種異常狀態疊加痛苦契約（每種 +12% 傷害）。")),
    ("acc", "ring_flame_lord", "Ring of Flame Lord", LEG, cards(("vitata", 2, "Vitata")), "—",
     T("Legendary: basic-attack procs trigger 50% more often and hit 20% harder. Vitata casts Heal when you are hit.",
       "Lendária: os procs do ataque básico saem 50% mais vezes e batem 20% mais forte. A Vitata lança Heal quando você apanha.",
       "Legendaria: los procs del ataque básico salen un 50% más a menudo y pegan un 20% más fuerte. Vitata lanza Heal al recibir golpes.",
       "傳說：普攻觸發機率 +50%、觸發傷害 +20%。Vitata 受擊時施放治療。")),
    ("wings", "sword_wings", "Wings", "", cards(("beelzebub", 2, "Beelzebub")), "—",
     T("Beelzebub: bleeding on basic attacks, the third ailment for Agony, and about 9% of the damage in Mochi's run.",
       "Beelzebub: sangramento no ataque básico, o terceiro mal para o Agony, e cerca de 9% do dano na run do Mochi.",
       "Beelzebub: sangrado con el ataque básico, el tercer mal para Agony, y cerca del 9% del daño en la partida de Mochi.",
       "Beelzebub：普攻造成流血，痛苦契約的第三種異常，約佔 Mochi 通關傷害的 9%。")),
    ("soul", "soul_quadrille", "Soul of Quadrille", T("Legendary soul", "Alma lendária", "Alma legendaria", "傳說之魂"), "—", "—",
     T("Heal also smites: a holy burst for three times what it heals. Lex Aeterna then multiplies those bursts.",
       "O Heal também golpeia: uma explosão sagrada de três vezes o que ele cura. O Lex Aeterna multiplica essas explosões.",
       "El Heal también golpea: una explosión sagrada de tres veces lo que cura. Lex Aeterna multiplica esas explosiones.",
       "治療同時造成神聖爆炸，傷害為治療量的三倍。Lex Aeterna 再放大這些爆炸。")),
]

TOC = [("about", T("This build", "Esta build", "Esta build", "這個流派")),
       ("how", T("How it works", "Como funciona", "Cómo funciona", "運作原理")),
       ("gear", T("Gear", "Equipamento", "Equipo", "裝備")), ("pet", T("Pet and Plagiarism", "Pet e Plagiarism", "Mascota y Plagiarism", "寵物與剽竊")),
       ("skills", T("Skills and stats", "Skills e atributos", "Habilidades y atributos", "技能與能力值")),
       ("priority", T("Upgrade priority", "Prioridade de upgrades", "Prioridad de mejoras", "強化優先順序")),
       ("run", T("During the run", "Durante a run", "Durante la partida", "遊戲中"))]

# Mochi's priority screenshot, with the UPDATE (Increase AGI 5 -> 10)
PRIO = [(None, "LUK", "100"), ("divine_judgment", "Judgment of Asgard", "1"), ("aspersio", "Aspersio", "1"), ("mace_mastery", "Mace Mastery", "1"),
        (None, "DEX", "∞"), ("signum_crucis", "Signum Crucis", "150"), ("meltdown", "Meltdown", "150"), ("lex_aeterna", "Lex Aeterna", "150"),
        ("blessing", "Blessing", "50"), ("heal", "Heal", "150"), (None, "INT", "100"), ("increase_agi", "Increase AGI", "10")]
# Mochi's result screen (Glast Heim Hell 15, Base Lv 555)
FINAL = [("heal", "Heal", 152), ("lex_aeterna", "Lex Aeterna", 152), ("meltdown", "Meltdown", 152), ("signum_crucis", "Signum Crucis", 150),
         ("blessing", "Blessing", 52), ("increase_agi", "Increase AGI", "6 → 10"), ("divine_judgment", "Judgment of Asgard", 3),
         ("aspersio", "Aspersio", 1), ("mace_mastery", "Mace Mastery", 1)]
BANISH = ["STR", "AGI", "VIT", "Holy Light", "Ruwach", "Magnus Exorcismus", "Sanctuary", "Magnificat", "Assumptio"]


def body(L):
    tr = lambda en, pt, es, zh: {"en": en, "pt": pt, "es": es, "zh": zh}[L]
    H = {i: x[L] for i, x in TOC}
    toc = f'<nav class="toc" aria-label="Contents"><b>{tr("Contents", "Conteúdo", "Contenido", "目錄")}</b>' + "".join(
        f'<a href="#{L}-{i}">{x[L]}</a>' for i, x in TOC) + "</nav>"
    pot = tr("All stats, Crit Damage", "Todos os atributos, Dano crítico", "Todos los atributos, Daño crítico", "全屬性、暴擊傷害")
    gear = "".join(
        f'<div class="g"><div class="gh">{ico("item_" + k)}<div><div class="slot">{SLOT[s][L]}</div><div class="gn">{n}</div><div class="gs">{r if isinstance(r, str) else r[L]}</div></div></div>'
        f'<div class="gc">{c}</div><div class="gt"><span>Trait</span> {t} &nbsp; <span class="purple">Star Potential</span> {pot if s != "soul" else "—"}</div><div class="why">{w[L]}</div></div>'
        for s, k, n, r, c, t, w in GEAR)
    final = "".join(f"<tr><td>{ico('skill_' + k, 'small')} <b>{n}</b></td><td class='n'>{v}</td></tr>" for k, n, v in FINAL)
    nolim = tr("no limit", "sem limite", "sin límite", "無上限")
    prio = "".join(f"<tr><td class='n'>{i + 1}</td><td>{ico('skill_' + k, 'small') if k else ''} <b>{n}</b></td>"
                   f"<td class='n'>{nolim if lim == '∞' else lim}</td><td class='n'>{'—' if lim == '∞' else tr('yes', 'sim', 'sí', '是')}</td></tr>"
                   for i, (k, n, lim) in enumerate(PRIO))
    banish = "".join(f'<span class="pill x">{n}</span>' for n in BANISH)
    pacts = " · ".join(f'{ico("pact_" + p)} {nm("pact", p)}' for p in ("overload", "agony", "grace"))
    dishes = " · ".join(f'{ico("dish_" + d)} {n}' for d, n in (("mastela_wine", "Mastela Fruit Wine"), ("immortal_stew", "Immortal Stew"), ("steamed_tongue", "Steamed Tongue")))
    return f"""{toc}
<header class="hero">{ico('skill_lex_aeterna', 'heroic')}<div><h1>{tr("High-Priest Quadrille: Heal Smite x Lex Aeterna", "High-Priest Quadrille: Heal Smite x Lex Aeterna", "High-Priest Quadrille: Heal Smite x Lex Aeterna", "High-Priest Quadrille：治療神擊 x Lex Aeterna")}</h1>
<p>{tr("A High Priest that clears Hell 15 with Heal procs: the Soul of Quadrille turns every Heal into a holy explosion, and Lex Aeterna multiplies those explosions by about ×20.",
       "Um High Priest que fecha o Hell 15 com procs de Heal: a Soul of Quadrille transforma cada Heal numa explosão sagrada, e o Lex Aeterna multiplica essas explosões por cerca de ×20.",
       "Un High Priest que supera Hell 15 con procs de Heal: la Soul of Quadrille convierte cada Heal en una explosión sagrada, y Lex Aeterna multiplica esas explosiones por cerca de ×20.",
       "以治療觸發打完 Hell 15 的神官：Quadrille 之魂讓每次治療變成神聖爆炸，Lex Aeterna 再把爆炸放大約 ×20。")}</p>
<p class="credit"><span class="credit-k">{tr("Build by", "Build por", "Build de", "流派作者")}</span><b>Mochi</b></p></div></header>

<section id="{L}-about"><h2>{H['about']}</h2>
<div class="box y"><h3>{tr("Made for Hell 15", "Feita para o Hell 15", "Hecha para Hell 15", "為 Hell 15 打造")}</h3>{tr("This is a Hell 15 build for maps like Glast Heim, shared by Mochi on the Midgard Survivors Discord. It is not an Emperium Festival build: for the Festival, the Quadrille Champion is still stronger.",
    "Esta é uma build de Hell 15 para mapas como Glast Heim, compartilhada pelo Mochi no Discord do Midgard Survivors. Não é uma build de Emperium Festival: para o Festival, o Quadrille Champion continua mais forte.",
    "Esta es una build de Hell 15 para mapas como Glast Heim, compartida por Mochi en el Discord de Midgard Survivors. No es una build de Emperium Festival: para el Festival, el Quadrille Champion sigue siendo más fuerte.",
    "這是 Mochi 在 Midgard Survivors Discord 分享的 Hell 15 流派，適合 Glast Heim 等地圖。這不是 Emperium Festival 流派：Festival 仍以 Quadrille Champion 更強。")}</div>
<div class="box g"><h3>{tr("Proof: rank 7 in Glast Heim", "Prova: rank 7 em Glast Heim", "Prueba: rank 7 en Glast Heim", "實證：Glast Heim 第 7 名")}</h3>
{tr("Glast Heim, Hell 15, Hard, Frenzy ×2, patch 0.2.8: 40:00, Base Lv 555, 155,690 kills, <b>144,267,661 points, rank 7 of 732</b> High Priests that month. Another player reached rank 4 with the build.",
    "Glast Heim, Hell 15, Hard, Frenzy ×2, patch 0.2.8: 40:00, Base Lv 555, 155.690 abates, <b>144.267.661 pontos, rank 7 de 732</b> High Priests no mês. Outro jogador chegou ao rank 4 com a build.",
    "Glast Heim, Hell 15, Hard, Frenzy ×2, parche 0.2.8: 40:00, Base Lv 555, 155.690 muertes, <b>144.267.661 puntos, rank 7 de 732</b> High Priests ese mes. Otro jugador llegó al rank 4 con la build.",
    "0.2.8 版 Glast Heim Hell 15（Hard、Frenzy ×2）：40:00、Base Lv 555、155,690 擊殺，<b>144,267,661 分，當月 732 名神官中第 7 名</b>。另一位玩家用此流派達到第 4 名。")}</div>
<figure class="shot"><img src="../../assets/shots/hp-quadrille-result.png" alt="Mochi's result: Glast Heim Hell 15, rank 7 of 732, Heal (auto) 61%, Lex Aeterna 24%, Bleeding 9%" loading="lazy" width="1671" height="419"></figure>
</section>

<section id="{L}-how"><h2>{H['how']}</h2>
<div class="flow">
  <div><b>1</b><span class="t">{tr("Heal procs", "Procs de Heal", "Procs de Heal", "治療觸發")}</span>{tr("4 Mastering cast Heal on basic attacks, boosted by the Flame Lord pieces and Resonant traits; 4 Vitata cast it when you are hit.", "4 Mastering lançam Heal no ataque básico, com a ajuda das peças Flame Lord e dos traits Resonant; 4 Vitata lançam quando você apanha.", "4 Mastering lanzan Heal con el ataque básico, potenciados por las piezas Flame Lord y los traits Resonant; 4 Vitata lo lanzan al recibir golpes.", "4 張 Mastering 在普攻時施放治療，Flame Lord 裝備與 Resonant 特性提高觸發；4 張 Vitata 受擊時施放。")}</div>
  <div><b>2</b><span class="t">{tr("Heal explodes", "O Heal explode", "El Heal explota", "治療爆炸")}</span>{tr("The Soul of Quadrille turns each Heal into a holy explosion around you.", "A Soul of Quadrille transforma cada Heal numa explosão sagrada ao seu redor.", "La Soul of Quadrille convierte cada Heal en una explosión sagrada a tu alrededor.", "Quadrille 之魂讓每次治療在周圍造成神聖爆炸。")}</div>
  <div><b>3</b><span class="t">{tr("Lex Aeterna multiplies", "O Lex Aeterna multiplica", "Lex Aeterna multiplica", "Lex Aeterna 放大")}</span>{tr("With Aspersio, every 4 basic hits mark a monster with Lex Aeterna. The next skill hit on it, a Heal explosion, deals ×20.5 at level 152.", "Com Aspersio, a cada 4 golpes do ataque básico um monstro recebe a marca do Lex Aeterna. O próximo golpe de skill nele, uma explosão de Heal, causa ×20,5 no nível 152.", "Con Aspersio, cada 4 golpes del ataque básico marcan a un monstruo con Lex Aeterna. El siguiente golpe de habilidad, una explosión de Heal, hace ×20,5 al nivel 152.", "有 Aspersio 時，每 4 次普攻會在怪物身上留下 Lex Aeterna 標記。下一次技能命中（治療爆炸）在 152 級造成 ×20.5。")}</div>
</div>
<ul class="tips">
  <li>{tr("<b>Why Aspersio and Mace Mastery at level 1.</b> Aspersio is what lets basic attacks place Lex Aeterna. Mace Mastery makes your basic attack and its procs use INT instead of STR, so INT boosts the Heal explosions.", "<b>Por que Aspersio e Mace Mastery no nível 1.</b> O Aspersio é o que deixa o ataque básico colocar o Lex Aeterna. A Mace Mastery faz o ataque básico e os procs usarem INT no lugar de STR, então a INT aumenta as explosões de Heal.", "<b>Por qué Aspersio y Mace Mastery a nivel 1.</b> Aspersio es lo que permite que el ataque básico ponga Lex Aeterna. Mace Mastery hace que el ataque básico y sus procs usen INT en vez de STR, así que la INT aumenta las explosiones de Heal.", "<b>為何 Aspersio 與 Mace Mastery 只要 1 級。</b>Aspersio 讓普攻能施加 Lex Aeterna。Mace Mastery 讓普攻與其觸發改用 INT 取代 STR，INT 因此提升治療爆炸。")}</li>
  <li>{tr("<b>No cards that cast other skills.</b> Any other skill hit spends the Lex Aeterna mark on a weak hit. The only procs here are Heal.", "<b>Nada de cartas que lançam outras skills.</b> Qualquer outro golpe de skill gasta a marca do Lex Aeterna num golpe fraco. Os únicos procs aqui são de Heal.", "<b>Nada de cartas que lancen otras habilidades.</b> Cualquier otro golpe de habilidad gasta la marca de Lex Aeterna en un golpe débil. Los únicos procs aquí son de Heal.", "<b>不要用會施放其他技能的卡片。</b>其他技能命中會把 Lex Aeterna 標記浪費在弱攻擊上。這裡只用治療觸發。")}</li>
  <li>{tr("<b>DEX is the main stat.</b> It scales the Heal explosions, Signum Crucis, Meltdown and Blessing. LUK gives crit damage and legendary chance.", "<b>DEX é o atributo principal.</b> Escala as explosões de Heal, o Signum Crucis, o Meltdown e o Blessing. A LUK dá dano crítico e chance de lendário.", "<b>DEX es el atributo principal.</b> Escala las explosiones de Heal, Signum Crucis, Meltdown y Blessing. La LUK da daño crítico y probabilidad de legendario.", "<b>DEX 是主屬性。</b>提升治療爆炸、Signum Crucis、Meltdown 與 Blessing。LUK 提供暴擊傷害與傳說機率。")}</li>
</ul>
</section>

<section id="{L}-gear"><h2>{H['gear']}</h2>
<p class="muted">{tr("Star Potential: all stats and crit damage. Trait: Resonant (procs trigger more often) on the weapon, face and mouth.",
                     "Star Potential: todos os atributos e dano crítico. Trait: Resonant (procs saem mais vezes) na arma, no rosto e na boca.",
                     "Star Potential: todos los atributos y daño crítico. Trait: Resonant (los procs salen más a menudo) en el arma, la cara y la boca.",
                     "星之潛能：全屬性與暴擊傷害。特性：武器、臉部、嘴部用 Resonant（觸發更頻繁）。")}</p>
<div class="grid">{gear}</div>
</section>

<section id="{L}-pet"><h2>{H['pet']}</h2>
<div class="two">
  <div class="box"><h3>Pet</h3>{ico('pet_randgris_fallen')} <b>Fallen Randgris</b> — {tr("+10% damage and +10% crit damage. For more survival, Turtle General.", "+10% de dano e +10% de dano crítico. Para mais sobrevivência, Turtle General.", "+10% de daño y +10% de daño crítico. Para más supervivencia, Turtle General.", "+10% 傷害與 +10% 暴擊傷害。想更耐打可用 Turtle General。")}
  <p class="muted">{tr("Avoid Fallen Bishop here: its ×2 mark replaces the ×20 Lex Aeterna mark.", "Evite o Fallen Bishop aqui: a marca ×2 dele substitui a marca ×20 do Lex Aeterna.", "Evita Fallen Bishop aquí: su marca ×2 reemplaza la marca ×20 de Lex Aeterna.", "這裡避免 Fallen Bishop：牠的 ×2 標記會蓋掉 ×20 的 Lex Aeterna 標記。")}</p></div>
  <div class="box"><h3>Plagiarism</h3>{ico('skill_meltdown')} <b>Meltdown</b> — {tr("copy it from an Archdam with a Thief-line character and set it as the shared skill.", "copie de um Archdam com um personagem da linha Thief e defina como skill compartilhada.", "cópiala de un Archdam con un personaje de la línea Thief y ponla como habilidad compartida.", "用盜賊系角色從 Archdam 複製，並設為共享技能。")}</div>
</div>
</section>

<section id="{L}-skills"><h2>{H['skills']}</h2>
<p class="muted">{tr("Where the skills ended in Mochi's run (Base Lv 555). Increase AGI was later raised to 10 after more testing.", "Onde as skills terminaram na run do Mochi (Base Lv 555). O Increase AGI subiu depois para 10, após mais testes.", "Dónde terminaron las habilidades en la partida de Mochi (Base Lv 555). Increase AGI se subió luego a 10 tras más pruebas.", "Mochi 通關時的技能等級（Base Lv 555）。之後經測試把 Increase AGI 提高到 10。")}</p>
<div class="tw"><table><thead><tr><th>Skill</th><th>{tr("Level", "Nível", "Nivel", "等級")}</th></tr></thead><tbody>{final}</tbody></table></div>
<div class="two">
  <div class="box g"><h3>{tr("Stats", "Atributos", "Atributos", "能力值")}</h3>{tr("LUK to 100, then DEX with no limit, INT to 100. STR and AGI do nothing here: Mace Mastery replaces STR with INT.", "LUK até 100, depois DEX sem limite, INT até 100. STR e AGI não fazem nada aqui: a Mace Mastery troca STR por INT.", "LUK hasta 100, luego DEX sin límite, INT hasta 100. STR y AGI no hacen nada aquí: Mace Mastery cambia STR por INT.", "LUK 到 100，之後 DEX 無上限，INT 到 100。STR 與 AGI 在此無用：Mace Mastery 以 INT 取代 STR。")}</div>
  <div class="box r"><h3>VIT</h3>{tr("Optional, up to 20 if you need more survival. It does not raise the main Heal explosions; it only slightly raises the Heal cast when you are hit.", "Opcional, até 20 se precisar de mais sobrevivência. Não aumenta as explosões principais de Heal; só aumenta um pouco o Heal lançado quando você apanha.", "Opcional, hasta 20 si necesitas más supervivencia. No aumenta las explosiones principales de Heal; solo sube un poco el Heal lanzado al recibir golpes.", "選用，需要生存時最多 20。不會提升主要的治療爆炸，只略微提升受擊時施放的治療。")}</div>
</div>
</section>

<section id="{L}-priority"><h2>{H['priority']}</h2>
<div class="two prio">
  <div><h3>{tr("Upgrade priority", "Prioridade de upgrades", "Prioridad de mejoras", "強化優先順序")}</h3>
  <div class="tw"><table><thead><tr><th>#</th><th>{tr("Upgrade", "Upgrade", "Mejora", "強化")}</th><th>{tr("Level limit", "Limite", "Límite", "上限")}</th><th>{tr("Banish at limit", "Banir no limite", "Desterrar al límite", "達上限放逐")}</th></tr></thead><tbody>{prio}</tbody></table></div>
  <p class="muted">{tr("Judgment of Asgard at level 1 is there so Signum Crucis can evolve into Signum Crucis EX.", "O Judgment of Asgard no nível 1 está aí para o Signum Crucis evoluir para Signum Crucis EX.", "Judgment of Asgard a nivel 1 está para que Signum Crucis evolucione a Signum Crucis EX.", "Judgment of Asgard 1 級是為了讓 Signum Crucis 進化為 Signum Crucis EX。")}</p></div>
  <div><h3>{tr("Banish (Holy Water)", "Banir (Holy Water)", "Desterrar (Holy Water)", "放逐（聖水）")}</h3>
  <p class="muted">{tr("Everything that is not in the priority list is banished at the start.", "Tudo que não está na lista de prioridade é banido no início.", "Todo lo que no está en la lista de prioridad se destierra al inicio.", "不在優先清單中的全部在開局放逐。")}</p><div class="pills">{banish}</div>
  <div class="box y" style="margin-top:10px">{ico('skill_signum_crucis', 'small')} {ico('skill_meltdown', 'small')} {tr("<b>Favourites: Signum Crucis and Meltdown.</b>", "<b>Favoritos: Signum Crucis e Meltdown.</b>", "<b>Favoritos: Signum Crucis y Meltdown.</b>", "<b>最愛：Signum Crucis 與 Meltdown。</b>")}</div></div>
</div>
</section>

<section id="{L}-run"><h2>{H['run']}</h2>
<div class="two">
  <div class="box"><h3>{tr("Pacts", "Pactos", "Pactos", "契約")}</h3>{pacts}
  <p class="muted">{tr("Overload multiplies the procs; Agony grows with poison, burn and bleeding; Grace strengthens your buffs and the Lex Aeterna mark when it is cast.", "O Overload multiplica os procs; o Agony cresce com veneno, queimadura e sangramento; o Grace fortalece seus buffs e a marca do Lex Aeterna quando ele é lançado.", "Overload multiplica los procs; Agony crece con veneno, quemadura y sangrado; Grace refuerza tus buffs y la marca de Lex Aeterna cuando se lanza.", "超載放大觸發；痛苦隨中毒、燃燒、流血疊加；恩典強化增益與施放時的 Lex Aeterna 標記。")}</p></div>
  <div class="box"><h3>{tr("Dishes", "Pratos", "Platos", "料理")}</h3>{dishes}
  <p class="muted">{tr("Immortal Stew for more HP; Steamed Tongue's basic damage also raises the proc damage.", "Immortal Stew para mais HP; o dano básico do Steamed Tongue também aumenta o dano dos procs.", "Immortal Stew para más HP; el daño básico de Steamed Tongue también sube el daño de los procs.", "Immortal Stew 增加 HP；Steamed Tongue 的普攻傷害也提升觸發傷害。")}</p></div>
</div>
<ul class="tips">
  <li>{tr("<b>Valkyrie route.</b> Hel for maximum damage (Mochi measured up to 10× more with every Valkyrie reward and chest); Valhalla for survival if you only want to reach Hel floor 100. Hell 15 Glast Heim also works on the White Valkyrie route.", "<b>Rota das Valquírias.</b> Hel para dano máximo (o Mochi mediu até 10× mais com todas as recompensas e baús das Valquírias); Valhalla para sobrevivência se você só quer chegar ao andar 100 do Hel. Hell 15 em Glast Heim também funciona na rota da Valquíria Branca.", "<b>Ruta de Valquirias.</b> Hel para daño máximo (Mochi midió hasta 10× más con todas las recompensas y cofres de Valquiria); Valhalla para supervivencia si solo quieres llegar al piso 100 de Hel. Hell 15 en Glast Heim también funciona en la ruta de la Valquiria Blanca.", "<b>女武神路線。</b>Hel 追求最大傷害（Mochi 實測拿滿女武神獎勵與寶箱最多 10 倍）；只想到 Hel 第 100 層則選 Valhalla 求生存。Glast Heim Hell 15 走白色女武神路線也可以。")}</li>
  <li>{tr("<b>Tower of Hel variant.</b> Mochi found Lex Aeterna much weaker on high Tower of Hel floors. There, swap Lex Aeterna for <b>Assumptio with a limit of 5</b> (to get Assumptio EX) and banish Aspersio. This version can also AFK farm Hell 15.", "<b>Variante Tower of Hel.</b> O Mochi viu o Lex Aeterna bem mais fraco nos andares altos da Tower of Hel. Lá, troque o Lex Aeterna por <b>Assumptio com limite 5</b> (para pegar o Assumptio EX) e bana o Aspersio. Essa versão também farma Hell 15 em AFK.", "<b>Variante Tower of Hel.</b> Mochi vio Lex Aeterna mucho más débil en los pisos altos de la Tower of Hel. Allí, cambia Lex Aeterna por <b>Assumptio con límite 5</b> (para obtener Assumptio EX) y destierra Aspersio. Esta versión también farmea Hell 15 en AFK.", "<b>Tower of Hel 變體。</b>Mochi 發現 Lex Aeterna 在 Tower of Hel 高樓層弱很多。在那裡把 Lex Aeterna 換成 <b>Assumptio，上限 5</b>（以取得 Assumptio EX），並放逐 Aspersio。此版本也能 AFK 刷 Hell 15。")}</li>
  <li>{tr("<b>More survival.</b> Some players swap Meltdown for Gangster's Paradise and add Assumptio. Mochi notes it costs damage.", "<b>Mais sobrevivência.</b> Alguns jogadores trocam o Meltdown por Gangster's Paradise e adicionam Assumptio. O Mochi avisa que isso custa dano.", "<b>Más supervivencia.</b> Algunos jugadores cambian Meltdown por Gangster's Paradise y añaden Assumptio. Mochi avisa que cuesta daño.", "<b>更高生存。</b>有些玩家把 Meltdown 換成 Gangster's Paradise 並加入 Assumptio。Mochi 提醒這會損失傷害。")}</li>
</ul>
</section>"""
