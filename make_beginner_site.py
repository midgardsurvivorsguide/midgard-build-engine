"""Beginner Kagerou/Oboro guide (EN/PT/ES/zh-TW): from a new account to Hell 15 without MVP cards, purple Star Potential at most."""
import json, html, os, collections, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bleed_model import G

M = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(M, "..", "beginner-site", "index.html")
IC = json.load(open(os.path.join(M, "beginner_icons.json")))
NM = json.load(open(os.path.join(M, "beginner_names.json"), encoding="utf-8"))
KITS = json.load(open(os.path.join(M, "beginner_kits_t2.json")))
LANGS = ["en", "pt", "es", "zh"]
LOC = {"en": "en", "pt": "pt", "es": "es", "zh": "zh_TW"}


def ico(key, cls=""):
    return f'<i class="ico i-{key} {cls}"></i>' if key in IC else ""


def eng(kind_id):
    return NM[kind_id]["en"] if kind_id in NM else kind_id


def loc(kind_id, lang):
    """English name plus the in-game name of this language when it differs (community uses English names)."""
    e = eng(kind_id); l = NM.get(kind_id, {}).get(LOC[lang], e)
    return e if lang == "en" or l == e else f"{e} <span class='alt'>({html.escape(l)})</span>"


def official(kind_id, lang):
    return NM.get(kind_id, {}).get(LOC[lang], eng(kind_id))


# ---------------------------------------------------------------- text
T = {
    "title": {"en": "Kagerou / Oboro: Beginner Guide to Hell 15", "pt": "Kagerou / Oboro: Guia do Iniciante até o Hell 15",
              "es": "Kagerou / Oboro: Guía de principiante hasta Hell 15", "zh": "Kagerou / Oboro：新手到 Hell 15 攻略"},
    "sub": {"en": "From your very first run to Hell 15. No MVP cards, Star Potential up to purple (Epic). Midgard Survivors 0.2.8.",
            "pt": "Da sua primeira run até o Hell 15. Sem cartas de MVP, Star Potential até roxo (Epic). Midgard Survivors 0.2.8.",
            "es": "Desde tu primera partida hasta Hell 15. Sin cartas de MVP, Star Potential hasta morado (Epic). Midgard Survivors 0.2.8.",
            "zh": "從第一場遊戲到 Hell 15。不用 MVP 卡片，星之潛能最多紫色（史詩）。Midgard Survivors 0.2.8。"},
    "toc": {"en": "In this guide", "pt": "Neste guia", "es": "En esta guía", "zh": "本攻略內容"},
    "s1": {"en": "1. How a run works", "pt": "1. Como funciona uma run", "es": "1. Cómo funciona una partida", "zh": "1. 一場遊戲怎麼玩"},
    "s2": {"en": "2. Prontera: not every NPC is open yet", "pt": "2. Prontera: nem todo NPC vem liberado", "es": "2. Prontera: no todos los NPC están abiertos",
           "zh": "2. 普隆德拉：不是所有 NPC 一開始都能用"},
    "s3": {"en": "3. Do every quest", "pt": "3. Faça todas as quests", "es": "3. Haz todas las misiones", "zh": "3. 把每個任務都做完"},
    "s4": {"en": "4. Maps, Danger and Hell", "pt": "4. Mapas, Perigo e Hell", "es": "4. Mapas, Peligro y Hell", "zh": "4. 地圖、危險度與 Hell"},
    "s5": {"en": "5. Becoming Kagerou / Oboro", "pt": "5. Virando Kagerou / Oboro", "es": "5. Convertirte en Kagerou / Oboro", "zh": "5. 轉職成 Kagerou / Oboro"},
    "s6": {"en": "6. Level-ups: skills and stats", "pt": "6. Level-ups: skills e atributos", "es": "6. Subidas de nivel: habilidades y atributos",
           "zh": "6. 升級：技能與能力值"},
    "s7": {"en": "7. Gear, step by step", "pt": "7. Equipamento, passo a passo", "es": "7. Equipo, paso a paso", "zh": "7. 裝備，一步一步來"},
    "s8": {"en": "8. Pacts, pet and dishes", "pt": "8. Pactos, pet e pratos", "es": "8. Pactos, mascota y platos", "zh": "8. 契約、寵物與料理"},
    "s9": {"en": "9. Climbing to Hell 15", "pt": "9. Subindo até o Hell 15", "es": "9. Subiendo hasta Hell 15", "zh": "9. 爬到 Hell 15"},
    "s10": {"en": "10. Later upgrades (optional)", "pt": "10. Upgrades para depois (opcional)", "es": "10. Mejoras para después (opcional)",
            "zh": "10. 之後的升級（選擇性）"},
    "s11": {"en": "11. Checklist", "pt": "11. Checklist", "es": "11. Lista final", "zh": "11. 檢查清單"},
}

RUN = {
    "en": ["You only <b>move</b>. Your character attacks by itself.",
           "Monsters give <b>EXP</b>. Every level-up you <b>pick one upgrade</b>: a new skill, a skill level or a stat.",
           "A run lasts up to <b>40:00</b>. The map's <b>MVP</b> (a big boss) shows up during the run. <b>Beating the MVP clears the map.</b>",
           "Chests drop gear. Their rank goes up every <b>3 minutes</b> of the run, so later chests are better.",
           "When you beat the MVP you may take <b>3 items to the Kafra Storage</b>. That is how you keep gear forever.",
           "You start as <b>Ninja</b>. At <b>level 20</b> of a run you change job: <b>Kagerou</b> (male) or <b>Oboro</b> (female). They play the same."],
    "pt": ["Você só <b>anda</b>. O personagem ataca sozinho.",
           "Os monstros dão <b>EXP</b>. A cada level-up você <b>escolhe uma melhoria</b>: skill nova, nível de skill ou atributo.",
           "Uma run dura até <b>40:00</b>. O <b>MVP</b> do mapa (um chefão) aparece durante a run. <b>Vencer o MVP limpa o mapa.</b>",
           "Baús soltam equipamento. A raridade sobe a cada <b>3 minutos</b> de run, então os baús do fim são melhores.",
           "Ao vencer o MVP você pode levar <b>3 itens para o Kafra Storage</b>. É assim que você guarda equipamento para sempre.",
           "Você começa de <b>Ninja</b>. No <b>nível 20</b> da run troca de classe: <b>Kagerou</b> (masculino) ou <b>Oboro</b> (feminino). Os dois jogam igual."],
    "es": ["Solo te <b>mueves</b>. Tu personaje ataca solo.",
           "Los monstruos dan <b>EXP</b>. En cada subida de nivel <b>eliges una mejora</b>: habilidad nueva, nivel de habilidad o atributo.",
           "Una partida dura hasta <b>40:00</b>. El <b>MVP</b> del mapa (un jefe grande) aparece durante la partida. <b>Vencer al MVP completa el mapa.</b>",
           "Los cofres sueltan equipo. Su rango sube cada <b>3 minutos</b> de partida, así que los cofres del final son mejores.",
           "Al vencer al MVP puedes llevar <b>3 objetos al Kafra Storage</b>. Así guardas equipo para siempre.",
           "Empiezas como <b>Ninja</b>. En el <b>nivel 20</b> de la partida cambias de oficio: <b>Kagerou</b> (hombre) u <b>Oboro</b> (mujer). Se juegan igual."],
    "zh": ["你只需要<b>移動</b>，角色會自動攻擊。",
           "怪物給<b>經驗值</b>。每次升級<b>選一個強化</b>：新技能、技能等級或能力值。",
           "一場最多 <b>40:00</b>。地圖的 <b>MVP</b>（大魔王）會在遊戲中出現。<b>打倒 MVP 就算通關該地圖。</b>",
           "寶箱會掉裝備。每過 <b>3 分鐘</b>寶箱等級提升，越後面的寶箱越好。",
           "打倒 MVP 後可以帶 <b>3 件物品到卡普拉倉庫</b>，這樣裝備才會永久保留。",
           "你從 <b>Ninja</b> 開始。在遊戲中的<b>等級 20</b> 轉職：<b>Kagerou</b>（男）或 <b>Oboro</b>（女），玩法相同。"],
}

NPCS = [  # id, portrait, name, title key (es), locked-by quest stage, role text
    ("kafra", "npc_kafra", "Kafra Employee", "Mejoras y almacén", None,
     {"en": "Upgrades and your storage (the gear you keep).", "pt": "Melhorias e o seu storage (o equipamento que você guarda).",
      "es": "Mejoras y tu almacén (el equipo que guardas).", "zh": "強化與倉庫（你保留的裝備）。"}),
    ("pacts", "npc_weapon_master", "Gray", "Maestro de armas", None,
     {"en": "Pacts. Each pact opens when you beat a Danger level.", "pt": "Pactos. Cada pacto abre quando você vence um nível de Perigo.",
      "es": "Pactos. Cada pacto se abre al vencer un nivel de Peligro.", "zh": "契約。每個契約在打贏特定危險度後解鎖。"}),
    ("sage", "npc_sage", "Chingue", "Sabio de Juno", None,
     {"en": "Sage of Juno: game knowledge and extras.", "pt": "Sábio de Juno: conhecimento do jogo e extras.", "es": "Sabio de Juno: conocimiento del juego y extras.",
      "zh": "朱諾賢者：遊戲知識與額外功能。"}),
    ("rebirth", "npc_valkyrie", "Valkyrie", "Renacimiento", None,
     {"en": "Rebirth. Ninja has no job Rebirth, so you can skip her at first.", "pt": "Renascimento. Ninja não tem Rebirth de classe, então pode ignorar no começo.",
      "es": "Renacimiento. El Ninja no tiene Rebirth de oficio, puedes ignorarla al principio.", "zh": "轉生。Ninja 沒有職業轉生，一開始可以先跳過。"}),
    ("teleport", "npc_teleporter", "nearQ", "Teletransportador", None,
     {"en": "Teleporter: picks the map for your next run.", "pt": "Teleporte: escolhe o mapa da próxima run.", "es": "Teletransportador: eliges el mapa de la próxima partida.",
      "zh": "傳送員：選擇下一場的地圖。"}),
    ("chef", "npc_chef", "Klaws", "Chef", "prontera",
     {"en": "Dishes: buffs that come with you on every run. 1 dish at first, up to 3 (1M and 3M zeny).",
      "pt": "Pratos: buffs que vão com você em toda run. 1 prato no começo, até 3 (1M e 3M de zeny).",
      "es": "Platos: mejoras que van contigo en cada partida. 1 plato al principio, hasta 3 (1M y 3M de zeny).",
      "zh": "料理：每場都會帶著的增益。一開始 1 道，最多 3 道（1M 與 3M 金錢）。"}),
    ("refiner", "npc_refiner", "Nakurusa", "Refinador", "payon",
     {"en": "Refine (+1 to +10), grade, and the weapon element (set both daggers to <b>Wind</b>).",
      "pt": "Refino (+1 a +10), grade e elemento da arma (coloque as duas adagas em <b>Vento</b>).",
      "es": "Refinado (+1 a +10), grado y elemento del arma (pon las dos dagas en <b>Viento</b>).",
      "zh": "精煉（+1 到 +10）、等級與武器屬性（兩把短劍都設成<b>風</b>）。"}),
    ("socket", "npc_socket", "Abstract", "Engarzador", "orc_dun",
     {"en": "Opens card slots on your kept gear.", "pt": "Abre slots de carta no equipamento guardado.", "es": "Abre ranuras de carta en tu equipo guardado.",
      "zh": "在保留的裝備上開卡槽。"}),
    ("star_smith", "npc_star_smith", "Altair", "Emperador Estelar", "ra_san",
     {"en": "Star Potential: up to 3 extra lines on each piece (blue Rare, purple Epic, gold Legendary).",
      "pt": "Star Potential: até 3 linhas extras em cada peça (azul Rare, roxo Epic, dourado Legendary).",
      "es": "Star Potential: hasta 3 líneas extra en cada pieza (azul Rare, morado Epic, dorado Legendary).",
      "zh": "星之潛能：每件裝備最多 3 條額外詞條（藍色稀有、紫色史詩、金色傳說）。"}),
]

REGIONS = [("prontera", 1), ("payon", 2), ("alberta", 3), ("morroc", 4), ("geffen", 5), ("aldebaran", 6), ("glast", 7), ("nameless", 8),
           ("schwarzwald", 9), ("lutie", 10), ("hugel", 11), ("rachel", 12), ("veins", 13)]


def reward_text(rw, lang):
    out = []
    if rw.get("unlock"):
        npc = {"chef": ("npc_chef", "Klaws"), "refiner": ("npc_refiner", "Nakurusa"), "socket": ("npc_socket", "Abstract"),
               "star_smith": ("npc_star_smith", "Altair")}[rw["unlock"]]
        word = {"en": "unlocks", "pt": "libera", "es": "desbloquea", "zh": "解鎖"}[lang]
        out.append(f"<b class='key'>{word} {npc[1]}</b>")
    if rw.get("recipe"):
        r = rw["recipe"]; word = {"en": "recipe", "pt": "receita", "es": "receta", "zh": "食譜"}[lang]
        out.append(f"{ico('dish_' + r)}{word}: {eng('dish:' + r) if ('dish:' + r) in NM else G['RECIPES'][r]['name']}")
    if rw.get("pet"):
        word = {"en": "pet", "pt": "pet", "es": "mascota", "zh": "寵物"}[lang]
        out.append(f"{word}: {G['MONSTERS'][rw['pet']]['name']}")
    if rw.get("card"):
        c = rw["card"]
        out.append(f"{ico('card_' + c.replace('_card', ''), 'cardic')}{G['CARDS'][c]['name']}")
    return " · ".join(out)


def quest_rows(lang):
    rows = []
    reg = G_REG = __import__("bleed_model").G  # noqa
    REG = {"prontera": ["prontera", "culvert"], "payon": ["payon", "pay_cave"], "alberta": ["byalan", "turtle"], "morroc": ["pyramid", "anthell"],
           "geffen": ["orc", "orc_dun"], "aldebaran": ["mjolnir", "clock_tower"], "glast": ["glast", "niflheim"], "nameless": ["nameless", "abbey"],
           "schwarzwald": ["juperos", "biolab"], "lutie": ["toy_factory"], "hugel": ["thanatos"], "rachel": ["ice_dun", "ra_san"], "veins": ["thor"]}
    dn = {"en": "Danger", "pt": "Perigo", "es": "Peligro", "zh": "危險度"}[lang]
    for rid, md in REGIONS:
        for st in REG[rid]:
            q = G["QUESTS"].get(st)
            if not q: continue
            star = " star" if (q.get("reward") or {}).get("unlock") else ""
            rows.append(f"<tr class='{star}'><td class='n'>{dn} {md}</td><td><b>{eng('stage:' + st)}</b></td><td>{html.escape(official('quest:' + st, lang))}</td>"
                        f"<td>{reward_text(q.get('reward') or {}, lang)}</td></tr>")
    return "".join(rows)


POT = {"stats": {"en": "+4% all stats", "pt": "+4% todos atributos", "es": "+4% todos los atributos", "zh": "+4% 全能力"},
       "dot": {"en": "+20% bleed power", "pt": "+20% poder de sangramento", "es": "+20% poder de sangrado", "zh": "+20% 流血威力"},
       "boss": {"en": "+10% vs bosses", "pt": "+10% contra chefes", "es": "+10% contra jefes", "zh": "+10% 對頭目"},
       "crit_dmg": {"en": "+20% crit damage", "pt": "+20% dano crítico", "es": "+20% daño crítico", "zh": "+20% 爆擊傷害"}}
TRAIT = {"serrated": "Serrated", "hunter": "Huntress", None: "—"}
SLOTN = {"weapon": {"en": "Weapon", "pt": "Arma", "es": "Arma", "zh": "武器"}, "offhand": {"en": "Left hand", "pt": "Mão esquerda", "es": "Mano izquierda", "zh": "左手"},
         "head": {"en": "Head", "pt": "Cabeça", "es": "Cabeza", "zh": "頭部"}, "mid": {"en": "Upper face", "pt": "Rosto (cima)", "es": "Cara (arriba)", "zh": "臉上"},
         "low": {"en": "Lower face", "pt": "Rosto (baixo)", "es": "Cara (abajo)", "zh": "臉下"}, "armor": {"en": "Armor", "pt": "Armadura", "es": "Armadura", "zh": "鎧甲"},
         "garment": {"en": "Cape", "pt": "Capa", "es": "Capa", "zh": "披肩"}, "shoes": {"en": "Shoes", "pt": "Sapatos", "es": "Zapatos", "zh": "鞋子"},
         "acc1": {"en": "Accessory", "pt": "Acessório", "es": "Accesorio", "zh": "飾品"}, "acc2": {"en": "Accessory", "pt": "Acessório", "es": "Accesorio", "zh": "飾品"}}


def kit_cards(kit, lang):
    out = ""
    for slot, (it, cards, trait, pot) in kit["gear"].items():
        cc = collections.Counter(cards)
        chips = "".join(f"<span class='cd'>{ico('card_' + c.replace('_card', ''), 'cardic')}{n}× {G['CARDS'][c]['name'].replace(' Card', '')}</span>" for c, n in cc.items()) \
            or {"en": "<span class='muted'>no cards yet</span>", "pt": "<span class='muted'>sem cartas ainda</span>",
                "es": "<span class='muted'>sin cartas aún</span>", "zh": "<span class='muted'>暫時沒有卡片</span>"}[lang]
        pc = collections.Counter(pot)
        pots = " · ".join(f"{n}× {POT[k][lang]}" for k, n in pc.items())
        out += (f"<div class='g'><div class='gh'>{ico('item_' + it, 'big')}<div><div class='slot'>{SLOTN[slot][lang]}</div><b>{eng('item:' + it)}</b></div></div>"
                f"<div class='gc'>{chips}</div><div class='gt'><span>Trait</span> {TRAIT[trait]} &nbsp; <span class='purple'>Star Potential</span> {pots}</div></div>")
    return out


CARD_WHERE = [("argiope", "anthell", "Morroc · Danger 4"), ("vitata", "anthell", "Morroc · Danger 4"), ("skel_soldier", "pay_cave", "Payon · Danger 2"),
              ("nine_tail", "pay_cave", "Payon · Danger 2"), ("kukre", "byalan", "Alberta · Danger 3"), ("isis", "pyramid", "Morroc · Danger 4"),
              ("tarou", "culvert", "Prontera · Danger 1"), ("high_orc", "orc_dun", "Geffen · Danger 5"), ("katrinn", "biolab", "Schwarzwald · Danger 9"),
              ("angeling", "nameless", "quest · Danger 8"), ("retribution", "thanatos", "Hugel · Danger 11")]


def page(lang):
    t = lambda k: T[k][lang]
    L = lang
    pd = lambda en, pt, es, zh: {"en": en, "pt": pt, "es": es, "zh": zh}[L]
    npc_cards = ""
    for nid, por, name, title_es, stage, role in NPCS:
        title = NM.get("text:" + title_es, {}).get(LOC[L], title_es)
        if stage:
            lock = pd("Locked: quest in", "Trancado: quest em", "Bloqueado: misión en", "鎖定：任務在") + f" <b>{eng('stage:' + stage)}</b>"
            badge = f"<div class='lock'>{lock}</div>"
        else:
            badge = f"<div class='open'>{pd('Open from the start', 'Aberto desde o começo', 'Abierto desde el inicio', '一開始就開放')}</div>"
        npc_cards += f"<div class='npc'>{ico(por, 'portrait')}<div><b>{name}</b><div class='muted'>{html.escape(title)}</div>{badge}<p>{role[L]}</p></div></div>"

    pact_rows = ""
    for p, d, note in [("grace", 2, pd("Heals and barriers +40%. Your survival pact.", "Curas e barreiras +40%. O pacto de sobreviver.",
                                         "Curas y barreras +40%. Tu pacto para sobrevivir.", "治療與護盾 +40%，生存用契約。")),
                       ("frenzy", 0, pd("+40% attack speed. Good until Agony opens.", "+40% de velocidade de ataque. Bom até abrir o Agony.",
                                        "+40% de velocidad de ataque. Bueno hasta que se abre Agony.", "+40% 攻擊速度，在苦痛契約解鎖前很好用。")),
                       ("blood", 4, pd("Your basic attack bleeds 30% of the time, bleeds +60%. <b>The core of the build.</b>",
                                       "Seu ataque básico sangra 30% das vezes, sangramento +60%. <b>O coração da build.</b>",
                                       "Tu ataque básico sangra el 30% de las veces, sangrado +60%. <b>El corazón de la build.</b>",
                                       "普攻 30% 機率流血，流血傷害 +60%。<b>這個流派的核心。</b>")),
                       ("agony", 15, pd("+12% damage per affliction on the target (poison, bleed, burn): up to ×1.36. Replaces Fury.",
                                        "+12% de dano por mal no alvo (veneno, sangramento, queimadura): até ×1,36. Substitui o Fury.",
                                        "+12% de daño por cada mal del objetivo (veneno, sangrado, quemadura): hasta ×1,36. Reemplaza a Fury.",
                                        "目標每有一種異常（中毒、流血、燃燒）傷害 +12%，最多 ×1.36。取代狂怒契約。"))]:
        when = pd("from the start", "desde o começo", "desde el inicio", "一開始") if d == 0 else pd(f"beat Danger {d}", f"vença o Perigo {d}", f"vence Peligro {d}", f"打贏危險度 {d}")
        pact_rows += f"<tr><td>{ico('pact_' + p)} {loc('pact:' + p, L)}</td><td class='n'>{when}</td><td>{note}</td></tr>"

    early, final = KITS["early"], KITS["hell15"]
    lvl = final["lv"]; run = final["run"]
    card_rows = "".join(f"<tr><td>{ico('card_' + c, 'cardic')} {G['CARDS'][c + '_card']['name']}</td><td>{eng('stage:' + st)}</td><td class='muted'>{w}</td></tr>"
                        for c, st, w in CARD_WHERE)
    banish = "".join(f"<span class='pill x'>{ico('skill_' + s, 'small')}{eng('skill:' + s)}</span>" for s in
                     ["throw_shuriken", "throw_huuma", "flaming_petals", "shuriken_training", "kunai_explosion", "kunai_splash", "cross_slash",
                      "killing_strike", "exploding_dragon", "huuma_storm", "meikyou_shisui"]) + "<span class='pill x'>STR</span><span class='pill x'>INT</span>"

    def skill_row(k, target, why):
        return f"<tr><td>{ico('skill_' + k)} <b>{eng('skill:' + k)}</b></td><td class='n'>{target}</td><td>{why}</td></tr>"
    skills = "".join([
        skill_row("left_hand_mastery", pd("no limit (main)", "sem limite (principal)", "sin límite (principal)", "無上限（主力）"),
                  pd("Bigger bleed bursts, a stronger left dagger, more double hits. Everything left over goes here.",
                     "Explosões de sangramento maiores, adaga esquerda mais forte, mais golpes duplos. Tudo que sobrar vai aqui.",
                     "Estallidos de sangrado más grandes, daga izquierda más fuerte, más golpes dobles. Todo lo que sobre va aquí.",
                     "更大的流血爆發、更強的左手短劍、更多連擊。剩下的點數都放這裡。")),
        skill_row("ninja_aura", "~150", pd("Free STR and INT. STR is your damage.", "STR e INT de graça. STR é o seu dano.", "STR e INT gratis. La STR es tu daño.", "免費 STR 與 INT，STR 就是你的傷害。")),
        skill_row("mirror_image", "~140", pd("Shadows copy every hit. After ~145 it slows down: stop there.", "Sombras copiam cada golpe. Depois de ~145 rende pouco: pare aí.",
                                              "Las sombras copian cada golpe. Después de ~145 rinde poco: para ahí.", "影子複製每一下攻擊。~145 之後效益變低，停在這裡。")),
        skill_row("signum_crucis", "~140", pd("The target takes much more damage (once you have copied it, see section 5).", "O alvo recebe muito mais dano (depois de copiar, veja a seção 5).", "El objetivo recibe mucho más daño (cuando la hayas copiado, ver sección 5).", "目標承受更多傷害（複製後，見第 5 節）。")),
        skill_row("first_aid", "4", pd("Heals you during the run.", "Cura você durante a run.", "Te cura durante la partida.", "遊戲中治療你。")),
        skill_row("cicada_skin_shed", "3", pd("Dodges a hit every few seconds.", "Desvia de um golpe a cada poucos segundos.", "Esquiva un golpe cada pocos segundos.", "每隔幾秒閃避一次攻擊。")),
        skill_row("right_hand_mastery", "1", pd("+10% bleed chance at level 1. How many levels you need depends on your Beelzebub cards (table below).", "+10% de chance de sangrar no nível 1. Quantos níveis você precisa depende das suas cartas Beelzebub (tabela abaixo).", "+10% de probabilidad de sangrado en nivel 1. Cuántos niveles necesitas depende de tus cartas Beelzebub (tabla abajo).", "1 級 +10% 流血機率。需要幾級取決於你的 Beelzebub 卡（見下表）。")),
    ])
    ek = early["lv"]; er = early["run"]

    return f"""
<header class="hero">{ico('skill_left_hand_mastery', 'heroic')}<div><h1>{t('title')}</h1><p>{t('sub')}</p></div></header>

<nav class="toc"><b>{t('toc')}</b>{''.join(f'<a href="#{L}-s{i}">{t("s" + str(i))}</a>' for i in range(1, 12))}</nav>
{__import__('beginner_video').video_block('kagerou', L)}


<section id="{L}-s1"><h2>{t('s1')}</h2><ol class="steps">{''.join(f'<li>{x}</li>' for x in RUN[L])}</ol></section>

<section id="{L}-s2"><h2>{t('s2')}</h2>
<p>{pd("Prontera is your town between runs. Four NPCs start <b>locked</b>: you free each one by finishing the quest on a map. Until then their spot is empty.",
       "Prontera é a sua cidade entre as runs. Quatro NPCs começam <b>trancados</b>: você libera cada um terminando a quest de um mapa. Até lá, o lugar deles fica vazio.",
       "Prontera es tu ciudad entre partidas. Cuatro NPC empiezan <b>bloqueados</b>: liberas a cada uno terminando la misión de un mapa. Hasta entonces su lugar está vacío.",
       "普隆德拉是你在各場遊戲之間的城鎮。有四個 NPC 一開始是<b>鎖住的</b>：在對應地圖完成任務才能解救他們。")}</p>
<div class="npcs">{npc_cards}</div></section>

<section id="{L}-s3"><h2>{t('s3')}</h2>
<p>{pd("Every map has one quest. It shows up <b>1 minute into the run</b>: follow the arrow, talk to the NPC and do what they ask (defend, escort, hunt or a ritual). Do all of them: they give NPCs, <b>recipes</b> for dishes, <b>pets</b> and <b>cards</b>. The rows marked ★ unlock a Prontera NPC: do those first.",
       "Cada mapa tem uma quest. Ela aparece <b>1 minuto depois do começo da run</b>: siga a seta, fale com o NPC e faça o que ele pede (defender, escoltar, caçar ou ritual). Faça todas: elas dão NPCs, <b>receitas</b> de pratos, <b>pets</b> e <b>cartas</b>. As linhas com ★ liberam um NPC de Prontera: faça essas primeiro.",
       "Cada mapa tiene una misión. Aparece <b>1 minuto después de empezar la partida</b>: sigue la flecha, habla con el NPC y haz lo que pide (defender, escoltar, cazar o ritual). Hazlas todas: dan NPC, <b>recetas</b> de platos, <b>mascotas</b> y <b>cartas</b>. Las filas con ★ desbloquean un NPC de Prontera: hazlas primero.",
       "每張地圖都有一個任務，在<b>遊戲開始 1 分鐘後</b>出現：跟著箭頭找 NPC，完成他的要求（防守、護送、狩獵或儀式）。全部都要做：會給 NPC、<b>料理食譜</b>、<b>寵物</b>與<b>卡片</b>。標 ★ 的會解鎖普隆德拉 NPC，優先完成。")}</p>
<div class="tw"><table class="quests"><thead><tr><th>{pd('Opens at', 'Abre em', 'Se abre en', '開放於')}</th><th>{pd('Map', 'Mapa', 'Mapa', '地圖')}</th><th>Quest</th><th>{pd('Reward', 'Recompensa', 'Recompensa', '獎勵')}</th></tr></thead>
<tbody>{quest_rows(L)}</tbody></table></div></section>

<section id="{L}-s4"><h2>{t('s4')}</h2>
<div class="ladder">
 <div class="rung"><b>{pd('Danger 1 → 15', 'Perigo 1 → 15', 'Peligro 1 → 15', '危險度 1 → 15')}</b><span>{pd('Beat a run on your highest Danger to open the next one.', 'Vença uma run no seu Perigo mais alto para abrir o próximo.', 'Gana una partida en tu Peligro más alto para abrir el siguiente.', '在你最高的危險度贏一場，就會開放下一級。')}</span></div>
 <div class="rung hot"><b>Hell 1 → 15</b><span>{pd('After Danger 15 comes Hell. Each win opens <b>2</b> levels at once. Hell 15 is the top.', 'Depois do Perigo 15 vem o Hell. Cada vitória abre <b>2</b> níveis de uma vez. Hell 15 é o máximo.', 'Después del Peligro 15 viene Hell. Cada victoria abre <b>2</b> niveles a la vez. Hell 15 es el máximo.', '危險度 15 之後是 Hell。每贏一次開放 <b>2</b> 級，Hell 15 是最高。')}</span></div>
</div>
<p>{pd("<b>New regions</b> open when you beat <b>any MVP</b> of the region before it, and each region needs a minimum Danger:",
       "<b>Novas regiões</b> abrem quando você vence <b>qualquer MVP</b> da região anterior, e cada região pede um Perigo mínimo:",
       "Las <b>regiones nuevas</b> se abren al vencer a <b>cualquier MVP</b> de la región anterior, y cada región pide un Peligro mínimo:",
       "擊敗前一個區域<b>任一 MVP</b> 就會開放<b>新區域</b>，每個區域有最低危險度：")}</p>
<div class="route">{''.join(f'<span class="stop"><b>{r.title() if r not in ("aldebaran", "schwarzwald") else {"aldebaran": "Al De Baran", "schwarzwald": "Schwarzwald"}[r]}</b><small>{pd("Danger", "Perigo", "Peligro", "危險度")} {d}</small></span>' for r, d in REGIONS)}</div>
</section>

<section id="{L}-s5"><h2>{t('s5')}</h2>
<div class="two">
 <div class="box"><h3>{pd('Levels 1–19 (Ninja)', 'Níveis 1–19 (Ninja)', 'Niveles 1–19 (Ninja)', '等級 1–19（Ninja）')}</h3>
 <p>{pd(f"Take {ico('skill_ninja_aura', 'small')} <b>Ninja Aura</b>, {ico('skill_mirror_image', 'small')} <b>Mirror Image</b>, {ico('skill_first_aid', 'small')} <b>First Aid</b> and {ico('skill_cicada_skin_shed', 'small')} <b>Cicada Skin Shed</b>. Your basic attack does the killing. Never take the throws: banish them with Holy Water as soon as they show up.",
        f"Pegue {ico('skill_ninja_aura', 'small')} <b>Ninja Aura</b>, {ico('skill_mirror_image', 'small')} <b>Mirror Image</b>, {ico('skill_first_aid', 'small')} <b>First Aid</b> e {ico('skill_cicada_skin_shed', 'small')} <b>Cicada Skin Shed</b>. O ataque básico mata sozinho. Nunca pegue os arremessos: bana com Holy Water assim que aparecerem.",
        f"Toma {ico('skill_ninja_aura', 'small')} <b>Ninja Aura</b>, {ico('skill_mirror_image', 'small')} <b>Mirror Image</b>, {ico('skill_first_aid', 'small')} <b>First Aid</b> y {ico('skill_cicada_skin_shed', 'small')} <b>Cicada Skin Shed</b>. El ataque básico hace el trabajo. Nunca tomes los lanzamientos: destiérralos con Holy Water en cuanto salgan.",
        f"選 {ico('skill_ninja_aura', 'small')} <b>Ninja Aura</b>、{ico('skill_mirror_image', 'small')} <b>Mirror Image</b>、{ico('skill_first_aid', 'small')} <b>First Aid</b> 和 {ico('skill_cicada_skin_shed', 'small')} <b>Cicada Skin Shed</b>。靠普攻清怪。不要拿投擲技能：一出現就用聖水放逐。")}</p></div>
 <div class="box y"><h3>{pd('Level 20: job change', 'Nível 20: troca de classe', 'Nivel 20: cambio de oficio', '等級 20：轉職')}</h3>
 <p>{pd(f"Take {ico('skill_left_hand_mastery', 'small')} <b>Left Hand Mastery</b> and {ico('skill_right_hand_mastery', 'small')} <b>Right Hand Mastery</b>. Banish the Kagerou attack skills when they show up: this build only uses the basic attack.",
        f"Pegue {ico('skill_left_hand_mastery', 'small')} <b>Left Hand Mastery</b> e {ico('skill_right_hand_mastery', 'small')} <b>Right Hand Mastery</b>. Bana as skills de ataque do Kagerou quando aparecerem: esta build só usa o ataque básico.",
        f"Toma {ico('skill_left_hand_mastery', 'small')} <b>Left Hand Mastery</b> y {ico('skill_right_hand_mastery', 'small')} <b>Right Hand Mastery</b>. Destierra las habilidades de ataque de Kagerou cuando salgan: esta build solo usa el ataque básico.",
        f"拿 {ico('skill_left_hand_mastery', 'small')} <b>Left Hand Mastery</b> 和 {ico('skill_right_hand_mastery', 'small')} <b>Right Hand Mastery</b>。Kagerou 的攻擊技能一出現就放逐：這個流派只用普攻。")}</p></div>
</div>
<div class="box g"><h3>{pd('Staying alive in the early levels', 'Como sobreviver nos primeiros níveis', 'Cómo sobrevivir en los primeros niveles', '前期怎麼活下來')}</h3>
<p>{pd(f"{ico('card_mastering', 'cardic')} <b>Mastering Card</b> in a weapon slot: 8% of your basic hits cast <b>Heal</b>, and you hit many times per second, so you keep healing. Mastering is an elite in <b>Prontera Field</b> (around 1:40 and 4:50). It also gives +12% buff power (a stronger Ninja Aura).<br>{ico('skill_first_aid', 'small')} <b>First Aid</b>: take it early. It heals you every few seconds and adds a barrier; each level heals more and comes back faster.",
f"{ico('card_mastering', 'cardic')} <b>Mastering Card</b> num slot de arma: 8% dos golpes básicos lançam <b>Heal</b>, e como você bate várias vezes por segundo, fica se curando o tempo todo. O Mastering é um elite do <b>Prontera Field</b> (por volta de 1:40 e 4:50). Ela ainda dá +12% de buff power (Ninja Aura mais forte).<br>{ico('skill_first_aid', 'small')} <b>First Aid</b>: pegue cedo. Cura você a cada poucos segundos e cria uma barreira; cada nível cura mais e volta mais rápido.",
f"{ico('card_mastering', 'cardic')} <b>Mastering Card</b> en una ranura de arma: el 8% de tus golpes básicos lanza <b>Heal</b>, y como golpeas muchas veces por segundo, te curas todo el tiempo. Mastering es un élite de <b>Prontera Field</b> (hacia 1:40 y 4:50). También da +12% de poder de mejoras (Ninja Aura más fuerte).<br>{ico('skill_first_aid', 'small')} <b>First Aid</b>: tómala pronto. Te cura cada pocos segundos y crea una barrera; cada nivel cura más y vuelve antes.",
f"{ico('card_mastering', 'cardic')} 武器卡槽放 <b>Mastering Card</b>：普攻有 8% 機率施放<b>治癒術（Heal）</b>，你每秒攻擊很多下，所以會一直回血。Mastering 是 <b>Prontera Field</b> 的精英怪（約 1:40 和 4:50 出現），還有 +12% 增益效果（Ninja Aura 更強）。<br>{ico('skill_first_aid', 'small')} <b>First Aid</b>：早點拿。每隔幾秒治療你並產生護盾；等級越高治療越多、冷卻越短。")}</p></div>
<div class="box r"><h3>{ico('skill_signum_crucis', 'small')} {pd('Getting Signum Crucis (important)', 'Como pegar o Signum Crucis (importante)', 'Cómo conseguir Signum Crucis (importante)', '取得 Signum Crucis（重要）')}</h3>
<p>{pd("Signum Crucis makes the target take <b>much</b> more damage, but it is not a Ninja skill. You copy it once with <b>Plagiarism</b>: play a <b>Thief</b> (or Rogue / Assassin) run in <b>Rachel Sanctuary</b> (Danger 12) and defeat the <b>Beholder Master</b>. The skill is now saved on your account. Choose it as your shared Plagiarism skill (you can share 1 with every class) and it will show up in your Ninja's level-ups. Until then, put those picks into Left Hand Mastery.",
"O Signum Crucis faz o alvo receber <b>muito</b> mais dano, mas não é skill de Ninja. Você copia uma vez com o <b>Plagiarism</b>: jogue uma run de <b>Thief</b> (ou Rogue / Assassin) no <b>Rachel Sanctuary</b> (Perigo 12) e derrote o <b>Beholder Master</b>. A skill fica salva na sua conta. Escolha ela como a skill de Plagiarism compartilhada (dá para compartilhar 1 com todas as classes) e ela vai aparecer nos level-ups do Ninja. Até lá, coloque essas escolhas na Left Hand Mastery.",
"Signum Crucis hace que el objetivo reciba <b>mucho</b> más daño, pero no es una habilidad de Ninja. La copias una vez con <b>Plagiarism</b>: juega una partida de <b>Thief</b> (o Rogue / Assassin) en <b>Rachel Sanctuary</b> (Peligro 12) y derrota al <b>Beholder Master</b>. La habilidad queda guardada en tu cuenta. Elígela como tu habilidad de Plagiarism compartida (puedes compartir 1 con todos los oficios) y aparecerá en las subidas de nivel de tu Ninja. Hasta entonces, pon esas elecciones en Left Hand Mastery.",
"Signum Crucis 讓目標承受<b>大量</b>額外傷害，但它不是 Ninja 的技能。用<b>剽竊（Plagiarism）</b>複製一次：用 <b>Thief</b>（或 Rogue / Assassin）在 <b>Rachel Sanctuary</b>（危險度 12）打倒 <b>Beholder Master</b>，技能就會存到你的帳號。把它設為共享的剽竊技能（可以分享 1 個給所有職業），之後 Ninja 升級時就會出現。在那之前，把點數放到 Left Hand Mastery。")}</p></div>
<div class="box"><h3>{pd('How the build kills', 'Como a build mata', 'Cómo mata la build', '這個流派怎麼打')}</h3>
<div class="flow"><span><b>1</b>{pd('Hit very fast with two daggers', 'Bate muito rápido com duas adagas', 'Golpea muy rápido con dos dagas', '雙短劍高速攻擊')}</span><span><b>2</b>{pd('Every hit cuts: the bleed stores damage', 'Cada golpe corta: o sangramento guarda dano', 'Cada golpe corta: el sangrado guarda daño', '每一下都割傷：流血會累積傷害')}</span><span><b>3</b>{pd('At 5 cuts it bursts for a huge hit', 'Com 5 cortes explode num golpe enorme', 'A los 5 cortes estalla en un golpe enorme', '5 次割傷後爆發大傷害')}</span><span><b>4</b>{pd('Your shadows copy every hit', 'Suas sombras copiam cada golpe', 'Tus sombras copian cada golpe', '影子複製每一下攻擊')}</span></div></div>
<h3>{pd('Banish these (Holy Water)', 'Bana estas (Holy Water)', 'Destierra estas (Holy Water)', '放逐這些（聖水）')}</h3><div class="pills">{banish}</div>
</section>

<section id="{L}-s6"><h2>{t('s6')}</h2>
<p>{pd("Every level gives about 3 picks. Here is where they should end up in a level ~350 run (Hell 15):", "Cada nível dá umas 3 escolhas. É assim que elas devem terminar numa run de nível ~350 (Hell 15):",
       "Cada nivel da unas 3 elecciones. Así deberían terminar en una partida de nivel ~350 (Hell 15):", "每級大約 3 次選擇。在約 350 級（Hell 15）的遊戲中應該這樣分配：")}</p>
<div class="tw"><table><thead><tr><th>Skill</th><th>{pd('Target', 'Meta', 'Objetivo', '目標')}</th><th>{pd('Why', 'Por quê', 'Por qué', '原因')}</th></tr></thead><tbody>{skills}</tbody></table></div>
{__import__('bleed_note').rhm_box(L, ico)}
<div class="two">
 <div class="box g"><h3>{pd('Stats', 'Atributos', 'Atributos', '能力值')}</h3><p>{pd(f"AGI ~{run['agi']}, LUK ~{run['luk']}, DEX ~{run['dex']}, VIT ~50 for survival.", f"AGI ~{run['agi']}, LUK ~{run['luk']}, DEX ~{run['dex']}, VIT ~50 para sobreviver.", f"AGI ~{run['agi']}, LUK ~{run['luk']}, DEX ~{run['dex']}, VIT ~50 para sobrevivir.", f"AGI ~{run['agi']}、LUK ~{run['luk']}、DEX ~{run['dex']}、VIT ~50 用於生存。")}</p></div>
 <div class="box r"><h3>{pd('Never', 'Nunca', 'Nunca', '絕對不要')}</h3><p>{pd("STR and INT: Ninja Aura already gives you tons of both. Banish them at the start.", "STR e INT: a Ninja Aura já dá muito dos dois. Bana logo no começo.", "STR e INT: Ninja Aura ya te da mucho de ambos. Destiérralos al principio.", "STR 和 INT：Ninja Aura 已經給很多了，一開始就放逐。")}</p></div>
</div>
<div class="box y"><b>{pd('Upgrade priority', 'Prioridade de upgrades', 'Prioridad de mejoras', '強化優先順序')}:</b> {pd("put Left Hand Mastery above the stats and give Mirror Image, Signum and Ninja Aura a limit (~145–150). Otherwise the game spends too many picks on stats.",
   "coloque a Left Hand Mastery acima dos atributos e dê um limite (~145–150) para Mirror Image, Signum e Ninja Aura. Senão o jogo gasta escolhas demais em atributos.",
   "pon Left Hand Mastery por encima de los atributos y dale un límite (~145–150) a Mirror Image, Signum y Ninja Aura. Si no, el juego gasta demasiadas elecciones en atributos.",
   "把 Left Hand Mastery 排在能力值前面，並給 Mirror Image、Signum、Ninja Aura 設上限（~145–150）。否則遊戲會把太多點數花在能力值上。")}</div>
</section>

<section id="{L}-s7"><h2>{t('s7')}</h2>
<div class="two">
 <div class="box"><h3>{pd('Where gear comes from', 'De onde vem o equipamento', 'De dónde sale el equipo', '裝備從哪來')}</h3><ul>
  <li>{pd("Normal pieces drop from <b>chests</b> in any map. Kamaitachi (rank 3) needs about 6+ minutes into a run.", "As peças normais caem de <b>baús</b> em qualquer mapa. A Kamaitachi (rank 3) aparece a partir de uns 6 minutos de run.", "Las piezas normales salen de <b>cofres</b> en cualquier mapa. Kamaitachi (rango 3) aparece a partir de unos 6 minutos.", "一般裝備從任何地圖的<b>寶箱</b>掉落。Kamaitachi（3 階）大約要 6 分鐘以上。")}</li>
  <li>{pd("Face pieces (Sunglasses, Fish in Mouth) come from the <b>Endless Tower</b>. Any face piece is fine until then.", "Peças de rosto (Sunglasses, Fish in Mouth) vêm do <b>Endless Tower</b>. Até lá, qualquer peça de rosto serve.", "Las piezas de cara (Sunglasses, Fish in Mouth) salen de la <b>Endless Tower</b>. Hasta entonces, cualquiera sirve.", "臉部裝備（Sunglasses、Fish in Mouth）來自<b>無盡之塔</b>，之前用任何臉部裝備都可以。")}</li>
  <li>{pd("Keep pieces by taking them to the <b>Kafra Storage</b> after an MVP win.", "Guarde as peças levando para o <b>Kafra Storage</b> depois de vencer um MVP.", "Guarda las piezas llevándolas al <b>Kafra Storage</b> tras vencer un MVP.", "打倒 MVP 後把裝備帶到<b>卡普拉倉庫</b>保存。")}</li>
  <li>{pd("Cards in kept gear are <b>Eternal Cards</b>: fuse 5 copies (10 for boss cards) in your album.", "Cartas no equipamento guardado são <b>Eternal Cards</b>: funda 5 cópias (10 para cartas de boss) no álbum.", "Las cartas en el equipo guardado son <b>Eternal Cards</b>: fusiona 5 copias (10 para cartas de jefe) en el álbum.", "保留裝備上的卡片是<b>永恆卡片</b>：在卡冊融合 5 張（頭目卡 10 張）。")}</li>
 </ul></div>
 <div class="box"><h3>Star Potential</h3><p>{pd("Lines come in <span class='blue'>blue (Rare)</span>, <span class='purple'>purple (Epic)</span> and gold. This guide only needs purple. Aim for:", "As linhas vêm em <span class='blue'>azul (Rare)</span>, <span class='purple'>roxo (Epic)</span> e dourado. Este guia só precisa de roxo. Busque:", "Las líneas vienen en <span class='blue'>azul (Rare)</span>, <span class='purple'>morado (Epic)</span> y dorado. Esta guía solo necesita morado. Busca:", "詞條有<span class='blue'>藍色（稀有）</span>、<span class='purple'>紫色（史詩）</span>和金色。本攻略只需要紫色。目標：")}</p>
 <ul><li><b>{POT['stats'][L]}</b> {pd('(best almost everywhere)', '(o melhor quase sempre)', '(lo mejor casi siempre)', '（幾乎都是最好的）')}</li><li><b>{POT['dot'][L]}</b> {pd('(weapon, head, face)', '(arma, cabeça, rosto)', '(arma, cabeza, cara)', '（武器、頭、臉）')}</li><li><b>{POT['boss'][L]}</b> {pd('(one per piece is fine)', '(uma por peça já está bom)', '(una por pieza está bien)', '（每件一條就好）')}</li></ul>
 <p>{pd("Traits: <b>Serrated</b> (more bleed chance) on almost every piece.", "Traits: <b>Serrated</b> (mais chance de sangrar) em quase todas as peças.", "Traits: <b>Serrated</b> (más probabilidad de sangrado) en casi todas las piezas.", "特性：幾乎每件都用 <b>Serrated</b>（增加流血機率）。")}</p></div>
</div>
<h3>{pd('Starter kit (up to Danger 4)', 'Kit inicial (até o Perigo 4)', 'Kit inicial (hasta Peligro 4)', '新手套裝（到危險度 4）')}</h3>
<p class="muted">{pd('Only cards from the first maps. Head and face stay empty until you find Kathryne Keyron.', 'Só cartas dos primeiros mapas. Cabeça e rosto ficam vazios até você achar a Kathryne Keyron.', 'Solo cartas de los primeros mapas. Cabeza y cara quedan vacías hasta encontrar Kathryne Keyron.', '只用前期地圖的卡片。頭和臉先空著，直到拿到 Kathryne Keyron。')}</p>
<div class="grid">{kit_cards(early, L)}</div>
<h3>{pd('Full kit (Danger 15 → Hell 15)', 'Kit completo (Perigo 15 → Hell 15)', 'Kit completo (Peligro 15 → Hell 15)', '完整套裝（危險度 15 → Hell 15）')}</h3>
<p class="muted">{pd('All +10, refined at Nakurusa, both daggers set to Wind.', 'Tudo +10, refinado no Nakurusa, as duas adagas em Vento.', 'Todo +10, refinado con Nakurusa, las dos dagas en Viento.', '全部 +10，找 Nakurusa 精煉，兩把短劍都設為風屬性。')} {pd('Album', 'Álbum', 'Álbum', '卡冊')}: {', '.join(G['CARDS'][c]['name'].replace(' Card', '') for c in final['album'])}.</p>
<div class="grid">{kit_cards(final, L)}</div>
<h3>{pd('Where the cards drop', 'Onde as cartas caem', 'Dónde caen las cartas', '卡片掉落地點')}</h3>
<div class="tw"><table><thead><tr><th>{pd('Card', 'Carta', 'Carta', '卡片')}</th><th>{pd('Map', 'Mapa', 'Mapa', '地圖')}</th><th>{pd('Region', 'Região', 'Región', '區域')}</th></tr></thead><tbody>{card_rows}</tbody></table></div>
</section>

<section id="{L}-s8"><h2>{t('s8')}</h2>
<div class="tw"><table><thead><tr><th>{pd('Pact', 'Pacto', 'Pacto', '契約')}</th><th>{pd('Opens', 'Abre', 'Se abre', '解鎖')}</th><th></th></tr></thead><tbody>{pact_rows}</tbody></table></div>
<div class="two">
 <div class="box"><h3>{pd('Pacts by phase', 'Pactos por fase', 'Pactos por fase', '各階段契約')}</h3><p>{pd("Start: Grace. Danger 4–14: <b>Blood + Grace + Fury</b>. Danger 15 and up: <b>Blood + Agony + Grace</b>.", "Começo: Grace. Perigo 4–14: <b>Blood + Grace + Fury</b>. Perigo 15 em diante: <b>Blood + Agony + Grace</b>.", "Inicio: Grace. Peligro 4–14: <b>Blood + Grace + Fury</b>. Peligro 15 en adelante: <b>Blood + Agony + Grace</b>.", "開始：恩典。危險度 4–14：<b>鮮血 + 恩典 + 狂怒</b>。危險度 15 以上：<b>鮮血 + 苦痛 + 恩典</b>。")}</p></div>
 <div class="box"><h3>{pd('Pet', 'Pet', 'Mascota', '寵物')}</h3><p>{ico('card_isis', 'cardic')} <b>Isis</b> {pd("(+25% crit damage) is the best non-MVP pet. Tame it with an Armlet of Obedience in the Pyramid. If you ever get a Mistress egg, it is about 10% better.", "(+25% de dano crítico) é o melhor pet não-MVP. Dome com um Armlet of Obedience na Pyramid. Se conseguir um ovo de Mistress, ele é uns 10% melhor.", "(+25% de daño crítico) es la mejor mascota no MVP. Domésticala con un Armlet of Obedience en la Pirámide. Si consigues un huevo de Mistress, es un 10% mejor.", "（+25% 爆擊傷害）是最好的非 MVP 寵物，在金字塔用 Armlet of Obedience 馴服。若拿到 Mistress 蛋，大約再好 10%。")}</p></div>
</div>
<div class="box"><h3>{pd('Dishes (Klaws)', 'Pratos (Klaws)', 'Platos (Klaws)', '料理（Klaws）')}</h3>
<p>{ico('dish_steamed_tongue')} <b>Steamed Tongue</b> {pd('(Payon Cave quest): each hit grows up to ×1.75.', '(quest da Payon Cave): cada golpe cresce até ×1,75.', '(misión de Payon Cave): cada golpe crece hasta ×1,75.', '（Payon Cave 任務）：每下攻擊逐漸變強，最多 ×1.75。')}<br>
{ico('dish_mastela_wine')} <b>Mastela Fruit Wine</b> {pd('(Byalan quest): stronger Ninja Aura and heals.', '(quest de Byalan): Ninja Aura e curas mais fortes.', '(misión de Byalan): Ninja Aura y curas más fuertes.', '（Byalan 任務）：Ninja Aura 與治療更強。')}<br>
{ico('dish_desert_scorpions')} <b>Steamed Desert Scorpions</b> {pd('(Pyramid quest): +50% bleed damage.', '(quest da Pyramid): +50% de dano de sangramento.', '(misión de la Pirámide): +50% de daño de sangrado.', '（金字塔任務）：流血傷害 +50%。')}<br>
<span class="muted">{pd("Until you have them all: Rice Cake (Prontera quest) helps you survive.", "Até ter todos: o Rice Cake (quest de Prontera) ajuda a sobreviver.", "Hasta tenerlos todos: el Rice Cake (misión de Prontera) ayuda a sobrevivir.", "在全部拿到之前：年糕（普隆德拉任務）有助於生存。")}</span></p></div>
</section>

<section id="{L}-s9"><h2>{t('s9')}</h2><ul class="tips">
<li>{pd("<b>Survive to 40:00.</b> More time means more levels, and levels are your damage.", "<b>Sobreviva até 40:00.</b> Mais tempo é mais nível, e nível é o seu dano.", "<b>Sobrevive hasta 40:00.</b> Más tiempo es más nivel, y el nivel es tu daño.", "<b>撐到 40:00。</b>時間越長等級越高，等級就是你的傷害。")}</li>
<li>{pd("<b>God altars:</b> pray at <b>Valkyrie</b> (damage) and <b>Freyja</b> (crit damage). Skip Odin, Thor, Niflheim and Loki: they don't help bleeding but you still get their bad side.", "<b>Altares:</b> reze na <b>Valkyrie</b> (dano) e na <b>Freyja</b> (dano crítico). Pule Odin, Thor, Niflheim e Loki: não ajudam o sangramento e você ainda leva o lado ruim.", "<b>Altares:</b> reza en <b>Valkyrie</b> (daño) y <b>Freyja</b> (daño crítico). Salta Odin, Thor, Niflheim y Loki: no ayudan al sangrado y aun así recibes su parte mala.", "<b>神壇：</b>選<b>女武神</b>（傷害）和<b>芙蕾雅</b>（爆擊傷害）。跳過奧丁、索爾、尼芙爾海姆、洛基：對流血沒幫助，卻還是有壞處。")}</li>
<li>{pd("<b>Niflheim route (dark karma):</b> open every <b>Corrupt Chest</b> (each Hel Mark is +8% damage) and win the Niflheim raids. Monsters there hit harder, so try it once your build is strong.", "<b>Rota de Niflheim (karma escuro):</b> abra todo <b>Corrupt Chest</b> (cada Hel Mark é +8% de dano) e vença as raids de Niflheim. Lá os monstros batem mais forte, então tente quando a build estiver forte.", "<b>Ruta de Niflheim (karma oscuro):</b> abre cada <b>Corrupt Chest</b> (cada Hel Mark es +8% de daño) y gana las incursiones de Niflheim. Allí los monstruos pegan más fuerte: pruébalo cuando tu build sea fuerte.", "<b>尼芙爾海姆路線（黑暗業力）：</b>打開每個<b>腐化寶箱</b>（每個 Hel 印記 +8% 傷害），並贏下尼芙爾海姆襲擊。那裡怪物更強，等流派成形再去。")}</li>
<li>{pd("<b>VIT ~50</b> and First Aid keep you alive. Keep Grace in your pacts while you learn.", "<b>VIT ~50</b> e First Aid mantêm você vivo. Deixe o Grace nos pactos enquanto aprende.", "<b>VIT ~50</b> y First Aid te mantienen vivo. Deja Grace en tus pactos mientras aprendes.", "<b>VIT ~50</b> 與 First Aid 讓你活下來。學習期間保留恩典契約。")}</li>
<li>{pd("Climb one step at a time: when you win easily, go up. If you die early, farm the previous level for cards and refines.", "Suba um degrau por vez: quando vencer fácil, suba. Se morrer cedo, farme o nível anterior atrás de cartas e refino.", "Sube un escalón a la vez: cuando ganes fácil, sube. Si mueres pronto, farmea el nivel anterior por cartas y refinado.", "一階一階往上爬：輕鬆贏就往上；太早死就回前一級刷卡片與精煉。")}</li>
</ul></section>

<section id="{L}-s10"><h2>{t('s10')}</h2>
<p>{pd("When you find these, swap them in. They are not needed for Hell 15:", "Quando achar estes, troque. Não são necessários para o Hell 15:", "Cuando encuentres estos, cámbialos. No son necesarios para Hell 15:", "找到這些就換上，但打 Hell 15 不一定需要：")}</p>
<div class="grid">
<div class="g">{ico('item_glacial_heart', 'big')} <b>Glacial Heart</b><p>{pd("+ Affinity pact + Knight of Windstorm pet: the frozen mark makes Wind hits much stronger.", "+ pacto Affinity + pet Knight of Windstorm: a marca de gelo deixa os golpes de Vento muito mais fortes.", "+ pacto Affinity + mascota Knight of Windstorm: la marca de hielo hace los golpes de Viento mucho más fuertes.", "+ 親和契約 + 風暴騎士寵物：冰凍標記讓風屬性攻擊更強。")}</p></div>
<div class="g">{ico('item_odin_blessing', 'big')} <b>Odin's Blessing</b> / {ico('item_odin_boots')} <b>Boots of Odin</b><p>{pd("Stronger Ninja Aura (more STR).", "Ninja Aura mais forte (mais STR).", "Ninja Aura más fuerte (más STR).", "Ninja Aura 更強（更多 STR）。")}</p></div>
<div class="g">{ico('item_diabolus_ring', 'big')} <b>Soul of Diabolus Ring</b><p>{pd("Poison makes the target take double extra damage.", "O veneno faz o alvo receber o dobro de dano extra.", "El veneno hace que el objetivo reciba el doble de daño extra.", "毒讓目標承受雙倍額外傷害。")}</p></div>
<div class="g">{ico('item_angel_kiss', 'big')} <b>Angel's Kiss</b><p>{pd("+1 life at the start of every run.", "+1 vida no começo de toda run.", "+1 vida al empezar cada partida.", "每場開始時 +1 條命。")}</p></div>
</div></section>

<section id="{L}-s11"><h2>{t('s11')}</h2><ul class="check">
<li>{pd("All 4 Prontera NPCs unlocked (Klaws, Nakurusa, Abstract, Altair)", "Os 4 NPCs de Prontera liberados (Klaws, Nakurusa, Abstract, Altair)", "Los 4 NPC de Prontera desbloqueados (Klaws, Nakurusa, Abstract, Altair)", "普隆德拉 4 個 NPC 都解鎖（Klaws、Nakurusa、Abstract、Altair）")}</li>
<li>{pd("Throws, STR and INT banished", "Arremessos, STR e INT banidos", "Lanzamientos, STR e INT desterrados", "投擲技能、STR、INT 已放逐")}</li>
<li>{pd("Signum Crucis copied (Thief in Rachel Sanctuary) and shared through Plagiarism", "Signum Crucis copiado (Thief no Rachel Sanctuary) e compartilhado pelo Plagiarism", "Signum Crucis copiado (Thief en Rachel Sanctuary) y compartido por Plagiarism", "已複製 Signum Crucis（Thief 在 Rachel Sanctuary）並透過剽竊共享")}</li>
<li>{pd("Left Hand Mastery above stats in the upgrade priority", "Left Hand Mastery acima dos atributos na prioridade", "Left Hand Mastery por encima de los atributos en la prioridad", "強化優先順序中 Left Hand Mastery 在能力值之上")}</li>
<li>{pd("Two Kamaitachi +10, both Wind; Serrated traits; purple Star Potential", "Duas Kamaitachi +10, as duas em Vento; traits Serrated; Star Potential roxo", "Dos Kamaitachi +10, ambas de Viento; traits Serrated; Star Potential morado", "兩把 Kamaitachi +10 皆為風屬性；Serrated 特性；紫色星之潛能")}</li>
<li>{pd("8 Kathryne Keyron + 4 Angeling once you reach Bio Lab and Nameless", "8 Kathryne Keyron + 4 Angeling quando chegar em Bio Lab e Nameless", "8 Kathryne Keyron + 4 Angeling cuando llegues a Bio Lab y Nameless", "到達生體研究所與無名島後湊齊 8 張 Kathryne Keyron + 4 張 Angeling")}</li>
<li>{pd("Pacts Blood + Agony + Grace, pet Isis, dishes Tongue + Mastela + Scorpions", "Pactos Blood + Agony + Grace, pet Isis, pratos Tongue + Mastela + Scorpions", "Pactos Blood + Agony + Grace, mascota Isis, platos Tongue + Mastela + Scorpions", "契約 鮮血 + 苦痛 + 恩典，寵物 Isis，料理 Tongue + Mastela + Scorpions")}</li>
</ul>
<p class="next"><a href="https://midgardsurvivorsguide.github.io/kagerou/advanced/">Advanced and Expensive Kagerou Guide &rarr;</a></p>
</section>"""


CSS_ICONS = "\n".join(f".i-{k}{{background-image:url({v})}}" for k, v in IC.items())
LANG_NAMES = {"en": "English", "pt": "Português", "es": "Español", "zh": "繁體中文"}
HTML_LANG = {"en": "en", "pt": "pt-BR", "es": "es", "zh": "zh-Hant"}
doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Kagerou Beginner Guide</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Beginner guide for Kagerou / Oboro in Midgard Survivors 0.2.8: quests, NPC unlocks, maps, skills, gear without MVP cards, all the way to Hell 15. English, Português, Español, 繁體中文.">
<meta property="og:title" content="Kagerou / Oboro: Beginner Guide to Hell 15">
<meta property="og:description" content="Quests, NPC unlocks, maps, skills and gear without MVP cards. EN · PT · ES · 繁中.">
<meta name="theme-color" content="#7a1020">
<style>
:root {{ --bg:#eef1f5; --paper:#fff; --ink:#1d2433; --muted:#5d6676; --line:#dbe3ef; --box:#f3f6fb; --accent:#7a1020; --accent2:#c23a2b;
  --y:#fff8e1; --yl:#f3dd9b; --g:#eefaf1; --gl:#bfe5c9; --r:#fdeeee; --rl:#f3c2c2; --chip:#eceff5; --gold:#8a5a00; --blue:#2f6fe0; --purple:#8a3fe0; }}
html.dark {{ --bg:#262624; --paper:#30302e; --ink:#e8e6e1; --muted:#a9a7a0; --line:#46453f; --box:#363633; --accent:#f08a76; --accent2:#c23a2b;
  --y:#3a3425; --yl:#5f5331; --g:#2b382e; --gl:#43604b; --r:#3e2b2b; --rl:#654343; --chip:#42413d; --gold:#e3b45c; --blue:#7fa8ff; --purple:#c29bff; color-scheme:dark; }}
* {{ box-sizing:border-box; }}
html {{ background:var(--bg); }}
body {{ margin:0 auto; max-width:920px; padding:16px; color:var(--ink); font:15px/1.55 "Segoe UI", "Noto Sans TC", "Microsoft JhengHei", Arial, sans-serif; }}
.bar {{ position:sticky; top:0; z-index:5; display:flex; gap:6px; justify-content:space-between; align-items:center; flex-wrap:wrap; padding:8px 0; background:var(--bg); }}
.ctl {{ display:flex; gap:6px; flex-wrap:wrap; }}
.soc {{ display:flex; gap:8px; flex-wrap:wrap; }}
.soc a {{ display:inline-flex; align-items:center; gap:6px; border:1px solid var(--line); background:var(--paper); color:var(--ink); border-radius:20px; padding:5px 12px 5px 8px; font:600 13px inherit; text-decoration:none; }}
.soc a:hover {{ border-color:var(--accent2); }} .soc svg {{ width:20px; height:20px; }}
.bar button {{ border:1px solid var(--line); background:var(--paper); color:var(--ink); border-radius:20px; padding:6px 12px; font:600 13px inherit; cursor:pointer; }}
.bar button.on {{ background:var(--accent2); color:#fff; border-color:var(--accent2); }}
.lang {{ display:none; }} .lang.on {{ display:block; }}
.hero {{ background:linear-gradient(135deg,#7a1020,#c23a2b); color:#fff; border-radius:16px; padding:20px; display:flex; gap:16px; align-items:center; margin-bottom:14px; }}
.hero h1 {{ margin:0; font-size:28px; line-height:1.2; }} .hero p {{ margin:6px 0 0; }}
section {{ background:var(--paper); border:1px solid var(--line); border-radius:16px; padding:18px; margin:0 0 16px; }}
h2 {{ margin:0 0 10px; color:var(--accent); font-size:22px; }} h3 {{ margin:14px 0 6px; font-size:16px; }}
.toc {{ background:var(--paper); border:1px solid var(--line); border-radius:16px; padding:12px 16px; margin-bottom:16px; display:flex; flex-wrap:wrap; gap:4px 14px; }}
.toc b {{ width:100%; }} .toc a {{ color:var(--accent); text-decoration:none; font-size:14px; }}
.muted {{ color:var(--muted); }} .alt {{ color:var(--muted); font-weight:400; }}
.ico {{ display:inline-block; width:28px; height:28px; background-size:contain; background-repeat:no-repeat; background-position:center; image-rendering:pixelated; vertical-align:middle; }}
.ico.small {{ width:20px; height:20px; }} .ico.big {{ width:40px; height:40px; }} .ico.cardic {{ width:18px; height:26px; image-rendering:auto; border-radius:2px; }}
.ico.heroic {{ width:64px; height:64px; flex:none; }} .ico.portrait {{ width:84px; height:120px; image-rendering:auto; flex:none; }}
.steps li {{ margin:6px 0; }}
.npcs {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(260px,1fr)); gap:10px; }}
.npc {{ display:flex; gap:10px; background:var(--box); border:1px solid var(--line); border-radius:12px; padding:10px; }} .npc p {{ margin:6px 0 0; font-size:14px; }}
.lock {{ display:inline-block; margin-top:4px; background:var(--r); border:1px solid var(--rl); border-radius:6px; padding:1px 8px; font-size:12.5px; }}
.open {{ display:inline-block; margin-top:4px; background:var(--g); border:1px solid var(--gl); border-radius:6px; padding:1px 8px; font-size:12.5px; }}
.tw {{ overflow-x:auto; }} table {{ border-collapse:collapse; width:100%; font-size:14px; }}
td, th {{ padding:7px 8px; border-bottom:1px solid var(--line); text-align:left; vertical-align:middle; }} th {{ font-size:12px; text-transform:uppercase; color:var(--muted); }}
td.n {{ white-space:nowrap; }} tr.star td:first-child::before {{ content:"★ "; color:var(--gold); }} .key {{ color:var(--accent); }}
.ladder {{ display:grid; gap:8px; margin-bottom:10px; }} .rung {{ display:flex; gap:12px; align-items:center; background:var(--box); border:1px solid var(--line); border-radius:12px; padding:10px 14px; }}
.rung b {{ min-width:130px; }} .rung.hot {{ background:var(--r); border-color:var(--rl); }}
.route {{ display:flex; flex-wrap:wrap; gap:6px; }} .stop {{ display:flex; flex-direction:column; background:var(--chip); border-radius:10px; padding:6px 10px; position:relative; }}
.stop + .stop::before {{ content:""; position:absolute; left:-6px; top:50%; width:6px; height:2px; background:var(--muted); }} .stop small {{ color:var(--muted); }}
.two {{ display:grid; grid-template-columns:1fr 1fr; gap:10px; }} .box {{ background:var(--box); border:1px solid var(--line); border-radius:12px; padding:10px 14px; margin:8px 0; }}
.box h3 {{ margin-top:2px; }} .box.y {{ background:var(--y); border-color:var(--yl); }} .box.g {{ background:var(--g); border-color:var(--gl); }} .box.r {{ background:var(--r); border-color:var(--rl); }}
.flow {{ display:grid; grid-template-columns:repeat(4,1fr); gap:8px; }} .flow span {{ background:var(--paper); border:1px solid var(--line); border-radius:10px; padding:8px; font-size:14px; }}
.flow b {{ display:inline-flex; width:22px; height:22px; border-radius:50%; background:var(--accent2); color:#fff; align-items:center; justify-content:center; margin-right:6px; font-size:12px; }}
.pills {{ display:flex; flex-wrap:wrap; gap:6px; }} .pill {{ display:inline-flex; align-items:center; gap:4px; background:var(--chip); border-radius:20px; padding:3px 10px 3px 4px; font-size:13px; }}
.pill.x {{ border:2px solid var(--accent2); }}
.grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(260px,1fr)); gap:8px; }}
.g {{ background:var(--box); border:1px solid var(--line); border-radius:12px; padding:8px 10px; }} .g p {{ margin:6px 0 0; font-size:14px; }}
.gh {{ display:flex; gap:10px; align-items:center; }} .slot {{ font-size:11px; text-transform:uppercase; letter-spacing:.05em; color:var(--gold); font-weight:700; }}
.gc {{ margin:6px 0 2px; font-size:13px; }} .cd {{ display:inline-flex; align-items:center; gap:4px; margin-right:8px; }}
.gt {{ font-size:12.5px; }} .gt span {{ color:var(--gold); font-weight:600; }} .gt span.purple, .purple {{ color:var(--purple); font-weight:600; }} .blue {{ color:var(--blue); font-weight:600; }}
.tips li, .check li {{ margin:6px 0; }} .check {{ list-style:none; padding-left:0; }} .check li::before {{ content:"☐ "; color:var(--accent); }}
.foot {{ color:var(--muted); font-size:12.5px; margin-top:12px; }}
.next {{ margin:14px 0 0; }} .next a {{ display:inline-block; background:var(--accent2); color:#fff; text-decoration:none; font-weight:600; border-radius:10px; padding:10px 16px; }}
@media (max-width:640px) {{ .two, .flow {{ grid-template-columns:1fr; }} .hero h1 {{ font-size:22px; }} .rung {{ flex-direction:column; align-items:flex-start; }} }}
{CSS_ICONS}
</style>
<script>
(function () {{ var t = null; try {{ t = localStorage.getItem("theme"); }} catch (e) {{}} if (t === "dark") document.documentElement.classList.add("dark"); }})();
</script></head><body>
<div class="bar"><div class="soc"><a href="https://www.youtube.com/@furinguito" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#FF0000" d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 0 0 .5 6.2 31 31 0 0 0 0 12a31 31 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 0 0 2.1-2.1A31 31 0 0 0 24 12a31 31 0 0 0-.5-5.8z"/><path fill="#fff" d="M9.6 15.6 15.8 12 9.6 8.4z"/></svg><span>furinguito</span></a><a href="https://www.twitch.tv/furinguito" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#9146FF" d="M2.1 0 .5 4.1v16.6h5.7V24h3.2l3.1-3.3h4.7l6.3-6.3V0H2.1zm19.4 13.4-3.6 3.6h-5.7l-3.1 3.1V17H4.3V2.1h17.2v11.3z"/><path fill="#9146FF" d="M17.9 6.2h-2.1v6.2h2.1V6.2zm-5.7 0h-2.1v6.2h2.1V6.2z"/></svg><span>furinguito</span></a></div><div class="ctl">{''.join(f'<button data-l="{l}" onclick="setLang(&quot;{l}&quot;)">{LANG_NAMES[l]}</button>' for l in LANGS)}<button id="themebtn" onclick="toggleTheme()">Dark mode</button></div></div>
{''.join(f'<div class="lang" id="lang-{l}" lang="{HTML_LANG[l]}">{page(l)}</div>' for l in LANGS)}
<script>
var LBL = {{en:["Dark mode","Light mode"], pt:["Modo escuro","Modo claro"], es:["Modo oscuro","Modo claro"], zh:["深色模式","淺色模式"]}};
var cur = "en";
function paintTheme() {{ var d = document.documentElement.classList.contains("dark"); document.getElementById("themebtn").textContent = LBL[cur][d ? 1 : 0]; }}
function toggleTheme() {{ var d = document.documentElement.classList.toggle("dark"); try {{ localStorage.setItem("theme", d ? "dark" : "light"); }} catch (e) {{}} paintTheme(); }}
function setLang(l) {{
  cur = l;
  document.querySelectorAll(".lang").forEach(function (e) {{ e.classList.toggle("on", e.id === "lang-" + l); }});
  document.querySelectorAll(".bar button[data-l]").forEach(function (b) {{ b.classList.toggle("on", b.dataset.l === l); }});
  document.documentElement.lang = document.getElementById("lang-" + l).lang;
  try {{ localStorage.setItem("lang", l); }} catch (e) {{}}
  paintTheme();
}}
(function () {{
  var l = null; try {{ l = localStorage.getItem("lang"); }} catch (e) {{}}
  var q = (location.hash.match(/^#(en|pt|es|zh)$/) || [])[1];
  if (q) l = q;
  if (!l) {{ var n = (navigator.language || "en").toLowerCase(); l = n.indexOf("pt") === 0 ? "pt" : n.indexOf("es") === 0 ? "es" : n.indexOf("zh") === 0 ? "zh" : "en"; }}
  setLang(l);
}})();
</script>
</body></html>"""
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8").write(doc)
print(len(doc) // 1024, "KB ->", os.path.abspath(OUT))
