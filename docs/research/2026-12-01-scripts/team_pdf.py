"""PDF report for team 37413 (Alpha Bees). venv python, repo root. args: scratchpad, out pdf."""
import json, os, sys
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, CondPageBreak, NextPageTemplate
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.lib.utils import ImageReader

S, OUTPDF = sys.argv[1], sys.argv[2]; D = os.path.join(S, "t37413"); TEAM = 37413
t = json.load(open(f"{D}/t.json")); mxw = json.load(open(f"{S}/mxw/mxw.json")); an = json.load(open(f"{S}/report/analysis.json")); su = json.load(open(f"{S}/season-update.json"))
j = json.load(open("data/season-pull/2026/MXMOQ.json"))
F = "/usr/share/fonts/truetype/dejavu/"
for n, f in (("DV", "DejaVuSans.ttf"), ("DVB", "DejaVuSans-Bold.ttf"), ("DVI", "DejaVuSans-Oblique.ttf"), ("DVC", "DejaVuSansCondensed.ttf"), ("DVCB", "DejaVuSansCondensed-Bold.ttf")):
    pdfmetrics.registerFont(TTFont(n, F + f))
registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVB")
AC = colors.HexColor("#0f7b8a"); AC_L = colors.HexColor("#E3F2F4"); INK = colors.HexColor("#1f1f1f"); MUTED = colors.HexColor("#6b6b6b"); LINE = colors.HexColor("#d9d9d9")
HL = colors.HexColor("#D2ECEF"); RED = colors.HexColor("#b83232")
st = {
    "title": ParagraphStyle("t", fontName="DVB", fontSize=23, leading=28, textColor=INK, spaceAfter=6),
    "subtitle": ParagraphStyle("s", fontName="DV", fontSize=11.5, leading=15, textColor=MUTED),
    "h1": ParagraphStyle("h1", fontName="DVB", fontSize=15, leading=19, textColor=INK, spaceBefore=4, spaceAfter=8),
    "h2": ParagraphStyle("h2", fontName="DVB", fontSize=11.5, leading=15, textColor=AC, spaceBefore=10, spaceAfter=4),
    "body": ParagraphStyle("b", fontName="DV", fontSize=9.3, leading=13.2, textColor=INK, spaceAfter=5),
    "bullet": ParagraphStyle("bu", fontName="DV", fontSize=9.3, leading=13.2, textColor=INK, leftIndent=12, bulletIndent=2, spaceAfter=3),
    "small": ParagraphStyle("sm", fontName="DV", fontSize=7.8, leading=10.5, textColor=MUTED, spaceAfter=4),
    "cell": ParagraphStyle("c", fontName="DVC", fontSize=7.8, leading=9.6, textColor=INK),
    "cellb": ParagraphStyle("cb", fontName="DVCB", fontSize=7.8, leading=9.6, textColor=INK),
    "callout": ParagraphStyle("co", fontName="DV", fontSize=9.5, leading=13.5, textColor=INK),
    "kpi": ParagraphStyle("k", fontName="DVB", fontSize=14, leading=17, textColor=INK, alignment=TA_CENTER),
    "kpil": ParagraphStyle("kl", fontName="DV", fontSize=7.3, leading=9.3, textColor=MUTED, alignment=TA_CENTER),
}
P = lambda x, s="body": Paragraph(x, st[s])
bullets = lambda items: [Paragraph(x, st["bullet"], bulletText="•") for x in items]
numbered = lambda items: [Paragraph(x, st["bullet"], bulletText=f"{i}.") for i, x in enumerate(items, 1)]
def img(path, w=17.2):
    iw, ih = ImageReader(path).getSize(); return Image(path, width=w * cm, height=w * cm * ih / iw)
def table(rows, widths, hl=()):
    data = [[c if not isinstance(c, str) else Paragraph(c, st["cellb" if i == 0 else "cell"]) for c in r] for i, r in enumerate(rows)]
    tb = Table(data, colWidths=[w * cm for w in widths], repeatRows=1)
    sty = [("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 2.4), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.4), ("LEFTPADDING", (0, 0), (-1, -1), 4),
           ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE), ("BACKGROUND", (0, 0), (-1, 0), AC_L), ("LINEBELOW", (0, 0), (-1, 0), 0.8, AC)]
    sty += [("BACKGROUND", (0, i), (-1, i), HL) for i in hl]
    tb.setStyle(TableStyle(sty)); return tb
def callout(html, color=AC, bg=AC_L):
    tb = Table([[Paragraph(html, st["callout"])]], colWidths=[17.2 * cm])
    tb.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("LINEBEFORE", (0, 0), (0, -1), 3, color), ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                            ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)])); return tb
def kpis(items):
    tb = Table([[Paragraph(v, st["kpi"]) for v, _ in items], [Paragraph(l, st["kpil"]) for _, l in items]], colWidths=[17.2 / len(items) * cm] * len(items))
    tb.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.5, LINE), ("LINEAFTER", (0, 0), (-2, -1), 0.5, LINE), ("TOPPADDING", (0, 0), (-1, 0), 8), ("BOTTOMPADDING", (0, 1), (-1, 1), 8)])); return tb
fp = lambda v: f"{v:.0f} %"; f1 = lambda v: f"{v:.1f}"; f2 = lambda v: f"{v:.2f}"
mk = lambda b: "✓" if b else "<font color='#b83232'>✗</font>"

def on_page(c, doc):
    c.saveState(); c.setFont("DV", 7.5); c.setFillColor(MUTED)
    c.drawString(2.2 * cm, 1.3 * cm, "Análisis de datos BIOBUZZ · Equipo 37413 Alpha Bees · San Pedro → Torreón · 1-dic-2026"); c.drawRightString(letter[0] - 2.2 * cm, 1.3 * cm, str(doc.page))
    c.setStrokeColor(AC); c.setLineWidth(1.2); c.line(2.2 * cm, letter[1] - 1.5 * cm, letter[0] - 2.2 * cm, letter[1] - 1.5 * cm); c.restoreState()
def on_cover(c, doc):
    c.saveState(); c.setFillColor(AC); c.rect(0, letter[1] - 0.9 * cm, letter[0], 0.9 * cm, stroke=0, fill=1); c.restoreState()
doc = BaseDocTemplate(OUTPDF, pagesize=letter, leftMargin=2.2 * cm, rightMargin=2.2 * cm, topMargin=2.1 * cm, bottomMargin=2 * cm,
                      title="Análisis de datos BIOBUZZ · Equipo 37413 Alpha Bees", author="FTC 30311 Iron Lion · PRIDE", subject="San Pedro (MXMOQ) → Torreón (MXCOQ)")
fr = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height)
doc.addPageTemplates([PageTemplate("cover", [fr], onPage=on_cover), PageTemplate("body", [fr], onPage=on_page)])

# per-match data with own L/PA/PE
rk = {s["team"]: s for s in su["mexico"]["MXMOQ"]["standings"]}
me_rank = rk[TEAM]
rows_m = []
for m in sorted([m for m in j["matches"] if m["tournamentLevel"] == "QUALIFICATION" and any(x["teamNumber"] == TEAM for x in m["teams"])], key=lambda m: m["matchNumber"]):
    st_ = next(x for x in m["teams"] if x["teamNumber"] == TEAM)["station"]; c = "Red" if st_.startswith("Red") else "Blue"; k = int(st_[-1])
    s = next(s for s in j["scores"] if s["matchLevel"] == "QUALIFICATION" and s["matchNumber"] == m["matchNumber"])
    b = next(a for a in s["alliances"] if a["alliance"] == c); o = next(a for a in s["alliances"] if a["alliance"] != c)
    fin, ofin = (m["scoreRedFinal"], m["scoreBlueFinal"]) if c == "Red" else (m["scoreBlueFinal"], m["scoreRedFinal"])
    rp = (3 if fin > ofin else 1 if fin == ofin else 0) + b["swarmRP"] + b["pollinator1RP"] + b["pollinator2RP"]
    rows_m.append(dict(m=m["matchNumber"], res="W" if fin > ofin else "L" if fin < ofin else "T", np=b["preFoulTotal"], onp=o["preFoulTotal"], fin=fin, ofin=ofin,
                       partner=[x["teamNumber"] for x in m["teams"] if x["station"].startswith(c) and x["teamNumber"] != TEAM][0],
                       opp="+".join(str(x["teamNumber"]) for x in m["teams"] if not x["station"].startswith(c)), tips=f"{b['autoHiveTips']}+{b['teleopHiveTips']}", otips=o["autoHiveTips"] + o["teleopHiveTips"],
                       L=b[f"autoRobot{k}Leave"], PA=b[f"autoRobot{k}Park"], PE=b[f"teleopRobot{k}Park"], lp=b["autoLeavePoints"] + b["autoParkPoints"] + b["teleopParkPoints"],
                       sw=b["swarmRP"], rp=rp, fouls=(f"{b['majorFouls']} mayor" if b["majorFouls"] else "") + (f"{b['minorFouls']} menor" if b["minorFouls"] else "") or "—"))
me = t["me"]; B = t["bench"]; R = t["mxRank"]; WT = t["worldTop"]; sim = t["sim"]; sk = list(sim); sos = t["sos"]; ps = t["pswarm"]
TT = mxw["TABLE"]; G = mxw["groups"]; mx, w1 = TT[G[0]], TT[G[1]]
tdiff = an["tipDiff"]
E = []
# ── cover
E += [Spacer(1, 2.6 * cm), P("BIOBUZZ 2026-27 · ANÁLISIS DE DATOS", "subtitle"), Spacer(1, 4), P("Equipo 37413 Alpha Bees", "title"),
      P("Qué dicen los datos de su primer regional (San Pedro, MXMOQ, 27–28 nov), cómo se comparan con México y con el mundo, y qué esperar en Torreón (MXCOQ, 11–12 dic).", "subtitle"),
      Spacer(1, 1 * cm),
      kpis([(f"{me_rank['rank'] if 'rank' in me_rank else 10}.º / 30", "lugar en San Pedro<br/>(RS 2.33, 3-3)"), (f"1.º / {t['nMX']}", "robot de México con más<br/>puntos de LEAVE + PARK"),
            ("5 de 6", "partidos con SWARM<br/>(México: 40 %)"), (f"{sim[sk[0]]['top4']:.0f}→{sim[sk[3]]['top4']:.0f} %", "P(top 4 en Torreón)<br/>hoy → con +1 TIP por partido")]),
      Spacer(1, 1 * cm),
      P("<b>Felicidades por el Judges' Choice Award y por un primer regional muy sólido como equipo novato.</b> Este documento junta todo lo que los datos oficiales permiten decir de su robot "
        "y del juego para ayudarles a preparar Torreón."),
      P("<b>Fuentes:</b> API oficial de FIRST (FTC Events v2.0), descargada el 1-dic-2026: los 30 equipos y 45 qualys de San Pedro, el qualifier de CDMX (MXTLQ) y 416 eventos del resto del mundo. "
        "Roster de Torreón: registro de FIRST México (ma-assist.com), 21 equipos inscritos al 1-dic. Todo son datos públicos; no hay datos internos de ningún equipo."),
      P("Preparado por el equipo FTC 30311 Iron Lion con PRIDE, su herramienta de estadística y scouting. [DATO] = directo de la API; [INFERENCIA] = interpretación; [MODELO] = simulación con supuestos explícitos (§8).", "small"),
      NextPageTemplate("body"), PageBreak()]

# ── 0. summary
E += [P("Resumen", "h1"),
      callout(f"<b>En una frase:</b> su robot es <b>el más confiable de México en LEAVE + PARK</b> (los 3 en 5 de 6 partidos) y eso les dio el SWARM en 5 de 6 partidos y el 10.º lugar con un robot que en puntos era el 14.º. "
              f"Lo que les falta es <b>voltear el HIVE (TIPS)</b>: con 1 TIP más por partido, su probabilidad de quedar entre los 4 primeros en Torreón pasa de ~{sim[sk[0]]['top4']:.0f} % a ~{sim[sk[3]]['top4']:.0f} % [MODELO]."),
      Spacer(1, 6), P("Lo que hacen muy bien", "h2")]
E += bullets([
    f"<b>LEAVE + PARK casi perfectos:</b> LEAVE {fp(100*me['leave'])}, PARK en AUTO {fp(100*me['parkA'])} y PARK final {fp(100*me['parkE'])}. Los 3 en el mismo partido el {fp(100*me['full13'])} de las veces: "
    f"<b>1.º de {t['nMX']} robots en México</b> y top {WT['full13']:.0f} % del mundo. En México, solo el {mx['% robots con los 3 (13 pts)']:.0f} % de las veces un robot hace los 3.",
    f"<b>Eso vale ranking:</b> con 13 puntos propios, el SWARM sale ~{ps['13']:.0f} % de las veces aunque el aliado sea un robot mexicano típico; con 8, solo {ps['8']:.0f} %. Ustedes lo sacaron en 5 de 6.",
    "<b>Sin fouls del robot que se vean en los datos:</b> sus alianzas cometieron 1 foul mayor en 6 partidos (Q9). La API registra fouls por alianza, no por robot.",
])
E += [P("Dónde está la oportunidad", "h2")]
E += bullets([
    f"<b>TIPS:</b> su robot aporta ~{me['tips']:.1f} TIPS por partido (29.º de {t['nMX']} en México). El top 10 de México aporta {B['México · top 10']['tips']:.1f} y el top 4, {B['México · top 4']['tips']:.1f}. "
    f"Un TIP vale 20 puntos, y con un TIP más que el rival se gana el {tdiff['1'][0]:.0f} % de los partidos.",
    f"<b>TIP en AUTO:</b> 0 en 6 partidos. En México solo lo logra el {mx['% con ≥ 1 TIP en AUTO']:.0f} % de las alianzas, y quien lo logra gana el {mx['% victorias con TIP en AUTO']:.0f} % de las veces (sin él, el {mx['% victorias sin TIP en AUTO']:.0f} %).",
    "<b>Q38, el único partido en que falló el autónomo</b> (sin LEAVE ni PARK en AUTO), lo perdieron por 6 puntos. Con esos 8 puntos lo ganaban y sacaban el SWARM: +4 RP, RS 3.0, ~8.º lugar. Vale la pena saber qué pasó.",
])
E += [P("Recomendaciones para Torreón (detalle en §7)", "h2")]
E += numbered([
    "Mantener la rutina de LEAVE + PARK en AUTO + PARK final en todos los partidos (y entender la falla de Q38).",
    "Sumar TIPS: la meta realista es +0.5 a +1 TIP por partido. Cada 0.5 TIP extra sube ~15 puntos porcentuales su probabilidad de top 4 [MODELO].",
    "Si el robot puede lanzar al HIVE en AUTO: intentar el TIP con la precarga, sin arriesgar el PARK.",
    "En la selección de alianzas, vender su fiabilidad a los capitanes que anotan TIPS pero fallan el LEAVE (en Torreón hay varios: §6).",
])
E += [PageBreak()]

# ── 1. how BIOBUZZ is won
E += [P("1. Cómo se gana BIOBUZZ (datos de todo el mundo)", "h1"), img(f"{S}/report/c1_tipdiff.png", 15.5),
      P("Qualys de todo el mundo del 15-nov al 1-dic. El TIP decide: quien voltea su HIVE una vez más que el rival gana casi siempre.", "small")]
E += bullets([
    "<b>Los TIPS son ~60 % de todos los puntos del juego</b> (20 cada uno, en AUTO o TELEOP). Además dan los RP de POLLINATOR (≥ 4 TIPS de la alianza = 1 RP; ≥ 7 = otro).",
    "<b>Cuando los TIPS empatan (22–30 % de los partidos), decide LEAVE + PARK</b>: el ganador tuvo más en ~2 de cada 3 casos.",
    "<b>SWARM (1 RP):</b> la alianza necesita ≥ 16 puntos de LEAVE (3 c/u) + PARK en AUTO (5 c/u) + PARK final (5 c/u). Cada robot puede aportar hasta 13.",
    "<b>FLOWERS y GARDEN casi no cuentan:</b> nadie usa las FLOWERS (&lt; 0.1 % de alianzas) y el GARDEN da ~1 punto por partido.",
    "<b>El nivel sube cada semana:</b> en el mundo, los TIPS por alianza pasaron de 1.4 a 2.4 en noviembre. Torreón será más fuerte que San Pedro.",
])
E += [PageBreak(), P("México contra el mundo (qualifiers del 23–29 nov)", "h2"), img(f"{S}/mxw/m1_rates.png", 16.5),
      table([["Qualys", "México (San Pedro + CDMX)", "Mundo (mismo fin de semana)"],
             ["Puntaje sin fouls · mediana / p90", f"{mx['Puntaje sin fouls · mediana']:.0f} / {mx['Puntaje sin fouls · p90']:.0f}", f"{w1['Puntaje sin fouls · mediana']:.0f} / {w1['Puntaje sin fouls · p90']:.0f}"],
             ["TIPS por alianza", f2(mx["TIPS por alianza"]), f2(w1["TIPS por alianza"])],
             ["Alianzas con TIP en AUTO", fp(mx["% con ≥ 1 TIP en AUTO"]), fp(w1["% con ≥ 1 TIP en AUTO"])],
             ["SWARM", fp(mx["% SWARM"]), fp(w1["% SWARM"])],
             ["Robots con LEAVE / PARK AUTO / PARK final", f"{mx['% robots con LEAVE']:.0f} / {mx['% robots con PARK en AUTO']:.0f} / {mx['% robots con PARK final']:.0f} %", f"{w1['% robots con LEAVE']:.0f} / {w1['% robots con PARK en AUTO']:.0f} / {w1['% robots con PARK final']:.0f} %"],
             ["Fouls mayores por alianza", f2(mx["Fouls mayores por alianza"]), f2(w1["Fouls mayores por alianza"])]], [7.2, 5, 5]),
      P("En México los TIPS van ~2 semanas atrás del mundo y el LEAVE/SWARM está por debajo de cualquier semana del mundo. <b>Por eso en México la fiabilidad de LEAVE + PARK vale más que en ningún otro lado</b>, y ahí 37413 ya es el mejor.", "small"),
      PageBreak()]

# ── 3. San Pedro
E += [P("2. 37413 en San Pedro (MXMOQ)", "h1"),
      kpis([("10.º / 30", "lugar final"), ("2.33", "RS<br/>(4.º lugar: 3.33)"), ("3-3", "récord"), (f"{me['np']:.1f}", "npOPR<br/>(14.º del evento)"), ("5 / 6", "SWARM")]),
      Spacer(1, 8), img(f"{D}/t1_matches.png", 16),
      table([["Q", "Res", "Puntos", "Aliado", "Rivales", "TIPS a+t / rival", "L", "PA", "PE", "L+P", "SW", "RP", "Fouls alianza"]] +
            [[f"Q{r['m']}", r["res"], f"{r['np']}–{r['onp']}", str(r["partner"]), r["opp"], f"{r['tips']} / {r['otips']}", mk(r["L"]), mk(r["PA"]), mk(r["PE"]), str(r["lp"]), mk(r["sw"]), str(r["rp"]), r["fouls"]] for r in rows_m],
            [1.1, 0.9, 1.5, 1.3, 2.6, 2.3, 0.8, 0.8, 0.8, 1.0, 0.9, 0.8, 2.4], hl=(5,)),
      P("[DATO] L / PA / PE = LEAVE / PARK en AUTO / PARK final de SU robot, exactos (la API los registra por estación). Puntos = sin fouls, alianza contra rival. TIPS a+t = en AUTO + en TELEOP. L+P = puntos de LEAVE + PARK de toda la alianza (SWARM pide ≥ 16). SW = SWARM.", "small"),
      P("Lectura partido por partido", "h2")]
E += bullets([
    "<b>Q5, Q9:</b> aliados fuertes (17614 y 27788) y victorias claras; su robot puso los 13 puntos de LEAVE + PARK y el SWARM salió aunque los aliados no hicieron LEAVE.",
    "<b>Q20:</b> derrota 41–58; el rival hizo 2 TIPS contra 1. SWARM gracias a sus 13 puntos (el aliado solo aportó PARK final).",
    "<b>Q24:</b> la mejor victoria: 55–42 en juego contra 37080 (5.º del evento). Alianza perfecta en LEAVE + PARK (26 puntos) y 8 puntos en la CELL.",
    "<b>Q38:</b> el único partido sin LEAVE ni PARK en AUTO. Perdieron 30–36. <b>Con los 8 puntos de su AUTO habitual ganaban 38–36 y sacaban SWARM</b> (+4 RP).",
    "<b>Q43:</b> contra 21802, el mejor robot de México (top 3 % mundial). Derrota esperada; aun así salvaron el SWARM.",
    "<b>TIPS:</b> su alianza hizo 0–3 TIPS por partido, todos en TELEOP. Ningún TIP en AUTO.",
])
E += [PageBreak()]

# ── 4. robot vs references
E += [P("3. Su robot contra los referentes", "h1"), img(f"{D}/t2_bench.png", 17), img(f"{D}/t3_rel.png", 15.5),
      table([["Métrica (por robot)", "37413", f"Lugar en México (de {t['nMX']})", "Top % mundial", "Mediana México", "Top 10 México", "Top 4 México", "Mundo top 25 %"]] +
            [[n, v(me[k]), f"{R[k]}.º", (f"top {WT[k]:.0f} %" if k in WT else "—"), v(B['México · mediana'][k]), v(B['México · top 10'][k]), v(B['México · top 4'][k]), v(B['Mundo · top 25 %'][k])]
             for n, k, v in (("npOPR (puntos por partido)", "np", f1), ("TIPS por partido", "tips", f2), ("TIPS en AUTO por partido", "atips", f2), ("Puntos de AUTO", "auto", f1),
                             ("Puntos de LEAVE + PARK", "lpPts", f1), ("% LEAVE", "leave", lambda x: fp(100 * x)), ("% PARK en AUTO", "parkA", lambda x: fp(100 * x)),
                             ("% PARK final", "parkE", lambda x: fp(100 * x)), ("% los 3 en el mismo partido", "full13", lambda x: fp(100 * x)))],
            [4.2, 1.4, 2.4, 1.9, 1.8, 1.8, 1.8, 1.9], hl=(5, 9)),
      P("npOPR, TIPS y AUTO se estiman por mínimos cuadrados con todas las alianzas del robot (error típico ±6–8 puntos con 6 partidos). LEAVE y PARK son exactos. "
        "\"Top % mundial\" = contra los robots de qualifiers del mundo desde el 15-nov. TIPS en AUTO ≈ 0 (−0.09) significa que su robot no aportó TIPS en AUTO.", "small"),
      PageBreak()]

# ── 5. schedule
sm = sos["summary"]
E += [P("4. ¿Les ayudó el calendario?", "h1"),
      P("Con solo 6 qualys, con quién y contra quién te toca pesa mucho. Para cada partido calculamos la fuerza de aliados y rivales <b>sin contar ese partido</b> y, con eso, "
        "la probabilidad de ganar y los RP esperados (victoria + SWARM según la fiabilidad real de cada robot + POLLINATOR)."),
      table([["Partido", "Aliado (npOPR)", "Rivales (npOPR)", "Su robot", "P(ganar) esperada", "Resultado", "RP esperados", "RP reales"]] +
            [[f"Q{x['m']}", f"{x['partner']} ({x['NPp']:.0f})", f"{x['opp'][0]} ({x['NPo'][0]:.0f}) + {x['opp'][1]} ({x['NPo'][1]:.0f})", f"{x['NPme']:.0f}", fp(100 * x["pw"]), x["res"], f2(x["erp"]), str(x["rp"])] for x in sos["matches"]],
            [1.5, 2.6, 4.1, 1.5, 2.1, 1.6, 1.9, 1.9]),
      Spacer(1, 6),
      table([["", "37413"], ["RS real", f2(sm["actualRS"])], ["RS esperado con su robot y su calendario", f2(sm["expRS"])],
             ["RS de un robot promedio del evento con su calendario", f"{sm['avgInSched']:.2f} (calendario n.º {sm['schedEaseRank']} de 30 en facilidad)"],
             ["Aliado promedio (npOPR) / rivales (suma)", f"{sm['partnerNp']:.1f} / {sm['oppNp']:.1f}  (promedio del evento: 29 / 59)"],
             ["Lugar con calendario neutral (rivales y aliados al azar)", f"~{sm['neutralRank']}.º"]], [9.2, 8]),
      Spacer(1, 6)]
E += bullets([
    f"<b>Su calendario fue algo más difícil que el promedio</b> (n.º {sm['schedEaseRank']} de 30): rivales fuertes (suma promedio {sm['oppNp']:.0f}) y aliados débiles después de los dos primeros partidos.",
    "<b>Los dos primeros partidos sí ayudaron:</b> aliados de los más fuertes del evento (17614 y 27788) y 8 RP.",
    f"<b>Q24 fue el gran partido:</b> el modelo les daba {100*sos['matches'][3]['pw']:.0f} % de ganar contra 37080 + 38927 y ganaron 55–42 en juego, con 4 RP.",
    f"<b>En total sacaron {sm['actualRS'] - sm['expRS']:+.2f} de RS sobre lo esperado</b> (≈ +1.5 RP en 6 partidos). Su 10.º lugar es muy cercano a lo que su robot y su calendario predecían; no fue suerte.",
])
E += [PageBreak()]

# ── 6. Torreón
tor = t["torreon"]
note = {12887: "3.º robot de San Pedro (TIPS 1.8); PARK AUTO 100 %, LEAVE 67 %", 17614: "2.º lugar en San Pedro; TIPS 1.5 pero LEAVE 17 %",
        15909: "LEAVE 17 %, PARK final 50 %", 15516: "Fue su aliado en Q24", 17755: "Mejor historial del roster: scoutear primero", TEAM: "Ustedes"}
E += [P("5. Torreón (MXCOQ, 11–12 dic)", "h1"),
      P(f"<b>{len(tor)} equipos inscritos</b> al 1-dic (registro cerrado; puede haber bajas). Solo 5 jugaron ya esta temporada (todos en San Pedro). Para el resto, la fuerza se estima con su historial de las últimas 3 temporadas "
        f"(r ≈ 0.5 con el resultado real en los qualifiers mexicanos); a los equipos sin historial se les asigna el promedio de los novatos mexicanos (~20)."),
      img(f"{D}/t4_torreon.png", 16.5),
      table([["Equipo", "Nombre", "2026", "npOPR", "TIPS", "LEAVE", "PARK auto", "PARK final", "Comentario"]] +
            [[str(x["team"]), x["name"][:24], x["src"] if x["src"] in ("MXMOQ", "MXTLQ") else ("novato" if x["src"] == "novato" else "—"),
              f"{x['np']:.0f}" + ("" if x["lp"] else "*"), f"{x['tips']:.1f}" + ("" if x["lp"] else "*"),
              *( [fp(100 * x["lp"][0]), fp(100 * x["lp"][1]), fp(100 * x["lp"][2])] if x["lp"] else ["—", "—", "—"]), note.get(x["team"], "")] for x in tor],
            [1.4, 3.2, 1.3, 1.3, 1.0, 1.2, 1.2, 1.2, 5.4], hl=tuple(i + 1 for i, x in enumerate(tor) if x["team"] == TEAM)),
      P("* = estimado por historial. Ordenados por npOPR estimado. Con datos de un solo evento, cada npOPR tiene ±6–8 puntos de error.", "small"),
      CondPageBreak(9 * cm), P("Simulación de las qualys [MODELO]", "h2"),
      P("6,000 eventos simulados con calendario aleatorio de 6 qualys. TIPS por alianza ~ Poisson(suma de TIPS de sus robots); LEAVE/PARK de cada robot con su tasa real (o la de un robot mexicano al azar si no ha jugado); "
        "fouls según la distribución de México; desempate por promedio de puntos."),
      img(f"{D}/t5_sim.png", 16.5),
      table([["Escenario de 37413", "Lugar mediano", "P(1.º)", "P(top 4)", "P(top 8)", "RS esperado", "SWARM propio"]] +
            [[kk, str(v["p50"]), fp(v["top1"]), f"<b>{v['top4']:.0f} %</b>", fp(v["top8"]), f2(v["rs"]), fp(v["swarm"])] for kk, v in sim.items()],
            [6.4, 1.9, 1.4, 1.6, 1.6, 2.0, 2.3]),
      P("A = su robot tal como en San Pedro. B = LEAVE + PARK en todos los partidos. C y D = B con 0.5 o 1 TIP más por partido (≈ +10 o +20 puntos de npOPR).", "small"),
      callout("<b>Lectura:</b> su fiabilidad ya les da un piso alto (SWARM en ~8 de cada 10 partidos). Lo que mueve la aguja en Torreón son los TIPS: cada medio TIP extra por partido "
              "vale ~15 puntos porcentuales de probabilidad de quedar entre los 4 primeros."),
      PageBreak()]

# ── 7. recommendations
E += [P("6. Selección de alianzas en Torreón", "h1")]
E += bullets([
    "<b>Su argumento de venta:</b> \"aportamos 13 puntos de LEAVE + PARK casi siempre\". En playoffs ya no hay SWARM, pero esos 13 puntos deciden los partidos empatados en TIPS, y en México el robot típico aporta ~7.",
    "<b>Capitanes que más los necesitan:</b> los que anotan TIPS pero fallan el LEAVE. En Torreón: <b>17614 Devolt Kova</b> (1.5 TIPS, LEAVE 17 %) y 15909 Devolt Deimos (LEAVE 17 %). "
    "<b>12887 Devolt Phobos</b> es el robot más fuerte conocido (1.8 TIPS) y el mejor aliado posible si ustedes son capitanes.",
    "<b>A scoutear desde la práctica:</b> 17755 CERBOTICS BLUE (mejor historial del roster), 15600 CERBOTICS RED (host), 16818 Hype-Birds y 25951 Desert Eagles. Son estimaciones por historial: pueden estar muy arriba o muy abajo.",
    "<b>Si ustedes eligen:</b> primero TIPS (incluido TIP en AUTO), después LEAVE + PARK exactos. La app PRIDE muestra el LEAVE/PARK exacto de cada robot partido por partido.",
])
E += [P("7. Recomendaciones para los próximos días", "h1")]
E += numbered([
    "<b>Proteger lo que ya funciona.</b> LEAVE + PARK en AUTO + PARK final en todos los partidos. Revisar qué falló en Q38 (¿no arrancó el AUTO?, ¿choque?, ¿desconexión?) y hacer un checklist previo al partido "
    "(programa correcto, batería, cables, posición inicial).",
    "<b>Medir y subir los TIPS en TELEOP.</b> Hoy su alianza promedia ~1.3 TIPS por partido con ustedes. Practicar ciclos completos (recoger → lanzar a la CELL de arriba de su HIVE) y medir con cronómetro: "
    "piezas por minuto y aciertos. La meta es +0.5 a +1 TIP por partido del robot.",
    "<b>TIP en AUTO (si el robot puede lanzar).</b> Observado en partidos de esta temporada: el primer TIP en AUTO suele salir con las 3 NECTAR que ya están en la CELL de arriba más las 4 POLLEN de la precarga de un solo robot. "
    "Lanzar la precarga a la CELL y <b>después</b> estacionarse. Nunca sacrificar el PARK en qualys: vale la mitad del SWARM.",
    "<b>No invertir en FLOWERS ni en GARDEN.</b> Nadie las usa en México ni en el mundo; el GARDEN da ~1 punto.",
    "<b>Cuidar los fouls:</b> un foul mayor regala 20 puntos (un TIP). Repasar con el drive team las reglas de contacto y de máximo 4 piezas por robot.",
    "<b>En el evento:</b> antes de cada qualy, confirmar con el aliado quién hace LEAVE y PARK; en México la mitad de los robots falla el LEAVE.",
])
E += [Spacer(1, 6), img(f"{D}/t6_pswarm.png", 14.5),
      P("Probabilidad de SWARM según los puntos de LEAVE + PARK de su robot, con un aliado tomado de los robots reales de San Pedro y CDMX [DATO]. Ustedes ya están en la barra de la derecha.", "small"),
      PageBreak(), P("8. Metodología y glosario", "h1")]
E += bullets([
    "<b>Datos:</b> API oficial de FIRST (matches, scores, rankings), descargados el 1-dic-2026. El ranking de San Pedro reconstruido con estos datos coincide con el oficial en los 30 lugares.",
    "<b>npOPR / TIPS (OPR):</b> mínimos cuadrados con regularización hacia el robot promedio (λ = 1). Estima cuánto aporta cada robot a su alianza; con 6 partidos tiene ±6–8 puntos de error.",
    "<b>LEAVE / PARK por robot:</b> exactos (campos autoRobotNLeave, autoRobotNPark, teleopRobotNPark de la API).",
    "<b>Calendario (§4):</b> fuerza de cada robot calculada sin el partido evaluado (leave-one-out); P(ganar) con un modelo normal ajustado a San Pedro (σ = 18 puntos).",
    "<b>Torreón (§5):</b> equipos sin datos 2026 estimados con su historial (tabla de puntos de partida de PRIDE), calibrada con los qualifiers de México. Las probabilidades sirven para comparar escenarios, no como pronóstico exacto.",
    "<b>Fouls:</b> la API los registra por alianza, no por robot.",
])
E += [Spacer(1, 8),
      table([["Término", "Significado"],
             ["TIP", "Voltear el HIVE de tu alianza: 20 puntos (en AUTO o TELEOP). Cuenta para POLLINATOR y es el 3.er desempate del ranking."],
             ["SWARM RP", "1 RP si la alianza suma ≥ 16 puntos de LEAVE (3) + PARK en AUTO (5) + PARK final (5)."],
             ["POLLINATOR 1 / 2", "1 RP cada uno con ≥ 4 / ≥ 7 TIPS de la alianza en el partido."],
             ["RS", "Ranking Score: promedio de RP por partido (victoria 3, empate 1, más los RP de bono)."],
             ["npOPR", "Puntos por partido que aporta un robot, sin contar fouls."],
             ["L / PA / PE", "LEAVE / PARK en AUTO / PARK al final del partido."]], [3.2, 14]),
      Spacer(1, 10),
      P("Hecho con PRIDE (FTC 30311 Iron Lion). Si les sirve, la app muestra estas mismas estadísticas en vivo durante el evento. ¡Mucho éxito en Torreón!", "small")]
doc.build(E); print("ok", OUTPDF)
