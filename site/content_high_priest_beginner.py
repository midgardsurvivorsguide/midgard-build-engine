"""Beginner High Priest guide (EN / PT / ES / zh-TW): from a new account to Hell 15. No MVP cards, Star Potential up to purple (Epic).

Path: Acolyte -> Priest (Magnus Exorcismus, Aspersio, Lex Aeterna) -> Rebirth at Valkyrie -> High Priest. From Danger 12 (Altair) the
Soul of Quadrille turns it into Mochi's Heal smite x Lex Aeterna build (content_high_priest.py), with beginner gear.
Shares the Rebirth / NPC / quest / card pieces with content_champion_beginner.py (same Acolyte class, one Rebirth opens both).
Kit choices checked with the calculator (calc/builds/hp_quadrille with this kit, run level 367): purple all-stats is the best Epic line
(103.0 vs 97.1 for proc); Overload + Vengeance + Grace beats Mochi's Agony here (101.1: a beginner has no bleed/poison/burn for Agony);
Christmas Cookie is the best non-MVP pet; Resonant and Blessed tie (Resonant kept, as in Mochi's build); Odin Mask + Blessing ~1% over Cap + Saint's Robe."""
import collections, html

import content_champion_beginner as C
import content_high_priest as HPA

ico, T, eng, quest_rows, REGIONS, NM, LOC = C.ico, C.T, C.eng, C.quest_rows, C.REGIONS, C.NM, C.LOC

_r = lambda kit: [(s, i, c, "resonant" if t else None, p) for s, i, c, t, p in kit]
KITS = {"early": dict(C.KITS["early"]),
        "hell15": dict(C.KITS["hell15"], gear=_r(C.KITS["hell15"]["gear"]))}
PRIO_HEAL = HPA.PRIO        # Mochi's priority, unchanged
BANISH_HEAL = HPA.BANISH
P1 = [("magnus_exorcismus", "Magnus Exorcismus"), ("lex_aeterna", "Lex Aeterna"), ("aspersio", "Aspersio"), ("mace_mastery", "Mace Mastery"),
      ("blessing", "Blessing"), ("increase_agi", "Increase AGI"), ("signum_crucis", "Signum Crucis"), ("heal", "Heal")]
BANISH_P1 = ["STR", "AGI", "Ruwach"]

TOC = [(i, x) for i, x in C.TOC]
TOC[4] = ("s5", T("The road to High Priest", "O caminho até o High Priest", "El camino hasta High Priest", "轉職 High Priest 之路"))
TOC[5] = ("s6", T("Two phases: Magnus first, Heal later", "Duas fases: Magnus primeiro, Heal depois", "Dos fases: Magnus primero, Heal después", "兩個階段：先 Magnus，後治療"))

RUN = C.RUN[:5] + [T("You start as <b>Acolyte</b>. At <b>level 20</b> of a run you change job. High Priest is not open yet: you get there with a <b>Rebirth</b> (section 5).",
                     "Você começa de <b>Acolyte</b>. No <b>nível 20</b> da run troca de classe. O High Priest ainda não está aberto: você chega nele com um <b>Rebirth</b> (seção 5).",
                     "Empiezas como <b>Acolyte</b>. En el <b>nivel 20</b> de la partida cambias de oficio. High Priest aún no está abierto: llegas con un <b>Rebirth</b> (sección 5).",
                     "你從 <b>Acolyte</b> 開始，遊戲中<b>等級 20</b> 轉職。High Priest 一開始還沒開放，要透過<b>轉生</b>才能拿到（見第 5 節）。")]

NPCS = [list(n) for n in C.NPCS]
for n in NPCS:
    if n[0] == "rebirth":
        n[5] = T("<b>Rebirth: this is how you become High Priest.</b> See section 5.", "<b>Rebirth: é assim que você vira High Priest.</b> Veja a seção 5.",
                 "<b>Rebirth: así te conviertes en High Priest.</b> Mira la sección 5.", "<b>轉生：這就是成為 High Priest 的方法。</b>見第 5 節。")


def body(L):
    tr = lambda en, pt, es, zh: {"en": en, "pt": pt, "es": es, "zh": zh}[L]
    H = {i: x[L] for i, x in TOC}
    n = {i: f"{k + 1}. " for k, (i, _) in enumerate(TOC)}
    dn = tr("Danger", "Perigo", "Peligro", "危險度")
    npc_cards = ""
    for nid, por, name, title_es, stage, role in NPCS:
        title = NM.get("text:" + title_es, {}).get(LOC[L], title_es)
        badge = (f"<div class='lock'>{tr('Locked: quest in', 'Trancado: quest em', 'Bloqueado: misión en', '鎖定：任務在')} <b>{eng('stage:' + stage)}</b></div>" if stage
                 else f"<div class='open'>{tr('Open from the start', 'Aberto desde o começo', 'Abierto desde el inicio', '一開始就開放')}</div>")
        npc_cards += f"<div class='npc'>{ico(por, 'portrait')}<div><b>{name}</b><div class='muted'>{html.escape(title)}</div>{badge}<p>{role[L]}</p></div></div>"
    route = "".join(f'<span class="stop"><b>{ {"aldebaran": "Al De Baran", "schwarzwald": "Schwarzwald"}.get(r, r.title())}</b><small>{dn} {d}</small></span>' for r, d in REGIONS)
    card_rows = "".join(f"<tr><td>{ico('card_' + c, 'cardic')} {C.CARD[c]}</td><td>{eng('stage:' + st)} <span class='muted'>{w[L]}</span></td><td class='n'>{dn} {d}</td></tr>"
                        for c, st, w, d in C.CARD_WHERE)
    nolim = tr("no limit", "sem limite", "sin límite", "無上限")
    prio = "".join(f"<tr><td class='n'>{i + 1}</td><td>{ico('skill_' + k, 'small') if k else ''} <b>{nm}</b></td>"
                   f"<td class='n'>{nolim if lim == '∞' else lim}</td></tr>" for i, (k, nm, lim) in enumerate(PRIO_HEAL))
    pill = lambda names: "".join(f'<span class="pill x">{x}</span>' for x in names)
    p1 = " · ".join(f"{ico('skill_' + k, 'small')} <b>{nm}</b>" for k, nm in P1[:4])
    pact_rows = ""
    for p, d, note in [("frenzy", 0, tr("+40% attack speed: more Aspersio marks, and later more Heal procs.", "+40% de velocidade de ataque: mais marcas do Aspersio e, depois, mais procs de Heal.",
                                         "+40% de velocidad de ataque: más marcas de Aspersio y, después, más procs de Heal.", "+40% 攻擊速度：更多 Aspersio 標記，之後也有更多治療觸發。")),
                       ("grace", 2, tr("Your class skills: buffs +40%, heals +40%, Signum Crucis and the Lex Aeterna mark stronger. Keep it all the way.",
                                       "Skills da sua classe: buffs +40%, curas +40%, Signum Crucis e a marca do Lex Aeterna mais fortes. Fica até o fim.",
                                       "Habilidades de tu clase: buffs +40%, curas +40%, Signum Crucis y la marca de Lex Aeterna más fuertes. Se queda hasta el final.",
                                       "職業技能：增益 +40%、治療 +40%、Signum Crucis 與 Lex Aeterna 標記更強。一路保留。")),
                       ("overload", 9, tr("Card and gear procs hit 90% harder. Take it as soon as you have the Soul of Quadrille.",
                                          "Procs de cartas e equipamento batem 90% mais forte. Pegue assim que tiver a Soul of Quadrille.",
                                          "Los procs de cartas y equipo pegan un 90% más. Tómalo en cuanto tengas la Soul of Quadrille.",
                                          "卡片與裝備觸發的傷害 +90%。拿到 Quadrille 之魂後立刻換上。")),
                       ("vengeance", 14, tr("Each hit you take: +8% damage for 6 s, up to ×1.8. Replaces Fury. (Mochi uses Agony, but Agony needs poison, burn or bleed, which this beginner kit doesn't have.)",
                                            "Cada golpe recebido: +8% de dano por 6 s, até ×1,8. Substitui o Fury. (O Mochi usa Agony, mas o Agony precisa de veneno, queimadura ou sangramento, que este kit iniciante não tem.)",
                                            "Cada golpe recibido: +8% de daño durante 6 s, hasta ×1,8. Reemplaza a Fury. (Mochi usa Agony, pero Agony necesita veneno, quemadura o sangrado, que este kit de principiante no tiene.)",
                                            "每次受擊：+8% 傷害持續 6 秒，最多 ×1.8。取代狂怒契約。（Mochi 用痛苦契約，但它需要中毒、燃燒或流血，新手套裝沒有。）"))]:
        when = tr("from the start", "desde o começo", "desde el inicio", "一開始") if d == 0 else tr(f"beat Danger {d}", f"vença o Perigo {d}", f"vence Peligro {d}", f"打贏危險度 {d}")
        pact_rows += f"<tr><td>{ico('pact_' + p)} <b>{C.PACT_NAME[p]}</b></td><td class='n'>{when}</td><td>{note}</td></tr>"

    return f"""
<header class="hero">{ico('skill_lex_aeterna', 'heroic')}<div><h1>{tr("High Priest: Beginner Guide to Hell 15", "High Priest: Guia do Iniciante até o Hell 15", "High Priest: Guía de principiante hasta Hell 15", "High Priest：新手到 Hell 15 攻略")}</h1>
<p>{tr("From your very first Acolyte run to Hell 15: Priest with Magnus Exorcismus first, then Rebirth into High Priest and the Heal x Lex Aeterna build. No MVP cards, Star Potential up to purple (Epic). Midgard Survivors 0.2.8.",
       "Da primeira run de Acolyte até o Hell 15: Priest com Magnus Exorcismus primeiro, depois o Rebirth para High Priest e a build de Heal x Lex Aeterna. Sem cartas de MVP, Star Potential até roxo (Epic). Midgard Survivors 0.2.8.",
       "Desde tu primera partida de Acolyte hasta Hell 15: Priest con Magnus Exorcismus primero, luego el Rebirth a High Priest y la build de Heal x Lex Aeterna. Sin cartas de MVP, Star Potential hasta morado (Epic). Midgard Survivors 0.2.8.",
       "從第一場 Acolyte 到 Hell 15：先用 Priest 的 Magnus Exorcismus，再轉生成 High Priest 走治療 x Lex Aeterna 流派。不用 MVP 卡片，星之潛能最多紫色（史詩）。Midgard Survivors 0.2.8。")}</p>
<p class="credit"><span class="credit-k">{tr("Heal build by", "Build de Heal por", "Build de Heal de", "治療流派作者")}</span><b>Mochi</b></p></div></header>

<nav class="toc"><b>{tr("In this guide", "Neste guia", "En esta guía", "本攻略內容")}</b>{''.join(f'<a href="#{L}-{i}">{n[i]}{x}</a>' for i, x in H.items())}</nav>
{__import__('beginner_video').video_block('high_priest', L)}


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
 <span><b>2</b>{tr("<strong>Priest</strong> at run level 20 (pick Priest, not Monk).", "<strong>Priest</strong> no nível 20 da run (escolha Priest, não Monk).", "<strong>Priest</strong> en el nivel 20 de la partida (elige Priest, no Monk).", "遊戲中 20 級轉 <strong>Priest</strong>（選祭司，不要選武僧）。")}</span>
 <span><b>3</b>{tr("<strong>Rebirth</strong> at the Valkyrie in Prontera.", "<strong>Rebirth</strong> na Valkyrie em Prontera.", "<strong>Rebirth</strong> con la Valkyrie en Prontera.", "在普隆德拉找 Valkyrie <strong>轉生</strong>。")}</span>
 <span><b>4</b>{tr("<strong>High Priest</strong>: from now on, pick High Priest at level 20.", "<strong>High Priest</strong>: daqui em diante, escolha High Priest no nível 20.", "<strong>High Priest</strong>: desde ahora, elige High Priest en el nivel 20.", "<strong>High Priest</strong>：之後每場 20 級選 High Priest。")}</span>
</div>
<div class="two">
 <div class="box y"><h3>{ico('npc_valkyrie', 'small')} {tr("What Rebirth needs", "O que o Rebirth pede", "Qué pide el Rebirth", "轉生條件")}</h3><ul>
  <li>{tr("<b>Acolyte class level 30.</b> Class level grows with every Acolyte run you play (it is not the level inside a run).", "<b>Nível de classe 30 no Acolyte.</b> O nível de classe sobe a cada run de Acolyte que você joga (não é o nível dentro da run).", "<b>Nivel de clase 30 en Acolyte.</b> El nivel de clase sube con cada partida de Acolyte que juegas (no es el nivel dentro de la partida).", "<b>Acolyte 職業等級 30。</b>職業等級會隨每場 Acolyte 遊戲提升（不是遊戲內的等級）。")}</li>
  <li>{tr("<b>4 Ymir Fragments.</b> You get one every time you beat a map's MVP.", "<b>4 Fragmentos de Ymir.</b> Você ganha um toda vez que vence o MVP de um mapa.", "<b>4 Fragmentos de Ymir.</b> Ganas uno cada vez que vences al MVP de un mapa.", "<b>4 個尤米爾碎片。</b>每打倒一次地圖 MVP 就得到一個。")}</li>
 </ul></div>
 <div class="box g"><h3>{tr("What Rebirth gives", "O que o Rebirth dá", "Qué da el Rebirth", "轉生獎勵")}</h3><ul>
  <li>{tr("High Priest (and Champion) at level 20, and +2 to all stats from the start.", "High Priest (e Champion) no nível 20, e +2 em todos os atributos desde o começo.", "High Priest (y Champion) en el nivel 20, y +2 a todos los atributos desde el inicio.", "20 級可轉 High Priest（或 Champion），且一開始全能力 +2。")}</li>
  <li>{tr("<b>The soul slot</b> and <b>+1 legendary</b> in your starting gear (2 in total).", "<b>O slot de alma</b> e <b>+1 lendária</b> no equipamento inicial (2 no total).", "<b>La ranura de alma</b> y <b>+1 legendaria</b> en tu equipo inicial (2 en total).", "<b>靈魂欄位</b>，以及起始裝備<b>多 1 件傳說</b>（共 2 件）。")}</li>
  <li>{tr("+1 passive slot. The class level starts again at 1 (new cap 50).", "+1 slot de passiva. O nível de classe volta para 1 (novo máximo 50).", "+1 ranura de pasiva. El nivel de clase vuelve a 1 (nuevo máximo 50).", "+1 被動欄位。職業等級重新從 1 開始（新上限 50）。")}</li>
 </ul></div>
</div>
</section>

<section id="{L}-s6"><h2>{n['s6']}{H['s6']}</h2>
<p>{tr("The real build is <b>Heal x Lex Aeterna</b>: Heal procs explode, and Lex Aeterna multiplies the explosions. That needs the <b>Soul of Quadrille</b>, and Altair only sells it after the Rachel Sanctuary quest (Danger 12). Until then you clear with the Priest's own skills.",
       "A build de verdade é <b>Heal x Lex Aeterna</b>: os procs de Heal explodem e o Lex Aeterna multiplica as explosões. Isso precisa da <b>Soul of Quadrille</b>, e o Altair só vende depois da quest do Rachel Sanctuary (Perigo 12). Até lá você limpa com as skills do próprio Priest.",
       "La build de verdad es <b>Heal x Lex Aeterna</b>: los procs de Heal explotan y Lex Aeterna multiplica las explosiones. Eso necesita la <b>Soul of Quadrille</b>, y Altair solo la vende tras la misión de Rachel Sanctuary (Peligro 12). Hasta entonces limpias con las habilidades del propio Priest.",
       "真正的流派是<b>治療 x Lex Aeterna</b>：治療觸發會爆炸，Lex Aeterna 再放大爆炸。這需要 <b>Quadrille 之魂</b>，而 Altair 要完成 Rachel Sanctuary 任務（危險度 12）才會賣。在那之前，用 Priest 自己的技能清怪。")}</p>
<div class="two">
 <div class="box"><h3>{tr("Phase 1: Magnus (Danger 1 → 12)", "Fase 1: Magnus (Perigo 1 → 12)", "Fase 1: Magnus (Peligro 1 → 12)", "第 1 階段：Magnus（危險度 1 → 12）")}</h3>
 <p>{tr("<b>Magnus Exorcismus</b> (free at the job change) puts a holy cross on the ground that keeps hitting everything on it. With <b>Aspersio</b>, monsters you kill with your basic attack burst into holy light that jumps to the next ones. <b>Lex Aeterna</b> marks the strongest monsters: the next skill hit on them deals double or more.",
        "O <b>Magnus Exorcismus</b> (grátis na troca de classe) coloca uma cruz sagrada no chão que fica acertando tudo em cima dela. Com o <b>Aspersio</b>, os monstros que você mata com o ataque básico explodem em luz sagrada que pula para os próximos. O <b>Lex Aeterna</b> marca os monstros mais fortes: o próximo golpe de skill neles causa o dobro ou mais.",
        "<b>Magnus Exorcismus</b> (gratis en el cambio de oficio) pone una cruz sagrada en el suelo que golpea sin parar todo lo que la pisa. Con <b>Aspersio</b>, los monstruos que matas con el ataque básico estallan en luz sagrada que salta a los siguientes. <b>Lex Aeterna</b> marca a los monstruos más fuertes: el siguiente golpe de habilidad sobre ellos hace el doble o más.",
        "<b>Magnus Exorcismus</b>（轉職時免費獲得）在地面放下神聖十字，持續攻擊上面的怪物。有 <b>Aspersio</b> 時，普攻擊殺的怪物會爆出神聖之光並跳到下一隻。<b>Lex Aeterna</b> 標記最強的怪物：下一次技能命中造成兩倍以上傷害。")}</p></div>
 <div class="box y"><h3>{tr("Phase 2: Heal x Lex (Danger 12 → Hell 15)", "Fase 2: Heal x Lex (Perigo 12 → Hell 15)", "Fase 2: Heal x Lex (Peligro 12 → Hell 15)", "第 2 階段：治療 x Lex（危險度 12 → Hell 15）")}</h3>
 <p>{tr("Buy the Soul of Quadrille from Altair. Every Heal is now a holy explosion for three times what it heals, your cards cast Heal all the time, and every 4 basic hits Aspersio puts a Lex Aeterna mark that the next explosion multiplies (×17 or more at level 150).",
        "Compre a Soul of Quadrille do Altair. Agora todo Heal é uma explosão sagrada de três vezes o que ele cura, suas cartas lançam Heal o tempo todo, e a cada 4 golpes básicos o Aspersio coloca uma marca do Lex Aeterna que a próxima explosão multiplica (×17 ou mais no nível 150).",
        "Compra la Soul of Quadrille a Altair. Ahora cada Heal es una explosión sagrada de tres veces lo que cura, tus cartas lanzan Heal todo el tiempo, y cada 4 golpes básicos Aspersio pone una marca de Lex Aeterna que la siguiente explosión multiplica (×17 o más al nivel 150).",
        "向 Altair 買 Quadrille 之魂。之後每次治療都是治療量三倍的神聖爆炸，卡片一直施放治療，而且每 4 次普攻 Aspersio 會留下 Lex Aeterna 標記，讓下一次爆炸放大（150 級 ×17 以上）。")}</p></div>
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
<div class="box"><h3>{tr("How the Heal x Lex build kills", "Como a build de Heal x Lex mata", "Cómo mata la build de Heal x Lex", "治療 x Lex 流派怎麼打")}</h3>
<div class="flow"><span><b>1</b>{tr('4 Mastering + 8 Vitata cast Heal', '4 Mastering + 8 Vitata lançam Heal', '4 Mastering + 8 Vitata lanzan Heal', '4 張 Mastering + 8 張 Vitata 施放治療')}</span><span><b>2</b>{tr('Soul of Quadrille: each Heal explodes', 'Soul of Quadrille: cada Heal explode', 'Soul of Quadrille: cada Heal explota', 'Quadrille 之魂：每次治療都爆炸')}</span><span><b>3</b>{tr('Aspersio: every 4 hits, a Lex Aeterna mark', 'Aspersio: a cada 4 golpes, uma marca do Lex Aeterna', 'Aspersio: cada 4 golpes, una marca de Lex Aeterna', 'Aspersio：每 4 下普攻留下 Lex Aeterna 標記')}</span><span><b>4</b>{tr('The next explosion on the mark is multiplied', 'A próxima explosão na marca é multiplicada', 'La siguiente explosión sobre la marca se multiplica', '下一次爆炸命中標記時被放大')}</span></div>
<p class="muted">{tr("So: no cards that cast other skills. Any other skill hit would spend the Lex Aeterna mark on a weak hit.", "Por isso: nada de cartas que lançam outras skills. Qualquer outro golpe de skill gastaria a marca do Lex Aeterna num golpe fraco.", "Por eso: nada de cartas que lancen otras habilidades. Cualquier otro golpe de habilidad gastaría la marca de Lex Aeterna en un golpe débil.", "所以：不要用會施放其他技能的卡片。其他技能命中會把 Lex Aeterna 標記浪費在弱攻擊上。")}</p></div>
</section>

<section id="{L}-s7"><h2>{n['s7']}{H['s7']}</h2>
<h3>{tr("Phase 1: Acolyte and Priest", "Fase 1: Acolyte e Priest", "Fase 1: Acolyte y Priest", "第 1 階段：Acolyte 與 Priest")}</h3>
<div class="two">
 <div class="box"><p>{tr(f"<b>Levels 1–19:</b> take {ico('skill_blessing', 'small')} <b>Blessing</b>, {ico('skill_increase_agi', 'small')} <b>Increase AGI</b>, {ico('skill_signum_crucis', 'small')} <b>Signum Crucis</b> and a few levels of {ico('skill_heal', 'small')} <b>Heal</b> to stay alive.<br><b>Level 20 and up:</b> {p1}. Aspersio and Mace Mastery only need level 1; Magnus Exorcismus and Lex Aeterna take the spare picks.",
        f"<b>Níveis 1–19:</b> pegue {ico('skill_blessing', 'small')} <b>Blessing</b>, {ico('skill_increase_agi', 'small')} <b>Increase AGI</b>, {ico('skill_signum_crucis', 'small')} <b>Signum Crucis</b> e alguns níveis de {ico('skill_heal', 'small')} <b>Heal</b> para sobreviver.<br><b>Nível 20 em diante:</b> {p1}. Aspersio e Mace Mastery só precisam do nível 1; Magnus Exorcismus e Lex Aeterna levam as escolhas que sobrarem.",
        f"<b>Niveles 1–19:</b> toma {ico('skill_blessing', 'small')} <b>Blessing</b>, {ico('skill_increase_agi', 'small')} <b>Increase AGI</b>, {ico('skill_signum_crucis', 'small')} <b>Signum Crucis</b> y algunos niveles de {ico('skill_heal', 'small')} <b>Heal</b> para sobrevivir.<br><b>Nivel 20 en adelante:</b> {p1}. Aspersio y Mace Mastery solo necesitan nivel 1; Magnus Exorcismus y Lex Aeterna se llevan lo que sobre.",
        f"<b>1–19 級：</b>拿 {ico('skill_blessing', 'small')} <b>Blessing</b>、{ico('skill_increase_agi', 'small')} <b>Increase AGI</b>、{ico('skill_signum_crucis', 'small')} <b>Signum Crucis</b>，再拿幾級 {ico('skill_heal', 'small')} <b>Heal</b> 保命。<br><b>20 級以後：</b>{p1}。Aspersio 與 Mace Mastery 只要 1 級；多的點數給 Magnus Exorcismus 與 Lex Aeterna。")}</p></div>
 <div class="box g"><h3>{tr("Stats (phase 1)", "Atributos (fase 1)", "Atributos (fase 1)", "能力值（第 1 階段）")}</h3><p>{tr("INT and DEX. With Mace Mastery your basic attack uses INT instead of STR, so STR and AGI do nothing. A bit of VIT if you die often.", "INT e DEX. Com a Mace Mastery o ataque básico usa INT no lugar de STR, então STR e AGI não fazem nada. Um pouco de VIT se estiver morrendo muito.", "INT y DEX. Con Mace Mastery tu ataque básico usa INT en vez de STR, así que STR y AGI no hacen nada. Algo de VIT si mueres a menudo.", "INT 與 DEX。有 Mace Mastery 時普攻改用 INT，STR 與 AGI 沒有用。常死的話補一點 VIT。")}</p>
 <h3>{tr("Banish", "Banir", "Desterrar", "放逐")}</h3><div class="pills">{pill(BANISH_P1)}</div></div>
</div>
<h3>{tr("Phase 2: Heal x Lex (with the soul)", "Fase 2: Heal x Lex (com a alma)", "Fase 2: Heal x Lex (con el alma)", "第 2 階段：治療 x Lex（裝上靈魂後）")}</h3>
<p>{tr("Mochi's upgrade priority, unchanged. Favourite: <b>Heal</b>.", "A prioridade de upgrades do Mochi, sem mudanças. Favorito: <b>Heal</b>.", "La prioridad de mejoras de Mochi, sin cambios. Favorito: <b>Heal</b>.", "Mochi 的強化順序，不做更動。最愛：<b>Heal</b>。")}</p>
<div class="two prio">
 <div class="tw"><table><thead><tr><th>#</th><th>{tr("Upgrade", "Upgrade", "Mejora", "強化")}</th><th>{tr("Level limit (banish at the limit)", "Limite (banir no limite)", "Límite (desterrar al límite)", "上限（達上限放逐）")}</th></tr></thead><tbody>{prio}</tbody></table></div>
 <div><div class="box r"><h3>{tr("Banish (Holy Water)", "Banir (Holy Water)", "Desterrar (Holy Water)", "放逐（聖水）")}</h3><div class="pills">{pill(BANISH_HEAL)}</div>
 <p class="muted">{tr("Magnus Exorcismus and the other Priest skills go too: they would spend the Lex Aeterna mark.", "O Magnus Exorcismus e as outras skills de Priest também saem: elas gastariam a marca do Lex Aeterna.", "Magnus Exorcismus y las demás habilidades de Priest también se van: gastarían la marca de Lex Aeterna.", "Magnus Exorcismus 等祭司技能也一起放逐：它們會浪費 Lex Aeterna 標記。")}</p></div>
 <div class="box g"><h3>{tr("Stats (phase 2)", "Atributos (fase 2)", "Atributos (fase 2)", "能力值（第 2 階段）")}</h3><p>{tr("LUK to 100, INT to 100, then DEX with no limit: DEX makes every Heal bigger.", "LUK até 100, INT até 100, depois DEX sem limite: DEX aumenta cada Heal.", "LUK hasta 100, INT hasta 100, luego DEX sin límite: la DEX agranda cada Heal.", "LUK 到 100、INT 到 100，之後 DEX 無上限：DEX 讓每次治療更強。")}</p></div></div>
</div>
</section>

<section id="{L}-s8"><h2>{n['s8']}{H['s8']}</h2>
<div class="two">
 <div class="box"><h3>{tr('Where gear comes from', 'De onde vem o equipamento', 'De dónde sale el equipo', '裝備從哪來')}</h3><ul>
  <li>{tr("Every piece here is a normal chest drop. Morning Star, Belt, Manteau and Boots are rank 2: they show up after the first few minutes of a run.", "Todas as peças daqui caem de baú normal. Morning Star, Belt, Manteau e Boots são rank 2: aparecem depois dos primeiros minutos de run.", "Todas las piezas de aquí salen de cofres normales. Morning Star, Belt, Manteau y Boots son rango 2: aparecen tras los primeros minutos de partida.", "這裡的裝備都是一般寶箱掉落。Morning Star、Belt、Manteau 與 Boots 是 2 階，遊戲開始幾分鐘後就會出現。")}</li>
  <li>{tr("Keep pieces by taking them to the <b>Kafra Storage</b> after an MVP win. Prefer pieces with <b>3 card slots</b>; Abstract opens the 4th.", "Guarde as peças levando para o <b>Kafra Storage</b> depois de vencer um MVP. Prefira peças com <b>3 slots de carta</b>; o Abstract abre o 4º.", "Guarda las piezas llevándolas al <b>Kafra Storage</b> tras vencer un MVP. Prefiere piezas con <b>3 ranuras de carta</b>; Abstract abre la 4ª.", "打倒 MVP 後把裝備帶到<b>卡普拉倉庫</b>保存。優先選 <b>3 卡槽</b>的裝備，Abstract 可開第 4 槽。")}</li>
  <li>{tr("Cards in kept gear are <b>Eternal Cards</b>: fuse 5 copies (10 for boss cards) in your album.", "Cartas no equipamento guardado são <b>Eternal Cards</b>: funda 5 cópias (10 para cartas de boss) no álbum.", "Las cartas en el equipo guardado son <b>Eternal Cards</b>: fusiona 5 copias (10 para cartas de jefe) en el álbum.", "保留裝備上的卡片是<b>永恆卡片</b>：在卡冊融合 5 張（頭目卡 10 張）。")}</li>
  <li>{tr("<b>Refine:</b> +7 is enough for Hell 15.", "<b>Refino:</b> +7 basta para o Hell 15.", "<b>Refinado:</b> +7 basta para Hell 15.", "<b>精煉：</b>Hell 15 用 +7 就夠了。")}</li>
 </ul></div>
 <div class="box"><h3>Star Potential</h3><p>{tr("Altair opens Star Potential at the same time as the soul. This guide only needs purple (Epic), and only one line:", "O Altair abre o Star Potential junto com a alma. Este guia só precisa de roxo (Epic), e de uma linha só:", "Altair abre el Star Potential junto con el alma. Esta guía solo necesita morado (Epic), y una sola línea:", "Altair 開放靈魂的同時也開放星之潛能。本攻略只需要紫色（史詩），而且只要一種詞條：")}</p>
 <ul><li><b>{tr("+4% all stats", "+4% todos atributos", "+4% todos los atributos", "+4% 全能力")}</b> {tr("on every piece, 3 lines each. By far the best purple line here: DEX, INT and LUK all feed the explosions.", "em todas as peças, 3 linhas cada. De longe a melhor linha roxa aqui: DEX, INT e LUK alimentam as explosões.", "en todas las piezas, 3 líneas cada una. De lejos la mejor línea morada aquí: DEX, INT y LUK alimentan las explosiones.", "每件裝備都洗 3 條。這裡最好的紫色詞條：DEX、INT、LUK 都會加強爆炸。")}</li></ul>
 <p>{tr("Traits: <b>Resonant</b> (procs trigger more often) on every piece that can take one, as in Mochi's build.", "Traits: <b>Resonant</b> (procs saem mais vezes) em toda peça que aceita, como na build do Mochi.", "Traits: <b>Resonant</b> (los procs salen más a menudo) en cada pieza que lo acepte, como en la build de Mochi.", "特性：能放特性的裝備都用 <b>Resonant</b>（觸發更頻繁），與 Mochi 的流派相同。")}</p></div>
</div>
<h3>{tr('Starter kit (phase 1, up to Danger 12)', 'Kit inicial (fase 1, até o Perigo 12)', 'Kit inicial (fase 1, hasta Peligro 12)', '新手套裝（第 1 階段，到危險度 12）')}</h3>
<p class="muted">{tr('Cards from the first maps only. Mastering keeps you alive with Heal now and is the engine later.', 'Só cartas dos primeiros mapas. O Mastering mantém você vivo com Heal agora e vira o motor depois.', 'Solo cartas de los primeros mapas. Mastering te mantiene vivo con Heal ahora y es el motor después.', '只用前期地圖的卡片。Mastering 現在用治療保命，之後就是核心。')}</p>
<div class="grid">{C.kit_html(KITS['early'], L, tr)}</div>
<h3>{tr('Full kit (phase 2, Danger 12 → Hell 15)', 'Kit completo (fase 2, Perigo 12 → Hell 15)', 'Kit completo (fase 2, Peligro 12 → Hell 15)', '完整套裝（第 2 階段，危險度 12 → Hell 15）')}</h3>
<p class="muted">{tr('Everything +7, Resonant traits, purple all-stats Star Potential. Album: Angeling, Kathryne Keyron, Vitata, Nine Tail.', 'Tudo +7, traits Resonant, Star Potential roxo de todos atributos. Álbum: Angeling, Kathryne Keyron, Vitata, Nine Tail.', 'Todo +7, traits Resonant, Star Potential morado de todos los atributos. Álbum: Angeling, Kathryne Keyron, Vitata, Nine Tail.', '全部 +7、Resonant 特性、紫色全能力星之潛能。卡冊：Angeling、Kathryne Keyron、Vitata、Nine Tail。')}</p>
<div class="grid">{C.kit_html(KITS['hell15'], L, tr)}</div>
<div class="box y">{tr(f"{ico('item_odin_mask', 'small')} {ico('item_odin_blessing', 'small')} <b>No Odin pieces yet?</b> Use a {ico('item_cap', 'small')} <b>Cap</b> with 4 Kathryne Keyron and a {ico('item_saints_robe', 'small')} <b>Saint's Robe</b> with 4 Angeling. The calculator puts the difference at only about 1%: don't wait for the Odin drops.",
   f"{ico('item_odin_mask', 'small')} {ico('item_odin_blessing', 'small')} <b>Ainda sem as peças Odin?</b> Use um {ico('item_cap', 'small')} <b>Cap</b> com 4 Kathryne Keyron e um {ico('item_saints_robe', 'small')} <b>Saint's Robe</b> com 4 Angeling. A calculadora dá uma diferença de só uns 1%: não espere os drops de Odin.",
   f"{ico('item_odin_mask', 'small')} {ico('item_odin_blessing', 'small')} <b>¿Aún sin las piezas Odin?</b> Usa un {ico('item_cap', 'small')} <b>Cap</b> con 4 Kathryne Keyron y un {ico('item_saints_robe', 'small')} <b>Saint's Robe</b> con 4 Angeling. La calculadora da una diferencia de solo un 1%: no esperes los drops de Odin.",
   f"{ico('item_odin_mask', 'small')} {ico('item_odin_blessing', 'small')} <b>還沒有 Odin 裝備？</b>先用 {ico('item_cap', 'small')} <b>Cap</b> 插 4 張 Kathryne Keyron、{ico('item_saints_robe', 'small')} <b>Saint's Robe</b> 插 4 張 Angeling。計算器算出差距只有約 1%：不用等 Odin 掉落。")}</div>
<h3>{tr('Where the cards drop', 'Onde as cartas caem', 'Dónde caen las cartas', '卡片掉落地點')}</h3>
<div class="tw"><table><thead><tr><th>{tr('Card', 'Carta', 'Carta', '卡片')}</th><th>{tr('Map', 'Mapa', 'Mapa', '地圖')}</th><th>{tr('Opens at', 'Abre em', 'Se abre en', '開放於')}</th></tr></thead><tbody>{card_rows}</tbody></table></div>
</section>

<section id="{L}-s9"><h2>{n['s9']}{H['s9']}</h2>
<div class="tw"><table><thead><tr><th>{tr('Pact', 'Pacto', 'Pacto', '契約')}</th><th>{tr('Opens', 'Abre', 'Se abre', '解鎖')}</th><th></th></tr></thead><tbody>{pact_rows}</tbody></table></div>
<div class="two">
 <div class="box"><h3>{tr('Pacts by phase', 'Pactos por fase', 'Pactos por fase', '各階段契約')}</h3><p>{tr("Start: Fury, then <b>Fury + Grace</b>. With the soul: <b>Overload + Fury + Grace</b>. Danger 14 and up: <b>Overload + Vengeance + Grace</b>.", "Começo: Fury, depois <b>Fury + Grace</b>. Com a alma: <b>Overload + Fury + Grace</b>. Perigo 14 em diante: <b>Overload + Vengeance + Grace</b>.", "Inicio: Fury, luego <b>Fury + Grace</b>. Con el alma: <b>Overload + Fury + Grace</b>. Peligro 14 en adelante: <b>Overload + Vengeance + Grace</b>.", "開始：狂怒，之後<b>狂怒 + 恩典</b>。拿到靈魂後：<b>超載 + 狂怒 + 恩典</b>。危險度 14 以上：<b>超載 + 復仇 + 恩典</b>。")}</p></div>
 <div class="box"><h3>{tr('Pet', 'Pet', 'Mascota', '寵物')}</h3><p>{ico('pet_cookie_xmas')} <b>Christmas Cookie</b> {tr("(+15% skill healing): tame it with a Gift Box in the <b>Toy Factory</b> (Lutie, Danger 10). Never Fallen Bishop: its mark replaces the Lex Aeterna mark.", "(+15% de cura das skills): dome com uma Gift Box na <b>Toy Factory</b> (Lutie, Perigo 10). Nunca o Fallen Bishop: a marca dele substitui a do Lex Aeterna.", "(+15% de curación de habilidades): domestícalo con una Gift Box en la <b>Toy Factory</b> (Lutie, Peligro 10). Nunca Fallen Bishop: su marca reemplaza la de Lex Aeterna.", "（+15% 技能治療）：在<b>玩具工廠</b>（Lutie，危險度 10）用 Gift Box 馴服。不要用 Fallen Bishop：牠的標記會蓋掉 Lex Aeterna。")}</p></div>
</div>
<div class="two">
 <div class="box"><h3>{tr('Dishes (Klaws)', 'Pratos (Klaws)', 'Platos (Klaws)', '料理（Klaws）')}</h3>
 <p>{ico('dish_mastela_wine')} <b>Mastela Fruit Wine</b> {tr('(Byalan quest): heals +40%, buffs +25%.', '(quest de Byalan): curas +40%, buffs +25%.', '(misión de Byalan): curas +40%, buffs +25%.', '（Byalan 任務）：治療 +40%、增益 +25%。')}<br>
 {ico('dish_immortal_stew')} <b>Immortal Stew</b> {tr('(Glast Heim quest): more max HP with every kill.', '(quest de Glast Heim): mais HP máximo a cada monstro morto.', '(misión de Glast Heim): más vida máxima con cada monstruo derrotado.', '（Glast Heim 任務）：每擊殺一隻怪物，最大 HP 增加。')}<br>
 {ico('dish_lutie_pancake')} <b>Lutie Lady's Pancake</b> {tr('(Toy Factory quest): attack speed and basic damage: more Lex Aeterna marks.', '(quest da Toy Factory): velocidade de ataque e dano básico: mais marcas do Lex Aeterna.', '(misión de Toy Factory): velocidad de ataque y daño básico: más marcas de Lex Aeterna.', '（玩具工廠任務）：攻擊速度與普攻傷害：更多 Lex Aeterna 標記。')}<br>
 <span class="muted">{tr("Until you have them: Rice Cake (Prontera quest) helps you survive.", "Até ter todos: o Rice Cake (quest de Prontera) ajuda a sobreviver.", "Hasta tenerlos todos: el Rice Cake (misión de Prontera) ayuda a sobrevivir.", "在全部拿到之前：年糕（普隆德拉任務）有助於生存。")}</span></p></div>
 <div class="box"><h3>{ico('skill_meltdown', 'small')} Plagiarism: Meltdown</h3><p>{tr("Meltdown makes the monster take more damage from everything. Copy it once with a <b>Thief</b> (or Rogue / Assassin) run in <b>Juperos</b> (Schwarzwald, Danger 9) by defeating an <b>Archdam</b>, then set it as the shared skill (Album → Plagiarism → Every class). If you already did it for Champion, it is shared.",
   "O Meltdown faz o monstro receber mais dano de tudo. Copie uma vez com uma run de <b>Thief</b> (ou Rogue / Assassin) em <b>Juperos</b> (Schwarzwald, Perigo 9) derrotando um <b>Archdam</b>, e defina como skill compartilhada (Álbum → Plagiarism → Every class). Se já fez para o Champion, ela já está compartilhada.",
   "Meltdown hace que el monstruo reciba más daño de todo. Cópiala una vez con una partida de <b>Thief</b> (o Rogue / Assassin) en <b>Juperos</b> (Schwarzwald, Peligro 9) derrotando a un <b>Archdam</b>, y ponla como habilidad compartida (Álbum → Plagiarism → Every class). Si ya lo hiciste para Champion, ya está compartida.",
   "Meltdown 讓怪物承受所有傷害提高。用 <b>Thief</b>（或 Rogue / Assassin）在 <b>Juperos</b>（Schwarzwald，危險度 9）擊敗 <b>Archdam</b> 複製一次，再設為共享技能（卡冊 → 剽竊 → Every class）。如果已經為 Champion 做過，就已經共享了。")}</p></div>
</div>
</section>

<section id="{L}-s10"><h2>{n['s10']}{H['s10']}</h2><ul class="tips">
<li>{tr("<b>Survive to 40:00.</b> More time means more levels, and levels are your damage.", "<b>Sobreviva até 40:00.</b> Mais tempo é mais nível, e nível é o seu dano.", "<b>Sobrevive hasta 40:00.</b> Más tiempo es más nivel, y el nivel es tu daño.", "<b>撐到 40:00。</b>時間越長等級越高，等級就是你的傷害。")}</li>
<li>{tr("<b>The start of every run is the weak part.</b> Before the job change at level 20 you have no Magnus and no explosions. Play safe and kite until then.", "<b>O começo de toda run é a parte fraca.</b> Antes da troca de classe no nível 20 você não tem Magnus nem explosões. Jogue com calma e corra até lá.", "<b>El inicio de cada partida es la parte débil.</b> Antes del cambio de oficio en el nivel 20 no tienes Magnus ni explosiones. Juega con cuidado y corre hasta entonces.", "<b>每場的開局最弱。</b>20 級轉職前沒有 Magnus 也沒有爆炸，小心走位拉怪。")}</li>
<li>{tr("<b>Keep hitting the MVP.</b> Lex Aeterna marks come from your basic attack, and Vitata casts Heal when you are hit: stay close with Vengeance.", "<b>Continue batendo no MVP.</b> As marcas do Lex Aeterna vêm do ataque básico, e a Vitata lança Heal quando você apanha: fique perto com a Vengeance.", "<b>Sigue golpeando al MVP.</b> Las marcas de Lex Aeterna vienen de tu ataque básico, y Vitata lanza Heal al recibir golpes: quédate cerca con Vengeance.", "<b>持續攻擊 MVP。</b>Lex Aeterna 標記來自普攻，Vitata 受擊會施放治療：有復仇契約就貼近打。")}</li>
<li>{tr("<b>Every MVP is a Ymir Fragment</b> until your Rebirth, and every legendary you won't use is a coin. Nothing you find is wasted.", "<b>Todo MVP é um Fragmento de Ymir</b> até o seu Rebirth, e toda lendária que não vai usar é uma moeda. Nada do que você acha é desperdiçado.", "<b>Cada MVP es un Fragmento de Ymir</b> hasta tu Rebirth, y cada legendaria que no uses es una moneda. Nada de lo que encuentras se desperdicia.", "<b>轉生前每隻 MVP 都是一個尤米爾碎片</b>，用不到的傳說都是硬幣。撿到的東西都不浪費。")}</li>
<li>{tr("Climb one step at a time: when you win easily, go up. If you die early, farm the previous level for cards and refines.", "Suba um degrau por vez: quando vencer fácil, suba. Se morrer cedo, farme o nível anterior atrás de cartas e refino.", "Sube un escalón a la vez: cuando ganes fácil, sube. Si mueres pronto, farmea el nivel anterior por cartas y refinado.", "一階一階往上爬：輕鬆贏就往上；太早死就回前一級刷卡片與精煉。")}</li>
</ul></section>

<section id="{L}-s11"><h2>{n['s11']}{H['s11']}</h2>
<div class="box"><h3>{tr("After Hell 15", "Depois do Hell 15", "Después de Hell 15", "Hell 15 之後")}</h3><p>{tr("The <b>Endless Tower</b> gives more legendary slots (floors 20, 40, 60...). Then refine +10, gold Star Potential, wings, Agony with a bleed source and MVP cards: that is Mochi's full build in the advanced High Priest guide.",
   "O <b>Endless Tower</b> dá mais slots de lendária (andares 20, 40, 60...). Depois refino +10, Star Potential dourado, asas, Agony com uma fonte de sangramento e cartas de MVP: isso é a build completa do Mochi no guia avançado de High Priest.",
   "La <b>Endless Tower</b> da más ranuras de legendaria (pisos 20, 40, 60...). Luego refinado +10, Star Potential dorado, alas, Agony con una fuente de sangrado y cartas de MVP: esa es la build completa de Mochi en la guía avanzada de High Priest.",
   "<b>無盡之塔</b>可增加傳說欄位（20、40、60 層…）。之後精煉 +10、金色星之潛能、翅膀、搭配流血來源的痛苦契約與 MVP 卡：那就是進階 High Priest 攻略中 Mochi 的完整流派。")}</p></div>
<ul class="check">
<li>{tr("All 4 Prontera NPCs unlocked (Klaws, Nakurusa, Abstract, Altair)", "Os 4 NPCs de Prontera liberados (Klaws, Nakurusa, Abstract, Altair)", "Los 4 NPC de Prontera desbloqueados (Klaws, Nakurusa, Abstract, Altair)", "普隆德拉 4 個 NPC 都解鎖（Klaws、Nakurusa、Abstract、Altair）")}</li>
<li>{tr("Acolyte class level 30 + 4 Ymir Fragments, then Rebirth at the Valkyrie", "Nível de classe 30 no Acolyte + 4 Fragmentos de Ymir, depois Rebirth na Valkyrie", "Nivel de clase 30 en Acolyte + 4 Fragmentos de Ymir, luego Rebirth con la Valkyrie", "Acolyte 職業等級 30 + 4 個尤米爾碎片，然後找 Valkyrie 轉生")}</li>
<li>{tr("10 Legendary Coins saved, Soul of Quadrille bought from Altair", "10 Moedas lendárias guardadas, Soul of Quadrille comprada do Altair", "10 Monedas legendarias guardadas, Soul of Quadrille comprada a Altair", "存好 10 枚傳說硬幣，向 Altair 買 Quadrille 之魂")}</li>
<li>{tr("Meltdown copied (Thief in Juperos) and shared through Plagiarism", "Meltdown copiado (Thief em Juperos) e compartilhado pelo Plagiarism", "Meltdown copiado (Thief en Juperos) y compartido por Plagiarism", "已複製 Meltdown（Thief 在 Juperos）並透過剽竊共享")}</li>
<li>{tr("4 Mastering, 4 Clock, 8 Vitata, 4 Nine Tail, 4 Thief Bug; Resonant traits; purple all-stats Star Potential", "4 Mastering, 4 Clock, 8 Vitata, 4 Nine Tail, 4 Thief Bug; traits Resonant; Star Potential roxo de todos atributos", "4 Mastering, 4 Clock, 8 Vitata, 4 Nine Tail, 4 Thief Bug; traits Resonant; Star Potential morado de todos los atributos", "4 Mastering、4 Clock、8 Vitata、4 Nine Tail、4 Thief Bug；Resonant 特性；紫色全能力星之潛能")}</li>
<li>{tr("Aspersio and Mace Mastery at level 1; Magnus Exorcismus and the other Priest skills banished in phase 2", "Aspersio e Mace Mastery no nível 1; Magnus Exorcismus e as outras skills de Priest banidas na fase 2", "Aspersio y Mace Mastery a nivel 1; Magnus Exorcismus y las demás habilidades de Priest desterradas en la fase 2", "Aspersio 與 Mace Mastery 1 級；第 2 階段放逐 Magnus Exorcismus 等祭司技能")}</li>
<li>{tr("Pacts Overload + Vengeance + Grace, pet Christmas Cookie, dishes Wine + Stew + Pancake", "Pactos Overload + Vengeance + Grace, pet Christmas Cookie, pratos Wine + Stew + Pancake", "Pactos Overload + Vengeance + Grace, mascota Christmas Cookie, platos Wine + Stew + Pancake", "契約 超載 + 復仇 + 恩典，寵物 Christmas Cookie，料理 Wine + Stew + Pancake")}</li>
</ul>
<p class="next"><a href="../advanced/">{tr("High-Priest Quadrille: Heal Smite x Lex Aeterna (advanced)", "High-Priest Quadrille: Heal Smite x Lex Aeterna (avançado)", "High-Priest Quadrille: Heal Smite x Lex Aeterna (avanzado)", "High-Priest Quadrille：治療神擊 x Lex Aeterna（進階）")} &rarr;</a></p>
</section>"""
