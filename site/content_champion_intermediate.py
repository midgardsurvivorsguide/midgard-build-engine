"""Intermediate Quadrille Champion guide (EN / PT / ES / zh-TW): clear Hell 15 with +7 gear, no Star Potential, no wings.
Built from furinguito's 0.2.8 showcase (youtu.be/0YIw5p6Ad_U, Hell 15 Glast Heim) and the matching gear set in the save
("Quad Intermed H15"). A Hell 15 build only, not an Emperium Festival build."""
import json, os

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NM = json.load(open(os.path.join(M, "heal_names.json"), encoding="utf-8"))
VIDEO = "0YIw5p6Ad_U"


def ico(key, cls=""):
    return f'<i class="ico i-{key} {cls}"></i>'


def T(en, pt, es, zh):
    return {"en": en, "pt": pt, "es": es, "zh": zh}


def nm(kind, key, fallback=None):
    return NM.get(f"{kind}:{key}", {}).get("en", fallback or key.replace("_", " ").title())


def cards(*cs):
    return "".join(f'<span class="cd">{ico("card_" + c, "cardic")}<b>{n}×</b> {name}</span>' for c, n, name in cs)


SLOT = {"weapon": T("Weapon", "Arma", "Arma", "武器"), "shield": T("Shield", "Escudo", "Escudo", "盾牌"),
        "head": T("Head", "Cabeça", "Cabeza", "頭部"), "armor": T("Armor", "Armadura", "Armadura", "鎧甲"),
        "garment": T("Cape", "Capa", "Capa", "披肩"), "shoes": T("Shoes", "Sapatos", "Zapatos", "鞋子"),
        "acc": T("Accessory ×2", "Acessório ×2", "Accesorio ×2", "飾品 ×2"), "soul": T("Soul", "Alma", "Alma", "靈魂")}
BLESSED = T("Blessed (+15% healing)", "Blessed (+15% de cura)", "Blessed (+15% de curación)", "Blessed（+15% 治療）")
LEG = T("+7 · Legendary", "+7 · Lendária", "+7 · Legendaria", "+7 · 傳說")

GEAR = [
    ("weapon", "morning_star", "Morning Star", "+7", cards(("mastering", 4, "Mastering")), BLESSED,
     T("The engine: every basic attack can cast Heal (8% per Mastering), and the Soul of Quadrille turns that Heal into a holy explosion.",
       "O motor: cada ataque básico pode lançar Heal (8% por Mastering), e a Soul of Quadrille transforma esse Heal numa explosão sagrada.",
       "El motor: cada ataque básico puede lanzar Heal (8% por Mastering), y la Soul of Quadrille convierte ese Heal en una explosión sagrada.",
       "核心：每次普攻都可能施放治療（每張 Mastering 8%），Quadrille 之魂把治療變成神聖爆炸。")),
    ("shield", "guard", "Guard", "+7", cards(("clock", 4, "Clock")), BLESSED,
     T("Each Clock: +5% max HP, +2 armor and +4% chance to cast your skills twice.",
       "Cada Clock: +5% de HP máximo, +2 de armadura e +4% de chance de lançar suas skills duas vezes.",
       "Cada Clock: +5% de HP máximo, +2 de armadura y +4% de probabilidad de lanzar tus habilidades dos veces.",
       "每張 Clock：+5% 最大 HP、+2 防禦、+4% 技能雙重施放機率。")),
    ("head", "odin_mask", "Odin Mask", LEG, cards(("katrinn", 1, "Kathryne Keyron")), "—",
     T("Odin set 4/4: your heals heal much more, your buffs are much stronger and cooldowns drop.",
       "Set Odin 4/4: seus heals curam muito mais, seus buffs ficam bem mais fortes e as recargas caem.",
       "Set Odin 4/4: tus curas curan mucho más, tus buffs son mucho más fuertes y bajan las recargas.",
       "Odin 套裝 4/4：治療量大增、增益效果更強、冷卻縮短。")),
    ("armor", "odin_blessing", "Odin's Blessing", LEG, cards(("angeling", 1, "Angeling")), "—",
     T("Legendary: all your buffs are 50% stronger (Blessing, Increase AGI...).",
       "Lendária: todos os seus buffs ficam 50% mais fortes (Blessing, Increase AGI...).",
       "Legendaria: todos tus buffs son un 50% más fuertes (Blessing, Increase AGI...).",
       "傳說：所有增益效果強 50%（Blessing、Increase AGI…）。")),
    ("garment", "odin_mantle", "Odin's Mantle", LEG, cards(("nine_tail", 1, "Nine Tail")), "—",
     T("Legendary: your heals heal 30% more. Nine Tail adds buff power.",
       "Lendária: seus heals curam 30% a mais. A Nine Tail soma buff power.",
       "Legendaria: tus curas curan un 30% más. Nine Tail suma poder de buff.",
       "傳說：治療量 +30%。Nine Tail 增加增益效果。")),
    ("shoes", "odin_boots", "Boots of Odin", LEG, cards(("thief_bug", 1, "Thief Bug")), "—",
     T("Legendary: buffs 30% stronger. Thief Bug: +15% healing and a bit of speed.",
       "Lendária: buffs 30% mais fortes. Thief Bug: +15% de cura e um pouco de velocidade.",
       "Legendaria: buffs un 30% más fuertes. Thief Bug: +15% de curación y algo de velocidad.",
       "傳說：增益效果 +30%。Thief Bug：+15% 治療與些許移速。")),
    ("acc", "belt", "Belt", "+7", cards(("vitata", 4, "Vitata")), BLESSED,
     T("Vitata: 8% chance to cast Heal when you are hit, and +15% buff power. Two Belts = 8 Vitata.",
       "Vitata: 8% de chance de lançar Heal quando você apanha, e +15% de buff power. Dois Belts = 8 Vitata.",
       "Vitata: 8% de probabilidad de lanzar Heal al recibir un golpe, y +15% de poder de buff. Dos Belts = 8 Vitata.",
       "Vitata：受擊時 8% 機率施放治療，增益效果 +15%。兩條 Belt = 8 張 Vitata。")),
    ("soul", "soul_quadrille", "Soul of Quadrille", T("Legendary soul", "Alma lendária", "Alma legendaria", "傳說之魂"), "—", "—",
     T("Heal also smites: a holy burst for three times what it heals. Altair sells a legendary soul for 10 Legendary Coins.",
       "O Heal também golpeia: uma explosão sagrada de três vezes o que ele cura. O Altair vende uma alma lendária por 10 Moedas lendárias.",
       "El Heal también golpea: una explosión sagrada de tres veces lo que cura. Altair vende un alma legendaria por 10 Monedas legendarias.",
       "治療同時造成神聖爆炸，傷害為治療量的三倍。Altair 用 10 枚傳說硬幣兌換傳說之魂。")),
]

TOC = [("about", T("This build", "Esta build", "Esta build", "這個流派")),
       ("gear", T("Gear", "Equipamento", "Equipo", "裝備")), ("cards", T("Album, pet and Plagiarism", "Álbum, pet e Plagiarism", "Álbum, mascota y Plagiarism", "卡冊、寵物與剽竊")),
       ("skills", T("Skills and stats", "Skills e atributos", "Habilidades y atributos", "技能與能力值")),
       ("priority", T("Upgrade priority", "Prioridade de upgrades", "Prioridad de mejoras", "強化優先順序")),
       ("run", T("During the run", "Durante a run", "Durante la partida", "遊戲中"))]

# the upgrade priority shown in the video (17:13), same as the save's Acolyte pick order/limits
PRIO = [(None, "LUK", "15"), ("divine_judgment", "Judgment of Asgard", "5"), ("heal", "Heal", "150"), ("meltdown", "Meltdown", "145"),
        ("blessing", "Blessing", "135"), ("steel_body", "Steel Body", "125"), ("signum_crucis", "Signum Crucis", "150"),
        ("increase_agi", "Increase AGI", "11"), (None, "STR", "110"), (None, "AGI", "21"), (None, "DEX", "∞")]
# end of the video run (20:20, Base Lv 367); Signum Crucis EX shows 150 in game
FINAL = [("heal", "Heal", 150), ("signum_crucis_x", "Signum Crucis EX", 150), ("meltdown", "Meltdown", 146), ("blessing", "Blessing", 136),
         ("steel_body", "Steel Body", 125), ("increase_agi", "Increase AGI", 11), ("divine_judgment", "Judgment of Asgard", 5)]
BANISH = ["VIT", "INT", "Holy Light", "Ruwach", "Asura Strike", "Critical Explosion", "Occult Impaction", "Chain Crush Combo",
          "Raging Trifecta Blow", "Raging Quadruple Blow", "Raging Thrust", "Summon Spirit Sphere", "Iron Hand"]


def body(L):
    tr = lambda en, pt, es, zh: {"en": en, "pt": pt, "es": es, "zh": zh}[L]
    H = {i: x[L] for i, x in TOC}
    toc = f'<nav class="toc" aria-label="Contents"><b>{tr("Contents", "Conteúdo", "Contenido", "目錄")}</b>' + "".join(
        f'<a href="#{L}-{i}">{x[L]}</a>' for i, x in TOC) + "</nav>"
    gear = "".join(
        f'<div class="g"><div class="gh">{ico("item_" + k)}<div><div class="slot">{SLOT[s][L]}</div><div class="gn">{n}</div><div class="gs">{r if isinstance(r, str) else r[L]}</div></div></div>'
        f'<div class="gc">{c}</div><div class="gt"><span>Trait</span> {t if isinstance(t, str) else t[L]} &nbsp; <span class="purple">Star Potential</span> '
        f'{tr("not needed", "não precisa", "no hace falta", "不需要")}</div><div class="why">{w[L]}</div></div>'
        for s, k, n, r, c, t, w in GEAR)
    final = "".join(f"<tr><td>{ico('skill_' + k, 'small')} <b>{n}</b></td><td class='n'>{v}</td></tr>" for k, n, v in FINAL)
    nolim = tr("no limit", "sem limite", "sin límite", "無上限")
    prio = "".join(f"<tr><td class='n'>{i + 1}</td><td>{ico('skill_' + k, 'small') if k else ''} <b>{n}</b></td>"
                   f"<td class='n'>{nolim if lim == '∞' else lim}</td><td class='n'>{'—' if lim == '∞' else tr('yes', 'sim', 'sí', '是')}</td></tr>"
                   for i, (k, n, lim) in enumerate(PRIO))
    banish = "".join(f'<span class="pill x">{n}</span>' for n in BANISH)
    pacts = " · ".join(f'{ico("pact_" + p)} {nm("pact", p)}' for p in ("overload", "vengeance", "grace"))
    dishes = " · ".join(f'{ico("dish_" + d)} {nm("dish", d)}' for d in ("immortal_stew", "mastela_wine", "lutie_pancake"))
    album = " · ".join(f'{ico("card_" + c, "cardic")} {n}' for c, n in (("angeling", "Angeling"), ("katrinn", "Kathryne Keyron"), ("vitata", "Vitata"), ("nine_tail", "Nine Tail")))
    return f"""{toc}
<header class="hero">{ico('item_soul_quadrille', 'heroic')}<div><h1>{tr("Quadrille Champion: Intermediate (Hell 15)", "Quadrille Champion: Intermediário (Hell 15)", "Quadrille Champion: Intermedio (Hell 15)", "Quadrille Champion：中階（Hell 15）")}</h1>
<p>{tr("The Heal-proc Champion with gear you can finish quickly: everything +7, no Star Potential and no wings. It clears Hell 15 and is the base you upgrade into the advanced build.",
       "O Champion de Heal por procs com um equipamento que dá para fechar rápido: tudo +7, sem Star Potential e sem asas. Fecha o Hell 15 e é a base que você evolui até a build avançada.",
       "El Champion de Heal por procs con un equipo que se completa rápido: todo +7, sin Star Potential y sin alas. Supera Hell 15 y es la base que mejoras hasta la build avanzada.",
       "治療觸發 Champion，裝備很快就能湊齊：全部 +7、不需要星之潛能也不需要翅膀。能打完 Hell 15，也是升級到進階流派的基礎。")}</p></div></header>

<section id="{L}-about"><h2>{H['about']}</h2>
<div class="box y"><h3>{tr("The goal: clear Hell 15", "O objetivo: fechar o Hell 15", "El objetivo: superar Hell 15", "目標：打完 Hell 15")}</h3>{tr("This is not an Emperium Festival build. It is the cheap version that gets you through Hell 15 with weak gear, so you can farm refines, grades and MVP cards. For the Festival, use the advanced guide once your gear is complete.", "Esta não é uma build para o Emperium Festival. É a versão barata para fechar o Hell 15 com equipamento fraco, para você farmar refino, grade e cartas de MVP. Para o Festival, use o guia avançado quando o equipamento estiver completo.", "Esta no es una build para el Emperium Festival. Es la versión barata para superar Hell 15 con equipo débil, para que farmees refinado, grado y cartas de MVP. Para el Festival, usa la guía avanzada cuando tengas el equipo completo.", "這不是 Emperium Festival 流派，而是用弱裝備打完 Hell 15 的平價版本，方便你刷精煉、等級與 MVP 卡。裝備齊全後，Festival 請看進階攻略。")}</div>
<div class="flow">
  <div><b>1</b><span class="t">{tr("Heal procs", "Procs de Heal", "Procs de Heal", "治療觸發")}</span>{tr("4 Mastering cast Heal on your basic attacks; 8 Vitata cast it when you are hit.", "4 Mastering lançam Heal nos seus ataques básicos; 8 Vitata lançam quando você apanha.", "4 Mastering lanzan Heal con tus ataques básicos; 8 Vitata lo lanzan al recibir un golpe.", "4 張 Mastering 在普攻時施放治療；8 張 Vitata 在受擊時施放。")}</div>
  <div><b>2</b><span class="t">{tr("Heal explodes", "O Heal explode", "El Heal explota", "治療爆炸")}</span>{tr("The Soul of Quadrille turns each Heal into a holy explosion: almost all of your damage.", "A Soul of Quadrille transforma cada Heal numa explosão sagrada: quase todo o seu dano.", "La Soul of Quadrille convierte cada Heal en una explosión sagrada: casi todo tu daño.", "Quadrille 之魂讓每次治療變成神聖爆炸：幾乎是全部傷害來源。")}</div>
  <div><b>3</b><span class="t">{tr("Buffs multiply", "Buffs multiplicam", "Los buffs multiplican", "增益加乘")}</span>{tr("Odin 4/4, Blessing, Steel Body, Signum Crucis EX and Meltdown make every explosion hit much harder.", "Odin 4/4, Blessing, Steel Body, Signum Crucis EX e Meltdown fazem cada explosão bater muito mais forte.", "Odin 4/4, Blessing, Steel Body, Signum Crucis EX y Meltdown hacen que cada explosión pegue mucho más fuerte.", "Odin 4/4、Blessing、Steel Body、Signum Crucis EX 與 Meltdown 讓每次爆炸更強。")}</div>
</div>
<div class="box g"><h3>{tr("Proof: a Hell 15 clear", "Prova: um Hell 15 fechado", "Prueba: un Hell 15 superado", "實證：通關 Hell 15")}</h3>
{tr(f"Hell 15 in <b>Glast Heim</b> with Frenzy ×2, patch 0.2.8: Dark Lord, Fallen Randgris and Satan Morroc down, run finished at <b>20:20 on level 367</b>.",
    f"Hell 15 em <b>Glast Heim</b> com Frenzy ×2, patch 0.2.8: Dark Lord, Fallen Randgris e Satan Morroc derrotados, run terminada em <b>20:20 no nível 367</b>.",
    f"Hell 15 en <b>Glast Heim</b> con Frenzy ×2, parche 0.2.8: Dark Lord, Fallen Randgris y Satan Morroc derrotados, partida terminada en <b>20:20 en nivel 367</b>.",
    f"0.2.8 版 <b>Glast Heim</b> Hell 15（Frenzy ×2）：擊敗 Dark Lord、Fallen Randgris 與 Satan Morroc，<b>20:20、等級 367</b> 結束。")}</div>
<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{VIDEO}?enablejsapi=1&amp;rel=0" title="Midgard Survivors - Champion Showcase (Hell 15) [Patch 0.2.8]" loading="lazy" allow="accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>
{__import__('beginner_video').chapters('champion_intermediate', L)}
</section>

<section id="{L}-gear"><h2>{H['gear']}</h2>
<p class="muted">{tr("Everything at <b>+7</b>, no grade, no Star Potential and no wings. Save it as a starting gear set at the Kafra (the video uses \"Quad Intermed H15\").",
                     "Tudo <b>+7</b>, sem grade, sem Star Potential e sem asas. Salve como gear set inicial na Kafra (no vídeo: \"Quad Intermed H15\").",
                     "Todo a <b>+7</b>, sin grado, sin Star Potential y sin alas. Guárdalo como set de equipo inicial en la Kafra (en el video: \"Quad Intermed H15\").",
                     "全部 <b>+7</b>，不升等級、不洗潛能、不需要翅膀。在 Kafra 存成起始裝備組（影片中為「Quad Intermed H15」）。")}</p>
<div class="grid">{gear}</div>
<div class="box y">{tr("<b>Trait:</b> Blessed on every piece that can take a trait (+15% healing). The Odin pieces have one card slot: Abstract can open a second one with Enriched Elunium, but it is not needed here.",
                       "<b>Trait:</b> Blessed em toda peça que aceita trait (+15% de cura). As peças Odin têm um slot de carta: o Abstract abre um segundo com Enriched Elunium, mas aqui não é necessário.",
                       "<b>Trait:</b> Blessed en cada pieza que acepta trait (+15% de curación). Las piezas Odin tienen una ranura de carta: Abstract abre una segunda con Enriched Elunium, pero aquí no hace falta.",
                       "<b>特性：</b>能放特性的裝備都用 Blessed（+15% 治療）。Odin 裝備有一個卡槽：Abstract 可用 Enriched Elunium 開第二個，但這裡不需要。")}</div>
</section>

<section id="{L}-cards"><h2>{H['cards']}</h2>
<div class="box"><b>{tr("Album", "Álbum", "Álbum", "卡冊")}:</b> {album}</div>
<div class="two">
  <div class="box"><h3>Pet</h3>{ico('pet_cookie_xmas')} <b>Christmas Cookie</b> — {tr("+15% skill healing. For the first 20 levels Drainliar may be better.", "+15% de cura das skills. Nos primeiros 20 níveis o Drainliar pode ser melhor.", "+15% de curación de habilidades. En los primeros 20 niveles Drainliar puede ser mejor.", "+15% 技能治療。前 20 級 Drainliar 可能更好。")}</div>
  <div class="box"><h3>Plagiarism</h3>{ico('skill_meltdown')} <b>Meltdown</b> — {tr("set it as the shared skill (Album → Plagiarism → Every class). A Thief-line character copies it by killing an Archdam in Juperos.", "defina como skill compartilhada (Álbum → Plagiarism → Every class). Um personagem da linha Thief copia matando um Archdam em Juperos.", "ponla como habilidad compartida (Álbum → Plagiarism → Every class). Un personaje de la línea Thief la copia matando un Archdam en Juperos.", "設為共享技能（卡冊 → 剽竊 → Every class）。用盜賊系角色在 Juperos 擊殺 Archdam 即可複製。")}</div>
</div>
</section>

<section id="{L}-skills"><h2>{H['skills']}</h2>
<p class="muted">{tr("Where the skills ended in the video run (20:20, level 367). Job change to <b>Champion</b> at level 20.", "Onde as skills terminaram na run do vídeo (20:20, nível 367). Mudança de classe para <b>Champion</b> no nível 20.", "Dónde terminaron las habilidades en la partida del video (20:20, nivel 367). Cambio de clase a <b>Champion</b> en el nivel 20.", "影片中結束時的技能等級（20:20、367 級）。20 級轉職 <b>Champion</b>。")}</p>
<div class="tw"><table><thead><tr><th>Skill</th><th>{tr("Level", "Nível", "Nivel", "等級")}</th></tr></thead><tbody>{final}</tbody></table></div>
<div class="two">
  <div class="box g"><h3>{tr("Stats", "Atributos", "Atributos", "能力值")}</h3>{tr("LUK to 15, STR to 110, AGI to 21, then DEX with no limit. The video run ended with STR 116, AGI 52, DEX 148 and LUK 69.",
      "LUK até 15, STR até 110, AGI até 21, depois DEX sem limite. A run do vídeo terminou com STR 116, AGI 52, DEX 148 e LUK 69.",
      "LUK hasta 15, STR hasta 110, AGI hasta 21, luego DEX sin límite. La partida del video terminó con STR 116, AGI 52, DEX 148 y LUK 69.",
      "LUK 到 15、STR 到 110、AGI 到 21，之後 DEX 無上限。影片結束時 STR 116、AGI 52、DEX 148、LUK 69。")}</div>
  <div class="box r"><h3>{tr("Never", "Nunca", "Nunca", "絕對不要")}</h3>{tr("VIT, INT and the Monk combo skills. The damage comes from Heal, not from Asura or combos. Banish them all.", "VIT, INT e as skills de combo do Monk. O dano vem do Heal, não do Asura nem dos combos. Bana tudo.", "VIT, INT y las habilidades de combo del Monk. El daño viene del Heal, no del Asura ni de los combos. Destiérralas todas.", "VIT、INT 與武僧連段技能。傷害來自治療，不是阿修羅或連段。全部放逐。")}</div>
</div>
</section>

<section id="{L}-priority"><h2>{H['priority']}</h2>
<div class="two prio">
  <div><h3>{tr("Upgrade priority", "Prioridade de upgrades", "Prioridad de mejoras", "強化優先順序")}</h3>
  <div class="tw"><table><thead><tr><th>#</th><th>{tr("Upgrade", "Upgrade", "Mejora", "強化")}</th><th>{tr("Level limit", "Limite", "Límite", "上限")}</th><th>{tr("Banish at limit", "Banir no limite", "Desterrar al límite", "達上限放逐")}</th></tr></thead><tbody>{prio}</tbody></table></div>
  <p class="muted">{tr("Turn on \"Slots and evolutions first\" so Signum Crucis evolves as soon as Judgment of Asgard is in.", "Ligue \"Slots and evolutions first\" para o Signum Crucis evoluir assim que o Judgment of Asgard entrar.", "Activa \"Slots and evolutions first\" para que Signum Crucis evolucione en cuanto tengas Judgment of Asgard.", "開啟「Slots and evolutions first」，取得 Judgment of Asgard 後 Signum Crucis 立刻進化。")}</p></div>
  <div><h3>{tr("Banish (Holy Water)", "Banir (Holy Water)", "Desterrar (Holy Water)", "放逐（聖水）")}</h3><div class="pills">{banish}</div>
  <div class="box y" style="margin-top:10px">{ico('skill_heal', 'small')} {tr("<b>Favourite: Heal</b> (shows up twice as often).", "<b>Favorito: Heal</b> (aparece duas vezes mais).", "<b>Favorito: Heal</b> (aparece el doble).", "<b>最愛：治療</b>（出現機率加倍）。")}</div></div>
</div>
</section>

<section id="{L}-run"><h2>{H['run']}</h2>
<div class="two">
  <div class="box"><h3>{tr("Pacts", "Pactos", "Pactos", "契約")}</h3>{pacts}</div>
  <div class="box"><h3>{tr("Dishes", "Pratos", "Platos", "料理")}</h3>{dishes}</div>
</div>
<ul class="tips">
  <li>{tr("<b>The start is the hard part.</b> Before the job change at level 20 you are weak: in the video the first tries died and the run was restarted. Play safe until Champion.", "<b>O começo é a parte difícil.</b> Antes da mudança de classe no nível 20 você é fraco: no vídeo as primeiras tentativas morreram e a run foi reiniciada. Jogue com calma até virar Champion.", "<b>El inicio es lo difícil.</b> Antes del cambio de clase en el nivel 20 eres débil: en el video los primeros intentos murieron y se reinició la partida. Juega con cuidado hasta ser Champion.", "<b>開局最難。</b>20 級轉職前很脆弱：影片中前幾次都死掉並重開。轉職 Champion 前小心打。")}</li>
  <li>{tr("<b>Vengeance wants you close.</b> Each hit you take gives +8% damage for 6 s (up to ×1.8), and Vitata casts Heal when you are hit. Stay near the MVP.", "<b>A Vengeance quer você perto.</b> Cada golpe recebido dá +8% de dano por 6 s (até ×1,8), e a Vitata lança Heal quando você apanha. Fique perto do MVP.", "<b>Vengeance te quiere cerca.</b> Cada golpe recibido da +8% de daño durante 6 s (hasta ×1,8), y Vitata lanza Heal al recibir golpes. Quédate cerca del MVP.", "<b>復仇需要貼近。</b>每次受擊 +8% 傷害持續 6 秒（最多 ×1.8），Vitata 受擊也會施放治療。靠近 MVP。")}</li>
  <li>{tr("<b>Upgrade path:</b> refine to +10, then grade, then Star Potential, then Wings of Hel. The advanced guide shows the full Emperium Festival version.", "<b>Caminho de upgrade:</b> refine até +10, depois grade, depois Star Potential, depois Wings of Hel. O guia avançado mostra a versão completa para o Emperium Festival.", "<b>Ruta de mejora:</b> refina a +10, luego grado, luego Star Potential, luego Wings of Hel. La guía avanzada muestra la versión completa para el Emperium Festival.", "<b>升級路線：</b>先精煉到 +10，再升等級、洗潛能，最後 Wings of Hel。進階攻略有完整的 Emperium Festival 版本。")}</li>
</ul>
</section>"""
