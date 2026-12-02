"""Anexo A: México vs mundo. venv python. args: scratchpad, output pdf."""
import json, os, sys, math
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, CondPageBreak, NextPageTemplate
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

S, OUTPDF = sys.argv[1], sys.argv[2]; D = os.path.join(S, "mxw")
d = json.load(open(f"{D}/mxw.json")); T, PT, RT, POS, B, WS, BH, EVT, G = d["TABLE"], d["PTABLE"], d["RT"], d["POS"], d["BENCH"], d["WS"], d["BEHIND"], d["EVT"], d["groups"]
MXG, W1, WALL, WQ, WS_ = G
F = "/usr/share/fonts/truetype/dejavu/"
for n, f in (("DV", "DejaVuSans.ttf"), ("DVB", "DejaVuSans-Bold.ttf"), ("DVI", "DejaVuSans-Oblique.ttf"), ("DVC", "DejaVuSansCondensed.ttf"), ("DVCB", "DejaVuSansCondensed-Bold.ttf")):
    pdfmetrics.registerFont(TTFont(n, F + f))
registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVB")
GOLD = colors.HexColor("#B8860B"); GOLD_L = colors.HexColor("#F6EEDB"); INK = colors.HexColor("#1f1f1f"); MUTED = colors.HexColor("#6b6b6b"); LINE = colors.HexColor("#d9d9d9")
RED = colors.HexColor("#b83232"); GREEN = colors.HexColor("#2f7a3b")
st = {
    "title": ParagraphStyle("t", fontName="DVB", fontSize=22, leading=27, textColor=INK, spaceAfter=6),
    "subtitle": ParagraphStyle("s", fontName="DV", fontSize=11.5, leading=15, textColor=MUTED),
    "h1": ParagraphStyle("h1", fontName="DVB", fontSize=15, leading=19, textColor=INK, spaceBefore=4, spaceAfter=8),
    "h2": ParagraphStyle("h2", fontName="DVB", fontSize=11.5, leading=15, textColor=GOLD, spaceBefore=10, spaceAfter=4),
    "body": ParagraphStyle("b", fontName="DV", fontSize=9.3, leading=13.2, textColor=INK, spaceAfter=5),
    "bullet": ParagraphStyle("bu", fontName="DV", fontSize=9.3, leading=13.2, textColor=INK, leftIndent=12, bulletIndent=2, spaceAfter=3),
    "small": ParagraphStyle("sm", fontName="DV", fontSize=7.8, leading=10.5, textColor=MUTED, spaceAfter=4),
    "cell": ParagraphStyle("c", fontName="DVC", fontSize=7.8, leading=9.6, textColor=INK),
    "cellb": ParagraphStyle("cb", fontName="DVCB", fontSize=7.8, leading=9.6, textColor=INK),
    "callout": ParagraphStyle("co", fontName="DV", fontSize=9.5, leading=13.5, textColor=INK),
    "kpi": ParagraphStyle("k", fontName="DVB", fontSize=12.5, leading=15, textColor=INK, alignment=TA_CENTER),
    "kpil": ParagraphStyle("kl", fontName="DV", fontSize=7.3, leading=9.3, textColor=MUTED, alignment=TA_CENTER),
}
P = lambda t, s="body": Paragraph(t, st[s])
bullets = lambda items: [Paragraph(t, st["bullet"], bulletText="•") for t in items]
numbered = lambda items: [Paragraph(t, st["bullet"], bulletText=f"{i}.") for i, t in enumerate(items, 1)]
def img(name, w=17.2):
    from reportlab.lib.utils import ImageReader
    iw, ih = ImageReader(f"{D}/{name}").getSize(); return Image(f"{D}/{name}", width=w * cm, height=w * cm * ih / iw)
def table(rows, widths, hl=(), sty_extra=()):
    data = [[c if not isinstance(c, str) else Paragraph(c, st["cellb" if i == 0 else "cell"]) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=[w * cm for w in widths], repeatRows=1)
    sty = [("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 2.3), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.3), ("LEFTPADDING", (0, 0), (-1, -1), 4),
           ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE), ("BACKGROUND", (0, 0), (-1, 0), GOLD_L), ("LINEBELOW", (0, 0), (-1, 0), 0.8, GOLD)]
    for i in hl: sty.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#FFF4D6")))
    t.setStyle(TableStyle(sty + list(sty_extra))); return t
def callout(html, color=GOLD, bg=GOLD_L):
    t = Table([[Paragraph(html, st["callout"])]], colWidths=[17.2 * cm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("LINEBEFORE", (0, 0), (0, -1), 3, color), ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)])); return t
def kpis(items):
    t = Table([[Paragraph(v, st["kpi"]) for v, _ in items], [Paragraph(l, st["kpil"]) for _, l in items]], colWidths=[17.2 / len(items) * cm] * len(items))
    t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.5, LINE), ("LINEAFTER", (0, 0), (-2, -1), 0.5, LINE), ("TOPPADDING", (0, 0), (-1, 0), 8), ("BOTTOMPADDING", (0, 1), (-1, 1), 8)])); return t

def on_page(c, doc):
    c.saveState(); c.setFont("DV", 7.5); c.setFillColor(MUTED)
    c.drawString(2.2 * cm, 1.3 * cm, "30311 Iron Lion · Anexo A del documento maestro BIOBUZZ · México contra el mundo · 1-dic-2026"); c.drawRightString(letter[0] - 2.2 * cm, 1.3 * cm, f"A-{doc.page}")
    c.setStrokeColor(GOLD); c.setLineWidth(1.2); c.line(2.2 * cm, letter[1] - 1.5 * cm, letter[0] - 2.2 * cm, letter[1] - 1.5 * cm); c.restoreState()
doc = BaseDocTemplate(OUTPDF, pagesize=letter, leftMargin=2.2 * cm, rightMargin=2.2 * cm, topMargin=2.1 * cm, bottomMargin=2 * cm,
                      title="Anexo A · México contra el mundo (BIOBUZZ, 27–28 nov 2026)", author="FTC-Stats / PRIDE")
doc.addPageTemplates([PageTemplate("b", [Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height)], onPage=on_page)])

mx, w1, wq, wall = T[MXG], T[W1], T[WQ], T[WS_]
f0 = lambda v: f"{v:.0f}"; f1 = lambda v: f"{v:.1f}"; f2 = lambda v: f"{v:.2f}"; fp = lambda v: f"{v:.0f} %"
def wk(w): import datetime; dt = datetime.date.fromisoformat(w); return f"{dt.day} {['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic'][dt.month-1]}"
us = POS["us"]; nmx = POS["nMX"]
E = []
E += [P("ANEXO A", "subtitle"), P("México contra el mundo", "title"),
      P("Los dos qualifiers mexicanos del 27–28 nov (MXMOQ San Pedro + MXTLQ CDMX) comparados con el resto del mundo, y qué significa para 30311 rumbo a Guadalajara.", "subtitle"),
      Spacer(1, 10),
      kpis([(f"{mx['% con ≥ 1 TIP en AUTO']:.0f} % vs {w1['% con ≥ 1 TIP en AUTO']:.0f} %", "alianzas con TIP en AUTO<br/>México vs mundo"),
            (f"{mx['TIPS por alianza']:.2f} vs {w1['TIPS por alianza']:.2f}", "TIPS por alianza<br/>México vs mundo"),
            (f"{mx['% SWARM']:.0f} % vs {w1['% SWARM']:.0f} %", "SWARM<br/>México vs mundo"),
            (f"{mx['% robots con LEAVE']:.0f} % vs {w1['% robots con LEAVE']:.0f} %", "robots con LEAVE<br/>México vs mundo")]),
      Spacer(1, 8),
      P("<b>Referencia principal (\"mundo\"):</b> los qualifiers del resto del mundo jugados la misma semana (23–29 nov): "
        f"{w1['Partidos (alianza-partido)']//2:.0f} partidos de qualys. Es el comparable más justo: mismo tipo de evento y mismo momento de la temporada. "
        "Las tablas añaden la semana completa (todos los tipos de evento), los qualifiers desde el 15-nov y la temporada entera. "
        f"México = {mx['Partidos (alianza-partido)']//2:.0f} qualys y {nmx} robots. Fuente: API oficial de FIRST, descargada el 1-dic.", "small"),
      P("Resumen: dónde está México", "h1")]
E += numbered([
    f"<b>México va 2 a 3 semanas atrás en TIPS y ~4 en TIP de AUTO.</b> Los {mx['TIPS por alianza']:.2f} TIPS por alianza de México equivalen al mundo de la semana del {wk(BH['tips'])}; "
    f"el {mx['% con ≥ 1 TIP en AUTO']:.0f} % de TIP en AUTO, a la del {wk(BH['atip'])}. El mundo hoy: {w1['TIPS por alianza']:.2f} TIPS y {w1['% con ≥ 1 TIP en AUTO']:.0f} %.",
    f"<b>En LEAVE y SWARM México está por debajo de cualquier semana del mundo.</b> Solo {mx['% robots con LEAVE']:.0f} % de los robots hizo LEAVE (mundo {w1['% robots con LEAVE']:.0f} %) "
    f"y la alianza consiguió SWARM en el {mx['% SWARM']:.0f} % de los partidos (mundo {w1['% SWARM']:.0f} %). Ni la primera semana de la temporada mundial tuvo tasas tan bajas.",
    f"<b>El PARK en AUTO es el otro hueco:</b> {mx['% robots con PARK en AUTO']:.0f} % contra {w1['% robots con PARK en AUTO']:.0f} %. Solo {mx['% robots con los 3 (13 pts)']:.0f} % de los robots mexicanos "
    f"hizo los 3 (LEAVE + PARK auto + PARK final) en un partido; en el mundo, {w1['% robots con los 3 (13 pts)']:.0f} %.",
    f"<b>El techo mexicano está lejos del mundial, pero la punta existe:</b> el robot mediano de México (npOPR {RT[MXG]['npOPR mediana']:.0f}) está por debajo de la mediana mundial: el {POS['mxMedianWorldTop']:.0f} % de los robots de los qualifiers del mundo es mejor; "
    f"el p90 mexicano ({RT[MXG]['npOPR p90']:.0f}) apenas iguala la mitad del p90 mundial ({RT[W1]['npOPR p90']:.0f}). "
    f"21802 (npOPR {POS['mxBest'][0]['np']:.0f}) sí es top {POS['mxBest'][0]['worldTop']:.0f} % mundial, y 23619 top {POS['mxBest'][1]['worldTop']:.0f} %.",
    f"<b>En México se gana con lo básico.</b> Hay más partidos empatados en TIPS ({mx['% partidos empatados en TIPS']:.0f} % contra {w1['% partidos empatados en TIPS']:.0f} %), "
    f"y sin TIP en AUTO se gana más seguido ({mx['% victorias sin TIP en AUTO']:.0f} % contra {w1['% victorias sin TIP en AUTO']:.0f} %): LEAVE, PARK y la CELL deciden más partidos que en el mundo.",
    f"<b>Fouls: similares en mayores, más menores.</b> {mx['Fouls mayores por alianza']:.2f} mayores por alianza (mundo {w1['Fouls mayores por alianza']:.2f}) y "
    f"{mx['Fouls menores por alianza']:.2f} menores (mundo {w1['Fouls menores por alianza']:.2f}). MXMOQ tuvo muchos más mayores ({EVT['MXMOQ']['Fouls mayores por alianza']:.2f}) que MXTLQ ({EVT['MXTLQ']['Fouls mayores por alianza']:.2f}).",
    "<b>Las FLOWERS no las usa nadie</b>, ni en México ni en el mundo.",
])
E += [Spacer(1, 6), callout(f"<b>Para 30311:</b> en México, un robot que haga <b>LEAVE + PARK en auto + PARK final siempre</b> y un <b>TIP en AUTO</b> ya está por encima de 3 de cada 4 rivales en lo que más decide los partidos aquí. "
              f"Y un robot con ~2.5 TIPS por partido es top 4 de México (el top 4 mexicano promedia {B['Top 4 de México']['tips']:.1f} TIPS y npOPR {B['Top 4 de México']['np']:.0f}, casi igual que el top 25 % mundial)."),
      PageBreak()]

# ── 1. Tasas y tabla completa
def row(k, fmt, better="high"):
    v = [T[g].get(k, float("nan")) for g in (MXG, W1, WALL, WQ, WS_)]
    dlt = v[0] - v[1]
    good = (dlt > 0) == (better == "high") if better else None
    col = "#2f7a3b" if good else "#b83232"
    dtxt = (f"{dlt:+.0f}" if fmt is fp or fmt is f0 else f"{dlt:+.1f}" if fmt is f1 else f"{dlt:+.2f}") + (" pts" if fmt is fp else "")
    return [k, f"<b>{fmt(v[0])}</b>", fmt(v[1]), fmt(v[2]), fmt(v[3]), fmt(v[4]), f"<font color='{col}'>{dtxt}</font>" if better else dtxt]
H = ["Métrica (qualys)", "<b>México</b>", "Mundo · mismo fin de semana (qualifiers)", "Mundo · toda esa semana", "Mundo · qualifiers desde 15-nov", "Mundo · temporada", "México − mundo (mismo f. de s.)"]
W = [5.2, 1.6, 2.4, 1.9, 2.1, 1.8, 2.2]
E += [P("1. Tasas clave", "h1"), img("m1_rates.png", 17),
      P("Puntaje y TIPS", "h2"),
      table([H] + [row(k, f) for k, f in (("Puntaje sin fouls · promedio", f1), ("Puntaje sin fouls · mediana", f0), ("Puntaje sin fouls · p90", f0), ("Puntos de AUTO", f1), ("Puntos de TELEOP", f1),
                                          ("TIPS por alianza", f2), ("TIPS en AUTO por alianza", f2), ("TIPS en TELEOP por alianza", f2), ("% con ≥ 1 TIP en AUTO", fp), ("% con 2 TIPS en AUTO", fp),
                                          ("% con 0 TIPS", fp), ("% con ≥ 2 TIPS", fp), ("% con ≥ 3 TIPS", fp), ("% con ≥ 4 TIPS (POLLINATOR 1)", fp), ("% con ≥ 7 TIPS (POLLINATOR 2)", fp))]
            , W, sty_extra=[]),
      ]
# invert colors for "% con 0 TIPS" (lower is better)
E[-1] = table([H] + [row(k, f, "low" if k == "% con 0 TIPS" else "high") for k, f in (("Puntaje sin fouls · promedio", f1), ("Puntaje sin fouls · mediana", f0), ("Puntaje sin fouls · p90", f0), ("Puntos de AUTO", f1), ("Puntos de TELEOP", f1),
                                          ("TIPS por alianza", f2), ("TIPS en AUTO por alianza", f2), ("TIPS en TELEOP por alianza", f2), ("% con ≥ 1 TIP en AUTO", fp), ("% con 2 TIPS en AUTO", fp),
                                          ("% con 0 TIPS", fp), ("% con ≥ 2 TIPS", fp), ("% con ≥ 3 TIPS", fp), ("% con ≥ 4 TIPS (POLLINATOR 1)", fp), ("% con ≥ 7 TIPS (POLLINATOR 2)", fp))], W, hl=(9,))
E += [CondPageBreak(9 * cm), P("LEAVE, PARK, RP, fouls y otros", "h2"),
      table([H] + [row(k, f, b) for k, f, b in (("% SWARM", fp, "high"), ("Puntos LEAVE + PARK por alianza", f1, "high"), ("% robots con LEAVE", fp, "high"), ("% robots con PARK en AUTO", fp, "high"),
                                                 ("% robots con PARK final", fp, "high"), ("% robots con los 3 (13 pts)", fp, "high"), ("% robots sin ninguno (0 pts)", fp, "low"),
                                                 ("Puntos en la CELL al final", f1, "high"), ("Puntos de GARDEN", f1, "high"), ("% que usa FLOWERS", fp, None),
                                                 ("Fouls menores por alianza", f2, "low"), ("Fouls mayores por alianza", f2, "low"), ("Puntos de foul regalados por alianza", f1, "low"),
                                                 ("% partidos decididos por fouls", fp, None), ("RP promedio por alianza-partido", f2, "high"),
                                                 ("% partidos empatados en TIPS", fp, None), ("% victorias con 1 TIP más que el rival", fp, None),
                                                 ("% victorias con TIP en AUTO", fp, None), ("% victorias sin TIP en AUTO", fp, None))], W, hl=(1, 3, 4)),
      P("Verde = México mejor que el mundo del mismo fin de semana; rojo = peor. Las filas de \"% victorias\" y empates describen cómo se gana, no si es mejor o peor.", "small"),
      PageBreak()]

# ── 2. Composición y distribución
E += [P("2. De dónde salen los puntos", "h1"), img("m2_comp.png", 17),
      P(f"La diferencia de ~{w1['Puntaje sin fouls · promedio'] - mx['Puntaje sin fouls · promedio']:.0f} puntos por alianza entre México y el mundo sale casi toda de los TIPS "
        f"({(w1['TIPS por alianza'] - mx['TIPS por alianza']) * 20:.0f} puntos) y de LEAVE + PARK ({w1['Puntos LEAVE + PARK por alianza'] - mx['Puntos LEAVE + PARK por alianza']:.1f} puntos). "
        "CELL y GARDEN son iguales: no es ahí donde México pierde."),
      img("m3_tips.png", 16.5),
      P(f"En México el {mx['% con 0 TIPS']:.0f} % de las alianzas no volteó el HIVE ni una vez (mundo {w1['% con 0 TIPS']:.0f} %). "
        f"Lo que más falta es la cola alta: alianzas con 3 o más TIPS, {mx['% con ≥ 3 TIPS']:.0f} % contra {w1['% con ≥ 3 TIPS']:.0f} %; con 4 o más (POLLINATOR 1), {mx['% con ≥ 4 TIPS (POLLINATOR 1)']:.0f} % contra {w1['% con ≥ 4 TIPS (POLLINATOR 1)']:.0f} %; "
        f"y POLLINATOR 2 no lo logró nadie en México (mundo {w1['% con ≥ 7 TIPS (POLLINATOR 2)']:.0f} %)."),
      P("Cómo se gana en cada lado", "h2"),
      table([["", "México", "Mundo (mismo fin de semana)"],
             ["Victoria con 1 TIP más que el rival", fp(mx["% victorias con 1 TIP más que el rival"]), fp(w1["% victorias con 1 TIP más que el rival"])],
             ["Partidos empatados en TIPS (ahí decide LEAVE + PARK)", fp(mx["% partidos empatados en TIPS"]), fp(w1["% partidos empatados en TIPS"])],
             ["Victoria con TIP en AUTO", fp(mx["% victorias con TIP en AUTO"]), fp(w1["% victorias con TIP en AUTO"])],
             ["Victoria sin TIP en AUTO", fp(mx["% victorias sin TIP en AUTO"]), fp(w1["% victorias sin TIP en AUTO"])],
             ["Partidos decididos por fouls", fp(mx["% partidos decididos por fouls"]), fp(w1["% partidos decididos por fouls"])]], [9.2, 3.5, 4.5]),
      P("En los dos lados el TIP manda: con uno más que el rival se gana &gt; 90 %. En México hay más empates en TIPS y el TIP en AUTO es mucho más raro, así que quien lo tiene se diferencia más.", "small"),
      PageBreak()]

# ── 3. Robots
r0, r1, rq = RT[MXG], RT[W1], RT[WQ]
E += [P("3. Los robots", "h1"), img("m4_opr.png", 16.5),
      table([["Robots (≥ 5 qualys)", "México", "Mundo · mismo fin de semana", "Mundo · qualifiers desde 15-nov", "Mundo · temporada"]] +
            [[k, f"<b>{(f0 if 'Robots' in k or '%' in k else f1)(RT[MXG][k])}{' %' if '%' in k else ''}</b>"] + [f"{(f0 if 'Robots' in k or '%' in k else f1)(RT[g][k])}{' %' if '%' in k else ''}" for g in (W1, WQ, WS_)]
             for k in RT[MXG] if k != "TIPS en AUTO (OPR) p90"] +
            [["TIPS en AUTO (OPR) p90", f"<b>{RT[MXG]['TIPS en AUTO (OPR) p90']:.2f}</b>"] + [f"{RT[g]['TIPS en AUTO (OPR) p90']:.2f}" for g in (W1, WQ, WS_)]],
            [6.4, 2.2, 2.9, 3.1, 2.6], hl=(10, 11)),
      P("npOPR = puntos por partido que aporta el robot, sin fouls (mínimos cuadrados en su evento). LEAVE/PARK por robot son exactos. Un robot \"hace los 3\" si en ese partido tuvo LEAVE, PARK en AUTO y PARK final.", "small"),
      P("Los mejores robots de México en la escala mundial", "h2"),
      table([["Equipo", "Evento", "npOPR", "TIPS (OPR)", "Top % mundial (qualifiers desde 15-nov)"]] +
            [[str(r["team"]), r["ev"], f1(r["np"]), f2(r["tips"]), f"top {r['worldTop']:.0f} %"] for r in POS["mxBest"]] +
            [["<b>30311</b>", "MXMOQ", f"<b>{us['np']:.1f}</b>", f"<b>{us['tips']:.2f}</b>", f"<b>top {POS['worldTop']['np']:.0f} %</b>"]], [2.4, 2.4, 2.4, 2.6, 7.4], hl=(9,)),
      P(f"Mismos datos, otra escala: contra todos los robots del mundo (incluidos los league meets) 30311 es top ~24 %; contra los qualifiers recientes, top {POS['worldTop']['np']:.0f} %. Usamos los qualifiers porque Guadalajara es un qualifier.", "small"),
      PageBreak()]

# ── 4. Semanas de atraso
E += [P("4. ¿Cuántas semanas va México detrás del mundo?", "h1"), img("m5_weeks.png", 17),
      table([["Semana (lunes)", "Partidos", "TIPS por alianza", "% TIP en AUTO", "% robots con LEAVE", "% SWARM", "% POLLINATOR 1"]] +
            [[wk(w["week"]), f"{w['n']:,}", f2(w["tips"]), fp(w["atip"]), fp(w["leave"]), fp(w["swarm"]), fp(w["p1"])] for w in WS] +
            [["<b>México (27–28 nov)</b>", str(int(mx["Partidos (alianza-partido)"] // 2)), f"<b>{mx['TIPS por alianza']:.2f}</b>", f"<b>{mx['% con ≥ 1 TIP en AUTO']:.0f} %</b>",
              f"<b>{mx['% robots con LEAVE']:.0f} %</b>", f"<b>{mx['% SWARM']:.0f} %</b>", f"<b>{mx['% con ≥ 4 TIPS (POLLINATOR 1)']:.0f} %</b>"]],
            [3.4, 1.8, 2.4, 2.3, 2.6, 2.0, 2.7], hl=(len(WS) + 1,)),
      Spacer(1, 4)]
E += bullets([
    f"<b>TIPS:</b> México ≈ mundo de la semana del {wk(BH['tips'])} → <b>~2 semanas atrás</b>.",
    f"<b>TIP en AUTO:</b> ≈ semana del {wk(BH['atip'])} → <b>~4 semanas atrás</b>.",
    f"<b>POLLINATOR 1:</b> ≈ semana del {wk(BH['p1'])} → ~4 semanas atrás.",
    "<b>LEAVE y SWARM:</b> por debajo de todas las semanas del mundo, incluida la primera. No es atraso de temporada: es un problema específico de los equipos mexicanos.",
])
E += [P("Las semanas de septiembre y principios de octubre tienen pocos partidos (59–69). La semana del 23-nov incluye Thanksgiving: más qualifiers que league meets, por eso salta.", "small"),
      P("Playoffs", "h2"),
      table([["Playoffs", "México", "Mundo · mismo fin de semana", "Mundo · qualifiers desde 15-nov"]] +
            [[k, f"<b>{(f2 if 'TIPS' in k or 'Fouls' in k else f0)(PT[MXG][k])}{' %' if '%' in k else ''}</b>"] + [f"{(f2 if 'TIPS' in k or 'Fouls' in k else f0)(PT[g][k])}{' %' if '%' in k else ''}" for g in (W1, WQ)]
             for k in ("Partidos (alianza-partido)", "Puntaje sin fouls · mediana", "TIPS por alianza", "% con ≥ 1 TIP en AUTO", "% robots con LEAVE", "Fouls mayores por alianza")],
            [6.4, 2.6, 4.0, 4.2]),
      P("En playoffs (alianzas de los mejores) México sube mucho en LEAVE y TIP en AUTO: los buenos equipos mexicanos sí lo hacen; la brecha está en la mitad de abajo.", "small"),
      CondPageBreak(6 * cm), P("MXMOQ contra MXTLQ", "h2"),
      table([["Qualys", "MXMOQ (San Pedro)", "MXTLQ (CDMX)"]] + [[k, (f2 if "TIPS por" in k or "Fouls" in k else f0)(EVT["MXMOQ"][k]) + (" %" if "%" in k else ""), (f2 if "TIPS por" in k or "Fouls" in k else f0)(EVT["MXTLQ"][k]) + (" %" if "%" in k else "")]
                                                                for k in ("Puntaje sin fouls · mediana", "Puntaje sin fouls · p90", "TIPS por alianza", "% con ≥ 1 TIP en AUTO", "% con ≥ 4 TIPS (POLLINATOR 1)", "% SWARM", "% robots con LEAVE", "% robots con PARK en AUTO", "% robots con PARK final", "Fouls mayores por alianza")],
            [8, 4.6, 4.6]),
      PageBreak()]

# ── 5. 30311
bn = ["30311 (MXMOQ)", "Top 4 de México", "Top 10 de México", "Mundo mediana (p40–60)", "Mundo top 25 %", "Mundo top 10 %"]
E += [P("5. Dónde está 30311 y qué le falta", "h1"),
      kpis([(f"{POS['mxRank']['np']}.º / {nmx}", "npOPR en México<br/>(2 eventos)"), (f"{POS['mxRank']['tips']}.º", "TIPS (OPR)<br/>en México"), (f"{POS['mxRank']['leave']}.º", "LEAVE en México<br/>(de los peores)"),
            (f"top {POS['worldTop']['np']:.0f} %", "npOPR mundial<br/>(qualifiers)"), (f"top {POS['worldTop']['tips']:.0f} %", "TIPS mundial<br/>(qualifiers)")]),
      Spacer(1, 8), img("m6_gap.png", 17),
      table([["Por robot", "npOPR", "TIPS", "TIPS en AUTO", "Puntos AUTO", "LEAVE", "PARK auto", "PARK final", "Los 3 (13 pts)", "Pts LEAVE+PARK"]] +
            [[n, f1(B[n]["np"]), f2(B[n]["tips"]), f2(B[n]["atips"]), f1(B[n]["auto"]), fp(100 * B[n]["leave"]), fp(100 * B[n]["parkA"]), fp(100 * B[n]["parkE"]), fp(100 * B[n]["full13"]), f1(B[n]["lpPts"])] for n in bn],
            [3.6, 1.4, 1.2, 1.6, 1.6, 1.4, 1.6, 1.6, 1.6, 1.6], hl=(1,)),
      P("Top 4 / top 10 de México = los mejores robots por npOPR de los dos eventos. Mundo = qualifiers desde el 15-nov (último evento de cada equipo).", "small"),
      P("Lectura", "h2")]
E += bullets([
    f"<b>LEAVE es nuestro peor número relativo:</b> 50 % nos pone {POS['mxRank']['leave']}.º de {nmx} en México, en un país donde ya se hace poco. Hasta el robot mediano del mundo hace LEAVE el {100*B['Mundo mediana (p40–60)']['leave']:.0f} %. "
    "La causa ya está identificada (park pegado a la pared, documento maestro §4).",
    f"<b>Los 3 de LEAVE + PARK en un mismo partido:</b> 17 % para nosotros, contra {100*B['Top 4 de México']['full13']:.0f} % del top 4 mexicano y {100*B['Mundo top 10 %']['full13']:.0f} % del top 10 % mundial.",
    f"<b>TIPS:</b> 1.0 por partido. El top 10 mexicano promedia {B['Top 10 de México']['tips']:.1f}, el top 4 {B['Top 4 de México']['tips']:.1f} y el top 10 % mundial {B['Mundo top 10 %']['tips']:.1f}. "
    "Es la brecha grande en puntos: cada TIP vale 20.",
    f"<b>TIP en AUTO:</b> {B['30311 (MXMOQ)']['atips']:.2f} por partido (igual a la mediana mundial). El top 4 mexicano saca {B['Top 4 de México']['atips']:.2f}; el top 10 % mundial, {B['Mundo top 10 %']['atips']:.2f}.",
])
E += [PageBreak(), P("6. Qué debe hacer 30311 para Guadalajara (según la comparación)", "h1")]
E += numbered([
    f"<b>Ser el robot que siempre hace los 13 puntos de LEAVE + PARK.</b> En México solo el {mx['% robots con los 3 (13 pts)']:.0f} % de las veces un robot los hace (mundo {w1['% robots con los 3 (13 pts)']:.0f} %). "
    f"Hacerlo siempre nos da el SWARM en ~85 % de los partidos en un país donde la alianza promedio lo saca el {mx['% SWARM']:.0f} %: <b>+0.4 RP por partido sobre el promedio mexicano</b>, sin un TIP extra. "
    "Es el arreglo del park (x ≈ 14 in) del documento maestro.",
    f"<b>TIP en AUTO confiable.</b> Solo {mx['% con ≥ 1 TIP en AUTO']:.0f} % de las alianzas mexicanas lo logra (mundo {w1['% con ≥ 1 TIP en AUTO']:.0f} %). Quien lo tiene en México gana el "
    f"{mx['% victorias con TIP en AUTO']:.0f} % de las veces, contra {mx['% victorias sin TIP en AUTO']:.0f} % sin él. Nuestra precarga ya sale 4/4: falta que entre y voltee el HIVE.",
    f"<b>Subir de 1.0 a ~2.5 TIPS por partido</b> nos pone al nivel del top 4 de México (y del top 25 % mundial). Con los ciclos limpios de MXMOQ (18–19 salidas, una ráfaga cada ~15 s) "
    "el volumen ya está cerca: lo que falta es <b>que no se reinicie el TeleOp</b> y <b>medir la puntería</b> para saber cuántas de esas salidas son TIPS.",
    "<b>Cuidar los fouls de la alianza</b>, sobre todo los mayores. En México los mayores van igual que en el mundo y los menores son más; con 6 qualys, un partido regalado pesa mucho.",
    "<b>No perder tiempo en FLOWERS ni en el GARDEN.</b> Nadie las usa en México ni en el mundo, y CELL y GARDEN no marcan diferencia entre México y el mundo.",
    "<b>Al escoger aliado en México, mirar LEAVE y PARK exactos.</b> La mitad de los robots mexicanos falla el LEAVE: el que lo hace siempre vale más aquí que en el mundo.",
])
E += [Spacer(1, 6), callout("<b>En resumen:</b> el mundo compite en TIPS; México todavía compite en lo básico. Con lo básico perfecto (13 puntos propios y sin reinicios) 30311 ya se separa de la mitad del campo mexicano; "
                            "con 2–2.5 TIPS por partido y TIP en AUTO, compite por el primer lugar de Guadalajara."),
      Spacer(1, 10), P("Metodología", "h2")]
E += bullets([
    "Datos: API oficial de FIRST (matches + scores), descargados el 1-dic-2026. Alianza-partido = una alianza en un partido (cada partido aporta dos).",
    "Semana = lunes a domingo, por la fecha real de juego. \"Mismo fin de semana\" = qualifiers fuera de México jugados del 23 al 29 de nov.",
    "Robots: OPR con regularización hacia el robot promedio (λ = 1) por evento; solo robots con ≥ 5 qualys. Para percentiles mundiales se usa el último evento de cada equipo.",
    "Los fouls de la API son por alianza, no por robot.",
    "México son solo 2 eventos (86 qualys, 57 robots): las tasas de México tienen un margen de ±7 puntos porcentuales aprox.",
])
E += [P("Scripts: mxworld.py y build_annex.py (docs/research/2026-12-01-scripts/).", "small")]
doc.build(E); print("ok", OUTPDF)
