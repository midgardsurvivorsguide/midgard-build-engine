"""Guides made from furinguito's YouTube runs (EN / PT / ES / zh-TW).

Two kinds of page:
  run pages       (intermediate / advanced): everything comes from the game's own export of the run (site/run_data/CODE.json,
                  make_run_data.py): gear, cards, pacts, dishes, upgrade priority, banishes, final levels, the damage meter.
  beginner pages  the author's Danger 1+ videos with their chapters, the shared game facts of the other beginner guides (NPCs, quests,
                  maps, Rebirth) and the class's skills with the game's own descriptions.
No tips of ours and no damage numbers of ours: notes are the author's own video notes; effects are the game's texts (planner/data.json).
"""
import collections, html, json, os, sys

import content_champion_beginner as C

HERE = os.path.dirname(os.path.abspath(__file__))
PL = json.load(open(os.path.join(HERE, "planner", "data.json"), encoding="utf-8"))
GD = json.load(open(os.path.join(os.path.dirname(HERE), "game_src", "data_0215.json"), encoding="utf-8"))["game_data"]
T, eng, quest_rows, REGIONS, NM, LOC = C.T, C.eng, C.quest_rows, C.REGIONS, C.NM, C.LOC
USED = {}                     # icon class -> planner icon file (build.py writes the CSS for the ones the site does not have yet)
TABLE = {"item": "items", "card": "cards", "skill": "skills", "pet": "pets", "pact": "pacts", "dish": "dishes"}


def ico(kind, key, cls=""):
    k = key + "_card" if kind == "card" and not key.endswith("_card") else key
    row = PL[TABLE[kind]].get(k) or (PL["plag"].get(k) if kind == "skill" else None) or {}
    name = f"{kind}_{k[:-5] if kind == 'card' else k}"
    if row.get("ic"): USED[name] = row["ic"]
    return f'<i class="ico i-{name} {cls}"></i>'


def nm(table, k, L="en"):
    r = PL[table].get(k) or (PL["plag"].get(k) if table == "skills" else None) or {}
    n = r.get("n", k.replace("_", " ").title())
    return n if isinstance(n, str) else (n["en"])


def desc(table, k, L):
    d = (PL[table].get(k) or {}).get("d") or ""
    return d if isinstance(d, str) else d.get(L, d.get("en", ""))


def esc(x): return html.escape(x, quote=False)


def load(code): return json.load(open(os.path.join(HERE, "run_data", code + ".json"), encoding="utf-8"))


# ------------------------------------------------------------------ videos and chapters (author's timestamps)
DANGER = T("Danger", "Perigo", "Peligro", "危險度")


def where(tag):                # "D5" -> Danger 5, "H15" -> Hell 15
    if not tag: return T("", "", "", "")
    n = tag[1:]
    return T(*[f"Hell {n}"] * 4) if tag[0] == "H" else {l: f"{DANGER[l]} {n}" for l in DANGER}


def mvp(name, tag=""): w = where(tag); return {l: f"MVP {name}" + (f" ({w[l]})" if tag else "") for l in w}
def run(tag): return where(tag)


CITY = T("Things to do in the city", "O que fazer na cidade", "Qué hacer en la ciudad", "城裡要做的事")
INTRO = T("Intro", "Introdução", "Introducción", "開場")
ALBUM = T("Album card reminder", "Lembrete das cartas do álbum", "Recordatorio de las cartas del álbum", "卡冊提醒")
NAKU = T("Nakurusa time", "Hora do Nakurusa", "Hora de Nakurusa", "Nakurusa 時間")
STATS_CH = T("Character stats", "Atributos do personagem", "Atributos del personaje", "角色能力值")
GEAR_CH = T("Gear", "Equipamento", "Equipo", "裝備")
CARDS_CH = T("Cards", "Cartas", "Cartas", "卡片")
PACTS_CH = T("Pacts", "Pactos", "Pactos", "契約")
DISH_CH = T("Klaws dishes", "Pratos do Klaws", "Platos de Klaws", "Klaws 料理")


def prio_ch(n): return T(f"Item priority {n}", f"Prioridade de itens {n}", f"Prioridad de objetos {n}", f"物品優先順序 {n}")


def ts(s): p = [int(x) for x in s.split(":")]; return p[0] * 60 + p[1]


VIDEOS = {
    "Lpv4MQ99nTQ": ("Midgard Survivors - Paladin with Dogshit Gear Guide (Hell 15)", []),
    "uEnzSsWkS8w": ("Build still working after bug fix, just changed some small things", []),
    "EmSQLoOI1p8": ("Midgard Survivors - 120 Emperiums Spirit Handler [Patch 0.2.13]", []),
    "bVS4m9SFWwc": ("[PART 1] Midgard Survivors - Blacksmith Showcase (DANGER 1 to 8)", [
        ("0:00", INTRO), ("1:14", run("D1")), ("4:49", T("Job change", "Mudança de classe", "Cambio de oficio", "轉職")), ("8:08", mvp("Baphomet", "D1")),
        ("8:20", mvp("Randgris", "D1")), ("8:50", prio_ch(1)), ("9:20", CITY), ("11:50", run("D5")), ("17:11", mvp("Satan Morroc", "D5")),
        ("20:05", mvp("Eddga", "D5")), ("20:20", mvp("Fallen Randgris", "D5")), ("20:40", prio_ch(2)), ("21:26", CITY), ("21:53", NAKU), ("22:40", ALBUM),
        ("23:49", T("Rebirth reminder", "Lembrete do Rebirth", "Recordatorio del Rebirth", "轉生提醒")), ("24:33", run("D8")),
        ("27:28", T("Gear refine reminder", "Lembrete de refinar", "Recordatorio de refinar", "精煉提醒")), ("29:47", mvp("Satan Morroc", "D8")),
        ("31:30", mvp("Kraken", "D8")), ("31:45", mvp("Randgris", "D8")), ("32:35", CITY),
        ("33:00", T("Quests reminder", "Lembrete das quests", "Recordatorio de las misiones", "任務提醒"))]),
    "fX2DXEsJkdk": ("[PART 2] Midgard Survivors - Whitesmith Showcase (HELL 10, 15 e 15 oath 22)", [
        ("0:00", INTRO), ("0:53", T("Banishes and priorities", "Banimentos e prioridades", "Destierros y prioridades", "放逐與優先順序")), ("1:14", run("H10")),
        ("3:37", T("When to remove Discount", "Quando tirar o Discount", "Cuándo quitar Discount", "何時拿掉 Discount")), ("5:00", mvp("Turtle General", "H10")),
        ("5:10", mvp("Randgris", "H10")), ("7:45", T("Run end", "Fim da run", "Fin de la partida", "結束")),
        ("8:00", T("Hell 15 without Golden Axe Soul", "Hell 15 sem a alma Golden Axe", "Hell 15 sin el alma Golden Axe", "Hell 15（沒有 Golden Axe 之魂）")),
        ("12:00", T("Dying to Death Sentence", "Morrendo para Death Sentence", "Muriendo por Death Sentence", "死於 Death Sentence")),
        ("13:10", mvp("Turtle General", "H15")), ("13:23", mvp("Randgris", "H15")),
        ("13:34", T("Endless", "Infinito", "Infinito", "無盡")), ("15:30", PACTS_CH),
        ("16:13", T("When to use Pact of Agony", "Quando usar o Pacto da Agonia", "Cuándo usar el Pacto de la Agonía", "何時用痛苦契約")), ("17:40", GEAR_CH),
        ("18:52", DISH_CH), ("19:20", CARDS_CH), ("21:29", T("Golden Axe: important note", "Golden Axe: nota importante", "Golden Axe: nota importante", "Golden Axe 重要說明")),
        ("23:40", T("Hell 15 with Oaths", "Hell 15 com Oaths", "Hell 15 con Oaths", "Hell 15 加誓約")), ("29:17", mvp("Turtle General")), ("29:35", mvp("Randgris")),
        ("31:11", T("Run finished", "Run terminada", "Partida terminada", "完成"))]),
    "aqhEUiJSenI": ("[PART 1] Midgard Survivors - Assassin Showcase (DANGER 1 to 8)", [
        ("0:00", INTRO), ("0:50", CITY), ("1:51", run("D1")), ("9:16", mvp("Baphomet", "D1")), ("11:20", CITY), ("13:12", STATS_CH), ("14:15", run("D3")),
        ("21:56", mvp("Eddga", "D3")), ("23:35", CITY), ("24:11", T("Nakurusa is in Payon", "O Nakurusa está em Payon", "Nakurusa está en Payon", "Nakurusa 在 Payon")),
        ("27:27", run("D5")), ("36:57", mvp("Eddga", "D5")), ("37:55", CITY), ("40:55", run("D8")), ("46:42", mvp("Moonlight Flower", "D8")),
        ("47:48", T("About part 2", "Sobre a parte 2", "Sobre la parte 2", "關於第 2 部"))]),
    "mNOpxZXipWg": ("[PART 2] Midgard Survivors - Assassin Showcase (HELL 10 & 15)", [
        ("0:00", INTRO), ("1:37", run("H10")), ("9:15", mvp("Mistress", "H10")), ("9:25", mvp("Randgris", "H10")),
        ("9:58", T("Kafra upgrades", "Upgrades da Kafra", "Mejoras de Kafra", "卡普拉強化")), ("10:28", PACTS_CH), ("10:50", DISH_CH), ("11:00", GEAR_CH), ("12:35", CARDS_CH),
        ("15:04", STATS_CH), ("16:51", T("Hell 15: epic gear + soul", "Hell 15: equipamento épico + alma", "Hell 15: equipo épico + alma", "Hell 15：史詩裝備＋靈魂")),
        ("20:31", mvp("Satan Morroc", "H15")), ("24:20", mvp("Dark Lord", "H15")), ("24:50", mvp("Randgris", "H15")),
        ("27:50", T("Next steps for the build", "Próximos passos da build", "Próximos pasos de la build", "流派的下一步")),
        ("30:00", T("Do the Endless Tower", "Faça a Endless Tower", "Haz la Endless Tower", "去打無盡之塔")),
        ("31:12", T("Hell 15: 4 legendary pieces + soul", "Hell 15: 4 peças lendárias + alma", "Hell 15: 4 piezas legendarias + alma", "Hell 15：4 件傳說＋靈魂")),
        ("35:44", mvp("Satan Morroc", "H15")), ("38:06", mvp("Dark Lord", "H15")), ("38:22", mvp("Randgris", "H15"))]),
    "mg16k7_rDNk": ("[PART 1] Midgard Survivors - Stalker Showcase (DANGER 1 to 8)", [
        ("0:00", INTRO), ("1:40", run("D1")), ("7:20", mvp("Baphomet", "D1")), ("7:48", mvp("Randgris", "D1")), ("9:19", prio_ch(1)), ("9:58", CITY),
        ("10:05", T("Kafra priority", "Prioridade na Kafra", "Prioridad en Kafra", "卡普拉優先順序")), ("11:30", run("D3")), ("17:05", mvp("Baphomet", "D3")),
        ("18:50", mvp("Randgris", "D3")), ("20:33", prio_ch(2)), ("23:00", run("D4")),
        ("29:39", T("Enchant Deadly Poison at last", "Enchant Deadly Poison, finalmente", "Enchant Deadly Poison, por fin", "終於拿到 Enchant Deadly Poison")),
        ("29:54", mvp("GTB", "D4")), ("30:16", mvp("Randgris", "D4")), ("31:07", prio_ch(3)), ("31:28", CITY),
        ("32:08", T("Mistakes were made here", "Aqui teve erro", "Aquí hubo errores", "這裡犯了錯")), ("32:37", T("Freeing Nakurusa", "Libertando o Nakurusa", "Liberando a Nakurusa", "解救 Nakurusa")),
        ("35:44", run("D5")), ("42:06", mvp("Eddga", "D5")), ("42:30", mvp("Valkyrie Reginleif", "D5")), ("43:05", prio_ch(4)), ("45:00", ALBUM), ("47:39", run("D8")),
        ("54:00", mvp("Orc Hero", "D8")), ("54:15", mvp("Randgris", "D8")), ("54:30", T("City and pets", "Cidade e pets", "Ciudad y mascotas", "城裡與寵物")),
        ("57:00", T("Preparing for Hell 15", "Preparação para o Hell 15", "Preparación para Hell 15", "準備 Hell 15"))]),
    "EUT0HJJr8XI": ("[PART 1] Midgard Survivors - Creator Showcase (DANGER 3 to 9)", [
        ("0:00", INTRO), ("1:22", run("D3")), ("10:18", mvp("Baphomet", "D3")), ("10:36", mvp("Randgris", "D3")), ("11:29", prio_ch(1)), ("12:16", CITY),
        ("14:22", run("D6")), ("23:00", mvp("Eddga", "D6")), ("23:27", mvp("Randgris", "D6")), ("23:50", prio_ch(2)), ("24:42", CITY), ("24:52", NAKU),
        ("26:40", T("Kafra and album card reminder", "Lembrete da Kafra e do álbum", "Recordatorio de Kafra y del álbum", "卡普拉與卡冊提醒")), ("27:40", run("D9")),
        ("34:54", mvp("Kraken", "D9")), ("35:30", mvp("Randgris", "D9")), ("36:41", prio_ch(3)), ("37:10", ALBUM),
        ("37:20", T("Upgrade your purple items", "Melhore seus itens roxos", "Mejora tus objetos morados", "強化紫色裝備")),
        ("38:20", T("Quests and upgrades reminder", "Lembrete de quests e upgrades", "Recordatorio de misiones y mejoras", "任務與強化提醒"))]),
}
JUMP = T("Jump to", "Pular para", "Saltar a", "跳到")


def video(vid, L):
    title, ch = VIDEOS[vid]
    out = (f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{vid}?enablejsapi=1&amp;rel=0" title="{html.escape(title)}" loading="lazy" '
           f'allow="accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>')
    if ch:
        out += f'<div class="vchap" aria-label="{JUMP[L]}"><small>{JUMP[L]}</small>' + "".join(
            f'<button type="button" class="btn vjump" data-t="{ts(t)}"><b>{t}</b> {esc(n[L])}</button>' for t, n in ch) + "</div>"
    return out


# ------------------------------------------------------------------ run pages
RUNS = {
    "paladin-intermediate": dict(
        codes=["JSDEQ89C", "A1B86Z75"], videos=["Lpv4MQ99nTQ"], icon=("skill", "martyrs_reckoning"),
        title=T("Paladin: Intermediate (Hell 15)", "Paladin: Intermediário (Hell 15)", "Paladin: Intermedio (Hell 15)", "Paladin：中階（Hell 15）"),
        lead=T("Martyr's Reckoning on your basic attack, with the gear of a real Hell 15 run. Two runs: Martyr + Grand Cross, and Martyr + Spear Quicken.",
               "Martyr's Reckoning no ataque básico, com o equipamento de uma run de verdade no Hell 15. Duas runs: Martyr + Grand Cross e Martyr + Spear Quicken.",
               "Martyr's Reckoning en el ataque básico, con el equipo de una partida real en Hell 15. Dos partidas: Martyr + Grand Cross y Martyr + Spear Quicken.",
               "普攻走 Martyr's Reckoning，裝備來自真實的 Hell 15 通關。兩場：Martyr + Grand Cross，以及 Martyr + Spear Quicken。"),
        names=[T("Martyr + Grand Cross", "Martyr + Grand Cross", "Martyr + Grand Cross", "Martyr + Grand Cross"),
               T("Martyr + Spear Quicken", "Martyr + Spear Quicken", "Martyr + Spear Quicken", "Martyr + Spear Quicken")],
        btn=["Grand Cross", "Spear Quicken"], how=["martyrs_reckoning", "grand_cross", "spear_quicken"], notes=[]),
    "whitesmith-intermediate": dict(
        codes=["RY8F516F", "Z94PX5RM", "YGYPAV3M"], videos=["uEnzSsWkS8w", "fX2DXEsJkdk"], icon=("skill", "mammonite"),
        title=T("Mammonite Whitesmith: Intermediate (Hell 15)", "Whitesmith de Mammonite: Intermediário (Hell 15)", "Whitesmith de Mammonite: Intermedio (Hell 15)", "Mammonite Whitesmith：中階（Hell 15）"),
        lead=T("Mammonite EX cast by you and by your cards, on a Tomahawk that Oridecon Research takes from +8 to +20 in the run. Three Hell 15 runs, with and without the Golden Axe soul.",
               "Mammonite EX lançado por você e pelas suas cartas, com um Tomahawk que o Oridecon Research leva de +8 a +20 na run. Três runs de Hell 15, com e sem a alma Golden Axe.",
               "Mammonite EX lanzado por ti y por tus cartas, con un Tomahawk que Oridecon Research lleva de +8 a +20 en la partida. Tres partidas de Hell 15, con y sin el alma Golden Axe.",
               "由你與卡片施放 Mammonite EX，Tomahawk 由 Oridecon Research 在遊戲中從 +8 升到 +20。三場 Hell 15，有與沒有 Golden Axe 之魂。"),
        names=[T("After the 0.2.13 fix, Oath 23", "Depois da correção do 0.2.13, Oath 23", "Tras la corrección de 0.2.13, Oath 23", "0.2.13 修正後，Oath 23"),
               T("Golden Axe soul, Oath 23 (0.2.12)", "Alma Golden Axe, Oath 23 (0.2.12)", "Alma Golden Axe, Oath 23 (0.2.12)", "Golden Axe 之魂，Oath 23（0.2.12）"),
               T("Soul of Ktullanux (0.2.12)", "Soul of Ktullanux (0.2.12)", "Soul of Ktullanux (0.2.12)", "Soul of Ktullanux（0.2.12）")],
        btn=["0.2.13", "Golden Axe", "Ktullanux"], how=["mammonite", "over_thrust", "meltdown"],
        notes=[T("Remove Discount after Mammonite EX, or if you are not running the Golden Axe soul.", "Tire o Discount depois do Mammonite EX, ou se não estiver usando a alma Golden Axe.",
                 "Quita Discount después de Mammonite EX, o si no usas el alma Golden Axe.", "拿到 Mammonite EX 之後，或沒用 Golden Axe 之魂時，拿掉 Discount。"),
               T("Pact of Agony: use it with the Golden Axe soul plus bleed, burn or poison.", "Pacto da Agonia: use com a alma Golden Axe mais sangramento, queimadura ou veneno.",
                 "Pacto de la Agonía: úsalo con el alma Golden Axe más sangrado, quemadura o veneno.", "痛苦契約：搭配 Golden Axe 之魂與流血、燃燒或中毒使用。"),
               T("The 0.2.12 runs (Elemental Combo) are from before a bug fix; the newest run is the one that works after it.",
                 "As runs de 0.2.12 (Elemental Combo) são de antes de uma correção de bug; a run mais nova é a que funciona depois dela.",
                 "Las partidas de 0.2.12 (Elemental Combo) son de antes de una corrección de bug; la más nueva es la que funciona después.",
                 "0.2.12 的場次（Elemental Combo）是修正錯誤之前的；最新一場才是修正後可用的。")]),
    "assassin-cross-intermediate": dict(
        codes=["KB376VKY"], videos=["mNOpxZXipWg"], icon=("skill", "edp"),
        title=T("Poison Assassin Cross: Intermediate (Hell 15)", "Assassin Cross de Veneno: Intermediário (Hell 15)", "Assassin Cross de Veneno: Intermedio (Hell 15)", "毒系 Assassin Cross：中階（Hell 15）"),
        lead=T("Two Venom Knives, Envenom EX poison and the Infiltrator soul, from a Hell 15 run.", "Duas Venom Knives, veneno do Envenom EX e a alma Infiltrator, de uma run de Hell 15.",
               "Dos Venom Knives, veneno de Envenom EX y el alma Infiltrator, de una partida de Hell 15.", "兩把 Venom Knife、Envenom EX 的毒與 Infiltrator 之魂，來自 Hell 15 通關。"),
        names=[T("Hell 15", "Hell 15", "Hell 15", "Hell 15")], how=["envenom", "edp", "sonic_blow"],
        notes=[T("With the 2-piece Diabolus set, take the Ifrit card out of the album and put Argiope or Thanatos.", "Com o set Diabolus de 2 peças, tire a carta Ifrit do álbum e coloque Argiope ou Thanatos.",
                 "Con el set Diabolus de 2 piezas, saca la carta Ifrit del álbum y pon Argiope o Thanatos.", "有 2 件 Diabolus 套裝時，把卡冊的 Ifrit 換成 Argiope 或 Thanatos。"),
               T("Kafra upgrades were all at max in this run, and the next step after it is the Endless Tower.", "Os upgrades da Kafra estavam todos no máximo nesta run, e o próximo passo depois dela é a Endless Tower.",
                 "Las mejoras de Kafra estaban todas al máximo en esta partida, y el siguiente paso es la Endless Tower.", "這場的卡普拉強化全滿，下一步是無盡之塔。")]),
    "spirit-handler-advanced": dict(
        codes=["XPGDSCCS"], videos=["EmSQLoOI1p8"], icon=("skill", "scar_of_tarou"),
        title=T("Spirit Handler: 120 Emperiums", "Spirit Handler: 120 Emperiums", "Spirit Handler: 120 Emperiums", "Spirit Handler：120 個 Emperium"),
        lead=T("The Scar of Tarou and Picky Peck build that did 120 Emperiums on patch 0.2.13 (rank 2 Spirit Handler). Full S grade, perfect Star Potential and Wings of Hel.",
               "A build de Scar of Tarou e Picky Peck que fez 120 Emperiums no patch 0.2.13 (rank 2 de Spirit Handler). Tudo grade S, Star Potential perfeito e Wings of Hel.",
               "La build de Scar of Tarou y Picky Peck que hizo 120 Emperiums en el parche 0.2.13 (rank 2 de Spirit Handler). Todo grado S, Star Potential perfecto y Wings of Hel.",
               "0.2.13 打出 120 個 Emperium 的 Scar of Tarou 與 Picky Peck 流派（Spirit Handler 第 2 名）。全 S 級、完美星之潛能與 Wings of Hel。"),
        names=[T("120 Emperiums", "120 Emperiums", "120 Emperiums", "120 Emperiums")], how=["scar_of_tarou", "picky_peck", "bunch_of_shrimp"], notes=[]),
    "stalker-advanced": dict(
        codes=["SIM-STALKER"], videos=[], icon=("skill", "back_stab"),
        title=T("Ifrit Mask Stalker", "Ifrit Mask Stalker", "Ifrit Mask Stalker", "Ifrit Mask Stalker"),
        lead=T("Back Stab EX and its bleed, with Plagiarism holding 4 copies: Signum Crucis, Meltdown, Weapon Perfection and Assassin Cross of Sunset. 129.5 Emperiums in our simulator; not tested in game yet.",
               "Back Stab EX e o sangramento dele, com o Plagiarism segurando 4 cópias: Signum Crucis, Meltdown, Weapon Perfection e Assassin Cross of Sunset. 129,5 Emperiums no nosso simulador; ainda não testada no jogo.",
               "Back Stab EX y su sangrado, con Plagiarism guardando 4 copias: Signum Crucis, Meltdown, Weapon Perfection y Assassin Cross of Sunset. 129,5 Emperiums en nuestro simulador; aún sin probar en el juego.",
               "Back Stab EX 與其流血，剽竊保留 4 個複製：Signum Crucis、Meltdown、Weapon Perfection 與 Assassin Cross of Sunset。模擬器 129.5 個 Emperium，尚未實測。"),
        names=[T("Simulated", "Simulada", "Simulada", "模擬")], how=["back_stab", "signum_crucis", "meltdown"], notes=[]),
}
SLOTN = dict(C.SLOTN, mid=T("Upper face", "Rosto (cima)", "Cara (arriba)", "臉上"), low=T("Lower face", "Rosto (baixo)", "Cara (abajo)", "臉下"),
             wings=T("Wings", "Asas", "Alas", "翅膀"), acc1=T("Accessory 1", "Acessório 1", "Accesorio 1", "飾品 1"), acc2=T("Accessory 2", "Acessório 2", "Accesorio 2", "飾品 2"))
ORDER = ["weapon", "shield", "head", "mid", "low", "armor", "garment", "shoes", "acc1", "acc2", "wings", "soul"]
STAT_FULL = {"Strength": "str", "Agility": "agi", "Vitality": "vit", "Intelligence": "int", "Dexterity": "dex", "Luck": "luk"}
TOC = [("about", T("This build", "Esta build", "Esta build", "這個流派")), ("gear", T("Gear", "Equipamento", "Equipo", "裝備")),
       ("cards", T("Cards, album, pet and Plagiarism", "Cartas, álbum, pet e Plagiarism", "Cartas, álbum, mascota y Plagiarism", "卡片、卡冊、寵物與剽竊")),
       ("skills", T("Skills and stats", "Skills e atributos", "Habilidades y atributos", "技能與能力值")),
       ("priority", T("Upgrade priority", "Prioridade de upgrades", "Prioridad de mejoras", "強化優先順序")),
       ("run", T("Pacts and dishes", "Pactos e pratos", "Pactos y platos", "契約與料理")),
       ("damage", T("What did the damage", "O que deu o dano", "Qué hizo el daño", "傷害來源"))]


def rid(r):
    """Upgrade id of an export row: stats by their full name, skills by icon (EX rows point to the base skill)."""
    if r["name"] in STAT_FULL: return STAT_FULL[r["name"]]
    return (r.get("icon") or "").split("/")[-1]


def auto(d):
    """(priority rows, banished ids, favourites) of the export. Banished = gone or stats out, minus what was banished at its limit."""
    rows = d["auto"]["rows"]
    at_limit = {rid(r) for r in rows if r["ban"]}
    drop = [rid(r) for r in rows if r["out"] and not r["ban"]] + [rid(g) for g in d["auto"]["gone"]]
    ban = [x for x in dict.fromkeys(drop) if x and x not in at_limit]
    prio = [r for r in rows if rid(r) not in ban]
    in_prio = {rid(r) for r in prio}
    favs = [rid(f) for f in d["auto"]["favs"]]
    return prio, [b for b in ban if b not in in_prio], favs


def up_name(i): return i.upper() if i in STAT_FULL.values() else nm("skills", i)


def skill_name(sid):
    base = sid[:-2] if sid.endswith("_x") else sid
    return nm("skills", base) + (" EX" if sid.endswith("_x") else ""), base


def pot_text(p, L):
    x = PL["pot"].get(p["k"])
    if not x: return esc(p["k"])
    v = x["v"][int(p["t"]) - 1]; n = v * 100 if "%%" in x["txt"]["en"] else v
    return esc(x["txt"][L].replace("%s", ("%.1f" % n).rstrip("0").rstrip("."), 1).replace("%%", "%"))


def trait_text(t, L):
    if not t: return "—"
    x = PL["traits"][t]; n = x.get("n", x)
    return n.get(L, n["en"]) if L == "zh" else n["en"]


def clock(s): return "%d:%02d" % (s // 60, s % 60)


def refine_text(d, s, g):
    """Refine at the start of the run and, when it grew (Oridecon Research), at the end."""
    a, b = d["start"].get(s, g["refine"]), g["refine"]
    return "" if not b else (f"+{b}" if a >= b else f"+{a} → +{b}")


LEFT = T("Left hand", "Mão esquerda", "Mano izquierda", "左手")


def slot_name(s, iid, L):
    """A second weapon sits in the shield slot: call it the left hand."""
    return LEFT[L] if s == "shield" and (PL["items"].get(iid) or {}).get("s") == "weapon" else SLOTN[s][L]


def gear_html(d, L):
    tr = lambda *a: T(*a)[L]; st = d["state"]
    out = ""
    for s in ORDER:
        g = st["gear"].get(s)
        if not g: continue
        iid = "sword_wings" if g["id"] == "hel_wings" and "hel_wings" not in PL["items"] else g["id"]
        it = PL["items"].get(iid, {}); name = it.get("n", g["id"])
        rar = {"l": tr("Legendary", "Lendária", "Legendaria", "傳說"), "u": tr("Unique", "Única", "Única", "獨特"),
               "s": tr("Legendary soul", "Alma lendária", "Alma legendaria", "傳說之魂")}.get(it.get("r"), "")
        sub = " · ".join(x for x in (refine_text(d, s, g), (tr("grade S", "grade S", "grado S", "S 級") if g.get("grade") == 5 else ""), rar) if x)
        cc = collections.Counter(g.get("cards") or [])
        chips = "".join(f'<span class="cd">{ico("card", c, "cardic")}<b>{n}×</b> {esc(nm("cards", c).replace(" Card", ""))}</span>' for c, n in cc.items()) or "—"
        pots = " · ".join(f"{n}× {x}" if n > 1 else x for x, n in collections.Counter(pot_text(p, L) for p in g.get("pot") or []).items())
        line = "" if s == "soul" else (f'<div class="gt"><span>Trait</span> {trait_text(g.get("trait"), L)}'
                                       + (f' &nbsp; <span class="purple">Star Potential</span> {pots}' if pots else "") + "</div>")
        out += (f'<div class="g"><div class="gh">{ico("item", iid)}<div><div class="slot">{slot_name(s, iid, L)}</div><div class="gn">{esc(name)}</div><div class="gs">{sub}</div></div></div>'
                f'<div class="gc">{chips}</div>{line}' + (f'<div class="why">{esc(desc("items", iid, L))}</div>' if desc("items", iid, L) else "") + "</div>")
    return out


def cards_table(st, L):
    tr = lambda *a: T(*a)[L]
    cc = collections.Counter(c for g in st["gear"].values() for c in g.get("cards") or [])
    rows = "".join(f'<tr><td>{ico("card", c, "cardic")} <b>{esc(nm("cards", c).replace(" Card", ""))}</b></td><td class="n">{n}</td><td>{esc(desc("cards", c, L))}</td></tr>'
                   for c, n in cc.most_common())
    return (f'<div class="tw"><table><thead><tr><th>{tr("Card in gear", "Carta no equipamento", "Carta en el equipo", "裝備上的卡片")}</th><th>×</th>'
            f'<th>{tr("Effect", "Efeito", "Efecto", "效果")}</th></tr></thead><tbody>{rows}</tbody></table></div>')


def prio_html(d, L):
    tr = lambda *a: T(*a)[L]
    prio, ban, favs = auto(d)
    nolim, yes = tr("no limit", "sem limite", "sin límite", "無上限"), tr("yes", "sim", "sí", "是")
    rows = "".join(f"<tr><td class='n'>{i + 1}</td><td>{ico('skill', rid(r), 'small') if r['name'] not in STAT_FULL else ''} <b>{esc(up_name(rid(r)))}</b></td>"
                   f"<td class='n'>{r['lim'] or nolim}</td><td class='n'>{yes if r['ban'] else '—'}</td></tr>" for i, r in enumerate(prio))
    pills = "".join(f'<span class="pill x">{esc(up_name(b))}</span>' for b in ban)
    fv = " · ".join(f'{ico("skill", f, "small")} <b>{esc(up_name(f))}</b>' for f in favs)
    fav_box = f'<div class="box y" style="margin-top:10px"><b>{tr("Favourites", "Favoritos", "Favoritos", "最愛")}:</b> {fv}</div>' if fv else ""
    return (f'<div class="two prio"><div><div class="tw"><table><thead><tr><th>#</th><th>Upgrade</th><th>{tr("Level limit", "Limite", "Límite", "上限")}</th>'
            f'<th>{tr("Banish at limit", "Banir no limite", "Desterrar al límite", "達上限放逐")}</th></tr></thead><tbody>{rows}</tbody></table></div></div>'
            f'<div><h3>{tr("Banished", "Banidos", "Desterrados", "放逐")}</h3><div class="pills">{pills}</div>{fav_box}</div></div>')


def run_facts(d, L):
    tr = lambda *a: T(*a)[L]
    r = d["run"]
    if d.get("sim"):
        return " · ".join([tr("<b>Emperium Festival</b> in our simulator", "<b>Emperium Festival</b> no nosso simulador", "<b>Emperium Festival</b> en nuestro simulador", "模擬器中的 <b>Emperium Festival</b>"),
                           f'<b>{d["emperiums"]:.1f} Emperiums</b>', tr("patch", "patch", "parche", "版本") + f' {d["ver"]}', "Base Lv <b>%d</b>" % d["hero"]["level"]])
    bits = [f'<b>{r["danger_name"]}</b>', esc(r["stage_name"])]
    if r.get("frenzy"): bits.append("Frenzy ×2")
    if r.get("oath"): bits.append(f'<b>Oath {r["oath"]}</b>')
    bits += [tr("patch", "patch", "parche", "版本") + f' {d["ver"]}', tr("time", "tempo", "tiempo", "時間") + f' <b>{clock(r["time"])}</b>',
             "Base Lv <b>%d</b>" % d["hero"]["level"], f'{r["mvps"]} MVPs', tr("{:,} kills", "{:,} abates", "{:,} muertes", "{:,} 擊殺").format(r["kills"]).replace(",", "." if L in ("pt", "es") else ",")]
    return " · ".join(bits)


def chips(kind, ids): return " · ".join(f'{ico(kind, i)} <b>{esc(nm(TABLE[kind], i))}</b>' for i in ids)


def body_run(gid, L):
    tr = lambda *a: T(*a)[L]
    p = RUNS[gid]; ds = [load(c) for c in p["codes"]]; d = ds[0]; st = d["state"]; many = len(ds) > 1
    H = {i: x[L] for i, x in TOC}
    toc = f'<nav class="toc" aria-label="Contents"><b>{tr("Contents", "Conteúdo", "Contenido", "目錄")}</b>' + "".join(f'<a href="#{L}-{i}">{x[L]}</a>' for i, x in TOC) + "</nav>"
    hd = lambda i: f"<h3>{p['names'][i][L]}</h3>" if many else ""
    proof = "".join(f'<li>{"<b>" + p["names"][i][L] + "</b>: " if many else ""}{run_facts(x, L)}</li>' for i, x in enumerate(ds))
    how = "".join(f'<div><b>{i + 1}</b><span class="t">{ico("skill", k, "small")} {esc(nm("skills", k))}</span>{esc(desc("skills", k, L) or desc("plag", k, L))}</div>' for i, k in enumerate(p["how"]))
    notes = "".join(f"<li>{n[L]}</li>" for n in p["notes"])
    notes = f'<div class="box y"><h3>{tr("From the video", "Do vídeo", "Del video", "影片重點")}</h3><ul>{notes}</ul></div>' if notes else ""
    vids = "".join(video(v, L) for v in p["videos"])
    skills = ""
    for i, x in enumerate(ds):
        rows = "".join(f"<tr><td>{ico('skill', skill_name(s)[1], 'small')} <b>{esc(skill_name(s)[0])}</b></td><td class='n'>{lv}</td></tr>" for s, lv in sorted(x["skills"], key=lambda z: -z[1]))
        stats = " · ".join(f"{k.upper()} <b>{v}</b>" for k, v in x["stats"])
        skills += (f'<div>{hd(i)}<div class="tw"><table><thead><tr><th>Skill</th><th>{tr("Level", "Nível", "Nivel", "等級")}</th></tr></thead><tbody>{rows}</tbody></table></div>'
                   f'<div class="box g">{stats}</div></div>')
    ore = ""
    if any(k == "oridecon_research" for k, _ in d["skills"]):
        ore = '<div class="box y">' + ico("skill", "oridecon_research", "small") + " " + tr(
            "<b>Oridecon Research</b> refines your gear during the run with the ores you pick up, past +10 and up to +20 at level 5. It only lasts for the run: you start with +8 on the weapon and +7 on the rest.",
            "O <b>Oridecon Research</b> refina o seu equipamento durante a run com os minérios que você pega, passando de +10 até +20 no nível 5. Vale só na run: você começa com +8 na arma e +7 no resto.",
            "<b>Oridecon Research</b> refina tu equipo durante la partida con los minerales que recoges, pasando de +10 hasta +20 en nivel 5. Solo dura la partida: empiezas con +8 en el arma y +7 en el resto.",
            "<b>Oridecon Research</b> 會用撿到的礦石在遊戲中精煉裝備，可超過 +10，5 級時最高 +20。只在該場有效：開場武器 +8、其餘 +7。") + "</div>"
    extra = ""
    for i, x in enumerate(ds[1:], 1):
        a, b = st["gear"], x["state"]["gear"]; diff = []
        for s in ORDER:
            ga, gb = a.get(s), b.get(s)
            sig = lambda g: None if not g else (g["id"], g["refine"], g.get("trait"), tuple(g.get("cards") or []))
            if sig(ga) != sig(gb):
                if not gb: diff.append(f'{SLOTN[s][L]}: {tr("empty", "vazio", "vacío", "空")}'); continue
                cc = collections.Counter(gb.get("cards") or [])
                diff.append(f'{SLOTN[s][L]}: {ico("item", gb["id"], "small")} <b>{esc(nm("items", gb["id"]))}</b>' + (" " + refine_text(x, s, gb))
                            + (f' ({trait_text(gb.get("trait"), L)})' if gb.get("trait") else "")
                            + ("".join(f' {ico("card", c, "cardic")}{n}× {esc(nm("cards", c).replace(" Card", ""))}' for c, n in cc.items())
                               if not ga or cc != collections.Counter(ga.get("cards") or []) else ""))
        extra += f'<div class="box"><h3>{p["names"][i][L]}: {tr("what changes", "o que muda", "qué cambia", "差異")}</h3><ul>' + "".join(f"<li>{x_}</li>" for x_ in diff) + "</ul></div>"
    per = lambda f: "".join(f"<div>{hd(i)}{f(x)}</div>" for i, x in enumerate(ds))
    same = lambda k: len({json.dumps(x["state"][k]) for x in ds}) == 1
    show = lambda k, f: f(d) if same(k) else per(f)
    album = show("album", lambda x: " · ".join(f'{ico("card", c, "cardic")} {esc(nm("cards", c).replace(" Card", ""))}' for c in x["state"]["album"]))
    plag = chips("skill", st["plag"]) if st["plag"] else tr("none", "nenhum", "ninguno", "無")
    dmg = ""
    for i, x in enumerate(ds):
        rows = sorted((r for r in x["dmg"] if r[3] > 0), key=lambda r: -r[3]); tot = sum(r[3] for r in rows) or 1
        dmg += (f'<div>{hd(i)}<div class="tw"><table><thead><tr><th>{tr("Source", "Fonte", "Fuente", "來源")}</th><th>{tr("Damage to bosses", "Dano em chefes", "Daño a jefes", "對首領傷害")}</th></tr></thead><tbody>'
                + "".join(f"<tr><td>{esc(r[0])}</td><td class='n'>{100 * r[3] / tot:.1f}%</td></tr>" for r in rows[:7] if r[3] / tot >= 0.0005) + "</tbody></table></div></div>")
    wrap = lambda s: f'<div class="two">{s}</div>' if many else s
    return f"""{toc}
<header class="hero">{ico(*p['icon'], 'heroic')}<div><h1>{p['title'][L]}</h1><p>{p['lead'][L]}</p></div></header>

<section id="{L}-about"><h2>{H['about']}</h2>
<div class="box g"><h3>{tr("The runs", "As runs", "Las partidas", "場次") if many else tr("The run", "A run", "La partida", "場次")}</h3><ul>{proof}</ul>
<p class="muted">{tr("This build came from our optimizer and simulator. It has not been tested in game yet.", "Esta build saiu do nosso otimizador e simulador. Ainda não foi testada no jogo.", "Esta build salió de nuestro optimizador y simulador. Aún no se probó en el juego.", "此流派來自我們的優化器與模擬器，尚未實測。") if d.get("sim") else tr("The build data on this page comes from the game's own export of the run.", "Os dados da build nesta página vêm do export da run feito pelo próprio jogo.", "Los datos de la build en esta página vienen del export de la partida del propio juego.", "本頁流派資料來自遊戲匯出的該場資料。")}</p></div>
<div class="flow">{how}</div>
{notes}{vids}
</section>

<section id="{L}-gear"><h2>{H['gear']}</h2>{hd(0)}<div class="grid">{gear_html(d, L)}</div>{ore}{extra}</section>

<section id="{L}-cards"><h2>{H['cards']}</h2>{cards_table(st, L)}
<div class="box"><h3>{tr("Album", "Álbum", "Álbum", "卡冊")}</h3>{album}</div>
<div class="two"><div class="box"><h3>Pet</h3>{ico("pet", st["pet"])} <b>{esc(nm("pets", st["pet"]))}</b><br><span class="muted">{esc(desc("pets", st["pet"], L))}</span></div>
<div class="box"><h3>Plagiarism</h3>{plag}</div></div></section>

<section id="{L}-skills"><h2>{H['skills']}</h2><p class="muted">{tr("Target levels for the end of the run.", "Níveis-alvo no fim da run.", "Niveles objetivo al final de la partida.", "該場結束時的目標等級。") if d.get("sim") else tr("Final levels of the run.", "Níveis finais da run.", "Niveles finales de la partida.", "結束時的等級。")}</p>{wrap(skills)}</section>

<section id="{L}-priority"><h2>{H['priority']}</h2><p class="muted">{tr("Suggested auto level-up list, in order. A stat limit is the stat value to reach in the run.", "Lista de auto level-up sugerida, na ordem. O limite de um atributo é o valor a chegar na run.", "Lista de auto level-up sugerida, en orden. El límite de un atributo es el valor a alcanzar en la partida.", "建議的自動升級清單（依順序）。能力值上限是該場要達到的數值。") if d.get("sim") else tr("The auto level-up list of the run, in order.", "A lista de auto level-up da run, na ordem.", "La lista de auto level-up de la partida, en orden.", "該場的自動升級清單（依順序）。")}</p>
{"".join(hd(i) + prio_html(x, L) for i, x in enumerate(ds))}</section>

<section id="{L}-run"><h2>{H['run']}</h2><div class="two">
<div class="box"><h3>{tr("Pacts", "Pactos", "Pactos", "契約")}</h3>{show("pacts", lambda x: chips("pact", x["state"]["pacts"]))}</div>
<div class="box"><h3>{tr("Dishes", "Pratos", "Platos", "料理")}</h3>{show("dishes", lambda x: chips("dish", x["state"]["dishes"]))}</div></div></section>

<section id="{L}-damage"><h2>{H['damage']}</h2><p class="muted">{tr("Share of the damage on the Emperium in the simulator.", "Parte do dano no Emperium, no simulador.", "Parte del daño al Emperium, en el simulador.", "模擬器中對 Emperium 的傷害佔比。") if d.get("sim") else tr("From the in-game damage meter of the run, bosses only.", "Do medidor de dano do jogo na run, só chefes.", "Del medidor de daño del juego en la partida, solo jefes.", "來自該場遊戲內傷害統計，僅首領。")}</p>{wrap(dmg)}</section>"""


# ------------------------------------------------------------------ beginner pages
BEG = {
    "whitesmith-beginner": dict(base="merchant", br="job2", videos=[("bVS4m9SFWwc", None)], icon=("skill", "mammonite"), nxt="whitesmith-intermediate",
                                span=T("Danger 1 to 8", "Perigo 1 a 8", "Peligro 1 a 8", "危險度 1 到 8"), notes=[]),
    "assassin-cross-beginner": dict(base="thief", br="job2", icon=("skill", "envenom"), nxt="assassin-cross-intermediate",
                                    videos=[("aqhEUiJSenI", T("Part 1: Danger 1 to 8", "Parte 1: Perigo 1 a 8", "Parte 1: Peligro 1 a 8", "第 1 部：危險度 1 到 8")),
                                            ("mNOpxZXipWg", T("Part 2: Hell 10 and 15", "Parte 2: Hell 10 e 15", "Parte 2: Hell 10 y 15", "第 2 部：Hell 10 與 15"))],
                                    span=T("Danger 1 to Hell 15", "Perigo 1 ao Hell 15", "Peligro 1 a Hell 15", "危險度 1 到 Hell 15"),
                                    notes=[T("Nakurusa is in Payon: free him and upgrade your weapons.", "O Nakurusa está em Payon: liberte-o e melhore suas armas.",
                                             "Nakurusa está en Payon: libéralo y mejora tus armas.", "Nakurusa 在 Payon：解救他並強化武器。")]),
    "stalker-beginner": dict(base="thief", br="job2_alt", videos=[("mg16k7_rDNk", None)], icon=("skill", "double_strafe"), nxt=None,
                             span=T("Danger 1 to 8", "Perigo 1 a 8", "Peligro 1 a 8", "危險度 1 到 8"),
                             notes=[T("Get the attack speed pact from Gray at the start.", "Pegue o pacto de velocidade de ataque com o Gray no começo.", "Consigue el pacto de velocidad de ataque con Gray al inicio.", "一開始就向 Gray 拿攻擊速度契約。"),
                                    T("Add Enchant Deadly Poison in Plagiarism.", "Coloque Enchant Deadly Poison no Plagiarism.", "Pon Enchant Deadly Poison en Plagiarism.", "在剽竊放 Enchant Deadly Poison。"),
                                    T("Danger 3: go for Payon Forest instead of Prontera (it frees Nakurusa), and take at least level 1 of the poison skill.",
                                      "Perigo 3: vá para a Payon Forest em vez de Prontera (ela liberta o Nakurusa) e pegue pelo menos o nível 1 da skill de veneno.",
                                      "Peligro 3: ve a Payon Forest en vez de Prontera (libera a Nakurusa) y toma al menos el nivel 1 de la habilidad de veneno.",
                                      "危險度 3：去 Payon Forest 而不是 Prontera（可解救 Nakurusa），並至少拿 1 級毒技能。"),
                                    T("Change arrows for each MVP. In the video: Holy for Baphomet, Crystal for GTB and Eddga, Silver for Randgris (Danger 4), Shadow for Valkyrie Reginleif, Fire on Danger 8.",
                                      "Troque a flecha para cada MVP. No vídeo: Holy no Baphomet, Crystal no GTB e na Eddga, Silver na Randgris (Perigo 4), Shadow na Valkyrie Reginleif, Fire no Perigo 8.",
                                      "Cambia las flechas según el MVP. En el video: Holy con Baphomet, Crystal con GTB y Eddga, Silver con Randgris (Peligro 4), Shadow con Valkyrie Reginleif, Fire en Peligro 8.",
                                      "依 MVP 換箭。影片中：Baphomet 用 Holy、GTB 與 Eddga 用 Crystal、Randgris（危險度 4）用 Silver、Valkyrie Reginleif 用 Shadow、危險度 8 用 Fire。")]),
    "creator-beginner": dict(base="merchant", br="job2_alt", videos=[("EUT0HJJr8XI", None)], icon=("skill", "acid_terror"), nxt=None,
                             span=T("Danger 3 to 9", "Perigo 3 a 9", "Peligro 3 a 9", "危險度 3 到 9"),
                             notes=[T("Keep Mammonite EX: it was missed against Randgris on Danger 9.", "Mantenha o Mammonite EX: ele fez falta contra a Randgris no Perigo 9.",
                                      "Mantén Mammonite EX: hizo falta contra Randgris en Peligro 9.", "保留 Mammonite EX：危險度 9 打 Randgris 時少了它。"),
                                    T("Upgrade your purple items, and remember the album cards.", "Melhore seus itens roxos e lembre das cartas do álbum.",
                                      "Mejora tus objetos morados y acuérdate de las cartas del álbum.", "強化紫色裝備，別忘了卡冊。")]),
}


def beg_names(p):
    b = GD["CLASSES"][p["base"]]; j = b[p["br"]]; o = b["job2_alt" if p["br"] == "job2" else "job2"]
    return b, j, j["trans"], o


BEG_TOC = [(i, x) for i, x in C.TOC]        # the same 11 sections as the Champion / High Priest beginner pages
BEG_TOC[4] = ("s5", T("The road to your class", "O caminho até a sua classe", "El camino hasta tu clase", "轉職之路"))
BEG_TOC[5] = ("s6", T("Two phases", "Duas fases", "Dos fases", "兩個階段"))


def body_beg(gid, L):
    tr = lambda *a: T(*a)[L]
    p = BEG[gid]; b, j, t, o = beg_names(p)
    base, job, trans, other = b["name"], j["name"], t["name"], o["name"]
    H = {i: x[L] for i, x in BEG_TOC}; n = {i: f"{k + 1}. " for k, (i, _) in enumerate(BEG_TOC)}
    H["s5"] = tr(f"The road to {trans}", f"O caminho até {trans}", f"El camino hasta {trans}", f"轉職 {trans} 之路")
    dn = DANGER[L]
    role = {"rebirth": T(f"<b>Rebirth: this is how you become {trans}.</b> See section 5.", f"<b>Rebirth: é assim que você vira {trans}.</b> Veja a seção 5.",
                         f"<b>Rebirth: así te conviertes en {trans}.</b> Mira la sección 5.", f"<b>轉生：這就是成為 {trans} 的方法。</b>見第 5 節。"),
            "refiner": T("Refine (+1 to +10) and grade.", "Refino (+1 a +10) e grade.", "Refinado (+1 a +10) y grado.", "精煉（+1 到 +10）與等級。"),
            "star_smith": T("Star Potential, and legendary souls for 10 Legendary Coins.", "Star Potential e almas lendárias por 10 Moedas lendárias.",
                            "Star Potential y almas legendarias por 10 Monedas legendarias.", "星之潛能，以及用 10 枚傳說硬幣兌換傳說之魂。")}
    npcs = ""
    for nid, por, name, title_es, stage, rl in C.NPCS:
        rl = role.get(nid, rl); title = NM.get("text:" + title_es, {}).get(LOC[L], title_es)
        badge = (f"<div class='lock'>{tr('Locked: quest in', 'Trancado: quest em', 'Bloqueado: misión en', '鎖定：任務在')} <b>{eng('stage:' + stage)}</b></div>" if stage
                 else f"<div class='open'>{tr('Open from the start', 'Aberto desde o começo', 'Abierto desde el inicio', '一開始就開放')}</div>")
        npcs += f"<div class='npc'><i class='ico i-{por} portrait'></i><div><b>{name}</b><div class='muted'>{html.escape(title)}</div>{badge}<p>{rl[L]}</p></div></div>"
    route = "".join(f'<span class="stop"><b>{ {"aldebaran": "Al De Baran", "schwarzwald": "Schwarzwald"}.get(r, r.title())}</b><small>{dn} {d}</small></span>' for r, d in REGIONS)
    runs = [x[L] for x in C.RUN[:5]] + [tr(f"You start as <b>{base}</b>. At <b>level 20</b> of a run you change job. {trans} is not open yet: you get there with a <b>Rebirth</b> (section 5).",
            f"Você começa de <b>{base}</b>. No <b>nível 20</b> da run troca de classe. O {trans} ainda não está aberto: você chega nele com um <b>Rebirth</b> (seção 5).",
            f"Empiezas como <b>{base}</b>. En el <b>nivel 20</b> de la partida cambias de oficio. {trans} aún no está abierto: llegas con un <b>Rebirth</b> (sección 5).",
            f"你從 <b>{base}</b> 開始，遊戲中<b>等級 20</b> 轉職。{trans} 一開始還沒開放，要透過<b>轉生</b>（見第 5 節）。")]
    vids = ""
    for vid, head in p["videos"]: vids += (f"<h3>{head[L]}</h3>" if head else "") + video(vid, L)
    notes = "".join(f"<li>{x[L]}</li>" for x in p["notes"])
    notes = f'<div class="box y"><h3>{tr("From the video", "Do vídeo", "Del video", "影片重點")}</h3><ul>{notes}</ul></div>' if notes else ""
    def table(ids):
        ids = [i for i in ids if i in PL["skills"] or i in PL["plag"]]
        return "".join(f'<tr><td>{ico("skill", i, "small")} <b>{esc(nm("skills", i))}</b></td><td>{esc(desc("skills", i, L) or desc("plag", i, L))}</td></tr>' for i in ids)

    def block(title, ids): return (f"<h3>{title}</h3><div class='tw'><table><tbody>{table(ids)}</tbody></table></div>") if ids else ""
    s0 = list(b["skills"]) + list(b["passives"])
    s1 = [x for x in list(j["skills"]) + list(j["passives"]) if x not in s0]
    s2 = [x for x in list(t["skills"]) + list(t["passives"]) if x not in s0 and x not in s1]
    skills = (f"<h3>{tr('Class skills', 'Skills da classe', 'Habilidades de la clase', '職業技能')}</h3><p class='muted'>"
              f"{tr('The game\u2019s own descriptions.', 'As descrições do próprio jogo.', 'Las descripciones del propio juego.', '遊戲內說明。')}</p>"
              + block(base, s0) + block(job, s1) + block(trans, s2))
    import content_beg_kits as KB
    rest = KB.sections(gid, sys.modules[__name__], L, n, H, dict(base=base, job=job, trans=trans, skills=skills, nxt=RUNS[p["nxt"]]["title"] if p["nxt"] else None))
    return f"""
<header class="hero">{ico(*p['icon'], 'heroic')}<div><h1>{tr(f"{trans}: Beginner Guide", f"{trans}: Guia do Iniciante", f"{trans}: Guía de principiante", f"{trans}：新手攻略")}</h1>
<p>{tr(f"From zero with a {base}: {job}, Rebirth and {trans}, with the author's run ({p['span']['en']}) on video.", f"Do zero com um {base}: {job}, Rebirth e {trans}, com a run do autor ({p['span']['pt']}) em vídeo.",
       f"Desde cero con un {base}: {job}, Rebirth y {trans}, con la partida del autor ({p['span']['es']}) en video.", f"從零開始的 {base}：{job}、轉生與 {trans}，附作者實戰影片（{p['span']['zh']}）。")}</p></div></header>
<nav class="toc"><b>{tr("In this guide", "Neste guia", "En esta guía", "本攻略內容")}</b>{''.join(f'<a href="#{L}-{i}">{n[i]}{x}</a>' for i, x in H.items())}</nav>

{notes}{vids}

<section id="{L}-s1"><h2>{n['s1']}{H['s1']}</h2><ol class="steps">{''.join(f'<li>{x}</li>' for x in runs)}</ol></section>

<section id="{L}-s2"><h2>{n['s2']}{H['s2']}</h2>
<p>{tr("Prontera is your town between runs. Four NPCs start <b>locked</b>: you free each one by finishing the quest on a map. Until then their spot is empty.",
       "Prontera é a sua cidade entre as runs. Quatro NPCs começam <b>trancados</b>: você libera cada um terminando a quest de um mapa. Até lá, o lugar deles fica vazio.",
       "Prontera es tu ciudad entre partidas. Cuatro NPC empiezan <b>bloqueados</b>: liberas a cada uno terminando la misión de un mapa. Hasta entonces su lugar está vacío.",
       "普隆德拉是你在各場遊戲之間的城鎮。有四個 NPC 一開始是<b>鎖住的</b>：在對應地圖完成任務才能解救他們。")}</p><div class="npcs">{npcs}</div></section>

<section id="{L}-s3"><h2>{n['s3']}{H['s3']}</h2>
<p>{tr("Every map has one quest. It shows up <b>1 minute into the run</b>: follow the arrow, talk to the NPC and do what they ask. Do all of them: they give NPCs, <b>recipes</b> for dishes, <b>pets</b> and <b>cards</b>. The rows marked ★ unlock a Prontera NPC: do those first.",
       "Cada mapa tem uma quest. Ela aparece <b>1 minuto depois do começo da run</b>: siga a seta, fale com o NPC e faça o que ele pede. Faça todas: elas dão NPCs, <b>receitas</b> de pratos, <b>pets</b> e <b>cartas</b>. As linhas com ★ liberam um NPC de Prontera: faça essas primeiro.",
       "Cada mapa tiene una misión. Aparece <b>1 minuto después de empezar la partida</b>: sigue la flecha, habla con el NPC y haz lo que pide. Hazlas todas: dan NPC, <b>recetas</b> de platos, <b>mascotas</b> y <b>cartas</b>. Las filas con ★ desbloquean un NPC de Prontera: hazlas primero.",
       "每張地圖都有一個任務，在<b>遊戲開始 1 分鐘後</b>出現：跟著箭頭找 NPC，完成他的要求。全部都要做：會給 NPC、<b>料理食譜</b>、<b>寵物</b>與<b>卡片</b>。標 ★ 的會解鎖普隆德拉 NPC，優先完成。")}</p>
<div class="tw"><table class="quests"><thead><tr><th>{tr('Opens at', 'Abre em', 'Se abre en', '開放於')}</th><th>{tr('Map', 'Mapa', 'Mapa', '地圖')}</th><th>Quest</th><th>{tr('Reward', 'Recompensa', 'Recompensa', '獎勵')}</th></tr></thead><tbody>{quest_rows(L)}</tbody></table></div></section>

<section id="{L}-s4"><h2>{n['s4']}{H['s4']}</h2><div class="ladder">
 <div class="rung"><b>{tr('Danger 1 → 15', 'Perigo 1 → 15', 'Peligro 1 → 15', '危險度 1 → 15')}</b><span>{tr('Beat a run on your highest Danger to open the next one.', 'Vença uma run no seu Perigo mais alto para abrir o próximo.', 'Gana una partida en tu Peligro más alto para abrir el siguiente.', '在你最高的危險度贏一場，就會開放下一級。')}</span></div>
 <div class="rung hot"><b>Hell 1 → 15</b><span>{tr('After Danger 15 comes Hell. Each win opens <b>2</b> levels at once. Hell 15 is the top.', 'Depois do Perigo 15 vem o Hell. Cada vitória abre <b>2</b> níveis de uma vez. Hell 15 é o máximo.', 'Después del Peligro 15 viene Hell. Cada victoria abre <b>2</b> niveles a la vez. Hell 15 es el máximo.', '危險度 15 之後是 Hell。每贏一次開放 <b>2</b> 級，Hell 15 為最高。')}</span></div></div>
<p>{tr("<b>New regions</b> open when you beat <b>any MVP</b> of the region before it, and each region needs a minimum Danger:", "<b>Novas regiões</b> abrem quando você vence <b>qualquer MVP</b> da região anterior, e cada região pede um Perigo mínimo:",
       "Las <b>regiones nuevas</b> se abren al vencer a <b>cualquier MVP</b> de la región anterior, y cada región pide un Peligro mínimo:", "擊敗前一個區域<b>任一 MVP</b> 就會開放<b>新區域</b>，每個區域有最低危險度：")}</p><div class="route">{route}</div></section>

<section id="{L}-s5"><h2>{n['s5']}{H['s5']}</h2><div class="flow">
 <span><b>1</b>{tr(f"<strong>{base}</strong>: every run starts here.", f"<strong>{base}</strong>: toda run começa aqui.", f"<strong>{base}</strong>: cada partida empieza aquí.", f"<strong>{base}</strong>：每場都從這裡開始。")}</span>
 <span><b>2</b>{tr(f"<strong>{job}</strong> at run level 20 (pick {job}, not {other}).", f"<strong>{job}</strong> no nível 20 da run (escolha {job}, não {other}).", f"<strong>{job}</strong> en el nivel 20 de la partida (elige {job}, no {other}).", f"遊戲中 20 級轉 <strong>{job}</strong>（不要選 {other}）。")}</span>
 <span><b>3</b>{tr("<strong>Rebirth</strong> at the Valkyrie in Prontera.", "<strong>Rebirth</strong> na Valkyrie em Prontera.", "<strong>Rebirth</strong> con la Valkyrie en Prontera.", "在普隆德拉找 Valkyrie <strong>轉生</strong>。")}</span>
 <span><b>4</b>{tr(f"<strong>{trans}</strong>: from now on, level 20 gives {trans}.", f"<strong>{trans}</strong>: daqui em diante, o nível 20 dá {trans}.", f"<strong>{trans}</strong>: desde ahora, el nivel 20 te da {trans}.", f"<strong>{trans}</strong>：之後每場 20 級都轉 {trans}。")}</span></div>
<div class="two"><div class="box y"><h3><i class="ico i-npc_valkyrie small"></i> {tr("What Rebirth needs", "O que o Rebirth pede", "Qué pide el Rebirth", "轉生條件")}</h3><ul>
<li>{tr(f"<b>{base} class level 30.</b> Class level grows with every {base} run you play (it is not the level inside a run).", f"<b>Nível de classe 30 no {base}.</b> O nível de classe sobe a cada run de {base} que você joga (não é o nível dentro da run).",
        f"<b>Nivel de clase 30 en {base}.</b> El nivel de clase sube con cada partida de {base} que juegas (no es el nivel dentro de la partida).", f"<b>{base} 職業等級 30。</b>每玩一場 {base} 都會提升（不是遊戲中的等級）。")}</li>
<li>{tr("<b>4 Ymir Fragments.</b> You get one every time you beat a map's MVP.", "<b>4 Fragmentos de Ymir.</b> Você ganha um toda vez que vence o MVP de um mapa.", "<b>4 Fragmentos de Ymir.</b> Ganas uno cada vez que vences al MVP de un mapa.", "<b>4 個尤米爾碎片。</b>每打倒一次地圖 MVP 就得到一個。")}</li></ul></div>
<div class="box g"><h3>{tr("What Rebirth gives", "O que o Rebirth dá", "Qué da el Rebirth", "轉生獎勵")}</h3><ul>
<li>{tr(f"{trans} at level 20, and +2 to all stats from the start.", f"{trans} no nível 20, e +2 em todos os atributos desde o começo.", f"{trans} en el nivel 20, y +2 a todos los atributos desde el inicio.", f"20 級可轉 {trans}，且一開始全能力 +2。")}</li>
<li>{tr("<b>The soul slot</b> and <b>+1 legendary</b> in your starting gear (2 in total).", "<b>O slot de alma</b> e <b>+1 lendária</b> no equipamento inicial (2 no total).", "<b>La ranura de alma</b> y <b>+1 legendaria</b> en tu equipo inicial (2 en total).", "<b>靈魂欄位</b>，以及起始裝備<b>多 1 件傳說</b>（共 2 件）。")}</li>
<li>{tr("+1 passive slot. The class level starts again at 1 (new cap 50).", "+1 slot de passiva. O nível de classe volta para 1 (novo máximo 50).", "+1 ranura de pasiva. El nivel de clase vuelve a 1 (nuevo máximo 50).", "+1 被動欄位。職業等級重新從 1 開始（新上限 50）。")}</li></ul></div></div></section>

{rest}"""


def body(L, gid): return body_run(gid, L) if gid in RUNS else body_beg(gid, L)


def icons():
    """Every icon the pages use -> planner icon file (bodies are rendered once to collect them)."""
    for gid in list(RUNS) + list(BEG): body("en", gid)
    return dict(USED)
