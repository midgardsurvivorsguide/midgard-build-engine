"""Advanced Champion combo build (Emperium Festival, single target) in EN / PT / ES / zh-TW.
Numbers come from builds/model/combo_model.py + combo_opt.py (0.2.7 code). body(lang) returns toc + hero + sections."""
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


SLOT = {"Weapon": T("Weapon", "Arma", "Arma", "武器"), "Head": T("Head", "Cabeça", "Cabeza", "頭部"),
        "Upper face": T("Upper face", "Rosto (cima)", "Cara (arriba)", "臉上"), "Lower face": T("Lower face", "Rosto (baixo)", "Cara (abajo)", "臉下"),
        "Armor": T("Armor", "Armadura", "Armadura", "鎧甲"), "Cape": T("Cape", "Capa", "Capa", "披肩"), "Shoes": T("Shoes", "Sapatos", "Zapatos", "鞋子"),
        "Accessory": T("Accessory", "Acessório", "Accesorio", "飾品"), "Shield": T("Shield", "Escudo", "Escudo", "盾牌"), "Wings": T("Wings", "Asas", "Alas", "翅膀"), "Soul": T("Soul", "Alma", "Alma", "靈魂")}
S7 = T("3× +7% all stats", "3× +7% todos atributos", "3× +7% todos los atributos", "3× +7% 全能力")
P10 = T("+10 · grade S", "+10 · grade S", "+10 · grado S", "+10 · S 級")

GEAR = [
    ("Weapon", "berserk_knuckle", "Berserk Knuckle", T("+10 · grade S · Legendary · Wind", "+10 · grade S · Lendário · Vento", "+10 · grado S · Legendario · Viento", "+10 · S 級 · 傳說 · 風"),
     cards(("argiope", 2, "Argiope")), "—",
     T("Every combo hit adds +5% fury, up to ×2, and the fury lasts 6 s after each combo. With a combo every 1.17 s it stays at ×2. Argiope poisons the target.",
       "Cada golpe do combo soma +5% de fúria, até ×2, e a fúria dura 6 s depois de cada combo. Com um combo a cada 1,17 s ela fica sempre em ×2. Argiope envenena o alvo.",
       "Cada golpe del combo suma +5% de furia, hasta ×2, y la furia dura 6 s después de cada combo. Con un combo cada 1,17 s se queda en ×2. Argiope envenena al objetivo.",
       "每下連段 +5% 狂怒，最高 ×2，每次連段後維持 6 秒。每 1.17 秒一套連段，狂怒一直維持 ×2。Argiope 讓目標中毒。")),
    ("Shield", "bradium_shield", "Bradium Shield", T("+10 · grade S · Legendary", "+10 · grade S · Lendário", "+10 · grado S · Legendario", "+10 · S 級 · 傳說"), "—", "—",
     T("+40% weak bonus on the freeze mark, and +7% all stats from each line.", "+40% de weak bonus na marca de gelo, e +7% todos atributos em cada linha.",
       "+40% de weak bonus en la marca de hielo, y +7% todos los atributos en cada línea.", "冰凍標記 +40% 弱點加成，每條詞條 +7% 全能力。")),
    ("Head", "apple_of_archer", "Apple of Archer", P10, cards(("agav", 4, "Agav")), "Hunter",
     T("Agav: stronger bleed bursts.", "Agav: explosões de sangramento mais fortes.", "Agav: estallidos de sangrado más fuertes.", "Agav：更強的流血爆發。")),
    ("Upper face", "sunglasses", "Sunglasses", T("4 slots", "4 slots", "4 ranuras", "4 卡槽"), cards(("agav", 4, "Agav")), "Serrated",
     T("The Serrated trait makes your basic attack bleed.", "O trait Serrated faz seu ataque básico sangrar.", "El rasgo Serrated hace sangrar tu ataque básico.", "Serrated 特性讓普攻造成流血。")),
    ("Lower face", "fish_in_mouth", "Fish in Mouth", T("no cards", "sem cartas", "sin cartas", "無卡槽"), "—", "—",
     T("Extra damage on MVPs, and the Emperium counts as one.", "Dano extra em MVP, e o Emperium conta como MVP.", "Daño extra a MVP, y el Emperium cuenta como uno.", "對 MVP 額外傷害，Emperium 也算 MVP。")),
    ("Armor", "odin_blessing", "Odin's Blessing", T("+10 · grade S · Legendary", "+10 · grade S · Lendário", "+10 · grado S · Legendario", "+10 · S 級 · 傳說"),
     cards(("angeling", 2, "Angeling")), "—",
     T("Each Angeling is +1 hit on every swing.", "Cada Angeling é +1 golpe em cada ataque.", "Cada Angeling es +1 golpe en cada ataque.", "每張 Angeling 每次揮擊 +1 下。")),
    ("Cape", "pauldron", "Pauldron", P10, cards(("beelzebub", 2, "Beelzebub"), ("nine_tail", 2, "Nine Tail")), "Hunter",
     T("Beelzebub: attack speed and bleed chance. Nine Tail: buff power.", "Beelzebub: velocidade de ataque e chance de sangramento. Nine Tail: potência de buffs.",
       "Beelzebub: velocidad de ataque y probabilidad de sangrado. Nine Tail: potencia de bufos.", "Beelzebub：攻速與流血機率。Nine Tail：增益效果。")),
    ("Shoes", "odin_boots", "Boots of Odin", T("+10 · grade S · Legendary", "+10 · grade S · Lendário", "+10 · grado S · Legendario", "+10 · S 級 · 傳說"),
     cards(("eddga", 2, "Eddga")), "—",
     T("Eddga sets the target on fire: bleed + poison + burn is ×1.36 with Agony.", "Eddga põe fogo no alvo: sangramento + veneno + queimadura dá ×1,36 com o Agony.",
       "Eddga quema al objetivo: sangrado + veneno + quemadura da ×1,36 con Agony.", "Eddga 讓目標燃燒：流血 + 中毒 + 燃燒，配合苦痛契約 ×1.36。")),
    ("Accessory", "glacial_heart", "Glacial Heart", T("+10 · Unique", "+10 · Único", "+10 · Único", "+10 · 唯一"), cards(("vitata", 2, "Vitata")), "—",
     T("Keeps the Emperium freeze-marked, so your Wind hits do ×1.75 plus weak bonus.", "Mantém o Emperium com a marca de gelo, então seus golpes de Vento fazem ×1,75 mais o weak bonus.",
       "Mantiene al Emperium con la marca de hielo: tus golpes de Viento hacen ×1,75 más el weak bonus.", "讓 Emperium 一直帶著冰凍標記，風屬性攻擊 ×1.75 再加弱點加成。")),
    ("Accessory", "diabolus_ring", "Diabolus Ring", P10, cards(("vitata", 2, "Vitata")), "—",
     T("Doubles what each poison stack adds to the damage the target takes.", "Dobra o que cada carga de veneno soma ao dano que o alvo recebe.",
       "Duplica lo que cada carga de veneno suma al daño que recibe el objetivo.", "每層毒增加的受傷加成翻倍。")),
    ("Wings", "sword_wings", "Sword Wings", T("+10", "+10", "+10", "+10"), cards(("beelzebub", 2, "Beelzebub")), "—",
     T("MVP cards count ×1.3 here.", "Cartas de MVP valem ×1,3 aqui.", "Las cartas de MVP cuentan ×1,3 aquí.", "MVP 卡片在這裡 ×1.3。")),
    ("Soul", "diabolus_manteau", "Soul of Diabolus Manteau", T("Legendary soul", "Alma lendária", "Alma legendaria", "傳說靈魂"), "—", "—",
     T("+1 poison stack per hit, +50% poison stack cap and +30% poison damage: the poisoned Emperium takes more damage from everything.",
       "+1 carga de veneno por golpe, +50% no limite de cargas e +30% de dano de veneno: o Emperium envenenado recebe mais dano de tudo.",
       "+1 carga de veneno por golpe, +50% al límite de cargas y +30% de daño de veneno: el Emperium envenenado recibe más daño de todo.",
       "每下 +1 層毒、毒層上限 +50%、毒傷 +30%：中毒的 Emperium 承受更多傷害。")),
]

TOC = [("how", T("How it works", "Como funciona", "Cómo funciona", "運作方式")), ("gear", T("Gear", "Equipamento", "Equipo", "裝備")),
       ("skills", T("Skills and stats", "Skills e atributos", "Habilidades y atributos", "技能與能力值")),
       ("run", T("Hell 15 Oath 20 run", "Run Hell 15 Oath 20", "Partida Hell 15 Oath 20", "Hell 15 Oath 20 遊戲")),
       ("festival", T("Before the festival", "Antes do festival", "Antes del festival", "祭典之前")),
       ("code", T("Checked in the code", "Conferido no código", "Comprobado en el código", "程式碼驗證")),
       ("test", T("Test log", "Registro de testes", "Registro de pruebas", "測試紀錄"))]

# level, Raging Thrust, Signum, Blessing, Increase AGI, STR, DEX, LUK, AGI  (combo_opt.realloc, VIT 15, 3 points per level)
# level, Raging Thrust, Aura Blade, Signum, Blessing, Increase AGI, STR, DEX, LUK, AGI
LEVELS = [(400, 55, 80, 125, 125, 55, 270, 280, 85, 65), (425, 60, 90, 135, 130, 55, 285, 295, 95, 70), (450, 70, 95, 140, 135, 60, 300, 315, 100, 75),
          (475, 75, 105, 145, 145, 65, 310, 330, 110, 80), (500, 80, 110, 145, 150, 70, 330, 355, 115, 85)]


def body(L):
    tr = lambda en, pt, es, zh: {"en": en, "pt": pt, "es": es, "zh": zh}[L]
    gear = "".join(
        f'<div class="g"><div class="gh">{ico("item_" + k)}<div><div class="slot">{SLOT[s][L]}</div><div class="gn">{n}</div><div class="gs">{r[L]}</div></div></div>'
        f'<div class="gc">{c}</div><div class="gt"><span>Trait</span> {tt} &nbsp; <span class="purple">Star Potential</span> {S7[L] if s != "Soul" else "—"}</div><div class="why">{w[L]}</div></div>'
        for s, k, n, r, c, tt, w in GEAR)
    toc = f'<nav class="toc" aria-label="Contents"><b>{tr("Contents", "Conteúdo", "Contenido", "目錄")}</b>' + "".join(
        f'<a href="#{L}-{i}">{x[L]}</a>' for i, x in TOC) + "</nav>"
    H = {i: x[L] for i, x in TOC}
    banish = "".join(f'<span class="pill x">{n}</span>' for n in ["Asura Strike", "Chain Crush Combo", "Occult Impaction", "Holy Light", "Ruwach", "INT"])
    lv_rows = "".join(f"<tr><td class='n'><b>{a}</b></td>" + "".join(f"<td class='n'>{x}</td>" for x in r) + "</tr>" for a, *r in LEVELS)
    fixed = [("combo_finish", "Raging Thrust", tr("Main damage, no limit", "Dano principal, sem limite", "Daño principal, sin límite", "主要傷害，無上限")),
             ("aura_blade", "Aura Blade (Plagiarism)", tr("No limit: multiplies your basic attack, combo hits included", "Sem limite: multiplica o ataque básico, golpes do combo inclusos", "Sin límite: multiplica tu ataque básico, golpes del combo incluidos", "無上限：倍增普攻，含連段")),
             ("signum_crucis", "Signum Crucis EX", tr("~145, then stop", "~145 e para", "~145 y para", "~145 後停止")),
             ("blessing", "Blessing", tr("~150, then stop", "~150 e para", "~150 y para", "~150 後停止")),
             ("increase_agi", "Increase AGI", tr("No limit (attack speed)", "Sem limite (velocidade de ataque)", "Sin límite (velocidad de ataque)", "無上限（攻速）")),
             ("chain_combo", "Raging Quadruple Blow", "10"), ("critical_explosion", "Critical Explosion", "10"),
             ("triple_attack", "Raging Trifecta Blow", "5"), ("iron_hand", "Iron Fists", "5"), ("call_spirits", "Call Spirits", "5"),
             ("divine_judgment", "Judgment of Asgard", tr("5 (evolves Signum)", "5 (evolui o Signum)", "5 (evoluciona Signum)", "5（進化 Signum）")),
             ("steel_body", "Steel Body", tr("5 (survival)", "5 (sobrevivência)", "5 (supervivencia)", "5（生存）")),
             ("heal", "Heal", tr("5 (survival: the heal grows with DEX)", "5 (sobrevivência: a cura cresce com DEX)", "5 (supervivencia: la curación crece con DEX)", "5（生存：治療量隨 DEX 增加）"))]
    sk_rows = "".join(f"<tr><td>{ico('skill_' + k)} <b>{n}</b></td><td>{t}</td></tr>" for k, n, t in fixed)
    return f"""{toc}
<header class="hero">{ico('skill_combo_finish', 'heroic')}<div><h1>{tr("Champion Combo Build", "Champion: Build de Combo", "Champion: Build de Combo", "Champion 連段流派")}</h1>
<p>{tr("Single-target damage for the Emperium Festival: the Monk combo with Berserk Knuckle, bleed, poison and burn. Built from the 0.2.7 game code for a 40-minute Hell 15 Oath 20 run. Still being tested: this page changes as the in-game results come in.",
       "Dano em alvo único para o Emperium Festival: o combo do Monk com Berserk Knuckle, sangramento, veneno e queimadura. Feita a partir do código do jogo 0.2.7, para uma run de 40 minutos no Hell 15 Oath 20. Ainda em teste: esta página muda conforme os resultados do jogo chegam.",
       "Daño a un solo objetivo para el Emperium Festival: el combo del Monk con Berserk Knuckle, sangrado, veneno y quemadura. Hecha a partir del código del juego 0.2.7, para una partida de 40 minutos en Hell 15 Oath 20. Aún en pruebas: esta página cambia según lleguen los resultados del juego.",
       "Emperium Festival 單體傷害：Monk 連段配 Berserk Knuckle、流血、中毒與燃燒。依 0.2.7 遊戲程式碼製作，適用 40 分鐘 Hell 15 Oath 20 遊戲。仍在測試中：會依實測結果更新。")}</p></div></header>

<section id="{L}-how"><h2>{H['how']}</h2>
<div class="flow">
  <div><b>1</b><span class="t">{tr("Swing very fast", "Ataque muito rápido", "Ataca muy rápido", "極快揮擊")}</span>{tr("Increase AGI and Beelzebub push you to ~276 hits per swing.", "Increase AGI e Beelzebub levam você a ~276 golpes por ataque.", "Increase AGI y Beelzebub te llevan a ~276 golpes por ataque.", "Increase AGI 與 Beelzebub 讓每次揮擊約 276 下。")}</div>
  <div><b>2</b><span class="t">{tr("Combo every 1.17 s", "Combo a cada 1,17 s", "Combo cada 1,17 s", "每 1.17 秒一套連段")}</span>{tr("Trifecta, Quadruple Blow, Raging Thrust. Every combo hit is multiplied by hits per swing<sup>0.7</sup> (×51).", "Trifecta, Quadruple Blow, Raging Thrust. Cada golpe do combo é multiplicado por golpes por ataque<sup>0,7</sup> (×51).", "Trifecta, Quadruple Blow, Raging Thrust. Cada golpe del combo se multiplica por golpes por ataque<sup>0,7</sup> (×51).", "三連擊、四連擊、猛龍誇強。每下連段乘以每次揮擊命中數<sup>0.7</sup>（×51）。")}</div>
  <div><b>3</b><span class="t">{tr("It all counts as basic attack", "Tudo conta como ataque básico", "Todo cuenta como ataque básico", "全部算普攻")}</span>{tr("So the combo crits, bleeds, poisons, burns and keeps the freeze mark.", "Então o combo dá crítico, sangra, envenena, queima e mantém a marca de gelo.", "Así el combo hace crítico, sangra, envenena, quema y mantiene la marca de hielo.", "所以連段能爆擊、流血、中毒、燃燒並維持冰凍標記。")}</div>
</div>
<div class="box y"><h3>{tr("The 3 golden rules", "As 3 regras de ouro", "Las 3 reglas de oro", "三大黃金法則")}</h3><ol style="margin:4px 0 0; padding-left:20px">
  <li>{tr("<b>Raging Thrust and Aura Blade are your best skills.</b> Both over-level with no limit and multiply every combo hit.", "<b>Raging Thrust e Aura Blade são suas melhores skills.</b> As duas sobem sem limite e multiplicam cada golpe do combo.", "<b>Raging Thrust y Aura Blade son tus mejores habilidades.</b> Las dos suben sin límite y multiplican cada golpe del combo.", "<b>猛龍誇強與 Aura Blade 是你最好的技能。</b>兩者都可無限超等級，倍增每下連段。")}</li>
  <li>{tr("<b>No attack skills.</b> Banish Asura Strike and Chain Crush Combo. Chain Crush spends your 30 combo charges (×2.2).", "<b>Nenhuma skill de ataque.</b> Bana Asura Strike e Chain Crush Combo. O Chain Crush gasta suas 30 cargas de combo (×2,2).", "<b>Ninguna habilidad de ataque.</b> Destierra Asura Strike y Chain Crush Combo. Chain Crush gasta tus 30 cargas de combo (×2,2).", "<b>不用攻擊技能。</b>放逐阿修羅霸凰拳與連環全身掌。連環全身掌會消耗 30 層連段充能（×2.2）。")}</li>
  <li>{tr("<b>VIT 15 is enough.</b> It already reaches 50 effective VIT, the cap for both VIT defenses. Every other point goes to damage.", "<b>VIT 15 basta.</b> Já chega a 50 de VIT efetiva, o máximo das duas defesas de VIT. Todo o resto vai para dano.", "<b>VIT 15 basta.</b> Ya llega a 50 de VIT efectiva, el máximo de las dos defensas de VIT. Todo lo demás va a daño.", "<b>VIT 15 就夠。</b>已達 50 有效 VIT，兩種 VIT 防禦都封頂。其他點數全部給傷害。")}</li></ol></div>
</section>

<section id="{L}-gear"><h2>{H['gear']}</h2>
<p class="muted">{tr("Everything +10 and grade S where it can be. Weapon element Wind (Nakurusa). Star Potential: +7% all stats on every line.", "Tudo +10 e grade S onde der. Elemento da arma: Vento (Nakurusa). Star Potential: +7% todos atributos em todas as linhas.", "Todo +10 y grado S donde se pueda. Elemento del arma: Viento (Nakurusa). Star Potential: +7% todos los atributos en cada línea.", "能升的都 +10、S 級。武器屬性：風（Nakurusa）。星之潛能：每條都 +7% 全能力。")}</p>
<div class="grid">{gear}</div>
<div class="box">{ico('card_argiope', 'cardic')} <b>{tr("Album", "Álbum", "Álbum", "卡冊")}:</b> Argiope · Agav · Vanberk · Soldier Skeleton</div>
</section>

<section id="{L}-skills"><h2>{H['skills']}</h2>
<div class="tw"><table><thead><tr><th>Skill</th><th>{tr("Target", "Meta", "Objetivo", "目標")}</th></tr></thead><tbody>{sk_rows}</tbody></table></div>
<h3>{tr("Where the points end up, by level", "Onde os pontos terminam, por nível", "Dónde terminan los puntos, por nivel", "各等級的點數分配")}</h3>
<div class="tw"><table><thead><tr><th>{tr("Level", "Nível", "Nivel", "等級")}</th><th>Raging Thrust</th><th>Aura Blade</th><th>Signum</th><th>Blessing</th><th>Increase AGI</th><th>STR</th><th>DEX</th><th>LUK</th><th>AGI</th></tr></thead><tbody>{lv_rows}</tbody></table></div>
<p class="muted">{tr("VIT 15 at every level. Signum and Blessing stop paying off around 145–150, so the extra levels go to Raging Thrust, Aura Blade, Increase AGI and stats.", "VIT 15 em todos os níveis. Signum e Blessing param de compensar perto de 145–150, então os níveis extras vão para Raging Thrust, Aura Blade, Increase AGI e atributos.", "VIT 15 en todos los niveles. Signum y Blessing dejan de rendir cerca de 145–150, así que los niveles extra van a Raging Thrust, Aura Blade, Increase AGI y atributos.", "每個等級 VIT 都是 15。Signum 與 Blessing 約 145–150 後效益變低，多的等級給猛龍誇強、Aura Blade、Increase AGI 與能力值。")}</p>
<h3>{tr("Banish these (Holy Water)", "Bana estas (Holy Water)", "Destierra estas (Holy Water)", "放逐這些（聖水）")}</h3><div class="pills">{banish}</div>
<div class="box y">{tr("<b>Upgrade priority:</b> Raging Thrust → Aura Blade → Increase AGI → Signum (limit 145) → Blessing (150) → STR → DEX → LUK (100) → AGI (75) → Raging Quadruple Blow (10) → Critical Explosion (10) → VIT (15) → Trifecta, Iron Fists, Call Spirits, Judgment of Asgard, Steel Body, Heal (5 each). Pick <b>Aura Blade as your shared Plagiarism skill</b>.",
"<b>Prioridade de upgrades:</b> Raging Thrust → Aura Blade → Increase AGI → Signum (limite 145) → Blessing (150) → STR → DEX → LUK (100) → AGI (75) → Raging Quadruple Blow (10) → Critical Explosion (10) → VIT (15) → Trifecta, Iron Fists, Call Spirits, Judgment of Asgard, Steel Body, Heal (5 cada). Escolha <b>Aura Blade como sua skill de Plagiarism compartilhada</b>.",
"<b>Prioridad de mejoras:</b> Raging Thrust → Aura Blade → Increase AGI → Signum (límite 145) → Blessing (150) → STR → DEX → LUK (100) → AGI (75) → Raging Quadruple Blow (10) → Critical Explosion (10) → VIT (15) → Trifecta, Iron Fists, Call Spirits, Judgment of Asgard, Steel Body, Heal (5 cada uno). Elige <b>Aura Blade como tu habilidad de Plagiarism compartida</b>.",
"<b>強化優先：</b>猛龍誇強 → Aura Blade → Increase AGI → Signum（上限 145）→ Blessing（150）→ STR → DEX → LUK（100）→ AGI（75）→ 四連擊（10）→ Critical Explosion（10）→ VIT（15）→ 三連擊、鐵拳、氣彈、阿斯嘉審判、金剛不壞、治癒術（各 5）。把 <b>Aura Blade 設為共享剽竊技能</b>。")}</div>
<div class="box g"><h3>{tr("Hypnotist: what to forget", "Hypnotist: o que apagar", "Hypnotist: qué olvidar", "催眠師：該忘掉什麼")}</h3>
<p>{tr("He forgets a skill and moves <b>all</b> its levels to another one; Raging Thrust and Aura Blade take every level. In the code, once a skill is EX it no longer needs the passive that evolved it. So forget, in this order:",
"Ele apaga uma skill e passa <b>todos</b> os níveis dela para outra; Raging Thrust e Aura Blade recebem tudo. Pelo código, depois que a skill vira EX ela não precisa mais da passiva que a evoluiu. Então apague, nesta ordem:",
"Olvida una habilidad y pasa <b>todos</b> sus niveles a otra; Raging Thrust y Aura Blade reciben todos. En el código, cuando una habilidad ya es EX no necesita la pasiva que la evolucionó. Así que olvida, en este orden:",
"他會忘掉一個技能，並把它<b>全部</b>等級轉給另一個；猛龍誇強與 Aura Blade 能全部接收。程式碼中技能進化成 EX 後就不再需要進化它的被動。依序忘掉：")}</p>
<ol style="margin:4px 0 0; padding-left:20px">
  <li>{ico('skill_divine_judgment')} <b>Judgment of Asgard</b> — {tr("only after Signum Crucis is EX.", "só depois que o Signum virar EX.", "solo después de que Signum Crucis sea EX.", "要等 Signum Crucis 進化成 EX 之後。")}</li>
  <li>{ico('skill_call_spirits')} <b>Call Spirits</b> — {tr("it only evolves Asura Strike, which is banished. The spheres barely help the combo.", "só serve para evoluir a Asura, que está banida. As esferas quase não ajudam o combo.", "solo evoluciona Asura Strike, que está desterrada. Las esferas casi no ayudan al combo.", "只用來進化已放逐的阿修羅霸凰拳，氣彈對連段幾乎沒幫助。")}</li>
  <li>{ico('skill_iron_hand')} <b>Iron Fists</b> — {tr("it only evolves Occult Impaction, also banished.", "só serve para evoluir o Occult Impaction, também banido.", "solo evoluciona Occult Impaction, también desterrada.", "只用來進化同樣已放逐的 Occult Impaction。")}</li>
</ol>
<p class="muted">{tr("Send the levels to Aura Blade or Raging Thrust. Never forget Raging Trifecta, Raging Quadruple Blow, Critical Explosion, Blessing, Increase AGI, Signum, Heal or Steel Body.",
"Mande os níveis para Aura Blade ou Raging Thrust. Nunca apague Raging Trifecta, Raging Quadruple Blow, Critical Explosion, Blessing, Increase AGI, Signum, Heal ou Steel Body.",
"Envía los niveles a Aura Blade o Raging Thrust. Nunca olvides Raging Trifecta, Raging Quadruple Blow, Critical Explosion, Blessing, Increase AGI, Signum, Heal ni Steel Body.",
"等級轉給 Aura Blade 或猛龍誇強。絕對不要忘掉三連擊、四連擊、Critical Explosion、Blessing、Increase AGI、Signum、治癒術或金剛不壞。")}</p></div>
</section>

<section id="{L}-run"><h2>{H['run']}</h2>
<p class="muted">{tr("At Hell 15 every monster hits harder than the cap, so each plain hit is the cap: 230% of your max HP at Oath 20. Then the cuts below apply, in this order (player.gd take_damage).", "No Hell 15 todo monstro bate mais que o limite, então cada golpe normal é o limite: 230% do seu HP máximo no Oath 20. Depois entram os cortes abaixo, nessa ordem (player.gd take_damage).", "En Hell 15 todo monstruo pega más que el límite, así que cada golpe normal es el límite: 230% de tu HP máximo en Oath 20. Luego se aplican los recortes de abajo, en este orden (player.gd take_damage).", "Hell 15 怪物傷害都超過上限，所以每次普通攻擊就是上限：Oath 20 時為最大 HP 的 230%。之後依序套用以下減傷（player.gd take_damage）。")}</p>
<div class="tw"><table><tbody>
<tr><td><b>VIT 50</b></td><td>{tr("Hit cap −50% and damage −25%", "Limite do golpe −50% e dano −25%", "Límite del golpe −50% y daño −25%", "上限 −50%、傷害 −25%")}</td></tr>
<tr><td>{ico('skill_steel_body')} <b>Steel Body 5</b></td><td>{tr("−75% (the cap), up all the time with your haste", "−75% (o máximo), ativo o tempo todo com o seu haste", "−75% (el máximo), activo todo el tiempo con tu haste", "−75%（上限），靠你的冷卻縮減全程開啟")}</td></tr>
<tr><td><b>{tr("Armor 82", "Armadura 82", "Armadura 82", "防禦 82")}</b></td><td>−73%</td></tr>
<tr><td><b>{tr("Cape grade S", "Capa grade S", "Capa grado S", "披肩 S 級")}</b></td><td>−15%</td></tr>
<tr><td><b>Hel's Pact</b></td><td>{tr("+20% damage taken per boon", "+20% de dano recebido por boon", "+20% de daño recibido por boon", "每個恩賜 +20% 受到傷害")}</td></tr>
</tbody></table></div>
<div class="two">
  <div class="box g"><h3>{tr("One plain hit takes", "Um golpe normal tira", "Un golpe normal quita", "一次普通攻擊扣")}</h3>
  {tr("0 boons: <b>5%</b> of max HP · 5 boons: <b>10%</b> · 11 boons: <b>16%</b>", "0 boons: <b>5%</b> do HP máximo · 5 boons: <b>10%</b> · 11 boons: <b>16%</b>", "0 boons: <b>5%</b> del HP máximo · 5 boons: <b>10%</b> · 11 boons: <b>16%</b>", "0 恩賜：最大 HP 的 <b>5%</b> · 5 恩賜：<b>10%</b> · 11 恩賜：<b>16%</b>")}<br>
  <span class="muted">{tr("Max HP does not change this: plain hits are a share of max HP.", "HP máximo não muda isso: golpes normais são uma fração do HP máximo.", "El HP máximo no cambia esto: los golpes normales son una fracción del HP máximo.", "最大 HP 不影響：普通攻擊按最大 HP 比例計算。")}</span></div>
  <div class="box r"><h3>{tr("Not capped", "Sem limite", "Sin límite", "沒有上限")}</h3>{tr("Hazards and MVP mechanics ignore the hit cap. Those are what end runs: dodge them.", "Perigos do mapa e mecânicas de MVP ignoram o limite do golpe. São eles que acabam com a run: desvie.", "Los peligros del mapa y las mecánicas de MVP ignoran el límite del golpe. Son lo que termina las partidas: esquívalos.", "地圖危險與 MVP 機制無視上限，這才是會結束遊戲的東西：要閃開。")}</div>
</div>
<h3>{tr("Which god altars to pray at", "Em quais altares rezar", "En qué altares rezar", "該在哪些神壇祈禱")}</h3>
<div class="tw"><table><tbody>
  <tr><td><span class="dot ok"></span><b>Valkyrie</b></td><td>{tr("+20% damage, +10% max HP. Its bad side is a stronger MVP.", "+20% de dano, +10% de HP máximo. O lado ruim é um MVP mais forte.", "+20% de daño, +10% de HP máximo. Su lado malo es un MVP más fuerte.", "+20% 傷害、+10% 最大 HP。缺點是 MVP 更強。")}</td></tr>
  <tr><td><span class="dot ok"></span><b>Hel</b></td><td>{tr("+10% damage that multiplies. The −15% max HP doesn't matter here: plain hits are a share of max HP anyway.", "+10% de dano que multiplica. O −15% de HP máximo não importa aqui: golpes normais são fração do HP máximo de qualquer jeito.", "+10% de daño que multiplica. El −15% de HP máximo no importa aquí: los golpes normales son una fracción del HP máximo igual.", "+10% 乘算傷害。−15% 最大 HP 在這裡沒差：普通攻擊本來就按比例。")}</td></tr>
  <tr><td><span class="dot ok"></span><b>Freyja</b></td><td>{tr("+8% crit, +15% crit damage. Monsters +20% damage, but they already hit past the cap.", "+8% de crítico, +15% de dano crítico. Monstros +20% de dano, mas eles já batem acima do limite.", "+8% de crítico, +15% de daño crítico. Monstruos +20% de daño, pero ya pegan por encima del límite.", "+8% 爆擊、+15% 爆擊傷害。怪物 +20% 傷害，但本來就超過上限。")}</td></tr>
  <tr><td><span class="dot ok"></span><b>Yggdrasil</b></td><td>{tr("+1 extra life and +2 HP/s. No downside.", "+1 vida extra e +2 HP/s. Sem lado ruim.", "+1 vida extra y +2 HP/s. Sin lado malo.", "+1 條命、每秒 +2 HP。沒有缺點。")}</td></tr>
  <tr><td><span class="dot mid"></span><b>Niflheim</b></td><td>{tr("+35% EXP means more levels, but monsters get +25% HP.", "+35% de EXP é mais nível, mas os monstros ganham +25% de vida.", "+35% de EXP es más nivel, pero los monstruos tienen +25% de vida.", "+35% 經驗＝更多等級，但怪物 +25% HP。")}</td></tr>
  <tr><td><span class="dot bad"></span><b>Thor, Odin, Loki</b></td><td>{tr("Skill damage, procs and cards: nothing for this build.", "Dano de skill, procs e cartas: nada para esta build.", "Daño de habilidad, procs y cartas: nada para esta build.", "技能傷害、觸發與卡片：對這個流派沒用。")}</td></tr>
</tbody></table></div>
</section>

<section id="{L}-festival"><h2>{H['festival']}</h2>
<div class="box r">{tr("<b>Important:</b> the saved build keeps your level, skills, stats, gear, altars and Hel Marks. Pacts, pet and dishes are the ones you have <i>when you enter</i> the festival.", "<b>Importante:</b> a build salva guarda nível, skills, atributos, equipamento, altares e Hel Marks. Pactos, pet e pratos são os que você tem <i>quando entra</i> no festival.", "<b>Importante:</b> la build guardada conserva nivel, habilidades, atributos, equipo, altares y Hel Marks. Los pactos, la mascota y los platos son los que tienes <i>al entrar</i> al festival.", "<b>重要：</b>保存的配置會保留等級、技能、能力值、裝備、神壇與 Hel 印記。契約、寵物與料理則是<i>進入祭典時</i>身上的。")}</div>
<div class="two">
  <div class="box y"><h3>{tr("Festival pacts", "Pactos do festival", "Pactos del festival", "祭典契約")}</h3>{ico('pact_agony')} {pact('agony', L)} · {ico('pact_grace')} {pact('grace', L)} · {ico('pact_affinity')} {pact('affinity', L)}</div>
  <div class="box y"><h3>{tr("Festival dishes", "Pratos do festival", "Platos del festival", "祭典料理")}</h3>{ico('dish_steamed_tongue')} Steamed Tongue · {ico('dish_desert_scorpions')} Desert Scorpions · {ico('dish_mastela_wine')} Mastela Wine</div>
</div>
<ul class="check">
  <li>{tr("Pet", "Pet", "Mascota", "寵物")}: <b>Knight of Windstorm</b> {ico('card_knight_of_windstorm', 'cardic')}</li>
  <li>{tr("<b>Death Sentence on</b> in settings (+30% vs bosses; the Emperium is a boss)", "<b>Death Sentence ligado</b> nas configurações (+30% contra chefes; o Emperium é chefe)", "<b>Death Sentence activado</b> en ajustes (+30% contra jefes; el Emperium es un jefe)", "設定中<b>開啟 Death Sentence</b>（對頭目 +30%；Emperium 算頭目）")}</li>
  <li>{tr("Save the build on the end screen of the run (\"Save build\").", "Salve a build na tela final da run (\"Guardar build\").", "Guarda la build en la pantalla final de la partida (\"Guardar build\").", "在遊戲結束畫面保存配置（「Guardar build」）。")}</li>
</ul>
</section>

<section id="{L}-code"><h2>{H['code']}</h2>
<ul class="tips">
  <li>{tr("<b>Combo timing</b> (main.gd monk_combo): 0.09 s per hit, 0.25 s between parts, then the next swing: one combo every 1.17 s.", "<b>Tempo do combo</b> (main.gd monk_combo): 0,09 s por golpe, 0,25 s entre as partes e depois o próximo ataque: um combo a cada 1,17 s.", "<b>Tiempo del combo</b> (main.gd monk_combo): 0,09 s por golpe, 0,25 s entre partes y luego el siguiente ataque: un combo cada 1,17 s.", "<b>連段時間</b>（main.gd monk_combo）：每下 0.09 秒、段間 0.25 秒、接著下一次揮擊：每 1.17 秒一套。")}</li>
  <li>{tr("<b>Combo damage:</b> basic attack × part (Quadruple 3.2 + 0.7/level, Thrust 8 + 2/level, over-levelling) × (1 + 0.04 per charge, max 30) × hits per swing<sup>0.7</sup>. Raging Thrust also hits the target through its line at 60%.", "<b>Dano do combo:</b> ataque básico × parte (Quadruple 3,2 + 0,7/nível, Thrust 8 + 2/nível, com over-level) × (1 + 0,04 por carga, máx. 30) × golpes por ataque<sup>0,7</sup>. O Raging Thrust também acerta o alvo pela linha, com 60%.", "<b>Daño del combo:</b> ataque básico × parte (Quadruple 3,2 + 0,7/nivel, Thrust 8 + 2/nivel, con sobrenivel) × (1 + 0,04 por carga, máx. 30) × golpes por ataque<sup>0,7</sup>. Raging Thrust también golpea al objetivo con su línea, al 60%.", "<b>連段傷害：</b>普攻 × 段數倍率（四連擊 3.2 + 0.7/級、猛龍誇強 8 + 2/級，可超等級）×（1 + 每層充能 0.04，最多 30）× 每次揮擊命中數<sup>0.7</sup>。猛龍誇強的直線也會以 60% 再打一次目標。")}</li>
  <li>{tr("<b>Critical Explosion:</b> always up (15 s duration, 16 s cooldown cut by haste). On a crit, 35% of hits chain a ki hit at 50% to the same Emperium; it gets no Berserk fury.", "<b>Critical Explosion:</b> sempre ativo (15 s de duração, 16 s de recarga reduzida pelo haste). Em crítico, 35% dos golpes soltam um golpe de ki com 50% no mesmo Emperium; ele não ganha a fúria da Berserk.", "<b>Critical Explosion:</b> siempre activo (15 s de duración, 16 s de recarga reducida por el haste). En crítico, el 35% de los golpes encadena un golpe de ki al 50% al mismo Emperium; no recibe la furia de la Berserk.", "<b>Critical Explosion：</b>全程開啟（持續 15 秒，冷卻 16 秒再被縮減）。爆擊時 35% 機率對同一個 Emperium 追加 50% 氣功，沒有狂怒加成。")}</li>
  <li>{tr("<b>Steamed Tongue</b> is reset after every swing, so it boosts basic swings only, not combo hits. It is still the best dish.", "<b>Steamed Tongue</b> zera depois de cada ataque, então só aumenta o ataque básico, não os golpes do combo. Mesmo assim é o melhor prato.", "<b>Steamed Tongue</b> se reinicia tras cada ataque, así que solo mejora los ataques básicos, no los golpes del combo. Aun así es el mejor plato.", "<b>Steamed Tongue</b> 每次揮擊後重置，只加普攻、不加連段，但仍是最好的料理。")}</li>
  <li>{tr("<b>Grace</b> reaches Blessing, Increase AGI, Signum and Steel Body (Acolyte and Monk skills), not Critical Explosion's crit.", "<b>Grace</b> vale para Blessing, Increase AGI, Signum e Steel Body (skills de Acolyte e Monk), não para o crítico do Critical Explosion.", "<b>Grace</b> afecta a Blessing, Increase AGI, Signum y Steel Body (habilidades de Acolyte y Monk), no al crítico de Critical Explosion.", "<b>恩典契約</b>作用於 Blessing、Increase AGI、Signum 與 Steel Body（服事與武僧技能），不作用於 Critical Explosion 的爆擊。")}</li>
  <li>{tr("<b>Level-ups:</b> one pick per level; its rarity gives 1–3 levels and LUK shifts the odds. The tables assume 3 points per level, as seen in a real Nv 530 save.", "<b>Level-ups:</b> uma escolha por nível; a raridade dá 1–3 níveis e a LUK muda as chances. As tabelas supõem 3 pontos por nível, como numa build salva real de Nv 530.", "<b>Subidas de nivel:</b> una elección por nivel; su rareza da 1–3 niveles y la LUK cambia las probabilidades. Las tablas suponen 3 puntos por nivel, como en una build guardada real de Nv 530.", "<b>升級：</b>每級一次選擇，稀有度給 1–3 級，LUK 會改變機率。表格以每級 3 點計算，來自真實的 530 級存檔。")}</li>
</ul>
</section>

<section id="{L}-test"><h2>{H['test']}</h2>
<p>{tr("This build has not been tested in the game yet. After each run and festival, these are the numbers that let the model be corrected:", "Esta build ainda não foi testada no jogo. Depois de cada run e festival, estes são os números que permitem corrigir o modelo:", "Esta build aún no se probó en el juego. Después de cada partida y festival, estos son los números que permiten corregir el modelo:", "此流派尚未實測。每次遊戲與祭典後，以下數據可用來修正模型：")}</p>
<ul class="check">
  <li>{tr("Emperiums and Damage from the ranking", "Emperiums e Damage do ranking", "Emperiums y Damage del ranking", "排行榜上的 Emperium 數與 Damage")}</li>
  <li>{tr("Level, Hel Marks, Hel's Pact boons, altars taken", "Nível, Hel Marks, boons do Hel's Pact, altares pegos", "Nivel, Hel Marks, boons de Hel's Pact, altares tomados", "等級、Hel 印記、Hel's Pact 恩賜、拿到的神壇")}</li>
  <li>{tr("Final STR, DEX, LUK, AGI, VIT, crit, crit damage, attack speed", "STR, DEX, LUK, AGI, VIT finais, crítico, dano crítico, velocidade de ataque", "STR, DEX, LUK, AGI, VIT finales, crítico, daño crítico, velocidad de ataque", "最終 STR、DEX、LUK、AGI、VIT、爆擊、爆擊傷害、攻速")}</li>
  <li>{tr("What you could not get from the gear list, and what you used instead", "O que você não conseguiu da lista de equipamento e o que usou no lugar", "Lo que no conseguiste de la lista de equipo y qué usaste en su lugar", "裝備清單中缺少的，以及替代品")}</li>
</ul>
<p class="foot">{tr("Midgard Survivors 0.2.7. Every ×1.4 more damage is one more Emperium.", "Midgard Survivors 0.2.7. Cada ×1,4 de dano é mais um Emperium.", "Midgard Survivors 0.2.7. Cada ×1,4 de daño es un Emperium más.", "Midgard Survivors 0.2.7。傷害每 ×1.4 就多打破一個 Emperium。")}</p>
</section>"""
