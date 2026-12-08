"""Static site builder for Midgard Survivors Guide (https://midgardsurvivorsguide.github.io/).

Add a build: write a content module that returns the guide body, then add an entry to BUILDS. Run:  py -3.14 build.py
Output goes to builds/guides-site (the GitHub Pages repo)."""
import base64, html, json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.dirname(HERE)
OUT = os.path.join(os.path.dirname(MODEL), "guides-site")
SITE_URL = "https://midgardsurvivorsguide.github.io"
SITE_NAME = "Midgard Survivors Guide"
GAME_VERSION = __import__("json").load(open(os.path.join(HERE, "planner", "data.json"), encoding="utf-8"))["v"]   # follows the game data: header, footer and patch texts change at every update
import hashlib as _h
ASSET_V = _h.md5((open(os.path.join(HERE, "theme.css"), "rb").read() + open(os.path.join(HERE, "site.js"), "rb").read()
                   + open(os.path.join(HERE, "planner.js"), "rb").read() + open(os.path.join(HERE, "public.js"), "rb").read()
                   + open(os.path.join(HERE, "content_runs.py"), "rb").read())).hexdigest()[:8]
sys.path.insert(0, HERE); sys.path.insert(0, MODEL)

SOCIAL = [("YouTube", "https://www.youtube.com/@furinguito", "furinguito",
           '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#FF0000" d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 0 0 .5 6.2 31 31 0 0 0 0 12a31 31 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 0 0 2.1-2.1A31 31 0 0 0 24 12a31 31 0 0 0-.5-5.8z"/><path fill="#fff" d="M9.6 15.6 15.8 12 9.6 8.4z"/></svg>'),
          ("Twitch", "https://www.twitch.tv/furinguito", "furinguito",
           '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#9146FF" d="M2.1 0 .5 4.1v16.6h5.7V24h3.2l3.1-3.3h4.7l6.3-6.3V0H2.1zm19.4 13.4-3.6 3.6h-5.7l-3.1 3.1V17H4.3V2.1h17.2v11.3z"/><path fill="#9146FF" d="M17.9 6.2h-2.1v6.2h2.1V6.2zm-5.7 0h-2.1v6.2h2.1V6.2z"/></svg>')]
THEME_SVG = '<svg viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor" d="M6 1h4v1h2v1h1v2h1v6h-1v2h-1v1h-2v1H6v-1H4v-1H3v-2H2V5h1V3h1V2h2zm2 2v10h2v-1h1v-1h1V5h-1V4h-1V3z"/></svg>'
GLOBE_SVG = '<svg viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor" d="M5 1h6v1h2v2h1v2h1v4h-1v2h-1v2h-2v1H5v-1H3v-2H2v-2H1V6h1V4h1V2h2zm1 2v2H4v2h2v2H4v2h2v2h1v-2h2v2h1v-2h2V9h-2V7h2V5h-2V3H9v2H7V3zm1 4h2v2H7z"/></svg>'
MENU_SVG = '<svg viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor" d="M2 3h12v2H2zm0 4h12v2H2zm0 4h12v2H2z"/></svg>'

# ------------------------------------------------------------------ catalog of builds
LANGS = ["en", "pt", "es", "zh"]
HL = {"en": "en", "pt": "pt-BR", "es": "es", "zh": "zh-Hant"}


def L(en, pt, es, zh):
    return {"en": en, "pt": pt, "es": es, "zh": zh}


LEVELS = [
    ("beginner", L("Beginner", "Iniciante", "Principiante", "新手")),
    ("intermediate", L("Intermediate", "Intermediário", "Intermedio", "中階")),
    ("advanced", L("Advanced", "Avançado", "Avanzado", "進階")),
]
LEVEL_NAME = {k: v for k, v in LEVELS}

BUILDS = [
    dict(id="kagerou-beginner", banner="kagerou-beginner", cls="Kagerou / Oboro", group="kagerou", path="kagerou/beginner/", level="beginner",
         icon="skill_left_hand_mastery", langs=LANGS,
         title=L("Kagerou / Oboro: Beginner Guide to Hell 15", "Kagerou / Oboro: Guia do Iniciante até o Hell 15",
                 "Kagerou / Oboro: Guía de principiante hasta Hell 15", "Kagerou / Oboro：新手到 Hell 15 攻略"),
         short=L("From your very first run to Hell 15", "Da primeira run até o Hell 15", "Desde tu primera partida hasta Hell 15", "從第一場到 Hell 15"),
         summary=L("From your very first run to Hell 15. Quests and NPC unlocks, maps, skills, and gear without MVP cards.",
                   "Da primeira run até o Hell 15. Quests e NPCs, mapas, skills e equipamento sem cartas de MVP.",
                   "Desde tu primera partida hasta Hell 15. Misiones y NPC, mapas, habilidades y equipo sin cartas de MVP.",
                   "從第一場到 Hell 15。任務與 NPC 解鎖、地圖、技能，以及不用 MVP 卡片的裝備。"),
         desc="Beginner guide for Kagerou / Oboro in Midgard Survivors: quests, NPC unlocks, maps, skills and gear without MVP cards, up to Hell 15."),
    dict(id="kagerou-intermediate", banner="kagerou-intermediate", cls="Kagerou / Oboro", group="kagerou", path="kagerou/intermediate/", level="intermediate",
         icon="item_venom_knife", langs=LANGS, module="content_intermediate",
         title=L("Kagerou Bleed: Intermediate (Hell 15)", "Kagerou Sangramento: Intermediário (Hell 15)",
                 "Kagerou Sangrado: Intermedio (Hell 15)", "Kagerou 流血：中階（Hell 15）"),
         short=L("Clear Hell 15 with farmable gear", "Feche o Hell 15 com equipamento farmável",
                 "Supera Hell 15 con equipo farmeable", "用可刷裝備打完 Hell 15"),
         summary=L("Clear Hell 15 first: a tester's run without full S grade or perfect Star Potential, with their gear and settings.",
                   "Feche o Hell 15 primeiro: a run de um tester sem tudo grade S nem Star Potential perfeito, com equipamento e configurações dele.",
                   "Supera Hell 15 primero: la partida de un tester sin todo grado S ni Star Potential perfecto, con su equipo y ajustes.",
                   "先打完 Hell 15：測試者未全 S 級、潛能隨機的通關，附裝備與設定。"),
         desc="Intermediate Kagerou bleed build for clearing Hell 15 in Midgard Survivors: gear, cards, traits, pacts, dishes, upgrade priority and banishes from a tester's run."),
    dict(id="kagerou-advanced", banner="kagerou-advanced", cls="Kagerou / Oboro", group="kagerou", path="kagerou/advanced/", level="advanced",
         icon="pact_blood", langs=LANGS,
         title=L("Kagerou Bleed Build: Advanced and Expensive", "Kagerou: Build de Sangramento (Avançada)",
                 "Kagerou: Build de Sangrado (Avanzada)", "Kagerou 流血流派：進階高成本"),
         short=L("The bleed build behind a rank-1 Emperium run", "A build de sangramento de uma run rank 1 no Emperium",
                 "La build de sangrado de una partida rank 1 en el Emperium", "Emperium 第一名的流血流派"),
         summary=L("The rank-1 Ninja of the Emperium Festival: 122 Emperiums. Legendary gear, MVP cards and perfect Star Potential.",
                   "O Ninja rank 1 do Emperium Festival: 122 Emperiums. Equipamento Lendário, cartas de MVP e Star Potential perfeito.",
                   "El Ninja rank 1 del Emperium Festival: 122 Emperiums. Equipo Legendario, cartas de MVP y Star Potential perfecto.",
                   "Emperium Festival Ninja 第一名：122 個 Emperium。傳說裝備、MVP 卡片與完美星之潛能。"),
         desc="Advanced Kagerou basic-attack bleed build for the Midgard Survivors Emperium Festival: gear, cards, skills, pacts and dishes."),
    dict(id="champion-beginner", banner="champion-beginner", cls="Champion", group="champion", path="champion/beginner/", level="beginner",
         icon="skill_blessing", langs=LANGS, module="content_champion_beginner",
         title=L("Champion: Beginner Guide to Hell 15", "Champion: Guia do Iniciante até o Hell 15",
                 "Champion: Guía de principiante hasta Hell 15", "Champion：新手到 Hell 15 攻略"),
         short=L("From your first Acolyte run to Hell 15", "Da primeira run de Acolyte até o Hell 15",
                 "Desde tu primera partida de Acolyte hasta Hell 15", "從第一場 Acolyte 到 Hell 15"),
         summary=L("From your first Acolyte run to Hell 15. Monk combos, Rebirth, then the Heal build, with no MVP cards.",
                   "Da primeira run de Acolyte até o Hell 15. Combos de Monk, Rebirth e depois a build de Heal, sem cartas de MVP.",
                   "Desde tu primera partida de Acolyte hasta Hell 15. Combos de Monk, Rebirth y luego la build de Heal, sin cartas de MVP.",
                   "從第一場 Acolyte 到 Hell 15。武僧連段、轉生，再走治療流派，不用 MVP 卡片。"),
         desc="Beginner guide for Champion in Midgard Survivors 0.2.8: quests, NPC unlocks, Rebirth, Monk combos, then the Heal (Quadrille) build with gear without MVP cards, up to Hell 15."),
    dict(id="champion-intermediate", banner="champion-intermediate", cls="Champion", group="champion", path="champion/intermediate/", level="intermediate",
         icon="item_soul_quadrille", langs=LANGS, module="content_champion_intermediate",
         title=L("Quadrille Champion: Intermediate (Hell 15)", "Quadrille Champion: Intermediário (Hell 15)",
                 "Quadrille Champion: Intermedio (Hell 15)", "Quadrille Champion：中階（Hell 15）"),
         short=L("Heal procs with +7 gear for Hell 15", "Heal por procs com equipamento +7 no Hell 15",
                 "Heal por procs con equipo +7 en Hell 15", "+7 裝備的治療觸發，打 Hell 15"),
         summary=L("Heal procs with +7 gear, no Star Potential and no wings. Gear, cards, pacts, dishes, priority and banishes from a Hell 15 run.",
                   "Heal por procs com equipamento +7, sem Star Potential e sem asas. Equipamento, cartas, pactos, pratos, prioridade e banimentos de uma run Hell 15.",
                   "Heal por procs con equipo +7, sin Star Potential y sin alas. Equipo, cartas, pactos, platos, prioridad y destierros de una partida Hell 15.",
                   "+7 裝備、無潛能、無翅膀的治療觸發。來自 Hell 15 通關的裝備、卡片、契約、料理、優先順序與放逐。"),
         desc="Intermediate Champion Heal-proc (Quadrille) build for clearing Hell 15 in Midgard Survivors 0.2.8: +7 gear, cards, pacts, dishes, upgrade priority and banishes."),
    dict(id="champion-advanced", banner="champion-advanced", cls="Champion", group="champion", path="champion/advanced/", level="advanced",
         icon="skill_heal", langs=LANGS, module="content_champion_heal", calc="quadrille",
         title=L("Quadrille Champion: Heal Proc Build for the Emperium", "Quadrille Champion: Build de Heal por Procs para o Emperium",
                 "Quadrille Champion: Build de Heal por Procs para el Emperium", "Quadrille Champion：Emperium 治療觸發流派"),
         short=L("Single-target Heal procs for the Emperium Festival", "Heal por procs em alvo único no Emperium Festival",
                 "Heal por procs a un solo objetivo en el Emperium Festival", "Emperium Festival 單體治療觸發"),
         summary=L("Mastering procs cast Heal and the Soul of Quadrille turns every Heal into a holy explosion. Gear, cards, Star Potential, levels, pacts and dishes.",
                   "Os procs de Mastering lançam Heal e a Soul of Quadrille transforma cada Heal numa explosão sagrada. Equipamento, cartas, Star Potential, níveis, pactos e pratos.",
                   "Los procs de Mastering lanzan Heal y la Soul of Quadrille convierte cada Heal en una explosión sagrada. Equipo, cartas, Star Potential, niveles, pactos y platos.",
                   "Mastering 觸發施放治療，Quadrille 之魂讓每次治療變成神聖爆炸。裝備、卡片、星之潛能、等級、契約與料理。"),
         desc="Advanced Champion Heal-proc (Quadrille) build for the Midgard Survivors Emperium Festival: gear, cards, Star Potential, skills, pacts and dishes."),
    dict(id="high-priest-beginner", banner="high-priest-beginner", cls="High Priest", group="high_priest", path="high_priest/beginner/", level="beginner",
         icon="skill_magnus_exorcismus", langs=LANGS, module="content_high_priest_beginner",
         title=L("High Priest: Beginner Guide to Hell 15", "High Priest: Guia do Iniciante até o Hell 15",
                 "High Priest: Guía de principiante hasta Hell 15", "High Priest：新手到 Hell 15 攻略"),
         short=L("From your first Acolyte run to Hell 15", "Da primeira run de Acolyte até o Hell 15",
                 "Desde tu primera partida de Acolyte hasta Hell 15", "從第一場 Acolyte 到 Hell 15"),
         summary=L("From your first Acolyte run to Hell 15. Priest with Magnus, Rebirth, then Heal x Lex Aeterna, with no MVP cards.",
                   "Da primeira run de Acolyte até o Hell 15. Priest com Magnus, Rebirth e depois Heal x Lex Aeterna, sem cartas de MVP.",
                   "Desde tu primera partida de Acolyte hasta Hell 15. Priest con Magnus, Rebirth y luego Heal x Lex Aeterna, sin cartas de MVP.",
                   "從第一場 Acolyte 到 Hell 15。Priest 用 Magnus、轉生，再走治療 x Lex Aeterna，不用 MVP 卡片。"),
         desc="Beginner guide for High Priest in Midgard Survivors 0.2.8: quests, NPC unlocks, Rebirth, Priest with Magnus Exorcismus, then Heal x Lex Aeterna (Quadrille) with gear without MVP cards, up to Hell 15."),
    dict(id="high-priest-advanced", banner="class-high_priest", cls="High Priest", group="high_priest", path="high_priest/advanced/", level="advanced",
         icon="skill_lex_aeterna", langs=LANGS, module="content_high_priest", calc="hp_quadrille",
         title=L("High-Priest Quadrille: Heal Smite x Lex Aeterna", "High-Priest Quadrille: Heal Smite x Lex Aeterna",
                 "High-Priest Quadrille: Heal Smite x Lex Aeterna", "High-Priest Quadrille：治療神擊 x Lex Aeterna"),
         short=L("Heal explosions multiplied by Lex Aeterna", "Explosões de Heal multiplicadas pelo Lex Aeterna",
                 "Explosiones de Heal multiplicadas por Lex Aeterna", "Lex Aeterna 放大的治療爆炸"),
         summary=L("Mochi's Hell 15 build: Heal procs explode with the Soul of Quadrille and Lex Aeterna multiplies them. Rank 7 in Glast Heim.",
                   "A build de Hell 15 do Mochi: os procs de Heal explodem com a Soul of Quadrille e o Lex Aeterna multiplica. Rank 7 em Glast Heim.",
                   "La build de Hell 15 de Mochi: los procs de Heal explotan con la Soul of Quadrille y Lex Aeterna los multiplica. Rank 7 en Glast Heim.",
                   "Mochi 的 Hell 15 流派：治療觸發經 Quadrille 之魂爆炸，再由 Lex Aeterna 放大。Glast Heim 第 7 名。"),
         desc="Advanced High Priest Heal-proc (Quadrille) build with Lex Aeterna for Hell 15 in Midgard Survivors 0.2.8, by Mochi: gear, cards, skills, upgrade priority, pacts and dishes."),
    dict(id='paladin-intermediate', banner='class-paladin', cls='Paladin', group='paladin', path='paladin/intermediate/', level='intermediate',
         icon='skill_martyrs_reckoning', langs=LANGS, module="content_runs", per_id=True,
         title=L('Paladin: Intermediate (Hell 15)', 'Paladin: Intermediário (Hell 15)', 'Paladin: Intermedio (Hell 15)', 'Paladin：中階（Hell 15）'),
         short=L("Martyr's Reckoning on Hell 15", "Martyr's Reckoning no Hell 15", "Martyr's Reckoning en Hell 15", "Martyr's Reckoning 打 Hell 15"),
         summary=L("Martyr's Reckoning basic attacks with simple gear. Two Hell 15 runs: gear, cards, pacts, dishes, priority and banishes.", "Ataque básico com Martyr's Reckoning e equipamento simples. Duas runs de Hell 15: equipamento, cartas, pactos, pratos, prioridade e banimentos.", "Ataque básico con Martyr's Reckoning y equipo sencillo. Dos partidas de Hell 15: equipo, cartas, pactos, platos, prioridad y destierros.", "Martyr's Reckoning 普攻與簡單裝備。兩場 Hell 15：裝備、卡片、契約、料理、優先順序與放逐。"),
         desc="Intermediate Paladin build for Hell 15 in Midgard Survivors: Martyr's Reckoning gear, cards, pacts, dishes, upgrade priority and banishes from two runs."),
    dict(id='assassin-cross-beginner', banner='class-assassin_cross', cls='Assassin Cross', group='assassin_cross', path='assassin_cross/beginner/', level='beginner',
         icon='skill_envenom', langs=LANGS, module="content_runs", per_id=True,
         title=L('Assassin Cross: Beginner Guide', 'Assassin Cross: Guia do Iniciante', 'Assassin Cross: Guía de principiante', 'Assassin Cross：新手攻略'),
         short=L('From your first Thief run to Hell 15', 'Da primeira run de Thief até o Hell 15', 'Desde tu primera partida de Thief hasta Hell 15', '從第一場 Thief 到 Hell 15'),
         summary=L('From zero with a Thief, with two videos from Danger 1 to Hell 15. NPCs, quests, maps, skills, gear, pacts and pets.', 'Do zero com um Thief, com dois vídeos do Perigo 1 ao Hell 15. NPCs, quests, mapas, skills, equipamento, pactos e pets.', 'Desde cero con un Thief, con dos videos de Peligro 1 a Hell 15. NPC, misiones, mapas, habilidades, equipo, pactos y mascotas.', '從零開始的 Thief，附兩部影片（危險度 1 到 Hell 15）。NPC、任務、地圖、技能、裝備、契約與寵物。'),
         desc='Beginner guide for Assassin Cross in Midgard Survivors: video runs from Danger 1 to Hell 15, NPC unlocks, quests, maps, skills, gear, pacts and pets.'),
    dict(id='assassin-cross-intermediate', banner='class-assassin_cross', cls='Assassin Cross', group='assassin_cross', path='assassin_cross/intermediate/', level='intermediate',
         icon='skill_edp', langs=LANGS, module="content_runs", per_id=True,
         title=L('Poison Assassin Cross: Intermediate (Hell 15)', 'Assassin Cross de Veneno: Intermediário (Hell 15)', 'Assassin Cross de Veneno: Intermedio (Hell 15)', '毒系 Assassin Cross：中階（Hell 15）'),
         short=L('Envenom EX poison and the Infiltrator soul', 'Veneno do Envenom EX e a alma Infiltrator', 'Veneno de Envenom EX y el alma Infiltrator', 'Envenom EX 的毒與 Infiltrator 之魂'),
         summary=L('Two Venom Knives, Envenom EX and the Infiltrator soul. Gear, cards, pacts, dishes, priority and banishes from a Hell 15 run.', 'Duas Venom Knives, Envenom EX e a alma Infiltrator. Equipamento, cartas, pactos, pratos, prioridade e banimentos de uma run de Hell 15.', 'Dos Venom Knives, Envenom EX y el alma Infiltrator. Equipo, cartas, pactos, platos, prioridad y destierros de una partida de Hell 15.', '兩把 Venom Knife、Envenom EX 與 Infiltrator 之魂。來自 Hell 15 的裝備、卡片、契約、料理、優先順序與放逐。'),
         desc='Intermediate Assassin Cross poison build for Hell 15 in Midgard Survivors: gear, cards, pacts, dishes, upgrade priority and banishes.'),
    dict(id='stalker-beginner', banner='class-stalker', cls='Stalker', group='stalker', path='stalker/beginner/', level='beginner',
         icon='skill_double_strafe', langs=LANGS, module="content_runs", per_id=True,
         title=L('Stalker: Beginner Guide', 'Stalker: Guia do Iniciante', 'Stalker: Guía de principiante', 'Stalker：新手攻略'),
         short=L('From your first Thief run, Danger 1 to 8', 'Da primeira run de Thief, Perigo 1 a 8', 'Desde tu primera partida de Thief, Peligro 1 a 8', '從第一場 Thief，危險度 1 到 8'),
         summary=L('From zero with a Thief: Rogue, Rebirth and Stalker, with a video from Danger 1 to 8. NPCs, quests, maps, skills, gear, pacts and pets.', 'Do zero com um Thief: Rogue, Rebirth e Stalker, com vídeo do Perigo 1 ao 8. NPCs, quests, mapas, skills, equipamento, pactos e pets.', 'Desde cero con un Thief: Rogue, Rebirth y Stalker, con video de Peligro 1 a 8. NPC, misiones, mapas, habilidades, equipo, pactos y mascotas.', '從零開始的 Thief：Rogue、轉生與 Stalker，附危險度 1 到 8 的影片。NPC、任務、地圖、技能、裝備、契約與寵物。'),
         desc='Beginner guide for Rogue / Stalker in Midgard Survivors: video run from Danger 1 to 8, NPC unlocks, quests, maps, skills, gear, pacts and pets.'),
    dict(id='whitesmith-beginner', banner='class-whitesmith', cls='Whitesmith', group='whitesmith', path='whitesmith/beginner/', level='beginner',
         icon='skill_mammonite', langs=LANGS, module="content_runs", per_id=True,
         title=L('Whitesmith: Beginner Guide', 'Whitesmith: Guia do Iniciante', 'Whitesmith: Guía de principiante', 'Whitesmith：新手攻略'),
         short=L('From your first Merchant run, Danger 1 to 8', 'Da primeira run de Merchant, Perigo 1 a 8', 'Desde tu primera partida de Merchant, Peligro 1 a 8', '從第一場 Merchant，危險度 1 到 8'),
         summary=L('From zero with a Merchant: Blacksmith, Rebirth and Whitesmith, with a video from Danger 1 to 8. NPCs, quests, maps, skills, gear, pacts and pets.', 'Do zero com um Merchant: Blacksmith, Rebirth e Whitesmith, com vídeo do Perigo 1 ao 8. NPCs, quests, mapas, skills, equipamento, pactos e pets.', 'Desde cero con un Merchant: Blacksmith, Rebirth y Whitesmith, con video de Peligro 1 a 8. NPC, misiones, mapas, habilidades, equipo, pactos y mascotas.', '從零開始的 Merchant：Blacksmith、轉生與 Whitesmith，附危險度 1 到 8 的影片。NPC、任務、地圖、技能、裝備、契約與寵物。'),
         desc='Beginner guide for Blacksmith / Whitesmith in Midgard Survivors: video run from Danger 1 to 8, NPC unlocks, quests, maps, skills, gear, pacts and pets.'),
    dict(id='whitesmith-intermediate', banner='class-whitesmith', cls='Whitesmith', group='whitesmith', path='whitesmith/intermediate/', level='intermediate',
         icon='skill_mammonite', langs=LANGS, module="content_runs", per_id=True,
         title=L('Mammonite Whitesmith: Intermediate (Hell 15)', 'Whitesmith de Mammonite: Intermediário (Hell 15)', 'Whitesmith de Mammonite: Intermedio (Hell 15)', 'Mammonite Whitesmith：中階（Hell 15）'),
         short=L('Mammonite EX on Hell 15, up to Oath 23', 'Mammonite EX no Hell 15, até Oath 23', 'Mammonite EX en Hell 15, hasta Oath 23', 'Mammonite EX 打 Hell 15，最高 Oath 23'),
         summary=L('Mammonite EX with a Tomahawk refined to +20 in the run. Three Hell 15 runs: gear, cards, pacts, dishes, priority and banishes.', 'Mammonite EX com um Tomahawk refinado a +20 na run. Três runs de Hell 15: equipamento, cartas, pactos, pratos, prioridade e banimentos.', 'Mammonite EX con un Tomahawk refinado a +20 en la partida. Tres partidas de Hell 15: equipo, cartas, pactos, platos, prioridad y destierros.', 'Mammonite EX 與遊戲中精煉到 +20 的 Tomahawk。三場 Hell 15：裝備、卡片、契約、料理、優先順序與放逐。'),
         desc='Intermediate Whitesmith Mammonite build for Hell 15 in Midgard Survivors: gear, cards, pacts, dishes, upgrade priority and banishes from three runs.'),
    dict(id='creator-beginner', banner='class-creator', cls='Creator', group='creator', path='creator/beginner/', level='beginner',
         icon='skill_acid_terror', langs=LANGS, module="content_runs", per_id=True,
         title=L('Creator: Beginner Guide', 'Creator: Guia do Iniciante', 'Creator: Guía de principiante', 'Creator：新手攻略'),
         short=L('From zero, Danger 3 to 9', 'Do zero, Perigo 3 a 9', 'Desde cero, Peligro 3 a 9', '從零開始，危險度 3 到 9'),
         summary=L('From zero with a Merchant: Alchemist, Rebirth and Creator, with a video from Danger 3 to 9. NPCs, quests, maps, skills, gear, pacts and pets.', 'Do zero com um Merchant: Alchemist, Rebirth e Creator, com vídeo do Perigo 3 ao 9. NPCs, quests, mapas, skills, equipamento, pactos e pets.', 'Desde cero con un Merchant: Alchemist, Rebirth y Creator, con video de Peligro 3 a 9. NPC, misiones, mapas, habilidades, equipo, pactos y mascotas.', '從零開始的 Merchant：Alchemist、轉生與 Creator，附危險度 3 到 9 的影片。NPC、任務、地圖、技能、裝備、契約與寵物。'),
         desc='Beginner guide for Alchemist / Creator in Midgard Survivors: video run from Danger 3 to 9, NPC unlocks, quests, maps, skills, gear, pacts and pets.'),
    dict(id='spirit-handler-advanced', banner='class-spirit_handler', cls='Spirit Handler', group='spirit_handler', path='spirit_handler/advanced/', level='advanced',
         icon='skill_scar_of_tarou', langs=LANGS, module="content_runs", per_id=True,
         title=L('Spirit Handler: 120 Emperiums', 'Spirit Handler: 120 Emperiums', 'Spirit Handler: 120 Emperiums', 'Spirit Handler：120 個 Emperium'),
         short=L('Scar of Tarou for the Emperium Festival', 'Scar of Tarou para o Emperium Festival', 'Scar of Tarou para el Emperium Festival', 'Emperium Festival 的 Scar of Tarou'),
         summary=L('Scar of Tarou and Picky Peck: 120 Emperiums on patch 0.2.13, rank 2 Spirit Handler. Full gear, cards, priority and banishes.', 'Scar of Tarou e Picky Peck: 120 Emperiums no patch 0.2.13, rank 2 de Spirit Handler. Equipamento completo, cartas, prioridade e banimentos.', 'Scar of Tarou y Picky Peck: 120 Emperiums en el parche 0.2.13, rank 2 de Spirit Handler. Equipo completo, cartas, prioridad y destierros.', 'Scar of Tarou 與 Picky Peck：0.2.13 打出 120 個 Emperium，Spirit Handler 第 2 名。完整裝備、卡片、優先順序與放逐。'),
         desc='Advanced Spirit Handler build that did 120 Emperiums in the Midgard Survivors Emperium Festival: gear, cards, skills, upgrade priority, pacts and dishes.'),
    dict(id='stalker-advanced', banner='class-stalker', cls='Stalker', group='stalker', path='stalker/advanced/', level='advanced', draft=True,
         icon='skill_back_stab', langs=LANGS, module="content_runs", per_id=True,
         title=L('Ifrit Mask Stalker', 'Ifrit Mask Stalker', 'Ifrit Mask Stalker', 'Ifrit Mask Stalker'),
         short=L('Back Stab EX bleed with 4 Plagiarism copies', 'Sangramento do Back Stab EX com 4 cópias de Plagiarism', 'Sangrado de Back Stab EX con 4 copias de Plagiarism', 'Back Stab EX 流血與 4 個剽竊複製'),
         summary=L('Simulated Emperium build: 129.5 Emperiums. Not tested in game yet.', 'Build de Emperium simulada: 129,5 Emperiums. Ainda não testada no jogo.', 'Build de Emperium simulada: 129,5 Emperiums. Aún sin probar en el juego.', '模擬的 Emperium 流派：129.5 個。尚未實測。'),
         desc='Advanced Stalker Emperium build for Midgard Survivors: Back Stab EX bleed, Ifrit Mask and 4 Plagiarism copies. Gear, cards, skills, priority and banishes.'),
]
# draft=True: local only (user, 2026-12-02: Stalker page held until it beats rank 1). Build with SHOW_DRAFTS=1 to see them.
BUILDS = [x for x in BUILDS if not x.get('draft') or os.environ.get('SHOW_DRAFTS')]
LANG_NAMES = {"en": "EN", "pt": "PT", "es": "ES", "zh": "繁中"}
LANG_FULL = {"en": "English", "pt": "Português", "es": "Español", "zh": "繁體中文"}

UI = {
    "home": L("Home", "Início", "Inicio", "首頁"),
    "builds": L("Builds", "Builds", "Builds", "流派"),
    "planner": L("Build Lab", "Laboratório de Builds", "Laboratorio de Builds", "配裝實驗室"),
    "planner_short": L("Lab", "Lab", "Lab", "實驗室"),
    "guide": L("Guide", "Guia", "Guía", "攻略"),
    "copy_link": L("Copy link", "Copiar link", "Copiar enlace", "複製連結"),
    "copied": L("Link copied", "Link copiado", "Enlace copiado", "已複製連結"),
    "emp_calc": L("Emperium (calculator)", "Emperium (calculadora)", "Emperium (calculadora)", "Emperium（計算器）"),
    "emp_at": L("Run level {l}, patch {v}", "Nível da run {l}, patch {v}", "Nivel de partida {l}, parche {v}", "等級 {l}，版本 {v}"),
    "this_build": L("This build", "Esta build", "Esta build", "這個流派"),
    "other_lv": L("Other guides for this class", "Outros guias desta classe", "Otras guías de esta clase", "這個職業的其他攻略"),
    "public": L("Public Builds", "Builds Públicas", "Builds Públicas", "玩家公開流派"),
    "hero_t": L("Tested builds for Midgard Survivors", "Builds testadas para Midgard Survivors", "Builds probadas para Midgard Survivors", "Midgard Survivors 實測流派"),
    "hero_p": L("Guides from Hell 15 to the Emperium Festival, with the gear, cards and priorities we actually ran. Open any build in the Build Lab and make it yours.",
                "Guias do Hell 15 ao Emperium Festival, com o equipamento, as cartas e as prioridades que usamos de verdade. Abra qualquer build no Laboratório de Builds e ajuste do seu jeito.",
                "Guías desde Hell 15 hasta el Emperium Festival, con el equipo, las cartas y las prioridades que usamos de verdad. Abre cualquier build en el Laboratorio de Builds y hazla tuya.",
                "從 Hell 15 到 Emperium Festival 的攻略，附我們實際使用的裝備、卡片與優先順序。任何流派都能在配裝實驗室開啟並自行調整。"),
    "open_pl": L("Open the Build Lab", "Abrir o Laboratório de Builds", "Abrir el Laboratorio de Builds", "開啟配裝實驗室"),
    "see": L("See builds", "Ver builds", "Ver builds", "查看流派"),
    "new_in": L("Featured", "Destaque", "Destacado", "精選"),
    "open_planner": L("Open in Build Lab", "Abrir no Laboratório", "Abrir en el Laboratorio", "在配裝實驗室開啟"),
    "soon": L("Coming soon", "Em breve", "Próximamente", "即將推出"),
    "soon_text": L("New builds are added here as they are tested.", "Novas builds entram aqui conforme forem testadas.",
                   "Las builds nuevas se agregan aquí a medida que se prueban.", "新流派測試完成後會加到這裡。"),
    "read": L("Read the guide ▶", "Ler o guia ▶", "Leer la guía ▶", "閱讀攻略 ▶"),
    "foot": L("Fan-made guides for Midgard Survivors {v}. Not affiliated with the game's developers.",
              "Guias feitos por fãs para Midgard Survivors {v}. Sem vínculo com os desenvolvedores do jogo.",
              "Guías hechas por fans para Midgard Survivors {v}. Sin relación con los desarrolladores del juego.",
              "Midgard Survivors {v} 玩家自製攻略，與遊戲開發者無關。"),
    "nf_title": L("Page not found", "Página não encontrada", "Página no encontrada", "找不到頁面"),
    "nf_text": L("This page does not exist.", "Esta página não existe.", "Esta página no existe.", "這個頁面不存在。"),
    "back": L("Back to all builds", "Voltar para todas as builds", "Volver a todas las builds", "回到所有流派"),
    "skip": L("Skip to content", "Pular para o conteúdo", "Saltar al contenido", "跳到內容"),
}


def tx(d):
    """Text in every language; CSS shows the one matching html[data-ui]."""
    return "".join(f'<span class="tx" data-t="{l}" lang="{HL[l]}">{d[l]}</span>' for l in LANGS)


# ------------------------------------------------------------------ assets
def write_assets():
    a = os.path.join(OUT, "assets"); os.makedirs(os.path.join(a, "icons"), exist_ok=True)
    icons = {}
    for f in ("bleed_icons.json", "beginner_icons.json", "champion_icons.json", "heal_icons.json", "intermediate_icons.json", "class_icons.json", "brand_icons.json"):
        icons.update(json.load(open(os.path.join(MODEL, f))))
    css = []
    for k, uri in sorted(icons.items()):
        head, b64 = uri.split(",", 1)
        ext = "png" if "png" in head else "jpg"
        open(os.path.join(a, "icons", f"{k}.{ext}"), "wb").write(base64.b64decode(b64))
        css.append(f".i-{k}{{background-image:url(icons/{k}.{ext})}}")
    import content_runs   # run pages: icons the guides did not have yet come from the Build Lab's icon folder
    for k, ic in sorted(content_runs.icons().items()):
        if k not in icons: css.append(f".i-{k}{{background-image:url(../planner/icons/{ic}.png)}}")
    open(os.path.join(a, "icons.css"), "w", encoding="utf-8").write("\n".join(css))
    shutil.copy(os.path.join(HERE, "theme.css"), os.path.join(a, "site.css"))
    shutil.copy(os.path.join(HERE, "site.js"), os.path.join(a, "site.js"))
    shutil.copy(os.path.join(HERE, "planner.js"), os.path.join(a, "planner.js"))
    shutil.copy(os.path.join(HERE, "public.js"), os.path.join(a, "public.js"))
    pl = os.path.join(HERE, "planner")
    from calc.export_web import export as _calc_export   # motor de dano (Pyodide) -> planner/calc.json
    _calc_export()
    import guide_builds   # each guide's build as a planner state -> planner/guides.json ("Open in planner")
    guide_builds.export()
    if os.path.isdir(pl):
        shutil.copytree(pl, os.path.join(OUT, "planner"), dirs_exist_ok=True)
    sh = os.path.join(HERE, "shots")
    if os.path.isdir(sh):
        shutil.copytree(sh, os.path.join(a, "shots"), dirs_exist_ok=True)
    bn = os.path.join(HERE, "banners")
    if os.path.isdir(bn):
        shutil.copytree(bn, os.path.join(a, "banners"), dirs_exist_ok=True)
    shutil.copy(os.path.join(a, "icons", "brand_angeling.png"), os.path.join(OUT, "favicon.png"))
    return icons


# ------------------------------------------------------------------ layout
CARET = '<svg class="caret" viewBox="0 0 8 8" aria-hidden="true"><path fill="currentColor" d="M0 2h8v1H7v1H6v1H5v1H3V5H2V4H1V3H0z"/></svg>'


def nav_menu(up, level_now):
    """Wide-screen header nav: Home + Planner. The builds are reached from the home tabs (the per-difficulty
    dropdowns were removed on desktop 2026-11-23; smaller screens keep the "Builds" flyout in compact_nav)."""
    cur_home = ' aria-current="page"' if level_now == "home" else ""
    out = f'<a class="btn navlink" href="{up}"{cur_home}>{tx(UI["home"])}</a>'
    cur_pl = ' aria-current="page"' if level_now == "planner" else ""
    out += f'<a class="btn navlink" href="{up}planner/"{cur_pl}>{tx(UI["planner"])}<small class="beta">(beta)</small></a>'
    out += f'<a class="btn navlink" href="{up}#public">{tx(UI["public"])}</a>'
    return '<nav class="mainnav" aria-label="Builds">' + out + "</nav>"


ARROW_R = '<svg class="caret" viewBox="0 0 8 8" aria-hidden="true"><path fill="currentColor" d="M2 0h1v1h1v1h1v1h1v2H5v1H4v1H3v1H2z"/></svg>'


def compact_nav(up, level_now):
    """Medium screens: Home + one "Builds" dropdown; each difficulty opens its builds in a flyout to the right."""
    cur_home = ' aria-current="page"' if level_now == "home" else ""
    subs = ""
    for lv, name in LEVELS:
        items = [b for b in BUILDS if b["level"] == lv]
        links = "".join(f'<a class="dd-item" role="menuitem" href="{up}{b["path"]}"><i class="ico i-{b["icon"]}"></i>'
                        f'<span><small>{html.escape(b["cls"])}</small><b>{tx(b["title"])}</b></span></a>' for b in items)             or f'<div class="dd-empty">{tx(UI["soon"])}</div>'
        cur = ' aria-current="true"' if level_now == lv else ""
        subs += (f'<div class="sub"><button class="dd-item sub-btn lv-{lv}" type="button" aria-haspopup="true" aria-expanded="false"{cur}>'
                 f'<b>{tx(name)}</b>{ARROW_R}</button><div class="dd-menu" role="menu">{links}</div></div>')
    cur = ' aria-current="true"' if level_now in dict(LEVELS) else ""
    return (f'<nav class="compactnav" aria-label="Builds"><a class="btn navlink" href="{up}"{cur_home}>{tx(UI["home"])}</a>'
            f'<div class="dd builds-dd"><button class="btn" type="button" aria-expanded="false" aria-haspopup="true"{cur}>{tx(UI["builds"])}{CARET}</button>'
            f'<div class="dd-menu" role="menu">{subs}<a class="dd-item" role="menuitem" href="{up}#public"><b>{tx(UI["public"])}</b></a></div></div>'
            f'<a class="btn navlink pl-navlink" href="{up}planner/"{" aria-current=\"page\"" if level_now == "planner" else ""}><span class="nl-full">{tx(UI["planner"])}</span><span class="nl-short">{tx(UI["planner_short"])}</span><small class="beta">(beta)</small></a></nav>')


def guide_buttons(up, gid):
    import guide_builds
    if gid not in guide_builds.GUIDES: return ""
    entries = guide_builds.GUIDES[gid]()
    return "".join(f'<a class="btn pl-open" href="{up}planner/#g={gid}' + (f':{e["key"]}' if len(entries) > 1 else "") + '">'
                   f'{PLANNER_SVG}{tx(UI["open_planner"])}' + (f' <small>· {tx(e["label"])}</small>' if e.get("label") and len(entries) > 1 else "") + "</a>"
                   for e in entries)


PLANNER_SVG = ('<svg class="plic" viewBox="0 0 8 8" aria-hidden="true"><path fill="currentColor" d="M1 1h6v1H1zM1 3h4v1H1zM1 5h6v1H1zM6 3h1v1H6zM2 7h1v-1H2z"/></svg>')


SETTINGS_SVG = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><circle cx="12" cy="12" r="3.2"/><circle cx="12" cy="12" r="7"/>'
                '<path d="M12 1.5v3.5M12 19v3.5M1.5 12H5M19 12h3.5M4.6 4.6l2.5 2.5M16.9 16.9l2.5 2.5M19.4 4.6l-2.5 2.5M7.1 16.9l-2.5 2.5"/></svg>')


def settings_menu():
    """Gear menu in the header: site font, clean (default) or pixel (html.fpx, localStorage "font", site.js)."""
    opt = lambda k, aa, n, d: (f'<button type="button" class="set-font" data-font="{k}" aria-pressed="{"true" if k == "clean" else "false"}">'
                               f'<span class="aa" aria-hidden="true">{aa}</span><b>{tx(n)}</b><small>{tx(d)}</small></button>')
    return (f'<div class="dd set-dd"><button class="btn icon" type="button" aria-expanded="false" aria-label="Settings" title="Settings">{SETTINGS_SVG}</button>'
            f'<div class="dd-menu"><span class="set-t">{tx(L("Settings", "Configurações", "Ajustes", "設定"))}</span>'
            f'<span class="set-l">{tx(L("Site font", "Fonte do site", "Fuente del sitio", "網站字型"))}</span><div class="set-fonts">'
            + opt("pixel", "AA", L("Pixel", "Pixelada", "Pixelada", "像素"), L("The game's retro look.", "O visual retrô do jogo.", "El aspecto retro del juego.", "遊戲的復古風格。"))
            + opt("clean", "Aa", L("Clean", "Limpa", "Limpia", "清晰"), L("Plain letters, easier to read.", "Letras comuns, mais fáceis de ler.", "Letras comunes, más fáciles de leer.", "一般字體，更易閱讀。"))
            + f'</div><p class="set-n">{tx(L("Your choice is saved in this browser.", "A escolha fica salva neste navegador.", "Tu elección se guarda en este navegador.", "選擇會儲存在此瀏覽器。"))}</p></div></div>')


def layout(*, title, desc, body, path, crumbs=(), tabs=None, level_now=None, guide=None, noindex=False):
    depth = path.count("/")
    up = "../" * depth
    canon = f"{SITE_URL}/{path}"
    cur_lang = "".join(f'<span class="tx" data-t="{l}">{LANG_NAMES[l]}</span>' for l in LANGS)
    lang_items = "".join(
        f'<button class="dd-item lang-item" type="button" role="menuitemradio" data-l="{l}" aria-pressed="false" onclick="setLang(\'{l}\')">'
        f'<span class="code">{LANG_NAMES[l]}</span><b lang="{HL[l]}">{LANG_FULL[l]}</b></button>' for l in LANGS)
    lang_btns = (f'<div class="langs"><div class="dd lang-dd"><button class="btn" type="button" aria-expanded="false" aria-haspopup="true" aria-label="Language">'
                 f'{GLOBE_SVG}{cur_lang}{CARET}</button><div class="dd-menu" role="menu">{lang_items}</div></div></div>')
    social = '<div class="social">' + "".join(
        f'<a class="btn icon" href="{u}" target="_blank" rel="noopener" aria-label="{n}" title="{n}: {h}">{svg}</a>' for n, u, h, svg in SOCIAL) + "</div>"
    crumb_html = ""
    if crumbs:
        parts = [f'<a href="{up}">{tx(UI["home"])}</a>'] + [f'<span>{c if isinstance(c, str) else tx(c)}</span>' for c in crumbs]
        crumb_html = '<nav class="crumbs" aria-label="Breadcrumb">' + '<span class="sep">/</span>'.join(parts) + "</nav>"
    rail = ""
    if tabs:
        items = ""
        for b in tabs:
            cur = ' aria-current="page"' if b["path"] == path else ""
            items += (f'<a class="rail-item" href="{up}{b["path"]}"{cur}><i class="ico i-{b["icon"]}"></i><span>'
                      f'<span class="tag lv-{b["level"]}">{tx(LEVEL_NAME[b["level"]])}</span><small>{tx(b["short"])}</small></span></a>')
        rail = (f'<aside class="rail" aria-label="Guides for this class"><div class="rail-box">'
                f'<div class="rail-title">{html.escape(tabs[0]["cls"])}</div>{items}</div></aside>')
    foot_social = '<div class="social">' + "".join(
        f'<a class="btn" href="{u}" target="_blank" rel="noopener">{svg}<span>{h}</span></a>' for n, u, h, svg in SOCIAL) + "</div>"
    nav = nav_menu(up, level_now)
    foot = tx({l: UI["foot"][l].format(v=GAME_VERSION) for l in LANGS})
    inner = crumb_html + (('<div class="page-grid">' + rail + '<div class="content">' + body + '</div></div>') if rail else body)
    boot = ('try{var d=document.documentElement;if(localStorage.getItem("theme")==="dark")d.classList.add("dark");if(localStorage.getItem("font")==="pixel")d.classList.add("fpx");'
            'var q=(location.search.match(/[?&]lang=(en|pt|es|zh)/)||[])[1],l=q||localStorage.getItem("lang");'
            'if(!l){var n=(navigator.language||"en").toLowerCase();l=n.indexOf("pt")===0?"pt":n.indexOf("es")===0?"es":n.indexOf("zh")===0?"zh":"en"}'
            'd.setAttribute("data-ui",l)}catch(e){}')
    return f"""<!doctype html>
<html lang="en" data-ui="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · {SITE_NAME}</title>
<meta name="description" content="{html.escape(desc)}">{'<meta name="robots" content="noindex, nofollow">' if noindex else ''}
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE_URL}/favicon.png">
<meta name="theme-color" content="#b3202a">
<link rel="icon" type="image/png" href="{up}favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Press+Start+2P&family=Silkscreen:wght@400;700&family=Noto+Sans+TC:wght@400;700&display=swap">
<link rel="stylesheet" href="{up}assets/site.css?v={ASSET_V}">
<link rel="stylesheet" href="{up}assets/icons.css?v={ASSET_V}">
<script>{boot}</script>
</head>
<body>
<a class="sr-only" href="#main">{tx(UI["skip"])}</a>
<header class="site-header"><div class="in">
  <a class="brand" href="{up}"><span class="logo"><i class="ico i-brand_angeling"></i></span><span class="name">Midgard Survivors Guide<small>Patch {GAME_VERSION}</small></span></a>
  {nav}
  {compact_nav(up, level_now)}
  <div class="tools">
    {lang_btns}
    <button class="btn" id="themebtn" type="button" aria-pressed="false" onclick="toggleTheme()" title="Theme">{THEME_SVG}<span class="t">Dark</span></button>
    {settings_menu()}
    {social}
    <button class="btn icon menu-btn" id="menubtn" type="button" aria-expanded="false" aria-label="Menu">{MENU_SVG}</button>
  </div>
</div>
<div class="mpanel">{nav}<div class="mrow">{lang_btns}{social}</div></div>
</header>
<main id="main" class="wrap{' has-rail' if rail else ''}">
{inner}
</main>
<footer class="site-footer"><div class="in">
  <p><b>{SITE_NAME}</b> · {foot}</p>
</div></footer>
<script src="{up}assets/site.js?v={ASSET_V}"></script>
<script src="{up}assets/public.js?v={ASSET_V}"></script>
</body>
</html>"""


# ------------------------------------------------------------------ guide page: build panel (right column; bottom bar on phones)
def calc_emp(b):
    """Emperium estimate from the damage engine (calc/), only for guides whose build is native to the engine."""
    if not b.get("calc"): return None
    from calc.engine.game import Game, latest_version
    from calc.builds import REGISTRY
    m = REGISTRY[b["calc"]]; v = latest_version()
    return m.evaluate(Game(v), m.DEFAULT_LEVEL)["emperiums"], m.DEFAULT_LEVEL, v


def guide_panel(b, up):
    emp = calc_emp(b)
    emp_html = ""
    if emp:
        e, lvl, v = emp
        emp_html = (f'<div class="gp-emp"><small>{tx(UI["emp_calc"])}</small><b>{e:.1f}</b>'
                    f'<small>{tx({l: UI["emp_at"][l].format(l=lvl, v=v) for l in LANGS})}</small></div>')
    others = [x for x in BUILDS if x["group"] == b["group"] and x["id"] != b["id"]]
    oth = "".join(f'<a class="gp-other" href="{up}{x["path"]}"><span class="tag lv-{x["level"]}">{tx(LEVEL_NAME[x["level"]])}</span>'
                  f'<small>{tx(x["short"])}</small></a>' for x in others)
    copy = f'<button class="btn gp-copy" type="button" data-copied="{html.escape(UI["copied"]["en"])}">{tx(UI["copy_link"])}</button>'
    return (f'<aside class="gpanel" aria-label="Build"><div class="gp-in">'
            f'<div class="gp-head"><span class="tag lv-{b["level"]}">{tx(LEVEL_NAME[b["level"]])}</span><b>{html.escape(b["cls"])}</b></div>'
            f'{emp_html}<div class="gp-acts">{guide_buttons(up, b["id"])}{copy}</div>'
            + (f'<div class="gp-others"><small class="gp-lbl">{tx(UI["other_lv"])}</small>{oth}</div>' if oth else "")
            + '</div></aside>')


# ------------------------------------------------------------------ pages
def lang_open(b, l):
    up = "../" * b["path"].count("/")
    return f'<div class="lang" id="lang-{l}" lang="{HL[l]}" style="--gbanner:url({up}assets/banners/{b["banner"]}.png)">'


def page_beginner(b):
    src = open(os.path.join(MODEL, "make_beginner_site.py"), encoding="utf-8").read()
    ns = {"__file__": os.path.join(MODEL, "make_beginner_site.py"), "__name__": "beginner_content"}
    exec(compile(src[:src.index("CSS_ICONS = ")], "make_beginner_site.py", "exec"), ns)
    panel = guide_panel(b, "../" * b["path"].count("/"))
    return "".join(f'{lang_open(b, l)}{ns["page"](l)}{panel}</div>' for l in b["langs"])


def page_advanced(b):
    import importlib
    mod = importlib.import_module(b.get("module", "content_advanced"))
    panel = guide_panel(b, "../" * b["path"].count("/"))
    return "".join(f'{lang_open(b, l)}{mod.body(l, b["id"]) if b.get("per_id") else mod.body(l)}{panel}</div>' for l in b["langs"])


# every final class in the game (0.2.8), in the game's class order; banner = site/banners/class-<id>.png
CLASSES = [("lord_knight", "Lord Knight"), ("paladin", "Paladin"), ("high_wizard", "High Wizard"), ("professor", "Professor"),
           ("sniper", "Sniper"), ("clown", "Clown / Gypsy"), ("assassin_cross", "Assassin Cross"), ("stalker", "Stalker"),
           ("high_priest", "High Priest"), ("champion", "Champion"), ("whitesmith", "Whitesmith"), ("creator", "Creator"),
           ("rebellion", "Rebellion"), ("kagerou", "Kagerou / Oboro"), ("star_gladiator", "Star Gladiator"), ("soul_linker", "Soul Linker"),
           ("spirit_handler", "Spirit Handler"), ("super_novice", "Super Novice")]
CLASS_OF = {"Kagerou / Oboro": "kagerou", "Champion": "champion", "High Priest": "high_priest", "Paladin": "paladin", "Assassin Cross": "assassin_cross", "Stalker": "stalker",
            "Whitesmith": "whitesmith", "Creator": "creator", "Spirit Handler": "spirit_handler"}
TAB_NAME = {"beginner": L("Beginner Builds", "Builds Iniciantes", "Builds de Principiante", "新手流派"),
            "intermediate": L("Intermediate Builds", "Builds Intermediárias", "Builds Intermedias", "中階流派"),
            "advanced": L("Advanced Builds", "Builds Avançadas", "Builds Avanzadas", "進階流派"),
            "public": L("Public Builds", "Builds Públicas", "Builds Públicas", "玩家公開流派"),
            "feedback": L("Feedback", "Feedback", "Feedback", "回饋")}
PUBLIC_EMPTY = (L("Builds from the community", "Builds da comunidade", "Builds de la comunidad", "社群玩家的流派"),
                L("Builds shared by other players will show up here. This section is on the way.",
                  "Aqui vão aparecer as builds compartilhadas por outros jogadores. Esta seção está a caminho.",
                  "Aquí aparecerán las builds compartidas por otros jugadores. Esta sección está en camino.",
                  "其他玩家分享的流派會出現在這裡。這個區塊即將推出。"))
SOON_GO = L("Stay tuned", "Aguarde", "Muy pronto", "敬請期待")
# class filter on the home (#<level>/<class>): status line + empty state when a class has no build in that tab
FILTER = {"showing": L("Showing", "Mostrando", "Mostrando", "顯示"),
          "clear": L("Clear filter", "Limpar filtro", "Limpiar filtro", "清除篩選"),
          "wip": L("Work in progress", "Em construção", "En construcción", "製作中"),
          "see": L("Builds for this class:", "Builds desta classe:", "Builds de esta clase:", "這個職業的流派："),
          "none_any": L("No build for this class yet. We're testing it.", "Ainda não tem build desta classe. Estamos testando.",
                        "Todavía no hay build de esta clase. La estamos probando.", "這個職業還沒有流派，我們正在測試。"),
          "beginner": L("No beginner build for this class yet.", "Ainda não tem build iniciante desta classe.",
                        "Todavía no hay build de principiante de esta clase.", "這個職業還沒有新手流派。"),
          "intermediate": L("No intermediate build for this class yet.", "Ainda não tem build intermediária desta classe.",
                            "Todavía no hay build intermedia de esta clase.", "這個職業還沒有中階流派。"),
          "advanced": L("No advanced build for this class yet.", "Ainda não tem build avançada desta classe.",
                        "Todavía no hay build avanzada de esta clase.", "這個職業還沒有進階流派。")}
SHADE = "linear-gradient(90deg,rgba(10,6,8,.62) 0%,rgba(10,6,8,.35) 38%,rgba(10,6,8,0) 62%)"


def build_card(b, lv, name, cid=""):
    """Card with two actions (wireframe): read the guide, or open its build in the planner."""
    top_cls, top_style = ("top banner", f' style="background-image:{SHADE},url(assets/banners/{b["banner"]}.png)"') if b.get("banner") else ("top", "")
    pl = guide_buttons("", b["id"]).split('href="', 1)[1].split('"', 1)[0] if guide_buttons("", b["id"]) else ""
    acts = (f'<a class="btn" href="{b["path"]}">{tx(UI["guide"])}</a>'
            + (f'<a class="btn pl-primary" href="{pl}">{PLANNER_SVG}{tx(UI["open_planner"])}</a>' if pl else ""))
    return (f'<div class="card" id="{lv}-{cid}" data-cls="{cid}"><a class="{top_cls}" href="{b["path"]}"{top_style}><i class="ico i-{b["icon"]}"></i><div>'
            f'<span class="tag lv-{lv}">{tx(name)}</span><h3>{html.escape(b["cls"])}</h3></div></a>'
            f'<div class="body"><p><a class="card-t" href="{b["path"]}"><b>{tx(b["title"])}</b></a></p><p class="muted">{tx(b["summary"])}</p>'
            f'<div class="card-acts">{acts}</div></div></div>')


def soon_card(cid, cname, lv, name):
    return (f'<div class="card soon" id="{lv}-{cid}" data-cls="{cid}"><div class="top banner" style="background-image:{SHADE},url(assets/banners/class-{cid}.png)"><div>'
            f'<span class="tag lv-{lv}">{tx(name)}</span><h3>{html.escape(cname)}</h3></div></div>'
            f'<div class="body"><p><b>{tx(UI["soon"])}</b></p><p class="muted">{tx(UI["soon_text"])}</p>'
            f'<span class="go" aria-hidden="true"></span></div></div>')


def cls_empty(cid, cname, lv, has):
    """Shown instead of the cards when the class filter is on and this class has no build in this tab (hidden otherwise)."""
    other = [l for l in has if l != lv]
    go = "".join(f'<button class="btn lvbtn lv-{l}" type="button" data-golv="{l}">{tx(TAB_NAME[l])}</button>' for l in other)
    go = f'<p class="muted cls-see">{tx(FILTER["see"])}</p><div class="cls-go">{go}</div>' if go else ""
    return (f'<div class="cls-empty" data-cls="{cid}" hidden><div class="wip-art"><i class="ico i-brand_angeling"></i><i class="ico i-brand_hammer"></i></div>'
            f'<span class="tag wip">{tx(FILTER["wip"])}</span><h2>{html.escape(cname)}</h2>'
            f'<p class="muted">{tx(FILTER[lv] if other else FILTER["none_any"])}</p>{go}</div>')


FEATURED = "champion-advanced"   # home hero highlight


def home_hero():
    f = next(b for b in BUILDS if b["id"] == FEATURED)
    new = tx({l: UI["new_in"][l].format(v=GAME_VERSION) for l in LANGS})
    return (f'<div class="hhero"><div class="hhero-main"><h1>{tx(UI["hero_t"])}</h1><p class="muted">{tx(UI["hero_p"])}</p>'
            f'<div class="hhero-acts"><a class="btn pl-primary" href="planner/">{PLANNER_SVG}{tx(UI["open_pl"])}</a>'
            f'<a class="btn" href="#builds">{tx(UI["see"])}</a></div></div>'
            f'<a class="hhero-feat" href="{f["path"]}" style="background-image:linear-gradient(90deg,rgba(10,6,8,.85) 0%,rgba(10,6,8,.6) 50%,rgba(10,6,8,0) 75%),url(assets/banners/{f["banner"]}.png)">'
            f'<span class="tag lv-{f["level"]}">{new}</span><b>{tx(f["title"])}</b><small>{tx(f["short"])}</small></a></div>')


def home():
    out = home_hero() + '<div id="builds"></div>'
    tabs = "".join(f'<button class="btn lvtab lv-{lv}" type="button" role="tab" data-lv="{lv}" aria-selected="false" aria-controls="lv-{lv}">'
                   f'{tx(TAB_NAME[lv])}</button>' for lv in [l for l, _ in LEVELS] + ["public", "feedback"])
    panels = ""
    for lv, name in LEVELS:
        done, rest, empties = "", "", ""
        for cid, cname in CLASSES:
            items = [b for b in BUILDS if b["level"] == lv and CLASS_OF.get(b["cls"]) == cid]
            block_cards = "".join(build_card(b, lv, name, cid) for b in items) or soon_card(cid, cname, lv, name)
            block = block_cards
            if items: done += block
            else:
                has = [l for l, _ in LEVELS if any(b["level"] == l and CLASS_OF.get(b["cls"]) == cid for b in BUILDS)]
                rest += block
                empties += cls_empty(cid, cname, lv, has)
        panels += f'<div class="lvpanel" id="lv-{lv}" role="tabpanel" data-lv="{lv}"><div class="clsgrid">{done}{rest}{empties}</div></div>'
    panels += (f'<div class="lvpanel" id="lv-public" role="tabpanel" data-lv="public"><div class="pub-empty">'
               f'<i class="ico i-brand_angeling"></i><h2>{tx(PUBLIC_EMPTY[0])}</h2><p class="muted">{tx(PUBLIC_EMPTY[1])}</p></div></div>')
    panels += '<div class="lvpanel" id="lv-feedback" role="tabpanel" data-lv="feedback"></div>'   # Community Feedback (public.js)
    chips = "".join(f'<button class="clschip" type="button" data-cls="{cid}" aria-pressed="false" style="background-image:url(assets/banners/chip-{cid}.png)">'
                    f'<i class="ico i-job_{cid}"></i><span>{html.escape(cname.replace(" / ", "/"))}</span></button>' for cid, cname in CLASSES)
    bar = (f'<div class="homebar"><div class="lvtabs" role="tablist" aria-label="Difficulty">{tabs}</div>'
           f'<nav class="clsbar" aria-label="Classes">{chips}</nav>'
           f'<div class="clsfilter" hidden><span class="muted">{tx(FILTER["showing"])}</span><b class="clsfilter-name"></b>'
           f'<button class="btn clsclear" type="button"><span aria-hidden="true">&times;</span>{tx(FILTER["clear"])}</button></div></div>')
    return out + bar + panels


def redirect(target):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Moved</title>
<link rel="canonical" href="{target}"><meta http-equiv="refresh" content="0; url={target}">
<script>location.replace("{target}" + location.hash);</script></head>
<body><p>This guide moved to <a href="{target}">{target}</a>.</p></body></html>"""


def main():
    if os.path.isdir(OUT):
        for n in os.listdir(OUT):
            if n == ".git": continue
            p = os.path.join(OUT, n); shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    os.makedirs(OUT, exist_ok=True)
    write_assets()
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(
        layout(title="Builds", desc="Class builds and guides for Midgard Survivors: beginner, intermediate and advanced, in several languages.", body=home(), path="", level_now="home"))
    for b in BUILDS:
        group = [x for x in BUILDS if x["group"] == b["group"]]
        body = page_beginner(b) if b["id"] == "kagerou-beginner" else page_advanced(b)
        doc = layout(title=b["title"]["en"], desc=b["desc"], body=body, path=b["path"], crumbs=[LEVEL_NAME[b["level"]], b["cls"]],
                     tabs=None, level_now=b["level"], guide=b["id"])
        d = os.path.join(OUT, b["path"]); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(doc)
    pdata = os.path.join(HERE, "planner", "data.json")
    pcalc = os.path.join(HERE, "planner", "calc.json")
    pguides = os.path.join(HERE, "planner", "guides.json")
    dv = _h.md5(b"".join(open(p, "rb").read() for p in (pdata, pcalc, pguides) if os.path.exists(p))).hexdigest()[:8] if os.path.exists(pdata) else ASSET_V
    open(os.path.join(OUT, "planner", "index.html"), "w", encoding="utf-8").write(layout(
        title="Build Lab: plan, import, simulate and optimize your build", desc="Midgard Survivors Build Lab, a build planner and DPS simulator: pick a class, gear, refine, cards, traits, grades and Star Potential, import your build from the game and simulate it on the Emperium or any MVP.",
        path="planner/", crumbs=[UI["planner"]], level_now="planner",
        body=f'<h1 class="sr-only">Build Lab</h1><div id="planner" data-base="./" data-v="{dv}"></div><script src="../assets/planner.js?v={ASSET_V}"></script>'))
    os.makedirs(os.path.join(OUT, "admin"), exist_ok=True)   # Public Builds moderation (key-protected on the Worker; noindex)
    open(os.path.join(OUT, "admin", "index.html"), "w", encoding="utf-8").write(layout(
        title="Public Builds admin", desc="Moderation queue.", path="admin/", noindex=True,
        body='<section id="admin"><h2>Public Builds: reports</h2><div id="pub-admin"></div></section>'))
    open(os.path.join(OUT, "404.html"), "w", encoding="utf-8").write(layout(
        title="Page not found", desc="Page not found.", path="",
        body=f'<section id="nf"><h2>{tx(UI["nf_title"])}</h2><p>{tx(UI["nf_text"])} <a href="/">{tx(UI["back"])}</a>.</p></section>'))
    # old addresses
    old = {os.path.join(os.path.dirname(MODEL), "site"): f"{SITE_URL}/kagerou/advanced/",
           os.path.join(os.path.dirname(MODEL), "beginner-site"): f"{SITE_URL}/kagerou/beginner/"}
    for folder, target in old.items():
        if os.path.isdir(folder):
            open(os.path.join(folder, "index.html"), "w", encoding="utf-8").write(redirect(target))
    # the first address, YOUR-GITHUB-USER.github.io (repo builds/old-site): every page and anything else redirects, keeping the path
    first = os.path.join(os.path.dirname(MODEL), "old-site")
    if os.path.isdir(first):
        for pth in ["", "planner/", *[b["path"] for b in BUILDS]]:
            d = os.path.join(first, pth); os.makedirs(d, exist_ok=True)
            open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(redirect(f"{SITE_URL}/{pth}"))
        open(os.path.join(first, "404.html"), "w", encoding="utf-8").write(
            f'<!doctype html><html><head><meta charset="utf-8"><title>Moved</title>'
            f'<script>location.replace("{SITE_URL}" + location.pathname + location.search + location.hash);</script></head>'
            f'<body><p>This site moved to <a href="{SITE_URL}/">{SITE_URL}/</a>.</p></body></html>')
        open(os.path.join(first, ".nojekyll"), "w").close()
    total = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(OUT) if ".git" not in r for f in fs)
    print("built", OUT, "%d KB" % (total // 1024))


if __name__ == "__main__":
    main()
