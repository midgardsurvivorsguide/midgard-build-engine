"""Beginner guides: the author's Danger 1 run on YouTube (channel furinguito) with a short proof box, like the Champion intermediate page."""

HEAD = {"en": "Watch the run: Danger 1", "pt": "Veja a run: Perigo 1", "es": "Mira la partida: Peligro 1", "zh": "觀看實戰：危險 1"}

RUNS = {
    "champion": ("b43K3YJ7NDo", "Midgard Survivors - Acolyte+Champion Showcase + Beginner Tips (Danger 1)", {
        "en": "Danger 1 with Frenzy ×2 on a reborn account (Class Lv 50, Kafra upgrades off, no gear): <b>Base Lv 33 and 2.0M damage at 7:00</b>. The video shows the path after Rebirth, where the job change offers Champion directly.",
        "pt": "Perigo 1 com Frenzy ×2 numa conta renascida (Class Lv 50, upgrades da Kafra desligados, sem equipamento): <b>Base Lv 33 e 2,0M de dano aos 7:00</b>. O vídeo mostra o caminho depois do Rebirth, em que a troca de classe já oferece o Champion.",
        "es": "Peligro 1 con Frenzy ×2 en una cuenta renacida (Class Lv 50, mejoras de Kafra apagadas, sin equipo): <b>Base Lv 33 y 2,0M de daño a los 7:00</b>. El video muestra el camino después del Rebirth, donde el cambio de clase ya ofrece Champion.",
        "zh": "危險 1、Frenzy ×2，轉生帳號（職業等級 50、關閉卡普拉升級、無裝備）：<b>7:00 時 Base Lv 33、傷害 2.0M</b>。影片為轉生後的路線，轉職直接出現 Champion。"}),
    "high_priest": ("pXrJkupAlIo", "Midgard Survivors - Acolyte+Priest Showcase + Beginner Tips (Danger 1)", {
        "en": "Danger 1 with Frenzy ×2 on a reborn account (Class Lv 50, Kafra upgrades off, no gear): <b>Base Lv 35 and 1.6M damage at 8:00</b>. The video shows the path after Rebirth, where the job change offers High Priest directly.",
        "pt": "Perigo 1 com Frenzy ×2 numa conta renascida (Class Lv 50, upgrades da Kafra desligados, sem equipamento): <b>Base Lv 35 e 1,6M de dano aos 8:00</b>. O vídeo mostra o caminho depois do Rebirth, em que a troca de classe já oferece o High Priest.",
        "es": "Peligro 1 con Frenzy ×2 en una cuenta renacida (Class Lv 50, mejoras de Kafra apagadas, sin equipo): <b>Base Lv 35 y 1,6M de daño a los 8:00</b>. El video muestra el camino después del Rebirth, donde el cambio de clase ya ofrece High Priest.",
        "zh": "危險 1、Frenzy ×2，轉生帳號（職業等級 50、關閉卡普拉升級、無裝備）：<b>8:00 時 Base Lv 35、傷害 1.6M</b>。影片為轉生後的路線，轉職直接出現 High Priest。"}),
    "kagerou": ("LTECqgu0yz8", "Midgard Survivors - Ninja Showcase + Beginner Tips (Danger 1)", {
        "en": "Danger 1 with Frenzy ×2 and no gear: <b>Base Lv 29 and 1.4M damage at 7:00</b>.",
        "pt": "Perigo 1 com Frenzy ×2 e sem equipamento: <b>Base Lv 29 e 1,4M de dano aos 7:00</b>.",
        "es": "Peligro 1 con Frenzy ×2 y sin equipo: <b>Base Lv 29 y 1,4M de daño a los 7:00</b>.",
        "zh": "危險 1、Frenzy ×2、無裝備：<b>7:00 時 Base Lv 29、傷害 1.4M</b>。"}),
}


# chapters from each video's description (the author's timestamps); names in EN / PT / ES / zh, game names kept in English
C = {
    "intro": ("Intro", "Introdução", "Introducción", "開場"),
    "start": ("Run start", "Começo da run", "Inicio de la partida", "開始遊戲"),
    "baphomet": ("Baphomet", "Baphomet", "Baphomet", "Baphomet"),
    "randgris": ("Randgris", "Randgris", "Randgris", "Randgris"),
    "saving": ("Saving gear", "Guardando equipamento", "Guardar equipo", "保存裝備"),
    "npcs": ("NPCs", "NPCs", "NPC", "NPC"),
    "why_end": ("Why end the run", "Por que encerrar a run", "Por qué terminar la partida", "為何結束這場"),
    "quests": ("Do all the quests!", "Faça todas as quests!", "¡Haz todas las misiones!", "完成所有任務！"),
    "roguelike": ("Roguelike upgrades", "Upgrades roguelike", "Mejoras roguelike", "Roguelike 升級"),
    "gear": ("Gear to choose", "Equipamento para escolher", "Equipo a elegir", "該選的裝備"),
    "next": ("What to focus on next", "No que focar depois", "En qué enfocarte después", "接下來的重點"),
    # Champion intermediate, Hell 15 showcase (the author's own names, memes kept)
    "prep": ("Preparation", "Preparação", "Preparación", "準備"),
    "fighting": ("Fighting for my life", "Lutando pela vida", "Luchando por mi vida", "拚命求生"),
    "died1": ("Died once", "Morri uma vez", "Morí una vez", "死了一次"),
    "died2": ("Died twice", "Morri duas vezes", "Morí dos veces", "死了兩次"),
    "restart": ("Restart", "Recomeço", "Reinicio", "重新開始"),
    "madge": ("Madge", "Madge", "Madge", "Madge"),
    "died3": ("Died again", "Morri de novo", "Morí otra vez", "又死了"),
    "sos": ("S.O.S", "S.O.S", "S.O.S", "S.O.S"),
    "deadge": ("Deadge", "Deadge", "Deadge", "Deadge"),
    "champion": ("Champion", "Champion", "Champion", "Champion"),
    "smurf": ("Now we are smurfing", "Agora é smurf", "Ahora es smurf", "開始碾壓"),
    "dark_lord": ("First Dark Lord", "Primeiro Dark Lord", "Primer Dark Lord", "第一隻 Dark Lord"),
    "randgris1": ("First Fallen Randgris", "Primeira Fallen Randgris", "Primera Fallen Randgris", "第一隻 Fallen Randgris"),
    "morroc": ("Satan Morroc", "Satan Morroc", "Satan Morroc", "Satan Morroc"),
    "finished": ("Finished the showcase", "Fim da run", "Fin de la partida", "展示結束"),
    "gear_soul": ("Gear + Soul", "Equipamento + alma", "Equipo + alma", "裝備與靈魂"),
    "pet": ("Pet", "Pet", "Mascota", "寵物"),
    "plag": ("Plagiarism", "Plagiarism", "Plagiarism", "Plagiarism"),
    "pacts": ("Pacts", "Pactos", "Pactos", "契約"),
    "dishes": ("Dishes", "Pratos", "Platos", "料理"),
    "cards": ("Cards", "Cartas", "Cartas", "卡片"),
    "altar": ("Altar bait", "Isca de altar", "Cebo de altar", "祭壇誘餌"),
    "banish": ("Banishes", "Banidos", "Destierros", "放逐"),
    "prio": ("Upgrade priority", "Prioridade de upgrades", "Prioridad de mejoras", "升級優先順序"),
}
CHAPTERS = {
    "champion": [(0, "intro"), (27, "start"), (497, "baphomet"), (521, "randgris"), (573, "saving"), (609, "npcs")],
    "high_priest": [(0, "intro"), (486, "baphomet"), (506, "randgris"), (540, "why_end"), (605, "npcs"), (625, "quests"), (652, "roguelike")],
    "kagerou": [(0, "intro"), (94, "start"), (536, "baphomet"), (557, "randgris"), (597, "gear"), (618, "next")],
    "champion_intermediate": [(0, "prep"), (25, "start"), (44, "fighting"), (55, "died1"), (63, "died2"), (68, "restart"), (70, "madge"),
                              (134, "died3"), (145, "sos"), (154, "deadge"), (192, "champion"), (213, "smurf"), (430, "dark_lord"),
                              (448, "randgris1"), (646, "morroc"), (877, "finished"), (890, "gear_soul"), (915, "pet"), (923, "plag"),
                              (932, "pacts"), (942, "dishes"), (950, "cards"), (993, "altar"), (1016, "banish"), (1033, "prio")],
}
# Part 2 videos (raw Hell 5 / Hell 15 tests, failed tries included), shown under Part 1 on the same beginner page
PART2 = {
    "high_priest": ("Z6NJqp5YqmQ", "[PART 2] Midgard Survivors - High Priest Showcase (HELL 5 and 15)", "GMR6R76C",
                    ("Part 2: Hell 5 and Hell 15", "Parte 2: Hell 5 e Hell 15", "Parte 2: Hell 5 y Hell 15", "第 2 部：Hell 5 與 Hell 15")),
    "kagerou": ("IBpNoVtzsDA", "[PART 2] Midgard Survivors - Ninja Showcase (HELL15)", "95U4RRR3",
                ("Part 2: Hell 15", "Parte 2: Hell 15", "Parte 2: Hell 15", "第 2 部：Hell 15")),
}
P2_TEXT = ("The video is raw: failed runs and the changes that made the difference, until Hell 15 is cleared.",
           "O vídeo é cru: runs que falharam e as mudanças que fizeram a diferença, até fechar o Hell 15.",
           "El video es crudo: partidas fallidas y los cambios que marcaron la diferencia, hasta superar Hell 15.",
           "影片未剪輯：包含失敗的嘗試與帶來進步的調整，直到打完 Hell 15。")
P2_LINK = ("Open this build in the Build Lab", "Abrir esta build no Laboratório", "Abrir esta build en el Laboratorio", "在配裝實驗室開啟此配置")
C.update({
    "hell5": ("Hell 5", "Hell 5", "Hell 5", "Hell 5"),
    "h15_oath37": ("Hell 15 Oath 37 (wtf am I doing)", "Hell 15 Oath 37 (o que eu tô fazendo)", "Hell 15 Oath 37 (qué estoy haciendo)", "Hell 15 Oath 37（我在幹嘛）"),
    "hell15": ("Hell 15", "Hell 15", "Hell 15", "Hell 15"),
    "zero_dps": ("We are doing zero DPS", "Estamos com zero de DPS", "Estamos haciendo cero DPS", "DPS 幾乎是零"),
    "so_dead": ("We so dead", "Já era", "Estamos muertos", "完蛋了"),
    "soul_quad": ("Changing to Soul of Quadrille", "Trocando para Soul of Quadrille", "Cambiando a Soul of Quadrille", "換成 Soul of Quadrille"),
    "again": ("Here we go again", "Lá vamos nós de novo", "Allá vamos otra vez", "再來一次"),
    "need_dmg": ("We need damage", "Precisamos de dano", "Necesitamos daño", "需要傷害"),
    "dead": ("Dead", "Morto", "Muerto", "陣亡"),
    "h15_try3": ("Hell 15 (third try)", "Hell 15 (terceira tentativa)", "Hell 15 (tercer intento)", "Hell 15（第三次）"),
    "better": ("Things got better, still need damage", "Melhorou, mas ainda falta dano", "Mejoró, pero aún falta daño", "好轉了，但還缺傷害"),
    "gonna_die": ("We are going to die", "Vamos morrer", "Vamos a morir", "快死了"),
    "big_up": ("Big upgrade", "Upgrade grande", "Gran mejora", "大升級"),
    "elven": ("Adding Elven Ears", "Colocando Elven Ears", "Poniendo Elven Ears", "加上 Elven Ears"),
    "pipe": ("Adding Pipe", "Colocando Pipe", "Poniendo Pipe", "加上 Pipe"),
    "elven_cards": ("Sockets and cards on Elven Ears", "Sockets e cartas na Elven Ears", "Ranuras y cartas en Elven Ears", "Elven Ears 打洞與插卡"),
    "revenge": ("Hell 15 (revenge time)", "Hell 15 (hora da vingança)", "Hell 15 (hora de la venganza)", "Hell 15（復仇時刻）"),
    "good": ("We are good", "Agora foi", "Ya estamos bien", "穩了"),
    "randgris_mvp": ("Randgris", "Randgris", "Randgris", "Randgris"),
    "album": ("Album cards", "Cartas do álbum", "Cartas del álbum", "圖鑑卡片"),
    "klaws": ("Klaws dishes", "Pratos do Klaws", "Platos de Klaws", "Klaws 料理"),
    "gear_cards": ("Gear + cards", "Equipamento + cartas", "Equipo + cartas", "裝備與卡片"),
    "diabolus": ("If you have Diabolus Ring, use one", "Se tiver Diabolus Ring, use um", "Si tienes Diabolus Ring, usa uno", "有 Diabolus Ring 就戴一個"),
    "wind_weapon": ("Wind property on weapons", "Propriedade Vento nas armas", "Propiedad Viento en las armas", "武器風屬性"),
    "h15_try1": ("Hell 15 (first try)", "Hell 15 (primeira tentativa)", "Hell 15 (primer intento)", "Hell 15（第一次）"),
    "bleed100": ("Go for 100% bleed chance, then banish Right Hand Mastery", "Busque 100% de chance de sangramento e depois bana a Right Hand Mastery",
                 "Busca 100% de probabilidad de sangrado y luego destierra Right Hand Mastery", "先堆到 100% 流血機率，再放逐 Right Hand Mastery"),
    "skill_issue": ("Skill issue death", "Morte por skill issue", "Muerte por skill issue", "手殘陣亡"),
    "h15_try2": ("Hell 15 (second try, death)", "Hell 15 (segunda tentativa, morte)", "Hell 15 (segundo intento, muerte)", "Hell 15（第二次，陣亡）"),
    "h15_try3d": ("Hell 15 (third try, death)", "Hell 15 (terceira tentativa, morte)", "Hell 15 (tercer intento, muerte)", "Hell 15（第三次，陣亡）"),
    "adjust": ("Some adjustments", "Alguns ajustes", "Algunos ajustes", "一些調整"),
    "true_run": ("Hell 15 (the true run)", "Hell 15 (a run de verdade)", "Hell 15 (la partida de verdad)", "Hell 15（真正的一場）"),
    "drainliar": ("Drainliar pet + Ifrit card on album carry the early levels", "Pet Drainliar + carta Ifrit no álbum carregam o começo",
                  "Mascota Drainliar + carta Ifrit en el álbum cargan el inicio", "Drainliar 寵物 + 圖鑑 Ifrit 卡撐起前期"),
    "bleed_ok": ("After 100% bleed chance we are good to go", "Com 100% de sangramento, agora vai", "Con 100% de sangrado, ya está", "100% 流血後就穩了"),
    "mvp": ("MVP", "MVP", "MVP", "MVP"),
})
CHAPTERS.update({
    "high_priest_p2": [(0, "intro"), (527, "hell5"), (999, "h15_oath37"), (1079, "hell15"), (1163, "zero_dps"), (1284, "so_dead"), (1292, "soul_quad"),
                       (1312, "again"), (1450, "need_dmg"), (1459, "sos"), (1463, "dead"), (1482, "album"), (1560, "pet"), (1574, "h15_try3"),
                       (1690, "better"), (1860, "gonna_die"), (1888, "big_up"), (1913, "elven"), (1924, "pipe"), (1941, "elven_cards"),
                       (1990, "revenge"), (2300, "good"), (2410, "dark_lord"), (2427, "randgris_mvp")],
    "kagerou_p2": [(0, "intro"), (61, "pacts"), (70, "klaws"), (77, "album"), (113, "gear_cards"), (191, "diabolus"), (318, "wind_weapon"),
                   (355, "h15_try1"), (470, "bleed100"), (698, "skill_issue"), (792, "h15_try2"), (892, "h15_try3d"), (909, "adjust"),
                   (940, "true_run"), (974, "drainliar"), (1015, "bleed_ok"), (1275, "mvp"), (1286, "randgris_mvp")],
})
CH_HEAD = {"en": "Jump to", "pt": "Pular para", "es": "Saltar a", "zh": "跳到"}
LI = {"en": 0, "pt": 1, "es": 2, "zh": 3}


def clock(s):
    return "%d:%02d" % (s // 60, s % 60)


def chapters(key, L):
    """Chapter buttons for the video right before them (site.js .vjump jumps the embedded player)."""
    return ('<div class="vchap" aria-label="' + CH_HEAD[L] + '"><small>' + CH_HEAD[L] + '</small>'
            + "".join(f'<button type="button" class="btn vjump" data-t="{t}"><b>{clock(t)}</b> {C[k][LI[L]]}</button>' for t, k in CHAPTERS[key])
            + "</div>")


def video_block(cls, L):
    vid, title, proof = RUNS[cls]
    return (f'<div class="box g"><h3>{HEAD[L]}</h3>{proof[L]}</div>'
            f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{vid}?enablejsapi=1&amp;rel=0" title="{title}" loading="lazy" '
            f'allow="accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>'
            + chapters(cls, L) + part2_block(cls, L))


def part2_block(cls, L):
    if cls not in PART2: return ""
    vid, title, short, head = PART2[cls]; i = LI[L]
    return (f'<div class="box g"><h3>{head[i]}</h3>{P2_TEXT[i]} <a href="/planner/#s={short}">{P2_LINK[i]}</a></div>'
            f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{vid}?enablejsapi=1&amp;rel=0" title="{title}" loading="lazy" '
            f'allow="accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>'
            + chapters(cls + "_p2", L))
