"""Shared "how many Right Hand Mastery levels" box for the Kagerou guides.

Game data (0.2.7): Right Hand Mastery bleed chance 10% at Lv 1, +5% per level to Lv 5 (30%), then over-level scaling;
Blood Pact +30%; Beelzebub Card +30% each. A basic-attack hit bleeds when a random roll is under the chance, so
anything over 100% is wasted. RHM levels below come from bleed_model (lvm cap 5).
"""

ROWS = [(0, "70%", "27"), (1, "40%", "9"), (2, "10%", "1"), (3, "0%", None)]


def rhm_box(L, ico):
    tr = lambda en, pt, es, zh: {"en": en, "pt": pt, "es": es, "zh": zh}[L]
    only_dmg = tr("1 (damage only)", "1 (só pelo dano)", "1 (solo por el daño)", "1（只為傷害）")
    rows = "".join(
        f"<tr><td>{ico('card_beelzebub', 'cardic')} <b>{n}×</b></td><td class='n'>{30 + 30 * n}%</td><td class='n'>{need}</td>"
        f"<td class='n'><b>{lv or only_dmg}</b></td></tr>" for n, need, lv in ROWS)
    return f'''<div class="box y rhm"><h3>{ico('skill_right_hand_mastery', 'small')} {tr("How many Right Hand Mastery levels?", "Quantos níveis de Right Hand Mastery?", "¿Cuántos niveles de Right Hand Mastery?", "Right Hand Mastery 要點幾級？")}</h3>
<p style="margin:0 0 8px">{tr("Bleed chance stops at <b>100%</b>: past that every hit already bleeds, so extra chance is wasted. It adds up from <b>Blood Pact (30%)</b>, <b>Beelzebub Card (30% each)</b> and <b>Right Hand Mastery</b> (10% at level 1, +5% per level). The more Beelzebub cards you use, the fewer RHM levels you need.",
"A chance de sangrar para em <b>100%</b>: acima disso todo golpe já sangra, então o resto é desperdício. Ela soma <b>Blood Pact (30%)</b>, <b>Carta Beelzebub (30% cada)</b> e <b>Right Hand Mastery</b> (10% no nível 1, +5% por nível). Quanto mais cartas Beelzebub você usa, menos níveis de RHM você precisa.",
"La probabilidad de sangrado se detiene en <b>100%</b>: por encima cada golpe ya sangra, así que el resto se desperdicia. Suma <b>Blood Pact (30%)</b>, <b>Carta Beelzebub (30% cada una)</b> y <b>Right Hand Mastery</b> (10% en nivel 1, +5% por nivel). Cuantas más cartas Beelzebub uses, menos niveles de RHM necesitas.",
"流血機率最高 <b>100%</b>：超過後每一下都已經流血，多的就浪費了。來源是 <b>鮮血契約（30%）</b>、<b>Beelzebub 卡（每張 30%）</b> 與 <b>Right Hand Mastery</b>（1 級 10%，每級 +5%）。Beelzebub 卡越多，RHM 需要的等級越少。")}</p>
<div class="tw"><table><thead><tr><th>{tr("Beelzebub cards", "Cartas Beelzebub", "Cartas Beelzebub", "Beelzebub 卡")}</th><th>{tr("With Blood Pact", "Com Blood Pact", "Con Blood Pact", "加鮮血契約")}</th><th>{tr("RHM must add", "RHM precisa somar", "RHM debe sumar", "RHM 需補")}</th><th>{tr("RHM level for 100%", "Nível de RHM p/ 100%", "Nivel de RHM p/ 100%", "100% 所需 RHM 等級")}</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="muted" style="margin:6px 0 0">{tr("Each RHM level also gives +8% basic-attack damage, so a level or two over the line is not wasted.", "Cada nível de RHM também dá +8% de dano no ataque básico, então um ou dois níveis a mais não são desperdício.", "Cada nivel de RHM también da +8% de daño al ataque básico, así que uno o dos niveles de más no se desperdician.", "每級 RHM 也給 +8% 普攻傷害，多一兩級不算浪費。")}</p></div>'''
