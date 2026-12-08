"""Intermediate Kagerou guide (EN / PT / ES / zh-TW): clear Hell 15 first. Built on a tester's Hell 15 run
(no full S-grade gear, random Star Potential) and their in-game settings."""
import json, os

_NM = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "beginner_names.json"), encoding="utf-8"))
_LOC = {"en": "en", "pt": "pt", "es": "es", "zh": "zh_TW"}


def ico(key, cls=""):
    return f'<i class="ico i-{key} {cls}"></i>'


def T(en, pt, es, zh):
    return {"en": en, "pt": pt, "es": es, "zh": zh}


def pact(p, lang):
    e = _NM[f"pact:{p}"]["en"].replace("Pact of ", "").replace(" Pact", "")
    o = _NM[f"pact:{p}"][_LOC[lang]]
    return e if lang == "en" else f"{e} <span class='alt'>({o})</span>"


def cards(*cs):
    return "".join(f'<span class="cd">{ico("card_" + c, "cardic") if c else ""}<b>{n}×</b> {name}</span>' for c, n, name in cs)


SLOT = {"weapon": T("Weapon", "Arma", "Arma", "武器"), "offhand": T("Left hand", "Mão esquerda", "Mano izquierda", "左手"),
        "head": T("Head", "Cabeça", "Cabeza", "頭部"), "mid": T("Upper face", "Rosto (cima)", "Cara (arriba)", "臉上"),
        "low": T("Lower face", "Rosto (baixo)", "Cara (abajo)", "臉下"), "armor": T("Armor", "Armadura", "Armadura", "鎧甲"),
        "garment": T("Cape", "Capa", "Capa", "披肩"), "shoes": T("Shoes", "Sapatos", "Zapatos", "鞋子"),
        "acc": T("Accessory ×2", "Acessório ×2", "Accesorio ×2", "飾品 ×2"), "wings": T("Wings", "Asas", "Alas", "翅膀"), "soul": T("Soul", "Alma", "Alma", "靈魂")}
VEN = T("Venomous", "Venomous", "Venomous", "Venomous")

GEAR = [
    ("weapon", "venom_knife", "Venom Knife", "+10", cards(("argiope", 4, "Argiope")), VEN,
     T("Basic attacks poison; Argiope raises the poison stack cap.", "O ataque básico envenena; a Argiope aumenta o limite de cargas de veneno.",
       "El ataque básico envenena; Argiope sube el límite de cargas de veneno.", "普攻附毒；Argiope 提高毒層上限。")),
    ("offhand", "venom_knife", "Venom Knife", "+10", "—", VEN,
     T("Left Hand Mastery makes this dagger hit too and count more.", "A Left Hand Mastery faz esta adaga bater junto e valer mais.",
       "Left Hand Mastery hace que esta daga también golpee y cuente más.", "Left Hand Mastery 讓左手短劍也攻擊並加成。")),
    ("head", "cap", "Cap", "+10", cards(("katrinn", 4, "Kathryne Keyron")), VEN,
     T("Each Kathryne Keyron: +1 hit per swing and +1 shadow.", "Cada Kathryne Keyron: +1 golpe por ataque e +1 sombra.",
       "Cada Kathryne Keyron: +1 golpe por ataque y +1 sombra.", "每張 Kathryne Keyron：每次揮擊 +1 下、+1 個影子。")),
    ("mid", "monocle", "Monocle", "", cards(("katrinn", 4, "Kathryne Keyron")), VEN,
     T("+LUK and damage to MVPs.", "+LUK e dano contra MVPs.", "+LUK y daño contra MVP.", "+LUK 與對 MVP 傷害。")),
    ("low", "angel_kiss", "Angel's Kiss", "Legendary", "—", "—",
     T("+1 life at the start of every run.", "+1 vida no começo de cada run.", "+1 vida al empezar cada partida.", "每場開始時 +1 條命。")),
    ("armor", "tights", "Tights", "+10", cards(("angeling", 4, "Angeling")), VEN,
     T("Angeling works like Kathryne Keyron: more hits, more shadows.", "Angeling funciona igual à Kathryne Keyron: mais golpes, mais sombras.",
       "Angeling funciona como Kathryne Keyron: más golpes, más sombras.", "Angeling 與 Kathryne Keyron 相同：更多攻擊、更多影子。")),
    ("garment", "ancient_cape", "Ancient Cape", "+10", cards(("nine_tail", 4, "Nine Tail")), VEN,
     T("Nine Tail: buff power, so Ninja Aura gives more STR.", "Nine Tail: buff power, então a Ninja Aura dá mais STR.",
       "Nine Tail: poder de buff, así Ninja Aura da más STR.", "Nine Tail：增益效果，Ninja Aura 給更多 STR。")),
    ("shoes", "blood_boots", "Bloodied Boots", "+10 · Legendary", cards(("eddga", 1, "Eddga"), ("high_orc", 1, "High Orc")), "—",
     T("Legendary: your bleeding bursts deal 30% more.", "Lendária: seus estouros de sangramento causam 30% a mais.",
       "Legendaria: tus estallidos de sangrado hacen un 30% más.", "傳說：流血爆發傷害 +30%。")),
    ("acc", "belt", "Belt", "+10", cards(("vitata", 4, "Vitata")), VEN,
     T("Vitata: buff power for a stronger Ninja Aura.", "Vitata: buff power para uma Ninja Aura mais forte.",
       "Vitata: poder de buff para una Ninja Aura más fuerte.", "Vitata：增益效果，Ninja Aura 更強。")),
    ("wings", "sword_wings", "Sword Wings", "+10", cards(("", 1, "Lord of the Dead"), ("randgris_fallen", 1, "MVP card")), "—",
     T("Only MVP cards fit here. Any damage MVP card works.", "Aqui só entram cartas de MVP. Qualquer carta MVP de dano serve.",
       "Aquí solo caben cartas de MVP. Cualquier carta MVP de daño sirve.", "只能放 MVP 卡，任何加傷害的 MVP 卡都可以。")),
    ("soul", "diabolus_ring", "Soul of Diabolus Ring", "Legendary", "—", "—",
     T("Each poison stack makes the target take twice as much extra damage.", "Cada carga de veneno faz o alvo receber o dobro de dano extra.",
       "Cada carga de veneno hace que el objetivo reciba el doble de daño extra.", "每層毒讓目標承受雙倍額外傷害。")),
]

TOC = [("about", T("This build", "Esta build", "Esta build", "這個流派")),
       ("gear", T("Gear", "Equipamento", "Equipo", "裝備")), ("cards", T("Album, pet and Plagiarism", "Álbum, pet e Plagiarism", "Álbum, mascota y Plagiarism", "卡冊、寵物與剽竊")),
       ("skills", T("Skills and stats", "Skills e atributos", "Habilidades y atributos", "技能與能力值")),
       ("priority", T("Upgrade priority", "Prioridade de upgrades", "Prioridad de mejoras", "強化優先順序")),
       ("run", T("During the run", "Durante a run", "Durante la partida", "遊戲中"))]

PRIO = [("cicada_skin_shed", "Cicada Skin Shed", "1"), ("first_aid", "First Aid", "5"), ("right_hand_mastery", "Right Hand Mastery", "6"),
        ("ninja_mastery", "Ninja Mastery", "1"), ("mirror_image", "Mirror Image", "150"), ("left_hand_mastery", "Left Hand Mastery", "150"),
        ("ninja_aura", "Ninja Aura", "150"), (None, "AGI", "10"), (None, "DEX", "∞"), (None, "LUK", "∞"), ("signum_crucis", "Signum Crucis", "250")]


from bleed_note import rhm_box


def body(L):
    tr = lambda en, pt, es, zh: {"en": en, "pt": pt, "es": es, "zh": zh}[L]
    H = {i: x[L] for i, x in TOC}
    toc = f'<nav class="toc" aria-label="Contents"><b>{tr("Contents", "Conteúdo", "Contenido", "目錄")}</b>' + "".join(
        f'<a href="#{L}-{i}">{x[L]}</a>' for i, x in TOC) + "</nav>"
    gear = "".join(
        f'<div class="g"><div class="gh">{ico("item_" + k)}<div><div class="slot">{SLOT[s][L]}</div><div class="gn">{n}</div><div class="gs">{r}</div></div></div>'
        f'<div class="gc">{c}</div><div class="gt"><span>Trait</span> {t if isinstance(t, str) else t[L]} &nbsp; <span class="purple">Star Potential</span> '
        f'{tr("all stats", "todos atributos", "todos los atributos", "全能力")}</div><div class="why">{w[L]}</div></div>'
        for s, k, n, r, c, t, w in GEAR)
    final = "".join(f"<tr><td>{ico('skill_' + k, 'small')} <b>{n}</b></td><td class='n'>{v}</td></tr>" for k, n, v in
                    [("mirror_image", "Mirror Image", 150), ("left_hand_mastery", "Left Hand Mastery", 149), ("ninja_aura", "Ninja Aura", 149),
                     ("signum_crucis", "Signum Crucis", 104), ("right_hand_mastery", "Right Hand Mastery", 6), ("first_aid", "First Aid", 5)])
    nolim = tr("no limit", "sem limite", "sin límite", "無上限")
    prio = "".join(f"<tr><td class='n'>{i + 1}</td><td>{ico('skill_' + k, 'small') if k else ''} <b>{n}</b></td>"
                   f"<td class='n'>{nolim if lim == '∞' else lim}</td><td class='n'>{'—' if lim == '∞' else tr('yes', 'sim', 'sí', '是')}</td></tr>"
                   for i, (k, n, lim) in enumerate(PRIO))
    banish = "".join(f'<span class="pill x">{n}</span>' for n in ["STR", "VIT", "INT", "Throw Shuriken", "Throw Huuma", "Flaming Petals", "Shuriken Training",
                                                                 "Kunai Explosion", "Kunai Splash", "Cross Slash", "Final Strike", "Exploding Dragon", "Huuma Storm"])
    return f"""{toc}
<header class="hero">{ico('item_venom_knife', 'heroic')}<div><h1>{tr("Kagerou Bleed: Intermediate", "Kagerou Sangramento: Intermediário", "Kagerou Sangrado: Intermedio", "Kagerou 流血：中階")}</h1>
<p>{tr("The step after the beginner guide: clear Hell 15 with two Venom Knives, bleed and poison, using gear you can farm. No full S grade or perfect Star Potential needed.",
       "O passo depois do guia iniciante: fechar o Hell 15 com duas Venom Knives, sangramento e veneno, usando equipamento que dá para farmar. Não precisa de tudo grade S nem Star Potential perfeito.",
       "El paso después de la guía de principiante: superar Hell 15 con dos Venom Knives, sangrado y veneno, usando equipo que se puede farmear. No hace falta todo grado S ni Star Potential perfecto.",
       "新手攻略的下一步：用雙 Venom Knife、流血與中毒打完 Hell 15，裝備都能刷到。不需要全 S 級或完美星之潛能。")}</p></div></header>

<section id="{L}-about"><h2>{H['about']}</h2>
<div class="box y"><h3>{tr("The goal: Hell 15 first", "O objetivo: Hell 15 primeiro", "El objetivo: Hell 15 primero", "目標：先打完 Hell 15")}</h3>{tr("This guide is about finishing Hell 15 runs, not the Oath yet. Get comfortable here first: every clear gives better drops and more levels for your gear. When Hell 15 feels easy, start raising the Oath a few steps at a time.",
"Este guia é para fechar runs no Hell 15, ainda sem o Oath. Fique confortável aqui primeiro: cada run fechada dá drops melhores e mais nível para o seu equipamento. Quando o Hell 15 ficar fácil, comece a subir o Oath aos poucos.",
"Esta guía es para terminar partidas en Hell 15, todavía sin el Oath. Ponte cómodo aquí primero: cada partida terminada da mejores drops y más nivel para tu equipo. Cuando Hell 15 se sienta fácil, empieza a subir el Oath poco a poco.",
"這份攻略的目標是穩定打完 Hell 15，先不碰 Oath。先在這裡打熟：每次通關都有更好的掉落與更多等級。等 Hell 15 變輕鬆，再慢慢提高 Oath。")}</div>
<div class="flow">
  <div><b>1</b><span class="t">{tr("Bleed + poison", "Sangramento + veneno", "Sangrado + veneno", "流血 + 中毒")}</span>{tr("Venom Knives poison every hit; bleeding bursts do almost 80% of the damage.", "As Venom Knives envenenam cada golpe; os estouros de sangramento fazem quase 80% do dano.", "Los Venom Knives envenenan cada golpe; los estallidos de sangrado hacen casi el 80% del daño.", "Venom Knife 每下附毒；流血爆發佔近 80% 傷害。")}</div>
  <div><b>2</b><span class="t">{tr("Shadows", "Sombras", "Sombras", "影子")}</span>{tr("8 Kathryne Keyron + 4 Angeling: more hits per swing and more Mirror Image shadows.", "8 Kathryne Keyron + 4 Angeling: mais golpes por ataque e mais sombras do Mirror Image.", "8 Kathryne Keyron + 4 Angeling: más golpes por ataque y más sombras de Mirror Image.", "8 張 Kathryne Keyron + 4 張 Angeling：更多攻擊與更多影子。")}</div>
  <div><b>3</b><span class="t">{tr("Survive", "Sobreviver", "Sobrevivir", "生存")}</span>{tr("Angel's Kiss, Grace, Immortal Stew and First Aid keep the run alive to the end.", "Angel's Kiss, Grace, Immortal Stew e First Aid seguram a run até o final.", "Angel's Kiss, Grace, Immortal Stew y First Aid mantienen la partida hasta el final.", "Angel's Kiss、恩典契約、Immortal Stew 與 First Aid 撐到最後。")}</div>
</div>
<div class="box g"><h3>{tr("Proof: a Hell 15 clear", "Prova: um Hell 15 fechado", "Prueba: un Hell 15 superado", "實證：通關 Hell 15")}</h3>
{tr("A tester took this build to <b>Hell 15 Hard in Payon Cave</b>: level 396, 33:41, <b>rank 13 of 506</b> that month. Bleeding 78% of the damage, Mirror Image 10%. In their words: <i>\"It was a smooth run, although my FPS dropped. My gear isn't all S rank and the potentials are random, because I'm broke.\"</i>",
"Um tester levou esta build ao <b>Hell 15 Hard na Payon Cave</b>: nível 396, 33:41, <b>rank 13 de 506</b> no mês. Sangramento 78% do dano, Mirror Image 10%. Nas palavras dele: <i>\"Foi uma run tranquila, apesar do FPS cair. Meu equipamento não é todo rank S e os potentials são aleatórios, porque estou sem grana.\"</i>",
"Un tester llevó esta build a <b>Hell 15 Hard en Payon Cave</b>: nivel 396, 33:41, <b>rank 13 de 506</b> ese mes. Sangrado 78% del daño, Mirror Image 10%. En sus palabras: <i>\"Fue una partida tranquila, aunque bajaron mis FPS. Mi equipo no es todo rango S y los potentials son aleatorios, porque no tengo dinero.\"</i>",
"一位測試者用這個流派打到 <b>Payon Cave Hell 15 困難</b>：等級 396、33:41，當月 <b>506 人中第 13 名</b>。流血佔 78% 傷害、Mirror Image 10%。他說：<i>「很順，雖然 FPS 有掉。我的裝備不是全 S 級、潛能也是隨機的，因為我沒錢。」</i>")}</div>
<figure class="shot"><img src="../../assets/shots/intermediate-tester-run.png" alt="Tester run result: Payon Cave Hell 15, level 396" loading="lazy" width="1039" height="599"></figure>
</section>

<section id="{L}-gear"><h2>{H['gear']}</h2>
<p class="muted">{tr("Everything +10 where it can be. Grade S and perfect Star Potential make it stronger, but the tester reached Hell 15 without them: aim for <b>+7% all stats</b> lines when you reroll.",
                     "Tudo +10 onde der. Grade S e Star Potential perfeito deixam mais forte, mas o tester chegou ao Hell 15 sem isso: busque linhas de <b>+7% todos atributos</b> quando rerolar.",
                     "Todo +10 donde se pueda. Grado S y Star Potential perfecto lo hacen más fuerte, pero el tester llegó a Hell 15 sin eso: busca líneas de <b>+7% todos los atributos</b> al rerolear.",
                     "能升的都 +10。S 級與完美潛能更強，但測試者沒有也打到 Hell 15：重洗時以 <b>+7% 全能力</b> 為目標。")}</p>
<div class="grid">{gear}</div>
<div class="box y">{tr("<b>Trait:</b> Venomous on every piece that can take a trait (+1 poison stack per dose).",
                       "<b>Trait:</b> Venomous em toda peça que aceita trait (+1 carga de veneno por dose).",
                       "<b>Trait:</b> Venomous en cada pieza que acepta trait (+1 carga de veneno por dosis).",
                       "<b>特性：</b>能放特性的裝備都用 Venomous（每次多 +1 層毒）。")}</div>
</section>

<section id="{L}-cards"><h2>{H['cards']}</h2>
<div class="box">{ico('card_angeling', 'cardic')} <b>{tr("Album", "Álbum", "Álbum", "卡冊")}:</b> Angeling · {ico('card_vitata', 'cardic')} Vitata · {tr("and 2 more cards", "e mais 2 cartas", "y 2 cartas más", "以及另外 2 張")}</div>
<div class="box">{ico('card_randgris_fallen', 'cardic')} <b>{tr("Pet", "Pet", "Mascota", "寵物")}: Fallen Randgris</b> — {tr("+10% damage and +10% crit damage; every 8 s it curses monsters around you (×1.15 damage taken). No MVP pet yet? Isis is the best normal one.",
  "+10% de dano e +10% de dano crítico; a cada 8 s amaldiçoa os monstros ao redor (×1,15 de dano recebido). Sem pet de MVP ainda? Isis é o melhor normal.",
  "+10% de daño y +10% de daño crítico; cada 8 s maldice a los monstruos cercanos (×1,15 de daño recibido). ¿Aún sin mascota MVP? Isis es la mejor normal.",
  "+10% 傷害與 +10% 爆擊傷害；每 8 秒詛咒周圍怪物（承受傷害 ×1.15）。還沒有 MVP 寵物？Isis 是最好的普通寵物。")}</div>
<div class="box r">{ico('skill_signum_crucis')} {tr("<b>Signum Crucis comes from Plagiarism.</b> A Thief, Rogue or Assassin copies it by defeating the Beholder Master (Rachel Sanctuary). Then set it as your shared Plagiarism skill (Album → Plagiarism → Every class).",
  "<b>O Signum Crucis vem do Plagiarism.</b> Um Thief, Rogue ou Assassin copia derrotando o Beholder Master (Rachel Sanctuary). Depois defina como skill compartilhada (Álbum → Plagiarism → Every class).",
  "<b>Signum Crucis viene de Plagiarism.</b> Un Thief, Rogue o Assassin la copia derrotando al Beholder Master (Rachel Sanctuary). Luego ponla como habilidad compartida (Álbum → Plagiarism → Every class).",
  "<b>Signum Crucis 來自剽竊。</b>用 Thief、Rogue 或 Assassin 在 Rachel Sanctuary 打倒 Beholder Master 複製，再到 卡冊 → 剽竊 → Every class 設為共享。")}</div>
</section>

<section id="{L}-skills"><h2>{H['skills']}</h2>
<p class="muted">{tr("Where the tester's skills ended (level 396).", "Onde as skills do tester terminaram (nível 396).", "Dónde terminaron las habilidades del tester (nivel 396).", "測試者結束時的技能等級（396 級）。")}</p>
<div class="tw"><table><thead><tr><th>Skill</th><th>{tr("Level", "Nível", "Nivel", "等級")}</th></tr></thead><tbody>{final}</tbody></table></div>
{rhm_box(L, ico)}
<div class="two">
  <div class="box g"><h3>{tr("Go full DEX", "Vá de DEX total", "Todo a DEX", "全點 DEX")}</h3>{tr("DEX with no limit, then LUK. AGI only to 10. The tester ended with DEX 273 and LUK 211.",
      "DEX sem limite, depois LUK. AGI só até 10. O tester terminou com DEX 273 e LUK 211.",
      "DEX sin límite, luego LUK. AGI solo hasta 10. El tester terminó con DEX 273 y LUK 211.",
      "DEX 無上限，再來 LUK。AGI 只到 10。測試者最後 DEX 273、LUK 211。")}</div>
  <div class="box r"><h3>{tr("Never", "Nunca", "Nunca", "絕對不要")}</h3>{tr("STR, VIT and INT. Ninja Aura already gives you plenty of STR, and the tester banished VIT too. Banish all three.", "STR, VIT e INT. A Ninja Aura já dá bastante STR, e o tester baniu VIT também. Bana os três.", "STR, VIT e INT. Ninja Aura ya te da bastante STR, y el tester desterró VIT también. Destierra los tres.", "STR、VIT 與 INT。Ninja Aura 已給很多 STR，測試者也放逐了 VIT。三個都放逐。")}</div>
</div>
</section>

<section id="{L}-priority"><h2>{H['priority']}</h2>
<div class="two prio">
  <div><h3>{tr("Upgrade priority", "Prioridade de upgrades", "Prioridad de mejoras", "強化優先順序")}</h3>
  <div class="tw"><table><thead><tr><th>#</th><th>{tr("Upgrade", "Upgrade", "Mejora", "強化")}</th><th>{tr("Level limit", "Limite", "Límite", "上限")}</th><th>{tr("Banish at limit", "Banir no limite", "Desterrar al límite", "達上限放逐")}</th></tr></thead><tbody>{prio}</tbody></table></div>
</div>
  <div><h3>{tr("Banish (Holy Water)", "Banir (Holy Water)", "Desterrar (Holy Water)", "放逐（聖水）")}</h3><div class="pills">{banish}</div>
  <div class="box y" style="margin-top:10px">{ico('skill_mirror_image', 'small')} {tr("<b>Favourite: Mirror Image</b> (shows up twice as often).", "<b>Favorito: Mirror Image</b> (aparece duas vezes mais).", "<b>Favorito: Mirror Image</b> (aparece el doble).", "<b>最愛：Mirror Image</b>（出現機率加倍）。")}</div></div>
</div>
<h3>{tr("The tester's settings", "As configurações do tester", "Los ajustes del tester", "測試者的設定")}</h3>
<div class="two shots">
  <figure class="shot"><img src="../../assets/shots/intermediate-tester-priority.png" alt="Tester's upgrade priority" loading="lazy" width="436" height="579"></figure>
  <figure class="shot"><img src="../../assets/shots/intermediate-tester-banishes.png" alt="Tester's banishes: STR, VIT and INT" loading="lazy" width="504" height="471"></figure>
</div>
</section>

<section id="{L}-run"><h2>{H['run']}</h2>
<div class="two">
  <div class="box"><h3>{tr("Pacts", "Pactos", "Pactos", "契約")}</h3>{ico('pact_blood')} {pact('blood', L)} · {ico('pact_agony')} {pact('agony', L)} · {ico('pact_grace')} {pact('grace', L)}</div>
  <div class="box"><h3>{tr("Dishes", "Pratos", "Platos", "料理")}</h3>{ico('dish_immortal_stew')} Immortal Stew · {ico('dish_desert_scorpions')} Steamed Desert Scorpions · {ico('dish_mastela_wine')} Mastela Fruit Wine</div>
</div>
<ul class="tips">
  <li>{tr("<b>Angel's Kiss is your extra life.</b> One death does not end the run, so keep playing.", "<b>O Angel's Kiss é sua vida extra.</b> Uma morte não acaba a run, então continue jogando.", "<b>Angel's Kiss es tu vida extra.</b> Una muerte no termina la partida, así que sigue jugando.", "<b>Angel's Kiss 是額外一條命。</b>死一次不會結束遊戲，繼續打。")}</li>
  <li>{tr("<b>FPS drops</b> late in the run are normal with this many hits and shadows. Lower effects in the settings if it gets heavy.", "<b>Queda de FPS</b> no fim da run é normal com tantos golpes e sombras. Diminua os efeitos nas configurações se pesar.", "<b>Bajadas de FPS</b> al final son normales con tantos golpes y sombras. Baja los efectos en los ajustes si pesa.", "後期 <b>FPS 下降</b>是正常的（攻擊與影子很多），太卡就在設定中降低特效。")}</li>
  <li>{tr("<b>Short on zeny?</b> Refine to +10 first, then grade, then reroll Star Potential. Grade S and perfect lines are the last step, not the first.", "<b>Sem zeny?</b> Refine até +10 primeiro, depois grade, depois rerole o Star Potential. Grade S e linhas perfeitas são o último passo, não o primeiro.", "<b>¿Poco zeny?</b> Refina a +10 primero, luego grado, luego rerolea el Star Potential. Grado S y líneas perfectas son el último paso.", "<b>錢不夠？</b>先精煉到 +10，再升等級，最後重洗潛能。S 級與完美詞條是最後一步。")}</li>
  <li>{tr("<b>Then raise the Oath.</b> Once Hell 15 clears are easy, add Oath levels a few at a time. The same build carries on.", "<b>Depois suba o Oath.</b> Quando fechar o Hell 15 ficar fácil, aumente o Oath aos poucos. A mesma build continua servindo.", "<b>Luego sube el Oath.</b> Cuando superar Hell 15 sea fácil, aumenta el Oath poco a poco. La misma build sigue sirviendo.", "<b>再提高 Oath。</b>Hell 15 打得輕鬆後，慢慢增加 Oath 等級，同一套流派可以繼續用。")}</li>
  <li>{tr("<b>Next step:</b> when your gear is complete, the advanced guide shows how to squeeze the most out of the Emperium Festival.", "<b>Próximo passo:</b> quando o equipamento estiver completo, o guia avançado mostra como tirar o máximo no Emperium Festival.", "<b>Siguiente paso:</b> cuando tengas el equipo completo, la guía avanzada muestra cómo sacar el máximo en el Emperium Festival.", "<b>下一步：</b>裝備齊全後，進階攻略教你如何在 Emperium Festival 發揮最大。")}</li>
</ul>
</section>"""
