"""Advanced guide: Quadrille Champion (Heal procs) for the Emperium Festival. EN / PT / ES / zh-TW.
Data comes from builds/model/heal_final.json (written by heal_opt / heal_finalize). Only what to equip and pick, no explanations."""
import json, os

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = json.load(open(os.path.join(M, "heal_final.json"), encoding="utf-8"))
NM = json.load(open(os.path.join(M, "heal_names.json"), encoding="utf-8"))


def T(en, pt, es, zh):
    return {"en": en, "pt": pt, "es": es, "zh": zh}


def ico(key, cls=""):
    return f'<i class="ico i-{key} {cls}"></i>'


def nm(kind, key):
    return NM.get(f"{kind}:{key}", {}).get("en", key.replace("_", " ").title())


SLOT = {"weapon": T("Weapon", "Arma", "Arma", "武器"), "shield": T("Shield", "Escudo", "Escudo", "盾牌"), "head": T("Head", "Cabeça", "Cabeza", "頭部"),
        "mid": T("Upper face", "Rosto (cima)", "Cara (arriba)", "臉上"), "low": T("Lower face", "Rosto (baixo)", "Cara (abajo)", "臉下"),
        "armor": T("Armor", "Armadura", "Armadura", "鎧甲"), "garment": T("Cape", "Capa", "Capa", "披肩"), "shoes": T("Shoes", "Sapatos", "Zapatos", "鞋子"),
        "acc1": T("Accessory", "Acessório", "Accesorio", "飾品"), "acc2": T("Accessory", "Acessório", "Accesorio", "飾品"),
        "wings": T("Wings", "Asas", "Alas", "翅膀"), "soul": T("Soul", "Alma", "Alma", "靈魂")}
LINE = {"stats": T("+7% all stats", "+7% todos os atributos", "+7% todos los atributos", "+7% 全能力"),
        "dmg": T("+10% damage", "+10% dano", "+10% daño", "+10% 傷害"), "boss": T("+15% vs bosses", "+15% contra chefes", "+15% contra jefes", "+15% 對頭目"),
        "basic": T("+24% basic attack", "+24% ataque básico", "+24% ataque básico", "+24% 普攻"), "proc": T("+24% proc damage", "+24% dano de procs", "+24% daño de procs", "+24% 觸發傷害"),
        "crit_dmg": T("+32% crit damage", "+32% dano crítico", "+32% daño crítico", "+32% 爆擊傷害"), "heal": T("+25% healing", "+25% cura", "+25% curación", "+25% 治療"),
        "haste": T("-12% cooldown", "-12% recarga", "-12% recarga", "-12% 冷卻")}
TRAIT = {"hunter": "Huntress", "resonant": "Resonant", "blessed": "Blessed", "echo": "Echo", "venom": "Venom", "serrated": "Serrated"}
SLOT_ORDER = ["weapon", "shield", "head", "mid", "low", "armor", "garment", "shoes", "acc1", "acc2", "wings", "soul"]
TOC = [("how", T("How it works", "Como funciona", "Cómo funciona", "運作方式")), ("gear", T("Gear", "Equipamento", "Equipo", "裝備")), ("cards", T("Album, pet and Plagiarism", "Álbum, pet e Plagiarism", "Álbum, mascota y Plagiarism", "卡冊、寵物與剽竊")),
       ("skills", T("Skills and stats", "Skills e atributos", "Habilidades y atributos", "技能與能力值")),
       ("priority", T("Upgrade priority", "Prioridade de upgrades", "Prioridad de mejoras", "強化優先順序")),
       ("run", T("During the run", "Durante a run", "Durante la partida", "遊戲中")),
       ("festival", T("Festival setup", "Setup do festival", "Preparación del festival", "祭典設定"))]


def piece(s, g, L):
    iid, cards, trait, lines, extra = g["id"], g.get("cards", []), g.get("trait"), g.get("lines", []), g.get("note", {})
    leg = g.get("legendary")
    spec = []
    if g.get("refine"): spec.append(f"+{g['refine']}")
    if g.get("grade"): spec.append(T("grade S", "grade S", "grado S", "S 級")[L])
    if leg: spec.append(T("Legendary", "Lendário", "Legendario", "傳說")[L])
    elif s not in ("low", "wings", "soul"): spec.append(T("Epic, 4 slots", "Épico, 4 slots", "Épico, 4 ranuras", "史詩 4 卡槽")[L])
    if s == "wings": spec = [T("Wings of Hel +10", "Wings of Hel +10", "Wings of Hel +10", "Wings of Hel +10")[L]]
    cs = {}
    for c in cards: cs[c] = cs.get(c, 0) + 1
    ctext = "".join(f'<span class="cd">{ico("card_" + c.replace("_card", ""), "cardic")}<b>{n}×</b> {nm("card", c)}</span>' for c, n in cs.items()) or "—"
    pot = ", ".join(LINE.get(k, {}).get(L, k) for k in lines) if lines else "—"
    tr = TRAIT.get(trait, "—") if trait else "—"
    return (f'<div class="g"><div class="gh">{ico("item_" + iid)}<div><div class="slot">{SLOT[s][L]}</div><div class="gn">{"Wings of Hel" if s == "wings" else nm("item", iid)}</div>'
            f'<div class="gs">{" · ".join(spec)}</div></div></div><div class="gc">{ctext}</div>'
            f'<div class="gt"><span>Trait</span> {tr} &nbsp; <span class="purple">Star Potential</span> {pot}</div></div>')


def body(L):
    tr = lambda en, pt, es, zh: {"en": en, "pt": pt, "es": es, "zh": zh}[L]
    H = {i: x[L] for i, x in TOC}
    toc = f'<nav class="toc" aria-label="Contents"><b>{tr("Contents", "Conteúdo", "Contenido", "目錄")}</b>' + "".join(f'<a href="#{L}-{i}">{x[L]}</a>' for i, x in TOC) + "</nav>"
    gear = "".join(piece(s, F["gear"][s], L) for s in SLOT_ORDER if s in F["gear"])
    album = " · ".join(f'{ico("card_" + c.replace("_card", ""), "cardic")} {nm("card", c)}' for c in F["album"])
    pacts = " · ".join(f'{ico("pact_" + p)} {nm("pact", p)}' for p in F["pacts"])
    dishes = " · ".join(f'{ico("dish_" + d)} {nm("dish", d)}' for d in F["dishes"])
    run_pacts = " · ".join(f'{ico("pact_" + p)} {nm("pact", p)}' for p in F["run_pacts"])
    run_dishes = " · ".join(f'{ico("dish_" + d)} {nm("dish", d)}' for d in F["run_dishes"])
    rows = "".join(f"<tr><td>{ico('skill_' + k)} <b>{nm('skill', k)}</b></td>" + "".join(f"<td class='n'>{F['levels'][str(lv)]['skills'].get(k, '—')}</td>" for lv in F["level_cols"]) + "</tr>"
                   for k in F["skill_order"])
    srows = "".join(f"<tr><td><b>{s.upper()}</b></td>" + "".join(f"<td class='n'>{F['levels'][str(lv)]['stats'][s]}</td>" for lv in F["level_cols"]) + "</tr>"
                    for s in F["stat_order"])
    head = "".join(f"<th>Nv {lv}</th>" for lv in F["level_cols"])
    prio = "".join(f"<tr><td class='n'>{i + 1}</td><td>{ico('skill_' + p['id']) if p['kind'] == 'skill' else ''} <b>{nm('skill', p['id']) if p['kind'] == 'skill' else p['id'].upper()}</b></td>"
                   f"<td class='n'>{p['limit'] or tr('no limit', 'sem limite', 'sin límite', '無上限')}</td><td class='n'>{tr('yes', 'sim', 'sí', '是') if p['limit'] else '—'}</td></tr>"
                   for i, p in enumerate(F["priority"]))
    bans = "".join(f'<span class="pill x">{b}</span>' for b in F["bans"])
    return f"""{toc}
<header class="hero">{ico('skill_heal', 'heroic')}<div><h1>{tr("Quadrille Champion: Heal Proc Build", "Quadrille Champion: Build de Heal por Procs", "Quadrille Champion: Build de Heal por Procs", "Quadrille Champion：治療觸發流派")}</h1>
<p>{tr("Single-target build for the Emperium Festival. Every Mastering proc casts Heal, and the Soul of Quadrille turns each Heal into a holy explosion.",
       "Build de alvo único para o Emperium Festival. Cada proc de Mastering lança Heal, e a Soul of Quadrille transforma cada Heal numa explosão sagrada.",
       "Build de objetivo único para el Emperium Festival. Cada proc de Mastering lanza Heal, y la Soul of Quadrille convierte cada Heal en una explosión sagrada.",
       "Emperium Festival 單體流派。每次 Mastering 觸發都會施放治療，Quadrille 之魂讓每次治療變成神聖爆炸。")}</p>
<p class="credit"><span class="credit-k">{tr("Build by", "Build por", "Build de", "流派作者")}</span><b>Phenom</b></p></div></header>

<section id="{L}-how"><h2>{H['how']}</h2>
<div class="flow">
  <div><b>1</b><span class="t">{tr("Many blows per swing", "Muitos golpes por ataque", "Muchos golpes por ataque", "每次揮擊多下攻擊")}</span>{tr("Each swing hits about 16 times: 2 normal blows plus one per Kathryne Keyron, Angeling and the wings. Every blow rolls your 5 Mastering Cards.", "Cada ataque acerta umas 16 vezes: 2 golpes normais e mais um por Kathryne Keyron, Angeling e asas. Cada golpe rola as suas 5 Mastering Cards.", "Cada ataque golpea unas 16 veces: 2 golpes normales y uno más por cada Kathryne Keyron, Angeling y las alas. Cada golpe tira tus 5 Mastering Cards.", "每次揮擊約 16 下：2 下普通攻擊，加上每張 Kathryne Keyron、Angeling 與翅膀各 1 下。每一下都會判定 5 張 Mastering 卡。")}</div>
  <div><b>2</b><span class="t">{tr("Mastering casts Heal", "Mastering lança Heal", "Mastering lanza Heal", "Mastering 施放治療")}</span>{tr("With high attack speed every blow casts Heal many times (up to 12 per card per blow). Heals inside 0.1 s are stored and come out together in the next one.", "Com velocidade de ataque alta, cada golpe lança Heal várias vezes (até 12 por carta por golpe). Os Heals dentro de 0,1 s ficam guardados e saem juntos no próximo.", "Con velocidad de ataque alta, cada golpe lanza Heal muchas veces (hasta 12 por carta por golpe). Los Heal dentro de 0,1 s se guardan y salen juntos en el siguiente.", "攻速夠高時，每一下會施放多次治療（每張卡每下最多 12 次）。0.1 秒內的治療會累積，在下一次一起放出。")}</div>
  <div><b>3</b><span class="t">{tr("Heal explodes", "O Heal explode", "El Heal explota", "治療爆炸")}</span>{tr("The Soul of Quadrille turns each Heal into a holy explosion on the Emperium. It grows with the Heal level, your healing bonus, your DEX and your character level.", "A Soul of Quadrille transforma cada Heal numa explosão sagrada no Emperium. Ela cresce com o nível do Heal, o bônus de cura, a sua DEX e o nível do personagem.", "La Soul of Quadrille convierte cada Heal en una explosión sagrada sobre el Emperium. Crece con el nivel de Heal, tu bono de curación, tu DEX y tu nivel de personaje.", "Quadrille 之魂讓每次治療在 Emperium 上變成神聖爆炸，威力隨治療等級、治療加成、DEX 與角色等級成長。")}</div>
  <div><b>4</b><span class="t">{tr("Multiply it", "Multiplique", "Multiplícalo", "層層加乘")}</span>{tr("Signum Crucis, Meltdown, Steel Body, Blessing, Vengeance and Overload all stack on every explosion.", "Signum Crucis, Meltdown, Steel Body, Blessing, Vengeance e Overload se somam em cada explosão.", "Signum Crucis, Meltdown, Steel Body, Blessing, Vengeance y Overload se acumulan en cada explosión.", "Signum Crucis、Meltdown、Steel Body、Blessing、復仇與超載都疊在每次爆炸上。")}</div>
</div>
<div class="two">
  <div class="box">{ico('skill_signum_crucis_x')} {tr("<b>Signum Crucis EX</b> makes the Emperium take far more damage. Needs Judgment of Asgard to evolve.", "<b>Signum Crucis EX</b> faz o Emperium receber muito mais dano. Precisa de Judgment of Asgard para evoluir.", "<b>Signum Crucis EX</b> hace que el Emperium reciba mucho más daño. Necesita Judgment of Asgard para evolucionar.", "<b>Signum Crucis EX</b> 讓 Emperium 承受大量額外傷害，需要 Judgment of Asgard 才能進化。")}</div>
  <div class="box">{ico('skill_meltdown')} {tr("<b>Meltdown</b> (Plagiarism): every blow melts the target, and it takes more damage from everything.", "<b>Meltdown</b> (Plagiarism): cada golpe derrete o alvo, e ele recebe mais dano de tudo.", "<b>Meltdown</b> (Plagiarism): cada golpe funde al objetivo y recibe más daño de todo.", "<b>Meltdown</b>（剽竊）：每一下都熔化目標，讓它承受所有傷害都增加。")}</div>
  <div class="box">{ico('skill_steel_body')} {tr("<b>Steel Body</b> makes everything your cards cast hit harder, and it lasts the whole fight.", "<b>Steel Body</b> faz tudo o que as cartas lançam bater mais forte, e dura a luta inteira.", "<b>Steel Body</b> hace que todo lo que lanzan tus cartas golpee más fuerte, y dura toda la pelea.", "<b>Steel Body</b> 讓卡片觸發的一切傷害更高，整場戰鬥都持續。")}</div>
  <div class="box">{ico('pact_vengeance')} {tr("<b>Vengeance</b>: the Emperium hurts you a little when you touch it. Each touch is +8% damage, up to +80%.", "<b>Vengeance</b>: o Emperium te machuca um pouco quando você encosta nele. Cada toque é +8% de dano, até +80%.", "<b>Vengeance</b>: el Emperium te daña un poco cuando lo tocas. Cada toque es +8% de daño, hasta +80%.", "<b>復仇</b>：貼著 Emperium 會被它輕微傷害，每次 +8% 傷害，最多 +80%。")}</div>
</div>
<div class="box y"><h3>{tr("The 3 golden rules", "As 3 regras de ouro", "Las 3 reglas de oro", "三大黃金法則")}</h3><ol style="margin:4px 0 0; padding-left:20px">
  <li>{tr("<b>DEX is your damage.</b> It powers the Heal explosion, Blessing, Meltdown and Signum at once. All spare points go there.", "<b>DEX é o seu dano.</b> Ela fortalece a explosão do Heal, o Blessing, o Meltdown e o Signum ao mesmo tempo. Todo ponto sobrando vai para ela.", "<b>La DEX es tu daño.</b> Potencia a la vez la explosión de Heal, Blessing, Meltdown y Signum. Todos los puntos sobrantes van ahí.", "<b>DEX 就是你的傷害。</b>同時強化治療爆炸、Blessing、Meltdown 與 Signum，多的點數全部放 DEX。")}</li>
  <li>{tr("<b>Attack speed only up to the cap.</b> Past 12 Heals per card per blow, more speed does nothing. More blows per swing (Kathryne Keyron, Angeling) still help.", "<b>Velocidade de ataque só até o teto.</b> Passando de 12 Heals por carta por golpe, mais velocidade não faz nada. Mais golpes por ataque (Kathryne Keyron, Angeling) continuam ajudando.", "<b>Velocidad de ataque solo hasta el tope.</b> Pasados 12 Heal por carta por golpe, más velocidad no hace nada. Más golpes por ataque (Kathryne Keyron, Angeling) siguen ayudando.", "<b>攻速只要到上限。</b>每張卡每下超過 12 次治療後，再快也沒用；每次揮擊多幾下（Kathryne Keyron、Angeling）仍然有效。")}</li>
  <li>{tr("<b>Every Emperium starts clean.</b> Signum, Meltdown and the Judgment marks must land again on each new one, so short cooldowns (Maya Cards) matter.", "<b>Cada Emperium começa limpo.</b> Signum, Meltdown e as marcas de Judgment precisam pegar de novo em cada um, então recarga curta (Maya Cards) importa.", "<b>Cada Emperium empieza limpio.</b> Signum, Meltdown y las marcas de Judgment deben aplicarse de nuevo en cada uno, así que la recarga corta (Maya Cards) importa.", "<b>每個 Emperium 都從零開始。</b>Signum、Meltdown 與審判印記每個新的都要重新上，所以冷卻要短（Maya 卡）。")}</li></ol></div>
</section>

<section id="{L}-gear"><h2>{H['gear']}</h2>
<p class="muted">{tr("Everything +10 and grade S where it can be. All Star Potential lines perfect.", "Tudo +10 e grade S onde der. Todas as linhas de Star Potential perfeitas.", "Todo +10 y grado S donde se pueda. Todas las líneas de Star Potential perfectas.", "能升的都 +10、S 級。星之潛能全部完美詞條。")}</p>
<div class="grid">{gear}</div></section>

<section id="{L}-cards"><h2>{H['cards']}</h2>
<div class="two">
  <div class="box"><h3>{tr("Album", "Álbum", "Álbum", "卡冊")}</h3>{album}</div>
  <div class="box"><h3>Pet</h3>{ico('pet_' + F['pet'])} {nm('pet', F['pet'])}</div>
  <div class="box"><h3>Plagiarism</h3>{ico('skill_' + F['plag'])} {nm('skill', F['plag'])}</div>
  <div class="box"><h3>{tr("Legendary slots", "Slots lendários", "Ranuras legendarias", "傳說欄位")}</h3>{F['legend_count']}/7</div>
</div></section>

<section id="{L}-skills"><h2>{H['skills']}</h2>
<p class="muted">{tr("Final levels at the end of the run.", "Níveis finais no fim da run.", "Niveles finales al terminar la partida.", "遊戲結束時的最終等級。")}</p>
<div class="tw"><table><thead><tr><th>Skill</th>{head}</tr></thead><tbody>{rows}</tbody></table></div>
<div class="tw"><table><thead><tr><th>{tr("Stat (total)", "Atributo (total)", "Atributo (total)", "能力值（總計）")}</th>{head}</tr></thead><tbody>{srows}</tbody></table></div>
</section>

<section id="{L}-priority"><h2>{H['priority']}</h2>
<div class="box y">{tr('Turn on "Skills and evolutions first".', 'Ligue "Skills and evolutions first".', 'Activa "Skills and evolutions first".', '開啟「Skills and evolutions first」。')}</div>
<div class="two prio">
  <div><h3>{tr("Upgrade priority", "Prioridade de upgrades", "Prioridad de mejoras", "強化優先順序")}</h3>
  <div class="tw"><table><thead><tr><th>#</th><th>{tr("Upgrade", "Upgrade", "Mejora", "強化")}</th><th>{tr("Level limit", "Limite", "Límite", "上限")}</th><th>{tr("Banish at limit", "Banir no limite", "Desterrar al límite", "達上限放逐")}</th></tr></thead><tbody>{prio}</tbody></table></div></div>
  <div><h3>{tr("Banish (Holy Water)", "Banir (Holy Water)", "Desterrar (Holy Water)", "放逐（聖水）")}</h3><div class="pills">{bans}</div>
  <div class="box y" style="margin-top:10px">{ico('skill_heal', 'small')} <b>{tr("Favourite", "Favorito", "Favorito", "最愛")}: Heal</b></div></div>
</div>
</section>

<section id="{L}-run"><h2>{H['run']}</h2>
<div class="two">
  <div class="box"><h3>{tr("Run pacts", "Pactos da run", "Pactos de la partida", "遊戲契約")}</h3>{run_pacts}</div>
  <div class="box"><h3>{tr("Run dishes", "Pratos da run", "Platos de la partida", "遊戲料理")}</h3>{run_dishes}</div>
</div>
<div class="tw"><table><tbody>
  <tr><td><span class="dot ok"></span><b>Freyja</b></td><td>{tr("take", "pegue", "toma", "拿")}</td></tr>
  <tr><td><span class="dot mid"></span><b>Valkyrie, Yggdrasil</b></td><td>{tr("only if you need HP / lives", "só se precisar de HP / vidas", "solo si necesitas HP / vidas", "需要血量／命數時才拿")}</td></tr>
  <tr><td><span class="dot bad"></span><b>Odin, Thor, Niflheim, Loki, Emperium</b></td><td>{tr("skip", "pule", "sáltalo", "跳過")}</td></tr>
</tbody></table></div>
<ul class="tips">
  <li>{tr("Hel route: every Corrupt Chest (Hel Mark) and every Niflheim raid (Hel's Pact).", "Rota de Hel: todo Corrupt Chest (Hel Mark) e toda raid de Niflheim (Hel's Pact).", "Ruta de Hel: cada Corrupt Chest (Hel Mark) y cada incursión de Niflheim (Hel's Pact).", "Hel 路線：每個腐化寶箱（Hel 印記）與每場尼芙爾海姆襲擊（Hel 契約）。")}</li>
  <li>{tr("Survive to 40:00 and save the build at the end.", "Sobreviva até 40:00 e salve a build no fim.", "Sobrevive hasta 40:00 y guarda la build al final.", "撐到 40:00，結束時儲存配置。")}</li>
</ul>
<p class="foot">Midgard Survivors 0.2.8.</p>
</section>

<section id="{L}-festival"><h2>{H['festival']}</h2>
<div class="two">
  <div class="box y"><h3>{tr("Pacts", "Pactos", "Pactos", "契約")}</h3>{pacts}</div>
  <div class="box y"><h3>{tr("Dishes", "Pratos", "Platos", "料理")}</h3>{dishes}</div>
</div>
<ul class="check">
  <li>{tr("<b>Death Sentence (Doom) on.</b>", "<b>Death Sentence (Doom) ligado.</b>", "<b>Death Sentence (Doom) activado.</b>", "<b>開啟 Death Sentence (Doom)。</b>")}</li>
  <li>{tr("<b>Stand touching the Emperium</b> the whole 60 s.", "<b>Fique encostado no Emperium</b> os 60 s inteiros.", "<b>Quédate pegado al Emperium</b> los 60 s.", "<b>整整 60 秒都貼著 Emperium。</b>")}</li>
  <li>{tr("Pet", "Pet", "Mascota", "寵物")}: {ico('pet_' + F['pet'])} <b>{nm('pet', F['pet'])}</b></li>
</ul></section>"""
