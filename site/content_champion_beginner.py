"""Beginner Champion guide (EN / PT / ES / zh-TW): from a new account to Hell 15. No MVP cards, Star Potential up to purple (Epic).

Path: Acolyte -> Monk (combo, basic attack) -> Rebirth at Valkyrie -> Champion. From Danger 12 (Altair) the Soul of Quadrille
turns it into the Heal-proc build of the intermediate / advanced guides.
Game facts (0.2.8): rebirth = Acolyte class level 30 + 4 Ymir Fragments (1 per map MVP beaten, mvp_raid.gd::on_boss_killed),
gives +1 legendary and the soul slot (menus.gd rebirth tiles); a legendary sells for 1 Legendary Coin (equipment.gd::legend_coins),
Altair sells a legendary's soul for 10 (LEGEND_SOUL_PRICE); Altair unlocks with the Rachel Sanctuary quest.
Kit choices checked with the calculator (calc/builds/quadrille_intermediate as base, Nv 367): Epic all-stats lines are the
best Epic line by far; Odin Mask + Odin's Blessing are only ~1 Emperium over normal pieces; +7 vs +10 is ~0.3.
The shared beginner sections (NPCs, quests, maps) come from make_beginner_site.py, like the Kagerou beginner page."""
import collections, html, os

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_src = open(os.path.join(M, "make_beginner_site.py"), encoding="utf-8").read()
B = {"__file__": os.path.join(M, "make_beginner_site.py"), "__name__": "beginner_shared"}
exec(compile(_src[:_src.index("CSS_ICONS = ")], "make_beginner_site.py", "exec"), B)
eng, quest_rows, REGIONS, NM, LOC = B["eng"], B["quest_rows"], B["REGIONS"], B["NM"], B["LOC"]
PACT_NAME = {"frenzy": "Pact of Fury", "grace": "Pact of Grace", "overload": "Pact of Overload", "vengeance": "Pact of Vengeance"}


def ico(key, cls=""):
    return f'<i class="ico i-{key} {cls}"></i>'


def T(en, pt, es, zh):
    return {"en": en, "pt": pt, "es": es, "zh": zh}


CARD = {"mastering": "Mastering", "vitata": "Vitata", "clock": "Clock", "nine_tail": "Nine Tail", "thief_bug": "Thief Bug",
        "katrinn": "Kathryne Keyron", "angeling": "Angeling"}
ITEM = {"morning_star": "Morning Star", "guard": "Guard", "cap": "Cap", "saints_robe": "Saint's Robe", "manteau": "Manteau", "boots": "Boots",
        "belt": "Belt", "soul_quadrille": "Soul of Quadrille", "odin_mask": "Odin Mask", "odin_blessing": "Odin's Blessing"}
SLOTN = {"weapon": T("Weapon", "Arma", "Arma", "武器"), "shield": T("Shield", "Escudo", "Escudo", "盾牌"), "head": T("Head", "Cabeça", "Cabeza", "頭部"),
         "armor": T("Armor", "Armadura", "Armadura", "鎧甲"), "garment": T("Cape", "Capa", "Capa", "披肩"), "shoes": T("Shoes", "Sapatos", "Zapatos", "鞋子"),
         "acc": T("Accessory", "Acessório", "Accesorio", "飾品"), "soul": T("Soul", "Alma", "Alma", "靈魂")}
STATS3 = T("3× +4% all stats", "3× +4% todos atributos", "3× +4% todos los atributos", "3× +4% 全能力")

# (slot, item, cards, trait, Star Potential lines) -- read by guide_builds.champion_beginner for "Open in planner"
KITS = {
    "early": dict(
        gear=[("weapon", "morning_star", ["mastering"] * 4, None, []), ("shield", "guard", [], None, []),
              ("head", "cap", [], None, []), ("armor", "saints_robe", [], None, []),
              ("garment", "manteau", ["nine_tail"] * 4, None, []), ("shoes", "boots", ["thief_bug"] * 4, None, []),
              ("acc", "belt", ["vitata"] * 4, None, []), ("acc", "belt", ["vitata"] * 4, None, [])],
        album=["nine_tail_card", "vitata_card", "thief_bug_card"], pet="", pacts=["frenzy", "grace"], dishes=["rice_cake"], refine=4),
    "hell15": dict(
        gear=[("weapon", "morning_star", ["mastering"] * 4, "blessed", ["stats"] * 3), ("shield", "guard", ["clock"] * 4, "blessed", ["stats"] * 3),
              ("head", "odin_mask", ["katrinn"], None, ["stats"] * 3), ("armor", "odin_blessing", ["angeling"], None, ["stats"] * 3),
              ("garment", "manteau", ["nine_tail"] * 4, "blessed", ["stats"] * 3), ("shoes", "boots", ["thief_bug"] * 4, "blessed", ["stats"] * 3),
              ("acc", "belt", ["vitata"] * 4, "blessed", ["stats"] * 3), ("acc", "belt", ["vitata"] * 4, "blessed", ["stats"] * 3),
              ("soul", "soul_quadrille", [], None, [])],
        album=["angeling_card", "katrinn_card", "vitata_card", "nine_tail_card"], pet="cookie_xmas",
        pacts=["overload", "vengeance", "grace"], dishes=["immortal_stew", "mastela_wine", "lutie_pancake"], refine=7),
}

# Heal phase: the upgrade priority of the intermediate Hell 15 run (same picks, same limits)
PRIO_HEAL = [(None, "LUK", "15"), ("divine_judgment", "Judgment of Asgard", "5"), ("heal", "Heal", "150"), ("meltdown", "Meltdown", "145"),
             ("blessing", "Blessing", "135"), ("steel_body", "Steel Body", "125"), ("signum_crucis", "Signum Crucis", "150"),
             ("increase_agi", "Increase AGI", "11"), (None, "STR", "110"), (None, "AGI", "21"), (None, "DEX", "∞")]
BANISH_HEAL = ["VIT", "INT", "Holy Light", "Ruwach", "Asura Strike", "Critical Explosion", "Occult Impaction", "Chain Crush Combo",
               "Raging Trifecta Blow", "Raging Quadruple Blow", "Raging Thrust", "Summon Spirit Sphere", "Iron Fists"]
# combo phase (Monk, then Champion before the soul): the basic-attack combo
COMBO = [("combo_finish", "Raging Thrust"), ("triple_attack", "Raging Trifecta Blow"), ("chain_combo", "Raging Quadruple Blow"),
         ("call_spirits", "Summon Spirit Sphere"), ("iron_hand", "Iron Fists"), ("blessing", "Blessing"), ("increase_agi", "Increase AGI"),
         ("signum_crucis", "Signum Crucis"), ("steel_body", "Steel Body"), ("heal", "Heal")]
BANISH_COMBO = ["INT", "Ruwach", "Occult Impaction", "Asura Strike"]

TOC = [("s1", T("How a run works", "Como funciona uma run", "Cómo funciona una partida", "一場遊戲怎麼玩")),
       ("s2", T("Prontera: not every NPC is open yet", "Prontera: nem todo NPC vem liberado", "Prontera: no todos los NPC están abiertos", "普隆德拉：不是所有 NPC 一開始都能用")),
       ("s3", T("Do every quest", "Faça todas as quests", "Haz todas las misiones", "把每個任務都做完")),
       ("s4", T("Maps, Danger and Hell", "Mapas, Perigo e Hell", "Mapas, Peligro y Hell", "地圖、危險度與 Hell")),
       ("s5", T("The road to Champion", "O caminho até o Champion", "El camino hasta Champion", "轉職 Champion 之路")),
       ("s6", T("Two phases: combo first, Heal later", "Duas fases: combo primeiro, Heal depois", "Dos fases: combo primero, Heal después", "兩個階段：先連段，後治療")),
       ("s7", T("Level-ups: skills and stats", "Level-ups: skills e atributos", "Subidas de nivel: habilidades y atributos", "升級：技能與能力值")),
       ("s8", T("Gear, step by step", "Equipamento, passo a passo", "Equipo, paso a paso", "裝備，一步一步來")),
       ("s9", T("Pacts, pet, dishes and Plagiarism", "Pactos, pet, pratos e Plagiarism", "Pactos, mascota, platos y Plagiarism", "契約、寵物、料理與剽竊")),
       ("s10", T("Climbing to Hell 15", "Subindo até o Hell 15", "Subiendo hasta Hell 15", "爬到 Hell 15")),
       ("s11", T("Later upgrades and checklist", "Upgrades para depois e checklist", "Mejoras para después y lista final", "之後的升級與檢查清單"))]

RUN = [T("You only <b>move</b>. Your character attacks by itself.", "Você só <b>anda</b>. O personagem ataca sozinho.",
         "Solo te <b>mueves</b>. Tu personaje ataca solo.", "你只需要<b>移動</b>，角色會自動攻擊。"),
       T("Monsters give <b>EXP</b>. Every level-up you <b>pick one upgrade</b>: a new skill, a skill level or a stat.",
         "Os monstros dão <b>EXP</b>. A cada level-up você <b>escolhe uma melhoria</b>: skill nova, nível de skill ou atributo.",
         "Los monstruos dan <b>EXP</b>. En cada subida de nivel <b>eliges una mejora</b>: habilidad nueva, nivel de habilidad o atributo.",
         "怪物給<b>經驗值</b>。每次升級<b>選一個強化</b>：新技能、技能等級或能力值。"),
       T("A run lasts up to <b>40:00</b>. The map's <b>MVP</b> (a big boss) shows up during the run. <b>Beating the MVP clears the map.</b>",
         "Uma run dura até <b>40:00</b>. O <b>MVP</b> do mapa (um chefão) aparece durante a run. <b>Vencer o MVP limpa o mapa.</b>",
         "Una partida dura hasta <b>40:00</b>. El <b>MVP</b> del mapa (un jefe grande) aparece durante la partida. <b>Vencer al MVP completa el mapa.</b>",
         "一場最多 <b>40:00</b>。地圖的 <b>MVP</b>（大魔王）會在遊戲中出現。<b>打倒 MVP 就算通關該地圖。</b>"),
       T("Chests drop gear. Their rank goes up every <b>3 minutes</b> of the run, so later chests are better.",
         "Baús soltam equipamento. A raridade sobe a cada <b>3 minutos</b> de run, então os baús do fim são melhores.",
         "Los cofres sueltan equipo. Su rango sube cada <b>3 minutos</b> de partida, así que los cofres del final son mejores.",
         "寶箱會掉裝備。每過 <b>3 分鐘</b>寶箱等級提升，越後面的寶箱越好。"),
       T("When you beat the MVP you may take <b>3 items to the Kafra Storage</b>. That is how you keep gear forever.",
         "Ao vencer o MVP você pode levar <b>3 itens para o Kafra Storage</b>. É assim que você guarda equipamento para sempre.",
         "Al vencer al MVP puedes llevar <b>3 objetos al Kafra Storage</b>. Así guardas equipo para siempre.",
         "打倒 MVP 後可以帶 <b>3 件物品到卡普拉倉庫</b>，這樣裝備才會永久保留。"),
       T("You start as <b>Acolyte</b>. At <b>level 20</b> of a run you change job. Champion is not open yet: you get there with a <b>Rebirth</b> (section 5).",
         "Você começa de <b>Acolyte</b>. No <b>nível 20</b> da run troca de classe. O Champion ainda não está aberto: você chega nele com um <b>Rebirth</b> (seção 5).",
         "Empiezas como <b>Acolyte</b>. En el <b>nivel 20</b> de la partida cambias de oficio. Champion aún no está abierto: llegas con un <b>Rebirth</b> (sección 5).",
         "你從 <b>Acolyte</b> 開始，遊戲中<b>等級 20</b> 轉職。Champion 一開始還沒開放，要透過<b>轉生</b>才能拿到（見第 5 節）。")]

NPCS = [("kafra", "npc_kafra", "Kafra Employee", "Mejoras y almacén", None,
         T("Upgrades and your storage (the gear you keep).", "Melhorias e o seu storage (o equipamento que você guarda).",
           "Mejoras y tu almacén (el equipo que guardas).", "強化與倉庫（你保留的裝備）。")),
        ("pacts", "npc_weapon_master", "Gray", "Maestro de armas", None,
         T("Pacts. Each pact opens when you beat a Danger level.", "Pactos. Cada pacto abre quando você vence um nível de Perigo.",
           "Pactos. Cada pacto se abre al vencer un nivel de Peligro.", "契約。每個契約在打贏特定危險度後解鎖。")),
        ("sage", "npc_sage", "Chingue", "Sabio de Juno", None,
         T("Sage of Juno: game knowledge and extras.", "Sábio de Juno: conhecimento do jogo e extras.", "Sabio de Juno: conocimiento del juego y extras.",
           "朱諾賢者：遊戲知識與額外功能。")),
        ("rebirth", "npc_valkyrie", "Valkyrie", "Renacimiento", None,
         T("<b>Rebirth: this is how you become Champion.</b> See section 5.", "<b>Rebirth: é assim que você vira Champion.</b> Veja a seção 5.",
           "<b>Rebirth: así te conviertes en Champion.</b> Mira la sección 5.", "<b>轉生：這就是成為 Champion 的方法。</b>見第 5 節。")),
        ("teleport", "npc_teleporter", "nearQ", "Teletransportador", None,
         T("Teleporter: picks the map for your next run.", "Teleporte: escolhe o mapa da próxima run.", "Teletransportador: eliges el mapa de la próxima partida.",
           "傳送員：選擇下一場的地圖。")),
        ("chef", "npc_chef", "Klaws", "Chef", "prontera",
         T("Dishes: buffs that come with you on every run. 1 dish at first, up to 3 (1M and 3M zeny).",
           "Pratos: buffs que vão com você em toda run. 1 prato no começo, até 3 (1M e 3M de zeny).",
           "Platos: mejoras que van contigo en cada partida. 1 plato al principio, hasta 3 (1M y 3M de zeny).",
           "料理：每場都會帶著的增益。一開始 1 道，最多 3 道（1M 與 3M 金錢）。")),
        ("refiner", "npc_refiner", "Nakurusa", "Refinador", "payon",
         T("Refine (+1 to +10) and grade. The Heal build doesn't care about the weapon element.",
           "Refino (+1 a +10) e grade. A build de Heal não depende do elemento da arma.",
           "Refinado (+1 a +10) y grado. La build de Heal no depende del elemento del arma.",
           "精煉（+1 到 +10）與等級。治療流派不需要改武器屬性。")),
        ("socket", "npc_socket", "Abstract", "Engarzador", "orc_dun",
         T("Opens card slots on your kept gear (a 4th slot on normal pieces).", "Abre slots de carta no equipamento guardado (um 4º slot nas peças normais).",
           "Abre ranuras de carta en tu equipo guardado (una 4ª ranura en piezas normales).", "在保留的裝備上開卡槽（一般裝備可開第 4 槽）。")),
        ("star_smith", "npc_star_smith", "Altair", "Emperador Estelar", "ra_san",
         T("Star Potential, and <b>the Soul of Quadrille for 10 Legendary Coins</b>: the key piece of this build.",
           "Star Potential e <b>a Soul of Quadrille por 10 Moedas lendárias</b>: a peça-chave desta build.",
           "Star Potential y <b>la Soul of Quadrille por 10 Monedas legendarias</b>: la pieza clave de esta build.",
           "星之潛能，以及<b>用 10 枚傳說硬幣兌換 Quadrille 之魂</b>：這個流派的關鍵。"))]

CARD_WHERE = [("mastering", "prontera", T("elite, around 1:40 and 4:50", "elite, por volta de 1:40 e 4:50", "élite, hacia 1:40 y 4:50", "精英怪，約 1:40 與 4:50"), 1),
              ("thief_bug", "culvert", T("also the quest reward", "também é a recompensa da quest", "también es la recompensa de la misión", "也是任務獎勵"), 1),
              ("nine_tail", "pay_cave", T("elite", "elite", "élite", "精英怪"), 2),
              ("vitata", "anthell", T("", "", "", ""), 4),
              ("clock", "clock_tower", T("also the quest reward", "também é a recompensa da quest", "también es la recompensa de la misión", "也是任務獎勵"), 6),
              ("angeling", "nameless", T("quest reward", "recompensa da quest", "recompensa de la misión", "任務獎勵"), 8),
              ("katrinn", "biolab", T("elite", "elite", "élite", "精英怪"), 9)]


def kit_html(kit, L, tr):
    out = ""
    for slot, it, cards, trait, pot in kit["gear"]:
        cc = collections.Counter(cards)
        chips = "".join(f'<span class="cd">{ico("card_" + c, "cardic")}<b>{n}×</b> {CARD[c]}</span>' for c, n in cc.items()) \
            or f'<span class="muted">{tr("no cards needed", "sem cartas", "sin cartas", "不需要卡片") if slot == "soul" else tr("no cards yet", "sem cartas ainda", "sin cartas aún", "暫時沒有卡片")}</span>'
        pots = STATS3[L] if pot else tr("none", "nenhum", "ninguno", "無")
        tline = "" if slot == "soul" else (f'<div class="gt"><span>Trait</span> {trait.title() if trait else "—"} &nbsp; '
                                           f'<span class="purple">Star Potential</span> {pots}</div>')
        out += (f'<div class="g"><div class="gh">{ico("item_" + it, "big")}<div><div class="slot">{SLOTN[slot][L]}</div><b>{ITEM[it]}</b></div></div>'
                f'<div class="gc">{chips}</div>{tline}</div>')
    return out


def body(L):
    tr = lambda en, pt, es, zh: {"en": en, "pt": pt, "es": es, "zh": zh}[L]
    H = {i: x[L] for i, x in TOC}
    n = {i: f"{k + 1}. " for k, (i, _) in enumerate(TOC)}
    dn = tr("Danger", "Perigo", "Peligro", "危險度")

    npc_cards = ""
    for nid, por, name, title_es, stage, role in NPCS:
        title = NM.get("text:" + title_es, {}).get(LOC[L], title_es)
        if stage:
            badge = f"<div class='lock'>{tr('Locked: quest in', 'Trancado: quest em', 'Bloqueado: misión en', '鎖定：任務在')} <b>{eng('stage:' + stage)}</b></div>"
        else:
            badge = f"<div class='open'>{tr('Open from the start', 'Aberto desde o começo', 'Abierto desde el inicio', '一開始就開放')}</div>"
        npc_cards += f"<div class='npc'>{ico(por, 'portrait')}<div><b>{name}</b><div class='muted'>{html.escape(title)}</div>{badge}<p>{role[L]}</p></div></div>"

    route = "".join(f'<span class="stop"><b>{ {"aldebaran": "Al De Baran", "schwarzwald": "Schwarzwald"}.get(r, r.title())}</b><small>{dn} {d}</small></span>'
                    for r, d in REGIONS)
    card_rows = "".join(f"<tr><td>{ico('card_' + c, 'cardic')} {CARD[c]}</td><td>{eng('stage:' + st)} <span class='muted'>{w[L]}</span></td><td class='n'>{dn} {d}</td></tr>"
                        for c, st, w, d in CARD_WHERE)
    nolim = tr("no limit", "sem limite", "sin límite", "無上限")
    prio = "".join(f"<tr><td class='n'>{i + 1}</td><td>{ico('skill_' + k, 'small') if k else ''} <b>{nm}</b></td>"
                   f"<td class='n'>{nolim if lim == '∞' else lim}</td></tr>" for i, (k, nm, lim) in enumerate(PRIO_HEAL))
    pill = lambda names: "".join(f'<span class="pill x">{x}</span>' for x in names)
    combo = " · ".join(f"{ico('skill_' + k, 'small')} <b>{nm}</b>" for k, nm in COMBO[:5])
    support = " · ".join(f"{ico('skill_' + k, 'small')} <b>{nm}</b>" for k, nm in COMBO[5:])

    pact_rows = ""
    for p, d, note in [("frenzy", 0, tr("+40% attack speed: more combos, and later more Heal procs.", "+40% de velocidade de ataque: mais combos e, depois, mais procs de Heal.",
                                         "+40% de velocidad de ataque: más combos y, después, más procs de Heal.", "+40% 攻擊速度：更多連段，之後也有更多治療觸發。")),
                       ("grace", 2, tr("Your class skills: buffs +40%, heals +40%, Signum Crucis stronger. Keep it all the way.",
                                       "Skills da sua classe: buffs +40%, curas +40%, Signum Crucis mais forte. Fica até o fim.",
                                       "Habilidades de tu clase: buffs +40%, curas +40%, Signum Crucis más fuerte. Se queda hasta el final.",
                                       "職業技能：增益 +40%、治療 +40%、Signum Crucis 更強。一路保留。")),
                       ("overload", 9, tr("Card and gear procs hit 90% harder. Take it as soon as you have the Soul of Quadrille.",
                                          "Procs de cartas e equipamento batem 90% mais forte. Pegue assim que tiver a Soul of Quadrille.",
                                          "Los procs de cartas y equipo pegan un 90% más. Tómalo en cuanto tengas la Soul of Quadrille.",
                                          "卡片與裝備觸發的傷害 +90%。拿到 Quadrille 之魂後立刻換上。")),
                       ("vengeance", 14, tr("Each hit you take: +8% damage for 6 s, up to ×1.8. Replaces Fury.",
                                            "Cada golpe recebido: +8% de dano por 6 s, até ×1,8. Substitui o Fury.",
                                            "Cada golpe recibido: +8% de daño durante 6 s, hasta ×1,8. Reemplaza a Fury.",
                                            "每次受擊：+8% 傷害持續 6 秒，最多 ×1.8。取代狂怒契約。"))]:
        when = tr("from the start", "desde o começo", "desde el inicio", "一開始") if d == 0 else tr(f"beat Danger {d}", f"vença o Perigo {d}", f"vence Peligro {d}", f"打贏危險度 {d}")
        pact_rows += f"<tr><td>{ico('pact_' + p)} <b>{PACT_NAME[p]}</b></td><td class='n'>{when}</td><td>{note}</td></tr>"

    return f"""
<header class="hero">{ico('skill_blessing', 'heroic')}<div><h1>{tr("Champion: Beginner Guide to Hell 15", "Champion: Guia do Iniciante até o Hell 15", "Champion: Guía de principiante hasta Hell 15", "Champion：新手到 Hell 15 攻略")}</h1>
<p>{tr("From your very first Acolyte run to Hell 15: Monk combos first, then Rebirth into Champion and the Heal build. No MVP cards, Star Potential up to purple (Epic). Midgard Survivors 0.2.8.",
       "Da primeira run de Acolyte até o Hell 15: combos de Monk primeiro, depois o Rebirth para Champion e a build de Heal. Sem cartas de MVP, Star Potential até roxo (Epic). Midgard Survivors 0.2.8.",
       "Desde tu primera partida de Acolyte hasta Hell 15: combos de Monk primero, luego el Rebirth a Champion y la build de Heal. Sin cartas de MVP, Star Potential hasta morado (Epic). Midgard Survivors 0.2.8.",
       "從第一場 Acolyte 到 Hell 15：先用武僧連段，再轉生成 Champion 走治療流派。不用 MVP 卡片，星之潛能最多紫色（史詩）。Midgard Survivors 0.2.8。")}</p></div></header>

<nav class="toc"><b>{tr("In this guide", "Neste guia", "En esta guía", "本攻略內容")}</b>{''.join(f'<a href="#{L}-{i}">{n[i]}{x}</a>' for i, x in H.items())}</nav>
{__import__('beginner_video').video_block('champion', L)}


<section id="{L}-s1"><h2>{n['s1']}{H['s1']}</h2><ol class="steps">{''.join(f'<li>{x[L]}</li>' for x in RUN)}</ol></section>

<section id="{L}-s2"><h2>{n['s2']}{H['s2']}</h2>
<p>{tr("Prontera is your town between runs. Four NPCs start <b>locked</b>: you free each one by finishing the quest on a map. Until then their spot is empty.",
       "Prontera é a sua cidade entre as runs. Quatro NPCs começam <b>trancados</b>: você libera cada um terminando a quest de um mapa. Até lá, o lugar deles fica vazio.",
       "Prontera es tu ciudad entre partidas. Cuatro NPC empiezan <b>bloqueados</b>: liberas a cada uno terminando la misión de un mapa. Hasta entonces su lugar está vacío.",
       "普隆德拉是你在各場遊戲之間的城鎮。有四個 NPC 一開始是<b>鎖住的</b>：在對應地圖完成任務才能解救他們。")}</p>
<div class="npcs">{npc_cards}</div></section>

<section id="{L}-s3"><h2>{n['s3']}{H['s3']}</h2>
<p>{tr("Every map has one quest. It shows up <b>1 minute into the run</b>: follow the arrow, talk to the NPC and do what they ask (defend, escort, hunt or a ritual). Do all of them: they give NPCs, <b>recipes</b> for dishes, <b>pets</b> and <b>cards</b>. The rows marked ★ unlock a Prontera NPC: do those first. <b>Rachel Sanctuary</b> (Altair) is the one this build waits for.",
       "Cada mapa tem uma quest. Ela aparece <b>1 minuto depois do começo da run</b>: siga a seta, fale com o NPC e faça o que ele pede (defender, escoltar, caçar ou ritual). Faça todas: elas dão NPCs, <b>receitas</b> de pratos, <b>pets</b> e <b>cartas</b>. As linhas com ★ liberam um NPC de Prontera: faça essas primeiro. O <b>Rachel Sanctuary</b> (Altair) é a que esta build espera.",
       "Cada mapa tiene una misión. Aparece <b>1 minuto después de empezar la partida</b>: sigue la flecha, habla con el NPC y haz lo que pide (defender, escoltar, cazar o ritual). Hazlas todas: dan NPC, <b>recetas</b> de platos, <b>mascotas</b> y <b>cartas</b>. Las filas con ★ desbloquean un NPC de Prontera: hazlas primero. <b>Rachel Sanctuary</b> (Altair) es la que esta build espera.",
       "每張地圖都有一個任務，在<b>遊戲開始 1 分鐘後</b>出現：跟著箭頭找 NPC，完成他的要求（防守、護送、狩獵或儀式）。全部都要做：會給 NPC、<b>料理食譜</b>、<b>寵物</b>與<b>卡片</b>。標 ★ 的會解鎖普隆德拉 NPC，優先完成。這個流派最需要的是 <b>Rachel Sanctuary</b>（Altair）。")}</p>
<div class="tw"><table class="quests"><thead><tr><th>{tr('Opens at', 'Abre em', 'Se abre en', '開放於')}</th><th>{tr('Map', 'Mapa', 'Mapa', '地圖')}</th><th>Quest</th><th>{tr('Reward', 'Recompensa', 'Recompensa', '獎勵')}</th></tr></thead>
<tbody>{quest_rows(L)}</tbody></table></div></section>

<section id="{L}-s4"><h2>{n['s4']}{H['s4']}</h2>
<div class="ladder">
 <div class="rung"><b>{tr('Danger 1 → 15', 'Perigo 1 → 15', 'Peligro 1 → 15', '危險度 1 → 15')}</b><span>{tr('Beat a run on your highest Danger to open the next one.', 'Vença uma run no seu Perigo mais alto para abrir o próximo.', 'Gana una partida en tu Peligro más alto para abrir el siguiente.', '在你最高的危險度贏一場，就會開放下一級。')}</span></div>
 <div class="rung hot"><b>Hell 1 → 15</b><span>{tr('After Danger 15 comes Hell. Each win opens <b>2</b> levels at once. Hell 15 is the top.', 'Depois do Perigo 15 vem o Hell. Cada vitória abre <b>2</b> níveis de uma vez. Hell 15 é o máximo.', 'Después del Peligro 15 viene Hell. Cada victoria abre <b>2</b> niveles a la vez. Hell 15 es el máximo.', '危險度 15 之後是 Hell。每贏一次開放 <b>2</b> 級，Hell 15 是最高。')}</span></div>
</div>
<p>{tr("<b>New regions</b> open when you beat <b>any MVP</b> of the region before it, and each region needs a minimum Danger:",
       "<b>Novas regiões</b> abrem quando você vence <b>qualquer MVP</b> da região anterior, e cada região pede um Perigo mínimo:",
       "Las <b>regiones nuevas</b> se abren al vencer a <b>cualquier MVP</b> de la región anterior, y cada región pide un Peligro mínimo:",
       "擊敗前一個區域<b>任一 MVP</b> 就會開放<b>新區域</b>，每個區域有最低危險度：")}</p>
<div class="route">{route}</div>
</section>

<section id="{L}-s5"><h2>{n['s5']}{H['s5']}</h2>
<div class="flow">
 <span><b>1</b>{tr("<strong>Acolyte</strong>: every run starts here.", "<strong>Acolyte</strong>: toda run começa aqui.", "<strong>Acolyte</strong>: cada partida empieza aquí.", "<strong>Acolyte</strong>：每場都從這裡開始。")}</span>
 <span><b>2</b>{tr("<strong>Monk</strong> at run level 20 (pick Monk, not Priest).", "<strong>Monk</strong> no nível 20 da run (escolha Monk, não Priest).", "<strong>Monk</strong> en el nivel 20 de la partida (elige Monk, no Priest).", "遊戲中 20 級轉 <strong>Monk</strong>（選武僧，不要選祭司）。")}</span>
 <span><b>3</b>{tr("<strong>Rebirth</strong> at the Valkyrie in Prontera.", "<strong>Rebirth</strong> na Valkyrie em Prontera.", "<strong>Rebirth</strong> con la Valkyrie en Prontera.", "在普隆德拉找 Valkyrie <strong>轉生</strong>。")}</span>
 <span><b>4</b>{tr("<strong>Champion</strong>: from now on, level 20 gives Champion.", "<strong>Champion</strong>: daqui em diante, o nível 20 dá Champion.", "<strong>Champion</strong>: desde ahora, el nivel 20 te da Champion.", "<strong>Champion</strong>：之後每場 20 級都轉 Champion。")}</span>
</div>
<div class="two">
 <div class="box y"><h3>{ico('npc_valkyrie', 'small')} {tr("What Rebirth needs", "O que o Rebirth pede", "Qué pide el Rebirth", "轉生條件")}</h3><ul>
  <li>{tr("<b>Acolyte class level 30.</b> Class level grows with every Acolyte run you play (it is not the level inside a run).", "<b>Nível de classe 30 no Acolyte.</b> O nível de classe sobe a cada run de Acolyte que você joga (não é o nível dentro da run).", "<b>Nivel de clase 30 en Acolyte.</b> El nivel de clase sube con cada partida de Acolyte que juegas (no es el nivel dentro de la partida).", "<b>Acolyte 職業等級 30。</b>職業等級會隨每場 Acolyte 遊戲提升（不是遊戲內的等級）。")}</li>
  <li>{tr("<b>4 Ymir Fragments.</b> You get one every time you beat a map's MVP.", "<b>4 Fragmentos de Ymir.</b> Você ganha um toda vez que vence o MVP de um mapa.", "<b>4 Fragmentos de Ymir.</b> Ganas uno cada vez que vences al MVP de un mapa.", "<b>4 個尤米爾碎片。</b>每打倒一次地圖 MVP 就得到一個。")}</li>
 </ul></div>
 <div class="box g"><h3>{tr("What Rebirth gives", "O que o Rebirth dá", "Qué da el Rebirth", "轉生獎勵")}</h3><ul>
  <li>{tr("The Champion job at level 20, and +2 to all stats from the start.", "A classe Champion no nível 20, e +2 em todos os atributos desde o começo.", "El oficio Champion en el nivel 20, y +2 a todos los atributos desde el inicio.", "20 級可轉 Champion，且一開始全能力 +2。")}</li>
  <li>{tr("<b>The soul slot</b> and <b>+1 legendary</b> in your starting gear (2 in total).", "<b>O slot de alma</b> e <b>+1 lendária</b> no equipamento inicial (2 no total).", "<b>La ranura de alma</b> y <b>+1 legendaria</b> en tu equipo inicial (2 en total).", "<b>靈魂欄位</b>，以及起始裝備<b>多 1 件傳說</b>（共 2 件）。")}</li>
  <li>{tr("+1 passive slot. The class level starts again at 1 (new cap 50).", "+1 slot de passiva. O nível de classe volta para 1 (novo máximo 50).", "+1 ranura de pasiva. El nivel de clase vuelve a 1 (nuevo máximo 50).", "+1 被動欄位。職業等級重新從 1 開始（新上限 50）。")}</li>
 </ul></div>
</div>
<p class="muted">{tr("You will usually be ready around Danger 5 to 8. Do it as soon as the Valkyrie lets you.", "Normalmente você fica pronto entre o Perigo 5 e 8. Faça assim que a Valkyrie deixar.", "Normalmente estarás listo entre Peligro 5 y 8. Hazlo en cuanto la Valkyrie te deje.", "通常在危險度 5 到 8 之間就能轉生，條件一到就去找 Valkyrie。")}</p>
</section>

<section id="{L}-s6"><h2>{n['s6']}{H['s6']}</h2>
<p>{tr("The real build is the <b>Heal Champion</b>: Heal procs that explode. That needs the <b>Soul of Quadrille</b>, and Altair only sells it after the Rachel Sanctuary quest (Danger 12). Until then you play the Monk combo, which also runs on basic attacks.",
       "A build de verdade é o <b>Champion de Heal</b>: procs de Heal que explodem. Isso precisa da <b>Soul of Quadrille</b>, e o Altair só vende depois da quest do Rachel Sanctuary (Perigo 12). Até lá você joga com o combo do Monk, que também usa o ataque básico.",
       "La build de verdad es el <b>Champion de Heal</b>: procs de Heal que explotan. Eso necesita la <b>Soul of Quadrille</b>, y Altair solo la vende tras la misión de Rachel Sanctuary (Peligro 12). Hasta entonces juegas el combo del Monk, que también usa el ataque básico.",
       "真正的流派是<b>治療 Champion</b>：會爆炸的治療觸發。這需要 <b>Quadrille 之魂</b>，而 Altair 要完成 Rachel Sanctuary 任務（危險度 12）才會賣。在那之前，用同樣靠普攻的武僧連段。")}</p>
<div class="two">
 <div class="box"><h3>{tr("Phase 1: combo (Danger 1 → 12)", "Fase 1: combo (Perigo 1 → 12)", "Fase 1: combo (Peligro 1 → 12)", "第 1 階段：連段（危險度 1 → 12）")}</h3>
 <p>{tr("Your punches sometimes become <b>Raging Trifecta Blow</b>, which chains into <b>Raging Quadruple Blow</b> and ends with <b>Raging Thrust</b>, an explosion that hits everything around the target. It is all basic attack, so it works from the first job change.",
        "Seus socos às vezes viram <b>Raging Trifecta Blow</b>, que encadeia no <b>Raging Quadruple Blow</b> e termina com o <b>Raging Thrust</b>, uma explosão que acerta tudo em volta do alvo. É tudo ataque básico, então funciona desde a primeira troca de classe.",
        "Tus puñetazos a veces se vuelven <b>Raging Trifecta Blow</b>, que encadena en <b>Raging Quadruple Blow</b> y termina con <b>Raging Thrust</b>, una explosión que golpea todo alrededor del objetivo. Todo es ataque básico, así que funciona desde el primer cambio de oficio.",
        "你的拳頭有機率變成 <b>Raging Trifecta Blow</b>，接著 <b>Raging Quadruple Blow</b>，最後以 <b>Raging Thrust</b> 收尾，對目標周圍造成爆炸。全部都是普攻，第一次轉職就能用。")}</p></div>
 <div class="box y"><h3>{tr("Phase 2: Heal (Danger 12 → Hell 15)", "Fase 2: Heal (Perigo 12 → Hell 15)", "Fase 2: Heal (Peligro 12 → Hell 15)", "第 2 階段：治療（危險度 12 → Hell 15）")}</h3>
 <p>{tr("Buy the Soul of Quadrille from Altair and put it in the soul slot. Now every Heal is also a holy explosion for three times what it heals, and your cards cast Heal all the time.",
        "Compre a Soul of Quadrille do Altair e coloque no slot de alma. Agora todo Heal também é uma explosão sagrada de três vezes o que ele cura, e suas cartas lançam Heal o tempo todo.",
        "Compra la Soul of Quadrille a Altair y ponla en la ranura de alma. Ahora cada Heal también es una explosión sagrada de tres veces lo que cura, y tus cartas lanzan Heal todo el tiempo.",
        "向 Altair 買 Quadrille 之魂並裝在靈魂欄位。之後每次治療都會造成治療量三倍的神聖爆炸，卡片也會一直施放治療。")}</p></div>
</div>
<div class="box g"><h3>{ico('item_soul_quadrille', 'small')} {tr("Getting the 10 Legendary Coins", "Como juntar as 10 Moedas lendárias", "Cómo juntar las 10 Monedas legendarias", "收集 10 枚傳說硬幣")}</h3>
<p>{tr("From about 3:20 into a run, chests can drop <b>legendary</b> gear (rare, gold name). Keep the ones you will use (Odin Mask, Odin's Blessing) and <b>sell every other legendary</b> at the Kafra: each one gives <b>1 Legendary Coin</b>. Start saving from your first runs, so the coins are ready when Altair opens.",
       "A partir de uns 3:20 de run, os baús podem soltar equipamento <b>lendário</b> (raro, nome dourado). Guarde os que vai usar (Odin Mask, Odin's Blessing) e <b>venda todo o resto de lendário</b> na Kafra: cada um dá <b>1 Moeda lendária</b>. Comece a juntar desde as primeiras runs, para as moedas estarem prontas quando o Altair abrir.",
       "Desde unos 3:20 de partida, los cofres pueden soltar equipo <b>legendario</b> (raro, nombre dorado). Guarda los que vas a usar (Odin Mask, Odin's Blessing) y <b>vende todos los demás legendarios</b> en la Kafra: cada uno da <b>1 Moneda legendaria</b>. Empieza a juntar desde tus primeras partidas, para tener las monedas listas cuando se abra Altair.",
       "遊戲進行約 3:20 後，寶箱可能掉落<b>傳說</b>裝備（稀有，金色名稱）。保留會用的（Odin Mask、Odin's Blessing），<b>其他傳說全部在卡普拉賣掉</b>：每件換 <b>1 枚傳說硬幣</b>。從第一場就開始存，Altair 開放時硬幣就夠了。")}</p>
<p>{tr("<b>Lucky shortcut:</b> the <b>Quadrille</b> mace itself can drop for Acolyte characters. If it does, equip it right away (it uses your legendary slot): Heal starts exploding even before Rebirth. Abstract can open 2 card slots on it for Mastering.",
       "<b>Atalho de sorte:</b> a própria maça <b>Quadrille</b> pode cair para personagens Acolyte. Se cair, equipe na hora (ela usa o seu slot de lendária): o Heal já começa a explodir antes do Rebirth. O Abstract abre 2 slots de carta nela para Mastering.",
       "<b>Atajo con suerte:</b> la propia maza <b>Quadrille</b> puede caer para personajes Acolyte. Si cae, equípala enseguida (usa tu ranura de legendaria): el Heal ya explota antes del Rebirth. Abstract le abre 2 ranuras de carta para Mastering.",
       "<b>幸運捷徑：</b>Acolyte 角色也可能直接掉落 <b>Quadrille</b> 鈍器。掉了就馬上裝上（佔用傳說欄位）：轉生前治療就會爆炸。Abstract 可以幫它開 2 個卡槽放 Mastering。")}</p></div>
<div class="box"><h3>{tr("How the Heal build kills", "Como a build de Heal mata", "Cómo mata la build de Heal", "治療流派怎麼打")}</h3>
<div class="flow"><span><b>1</b>{tr('4 Mastering: your hits cast Heal', '4 Mastering: seus golpes lançam Heal', '4 Mastering: tus golpes lanzan Heal', '4 張 Mastering：普攻施放治療')}</span><span><b>2</b>{tr('8 Vitata: getting hit casts Heal too', '8 Vitata: apanhar também lança Heal', '8 Vitata: recibir golpes también lanza Heal', '8 張 Vitata：受擊也施放治療')}</span><span><b>3</b>{tr('Soul of Quadrille: each Heal explodes', 'Soul of Quadrille: cada Heal explode', 'Soul of Quadrille: cada Heal explota', 'Quadrille 之魂：每次治療都爆炸')}</span><span><b>4</b>{tr('Blessing, Signum Crucis and Meltdown multiply it', 'Blessing, Signum Crucis e Meltdown multiplicam', 'Blessing, Signum Crucis y Meltdown lo multiplican', 'Blessing、Signum Crucis 與 Meltdown 放大傷害')}</span></div></div>
</section>

<section id="{L}-s7"><h2>{n['s7']}{H['s7']}</h2>
<h3>{tr("Phase 1: Acolyte, Monk and combo Champion", "Fase 1: Acolyte, Monk e Champion de combo", "Fase 1: Acolyte, Monk y Champion de combo", "第 1 階段：Acolyte、Monk 與連段 Champion")}</h3>
<div class="two">
 <div class="box"><p>{tr(f"<b>Levels 1–19:</b> take {ico('skill_blessing', 'small')} <b>Blessing</b>, {ico('skill_increase_agi', 'small')} <b>Increase AGI</b>, {ico('skill_signum_crucis', 'small')} <b>Signum Crucis</b> and a few levels of {ico('skill_heal', 'small')} <b>Heal</b> to stay alive.<br><b>Level 20 and up:</b> the combo: {combo}. Raging Thrust is the big one: put every spare pick there. Steel Body for the hard fights.",
        f"<b>Níveis 1–19:</b> pegue {ico('skill_blessing', 'small')} <b>Blessing</b>, {ico('skill_increase_agi', 'small')} <b>Increase AGI</b>, {ico('skill_signum_crucis', 'small')} <b>Signum Crucis</b> e alguns níveis de {ico('skill_heal', 'small')} <b>Heal</b> para sobreviver.<br><b>Nível 20 em diante:</b> o combo: {combo}. O Raging Thrust é o principal: toda escolha sobrando vai nele. Steel Body para as lutas difíceis.",
        f"<b>Niveles 1–19:</b> toma {ico('skill_blessing', 'small')} <b>Blessing</b>, {ico('skill_increase_agi', 'small')} <b>Increase AGI</b>, {ico('skill_signum_crucis', 'small')} <b>Signum Crucis</b> y algunos niveles de {ico('skill_heal', 'small')} <b>Heal</b> para sobrevivir.<br><b>Nivel 20 en adelante:</b> el combo: {combo}. Raging Thrust es el principal: todo lo que sobre va ahí. Steel Body para las peleas difíciles.",
        f"<b>1–19 級：</b>拿 {ico('skill_blessing', 'small')} <b>Blessing</b>、{ico('skill_increase_agi', 'small')} <b>Increase AGI</b>、{ico('skill_signum_crucis', 'small')} <b>Signum Crucis</b>，再拿幾級 {ico('skill_heal', 'small')} <b>Heal</b> 保命。<br><b>20 級以後：</b>連段技能：{combo}。Raging Thrust 是主力，多的點數都放這裡。難打的戰鬥用 Steel Body。")}</p></div>
 <div class="box g"><h3>{tr("Stats (phase 1)", "Atributos (fase 1)", "Atributos (fase 1)", "能力值（第 1 階段）")}</h3><p>{tr("STR first (punch damage), then AGI and DEX. A bit of VIT if you die often.", "STR primeiro (dano do soco), depois AGI e DEX. Um pouco de VIT se estiver morrendo muito.", "STR primero (daño del puñetazo), luego AGI y DEX. Algo de VIT si mueres a menudo.", "先點 STR（拳頭傷害），再點 AGI 與 DEX。常死的話補一點 VIT。")}</p>
 <h3>{tr("Banish", "Banir", "Desterrar", "放逐")}</h3><div class="pills">{pill(BANISH_COMBO)}</div></div>
</div>
<h3>{tr("Phase 2: Heal Champion (with the soul)", "Fase 2: Champion de Heal (com a alma)", "Fase 2: Champion de Heal (con el alma)", "第 2 階段：治療 Champion（裝上靈魂後）")}</h3>
<p>{tr("Same upgrade priority as the Hell 15 run in the intermediate guide (run level ~367). Turn on <b>\"Slots and evolutions first\"</b> so Signum Crucis evolves into Signum Crucis EX as soon as Judgment of Asgard is in. Favourite: <b>Heal</b>.",
       "Mesma prioridade de upgrades da run de Hell 15 do guia intermediário (nível ~367). Ligue <b>\"Slots and evolutions first\"</b> para o Signum Crucis evoluir para Signum Crucis EX assim que o Judgment of Asgard entrar. Favorito: <b>Heal</b>.",
       "La misma prioridad de mejoras que la partida de Hell 15 de la guía intermedia (nivel ~367). Activa <b>\"Slots and evolutions first\"</b> para que Signum Crucis evolucione a Signum Crucis EX en cuanto tengas Judgment of Asgard. Favorito: <b>Heal</b>.",
       "與中階攻略 Hell 15 通關（約 367 級）相同的強化順序。開啟 <b>「Slots and evolutions first」</b>，取得 Judgment of Asgard 後 Signum Crucis 立刻進化為 EX。最愛：<b>Heal</b>。")}</p>
<div class="two prio">
 <div class="tw"><table><thead><tr><th>#</th><th>{tr("Upgrade", "Upgrade", "Mejora", "強化")}</th><th>{tr("Level limit (banish at the limit)", "Limite (banir no limite)", "Límite (desterrar al límite)", "上限（達上限放逐）")}</th></tr></thead><tbody>{prio}</tbody></table></div>
 <div><div class="box r"><h3>{tr("Banish (Holy Water)", "Banir (Holy Water)", "Desterrar (Holy Water)", "放逐（聖水）")}</h3><div class="pills">{pill(BANISH_HEAL)}</div>
 <p class="muted">{tr("The combo skills go too: now the damage comes from Heal.", "As skills de combo também saem: agora o dano vem do Heal.", "Las habilidades de combo también se van: ahora el daño viene del Heal.", "連段技能也一起放逐：現在傷害來自治療。")}</p></div>
 <div class="box g"><h3>{tr("Stats (phase 2)", "Atributos (fase 2)", "Atributos (fase 2)", "能力值（第 2 階段）")}</h3><p>{tr("LUK to 15, STR to 110, AGI to 21, then DEX with no limit: DEX makes every Heal bigger.", "LUK até 15, STR até 110, AGI até 21, depois DEX sem limite: DEX aumenta cada Heal.", "LUK hasta 15, STR hasta 110, AGI hasta 21, luego DEX sin límite: la DEX agranda cada Heal.", "LUK 到 15、STR 到 110、AGI 到 21，之後 DEX 無上限：DEX 讓每次治療更強。")}</p></div></div>
</div>
</section>

<section id="{L}-s8"><h2>{n['s8']}{H['s8']}</h2>
<div class="two">
 <div class="box"><h3>{tr('Where gear comes from', 'De onde vem o equipamento', 'De dónde sale el equipo', '裝備從哪來')}</h3><ul>
  <li>{tr("Every piece here is a normal chest drop. Morning Star, Belt, Manteau and Boots are rank 2: they show up after the first few minutes of a run.", "Todas as peças daqui caem de baú normal. Morning Star, Belt, Manteau e Boots são rank 2: aparecem depois dos primeiros minutos de run.", "Todas las piezas de aquí salen de cofres normales. Morning Star, Belt, Manteau y Boots son rango 2: aparecen tras los primeros minutos de partida.", "這裡的裝備都是一般寶箱掉落。Morning Star、Belt、Manteau 與 Boots 是 2 階，遊戲開始幾分鐘後就會出現。")}</li>
  <li>{tr("Keep pieces by taking them to the <b>Kafra Storage</b> after an MVP win. Prefer pieces with <b>3 card slots</b>; Abstract opens the 4th.", "Guarde as peças levando para o <b>Kafra Storage</b> depois de vencer um MVP. Prefira peças com <b>3 slots de carta</b>; o Abstract abre o 4º.", "Guarda las piezas llevándolas al <b>Kafra Storage</b> tras vencer un MVP. Prefiere piezas con <b>3 ranuras de carta</b>; Abstract abre la 4ª.", "打倒 MVP 後把裝備帶到<b>卡普拉倉庫</b>保存。優先選 <b>3 卡槽</b>的裝備，Abstract 可開第 4 槽。")}</li>
  <li>{tr("Cards in kept gear are <b>Eternal Cards</b>: fuse 5 copies (10 for boss cards) in your album.", "Cartas no equipamento guardado são <b>Eternal Cards</b>: funda 5 cópias (10 para cartas de boss) no álbum.", "Las cartas en el equipo guardado son <b>Eternal Cards</b>: fusiona 5 copias (10 para cartas de jefe) en el álbum.", "保留裝備上的卡片是<b>永恆卡片</b>：在卡冊融合 5 張（頭目卡 10 張）。")}</li>
  <li>{tr("<b>Refine:</b> +7 is enough for Hell 15. Going to +10 adds very little to this build.", "<b>Refino:</b> +7 basta para o Hell 15. Ir até +10 acrescenta muito pouco nesta build.", "<b>Refinado:</b> +7 basta para Hell 15. Llegar a +10 aporta muy poco en esta build.", "<b>精煉：</b>Hell 15 用 +7 就夠了，+10 對這個流派幫助很小。")}</li>
 </ul></div>
 <div class="box"><h3>Star Potential</h3><p>{tr("Altair opens Star Potential at the same time as the soul. Lines come in <span class='blue'>blue (Rare)</span>, <span class='purple'>purple (Epic)</span> and gold. This guide only needs purple, and only one line:",
        "O Altair abre o Star Potential junto com a alma. As linhas vêm em <span class='blue'>azul (Rare)</span>, <span class='purple'>roxo (Epic)</span> e dourado. Este guia só precisa de roxo, e de uma linha só:",
        "Altair abre el Star Potential junto con el alma. Las líneas vienen en <span class='blue'>azul (Rare)</span>, <span class='purple'>morado (Epic)</span> y dorado. Esta guía solo necesita morado, y una sola línea:",
        "Altair 開放靈魂的同時也開放星之潛能。詞條有<span class='blue'>藍色（稀有）</span>、<span class='purple'>紫色（史詩）</span>和金色。本攻略只需要紫色，而且只要一種詞條：")}</p>
 <ul><li><b>{tr("+4% all stats", "+4% todos atributos", "+4% todos los atributos", "+4% 全能力")}</b> {tr("on every piece, 3 lines each. It is by far the best purple line for this build: every stat feeds the Heal.", "em todas as peças, 3 linhas cada. É de longe a melhor linha roxa desta build: todo atributo alimenta o Heal.", "en todas las piezas, 3 líneas cada una. Es de lejos la mejor línea morada de esta build: cada atributo alimenta el Heal.", "每件裝備都洗 3 條。這是本流派最好的紫色詞條：所有能力值都會加強治療。")}</li></ul>
 <p>{tr("Traits: <b>Blessed</b> (+healing) on every piece that can take one.", "Traits: <b>Blessed</b> (+cura) em toda peça que aceita.", "Traits: <b>Blessed</b> (+curación) en cada pieza que lo acepte.", "特性：能放特性的裝備都用 <b>Blessed</b>（增加治療）。")}</p></div>
</div>
<h3>{tr('Starter kit (phase 1, up to Danger 12)', 'Kit inicial (fase 1, até o Perigo 12)', 'Kit inicial (fase 1, hasta Peligro 12)', '新手套裝（第 1 階段，到危險度 12）')}</h3>
<p class="muted">{tr('Cards from the first maps only. Mastering keeps you alive with Heal now and is the engine later. Head, armor and shield stay simple.', 'Só cartas dos primeiros mapas. O Mastering mantém você vivo com Heal agora e vira o motor depois. Cabeça, armadura e escudo ficam simples.', 'Solo cartas de los primeros mapas. Mastering te mantiene vivo con Heal ahora y es el motor después. Cabeza, armadura y escudo quedan simples.', '只用前期地圖的卡片。Mastering 現在用治療保命，之後就是核心。頭、鎧甲和盾先隨便。')}</p>
<div class="grid">{kit_html(KITS['early'], L, tr)}</div>
<h3>{tr('Full kit (phase 2, Danger 12 → Hell 15)', 'Kit completo (fase 2, Perigo 12 → Hell 15)', 'Kit completo (fase 2, Peligro 12 → Hell 15)', '完整套裝（第 2 階段，危險度 12 → Hell 15）')}</h3>
<p class="muted">{tr('Everything +7, Blessed traits, purple all-stats Star Potential. Album: Angeling, Kathryne Keyron, Vitata, Nine Tail.', 'Tudo +7, traits Blessed, Star Potential roxo de todos atributos. Álbum: Angeling, Kathryne Keyron, Vitata, Nine Tail.', 'Todo +7, traits Blessed, Star Potential morado de todos los atributos. Álbum: Angeling, Kathryne Keyron, Vitata, Nine Tail.', '全部 +7、Blessed 特性、紫色全能力星之潛能。卡冊：Angeling、Kathryne Keyron、Vitata、Nine Tail。')}</p>
<div class="grid">{kit_html(KITS['hell15'], L, tr)}</div>
<div class="box y">{tr(f"{ico('item_odin_mask', 'small')} {ico('item_odin_blessing', 'small')} <b>No Odin pieces yet?</b> Use a {ico('item_cap', 'small')} <b>Cap</b> with 4 Kathryne Keyron and a {ico('item_saints_robe', 'small')} <b>Saint's Robe</b> with 4 Angeling. The calculator puts the difference at only about 1%: don't wait for the Odin drops. Once you have both, they also give the Odin set bonus and more HP.",
   f"{ico('item_odin_mask', 'small')} {ico('item_odin_blessing', 'small')} <b>Ainda sem as peças Odin?</b> Use um {ico('item_cap', 'small')} <b>Cap</b> com 4 Kathryne Keyron e um {ico('item_saints_robe', 'small')} <b>Saint's Robe</b> com 4 Angeling. A calculadora dá uma diferença de só uns 1%: não espere os drops de Odin. Quando tiver as duas, elas ainda dão o bônus de set Odin e mais HP.",
   f"{ico('item_odin_mask', 'small')} {ico('item_odin_blessing', 'small')} <b>¿Aún sin las piezas Odin?</b> Usa un {ico('item_cap', 'small')} <b>Cap</b> con 4 Kathryne Keyron y un {ico('item_saints_robe', 'small')} <b>Saint's Robe</b> con 4 Angeling. La calculadora da una diferencia de solo un 1%: no esperes los drops de Odin. Cuando tengas las dos, además dan el bono de set Odin y más vida.",
   f"{ico('item_odin_mask', 'small')} {ico('item_odin_blessing', 'small')} <b>還沒有 Odin 裝備？</b>先用 {ico('item_cap', 'small')} <b>Cap</b> 插 4 張 Kathryne Keyron、{ico('item_saints_robe', 'small')} <b>Saint's Robe</b> 插 4 張 Angeling。計算器算出差距只有約 1%：不用等 Odin 掉落。兩件都拿到後還有 Odin 套裝效果與更多 HP。")}</div>
<h3>{tr('Where the cards drop', 'Onde as cartas caem', 'Dónde caen las cartas', '卡片掉落地點')}</h3>
<div class="tw"><table><thead><tr><th>{tr('Card', 'Carta', 'Carta', '卡片')}</th><th>{tr('Map', 'Mapa', 'Mapa', '地圖')}</th><th>{tr('Opens at', 'Abre em', 'Se abre en', '開放於')}</th></tr></thead><tbody>{card_rows}</tbody></table></div>
</section>

<section id="{L}-s9"><h2>{n['s9']}{H['s9']}</h2>
<div class="tw"><table><thead><tr><th>{tr('Pact', 'Pacto', 'Pacto', '契約')}</th><th>{tr('Opens', 'Abre', 'Se abre', '解鎖')}</th><th></th></tr></thead><tbody>{pact_rows}</tbody></table></div>
<div class="two">
 <div class="box"><h3>{tr('Pacts by phase', 'Pactos por fase', 'Pactos por fase', '各階段契約')}</h3><p>{tr("Start: Fury, then <b>Fury + Grace</b>. With the soul: <b>Overload + Fury + Grace</b>. Danger 14 and up: <b>Overload + Vengeance + Grace</b>.", "Começo: Fury, depois <b>Fury + Grace</b>. Com a alma: <b>Overload + Fury + Grace</b>. Perigo 14 em diante: <b>Overload + Vengeance + Grace</b>.", "Inicio: Fury, luego <b>Fury + Grace</b>. Con el alma: <b>Overload + Fury + Grace</b>. Peligro 14 en adelante: <b>Overload + Vengeance + Grace</b>.", "開始：狂怒，之後<b>狂怒 + 恩典</b>。拿到靈魂後：<b>超載 + 狂怒 + 恩典</b>。危險度 14 以上：<b>超載 + 復仇 + 恩典</b>。")}</p></div>
 <div class="box"><h3>{tr('Pet', 'Pet', 'Mascota', '寵物')}</h3><p>{ico('pet_cookie_xmas')} <b>Christmas Cookie</b> {tr("(+15% skill healing): tame it with a Gift Box in the <b>Toy Factory</b> (Lutie, Danger 10). Any pet is fine before that.", "(+15% de cura das skills): dome com uma Gift Box na <b>Toy Factory</b> (Lutie, Perigo 10). Antes disso, qualquer pet serve.", "(+15% de curación de habilidades): domestícalo con una Gift Box en la <b>Toy Factory</b> (Lutie, Peligro 10). Antes de eso, cualquier mascota sirve.", "（+15% 技能治療）：在<b>玩具工廠</b>（Lutie，危險度 10）用 Gift Box 馴服。在那之前任何寵物都可以。")}</p></div>
</div>
<div class="two">
 <div class="box"><h3>{tr('Dishes (Klaws)', 'Pratos (Klaws)', 'Platos (Klaws)', '料理（Klaws）')}</h3>
 <p>{ico('dish_mastela_wine')} <b>Mastela Fruit Wine</b> {tr('(Byalan quest): heals +40%, buffs +25%.', '(quest de Byalan): curas +40%, buffs +25%.', '(misión de Byalan): curas +40%, buffs +25%.', '（Byalan 任務）：治療 +40%、增益 +25%。')}<br>
 {ico('dish_immortal_stew')} <b>Immortal Stew</b> {tr('(Glast Heim quest): more max HP with every kill.', '(quest de Glast Heim): mais HP máximo a cada monstro morto.', '(misión de Glast Heim): más vida máxima con cada monstruo derrotado.', '（Glast Heim 任務）：每擊殺一隻怪物，最大 HP 增加。')}<br>
 {ico('dish_lutie_pancake')} <b>Lutie Lady's Pancake</b> {tr('(Toy Factory quest): attack speed and basic damage.', '(quest da Toy Factory): velocidade de ataque e dano básico.', '(misión de Toy Factory): velocidad de ataque y daño básico.', '（玩具工廠任務）：攻擊速度與普攻傷害。')}<br>
 <span class="muted">{tr("Until you have them: Rice Cake (Prontera quest) helps you survive.", "Até ter todos: o Rice Cake (quest de Prontera) ajuda a sobreviver.", "Hasta tenerlos todos: el Rice Cake (misión de Prontera) ayuda a sobrevivir.", "在全部拿到之前：年糕（普隆德拉任務）有助於生存。")}</span></p></div>
 <div class="box"><h3>{ico('skill_meltdown', 'small')} Plagiarism: Meltdown</h3><p>{tr("Meltdown makes the monster take more damage from everything. It is not an Acolyte skill: copy it once with a <b>Thief</b> (or Rogue / Assassin) run in <b>Juperos</b> (Schwarzwald, Danger 9) by defeating an <b>Archdam</b>. Then set it as the shared skill (Album → Plagiarism → Every class). Signum Crucis is already an Acolyte skill.",
   "O Meltdown faz o monstro receber mais dano de tudo. Não é skill de Acolyte: copie uma vez com uma run de <b>Thief</b> (ou Rogue / Stalker) em <b>Juperos</b> (Schwarzwald, Perigo 9) derrotando um <b>Archdam</b>. Depois defina como skill compartilhada (Álbum → Plagiarism → Every class). O Signum Crucis já é skill de Acolyte.",
   "Meltdown hace que el monstruo reciba más daño de todo. No es habilidad de Acolyte: cópiala una vez con una partida de <b>Thief</b> (o Rogue / Stalker) en <b>Juperos</b> (Schwarzwald, Peligro 9) derrotando a un <b>Archdam</b>. Luego ponla como habilidad compartida (Álbum → Plagiarism → Every class). Signum Crucis ya es habilidad de Acolyte.",
   "Meltdown 讓怪物承受所有傷害提高。它不是 Acolyte 技能：用 <b>Thief</b>（或 Rogue / Assassin）在 <b>Juperos</b>（Schwarzwald，危險度 9）擊敗 <b>Archdam</b> 複製一次，再設為共享技能（卡冊 → 剽竊 → Every class）。Signum Crucis 本來就是 Acolyte 技能。")}</p></div>
</div>
</section>

<section id="{L}-s10"><h2>{n['s10']}{H['s10']}</h2><ul class="tips">
<li>{tr("<b>Survive to 40:00.</b> More time means more levels, and levels are your damage.", "<b>Sobreviva até 40:00.</b> Mais tempo é mais nível, e nível é o seu dano.", "<b>Sobrevive hasta 40:00.</b> Más tiempo es más nivel, y el nivel es tu daño.", "<b>撐到 40:00。</b>時間越長等級越高，等級就是你的傷害。")}</li>
<li>{tr("<b>The start of every run is the weak part.</b> Before the job change at level 20 you have no combo and no explosions. Play safe and kite until then.", "<b>O começo de toda run é a parte fraca.</b> Antes da troca de classe no nível 20 você não tem combo nem explosões. Jogue com calma e corra até lá.", "<b>El inicio de cada partida es la parte débil.</b> Antes del cambio de oficio en el nivel 20 no tienes combo ni explosiones. Juega con cuidado y corre hasta entonces.", "<b>每場的開局最弱。</b>20 級轉職前沒有連段也沒有爆炸，小心走位拉怪。")}</li>
<li>{tr("<b>With Vengeance, stay close.</b> Each hit you take gives damage, and Vitata casts Heal when you are hit. Steel Body makes those hits safe.", "<b>Com Vengeance, fique perto.</b> Cada golpe que você leva dá dano, e a Vitata lança Heal quando você apanha. O Steel Body deixa esses golpes seguros.", "<b>Con Vengeance, quédate cerca.</b> Cada golpe que recibes da daño, y Vitata lanza Heal al recibir golpes. Steel Body hace esos golpes seguros.", "<b>有復仇契約就貼近打。</b>每次受擊都增加傷害，Vitata 受擊也會施放治療。Steel Body 讓你扛得住。")}</li>
<li>{tr("<b>Every MVP is a Ymir Fragment</b> until your Rebirth, and every legendary you won't use is a coin. Nothing you find is wasted.", "<b>Todo MVP é um Fragmento de Ymir</b> até você renascer, e toda lendária que não vai usar é uma moeda. Nada do que você acha é desperdiçado.", "<b>Cada MVP es un Fragmento de Ymir</b> hasta que renazcas, y cada legendaria que no uses es una moneda. Nada de lo que encuentras se desperdicia.", "<b>轉生前每隻 MVP 都是一個尤米爾碎片</b>，用不到的傳說都是硬幣。撿到的東西都不浪費。")}</li>
<li>{tr("Climb one step at a time: when you win easily, go up. If you die early, farm the previous level for cards and refines.", "Suba um degrau por vez: quando vencer fácil, suba. Se morrer cedo, farme o nível anterior atrás de cartas e refino.", "Sube un escalón a la vez: cuando ganes fácil, sube. Si mueres pronto, farmea el nivel anterior por cartas y refinado.", "一階一階往上爬：輕鬆贏就往上；太早死就回前一級刷卡片與精煉。")}</li>
</ul></section>

<section id="{L}-s11"><h2>{n['s11']}{H['s11']}</h2>
<div class="box"><h3>{tr("After Hell 15", "Depois do Hell 15", "Después de Hell 15", "Hell 15 之後")}</h3><p>{tr("The <b>Endless Tower</b> gives more legendary slots (floors 20 and 40): add <b>Odin's Mantle</b> and <b>Boots of Odin</b> for the full Odin set. Then refine to +10, grade, gold Star Potential, Wings of Hel and MVP cards: that is the intermediate and advanced Champion guides.",
   "O <b>Endless Tower</b> dá mais slots de lendária (andares 20 e 40): coloque <b>Odin's Mantle</b> e <b>Boots of Odin</b> para o set Odin completo. Depois refino +10, grade, Star Potential dourado, Wings of Hel e cartas de MVP: isso já é o guia intermediário e o avançado de Champion.",
   "La <b>Endless Tower</b> da más ranuras de legendaria (pisos 20 y 40): añade <b>Odin's Mantle</b> y <b>Boots of Odin</b> para el set Odin completo. Luego refinado +10, grado, Star Potential dorado, Wings of Hel y cartas de MVP: eso ya son las guías intermedia y avanzada de Champion.",
   "<b>無盡之塔</b>可增加傳說欄位（20 與 40 層）：補上 <b>Odin's Mantle</b> 與 <b>Boots of Odin</b> 湊齊 Odin 套裝。之後精煉 +10、升等級、金色星之潛能、Wings of Hel 與 MVP 卡：那就是 Champion 中階與進階攻略的內容。")}</p></div>
<ul class="check">
<li>{tr("All 4 Prontera NPCs unlocked (Klaws, Nakurusa, Abstract, Altair)", "Os 4 NPCs de Prontera liberados (Klaws, Nakurusa, Abstract, Altair)", "Los 4 NPC de Prontera desbloqueados (Klaws, Nakurusa, Abstract, Altair)", "普隆德拉 4 個 NPC 都解鎖（Klaws、Nakurusa、Abstract、Altair）")}</li>
<li>{tr("Acolyte class level 30 + 4 Ymir Fragments, then Rebirth at the Valkyrie", "Nível de classe 30 no Acolyte + 4 Fragmentos de Ymir, depois Rebirth na Valkyrie", "Nivel de clase 30 en Acolyte + 4 Fragmentos de Ymir, luego Rebirth con la Valkyrie", "Acolyte 職業等級 30 + 4 個尤米爾碎片，然後找 Valkyrie 轉生")}</li>
<li>{tr("10 Legendary Coins saved, Soul of Quadrille bought from Altair", "10 Moedas lendárias guardadas, Soul of Quadrille comprada do Altair", "10 Monedas legendarias guardadas, Soul of Quadrille comprada a Altair", "存好 10 枚傳說硬幣，向 Altair 買 Quadrille 之魂")}</li>
<li>{tr("Meltdown copied (Thief in Juperos) and shared through Plagiarism", "Meltdown copiado (Thief em Juperos) e compartilhado pelo Plagiarism", "Meltdown copiado (Thief en Juperos) y compartido por Plagiarism", "已複製 Meltdown（Thief 在 Juperos）並透過剽竊共享")}</li>
<li>{tr("4 Mastering, 4 Clock, 8 Vitata, 4 Nine Tail, 4 Thief Bug; Blessed traits; purple all-stats Star Potential", "4 Mastering, 4 Clock, 8 Vitata, 4 Nine Tail, 4 Thief Bug; traits Blessed; Star Potential roxo de todos atributos", "4 Mastering, 4 Clock, 8 Vitata, 4 Nine Tail, 4 Thief Bug; traits Blessed; Star Potential morado de todos los atributos", "4 Mastering、4 Clock、8 Vitata、4 Nine Tail、4 Thief Bug；Blessed 特性；紫色全能力星之潛能")}</li>
<li>{tr("Combo skills, VIT and INT banished in phase 2; Heal set as favourite", "Skills de combo, VIT e INT banidos na fase 2; Heal como favorito", "Habilidades de combo, VIT e INT desterrados en la fase 2; Heal como favorito", "第 2 階段放逐連段技能、VIT、INT；Heal 設為最愛")}</li>
<li>{tr("Pacts Overload + Vengeance + Grace, pet Christmas Cookie, dishes Stew + Wine + Pancake", "Pactos Overload + Vengeance + Grace, pet Christmas Cookie, pratos Stew + Wine + Pancake", "Pactos Overload + Vengeance + Grace, mascota Christmas Cookie, platos Stew + Wine + Pancake", "契約 超載 + 復仇 + 恩典，寵物 Christmas Cookie，料理 Stew + Wine + Pancake")}</li>
</ul>
<p class="next"><a href="../intermediate/">{tr("Quadrille Champion: Intermediate (Hell 15)", "Quadrille Champion: Intermediário (Hell 15)", "Quadrille Champion: Intermedio (Hell 15)", "Quadrille Champion：中階（Hell 15）")} &rarr;</a></p>
</section>"""
