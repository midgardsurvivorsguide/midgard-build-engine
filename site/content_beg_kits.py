"""Sections 6-11 of the beginner pages made from furinguito's videos (Assassin Cross, Stalker, Whitesmith, Creator), same 11 sections as the
Champion / High Priest beginner guides.

Sources: what the author says and does in the videos (YouTube transcripts read 2026-12-01: mg16k7_rDNk, EUT0HJJr8XI, bVS4m9SFWwc, aqhEUiJSenI,
mNOpxZXipWg, fX2DXEsJkdk), the game export of the Hell 15 runs (run_data) and the game's own data/texts. No damage numbers of ours.
Stalker and Creator have no Part 2 video yet: their pages stop at the end of Part 1 on purpose (no invented Hell 15 kit).
Where the auto captions were unclear (a cape, some skill names) nothing was written."""
import collections
import content_champion_beginner as C

T = C.T


def one(x): return T(x, x, x, x)


# kit = (slot, item); evo = (skill, passive it needs); lim = limits the author set on screen
K = {
    "assassin-cross-beginner": dict(
        phase1=T("Throw Stone clears the screen and Envenom kills the bosses. At run level 20 you become Assassin, use two daggers and add Venom Dust for area damage.",
                 "O Throw Stone limpa a tela e o Envenom mata os chefes. No nível 20 da run você vira Assassin, usa duas adagas e soma o Venom Dust para dano em área.",
                 "Throw Stone limpia la pantalla y Envenom mata a los jefes. En el nivel 20 de la partida te vuelves Assassin, usas dos dagas y sumas Venom Dust para daño en área.",
                 "Throw Stone 清怪，Envenom 打首領。遊戲中 20 級轉 Assassin，裝兩把短劍，再拿 Venom Dust 補範圍傷害。"),
        phase2=T("Hell 10 and Hell 15 with everything purple at +7, farmed cards and the Soul of Eremes Guile. After it, four legendaries (2 Odin, 2 Diabolus) make poison the main damage.",
                 "Hell 10 e Hell 15 com tudo roxo +7, cartas farmadas e a Soul of Eremes Guile. Depois, quatro lendárias (2 Odin, 2 Diabolus) fazem do veneno o dano principal.",
                 "Hell 10 y Hell 15 con todo morado a +7, cartas farmeadas y la Soul of Eremes Guile. Después, cuatro legendarias (2 Odin, 2 Diabolus) hacen del veneno el daño principal.",
                 "Hell 10 與 Hell 15：全紫裝 +7、刷來的卡片與 Soul of Eremes Guile。之後四件傳說（2 件 Odin、2 件 Diabolus）讓毒成為主要傷害。"),
        early=["throw_stone", "envenom", "double_attack", "improve_dodge", "first_aid"], late=["venom_dust", "edp", "right_hand_mastery", "left_hand_mastery"],
        evo=[("throw_stone", "improve_dodge"), ("envenom", "double_attack"), ("sonic_blow", "katar_mastery")],
        lim=[("throw_stone", "10"), ("envenom", "10"), ("edp", "10"), ("right_hand_mastery", "10"), ("improve_dodge", "1"), ("enchant_poison", "1"), ("luk", "17")],
        stats=T("STR and DEX first, AGI is fine, LUK is always welcome. Never INT.", "STR e DEX primeiro, AGI serve, LUK é sempre bem-vinda. Nunca INT.",
                "STR y DEX primero, AGI sirve, LUK siempre viene bien. Nunca INT.", "先 STR 與 DEX，AGI 也可以，LUK 永遠不嫌多。不要 INT。"),
        skip=T("First Aid at level 1 to survive. Before your Rebirth, the video skips the Assassin Cross skills (Meteor Assault, Soul Breaker).",
               "First Aid no nível 1 para sobreviver. Antes do Rebirth, o vídeo pula as skills de Assassin Cross (Meteor Assault, Soul Breaker).",
               "First Aid en nivel 1 para sobrevivir. Antes del Rebirth, el video se salta las habilidades de Assassin Cross (Meteor Assault, Soul Breaker).",
               "First Aid 1 級保命。轉生前影片會跳過 Assassin Cross 技能（Meteor Assault、Soul Breaker）。"),
        swap=T("Once you have Throw Stone EX, the Hypnotist can remove Improve Dodge for something that deals damage.", "Com o Throw Stone EX na mão, a Hypnotist pode tirar o Improve Dodge para dar lugar a algo que cause dano.",
               "Con Throw Stone EX, la Hypnotist puede quitar Improve Dodge para poner algo que haga daño.", "拿到 Throw Stone EX 後，可用催眠師移除 Improve Dodge，換成有傷害的技能。"),
        runs=[(T("After Danger 1", "Depois do Perigo 1", "Después de Peligro 1", "危險度 1 之後"), ["damascus", "ring"]),
              (T("After Danger 3", "Depois do Perigo 3", "Después de Peligro 3", "危險度 3 之後"), ["apple_of_archer", "tights", "ring"]),
              (T("After Danger 5", "Depois do Perigo 5", "Después de Peligro 5", "危險度 5 之後"), ["venom_knife", "glove"])],
        kit=[("weapon", "venom_knife"), ("shield", "venom_knife"), ("head", "apple_of_archer"), ("armor", "tights"), ("acc1", "ring"), ("acc2", "glove")],
        refine=4, refnote=T("Refine the weapons first. In the video everything goes to +4 or +5.", "Refine as armas primeiro. No vídeo tudo vai a +4 ou +5.", "Refina primero las armas. En el video todo va a +4 o +5.", "先精煉武器。影片中都到 +4 或 +5。"),
        hell="KB376VKY",
        hellnote=T("This is the export with the four legendaries. The video first clears Hell 15 all purple: <b>armor</b> 2 Angeling + 2 Christmas Cookie, <b>cape</b> 4 Nine Tail, <b>shoes</b> 2 Hodremlin + 2 High Orc, and Ring, Belt or Earring (Earring is the best one) as accessories. Weapon element: Wind, or Holy against the Valkyrie and Fallen Randgris.",
                   "Este é o export com as quatro lendárias. O vídeo primeiro fecha o Hell 15 todo roxo: <b>armadura</b> 2 Angeling + 2 Christmas Cookie, <b>capa</b> 4 Nine Tail, <b>sapatos</b> 2 Hodremlin + 2 High Orc, e Ring, Belt ou Earring (Earring é o melhor) nos acessórios. Elemento da arma: Vento, ou Sagrado contra a Valkyrie e a Fallen Randgris.",
                   "Este es el export con las cuatro legendarias. El video primero supera Hell 15 todo en morado: <b>armadura</b> 2 Angeling + 2 Christmas Cookie, <b>capa</b> 4 Nine Tail, <b>zapatos</b> 2 Hodremlin + 2 High Orc, y Ring, Belt o Earring (Earring es el mejor) en accesorios. Elemento del arma: Viento, o Sagrado contra la Valkyrie y Fallen Randgris.",
                   "這是有四件傳說的匯出。影片先用全紫裝打完 Hell 15：<b>鎧甲</b> 2 Angeling + 2 Christmas Cookie、<b>披肩</b> 4 Nine Tail、<b>鞋子</b> 2 Hodremlin + 2 High Orc，飾品用 Ring、Belt 或 Earring（Earring 最好）。武器屬性：風；打 Valkyrie 與 Fallen Randgris 用聖。"),
        album=["angeling", "eclipse", "baphomet", "randgris_fallen"], plag="edp",
        plagtext=T("Beat <b>Baphomet</b> in Prontera Field as a Thief: you copy <b>Enchant Deadly Poison</b>. Set it in Album → Plagiarism. For Hell 15 the video uses Signum Crucis instead.",
                   "Vença o <b>Baphomet</b> no Prontera Field de Thief: você copia o <b>Enchant Deadly Poison</b>. Coloque em Álbum → Plagiarism. No Hell 15 o vídeo usa Signum Crucis no lugar.",
                   "Vence a <b>Baphomet</b> en Prontera Field con Thief: copias <b>Enchant Deadly Poison</b>. Ponlo en Álbum → Plagiarism. En Hell 15 el video usa Signum Crucis.",
                   "用 Thief 在 Prontera Field 打倒 <b>Baphomet</b> 可複製 <b>Enchant Deadly Poison</b>，到卡冊 → 剽竊設定。Hell 15 時影片改用 Signum Crucis。"),
        pacts=["frenzy", "grace", "devotion", "agony"], pactnow=["frenzy"], pacthell=["agony", "devotion", "grace"],
        dishes=["rice_cake"], dishhell=["mastela_wine", "immortal_stew", "desert_scorpions"], pet="drainliar",
        kafra=T("Card Album and Bubble Gum, then Battle Manual, then Bloody Branch.", "Card Album e Bubble Gum, depois Battle Manual, depois Bloody Branch.", "Card Album y Bubble Gum, luego Battle Manual, luego Bloody Branch.", "Card Album 與 Bubble Gum，再 Battle Manual，再 Bloody Branch。"),
        cards=["angeling", "eclipse", "mastering", "vagabond_wolf", "nine_tail", "vitata", "argiope", "hornet", "high_orc", "katrinn", "cookie_xmas", "hodremlin"],
        tips=[T("<b>Keep moving on Hell 15.</b> At the start there is no area damage: the Ifrit card in the album carries it.", "<b>Não pare no Hell 15.</b> No começo não há dano em área: a carta Ifrit no álbum carrega essa parte.",
                "<b>No pares en Hell 15.</b> Al inicio no hay daño en área: la carta Ifrit en el álbum carga esa parte.", "<b>Hell 15 不要停。</b>開局沒有範圍傷害，靠卡冊的 Ifrit 撐過。"),
              T("<b>Farm Hornet in Mjolnir</b> before Hell: the kit uses 7 or 8.", "<b>Farme Hornet em Mjolnir</b> antes do Hell: o kit usa 7 ou 8.", "<b>Farmea Hornet en Mjolnir</b> antes de Hell: el kit usa 7 u 8.", "<b>進 Hell 前在 Mjolnir 刷 Hornet</b>：需要 7 或 8 張。")],
        later=T("Diabolus Ring and Diabolus Manteau (2-piece set), Odin's Blessing and Boots of Odin, then the Endless Tower for more legendary slots.", "Diabolus Ring e Diabolus Manteau (set de 2 peças), Odin's Blessing e Boots of Odin, depois a Endless Tower para mais slots de lendária.",
                "Diabolus Ring y Diabolus Manteau (set de 2 piezas), Odin's Blessing y Boots of Odin, luego la Endless Tower para más ranuras legendarias.", "Diabolus Ring 與 Diabolus Manteau（2 件套）、Odin's Blessing 與 Boots of Odin，再打無盡之塔開傳說欄位。")),
    "stalker-beginner": dict(
        phase1=T("Start with Throw Stone to clear and Envenom (at least level 1) for bosses. At run level 20 you become Rogue and can use a bow: Double Strafe, with Double Attack for more hits.",
                 "Comece com Throw Stone para limpar e Envenom (pelo menos nível 1) para os chefes. No nível 20 da run você vira Rogue e pode usar arco: Double Strafe, com Double Attack para mais golpes.",
                 "Empieza con Throw Stone para limpiar y Envenom (al menos nivel 1) para los jefes. En el nivel 20 de la partida te vuelves Rogue y puedes usar arco: Double Strafe, con Double Attack para más golpes.",
                 "開局用 Throw Stone 清怪，Envenom 至少 1 級打首領。遊戲中 20 級轉 Rogue 可用弓：Double Strafe，搭配 Double Attack 增加攻擊次數。"),
        phase2=T("From Danger 4 on, the Gakkung Bow (its basic attacks cast Double Strafe) plus Enchant Deadly Poison from Plagiarism: more attacks, more procs, and poison on the bosses.",
                 "Do Perigo 4 em diante, o Gakkung Bow (o ataque básico lança Double Strafe) com o Enchant Deadly Poison do Plagiarism: mais ataques, mais procs e veneno nos chefes.",
                 "Desde Peligro 4, el Gakkung Bow (su ataque básico lanza Double Strafe) con Enchant Deadly Poison de Plagiarism: más ataques, más procs y veneno en los jefes.",
                 "危險度 4 起，Gakkung Bow（普攻會施放 Double Strafe）加上剽竊的 Enchant Deadly Poison：更多攻擊、更多觸發，並讓首領中毒。"),
        early=["throw_stone", "envenom", "improve_dodge", "double_attack", "first_aid"], late=["double_strafe", "vultures_eye", "edp", "snatcher"],
        evo=[("throw_stone", "improve_dodge"), ("double_strafe", "vultures_eye"), ("envenom", "double_attack")],
        lim=[("first_aid", "5"), ("envenom", "1"), ("preserve", "1"), ("vit", "10"), ("agi", "15")],
        stats=T("STR and AGI, then DEX and LUK. STR also raises the proc damage.", "STR e AGI, depois DEX e LUK. STR também aumenta o dano dos procs.", "STR y AGI, luego DEX y LUK. STR también sube el daño de los procs.", "STR 與 AGI，再 DEX 與 LUK。STR 也會提升觸發傷害。"),
        skip=T("First Aid at level 1 early on; the video limits it to 5 later. Skip INT.", "First Aid no nível 1 no começo; depois o vídeo limita em 5. Pule INT.", "First Aid en nivel 1 al inicio; después el video lo limita a 5. Salta INT.", "前期 First Aid 1 級，之後影片上限設 5。不要 INT。"),
        swap=T("Change the arrow before each MVP: the list is under the video.", "Troque a flecha antes de cada MVP: a lista está junto do vídeo.", "Cambia la flecha antes de cada MVP: la lista está junto al video.", "每隻 MVP 前換箭：清單在影片旁。"),
        runs=[(T("After Danger 1", "Depois do Perigo 1", "Después de Peligro 1", "危險度 1 之後"), ["gakkung_bow", "crystal_pumps"]),
              (T("After Danger 3", "Depois do Perigo 3", "Después de Peligro 3", "危險度 3 之後"), ["glove", "goggles"]),
              (T("After Danger 4", "Depois do Perigo 4", "Después de Peligro 4", "危險度 4 之後"), ["apple_of_archer", "ring"]),
              (T("After Danger 5", "Depois do Perigo 5", "Después de Peligro 5", "危險度 5 之後"), ["tights"])],
        kit=[("weapon", "gakkung_bow"), ("head", "apple_of_archer"), ("armor", "tights"), ("shoes", "crystal_pumps"), ("acc1", "ring"), ("acc2", "glove")],
        refine=5, refnote=T("Refine everything that gives damage to +5, the weapon first.", "Refine tudo que dá dano até +5, a arma primeiro.", "Refina a +5 todo lo que da daño, el arma primero.", "有傷害的裝備都精煉到 +5，武器優先。"),
        hell=None, hellnote=None,
        album=["vagabond_wolf", "angeling", "randgris_fallen", "mastering"], plag="edp",
        plagtext=T("Beat <b>Baphomet</b> in Prontera Field as a Thief: you copy <b>Enchant Deadly Poison</b>. Set it in Album → Plagiarism after your first run.",
                   "Vença o <b>Baphomet</b> no Prontera Field de Thief: você copia o <b>Enchant Deadly Poison</b>. Coloque em Álbum → Plagiarism depois da primeira run.",
                   "Vence a <b>Baphomet</b> en Prontera Field con Thief: copias <b>Enchant Deadly Poison</b>. Ponlo en Álbum → Plagiarism tras tu primera partida.",
                   "用 Thief 在 Prontera Field 打倒 <b>Baphomet</b> 可複製 <b>Enchant Deadly Poison</b>，第一場後到卡冊 → 剽竊設定。"),
        pacts=["frenzy", "blood", "agony"], pactnow=["frenzy"], pacthell=[], dishes=["rice_cake"], dishhell=[], pet="lunatic",
        kafra=T("Battle Manual (XP), Bubble Gum, Card Album and Bloody Branch: zeny first, then everything else.", "Battle Manual (XP), Bubble Gum, Card Album e Bloody Branch: zeny primeiro, depois o resto.",
                "Battle Manual (XP), Bubble Gum, Card Album y Bloody Branch: zeny primero, luego lo demás.", "Battle Manual（經驗）、Bubble Gum、Card Album 與 Bloody Branch：先賺錢，再升其他。"),
        cards=["angeling", "mastering", "vagabond_wolf", "eclipse"],
        tips=[T("<b>Poison is a must for bosses.</b> Even at level 1 it makes the target take more damage.", "<b>Veneno é obrigatório nos chefes.</b> Mesmo no nível 1, o alvo recebe mais dano.", "<b>El veneno es obligatorio contra jefes.</b> Incluso a nivel 1 el objetivo recibe más daño.", "<b>打首領必備毒。</b>即使 1 級也會讓目標承受更多傷害。"),
              T("<b>Danger 8 uses Fire arrows</b>: most monsters there are weak to fire.", "<b>No Perigo 8 use flecha Fire</b>: quase todo monstro de lá é fraco a fogo.", "<b>En Peligro 8 usa flechas Fire</b>: casi todos los monstruos son débiles al fuego.", "<b>危險度 8 用 Fire 箭</b>：大多數怪物怕火。")],
        later=T("Finish every quest, try the Endless Tower as high as you can (it gives legendary slots) and keep your Rebirths going. The Hell 15 build comes with Part 2.",
                "Termine todas as quests, suba a Endless Tower o máximo que der (ela dá slots de lendária) e continue fazendo Rebirth. A build de Hell 15 vem com a Parte 2.",
                "Termina todas las misiones, sube la Endless Tower todo lo que puedas (da ranuras legendarias) y sigue haciendo Rebirth. La build de Hell 15 llega con la Parte 2.",
                "完成所有任務、盡量爬無盡之塔（給傳說欄位）並持續轉生。Hell 15 流派將在第 2 部公開。")),
    "whitesmith-beginner": dict(
        phase1=T("Cart Revolution clears the map and Mammonite kills the bosses. At run level 20 you become Blacksmith and Axe Tornado takes over the area damage: the more you kill, the more spawns and the faster you level.",
                 "O Cart Revolution limpa o mapa e o Mammonite mata os chefes. No nível 20 da run você vira Blacksmith e o Axe Tornado assume o dano em área: quanto mais você mata, mais monstros nascem e mais rápido sobe.",
                 "Cart Revolution limpia el mapa y Mammonite mata a los jefes. En el nivel 20 de la partida te vuelves Blacksmith y Axe Tornado toma el daño en área: cuanto más matas, más aparecen y más rápido subes.",
                 "Cart Revolution 清圖，Mammonite 打首領。遊戲中 20 級轉 Blacksmith，由 Axe Tornado 接手範圍傷害：殺越多，生越多，升級越快。"),
        phase2=T("Whitesmith on Hell 10 and Hell 15: Mammonite EX cast by you and by your cards, purple gear and one soul, with a Tomahawk that Oridecon Research refines during the run.",
                 "Whitesmith no Hell 10 e Hell 15: Mammonite EX lançado por você e pelas cartas, equipamento roxo e uma alma, com um Tomahawk que o Oridecon Research refina durante a run.",
                 "Whitesmith en Hell 10 y Hell 15: Mammonite EX lanzado por ti y por tus cartas, equipo morado y un alma, con un Tomahawk que Oridecon Research refina durante la partida.",
                 "Whitesmith 打 Hell 10 與 Hell 15：自己與卡片施放 Mammonite EX，紫裝加一個靈魂，Tomahawk 由 Oridecon Research 在遊戲中精煉。"),
        early=["cart_revolution", "mammonite", "pushcart", "discount", "first_aid"], late=["axe_tornado", "over_thrust", "weapon_perfection", "hammer_fall"],
        evo=[("cart_revolution", "pushcart"), ("mammonite", "discount"), ("axe_tornado", "weapon_perfection"), ("over_thrust", "skin_tempering")],
        lim=[("pushcart", "1"), ("discount", "1"), ("axe_tornado", "10")],
        stats=T("STR, DEX and LUK, with AGI as a filler. Flat damage beats percentages early on.", "STR, DEX e LUK, com AGI para completar. No começo, dano fixo vale mais que porcentagem.", "STR, DEX y LUK, con AGI de relleno. Al inicio el daño fijo vale más que el porcentaje.", "STR、DEX 與 LUK，AGI 補位。前期固定傷害比百分比好。"),
        skip=T("First Aid is your healing. Before your Rebirth, the video leaves the Whitesmith skills for later.", "First Aid é a sua cura. Antes do Rebirth, o vídeo deixa as skills de Whitesmith para depois.", "First Aid es tu curación. Antes del Rebirth, el video deja las habilidades de Whitesmith para después.", "First Aid 是你的治療。轉生前影片先不拿 Whitesmith 技能。"),
        swap=T("The Hypnotist: remove Discount once you have Mammonite EX, and swap Cart Revolution for Axe Tornado after the job change.", "Na Hypnotist: tire o Discount quando tiver o Mammonite EX, e troque o Cart Revolution pelo Axe Tornado depois da mudança de classe.",
               "En la Hypnotist: quita Discount cuando tengas Mammonite EX, y cambia Cart Revolution por Axe Tornado tras el cambio de oficio.", "催眠師：拿到 Mammonite EX 後移除 Discount；轉職後把 Cart Revolution 換成 Axe Tornado。"),
        runs=[(T("After Danger 1", "Depois do Perigo 1", "Después de Peligro 1", "危險度 1 之後"), ["great_axe", "ring"]),
              (T("After Danger 5", "Depois do Perigo 5", "Después de Peligro 5", "危險度 5 之後"), ["rosary", "goggles", "high_heels"])],
        kit=[("weapon", "great_axe"), ("head", "goggles"), ("armor", "glittering_jacket"), ("shoes", "high_heels"), ("acc1", "ring"), ("acc2", "rosary")],
        refine=5, refnote=T("Refine the weapon first, to +5. Great Axe and accessories are the first items to bring home.", "Refine a arma primeiro, até +5. Great Axe e acessórios são os primeiros itens a levar para casa.", "Refina primero el arma, a +5. Great Axe y accesorios son los primeros objetos a llevar.", "武器先精煉到 +5。Great Axe 與飾品優先帶回。"),
        hell="RY8F516F",
        hellnote=T("Skill damage on every piece is the rule. No Eddga card? Use High Orc in the shoes. No Golden Axe soul? The video also clears Hell 15 with the Soul of Ktullanux: see the intermediate guide for that run.",
                   "A regra é dano de skill em toda peça. Sem carta Eddga? Use High Orc nos sapatos. Sem a alma Golden Axe? O vídeo também fecha o Hell 15 com a Soul of Ktullanux: essa run está no guia intermediário.",
                   "La regla es daño de habilidad en cada pieza. ¿Sin carta Eddga? Usa High Orc en los zapatos. ¿Sin el alma Golden Axe? El video también supera Hell 15 con la Soul of Ktullanux: esa partida está en la guía intermedia.",
                   "原則是每件都要技能傷害。沒有 Eddga 卡就在鞋子用 High Orc；沒有 Golden Axe 之魂，影片也用 Soul of Ktullanux 打完 Hell 15，見中階攻略。"),
        album=["baphomet", "satan_morroc"], plag=None, plagtext=T("Not used in Part 1. For Hell 15 the run uses Signum Crucis.", "Não é usado na Parte 1. No Hell 15 a run usa Signum Crucis.", "No se usa en la Parte 1. En Hell 15 la partida usa Signum Crucis.", "第 1 部沒用到；Hell 15 用 Signum Crucis。"),
        pacts=["frenzy", "grace", "devotion", "agony"], pactnow=["frenzy"], pacthell=["agony", "devotion", "grace"], dishes=["rice_cake"], dishhell=["mastela_wine", "immortal_stew", "twin_skewer"], pet="drainliar",
        kafra=T("Card Album first, then Bubble Gum.", "Card Album primeiro, depois Bubble Gum.", "Card Album primero, luego Bubble Gum.", "先 Card Album，再 Bubble Gum。"),
        cards=["angeling", "mastering", "spore", "orc_baby", "freezer", "nine_tail", "clock", "rideword", "venatu", "cookie_xmas", "high_orc", "hodremlin", "furious_snowier"],
        tips=[T("<b>Danger 8 needs damage at level 20.</b> Get Axe Tornado right after the job change and keep refining during the run.", "<b>No Perigo 8 o dano chega no nível 20.</b> Pegue o Axe Tornado logo após a mudança de classe e continue refinando na run.", "<b>En Peligro 8 el daño llega en el nivel 20.</b> Toma Axe Tornado tras el cambio de oficio y sigue refinando en la partida.", "<b>危險度 8 靠 20 級後的傷害。</b>轉職後立刻拿 Axe Tornado，遊戲中持續精煉。"),
              T("<b>Hell 15: kite at first</b>, and turn Death Sentence off if it keeps killing you.", "<b>Hell 15: corra no começo</b>, e desligue o Death Sentence se ele ficar matando você.", "<b>Hell 15: muévete al inicio</b>, y apaga Death Sentence si te sigue matando.", "<b>Hell 15 開局要走位</b>；一直被 Death Sentence 殺就關掉。")],
        later=T("The Golden Axe soul is the upgrade to look for. Lucky traits (drop chance) pay off on this cheap build.", "A alma Golden Axe é o upgrade a buscar. Traits Lucky (chance de drop) compensam nesta build barata.", "El alma Golden Axe es la mejora a buscar. Los traits Lucky (probabilidad de drop) rinden en esta build barata.", "目標升級是 Golden Axe 之魂。這個便宜流派適合堆 Lucky 特性（掉落率）。")),
    "creator-beginner": dict(
        phase1=T("Cart Revolution for area damage until run level 20, with First Aid to survive. Then you become Alchemist and Demonstration burns the ground: burning is what clears the map.",
                 "Cart Revolution para dano em área até o nível 20 da run, com First Aid para sobreviver. Depois você vira Alchemist e a Demonstration queima o chão: é a queimadura que limpa o mapa.",
                 "Cart Revolution para daño en área hasta el nivel 20 de la partida, con First Aid para sobrevivir. Luego te vuelves Alchemist y Demonstration quema el suelo: la quemadura limpia el mapa.",
                 "遊戲中 20 級前用 Cart Revolution 打範圍，First Aid 保命。之後轉 Alchemist，Demonstration 燒地板：靠燃燒清圖。"),
        phase2=T("Bosses: Acid Terror (ranged) and Mammonite EX (melee). The author's own lesson after Danger 9: take Mammonite to level 10 and keep its EX, it was missed on Randgris.",
                 "Chefes: Acid Terror (à distância) e Mammonite EX (corpo a corpo). A lição do próprio autor depois do Perigo 9: leve o Mammonite ao nível 10 e mantenha o EX, ele fez falta na Randgris.",
                 "Jefes: Acid Terror (a distancia) y Mammonite EX (cuerpo a cuerpo). La lección del propio autor tras Peligro 9: sube Mammonite a nivel 10 y mantén su EX, hizo falta con Randgris.",
                 "首領：Acid Terror（遠程）與 Mammonite EX（近戰）。作者在危險度 9 後的心得：把 Mammonite 升到 10 並保留 EX，打 Randgris 時很缺。"),
        early=["cart_revolution", "mammonite", "pushcart", "discount", "first_aid"], late=["demonstration", "acid_terror", "axe_mastery", "learning_potion"],
        evo=[("cart_revolution", "pushcart"), ("mammonite", "discount"), ("demonstration", "axe_mastery"), ("acid_terror", "learning_potion")],
        lim=[("discount", "1"), ("first_aid", "5"), ("axe_mastery", "15")],
        stats=T("Acid Terror and Demonstration: <b>STR and DEX</b>. Homunculus or Bio Cannibalize: <b>INT and DEX</b>. LUK is always welcome.", "Acid Terror e Demonstration: <b>STR e DEX</b>. Homúnculo ou Bio Cannibalize: <b>INT e DEX</b>. LUK é sempre bem-vinda.",
                "Acid Terror y Demonstration: <b>STR y DEX</b>. Homúnculo o Bio Cannibalize: <b>INT y DEX</b>. LUK siempre viene bien.", "Acid Terror 與 Demonstration：<b>STR 與 DEX</b>。生命體或 Bio Cannibalize：<b>INT 與 DEX</b>。LUK 永遠不嫌多。"),
        skip=T("Don't put too many picks in First Aid. Before your Rebirth, the video skips the Creator skill (Acid Demonstration).", "Não gaste escolhas demais em First Aid. Antes do Rebirth, o vídeo pula a skill de Creator (Acid Demonstration).", "No gastes demasiadas elecciones en First Aid. Antes del Rebirth, el video se salta la habilidad de Creator (Acid Demonstration).", "First Aid 不要點太多。轉生前影片跳過 Creator 技能（Acid Demonstration）。"),
        swap=T("At the Hypnotist, swap Cart Revolution for Demonstration after the job change.", "Na Hypnotist, troque o Cart Revolution pela Demonstration depois da mudança de classe.", "En la Hypnotist, cambia Cart Revolution por Demonstration tras el cambio de oficio.", "轉職後在催眠師把 Cart Revolution 換成 Demonstration。"),
        runs=[(T("After Danger 3", "Depois do Perigo 3", "Después de Peligro 3", "危險度 3 之後"), ["bloody_axe", "belt", "crystal_pumps"]),
              (T("From Danger 6 on", "Do Perigo 6 em diante", "Desde Peligro 6", "危險度 6 起"), ["tomahawk", "ring"])],
        kit=[("weapon", "tomahawk"), ("head", "ribbon"), ("armor", "saints_robe"), ("garment", "heavenly_maiden_robe"), ("shoes", "crystal_pumps"), ("acc1", "belt"), ("acc2", "earring")],
        refine=4, refnote=T("Refine to +4. The rule in the video is a purple axe plus <b>skill damage</b> on everything; the ribbon, robe, cape and earring here are the normal pieces that have it. The Bloody Axe was a lucky legendary.",
                            "Refine até +4. A regra do vídeo é um machado roxo mais <b>dano de skill</b> em tudo; a fita, o robe, a capa e o brinco daqui são as peças normais que têm isso. O Bloody Axe foi um lendário de sorte.",
                            "Refina a +4. La regla del video es un hacha morada más <b>daño de habilidad</b> en todo; la cinta, la túnica, la capa y el pendiente son las piezas normales que lo tienen. El Bloody Axe fue una legendaria con suerte.",
                            "精煉到 +4。影片原則是紫色斧頭加上全身<b>技能傷害</b>；這裡的緞帶、長袍、披肩與耳環就是有該屬性的一般裝備。Bloody Axe 是運氣好掉的傳說。"),
        hell=None, hellnote=None, album=["eddga", "randgris_fallen"], plag=None, plagtext=T("Not used in the video.", "Não é usado no vídeo.", "No se usa en el video.", "影片未使用。"),
        pacts=["frenzy"], pactnow=["frenzy"], pacthell=[], dishes=["rice_cake"], dishhell=[], pet="lunatic",
        kafra=T("Card Album once or twice, then everything; Bloody Branch and, at the Sage, Holy Water. All profile points in LUK.", "Card Album uma ou duas vezes, depois tudo; Bloody Branch e, no Sage, Holy Water. Todos os pontos do perfil em LUK.", "Card Album una o dos veces, luego todo; Bloody Branch y, en el Sage, Holy Water. Todos los puntos del perfil en LUK.", "Card Album 升一兩級，再升其他；Bloody Branch，以及賢者的 Holy Water。個人點數全 LUK。"),
        cards=["angeling", "mastering", "eclipse"],
        tips=[T("<b>Go for the highest Danger you can</b> in Payon, and free Nakurusa there to refine.", "<b>Vá no maior Perigo que conseguir</b> em Payon, e liberte o Nakurusa lá para refinar.", "<b>Ve al Peligro más alto que puedas</b> en Payon, y libera allí a Nakurusa para refinar.", "<b>在 Payon 挑戰你能打的最高危險度</b>，並在那裡解救 Nakurusa 來精煉。")],
        later=T("Finish the quests of every map, level everything at the Kafra and Chingue, and do your Rebirth as soon as you can. The Hell 15 build comes with Part 2.", "Termine as quests de todos os mapas, suba tudo na Kafra e no Chingue, e faça o Rebirth assim que der. A build de Hell 15 vem com a Parte 2.",
                "Termina las misiones de todos los mapas, sube todo en Kafra y Chingue, y haz tu Rebirth en cuanto puedas. La build de Hell 15 llega con la Parte 2.", "完成每張地圖任務，卡普拉與 Chingue 全升，並盡快轉生。Hell 15 流派將在第 2 部公開。")),
}

# card -> (stage, Danger of its region); spawn/event tables of 0.2.15 (Prontera Field: the map screen's monster list)
WHERE = {"angeling": ("prontera", 1), "mastering": ("prontera", 1), "eclipse": ("prontera", 1), "vagabond_wolf": ("payon", 2), "spore": ("payon", 2), "nine_tail": ("pay_cave", 2),
         "freezer": ("turtle", 3), "vitata": ("anthell", 4), "argiope": ("anthell", 4), "orc_baby": ("orc", 5), "high_orc": ("orc_dun", 5), "hornet": ("mjolnir", 6),
         "clock": ("clock_tower", 6), "rideword": ("clock_tower", 6), "katrinn": ("biolab", 9), "venatu": ("juperos", 9), "cookie_xmas": ("toy_factory", 10),
         "hodremlin": ("ra_san", 12), "furious_snowier": ("ice_dun", 12)}
PETS = ["drainliar", "spore", "lunatic", "isis"]


def sections(gid, R, L, n, H, ctx):
    """HTML of sections 6-11. R = content_runs (shared helpers), ctx = names and the class skill tables of body_beg."""
    tr = lambda *a: T(*a)[L]
    k = K[gid]; base, job, trans = ctx["base"], ctx["job"], ctx["trans"]
    part2 = k["hell"]
    sk = lambda i: f'{R.ico("skill", i, "small")} <b>{R.esc(R.nm("skills", i))}</b>'
    up = lambda i: f"<b>{i.upper()}</b>" if len(i) == 3 and i in R.STAT_FULL.values() else sk(i)
    item = lambda i: f'{R.ico("item", i, "small")} <b>{R.esc(R.nm("items", i))}</b>'
    card = lambda c: f'{R.ico("card", c, "cardic")} {R.esc(R.nm("cards", c + "_card").replace(" Card", ""))}'
    dn = R.DANGER[L]
    evo = "".join(f"<tr><td>{sk(a)}</td><td>{sk(b)}</td></tr>" for a, b in k["evo"])
    lim = "".join(f"<tr><td>{up(a)}</td><td class='n'>{v}</td></tr>" for a, v in k["lim"])
    runs = "".join(f"<tr><td><b>{a[L]}</b></td><td>{' · '.join(item(i) for i in its)}</td></tr>" for a, its in k["runs"])
    kit = ""
    for s, i in k["kit"]:
        d = R.desc("items", i, L)
        kit += (f'<div class="g"><div class="gh">{R.ico("item", i)}<div><div class="slot">{R.slot_name(s, i, L)}</div><div class="gn">{R.esc(R.nm("items", i))}</div>'
                f'<div class="gs">+{k["refine"]}</div></div></div>' + (f'<div class="why">{R.esc(d)}</div>' if d else "") + "</div>")
    hell = ""
    if part2:
        d = R.load(part2)
        hell = (f'<h3>{tr("Hell 15 kit (phase 2)", "Kit de Hell 15 (fase 2)", "Kit de Hell 15 (fase 2)", "Hell 15 套裝（第 2 階段）")}</h3>'
                f'<p class="muted">{tr("From the game export of the run.", "Do export da run feito pelo jogo.", "Del export de la partida del juego.", "來自該場的遊戲匯出。")} {R.run_facts(d, L)}</p>'
                f'<div class="box y">{k["hellnote"][L]}</div><div class="grid">{R.gear_html(d, L)}</div>')
    else:
        hell = (f'<div class="box y"><b>{tr("Hell 15 kit", "Kit de Hell 15", "Kit de Hell 15", "Hell 15 套裝")}:</b> '
                + tr("it comes with the author's Part 2 video.", "vem com o vídeo da Parte 2 do autor.", "llega con el video de la Parte 2 del autor.", "將隨作者第 2 部影片公開。") + "</div>")
    where = "".join(f"<tr><td>{card(c)}</td><td>{C.eng('stage:' + WHERE[c][0])}</td><td class='n'>{dn} {WHERE[c][1]}</td><td>{R.esc(R.desc('cards', c + '_card', L))}</td></tr>" for c in k["cards"])
    prows = ""
    for p in k["pacts"]:
        u = R.GD["PACTS"][p].get("unlock", 0)
        when = tr("from the start", "desde o começo", "desde el inicio", "一開始") if not u else tr(f"beat Danger {u}", f"vença o Perigo {u}", f"vence Peligro {u}", f"打贏危險度 {u}")
        prows += f"<tr><td>{R.ico('pact', p)} <b>{R.esc(R.nm('pacts', p))}</b></td><td class='n'>{when}</td><td>{R.esc(R.desc('pacts', p, L))}</td></tr>"
    pnow = R.chips("pact", k["pactnow"]); phell = R.chips("pact", k["pacthell"])
    pbox = f'<p>{tr("Start", "Começo", "Inicio", "開始")}: {pnow}.' + (f'<br>Hell 15: {phell}.' if phell else "") + "</p>"
    qst = lambda d: C.eng("stage:" + R.GD["RECIPES"][d]["quest"]) if R.GD["RECIPES"][d].get("quest") else ""
    dish = "".join(f"<li>{R.ico('dish', d)} <b>{R.esc(R.nm('dishes', d))}</b> <span class='muted'>({tr('quest', 'quest', 'misión', '任務')}: {qst(d)})</span>: {R.esc(R.desc('dishes', d, L))}</li>" for d in k["dishes"] + k["dishhell"])
    pets = "".join(f"<tr><td>{R.ico('pet', p)} <b>{R.esc(R.nm('pets', p))}</b></td><td>{R.esc(R.desc('pets', p, L))}</td><td>{R.esc(R.GD['PETS'][p].get('item', ''))}</td></tr>" for p in PETS)
    album = " · ".join(card(c) for c in k["album"])
    if part2:
        st = R.load(part2)["state"]
        album += (f'<br><b>Hell 15:</b> ' + " · ".join(card(c[:-5]) for c in st["album"]))
        pets_h = f'<p>Hell 15: {R.chips("pet", [st["pet"]])} · Plagiarism {R.chips("skill", st["plag"])}</p>'
    else: pets_h = ""
    tips = [T("<b>Legendaries first.</b> If a legendary drops, bring it home before anything else.", "<b>Lendárias primeiro.</b> Se cair uma lendária, leve para casa antes de qualquer coisa.", "<b>Legendarias primero.</b> Si cae una legendaria, llévatela antes que nada.", "<b>傳說優先。</b>掉了傳說就先帶回家。"),
            T("<b>Refine during the run.</b> The ores you pick up refine what you are wearing; accessories and weapon first, for damage.", "<b>Refine durante a run.</b> Os minérios que você pega refinam o que está usando; acessórios e arma primeiro, pelo dano.", "<b>Refina durante la partida.</b> Los minerales que recoges refinan lo que llevas; accesorios y arma primero, por el daño.", "<b>遊戲中精煉。</b>撿到的礦石可精煉身上裝備；先飾品與武器提升傷害。"),
            T("<b>Auto-sell:</b> keep blue and purple unticked until every slot is filled, then leave only purple.", "<b>Venda automática:</b> deixe azul e roxo desmarcados até encher todos os slots; depois deixe só o roxo.", "<b>Venta automática:</b> deja azul y morado sin marcar hasta llenar todas las ranuras; luego solo morado.", "<b>自動販售：</b>欄位未滿前不要勾藍與紫，之後只留紫裝。"),
            T("<b>Profile points:</b> every class level gives points in character select → Profile. The videos put them all in LUK.", "<b>Pontos do perfil:</b> cada nível de classe dá pontos na seleção de personagem → Profile. Os vídeos colocam todos em LUK.", "<b>Puntos del perfil:</b> cada nivel de clase da puntos en la selección de personaje → Profile. Los videos los ponen todos en LUK.", "<b>個人點數：</b>每個職業等級會給點數（角色選擇 → Profile），影片全點 LUK。"),
            T("<b>Do the quest of every map</b>: NPCs, dishes and pets come from them.", "<b>Faça a quest de cada mapa</b>: NPCs, pratos e pets vêm delas.", "<b>Haz la misión de cada mapa</b>: de ahí salen NPC, platos y mascotas.", "<b>每張地圖的任務都要做</b>：NPC、料理與寵物都從這來。")] + k["tips"]
    chk = [tr("All 4 Prontera NPCs unlocked (Klaws, Nakurusa, Abstract, Altair)", "Os 4 NPCs de Prontera liberados (Klaws, Nakurusa, Abstract, Altair)", "Los 4 NPC de Prontera desbloqueados (Klaws, Nakurusa, Abstract, Altair)", "普隆德拉 4 個 NPC 都解鎖（Klaws、Nakurusa、Abstract、Altair）"),
           tr(f"{base} class level 30 + 4 Ymir Fragments, then Rebirth at the Valkyrie", f"Nível de classe 30 no {base} + 4 Fragmentos de Ymir, depois Rebirth na Valkyrie", f"Nivel de clase 30 en {base} + 4 Fragmentos de Ymir, luego Rebirth con la Valkyrie", f"{base} 職業等級 30 + 4 個尤米爾碎片，然後找 Valkyrie 轉生"),
           tr("Pact of Fury taken from Gray before the first run", "Pact of Fury pego com o Gray antes da primeira run", "Pact of Fury tomado de Gray antes de la primera partida", "第一場前向 Gray 拿 Pact of Fury"),
           tr(f"Full starter kit at +{k['refine']}", f"Kit inicial completo em +{k['refine']}", f"Kit inicial completo a +{k['refine']}", f"新手套裝全部 +{k['refine']}"),
           tr("Album slots bought at the Kafra and filled, MVP cards first", "Slots do álbum comprados na Kafra e cheios, cartas de MVP primeiro", "Ranuras del álbum compradas en Kafra y llenas, cartas de MVP primero", "卡普拉買滿卡冊欄位並放滿，MVP 卡優先")]
    if k["plag"]: chk.append(tr("Enchant Deadly Poison copied from Baphomet and set in Plagiarism", "Enchant Deadly Poison copiado do Baphomet e colocado no Plagiarism", "Enchant Deadly Poison copiado de Baphomet y puesto en Plagiarism", "從 Baphomet 複製 Enchant Deadly Poison 並設到剽竊"))
    nxt = ""
    if ctx["nxt"]: nxt = f'<p class="next"><a href="../intermediate/">{ctx["nxt"][L]} &rarr;</a></p>'
    return f"""
<section id="{L}-s6"><h2>{n['s6']}{H['s6']}</h2><div class="two">
<div class="box"><h3>{tr("Phase 1", "Fase 1", "Fase 1", "第 1 階段")}</h3><p>{k['phase1'][L]}</p></div>
<div class="box y"><h3>{tr("Phase 2", "Fase 2", "Fase 2", "第 2 階段")}</h3><p>{k['phase2'][L]}</p></div></div>
<p class="muted">{tr(f"The video account is already reborn, so it goes straight to {trans} and leaves its skills aside. On a new account you become {job}.", f"A conta do vídeo já renasceu, então ela vai direto para {trans} e deixa as skills dele de lado. Numa conta nova você vira {job}.",
   f"La cuenta del video ya renació, así que va directo a {trans} y deja de lado sus habilidades. En una cuenta nueva te vuelves {job}.", f"影片帳號已轉生，所以直接轉 {trans} 並略過其技能；新帳號會轉 {job}。")}</p></section>

<section id="{L}-s7"><h2>{n['s7']}{H['s7']}</h2><div class="two">
<div class="box"><h3>{tr("Levels 1 to 19", "Níveis 1 a 19", "Niveles 1 a 19", "等級 1 到 19")}</h3><p>{' · '.join(sk(i) for i in k['early'])}</p>
<h3>{tr("Level 20 and up", "Nível 20 em diante", "Nivel 20 en adelante", "20 級以後")}</h3><p>{' · '.join(sk(i) for i in k['late'])}</p><p>{k['skip'][L]}</p><p>{k['swap'][L]}</p></div>
<div class="box g"><h3>{tr("Stats", "Atributos", "Atributos", "能力值")}</h3><p>{k['stats'][L]}</p>
<h3>{tr("Limits in the priority list", "Limites na lista de prioridade", "Límites en la lista de prioridad", "優先清單上限")}</h3><div class="tw"><table><tbody>{lim}</tbody></table></div></div></div>
<h3>{tr("Evolutions (EX)", "Evoluções (EX)", "Evoluciones (EX)", "進化（EX）")}</h3><p class="muted">{tr("The skill at its max level 5, plus the passive at any level.", "A skill no nível máximo 5, mais a passiva em qualquer nível.", "La habilidad en su nivel máximo 5, más la pasiva en cualquier nivel.", "技能滿 5 級，加上任意等級的被動。")}</p>
<div class="tw"><table><thead><tr><th>Skill</th><th>{tr("Needs the passive", "Precisa da passiva", "Necesita la pasiva", "需要被動")}</th></tr></thead><tbody>{evo}</tbody></table></div>
{ctx['skills']}</section>

<section id="{L}-s8"><h2>{n['s8']}{H['s8']}</h2>
<h3>{tr("What to bring home after each run", "O que levar para casa depois de cada run", "Qué llevar después de cada partida", "每場後帶回什麼")}</h3>
<p class="muted">{tr("3 items per MVP win. Purple pieces with 3 card slots are the ones to keep.", "3 itens por vitória no MVP. Fique com as peças roxas de 3 slots de carta.", "3 objetos por victoria contra el MVP. Quédate con las piezas moradas de 3 ranuras.", "每次打贏 MVP 帶 3 件。優先留 3 卡槽的紫裝。")}</p>
<div class="tw"><table><tbody>{runs}</tbody></table></div>
<h3>{tr("Starter kit (phase 1)", "Kit inicial (fase 1)", "Kit inicial (fase 1)", "新手套裝（第 1 階段）")}</h3><div class="box">{k['refnote'][L]}</div><div class="grid">{kit}</div>
{hell}
<h3>{tr("Where the cards drop", "Onde as cartas caem", "Dónde caen las cartas", "卡片掉落地點")}</h3>
<div class="tw"><table><thead><tr><th>{tr("Card", "Carta", "Carta", "卡片")}</th><th>{tr("Map", "Mapa", "Mapa", "地圖")}</th><th>{tr("Opens at", "Abre em", "Se abre en", "開放於")}</th><th>{tr("Effect", "Efeito", "Efecto", "效果")}</th></tr></thead><tbody>{where}</tbody></table></div></section>

<section id="{L}-s9"><h2>{n['s9']}{H['s9']}</h2>
<div class="tw"><table><thead><tr><th>{tr("Pact", "Pacto", "Pacto", "契約")}</th><th>{tr("Opens", "Abre", "Se abre", "解鎖")}</th><th></th></tr></thead><tbody>{prows}</tbody></table></div>
<div class="two"><div class="box"><h3>{tr("Pacts by phase", "Pactos por fase", "Pactos por fase", "各階段契約")}</h3>{pbox}</div>
<div class="box"><h3>Plagiarism</h3><p>{R.ico("skill", k["plag"], "small") if k["plag"] else ""} {k['plagtext'][L]}</p></div></div>
<h3>{tr("Pets", "Pets", "Mascotas", "寵物")}</h3><p class="muted">{tr("Any pet is fine at first. Lunatic for cards, Spore for EXP, Drainliar to survive, Isis for damage.", "No começo qualquer pet serve. Lunatic para cartas, Spore para EXP, Drainliar para sobreviver, Isis para dano.", "Al inicio cualquier mascota sirve. Lunatic para cartas, Spore para EXP, Drainliar para sobrevivir, Isis para daño.", "一開始任何寵物都行。Lunatic 刷卡、Spore 經驗、Drainliar 保命、Isis 傷害。")}</p>
<div class="tw"><table><thead><tr><th>Pet</th><th>{tr("Effect", "Efeito", "Efecto", "效果")}</th><th>{tr("Tamed with", "Doma com", "Se doma con", "馴服道具")}</th></tr></thead><tbody>{pets}</tbody></table></div>{pets_h}
<div class="two"><div class="box"><h3>{tr("Dishes (Klaws)", "Pratos (Klaws)", "Platos (Klaws)", "料理（Klaws）")}</h3><ul>{dish}</ul></div>
<div class="box"><h3>{tr("Album", "Álbum", "Álbum", "卡冊")}</h3><p>{album}</p><h3>Kafra</h3><p>{k['kafra'][L]}</p></div></div></section>

<section id="{L}-s10"><h2>{n['s10']}{H['s10']}</h2><ul class="tips">{''.join(f'<li>{x[L]}</li>' for x in tips)}</ul></section>

<section id="{L}-s11"><h2>{n['s11']}{H['s11']}</h2><div class="box"><p>{k['later'][L]}</p></div><ul class="check">{''.join(f'<li>{x}</li>' for x in chk)}</ul>{nxt}</section>"""
