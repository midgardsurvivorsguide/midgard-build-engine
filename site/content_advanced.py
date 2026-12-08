"""Advanced Kagerou bleed guide in EN / PT / ES / zh-TW. body(lang) returns toc + hero + sections for one language.
Item, card and skill names stay in English (community usage); pacts show the official in-game name in parentheses."""
import json, os

_NM = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "beginner_names.json"), encoding="utf-8"))
_LOC = {"en": "en", "pt": "pt", "es": "es", "zh": "zh_TW"}


def ico(key, cls=""):
    return f'<i class="ico i-{key} {cls}"></i>'


def pact(p, lang):
    e = _NM[f"pact:{p}"]["en"].replace("Pact of ", "").replace(" Pact", "")
    o = _NM[f"pact:{p}"][_LOC[lang]]
    return e if lang == "en" else f"{e} <span class='alt'>({o})</span>"


def cards(*cs):
    return "".join(f'<span class="cd">{ico("card_" + c, "cardic")}<b>{n}×</b> {name}</span>' for c, n, name in cs)


def T(en, pt, es, zh):
    return {"en": en, "pt": pt, "es": es, "zh": zh}


SLOT = {"Weapon": T("Weapon", "Arma", "Arma", "武器"), "Left hand": T("Left hand", "Mão esquerda", "Mano izquierda", "左手"),
        "Head": T("Head", "Cabeça", "Cabeza", "頭部"), "Upper face": T("Upper face", "Rosto (cima)", "Cara (arriba)", "臉上"),
        "Lower face": T("Lower face", "Rosto (baixo)", "Cara (abajo)", "臉下"), "Armor": T("Armor", "Armadura", "Armadura", "鎧甲"),
        "Cape": T("Cape", "Capa", "Capa", "披肩"), "Shoes": T("Shoes", "Sapatos", "Zapatos", "鞋子"), "Accessory": T("Accessory", "Acessório", "Accesorio", "飾品"),
        "Wings": T("Wings", "Asas", "Alas", "翅膀"), "Soul": T("Soul", "Alma", "Alma", "靈魂")}
POT = {"bleed": T("+30% bleed/burn/poison", "+30% sangramento/queimadura/veneno", "+30% sangrado/quemadura/veneno", "+30% 流血/燃燒/中毒"),
       "stats": T("+7% all stats", "+7% todos atributos", "+7% todos los atributos", "+7% 全能力"),
       "boss": T("+15% vs bosses", "+15% contra chefes", "+15% contra jefes", "+15% 對頭目")}
ICON = {"hel_wings": "sword_wings"}   # Wings of Hel use the Sword Wings sprite


def pots(spec, L):
    # spec like [("3", "bleed")] or [("2", "bleed"), ("1", "boss")]
    return ", ".join(f"{n}× {POT[k][L]}" for n, k in spec) if spec else "—"


GEAR = [
    ("Weapon", "kamaitachi", "Kamaitachi", T("+10 · grade S · Wind", "+10 · grade S · Vento", "+10 · grado S · Viento", "+10 · S 級 · 風"), cards(("argiope", 4, "Argiope")), "Huntress",
     [("2", "bleed"), ("1", "boss")], T("Poisons the Emperium on every hit.", "Envenena o Emperium a cada golpe.", "Envenena al Emperium en cada golpe.", "每一下都讓 Emperium 中毒。")),
    ("Left hand", "kamaitachi", "Kamaitachi", T("+10 · grade S · Wind", "+10 · grade S · Vento", "+10 · grado S · Viento", "+10 · S 級 · 風"), cards(("apocalips", 4, "Vesper")), "Serrated",
     [("3", "stats")], T("Left Hand Mastery multiplies everything on this dagger. Vesper: +20% damage and +10% attack speed each.",
                         "A Left Hand Mastery multiplica tudo nesta adaga. Vesper: +20% de dano e +10% de velocidade de ataque cada.",
                         "Left Hand Mastery multiplica todo en esta daga. Vesper: +20% de daño y +10% de velocidad de ataque cada una.",
                         "Left Hand Mastery 放大這把短劍的一切。Vesper：每張 +20% 傷害、+10% 攻速。")),
    ("Head", "ribbon", "Ribbon", T("+10 · grade S", "+10 · grade S", "+10 · grado S", "+10 · S 級"), cards(("katrinn", 4, "Kathryne Keyron")), "Serrated",
     [("2", "boss"), ("1", "bleed")], T("Each Kathryne Keyron is 1 more hit and 1 more shadow. Serrated adds bleed chance and bleed power.",
                                         "Cada Kathryne Keyron é 1 golpe a mais e 1 sombra a mais. Serrated soma chance e força de sangramento.",
                                         "Cada Kathryne Keyron es 1 golpe más y 1 sombra más. Serrated suma probabilidad y potencia de sangrado.",
                                         "每張 Kathryne Keyron 多 1 下攻擊、多 1 個影子。鋸齒增加流血機率與流血傷害。")),
    ("Upper face", "sunglasses", "Sunglasses", T("4 slots", "4 slots", "4 ranuras", "4 卡槽"), cards(("katrinn", 4, "Kathryne Keyron")), "Serrated",
     [("1", "bleed"), ("2", "stats")], T("More hits, more shadows.", "Mais golpes, mais sombras.", "Más golpes, más sombras.", "更多攻擊、更多影子。")),
    ("Lower face", "angel_kiss", "Angel's Kiss", T("Legendary", "Lendário", "Legendario", "傳說"), "—", "—", [("3", "stats")],
     T("+6% all stats, +10% max HP and 1 extra life per run.", "+6% em todos os atributos, +10% de HP máximo e 1 vida extra por run.",
       "+6% a todos los atributos, +10% de HP máximo y 1 vida extra por partida.", "+6% 全能力、+10% 最大 HP，每場多 1 條命。")),
    ("Armor", "odin_blessing", "Odin's Blessing", T("+10 · grade S · Legendary", "+10 · grade S · Lendário", "+10 · grado S · Legendario", "+10 · S 級 · 傳說"), cards(("angeling", 2, "Angeling")), "—",
     [("3", "stats")], T("Ninja Aura gives you much more STR.", "A Ninja Aura dá muito mais STR.", "Ninja Aura te da mucha más STR.", "Ninja Aura 給你更多 STR。")),
    ("Cape", "heavenly_maiden_robe", "Heavenly Maiden Robe", T("+10 · grade S", "+10 · grade S", "+10 · grado S", "+10 · S 級"), cards(("beelzebub", 2, "Beelzebub"), ("nine_tail", 2, "Nine Tail")), "Huntress",
     [("3", "stats")], T("Beelzebub means more bleeding.", "Beelzebub é mais sangramento.", "Beelzebub es más sangrado.", "Beelzebub 帶來更多流血。")),
    ("Shoes", "odin_boots", "Boots of Odin", T("+10 · grade S · Legendary", "+10 · grade S · Lendário", "+10 · grado S · Legendario", "+10 · S 級 · 傳說"), cards(("eddga", 2, "Eddga")), "—",
     [("3", "stats")], T("Eddga: +10% damage each, and it sets the target on fire (one more affliction for Agony).", "Eddga: +10% de dano cada, e põe fogo no alvo (mais um mal para o Agony).",
                         "Eddga: +10% de daño cada una, y quema al objetivo (una aflicción más para Agony).", "Eddga：每張 +10% 傷害，並讓目標燃燒（苦痛契約多一種異常）。")),
    ("Accessory", "glacial_heart", "Glacial Heart", T("+10 · Unique", "+10 · Único", "+10 · Único", "+10 · 唯一"), cards(("vitata", 2, "Vitata")), "—",
     [("3", "stats")], T("Keeps the Emperium freeze-marked, so your Wind hits do almost double.", "Mantém o Emperium com a marca de gelo, então seus golpes de Vento quase dobram.",
                         "Mantiene al Emperium con la marca de hielo, así tus golpes de Viento casi se duplican.", "讓 Emperium 一直帶著冰凍標記，風屬性攻擊幾乎翻倍。")),
    ("Accessory", "earring", "Earring", T("+10 · grade S", "+10 · grade S", "+10 · grado S", "+10 · S 級"), cards(("vitata", 4, "Vitata")), "Huntress",
     [("3", "stats")], T("Vitata means a stronger Ninja Aura.", "Vitata deixa a Ninja Aura mais forte.", "Vitata hace más fuerte a Ninja Aura.", "Vitata 讓 Ninja Aura 更強。")),
    ("Wings", "hel_wings", "Wings of Hel", T("+10", "+10", "+10", "+10"), cards(("apocalips", 2, "Vesper")), "—", [("3", "stats")],
     T("Vesper adds damage and attack speed. The record used plain Sword Wings; Wings of Hel are the same wings awakened (all bonuses x1.5).",
       "Vesper dá dano e velocidade de ataque. O recorde usou Sword Wings comuns; as Wings of Hel são as mesmas asas despertadas (todos os bônus x1,5).",
       "Vesper da daño y velocidad de ataque. El récord usó Sword Wings normales; las Wings of Hel son las mismas alas despertadas (todos los bonos x1,5).",
       "Vesper 增加傷害與攻速。紀錄用的是普通 Sword Wings；Wings of Hel 是覺醒版（所有加成 x1.5）。")),
    ("Soul", "diabolus_ring", "Soul of Diabolus Ring", T("Legendary soul", "Alma lendária", "Alma legendaria", "傳說靈魂"), "—", "—", [],
     T("The ring's Legendary effect without its stats: poison makes the Emperium take double the extra damage.",
       "O efeito Lendário do anel sem os atributos: o veneno faz o Emperium receber o dobro de dano extra.",
       "El efecto Legendario del anillo sin sus atributos: el veneno hace que el Emperium reciba el doble de daño extra.",
       "戒指的傳說效果（不含能力值）：毒讓 Emperium 承受雙倍額外傷害。")),
]

# the record's auto-pick order (key, name, limit); every limited row is banished at its limit
PRIO = [("mirror_image", "Mirror Image EX", None), ("cicada_skin_shed", "Cicada Skin Shed", "1"), ("ninja_aura", "Ninja Aura EX", None),
        ("ninja_mastery", "Ninja Mastery", "1"), (None, "VIT", "16"), ("signum_crucis", "Signum Crucis", None),
        ("right_hand_mastery", "Right Hand Mastery", "1"), ("left_hand_mastery", "Left Hand Mastery", None), ("first_aid", "First Aid", "5"),
        (None, "LUK", None), (None, "AGI", None), (None, "DEX", None), (None, "STR", "29")]

TOC = [("how", T("How it works", "Como funciona", "Cómo funciona", "運作方式")), ("gear", T("Gear", "Equipamento", "Equipo", "裝備")),
       ("cards", T("Album, pet and Plagiarism", "Álbum, pet e Plagiarism", "Álbum, mascota y Plagiarism", "卡冊、寵物與剽竊")),
       ("skills", T("Skills and stats", "Skills e atributos", "Habilidades y atributos", "技能與能力值")),
       ("priority", T("Upgrade priority", "Prioridade de upgrades", "Prioridad de mejoras", "強化優先順序")),
       ("run", T("During the run", "Durante a run", "Durante la partida", "遊戲中")),
       ("festival", T("Festival setup", "Setup do festival", "Preparación del festival", "祭典設定"))]


from bleed_note import rhm_box


def body(L):
    t = lambda d: d[L]
    tr = lambda en, pt, es, zh: {"en": en, "pt": pt, "es": es, "zh": zh}[L]
    gear = "".join(
        f'<div class="g"><div class="gh">{ico("item_" + ICON.get(k, k))}<div><div class="slot">{SLOT[s][L]}</div><div class="gn">{n}</div><div class="gs">{r[L]}</div></div></div>'
        f'<div class="gc">{c}</div><div class="gt"><span>Trait</span> {tt} &nbsp; <span class="purple">Star Potential</span> {pots(p, L)}</div><div class="why">{w[L]}</div></div>'
        for s, k, n, r, c, tt, p, w in GEAR)
    toc = f'<nav class="toc" aria-label="Contents"><b>{tr("Contents", "Conteúdo", "Contenido", "目錄")}</b>' + "".join(
        f'<a href="#{L}-{i}">{x[L]}</a>' for i, x in TOC) + "</nav>"
    banish = "".join(f'<span class="pill x">{n}</span>' for n in ["Throw Shuriken", "Throw Huuma", "Flaming Petals", "Kunai Explosion", "Kunai Splash",
                                                                 "Cross Slash", "Final Strike", "Exploding Dragon", "Huuma Storm", "Meikyou Shisui",
                                                                 "Shuriken Training", "INT"])
    H = {i: x[L] for i, x in TOC}
    nolim = tr("no limit", "sem limite", "sin límite", "無上限")
    prio = "".join(f"<tr><td class='n'>{i + 1}</td><td>{ico('skill_' + k, 'small') if k else ''} <b>{n}</b></td>"
                   f"<td class='n'>{lim or nolim}</td><td class='n'>{tr('yes', 'sim', 'sí', '是') if lim else '—'}</td></tr>"
                   for i, (k, n, lim) in enumerate(PRIO))

    def row(k, name, target, w, why):
        bar = f'<span class="meter" style="width:{w}px"></span>' if w else ""
        return f"<tr><td class='sk'>{ico('skill_' + k)} <b>{name}</b></td><td class='n'>{target}</td><td class='bar'>{bar}</td><td class='whyc'>{why}</td></tr>"

    nolimit = tr("~460, no limit", "~460, sem limite", "~460, sin límite", "~460，無上限")
    stop = tr("~140 then stop", "~140 e para", "~140 y para", "~140 後停止")
    return f"""{toc}
<header class="hero">{ico('skill_left_hand_mastery', 'heroic')}<div><h1>{tr("Kagerou Bleed Build", "Kagerou: Build de Sangramento", "Kagerou: Build de Sangrado", "Kagerou 流血流派")}</h1>
<p>{tr("The build of the rank-1 Ninja in the Emperium Festival: <b>122 Emperiums (11.73 Sx)</b>. Basic-attack bleeds, two daggers, shadows. For players who already own Legendary gear, MVP cards and a lot of Star Crumbs.",
       "A build do Ninja rank 1 no Emperium Festival: <b>122 Emperiums (11,73 Sx)</b>. Sangramento no ataque básico, duas adagas e sombras. Para quem já tem equipamento Lendário, cartas de MVP e muitas Star Crumbs.",
       "La build del Ninja rank 1 en el Emperium Festival: <b>122 Emperiums (11,73 Sx)</b>. Sangrado con el ataque básico, dos dagas y sombras. Para quien ya tiene equipo Legendario, cartas de MVP y muchas Star Crumbs.",
       "Emperium Festival Ninja 第一名的流派：<b>122 個 Emperium（11.73 Sx）</b>。普攻流血、雙短劍、影子。適合已有傳說裝備、MVP 卡片與大量 Star Crumbs 的玩家。")}</p></div></header>
<div class="tw"><table><thead><tr><th>{tr("Map", "Mapa", "Mapa", "地圖")}</th><th>{tr("Level", "Nível", "Nivel", "等級")}</th><th>{tr("Time", "Tempo", "Tiempo", "時間")}</th><th>Danger</th><th>Hel Marks</th><th>Karma</th><th>{tr("Rerolls", "Rerolls", "Rerolls", "重抽")}</th><th>{tr("Revives", "Revives", "Revives", "復活")}</th></tr></thead>
<tbody><tr><td>Cursed Abbey</td><td class="n">576</td><td class="n">41 min</td><td class="n">30</td><td class="n">17</td><td>{tr("Dark (-100), Hel Pact boon ×13", "Sombrio (-100), bênção Hel Pact ×13", "Oscuro (-100), bendición Hel Pact ×13", "黑暗（-100），Hel Pact 恩惠 ×13")}</td><td class="n">50</td><td class="n">5</td></tr></tbody></table></div>

<section id="{L}-how"><h2>{H['how']}</h2>
<div class="flow">
  <div><b>1</b><span class="t">{tr("Hit very fast", "Bata muito rápido", "Golpea muy rápido", "高速攻擊")}</span>{tr("Your basic attack hits many times every second, and your shadows copy every hit.", "Seu ataque básico acerta várias vezes por segundo, e suas sombras copiam cada golpe.", "Tu ataque básico golpea muchas veces por segundo, y tus sombras copian cada golpe.", "普攻每秒命中很多次，影子會複製每一下。")}</div>
  <div><b>2</b><span class="t">{tr("Every hit cuts", "Cada golpe corta", "Cada golpe corta", "每下都割傷")}</span>{tr("Each hit makes the target bleed. The bleed stores the damage.", "Cada golpe faz o alvo sangrar. O sangramento guarda o dano.", "Cada golpe hace sangrar al objetivo. El sangrado guarda el daño.", "每一下都讓目標流血，流血會累積傷害。")}</div>
  <div><b>3</b><span class="t">{tr("Burst", "Explosão", "Estallido", "爆發")}</span>{tr("At 5 cuts all the stored damage explodes at once: about 96% of your damage.", "Com 5 cortes todo o dano guardado explode de uma vez: uns 96% do seu dano.", "A los 5 cortes todo el daño guardado estalla de golpe: cerca del 96% de tu daño.", "5 次割傷後累積傷害一次爆發：約佔你 96% 的傷害。")}</div>
</div>
<div class="box y"><h3>{tr("The 3 golden rules", "As 3 regras de ouro", "Las 3 reglas de oro", "三大黃金法則")}</h3><ol style="margin:4px 0 0; padding-left:20px">
  <li>{tr("<b>Mirror Image and Left Hand Mastery are your skills.</b> Mark both as favourites: almost every level-up goes into them, Mirror Image first.", "<b>Mirror Image e Left Hand Mastery são as suas skills.</b> Marque as duas como favoritas: quase todo level-up vai para elas, Mirror Image primeiro.", "<b>Mirror Image y Left Hand Mastery son tus habilidades.</b> Márcalas como favoritas: casi cada subida de nivel va ahí, Mirror Image primero.", "<b>Mirror Image 與 Left Hand Mastery 是你的核心技能。</b>兩個都設為最愛：幾乎每次升級都點它們，Mirror Image 優先。")}</li>
  <li>{tr("<b>Only basic attacks.</b> Banish the throwing and ninjutsu skills so the game never offers them.", "<b>Só ataque básico.</b> Bana as skills de arremesso e ninjutsu para o jogo nunca oferecer.", "<b>Solo ataque básico.</b> Destierra las habilidades de lanzamiento y ninjutsu para que el juego no las ofrezca.", "<b>只用普攻。</b>放逐投擲與忍術技能，讓遊戲不再出現它們。")}</li>
  <li>{tr("<b>The run makes your festival build.</b> The stronger you finish the run (level, Hel Marks), the more Emperiums you break.", "<b>A run monta a sua build do festival.</b> Quanto mais forte você terminar a run (nível, Hel Marks), mais Emperiums você quebra.", "<b>La partida arma tu build del festival.</b> Cuanto más fuerte termines la partida (nivel, Hel Marks), más Emperiums rompes.", "<b>遊戲決定你的祭典配置。</b>結束時越強（等級、Hel 印記），打破的 Emperium 越多。")}</li></ol></div>
<h3>{tr("Why these pieces work together", "Por que essas peças funcionam juntas", "Por qué estas piezas funcionan juntas", "為什麼這些裝備能搭配")}</h3>
<div class="two">
  <div class="box">{ico('item_kamaitachi')} {tr("<b>Two daggers.</b> The left-hand dagger gets stronger with every Left Hand Mastery level. At high levels it counts like 8 daggers.", "<b>Duas adagas.</b> A adaga da mão esquerda fica mais forte a cada nível de Left Hand Mastery. Em nível alto ela vale umas 8 adagas.", "<b>Dos dagas.</b> La daga de la mano izquierda se hace más fuerte con cada nivel de Left Hand Mastery. A nivel alto cuenta como 8 dagas.", "<b>雙短劍。</b>左手短劍隨 Left Hand Mastery 等級變強，高等級時約等於 8 把。")}</div>
  <div class="box">{ico('card_katrinn', 'cardic')} {tr("<b>Kathryne Keyron and Angeling</b> give +1 hit per swing <i>and</i> +1 shadow. More shadows, more hits, more bleeding.", "<b>Kathryne Keyron e Angeling</b> dão +1 golpe por ataque <i>e</i> +1 sombra. Mais sombras, mais golpes, mais sangramento.", "<b>Kathryne Keyron y Angeling</b> dan +1 golpe por ataque <i>y</i> +1 sombra. Más sombras, más golpes, más sangrado.", "<b>Kathryne Keyron 與 Angeling</b> 每次揮擊 +1 下攻擊<i>並且</i> +1 個影子。更多影子、更多攻擊、更多流血。")}</div>
  <div class="box">{ico('item_glacial_heart')} {tr("<b>Glacial Heart</b> keeps freezing the Emperium. Wind daggers hit frozen targets much harder.", "<b>Glacial Heart</b> fica congelando o Emperium. Adagas de Vento batem muito mais forte em alvo congelado.", "<b>Glacial Heart</b> congela al Emperium una y otra vez. Las dagas de Viento golpean mucho más fuerte a un objetivo congelado.", "<b>Glacial Heart</b> 持續冰凍 Emperium，風屬性短劍對冰凍目標傷害大增。")}</div>
  <div class="box">{ico('item_diabolus_ring')} {tr("<b>Argiope and Diabolus Ring</b> poison the target. Every poison stack makes it take more damage from everything.", "<b>Argiope e Diabolus Ring</b> envenenam o alvo. Cada carga de veneno faz ele receber mais dano de tudo.", "<b>Argiope y Diabolus Ring</b> envenenan al objetivo. Cada carga de veneno le hace recibir más daño de todo.", "<b>Argiope 與 Diabolus Ring</b> 讓目標中毒，每層毒都讓它承受更多傷害。")}</div>
</div></section>

<section id="{L}-gear"><h2>{H['gear']}</h2>
<p class="muted">{tr("Everything +10 and grade S where it can be. Star Potential lines should be perfect (Legendary).", "Tudo +10 e grade S onde der. As linhas de Star Potential devem ser perfeitas (Lendárias).", "Todo +10 y grado S donde se pueda. Las líneas de Star Potential deben ser perfectas (Legendarias).", "能升的都 +10、S 級。星之潛能詞條要完美（傳說）。")}</p>
<div class="grid">{gear}</div>
</section>

<section id="{L}-cards"><h2>{H['cards']}</h2>
<div class="two">
  <div class="box">{ico('card_angeling', 'cardic')} <b>{tr("Album", "Álbum", "Álbum", "卡冊")}:</b> Angeling · Kathryne Keyron · Argiope · Soldier Skeleton</div>
  <div class="box">{ico('card_knight_of_windstorm', 'cardic')} <b>{tr("Pet", "Pet", "Mascota", "寵物")}:</b> Stormy Knight <span class="muted">({tr("+6% move and attack speed, +20% on weak elements and frozen targets, Storm Gust every 8 s", "+6% de movimento e velocidade de ataque, +20% em elemento fraco e alvo congelado, Storm Gust a cada 8 s", "+6% de movimiento y velocidad de ataque, +20% a elemento débil y objetivos congelados, Storm Gust cada 8 s", "+6% 移速與攻速，對弱點屬性與冰凍目標 +20%，每 8 秒 Storm Gust")})</span></div>
</div>
<div class="box">{ico('skill_signum_crucis')} {tr("<b>Getting Signum Crucis.</b> It is not a Ninja skill: you copy it with Plagiarism. Play a Thief (or Rogue / Assassin) run in Rachel Sanctuary and defeat the Beholder Master. Then pick Signum as your shared Plagiarism skill and it shows up in your Ninja's level-ups.",
"<b>Como pegar o Signum Crucis.</b> Não é skill de Ninja: você copia com o Plagiarism. Jogue uma run de Thief (ou Rogue / Assassin) no Rachel Sanctuary e derrote o Beholder Master. Depois escolha o Signum como skill de Plagiarism compartilhada, e ele aparece nos level-ups do Ninja.",
"<b>Cómo conseguir Signum Crucis.</b> No es una habilidad de Ninja: la copias con Plagiarism. Juega una partida de Thief (o Rogue / Assassin) en Rachel Sanctuary y derrota al Beholder Master. Después elige Signum como tu habilidad de Plagiarism compartida y aparecerá en las subidas de nivel de tu Ninja.",
"<b>取得 Signum Crucis。</b>它不是 Ninja 的技能，要用剽竊複製：用 Thief（或 Rogue / Assassin）在 Rachel Sanctuary 打倒 Beholder Master，再把 Signum 設為共享的剽竊技能，Ninja 升級時就會出現。")}</div>
</section>

<section id="{L}-skills"><h2>{H['skills']}</h2>
<p class="muted">{tr("Skill levels at the end of the record run (level 576, 41 minutes).", "Níveis das skills no fim da run do recorde (nível 576, 41 minutos).", "Niveles de habilidades al final de la partida del récord (nivel 576, 41 minutos).", "紀錄通關結束時的技能等級（576 級，41 分鐘）。")}</p>
<div class="tw"><table class="skilltbl"><thead><tr><th>Skill</th><th>{tr("Level", "Nível", "Nivel", "等級")}</th><th></th><th>{tr("Why", "Por quê", "Por qué", "原因")}</th></tr></thead><tbody>
{row('mirror_image', 'Mirror Image EX', '518', 150, tr('Shadows copy every hit, and every copied hit can bleed.', 'Sombras copiam cada golpe, e cada golpe copiado pode sangrar.', 'Las sombras copian cada golpe, y cada golpe copiado puede sangrar.', '影子複製每一下攻擊，每一下都能造成流血。'))}
{row('left_hand_mastery', 'Left Hand Mastery', '263', 76, tr('Bigger bleed bursts, a stronger left dagger, more double hits.', 'Explosões de sangramento maiores, adaga esquerda mais forte, mais golpes duplos.', 'Estallidos de sangrado más grandes, daga izquierda más fuerte, más golpes dobles.', '更大的流血爆發、更強的左手短劍、更多連擊。'))}
{row('ninja_aura', 'Ninja Aura EX', '238', 69, tr('Free STR, and STR is your damage.', 'STR de graça, e STR é o seu dano.', 'STR gratis, y la STR es tu daño.', '免費 STR，STR 就是你的傷害。'))}
{row('signum_crucis', 'Signum Crucis', '147', 43, tr('The Emperium takes much more damage.', 'O Emperium recebe muito mais dano.', 'El Emperium recibe mucho más daño.', 'Emperium 承受更多傷害。'))}
{row('first_aid', 'First Aid', '5', 0, tr('Heals you during the run.', 'Cura você durante a run.', 'Te cura durante la partida.', '遊戲中治療你。'))}
{row('ninja_mastery', 'Ninja Mastery', '1–2', 0, tr('One level, then banish it.', 'Um nível e bana.', 'Un nivel y destiérrala.', '點 1 級後放逐。'))}
{row('cicada_skin_shed', 'Cicada Skin Shed', '1', 0, tr('Dodges a hit every few seconds.', 'Desvia de um golpe a cada poucos segundos.', 'Esquiva un golpe cada pocos segundos.', '每隔幾秒閃避一次。'))}
{row('right_hand_mastery', 'Right Hand Mastery', '1', 0, tr('Level 1 is enough here: 2 Beelzebub + Blood Pact already give 90% bleed chance.', 'Nível 1 basta aqui: 2 Beelzebub + Blood Pact já dão 90% de chance de sangrar.', 'Nivel 1 basta aquí: 2 Beelzebub + Blood Pact ya dan 90% de sangrado.', '這裡 1 級就夠：2 張 Beelzebub + 鮮血契約已有 90% 流血機率。'))}
</tbody></table></div>
{rhm_box(L, ico)}
<div class="two">
  <div class="box g"><h3>{tr("Put points in", "Coloque pontos em", "Pon puntos en", "能力點放在")}</h3>{tr("LUK, AGI and DEX with no limit. VIT up to 16 and STR up to 29, then banish them. The record ended with AGI 162, DEX 180, LUK 176.", "LUK, AGI e DEX sem limite. VIT até 16 e STR até 29, depois bana. O recorde terminou com AGI 162, DEX 180, LUK 176.", "LUK, AGI y DEX sin límite. VIT hasta 16 y STR hasta 29, luego destiérralos. El récord terminó con AGI 162, DEX 180, LUK 176.", "LUK、AGI、DEX 無上限。VIT 到 16、STR 到 29 後放逐。紀錄結束時 AGI 162、DEX 180、LUK 176。")}</div>
  <div class="box r"><h3>{tr("Never", "Nunca", "Nunca", "絕對不要")}</h3>{tr("INT, and STR past 29. Ninja Aura already gives you plenty of both. Banish INT with Holy Water at the start of the run.", "INT, e STR acima de 29. A Ninja Aura já dá muito dos dois. Bana INT com Holy Water logo no começo da run.", "INT, y STR por encima de 29. Ninja Aura ya te da mucho de ambos. Destierra INT con Holy Water al empezar la partida.", "INT，以及超過 29 的 STR。Ninja Aura 已經給很多了，遊戲一開始就用聖水放逐 INT。")}</div>
</div>
</section>

<section id="{L}-priority"><h2>{H['priority']}</h2>
<div class="two prio">
  <div><h3>{tr("Upgrade priority", "Prioridade de upgrades", "Prioridad de mejoras", "強化優先順序")}</h3>
  <div class="tw"><table><thead><tr><th>#</th><th>{tr("Upgrade", "Upgrade", "Mejora", "強化")}</th><th>{tr("Level limit", "Limite", "Límite", "上限")}</th><th>{tr("Banish at limit", "Banir no limite", "Desterrar al límite", "達上限放逐")}</th></tr></thead><tbody>{prio}</tbody></table></div></div>
  <div><h3>{tr("Banish (Holy Water)", "Banir (Holy Water)", "Desterrar (Holy Water)", "放逐（聖水）")}</h3><div class="pills">{banish}</div>
  <p class="muted">{tr("Favourites: Mirror Image and Left Hand Mastery. Turn on \u201cSkills and evolutions first\u201d.", "Favoritas: Mirror Image e Left Hand Mastery. Ligue \u201cSkills e evoluções primeiro\u201d.", "Favoritas: Mirror Image y Left Hand Mastery. Activa \u201cHabilidades y evoluciones primero\u201d.", "最愛：Mirror Image 與 Left Hand Mastery。開啟「技能與進化優先」。")}</p></div>
</div>
</section>

<section id="{L}-run"><h2>{H['run']}</h2>
<div class="two">
  <div class="box"><h3>{tr("Pacts", "Pactos", "Pactos", "契約")}</h3>{ico('pact_blood')} {pact('blood', L)} · {ico('pact_agony')} {pact('agony', L)} · {ico('pact_grace')} {pact('grace', L)}<br><span class="muted">{tr("Grace helps you heal and survive.", "O Grace ajuda a curar e sobreviver.", "Grace ayuda a curarte y sobrevivir.", "恩典契約幫助你治療與生存。")}</span></div>
  <div class="box"><h3>{tr("Dishes", "Pratos", "Platos", "料理")}</h3>{ico('dish_desert_scorpions')} Desert Scorpions · {ico('dish_mastela_wine')} Mastela Wine · Immortal Stew<br><span class="muted">{tr("Stew gives max HP for every kill.", "O Stew dá HP máximo a cada abate.", "El Stew da HP máximo por cada muerte.", "Stew 每擊殺一隻增加最大 HP。")}</span></div>
</div>
<div class="box g"><h3>{tr("Niflheim route (dark path)", "Rota de Niflheim (caminho sombrio)", "Ruta de Niflheim (camino oscuro)", "尼芙爾海姆路線（黑暗路線）")}</h3><ul class="tips">
  <li>{tr("<b>Open every Corrupt Chest:</b> each Hel Mark is +8% damage forever in that build.", "<b>Abra todo Corrupt Chest:</b> cada Hel Mark é +8% de dano para sempre naquela build.", "<b>Abre cada Corrupt Chest:</b> cada Hel Mark es +8% de daño para siempre en esa build.", "<b>打開每個腐化寶箱：</b>每個 Hel 印記在該配置永久 +8% 傷害。")}</li>
  <li>{tr("<b>Win the Niflheim MVP raids:</b> each win is a big damage boost, but you also take more damage.", "<b>Vença as raids de MVP de Niflheim:</b> cada vitória é um grande aumento de dano, mas você também recebe mais dano.", "<b>Gana las incursiones de MVP de Niflheim:</b> cada victoria es un gran aumento de daño, pero también recibes más daño.", "<b>贏下尼芙爾海姆 MVP 襲擊：</b>每次勝利大幅提升傷害，但你也會承受更多傷害。")}</li>
  <li>{tr("<b>Survive past 40:00:</b> more time, more levels, more damage. The record went to 41 minutes, level 576, with 17 Hel Marks and 13 Hel Pact boons (Karma Dark -100).", "<b>Sobreviva além de 40:00:</b> mais tempo, mais nível, mais dano. O recorde foi até 41 minutos, nível 576, com 17 Hel Marks e 13 bênçãos de Hel Pact (Karma Sombrio -100).", "<b>Sobrevive más allá de 40:00:</b> más tiempo, más nivel, más daño. El récord llegó a 41 minutos, nivel 576, con 17 Hel Marks y 13 bendiciones de Hel Pact (Karma Oscuro -100).", "<b>撐過 40:00：</b>時間越長、等級越高、傷害越高。紀錄撐到 41 分鐘、576 級，17 個 Hel 印記、13 次 Hel Pact 恩惠（業力黑暗 -100）。")}</li></ul></div>
<h3>{tr("God altars in the record (31 blessings)", "Altares no recorde (31 bênçãos)", "Altares en el récord (31 bendiciones)", "紀錄中的神壇（31 次祝福）")}</h3>
<div class="tw"><table><tbody>
  <tr><td><span class="dot ok"></span><b>Valkyrie ×5</b></td><td>{tr("Damage that multiplies everything.", "Dano que multiplica tudo.", "Daño que multiplica todo.", "會乘算所有東西的傷害。")}</td></tr>
  <tr><td><span class="dot ok"></span><b>Freyja ×5</b></td><td>{tr("More critical chance and critical damage.", "Mais chance e dano crítico.", "Más probabilidad y daño crítico.", "更多爆擊率與爆擊傷害。")}</td></tr>
  <tr><td><span class="dot ok"></span><b>Odin ×6</b></td><td>{tr("Procs trigger more often.", "Procs saem com mais frequência.", "Los procs salen más a menudo.", "觸發效果更常發動。")}</td></tr>
  <tr><td><span class="dot ok"></span><b>Yggdrasil ×2</b></td><td>{tr("Extra revives (the record used 5).", "Revives extras (o recorde usou 5).", "Revives extra (el récord usó 5).", "額外復活（紀錄用了 5 次）。")}</td></tr>
  <tr><td><span class="dot mid"></span><b>Emperium ×6 · Niflheim ×5 · Thor ×2</b></td><td>{tr("Also taken in the record.", "Também pegos no recorde.", "También tomados en el récord.", "紀錄中也有拿。")}</td></tr>
</tbody></table></div>
</section>

<section id="{L}-festival"><h2>{H['festival']}</h2>
<div class="box r">{tr("<b>Important:</b> the festival uses your pacts, pet and dishes from <i>right now</i>, not from the run. Change them before you go.", "<b>Importante:</b> o festival usa os pactos, o pet e os pratos que você tem <i>agora</i>, não os da run. Troque antes de entrar.", "<b>Importante:</b> el festival usa tus pactos, mascota y platos de <i>ahora mismo</i>, no los de la partida. Cámbialos antes de entrar.", "<b>重要：</b>祭典使用你<i>現在</i>的契約、寵物與料理，而不是遊戲中的。進去前先換好。")}</div>
<div class="two">
  <div class="box y"><h3>{tr("Festival pacts", "Pactos do festival", "Pactos del festival", "祭典契約")}</h3>{ico('pact_blood')} {pact('blood', L)} · {ico('pact_agony')} {pact('agony', L)} · {ico('pact_grace')} {pact('grace', L)}<br><span class="muted">{tr("The same three as the run: nothing to switch.", "Os mesmos três da run: nada para trocar.", "Los mismos tres de la partida: nada que cambiar.", "與遊戲中相同的三個：不用切換。")}</span></div>
  <div class="box y"><h3>{tr("Festival dishes", "Pratos do festival", "Platos del festival", "祭典料理")}</h3>{ico('dish_steamed_tongue')} Steamed Tongue · {ico('dish_desert_scorpions')} Desert Scorpions · {ico('dish_mastela_wine')} Mastela Wine</div>
</div>
<ul class="check">
  <li>{tr("Pet", "Pet", "Mascota", "寵物")}: <b>Stormy Knight</b> {ico('card_knight_of_windstorm', 'cardic')}</li>
  <li>{tr("Album: Argiope, Kathryne Keyron, Angeling, Soldier Skeleton. Plagiarism: Signum Crucis", "Álbum: Argiope, Kathryne Keyron, Angeling, Soldier Skeleton. Plagiarism: Signum Crucis", "Álbum: Argiope, Kathryne Keyron, Angeling, Soldier Skeleton. Plagiarism: Signum Crucis", "卡冊：Argiope、Kathryne Keyron、Angeling、Soldier Skeleton。剽竊：Signum Crucis")}</li>
  <li>{tr("<b>Death Sentence on</b> in settings (+30% vs bosses; the Emperium is a boss)", "<b>Death Sentence ligado</b> nas configurações (+30% contra chefes; o Emperium é chefe)", "<b>Death Sentence activado</b> en ajustes (+30% contra jefes; el Emperium es un jefe)", "設定中<b>開啟 Death Sentence</b>（對頭目 +30%； Emperium 算頭目）")}</li>
  <li>{tr('If you use Immortal Stew in the run, switch to Steamed Tongue before the festival', 'Se usar Immortal Stew na run, troque para Steamed Tongue antes do festival', 'Si usas Immortal Stew en la partida, cambia a Steamed Tongue antes del festival', '如果遊戲中用 Immortal Stew，祭典前換成 Steamed Tongue')}</li>
</ul>
<p class="foot">{tr("Record set on Midgard Survivors 0.2.7 (122 Emperiums, 11.73 Sx). Every ×1.4 more damage is one more Emperium. Results depend on your account (level, Hel Marks, refines).", "Recorde feito no Midgard Survivors 0.2.7 (122 Emperiums, 11,73 Sx). Cada ×1,4 de dano é mais um Emperium. O resultado depende da sua conta (nível, Hel Marks, refinos).", "Récord hecho en Midgard Survivors 0.2.7 (122 Emperiums, 11,73 Sx). Cada ×1,4 de daño es un Emperium más. El resultado depende de tu cuenta (nivel, Hel Marks, refinados).", "紀錄於 Midgard Survivors 0.2.7 達成（122 個 Emperium，11.73 Sx）。傷害每 ×1.4 就多打破一個 Emperium。結果取決於你的帳號（等級、Hel 印記、精煉）。")}</p>
</section>"""
