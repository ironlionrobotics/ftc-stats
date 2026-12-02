"""Internal scouting report on 23758 LamBot for 30311. venv python, repo root. args: scratchpad, out pdf."""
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

S, OUTPDF = sys.argv[1], sys.argv[2]; D = os.path.join(S, "t23758"); TEAM = 23758
F = "/usr/share/fonts/truetype/dejavu/"
for n, f in (("DV", "DejaVuSans.ttf"), ("DVB", "DejaVuSans-Bold.ttf"), ("DVI", "DejaVuSans-Oblique.ttf"), ("DVC", "DejaVuSansCondensed.ttf"), ("DVCB", "DejaVuSansCondensed-Bold.ttf")):
    pdfmetrics.registerFont(TTFont(n, F + f))
registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVB")
AC = colors.HexColor("#6b3fa0"); AC_L = colors.HexColor("#EFE8F7"); INK = colors.HexColor("#1f1f1f"); MUTED = colors.HexColor("#6b6b6b"); LINE = colors.HexColor("#d9d9d9")
HL = colors.HexColor("#E4D8F2"); RED = colors.HexColor("#b83232")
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


t = json.load(open(f"{D}/t.json")); an = json.load(open(f"{S}/report/analysis.json"))
rows = json.load(open(f"{D}/rows.json")); sosm = {x["m"]: x for x in t["sos"]["matches"]}
def on_page(c, doc):
    c.saveState(); c.setFont("DV", 7.5); c.setFillColor(MUTED)
    c.drawString(2.2 * cm, 1.3 * cm, "USO INTERNO 30311 · Análisis de 23758 LamBot · MXTLQ → Guadalajara (MXGUQ) · 2-dic-2026"); c.drawRightString(letter[0] - 2.2 * cm, 1.3 * cm, str(doc.page))
    c.setStrokeColor(AC); c.setLineWidth(1.2); c.line(2.2 * cm, letter[1] - 1.5 * cm, letter[0] - 2.2 * cm, letter[1] - 1.5 * cm); c.restoreState()
def on_cover(c, doc):
    c.saveState(); c.setFillColor(AC); c.rect(0, letter[1] - 0.9 * cm, letter[0], 0.9 * cm, stroke=0, fill=1); c.restoreState()
doc = BaseDocTemplate(OUTPDF, pagesize=letter, leftMargin=2.2 * cm, rightMargin=2.2 * cm, topMargin=2.1 * cm, bottomMargin=2 * cm,
                      title="Análisis de 23758 LamBot (uso interno 30311)", author="FTC 30311 Iron Lion · PRIDE", subject="MXTLQ → MXGUQ")
fr = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height)
doc.addPageTemplates([PageTemplate("cover", [fr], onPage=on_cover), PageTemplate("body", [fr], onPage=on_page)])

me, us, R, UR, WT, B = t["me"], t["us"], t["mxRank"], t["usRank"], t["worldTop"], t["bench"]
sq, sp, po, sim = t["splitQ"], t["splitP"], t["playoffOver"], t["sim"]; sk = list(sim); n = t["nMX"]; ss = t["sos"]["summary"]
TL, TU = "23758", "30311"
E = []
# ── cover
E += [Spacer(1, 2.4 * cm), P("BIOBUZZ 2026-27 · ANÁLISIS DE RIVAL / ALIADO · USO INTERNO", "subtitle"), Spacer(1, 4), P("23758 LamBot", "title"),
      P("ITESM · San Luis Potosí · 4.ª temporada · MXTLQ (CDMX, 27–28 nov) → Guadalajara (MXGUQ, 11–12 dic)", "subtitle"), Spacer(1, 16),
      kpis([("9.º / 27", "lugar en qualys de MXTLQ<br/>(RS 2.33, 4-2)"), ("Ganadores", "1.ª selección de la alianza 5<br/>4-0 en playoffs · Innovate"),
            (f1(me["np"]), f"npOPR en qualys<br/>{R['np']}.º de {n} en México"), (fp(100 * me["leave"]), f"LEAVE<br/>{R['leave']}.º de {n} en México"),
            ("109", "puntos por partido de su<br/>alianza en playoffs")]),
      Spacer(1, 16),
      callout("<b>En una frase:</b> en qualys es un robot casi idéntico al nuestro (npOPR 30 contra 33, 1 TIP por partido, sin TIP en autónomo), "
              "pero en playoffs su alianza jugó 38 puntos por encima de lo que predecía su OPR, y ganó el evento sin perder. "
              "Hay que prepararse para enfrentar (o elegir) a la versión de playoffs, no a la de qualys."),
      Spacer(1, 14), P("Para quién es", "h2"),
      P("Documento interno de 30311 para conocer a LamBot antes de Guadalajara: cómo juega, dónde es fuerte y débil, cómo se compara con nuestro robot "
        "y qué hacer si nos toca enfrentarlo, tenerlo de aliado o elegirlo en la selección. No se comparte con otros equipos."),
      P("Fuentes: API oficial de FIRST (partidos, desglose de puntos, ranking, alianzas y premios de 2023 a 2026) y los modelos del documento maestro de 30311 "
        "(npOPR por componentes, simulación de Guadalajara). No hay scouting propio de MXTLQ: lo que se ve en cancha queda como pendiente (§8).", "small"),
      NextPageTemplate("body"), PageBreak()]

# ── 1. summary
E += [P("1. Resumen para 30311", "h1")]
E += numbered([
    f"<b>En qualys, un gemelo de nuestro robot.</b> npOPR {f1(me['np'])} ({R['np']}.º de {n} en México; nosotros {f1(us['np'])}, {UR['np']}.º), "
    f"{f2(me['tips'])} TIPS por partido (nosotros {f2(us['tips'])}). Su autónomo no hace TIP: 0 en 6 qualys; vale solo su LEAVE y PARK.",
    f"<b>En playoffs fueron otro equipo.</b> Con 23660 TecDroid Ilios (el robot n.º 1 de MXTLQ, npOPR {f1(po['capNp'])}) promediaron <b>{sp['np']:.0f} puntos y "
    f"{sp['atips'] + sp['ttips']:.1f} TIPS</b> por partido y ganaron 4-0 (máximo 127). Eso es {po['lam']:.0f} puntos por encima de la suma de sus OPR; "
    f"las demás alianzas de playoffs de MXTLQ quedaron en {po['others']:+.0f}. Algo mejoró durante el evento.",
    f"<b>Fuerte en LEAVE, débil en el PARK final.</b> LEAVE {fp(100*sq['L'])} ({R['leave']}.º de {n}); PARK final solo {fp(100*sq['PE'])} ({R['parkE']}.º de {n}) "
    f"y PARK en auto {fp(100*sq['PA'])}. Por eso su alianza sacó SWARM solo en 2 de 6 qualys. En playoffs subió: LEAVE y PARK en auto 4/4, PARK final 3/4.",
    f"<b>Un partido roto.</b> En Q16 su alianza hizo 18 puntos, 0 TIPS, y su robot no hizo LEAVE ni PARK en auto: parece falla del robot. "
    f"Sin Q16 su npOPR sube a {f1(t['npNoQ16'])}.",
    f"<b>Su 9.º lugar fue algo de mala suerte.</b> Con su calendario se esperaba RS {f2(ss['expRS'])}; sacó {f2(ss['actualRS'])}. "
    f"Perdieron Q9 y Q16 siendo ligeros favoritos. Su robot era el {ss['npRank']}.º de 27 por npOPR.",
    "<b>Equipo con oficio.</b> 4.ª temporada, premio de jueces en cada una (Design ×2, Control, Innovate ×2), capitanes dos veces en 2024 y finalistas en Guadalajara 2025. "
    "En el Nacional nunca pasaron de la mitad (41/45, 35/51, 25/52).",
    "<b>Ya nos conocemos.</b> En la final de Guadalajara 2025 (MXSTQ), nuestra alianza con 16255 les ganó 145–56. 16255 Minerva Warriors vuelve a estar inscrito.",
    f"<b>En Guadalajara son rival directo por el top 4 si llegan con su nivel de playoffs.</b> Simulación: top 4 de LamBot {sim[sk[0]]['23758']['top4']:.0f} % "
    f"si juega como en qualys, {sim[sk[1]]['23758']['top4']:.0f} % si juega como en playoffs (mediana 3.º). Como aliado de playoffs, ese LamBot vale lo mismo que 37669 o 16255 (§7).",
])
E += [Spacer(1, 4), callout("<b>Probablemente ya clasificados al Nacional.</b> Ganaron MXTLQ, y en FIRST México la alianza ganadora de un regional normalmente obtiene pase. "
                            "<b>Hay que confirmarlo con el reglamento de avance de esta temporada.</b> Si es así: (1) pueden ir a Guadalajara a probar cosas y arriesgar más; "
                            "(2) si el pase de un equipo ya clasificado baja al siguiente, como en temporadas anteriores, <b>ganar junto con ellos nos deja el pase a nosotros</b>.")]
E += [PageBreak()]

# ── 2. who they are
E += [P("2. Quiénes son: historial 2023–2026", "h1"), img(f"{D}/l4_history.png", 16.5),
      P("Percentil de ranking de qualys por evento (100 = 1.º). Etiqueta: lugar / equipos y su rol o premio.", "small")]
H = t["history"]
E += [table([["Temporada", "Evento", "Lugar", "Rol en playoffs / premio"]] +
            [[h["season"] + "-" + str(int(h["season"]) + 1)[2:], h["code"], f"{h['rank']} / {h['n']}", h["tag"] or "—"] for h in H],
            [2.6, 2.6, 2.4, 9.6], hl=(len(H),))]
E += bullets([
    "<b>Patrón:</b> en regionales suelen quedar a mitad de tabla en qualys (8.º–16.º) pero casi siempre terminan en una alianza de playoffs. En 2024 fueron capitanes dos veces (3.º y 4.º).",
    "<b>Premios de jueces cada temporada:</b> Design (2023, 2025), Control (2024), Innovate (2025 y ahora 2026). Son competencia directa en premios de ingeniería en Guadalajara.",
    "<b>Cruces con 30311:</b> Guadalajara 2025 (MXSTQ): juntos en Q9 (perdimos 85–88), en contra en Q19 (ganamos 66–30) y en la final (ganamos 145–56, con 16255). "
    "También coincidimos en el Nacional 2025-26 (nosotros 5.º, ellos 25.º), sin partidos entre nosotros.",
])
E += [PageBreak()]

# ── 3. MXTLQ match by match
E += [P("3. MXTLQ partido a partido", "h1"), img(f"{D}/l1_matches.png", 17.2)]
hdr = [["Partido", "Res.", "Puntaje sin fouls", "TIPS a+t / rival", "Su L / PA / PE", "Aliado (npOPR)", "SWARM", "RP", "Fouls de la alianza"]]
body = []
for r in rows:
    if r["level"] == "Q":
        rp = (3 if r["res"] == "W" else 1 if r["res"] == "T" else 0) + r["swarm"] + r["p1"] + r["p2"]; ally = f"{r['partner']} ({sosm[r['num']]['NPp']:.0f})"; name = f"Q{r['num']}"
    else:
        rp = "—"; ally = f"{r['partner']} ({po['capNp']:.0f})"; name = f"Playoff {r['series']}"
    fl = (f"{r['maj']} mayor " if r["maj"] else "") + (f"{r['mino']} menor" if r["mino"] else "") or "—"
    body.append([name, r["res"], f"{r['np']}–{r['onp']}", f"{r['atips']}+{r['ttips']} / {r['oatips'] + r['ottips']}", f"{mk(r['L'])} / {mk(r['PA'])} / {mk(r['PE'])}",
                 ally, mk(r["swarm"]), str(rp), fl])
E += [table(hdr + body, [1.7, 0.9, 2.0, 2.0, 2.0, 2.4, 1.3, 0.9, 2.6], hl=(3,))]
E += [Spacer(1, 4), P("L = LEAVE, PA = PARK en auto, PE = PARK final, del robot de 23758 (exactos por estación en la API). En playoffs no hay RP; el SWARM se muestra como referencia. "
                      "Q16 resaltado: posible falla del robot.", "small")]
E += bullets([
    f"<b>Qualys:</b> 4-2, RS 2.33, 9.º. Sus aliados fueron débiles (npOPR medio {ss['partnerNp']:.0f}; el promedio del evento es 22) y sus rivales, algo fuertes ({ss['oppNp']:.0f} por alianza).",
    "<b>Selección:</b> 23660 TecDroid Ilios (5.º, el robot n.º 1 del evento por npOPR) los eligió primero. Era una pareja complementaria: 23660 hacía el TIP en autónomo (5 de 7 qualys) y LamBot aportaba LEAVE y TIPS en teleop.",
    "<b>Playoffs:</b> ganaron los 4 partidos: 86–50, 127–59, 106–61 y 118–80. TIPS de la alianza: 3, 5, 4 y 4. POLLINATOR 1 en 3 de 4. Sin un solo foul.",
])
E += [PageBreak()]

# ── 4. robot profile
E += [P("4. Su robot, por componentes", "h1"), img(f"{D}/l2_bench.png", 15.6),
      P(f"Qualys, por robot. México = 57 robots de MXMOQ y MXTLQ. En el mundo, su npOPR está en el top {WT['np']:.0f} % y sus TIPS en el top {WT['tips']:.0f} %.", "small"),
      img(f"{D}/l3_rel.png", 14.2)]
E += [P("Autónomo", "h2")] + bullets([
    f"<b>Sin TIP en autónomo en qualys</b> (0 de 6; {R['atips']}.º de {n} en México). Su OPR de auto es {f1(me['auto'])} puntos: solo LEAVE y algún PARK.",
    "En playoffs su alianza hizo TIP en auto en 3 de 4 partidos, pero lo más probable es que fuera de 23660, que lo hizo en 5 de 7 qualys.",
    f"<b>LEAVE muy confiable</b> ({fp(100*sq['L'])}; 4/4 en playoffs): no tienen el problema de la pared que tuvimos nosotros. El PARK en auto, en cambio, salió la mitad de las veces.",
])
E += [P("TeleOp", "h2")] + bullets([
    f"<b>TIPS:</b> su alianza hizo {sq['ttips']:.1f} TIPS en teleop por partido en qualys, con aliados débiles; el OPR le asigna {f2(me['tips'])} por partido.",
    f"<b>En playoffs:</b> {sp['ttips']:.2f} TIPS en teleop por partido. Si 23660 rindió como en qualys (~0.9 en teleop), LamBot habría aportado <b>~2.3 por partido</b>. "
    "No se puede separar con la API; es la mejor estimación.",
    f"<b>PARK final: su punto débil</b> ({fp(100*sq['PE'])} en qualys, {R['parkE']}.º de {n}). Mejoró en playoffs (3/4), probablemente por coordinación con 23660.",
    "<b>Fouls:</b> sus alianzas cometieron 2 mayores en 6 qualys (Q1 y Q25) y ninguno en playoffs. La API no dice si fueron de LamBot o del aliado.",
])
E += [callout(f"<b>Qué tan fuerte llegan:</b> su npOPR de qualys es {f1(me['np'])} ({f1(t['npNoQ16'])} sin Q16). Si los +{po['lam']:.0f} puntos de playoffs se reparten "
              f"a la mitad con 23660, LamBot jugó a nivel de npOPR ~{me['np'] + po['lam']/2:.0f}; si fueron todos suyos, ~{me['np'] + po['lam']:.0f}. "
              "Para las simulaciones usamos <b>48</b> como «nivel playoffs», más dos semanas de mejoras que no vemos.")]
E += [CondPageBreak(9 * cm)]

# ── 5. schedule
E += [P("5. Su calendario en MXTLQ", "h1"),
      P(f"Mismo método que usamos para MXMOQ: fuerza de cada robot sin contar el partido que se evalúa (OPR «dejando uno fuera») y modelo normal de victoria "
        f"con σ = {t['sigma']:.0f} ajustado con los resultados del evento.")]
hdr = [["Partido", "Aliado (npOPR)", "Rivales (npOPR)", "LamBot (npOPR)", "P(ganar)", "RP esperados", "RP reales"]]
body = [[f"Q{x['m']}", f"{x['partner']} ({x['NPp']:.0f})", f"{x['opp'][0]} ({x['NPo'][0]:.0f}) + {x['opp'][1]} ({x['NPo'][1]:.0f})", f"{x['NPme']:.0f}",
         fp(100 * x["pw"]), f2(x["erp"]), str(x["rp"])] for x in t["sos"]["matches"]]
E += [table(hdr + body, [1.5, 2.8, 4.6, 2.2, 1.8, 2.2, 1.8])]
E += bullets([
    f"<b>RS esperado {f2(ss['expRS'])}, real {f2(ss['actualRS'])}</b>: les fue {ss['expRS'] - ss['actualRS']:.2f} RP por partido peor de lo esperado. Lo explican Q9 y Q16.",
    f"<b>Su calendario fue promedio</b> ({ss['schedEaseRank']}.º de 27 en facilidad). Con un calendario neutral, el modelo los ponía {ss['neutralRank']}.º.",
    "<b>Lectura:</b> en qualys valen lo que mostraron o un poco más.",
])
E += [Spacer(1, 10)]

# ── 6. head to head
E += [P("6. Cara a cara con 30311", "h1"),
      P("Qualys de esta temporada, por robot. «Lugar» = entre los 57 robots de México.")]
def who(a, b, hi=True): return TL if (a > b) == hi and a != b else (TU if a != b else "empate")
rows6 = [["Métrica", "23758 LamBot", "30311 Iron Lion", "Ventaja"],
         ["npOPR", f"{f1(me['np'])} ({R['np']}.º)", f"{f1(us['np'])} ({UR['np']}.º)", "30311, por poco"],
         ["TIPS por partido", f"{f2(me['tips'])} ({R['tips']}.º)", f"{f2(us['tips'])} ({UR['tips']}.º)", "empate"],
         ["TIP en autónomo", f"{max(0, me['atips']):.2f} ({R['atips']}.º)", f"{f2(us['atips'])} ({UR['atips']}.º)", "30311"],
         ["LEAVE", f"{fp(100*me['leave'])} ({R['leave']}.º)", f"{fp(100*us['leave'])} ({UR['leave']}.º)", "<b>LamBot</b>"],
         ["PARK en auto", f"{fp(100*me['parkA'])} ({R['parkA']}.º)", f"{fp(100*us['parkA'])} ({UR['parkA']}.º)", "30311"],
         ["PARK final", f"{fp(100*me['parkE'])} ({R['parkE']}.º)", f"{fp(100*us['parkE'])} ({UR['parkE']}.º)", "<b>30311</b>"],
         ["Pts LEAVE + PARK", f"{f1(me['lpPts'])} ({R['lpPts']}.º)", f"{f1(us['lpPts'])} ({UR['lpPts']}.º)", "30311"],
         ["Playoffs 2026", "Ganadores, 4-0, 109 pts por partido", "No elegidos (13.º)", "<b>LamBot</b>"],
         ["Historial (z, tabla de PRIDE)", "0.06", "0.61", "30311"],
         ["Premios 2026", "Innovate", "Think", "—"]]
E += [table(rows6, [4.4, 4.6, 4.6, 3.6])]
E += bullets([
    "<b>Sus fortalezas son nuestros huecos y al revés.</b> Ellos tienen el LEAVE que nos faltó (5.º de México contra nuestro 29.º); nosotros tenemos el PARK final y el TIP en autónomo que a ellos les faltan.",
    "<b>La gran diferencia está en playoffs</b>, no en el robot: ellos ya demostraron que suben de nivel con un buen aliado. Nosotros todavía no hemos jugado playoffs esta temporada.",
    "<b>Si arreglamos el park (x ≈ 14 in) y los reinicios del TeleOp</b>, los superamos en LEAVE + PARK y en auto; en TIPS de teleop, asumir que estarán en ~2.",
])
E += [PageBreak()]

# ── 7. Guadalajara
E += [P("7. Guadalajara: escenarios con LamBot", "h1"), img(f"{D}/l5_sim.png", 17.2)]
hdr = [["Escenario", "LamBot: lugar mediano", "LamBot: top 4", "30311: top 4", "Ambos en top 4"]]
body = [[k, str(v["23758"]["p50"]) + ".º", fp(v["23758"]["top4"]), fp(v["30311"]["top4"]), fp(v["both4"])] for k, v in sim.items()]
E += [table(hdr + body, [7.4, 2.8, 2.2, 2.2, 2.6])]
E += [P("5,000 simulaciones de 6 qualys con los 23 inscritos (mismo modelo del documento maestro). «Como en playoffs» = npOPR 48, 1.9 TIPS, LEAVE 100 %, PARK final 80 %. "
        "30311 B = LEAVE + PARK arreglados con 1 TIP; D = B con 2 TIPS. Es un modelo: sirve para comparar escenarios.", "small")]
E += bullets([
    "<b>Nuestro top 4 casi no depende de ellos</b> (47 % → 44 % en B): el ranking lo decide sobre todo nuestro propio RP. Pero si llegan fuertes, ocupan uno de los 4 lugares de capitán.",
])
E += [P("Si nos toca en contra (qualys)", "h2")] + bullets([
    "<b>Ganar el autónomo:</b> su alianza no tiene TIP en auto salvo que lo traiga el aliado. Nuestro TIP en auto con la precarga vale ~20 puntos y el desempate del partido.",
    "<b>Su SWARM es frágil</b> (PARK final 50 %, SWARM 2/6 en qualys). Si nosotros llevamos 13 puntos de LEAVE + PARK, el RP de SWARM lo tenemos nosotros y ellos probablemente no.",
    "<b>Empates en TIPS:</b> los decide LEAVE + PARK; ahí con el park arreglado les ganamos.",
])
E += [P("Si nos toca de aliado (qualys)", "h2")] + bullets([
    "<b>Repartir así:</b> ellos el LEAVE (lo hacen 83 %); pedirles explícitamente el PARK final con tiempo (su punto débil). Nosotros, TIP en auto + LEAVE + PARK en auto.",
    "Con nuestros 13 puntos + su LEAVE (3), el SWARM sale aunque fallen su PARK final.",
])
P_ = t["pairs"]
E += [P("Si somos capitanes: valor como pick", "h2"),
      table([["Pick", "npOPR de la alianza (30311 en B)", "(30311 en D)", "Comentario"],
             ["37669 Novotronics", f1(P_["37669"]["B"]), f1(P_["37669"]["D"]), "El más seguro con datos de esta temporada"],
             ["16255 Minerva Warriors", f1(P_["16255"]["B"]), f1(P_["16255"]["D"]), "Solo historial (±14): scoutear en vivo"],
             ["23758 LamBot (nivel playoffs)", f1(P_["LamBot (nivel playoffs)"]["B"]), f1(P_["LamBot (nivel playoffs)"]["D"]), "Si en qualys muestran ~2 TIPS en teleop"],
             ["23758 LamBot (nivel qualys)", f1(P_["23758"]["B"]), f1(P_["23758"]["D"]), "Si llegan como en qualys de MXTLQ"],
             ["30813 ThundeRoar", f1(P_["30813"]["B"]), f1(P_["30813"]["D"]), "Respaldo"]], [4.6, 3.6, 2.4, 6.6], hl=(3,)),
      Spacer(1, 4)]
E += bullets([
    "<b>Criterio:</b> primero TIPS; después LEAVE + PARK exactos. En playoffs ya no hay SWARM, pero LEAVE + PARK deciden los empates en TIPS.",
    "<b>Por qué LamBot es atractivo:</b> complementa justo lo que nos falla (LEAVE), trae experiencia de playoffs ganados, y en playoffs no cometió fouls.",
    "<b>Decisión en vivo:</b> si en sus qualys de Guadalajara promedian ≥ 2 TIPS por alianza con aliados normales, ponerlos a la par de 37669. Si se parecen a sus qualys de MXTLQ, 37669 primero.",
])
E += [P("Si ellos son capitanes y nos eligen", "h2")] + bullets([
    "<b>Aceptar.</b> Es la combinación más complementaria del evento: nuestro TIP en auto y PARK final con su LEAVE y sus TIPS de playoffs. "
    "En FPEMX aprendimos que ser seed top 4 o ser pickeable de un capitán fuerte vale más que capitanear una alianza débil.",
    "Si ya están clasificados al Nacional y el pase baja al siguiente, ganar con ellos nos beneficia directamente (confirmar el reglamento, §1).",
])
E += [CondPageBreak(9 * cm)]

# ── 8. scouting checklist
E += [P("8. Qué observar en Guadalajara (scouting en vivo)", "h1"),
      P("Dos semanas después de MXTLQ, lo más probable es que hayan mejorado. Esto es lo que la API no puede contestar y hay que ver en cancha o en sus partidos de práctica:")]
E += numbered([
    "<b>¿Ya intentan TIP en autónomo?</b> Es lo único que les faltaba en qualys. Si lo traen, suben un escalón.",
    "<b>PARK final:</b> ¿a qué segundo empiezan a estacionarse? ¿Llegan siempre? Es su debilidad medida (50 %).",
    "<b>TIPS en teleop:</b> contar TIPS por partido y tiempo de ciclo. El umbral para tratarlos como «nivel playoffs» es ~2 por partido del robot.",
    "<b>Desde dónde tiran y cómo recogen:</b> si compiten por las mismas zonas que nosotros, como aliados hay que repartir el campo.",
    "<b>Fiabilidad:</b> ¿algún partido muerto como Q16? Preguntar en el pit qué pasó ahí.",
    "<b>Fouls:</b> sus alianzas tuvieron 2 mayores en qualys. Ver si fueron de ellos (contacto, piezas de más).",
    "<b>Cambios en el robot</b> respecto a MXTLQ (fotos en el pit, preguntar).",
    "<b>Su prioridad en el evento:</b> si ya tienen pase al Nacional, ¿vienen a ganar o a probar? Eso cambia cómo eligen o aceptan alianzas.",
])
E += [Spacer(1, 6), callout("Registrar todo en el scouting de PRIDE (Match y Super): así el pool del evento y la pestaña de picklist ya traen a LamBot evaluado para la selección del sábado.")]
E += [Spacer(1, 10), P("Metodología", "h2")]
E += bullets([
    "<b>npOPR por componentes:</b> mínimos cuadrados con regularización ridge (λ = 1) sobre los partidos de qualys, puntaje sin fouls. Los LEAVE y PARK son exactos por robot (API, por estación).",
    "<b>Calendario:</b> OPR dejando fuera el partido evaluado, P(ganar) = Φ(Δ/σ), RP esperados con SWARM exacto y POLLINATOR Poisson.",
    "<b>Simulación de Guadalajara:</b> la del documento maestro (23 inscritos; equipos sin datos de 2026 estimados con su historial). Los porcentajes son de modelo.",
    "<b>Límites:</b> 6 qualys y 4 playoffs; los TIPS y los fouls son por alianza, así que su reparto entre robots es una estimación.",
])
doc.build(E)
