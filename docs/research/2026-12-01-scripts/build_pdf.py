"""Master strategy report (PDF) for 30311 → MXGUQ. venv python, args: scratchpad dir, output pdf."""
import json, os, sys
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle, Image, PageBreak,
                                KeepTogether, NextPageTemplate, CondPageBreak)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

S, OUTPDF = sys.argv[1], sys.argv[2]
R = os.path.join(S, "report")
su = json.load(open(f"{S}/season-update.json")); an = json.load(open(f"{R}/analysis.json")); mx = json.load(open(f"{S}/mx-export.json"))
logs_path = f"{S}/logs.json"; logs = json.load(open(logs_path)) if os.path.exists(logs_path) else None

F = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", F + "DejaVuSans.ttf")); pdfmetrics.registerFont(TTFont("DVB", F + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DVI", F + "DejaVuSans-Oblique.ttf")); pdfmetrics.registerFont(TTFont("DVC", F + "DejaVuSansCondensed.ttf"))
pdfmetrics.registerFont(TTFont("DVCB", F + "DejaVuSansCondensed-Bold.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVB")

GOLD = colors.HexColor("#B8860B"); GOLD_L = colors.HexColor("#F6EEDB"); INK = colors.HexColor("#1f1f1f"); MUTED = colors.HexColor("#6b6b6b")
LINE = colors.HexColor("#d9d9d9"); ROWALT = colors.HexColor("#f7f7f7"); RED = colors.HexColor("#b83232"); GREEN = colors.HexColor("#2f7a3b")

st = {
    "title": ParagraphStyle("title", fontName="DVB", fontSize=24, leading=29, textColor=INK, spaceAfter=6),
    "subtitle": ParagraphStyle("subtitle", fontName="DV", fontSize=12, leading=16, textColor=MUTED),
    "h1": ParagraphStyle("h1", fontName="DVB", fontSize=15, leading=19, textColor=INK, spaceBefore=4, spaceAfter=8),
    "h2": ParagraphStyle("h2", fontName="DVB", fontSize=11.5, leading=15, textColor=GOLD, spaceBefore=10, spaceAfter=4),
    "body": ParagraphStyle("body", fontName="DV", fontSize=9.3, leading=13.2, textColor=INK, spaceAfter=5),
    "bullet": ParagraphStyle("bullet", fontName="DV", fontSize=9.3, leading=13.2, textColor=INK, leftIndent=12, bulletIndent=2, spaceAfter=3),
    "small": ParagraphStyle("small", fontName="DV", fontSize=7.8, leading=10.5, textColor=MUTED, spaceAfter=4),
    "cell": ParagraphStyle("cell", fontName="DVC", fontSize=7.8, leading=9.6, textColor=INK),
    "cellb": ParagraphStyle("cellb", fontName="DVCB", fontSize=7.8, leading=9.6, textColor=INK),
    "callout": ParagraphStyle("callout", fontName="DV", fontSize=9.5, leading=13.5, textColor=INK),
    "kpi": ParagraphStyle("kpi", fontName="DVB", fontSize=17, leading=20, textColor=INK, alignment=TA_CENTER),
    "kpil": ParagraphStyle("kpil", fontName="DV", fontSize=7.5, leading=9.5, textColor=MUTED, alignment=TA_CENTER),
}
P = lambda t, s="body": Paragraph(t, st[s])
def bullets(items): return [Paragraph(t, st["bullet"], bulletText="•") for t in items]
def numbered(items): return [Paragraph(t, st["bullet"], bulletText=f"{i}.") for i, t in enumerate(items, 1)]
def img(name, w=17.2):
    from reportlab.lib.utils import ImageReader
    iw, ih = ImageReader(f"{R}/{name}").getSize(); return Image(f"{R}/{name}", width=w * cm, height=w * cm * ih / iw)
def table(rows, widths, header=True, hl_rows=(), align_right_from=None, font_size=None):
    data = [[c if not isinstance(c, str) else Paragraph(c, st["cellb" if (header and i == 0) else "cell"]) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=[w * cm for w in widths], repeatRows=1 if header else 0)
    sty = [("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
           ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE)]
    if header: sty += [("BACKGROUND", (0, 0), (-1, 0), GOLD_L), ("LINEBELOW", (0, 0), (-1, 0), 0.8, GOLD)]
    for i in range(1 if header else 0, len(rows)):
        if i in hl_rows: sty.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#FFF4D6")))
    t.setStyle(TableStyle(sty)); return t
def callout(html, color=GOLD, bg=GOLD_L):
    t = Table([[Paragraph(html, st["callout"])]], colWidths=[17.2 * cm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("LINEBEFORE", (0, 0), (0, -1), 3, color), ("LEFTPADDING", (0, 0), (-1, -1), 10),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return t
def kpis(items):
    cells = [[Paragraph(v, st["kpi"]) for v, _ in items], [Paragraph(l, st["kpil"]) for _, l in items]]
    t = Table(cells, colWidths=[17.2 / len(items) * cm] * len(items))
    t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.5, LINE), ("INNERGRID", (0, 0), (-1, -1), 0, colors.white), ("LINEAFTER", (0, 0), (-2, -1), 0.5, LINE),
                           ("TOPPADDING", (0, 0), (-1, 0), 8), ("BOTTOMPADDING", (0, 1), (-1, 1), 8)]))
    return t
def foul_txt(f):
    mi, ma = [int(x) for x in f.replace("M", "").split("m/")]
    parts = ([f"{mi} menor" + ("es" if mi > 1 else "")] if mi else []) + ([f"{ma} mayor" + ("es" if ma > 1 else "")] if ma else [])
    return " + ".join(parts) or "—"
def pc(x): return f"{x:.0f} %"

# ── page furniture
def on_page(c, doc):
    c.saveState(); c.setFont("DV", 7.5); c.setFillColor(MUTED)
    c.drawString(2.2 * cm, 1.3 * cm, "30311 Iron Lion · Documento maestro BIOBUZZ rumbo a Guadalajara · 1-dic-2026")
    c.drawRightString(letter[0] - 2.2 * cm, 1.3 * cm, f"{doc.page}")
    c.setStrokeColor(GOLD); c.setLineWidth(1.2); c.line(2.2 * cm, letter[1] - 1.5 * cm, letter[0] - 2.2 * cm, letter[1] - 1.5 * cm); c.restoreState()
def on_cover(c, doc):
    c.saveState(); c.setFillColor(GOLD); c.rect(0, letter[1] - 0.9 * cm, letter[0], 0.9 * cm, stroke=0, fill=1); c.restoreState()
doc = BaseDocTemplate(OUTPDF, pagesize=letter, leftMargin=2.2 * cm, rightMargin=2.2 * cm, topMargin=2.1 * cm, bottomMargin=2 * cm,
                      title="BIOBUZZ · Documento maestro 30311 rumbo a Guadalajara", author="FTC-Stats / PRIDE", subject="Análisis de datos y estrategia")
fr = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
doc.addPageTemplates([PageTemplate("cover", [fr], onPage=on_cover), PageTemplate("body", [fr], onPage=on_page)])

m1, m2, ww = su["mexico"]["MXMOQ"], su["mexico"]["MXTLQ"], su["sameWeekWorld"]
sim = an["sim"]; scen = list(sim.items()); ps = an["pswarm"]; td = an["tipDiff"]
us = su["us"]; usE = us["teamEv"][0]
E = []

# ════ Cover
E += [Spacer(1, 3.2 * cm), P("BIOBUZZ 2026-27", "subtitle"), Spacer(1, 4),
      P("Documento maestro de estrategia y mejoras del robot", "title"),
      P("FTC 30311 Iron Lion · de MXMOQ (27–28 nov) a Guadalajara MXGUQ (11–12 dic)", "subtitle"), Spacer(1, 1.2 * cm),
      kpis([("13/30", "lugar en MXMOQ<br/>(RS 2.00, 3-3)"), ("8.º", "fuerza real del robot<br/>en MXMOQ (npOPR)"), ("3 de 6", "partidos sin LEAVE<br/>(2 SWARM perdidos)"),
            (f"{sim[scen[0][0]]['top4']:.0f}→{sim[scen[3][0]]['top4']:.0f} %", "P(top 4 en MXGUQ)<br/>hoy → con las mejoras")]),
      Spacer(1, 1.2 * cm),
      P("<b>Para qué sirve.</b> Es la base con la que trabajaremos las mejoras del robot en los 8 días antes de Guadalajara (2 al 9 de diciembre). "
        "Reúne lo que dicen los datos oficiales de toda la temporada, de los dos primeros eventos de México y de nuestros 6 partidos de MXMOQ, y lo traduce en metas medibles."),
      P("<b>Fuentes.</b> API oficial de FIRST (FTC Events v2.0: <i>matches, scores, rankings, alliances, awards</i>), descargada el 1-dic-2026: 416 eventos, 8,543 qualys y 635 playoffs. "
        "Roster de Guadalajara: registro de FIRST México (ma-assist.com), 23 de 24 lugares ocupados. Historial de equipos: tabla de puntos de partida de PRIDE (decisión #117). "
        + ("Logs del robot: sesión Biobuzz (MacBook Air)." if logs else "Logs del robot: solicitados a la sesión Biobuzz (MacBook Air); ver §4.")),
      P("<b>Cómo leer las etiquetas.</b> [DATO] sale directo de la API. [INFERENCIA] es una interpretación que hay que confirmar. [MODELO] es una simulación con supuestos explícitos (§8).", "small"),
      Spacer(1, 0.4 * cm),
      P("Validación: el ranking de MXMOQ que reconstruye el análisis coincide lugar por lugar con el oficial (30 de 30).", "small"),
      NextPageTemplate("body"), PageBreak()]

# ════ 0. Executive summary
E += [P("Resumen ejecutivo", "h1"),
      callout("<b>En una frase:</b> nuestro robot tuvo fuerza de top 8 en MXMOQ y terminó 13.º por <b>un park pegado a la pared (LEAVE perdido), reinicios del TeleOp y fouls</b>, no por falta de puntos. "
              "Arreglar eso es barato y, en la simulación de Guadalajara, lleva la probabilidad de quedar entre los 4 primeros de "
              f"<b>{sim[scen[0][0]]['top4']:.0f} %</b> a <b>{sim[scen[1][0]]['top4']:.0f} %</b>. Llegar a ~2 TIPS por partido la sube a <b>{sim[scen[3][0]]['top4']:.0f} %</b>."),
      Spacer(1, 8), P("Hallazgos", "h2")]
E += numbered([
    "<b>El TIP decide el partido.</b> Con un TIP más que el rival se gana el "
    f"{td['1'][0]:.0f} % de las veces; con dos, el {td['2'][0]:.0f} % [DATO, {sum(v[1] for v in td.values()):,} alianzas-partido desde el 15-nov]. Los TIPS ya son 60 % de todos los puntos del juego.",
    f"<b>El nivel mundial subió rápido.</b> En dos semanas los TIPS por alianza pasaron de 1.4 a 2.3, y el TIP en autónomo de 27 % a 44 % de las alianzas. Las FLOWERS siguen sin usarse (&lt; 0.1 %).",
    f"<b>En México el LEAVE es el hueco de todos.</b> Solo {m1['leave']:.0f} % (MXMOQ) y {m2['leave']:.0f} % (MXTLQ) de los robots hacen LEAVE, contra {ww['leave']:.0f} % en el mundo. "
    f"Por eso el SWARM sale en ~40 % de los partidos, contra {ww['swarm']:.0f} %. Un SWARM confiable es una ventaja de ranking enorme en México.",
    "<b>Perdimos el LEAVE por estacionarnos pegados a la pared.</b> El robot sí se despega al inicio, pero el objetivo del park (x = 9.8 in) lo deja tocando la pared oeste. "
    "El LEAVE se evalúa al final del AUTO, así que <b>en los 3 partidos en que el park se completó, FIRST marcó LEAVE = no</b> [DATO + logs, §4]. "
    "En Q33 y Q39 eso dejó a la alianza en 15 puntos de LEAVE + PARK, a uno del SWARM: 2 RP perdidos.",
    "<b>El TeleOp se reinició en 3 de 6 partidos</b> (Q25, Q33, Q39; en Q39, ~61 s sin programa). Sin reinicios, el robot sacó 18–19 piezas por partido; con reinicios, 8–11. "
    "En Q33 el chasis no se movió en el último tramo y se perdió el PARK final. La causa no se sabe: falta el log del Control Hub.",
    "<b>Los fouls de nuestras alianzas costaron un partido.</b> En nuestros 6 partidos, nuestra alianza cometió 3 mayores y 2 menores (70 puntos regalados; el promedio de una alianza mexicana en 6 partidos es ~26). La API registra los fouls por alianza, no por robot: hay que ver en video si fueron nuestros o del aliado. "
    "El mayor de Q39 convirtió un 49–42 a favor en un 49–62 en contra.",
    f"<b>Sin esos errores habríamos quedado 8.º</b> (RS 2.83). El 8.º de MXMOQ terminó siendo capitán de la alianza 6.",
    f"<b>Guadalajara es más débil que MXMOQ.</b> Con los datos de hoy somos uno de los 3 mejores robots inscritos. Los rivales más fuertes son 16255 Minerva Warriors (estimado por historial) y 37669 Novotronics (4.º en MXMOQ).",
])
E += [P("Prioridades para los 8 días (detalle en §7)", "h2")]
E += [table([["#", "Mejora", "Meta medible antes del 9-dic", "Valor estimado"],
              ["1", "<b>Park sin tocar la pared</b>: objetivo a x ≈ 14 in (dentro de la LOADING ZONE de 11 in) y park completo a los ≤ 25 s", "LEAVE + PARK en auto en 20/20 corridas; verificar a ojo que no toca la pared", f"+0.3 RP por partido; P(SWARM) {ps['8']:.0f} % → {ps['13']:.0f} %"],
              ["2", "<b>Eliminar los reinicios del TeleOp</b> (bajar robotControllerLog.txt del Control Hub y encontrar la causa)", "0 reinicios en ≥ 8 partidos simulados completos", "Q39: ~61 s perdidos; de 8–11 a 18 piezas"],
              ["3", "Cero fouls mayores", "0 mayores en los partidos simulados; repaso de reglas con el drive team", "Q39: un partido ganado"],
              ["4", "Visión del HIVE confiable o apagada: celda correcta en azul (42-45), sin falsos TIP", "Tags detectados en ≥ 90 % de las filas; 0 falsos TIP", "Evita repetir Q15"],
              ["5", "Más TIPS en teleop: medir puntería y acortar ciclos (hoy ~15 s por ráfaga)", "≥ 2 TIPS por partido del robot solo", f"top 4: {sim[scen[1][0]]['top4']:.0f} % → {sim[scen[3][0]]['top4']:.0f} % [MODELO]"]],
             [0.6, 6.2, 5.6, 4.8])]
E += [PageBreak()]

# ════ 1. How BIOBUZZ is won
comp = su["composition"]["sinceNov15"]; tgt = su["robotTargets"]; t4 = su["top4"]["sinceNov15"]; dr = su["drivers"]
E += [P("1. Cómo se gana BIOBUZZ hoy (datos mundiales)", "h1"),
      P(f"Base: qualys jugadas del 15-nov al 1-dic ({su['volume']['events']} eventos en la temporada). Son los mismos datos que muestra ftc-events.firstinspires.org en el detalle de cada partido."),
      img("c1_tipdiff.png", 15.5),
      P("Los partidos con el mismo número de TIPS (27 %) los decide LEAVE + PARK: el ganador tuvo más en el "
        f"{dr['tieWinnerMoreLeavePark']:.0f} % de los casos, con un margen medio de {dr['tieMeanLeaveParkMargin']:.1f} puntos. "
        "Después del TIP, lo que más pesa es la fiabilidad básica.", "small"),
      P("De dónde salen los puntos", "h2"),
      table([["Componente", "Puntos por alianza", "% del total"]] + [[k, f"{v['pts']:.1f}", f"{v['pct']:.1f} %"] for k, v in sorted(comp.items(), key=lambda kv: -kv[1]["pts"])],
            [7, 4, 4]),
      Spacer(1, 6),
      P("Reglas que confirman los datos", "h2")]
E += bullets([
    f"<b>TIP en autónomo:</b> lo logra el {dr['autoTip']['rate']:.0f} % de las alianzas. Con él se gana el {dr['autoTip']['winWith']:.0f} % (sin él, el {dr['autoTip']['winWithout']:.0f} %) "
    f"y se hace POLLINATOR 1 el {dr['autoTip']['p1With']:.0f} % de las veces (sin él, el {dr['autoTip']['p1Without']:.1f} %). Dos TIPS en autónomo, solo el {dr['autoTip']['twoAutoTips']:.1f} %.",
    f"<b>SWARM (≥ 16 puntos de LEAVE + PARK de la alianza):</b> cuando se pierde, en el {dr['swarmFailNoLeave']:.0f} % de los casos faltó el LEAVE de algún robot "
    f"y en el {dr['swarmFailNoEndPark']:.0f} %, algún PARK final. Se llega por varias combinaciones: cada robot aporta LEAVE 3 + PARK en auto 5 + PARK final 5 = hasta 13.",
    f"<b>FLOWERS:</b> se usaron en menos del 0.1 % de las alianzas, ni siquiera en playoffs. Cuando se usan dan ~{dr['flower']['ptsWhenUsed']:.0f} puntos, menos que un TIP. Se siguen ignorando.",
    f"<b>Fouls:</b> en el mundo deciden el {dr['foulsDecide']:.1f} % de los partidos, con {dr['majorPerAl']:.2f} mayores por alianza-partido. En México, el doble (§2).",
    f"<b>RP medio por alianza-partido:</b> {su['rpMean']['recent']:.2f} = {su['rpMean']['win']:.2f} por victorias + {su['rpMean']['swarm']:.2f} por SWARM + {su['rpMean']['poll']:.2f} por POLLINATOR. El POLLINATOR ya pesa más del doble que el 14-nov.",
])
E += [CondPageBreak(9 * cm), P("Tendencia de la temporada", "h2"), img("c2_trend.png", 16.5),
      P("S11 = semana del 23 al 29 de nov. Parte del salto de S11 es composición: por Thanksgiving hubo más qualifiers y menos league meets, y los qualifiers juegan más fuerte. "
        "Aun así, la tendencia sostenida es de +3 a +5 puntos de mediana por semana: <b>el Guadalajara del 11-dic será más fuerte que MXMOQ, aunque con equipos distintos</b>.", "small"),
      P("Metas por robot (percentiles mundiales)", "h2"),
      P(f"npOPR = puntos por partido que aporta el robot, sin fouls (mínimos cuadrados sobre las qualys de su último evento). Base: {su['robotReliability']['robots']:,} robots con ≥ 5 qualys."),
      table([["Percentil mundial", "npOPR mínimo", "TIPS que aporta", "LEAVE", "PARK final"]] +
            [[f"top {int(t['top']*100)} %" if t['top'] < .5 else "mediana", f"≥ {t['npOpr']:.0f}", f"~{t['tipsOpr']:.1f}", pc(t['leave']), pc(t['parkE'])] for t in tgt] +
            [["<b>30311 en MXMOQ</b>", f"<b>{usE['npOpr']:.1f}</b> (top {usE['worldTopPct']:.0f} %)", f"<b>{usE['tipsOpr']:.1f}</b>", f"<b>{usE['leave']*100:.0f} %</b>", f"<b>{usE['parkE']*100:.0f} %</b>"]],
            [4, 3.6, 3.2, 3, 3.4], hl_rows=(6,)),
      Spacer(1, 4),
      P(f"<b>Corte para top 4 en un qualifier</b> ({t4['events']} qualifiers desde el 15-nov, mediana de {t4['teamsMedian']} equipos): RS del 4.º lugar {t4['rs4']:.2f} "
        f"(rango p10–p90: {t4['rs4lo']:.2f}–{t4['rs4hi']:.2f}); RS del 8.º {t4['rs8']:.2f}. Las alianzas de los top 4 promedian {t4['top4Tips']:.1f} TIPS y {t4['top4Np']} puntos por partido; el promedio del evento es {t4['eventNp']}."),
      PageBreak()]

# ════ 2. Mexico
E += [P("2. México: los primeros dos qualifiers (27–28 nov)", "h1"), img("c3_mx_world.png", 16.5),
      table([["Qualys", "MXMOQ (San Pedro)", "MXTLQ (CDMX)", "Mundo, mismo fin de semana"],
             ["Partidos", str(int(m1['n'])), str(int(m2['n'])), f"{int(ww['n'])} ({ww['events']} qualifiers)"],
             ["Puntaje p50 / p90", f"{m1['np50']} / {m1['np90']}", f"{m2['np50']} / {m2['np90']}", f"{ww['np50']} / {ww['np90']}"],
             ["TIPS por alianza", f"{m1['tips']:.2f}", f"{m2['tips']:.2f}", f"{ww['tips']:.2f}"],
             ["TIP en autónomo", pc(m1['autoTip']), pc(m2['autoTip']), pc(ww['autoTip'])],
             ["<b>LEAVE por robot</b>", f"<b>{m1['leave']:.0f} %</b>", f"<b>{m2['leave']:.0f} %</b>", pc(ww['leave'])],
             ["PARK final por robot", pc(m1['parkE']), pc(m2['parkE']), pc(ww['parkE'])],
             ["<b>SWARM</b>", f"<b>{m1['swarm']:.0f} %</b>", f"<b>{m2['swarm']:.0f} %</b>", pc(ww['swarm'])],
             ["POLLINATOR 1", pc(m1['p1']), pc(m2['p1']), pc(ww['p1'])],
             ["Fouls mayores por alianza-partido", f"{m1['majors']:.2f}", f"{m2['majors']:.2f}", f"{ww['majors']:.2f}"],
             ["RS del 4.º / 8.º lugar", "3.33 / 2.67", "3.00 / 2.33", f"{t4['rs4']:.2f} / {t4['rs8']:.2f}"]],
            [5.2, 3.8, 3.8, 4.4], hl_rows=(5, 7)),
      Spacer(1, 6), P("Lectura", "h2")]
E += bullets([
    "<b>El LEAVE es el punto débil de México.</b> La mitad de los robots no lo hace. Un equipo con LEAVE + PARK confiables le saca ~0.3 RP por partido a sus rivales de ranking sin anotar un TIP más.",
    "<b>MXMOQ fue más fuerte que MXTLQ</b> y que el promedio de cualquier qualifier mexicano esperable: 21802 (PrepaTec VOLTEC Nova) promedió 132 puntos y 5.2 TIPS, nivel top 1 % mundial. "
    "Ninguno de los 5 primeros de MXMOQ va a Guadalajara.",
    "<b>El historial predice bien en México:</b> la correlación entre el z de historial y el npOPR del evento fue r = 0.56 (MXMOQ) y 0.45 (MXTLQ). Lo usamos para estimar a los equipos de Guadalajara que no han jugado (§5).",
])
rb = {r["team"]: r for r in mx["robots"] if r["ev"] == "MXMOQ"}
rows = [["Lugar", "Equipo", "RS", "Prom. puntos", "npOPR", "TIPS (OPR)", "Auto (OPR)", "LEAVE", "PARK auto", "PARK final"]]
hl = []
for s in m1["standings"][:16]:
    r = rb[s["team"]]
    if s["team"] == 30311: hl.append(len(rows))
    rows.append([str(s["rank"]), str(s["team"]), f"{s['rs']:.2f}", f"{s['np']:.0f}", f"{r['npOpr']:.1f}", f"{r['tipsOpr']:.2f}", f"{r['autoOpr']:.1f}", pc(r['leave'] * 100), pc(r['parkA'] * 100), pc(r['parkE'] * 100)])
E += [CondPageBreak(10 * cm), P("MXMOQ: ranking final con la fuerza de cada robot (16 primeros)", "h2"),
      table(rows, [1.2, 1.6, 1.2, 1.9, 1.5, 1.8, 1.8, 1.9, 2.1, 2.2], hl_rows=hl),
      P("Prom. puntos = puntaje sin fouls de las alianzas del equipo (es lo que usa el desempate). npOPR, TIPS y Auto son lo que aporta el robot solo. LEAVE y PARK son exactos por robot.", "small"),
      P("<b>Ojo:</b> por npOPR éramos el <b>8.º robot</b> de MXMOQ (33.3; delante, 21802, 23619, 12887, 27788, 37669, 17614 y 31793). Terminamos 13.º en el ranking. "
        "17614 quedó 2.º con un robot parecido al nuestro (39.3) gracias a ganar sus 6 partidos: el calendario y la fiabilidad pesan mucho con solo 6 qualys."),
      P("Alianzas de playoffs: 1) 21802 + 23619 (campeones), 2) 17614 + 12887, 3) 37669 + 23481, 4) 37080 + 30813, 5) 27788 + 31928 (finalistas), 6) 28076 + 24831. "
        "Inspire: 21802; 2.º 30813 (va a Guadalajara). Think Award: <b>30311</b>.", "small"),
      PageBreak()]

# ════ 3. 30311 at MXMOQ
uq = us["quals"]
rows = [["Partido", "Res.", "Puntos sin fouls", "TIPS (auto+teleop) / rival", "LEAVE", "PARK auto", "PARK final", "L+P alianza", "SWARM", "RP", "Fouls de la alianza"]]
lp_al = {"Q6": 18, "Q15": 16, "Q20": 10, "Q25": 23, "Q33": 15, "Q39": 15}
mk = lambda b: "✓" if b else "<font color='#b83232'>✗</font>"
for q in uq:
    rows.append([q["m"], q["res"], f"{q['np']}–{q['onp']}", f"{q['tips']} / {q['oppTips']}", mk(q["leave"]), mk(q["parkA"]), mk(q["parkE"]), str(lp_al[q["m"]]),
                 mk(q["swarm"]), str(q["rp"]), foul_txt(q["fouls"])])
E += [P("3. 30311 en MXMOQ", "h1"),
      kpis([("13/30", "lugar final"), ("2.00", "RS (4.º: 3.33)"), ("3-3", "récord"), (f"{usE['npOpr']:.1f}", "npOPR (8.º del evento)"), ("Think", "premio")]),
      Spacer(1, 8), img("c7_us.png", 16),
      table(rows, [1.3, 0.9, 2, 2.6, 1.2, 1.4, 1.5, 1.6, 1.3, 0.8, 2.6]),
      P("[DATO] LEAVE, PARK en auto y PARK final son exactos por robot: el breakdown oficial los registra por estación (robot 1 o 2). "
        "L+P alianza = puntos de LEAVE + PARK de la alianza; el SWARM pide ≥ 16.", "small"),
      P("Qué pasó", "h2")]
E += numbered([
    "<b>Cuando el park se completó (Q20, Q33 y Q39), no hubo LEAVE.</b> Los logs (§4) muestran que el robot siempre se despegó al inicio, pero el objetivo del park (x = 9.8 in) "
    "lo deja tocando la pared oeste al final del AUTO, que es cuando se evalúa el LEAVE. Corrige la hipótesis inicial de este análisis (que culpaba al autónomo de tiro).",
    "<b>En Q6 y Q15 hubo LEAVE pero no PARK en auto:</b> en Q6 el robot llegó al park a los 28.7 s y el AUTO del campo ya había terminado; en Q15 un falso TIP lo mandó a la otra celda y el equipo lo detuvo. "
    "Q25 es el único con los dos: el robot quedó a 37 cm del objetivo, lejos de la pared pero dentro de la zona.",
    "<b>Q20:</b> ni LEAVE ni nada del aliado (38908 no hizo LEAVE ni PARK). Solo PARK en auto + PARK final nuestros: 10 puntos.",
    "<b>Q33:</b> además faltó nuestro PARK final. Con él, la alianza habría tenido 20 puntos (SWARM sin necesidad de LEAVE).",
    "<b>Fouls de nuestra alianza:</b> Q25 (2 menores + 2 mayores = 50 puntos al rival; se perdía igual) y Q39 (1 mayor = 20 puntos: de 49–42 a 49–62). La API no dice qué robot los cometió (aliados 12887 y 39103): hay que revisarlo en video.",
])
E += [P("Contrafactual (qué habría pasado)", "h2"),
      table([["Corrección", "RP", "RS", "Lugar"],
             ["Real", "12", "2.00", "13.º"],
             ["+ LEAVE en Q33 y Q39 (SWARM en ambos)", "14", "2.33", "10.º"],
             ["+ sin el foul mayor de Q39 (victoria)", "17", "2.83", "<b>8.º → capitán de la alianza 6</b>"]],
            [8, 2, 2, 5.2], hl_rows=(3,)),
      Spacer(1, 6),
      callout("<b>Lección:</b> el robot ya tenía nivel de playoffs. Lo que faltó fue <b>un park que no toque la pared</b>, <b>un TeleOp que no se reinicie</b> y <b>cero fouls mayores</b>. "
              "Es lo más barato de arreglar en 8 días y lo que más ranking regresa."),
      PageBreak()]

# ════ 4. Robot logs
E += [P("4. Logs del robot (MXMOQ)", "h1")]
if logs:
    E += [P(logs.get("intro", ""))]
    for sec in logs.get("sections", []):
        E += [P(sec["title"], "h2")]
        if sec.get("text"): E += [P(sec["text"])]
        if sec.get("bullets"): E += bullets(sec["bullets"])
        if sec.get("table"): E += [table(sec["table"], sec.get("widths") or [17.2 / len(sec["table"][0])] * len(sec["table"][0]))]
else:
    E += [callout("<b>Pendiente.</b> El 1-dic se pidieron a la sesión Biobuzz (MacBook Air) los logs de MXMOQ: autónomo que corrió en cada partido y su línea de tiempo, "
                  "ciclos y tiros de teleop, salud del robot (voltaje, motores, encoders, desconexiones) e incidentes. A la hora de generar este documento no había respuesta. "
                  "Esta sección se llena en la siguiente versión.", RED, colors.HexColor("#FBEDED")),
          Spacer(1, 8), P("Qué hay que sacar de los logs (y para qué)", "h2"),
          table([["Pregunta", "Para confirmar o medir"],
                 ["¿Qué autónomo corrió en cada partido y con qué parámetros?", "La hipótesis de §3 (el autónomo de TIP no despega de la pared)"],
                 ["Línea de tiempo del autónomo: despegue, tiros, TIP detectado, posición final, duración", "Cuánto margen de tiempo hay para agregar el LEAVE sin perder el TIP"],
                 ["Teleop: lanzamientos, fallos, tiempo de ciclo (mediana y p90)", "Si llegar a 2 TIPS por partido es cuestión de velocidad o de puntería"],
                 ["Voltaje mínimo, brownouts, corriente de motores, encoders en 0, desconexiones", "Fallas que no se ven en la API y que podrían repetirse"],
                 ["Notas del drive team sobre los fouls de Q25 y Q39", "Qué regla se rompió y cómo entrenarla"]],
                [8.6, 8.6])]
E += [PageBreak()]

# ════ 5. Guadalajara
pr = an["prior"]
E += [P("5. Guadalajara (MXGUQ, 11–12 dic)", "h1"),
      P("<b>23 equipos inscritos.</b> Solo 7 jugaron ya en México esta temporada, incluidos nosotros. Para los otros 16, la fuerza se estima con el historial de las últimas 3 temporadas "
        f"(z de PRIDE, ajustado a México: npOPR ≈ {pr['b0']:.0f} + {pr['b1']:.0f}·z, error típico ±{pr['resid_sd']:.0f}); a los novatos se les asigna el promedio de los novatos mexicanos ({pr['rookie_mu']:.0f})."),
      img("c6_strength.png", 16.5)]
known_teams = {37669, 30311, 23758, 30813, 26034, 13531, 26255}
g = {x["team"]: x for x in su["mxguq"]}
rows = [["Equipo", "Nombre", "2026", "npOPR", "TIPS", "LEAVE", "PARK auto", "PARK final", "z hist.", "Comentario"]]
notes = {37669: "4.º en MXMOQ; capitán 3. LEAVE/PARK sólidos: el mejor aliado conocido", 16255: "Mejor historial del roster; mayor incógnita: scoutear primero",
         23758: "9.º en MXTLQ; LEAVE bueno, PARK final 50 %", 30813: "Inspire 2.º en MXMOQ; nunca hizo PARK en auto", 26034: "LEAVE 17 %", 13531: "Buen historial, mal inicio 2026; sin PARK final",
         26255: "Robot débil por ahora", 30311: "Nosotros", 16508: "Historial promedio"}
hl = []
for t, name, est, tips, src in an["strength"]:
    x = g[t]
    if t == 30311: hl.append(len(rows))
    kn = t in known_teams
    rows.append([str(t), name[:22], ("MXMOQ" if x["events"] == "MXMOQ" else x["events"]) if kn else ("novato" if src == "novato" else "—"),
                 f"{est:.0f}" + ("" if kn else "*"), f"{tips:.1f}" + ("" if kn else "*"), pc(x["leave"]) if kn else "—", pc(x["parkA"]) if kn else "—", pc(x["parkE"]) if kn else "—",
                 f"{x['historyZ']:.2f}" if x["historyZ"] is not None else "—", notes.get(t, "")])
E += [table(rows, [1.2, 3.1, 1.3, 1.2, 1.0, 1.2, 1.4, 1.4, 1.2, 4.2], hl_rows=hl),
      P("* = estimado por historial (no ha jugado en 2026). Los demás son datos de su evento de 2026. Ordenados por npOPR estimado.", "small"),
      CondPageBreak(9 * cm), P("Simulación de las qualys [MODELO]", "h2"),
      P("6,000 eventos simulados con calendario aleatorio de 6 qualys por equipo. Cada alianza saca TIPS de una Poisson con la suma de los TIPS (OPR) de sus robots, más el resto de su npOPR con ruido. "
        "El LEAVE y los PARK de cada robot se sortean con su tasa real (o con el perfil de un robot mexicano al azar si no ha jugado), y los fouls salen de la distribución de México. "
        "Desempate por promedio de puntos. 30311 se simula en 4 escenarios:"),
      img("c5_sim.png", 16.5),
      table([["Escenario", "Lugar mediano", "P(1.º)", "P(top 4)", "P(top 8)", "RS esperado", "SWARM nuestro"]] +
            [[k, str(v["p50Rank"]), pc(v["top1"]), f"<b>{v['top4']:.0f} %</b>", pc(v["top8"]), f"{v['rs']:.2f}", pc(v["swarm"])] for k, v in scen],
            [6.2, 1.8, 1.4, 1.6, 1.6, 2.0, 2.6]),
      P("A: npOPR 33.3, TIPS 1.0, LEAVE 50 % / PARK auto 67 % / PARK final 83 %, fouls como en MXMOQ. B: LEAVE 95 %, PARK auto 90 %, PARK final 95 %, fouls mayores raros. "
        "C y D: B más 1.5 o 2.0 TIPS por partido (cada TIP extra suma ~20 puntos de npOPR).", "small"),
      callout("<b>Lectura:</b> sin tocar el lanzador, solo con autónomos disciplinados y sin fouls, pasamos de ~1 en 5 a ~1 en 2 de quedar entre los 4 primeros. "
              "Los TIPS extra en teleop hacen el resto: con ~2 por partido, ser el primer lugar es el resultado más probable.")]
E += [CondPageBreak(7 * cm), P("Alianzas (si somos capitanes)", "h2")]
E += bullets([
    "<b>Primera opción: 37669 Novotronics.</b> Es el robot más fuerte conocido (npOPR 42.6, 1.5 TIPS), con LEAVE 83 % y PARK final 100 %. Si queda 1.º–4.º será capitán y no estará disponible.",
    "<b>16255 Minerva Warriors:</b> la incógnita. Si su historial se cumple, es el rival a vencer; scoutearlo desde la práctica del jueves.",
    "<b>Después:</b> 23758 LamBot y 30813 ThundeRoar (~1 TIP por partido, LEAVE 67–83 %). Si 30813 nos elige: su PARK en auto fue 0 %, así que el nuestro es indispensable.",
    "<b>Criterio:</b> primero TIPS; después LEAVE + PARK exactos. En playoffs ya no hay SWARM, pero LEAVE + PARK deciden los partidos empatados en TIPS.",
])
E += [PageBreak()]

# ════ 6/7. Improvement plan
E += [P("6. Metas del robot para Guadalajara", "h1"),
      table([["Métrica", "MXMOQ", "Meta MXGUQ", "Por qué ese número"],
             ["LEAVE (por partido)", "50 %", "≥ 95 %", "Es la mitad del SWARM; en México el aliado falla la mitad de las veces"],
             ["PARK en auto", "67 %", "≥ 90 %", "Con LEAVE + PARK en auto + PARK final (13 puntos) el SWARM sale el 85 % con un aliado mexicano típico"],
             ["PARK final", "83 %", "≥ 95 %", "Igual; además decide los empates en TIPS"],
             ["Park de auto completo", "26.9–30.3 s, pegado a la pared", "≤ 25 s, a x ≈ 14 in", "Margen para un START tarde; sin tocar la pared"],
             ["Reinicios del TeleOp", "3 de 6 partidos", "0", "Con reinicios: 8–11 piezas; sin ellos: 18–19"],
             ["Fouls mayores", "3 en 6 partidos", "0", "Uno nos costó Q39"],
             ["TIP en autónomo (solo con la precarga)", "2 de 6", "≥ 60 %", "Victoria 39 % → 67 %; POLLINATOR 1 de 3 % a 32 %"],
             ["TIPS por partido (robot)", "~1.0", "≥ 2.0", "Top 10 % mundial; nos haría el mejor robot inscrito en Guadalajara"],
             ["npOPR", "33", "≥ 50", "Consecuencia de lo anterior: 13 de LEAVE + PARK + ~40 de TIPS + CELL y GARDEN"]],
            [4.2, 2.4, 2.4, 8.2]),
      Spacer(1, 6), img("c4_pswarm.png", 15.5),
      P("Probabilidad de SWARM según lo que aporta nuestro robot, con un aliado sacado de los robots reales de MXMOQ y MXTLQ [DATO, 172 robot-partidos].", "small"),
      PageBreak(),
      P("7. Plan de 8 días (2 al 9 de diciembre)", "h1"),
      P("Orden según cuánto ranking regresa cada mejora por hora de trabajo. Las fechas son una propuesta: el equipo las ajusta. <b>Congelar el código el 9-dic</b>; el 10-dic es viaje o descanso."),
      table([["Días", "Trabajo", "Cómo se mide (logs del robot + hoja de práctica)", "Hecho si…"],
             ["2-dic", "Bajar /sdcard/robotControllerLog.txt del Control Hub y encontrar la causa de los reinicios del TeleOp. Revisar en video los fouls de Q25 y Q39. Cambiar el motor BR.", "Causa identificada; video revisado", "Causa de los reinicios conocida"],
             ["2–3 dic", "<b>Mover el objetivo del park a x ≈ 14 in</b> y recortar la recolección (siempre se agotó por tiempo) para terminar el park a los ≤ 25 s.", "20 corridas: pose final, ¿toca la pared?, tiempo del park", "LEAVE + PARK en auto 20/20; park ≤ 25 s"],
             ["2–4 dic", "Arreglar los reinicios del TeleOp. Visión: celda azul 42-45, pipeline con tags estables, y que perder los tags no cuente como TIP.", "Partidos completos sin reinicio; % de filas con tags", "0 reinicios; tags ≥ 90 %; 0 falsos TIP"],
             ["3–5 dic", "TIP en autónomo con la precarga (3 NECTAR de la CELL + 4 POLLEN): puntería y tiempo hasta el TIP. Mantener la reserva de tiempo para el PARK (política de qualys del 15-nov).", "% de TIP, tiempo hasta el TIP, % de PARK", "TIP ≥ 60 % sin bajar LEAVE ni PARK"],
             ["3–7 dic", "Teleop: ciclos de recoger → lanzar más rápidos y confiables. Hoy, sin reinicios: 18–19 salidas, una ráfaga cada ~15 s. Falta medir la puntería (agregar marca de acierto o contar en video).", "Tiempo de ciclo (mediana, p90), % de aciertos", "≥ 2 TIPS por partido solo, en 5 partidos seguidos"],
             ["4–8 dic", "Drive team: reglas de fouls (G407 máximo 4 piezas, G408 NECTAR rival, G409 no atrapar lo que suelta el HIVE, contacto). PARK final como rutina con alarma de tiempo.", "Fouls en partidos simulados; segundo en que se inicia el PARK", "0 mayores; PARK final 10/10"],
             ["7–9 dic", "Partidos completos simulados (2:30) con el checklist previo al partido. Congelar el código el 9-dic.", "Partido completo: puntos, TIPS, L + PA + PE, fouls", "≥ 8 partidos simulados con L + PA + PE en todos"]],
            [1.6, 6.0, 5.0, 4.6]),
      Spacer(1, 6), P("Checklist previo a cada qualy", "h2")]
E += bullets([
    "<b>Pre-Match Check</b> (en MXMOQ no se corrió: pit_logs vacío) y Drive Check de las 4 llantas.",
    "<b>Autónomo:</b> ¿MatchMode = QUALIFICATION, alianza correcta? Después del partido: ¿el robot quedó dentro de la LOADING ZONE <b>sin tocar la pared</b>?",
    "<b>Con el aliado:</b> ¿hace LEAVE? ¿quién hace el PARK en auto? Ambos al PARK final antes del último ~10 s. Coordinar rutas para no chocar.",
    "<b>Batería</b> ≥ 13 V al inicio (en Q25 el TeleOp bajó a 8.5 V).",
    "<b>Scouting:</b> anotar TIPS, LEAVE y PARK del rival y del aliado. Para LEAVE y PARK la app PRIDE trae el dato exacto de la API después del partido.",
])
E += [PageBreak()]

# ════ 8. Methodology
E += [P("8. Metodología y limitaciones", "h1")]
E += bullets([
    "<b>Logs del robot:</b> CSV de auto_logs, shooter_logs, motor_logs y match_logs (MacBook Air, ~/Downloads/RespaldoLogsRobot/), resumidos por la sesión Biobuzz. Las salidas del shooter no son aciertos.",
    "<b>Datos:</b> API oficial de FIRST, descargada el 1-dic-2026 con <i>scripts/biobuzz-season-pull.ts</i> (FTC-Stats). Las cifras de 'Desde el 15-nov' usan solo qualys jugadas a partir de esa fecha.",
    "<b>npOPR y OPR por componente:</b> mínimos cuadrados con regularización hacia el robot promedio (λ = 1, <i>lib/component-opr.ts</i>), calculados por evento. Con 6 qualys por equipo, el error típico de un npOPR es de ±6–8 puntos.",
    "<b>LEAVE y PARK por robot:</b> exactos (campos <i>autoRobotNLeave / autoRobotNPark / teleopRobotNPark</i>; robot N = estación N del calendario).",
    f"<b>Estimación por historial:</b> z de la tabla <i>starting-history-2026</i> (3 temporadas previas); regresión lineal contra el npOPR de MXMOQ y MXTLQ ({pr['n_z']} robots, r ≈ 0.5). Es un orden aproximado, no una medición.",
    "<b>Simulación:</b> calendario aleatorio (no el oficial); TIPS como Poisson (tiende a exagerar la varianza, así que es conservadora para el favorito); "
    "los equipos estimados llevan ruido ±14 en cada simulación. Las probabilidades son orientativas: sirven para comparar escenarios, no como pronóstico exacto.",
    "<b>Contrafactual de MXMOQ:</b> solo cambia los RP del partido indicado; el desempate es por promedio de puntos.",
    "<b>Pendientes:</b> (1) log del Control Hub (robotControllerLog.txt) para la causa de los reinicios; (2) re-correr el análisis el 10-dic con MXCUQ (9-dic) incluido; (3) con el calendario oficial publicado (~11-dic), simular nuestros partidos reales en la pestaña Live Ranking de PRIDE.",
])
E += [Spacer(1, 10), P("Glosario rápido", "h2"),
      table([["Término", "Significado"],
             ["TIP", "Voltear el HIVE de tu alianza (20 puntos, en auto o teleop). Cuenta para POLLINATOR y para el 3.er desempate."],
             ["SWARM RP", "1 RP si la alianza suma ≥ 16 puntos de LEAVE (3) + PARK en auto (5) + PARK final (5)."],
             ["POLLINATOR 1 / 2", "1 RP cada uno con ≥ 4 / ≥ 7 TIPS de la alianza en el partido."],
             ["RS", "Ranking Score = promedio de RP por partido (victoria 3, empate 1, más los RP de bono)."],
             ["npOPR", "Puntos por partido que aporta un robot, sin contar fouls; se estima por mínimos cuadrados con todas sus alianzas."],
             ["L / PA / PE", "LEAVE / PARK en autónomo / PARK al final del partido."]],
            [3.2, 14.0]),
      Spacer(1, 10),
      P("Generado por la sesión FTC-Stats (Claude) el 1-dic-2026. Informe base en el repo: docs/research/2026-12-01-biobuzz-actualizacion-mxguq.md. "
        "Scripts: season-update.ts, mx-export.ts, analysis.py y build_pdf.py (scratchpad de la sesión; versionar si se re-usan).", "small")]

doc.build(E)
print("ok", OUTPDF)
