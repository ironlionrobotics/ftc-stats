# Plan: análisis profundo dentro de PRIDE (sin depender de un LLM)

> 2-dic-2026 · Propuesta, no decidida. Origen: los análisis hechos a mano del 1 al 2 de diciembre
> (documento maestro MXGUQ, anexo México contra mundo, reportes de 37413 y 23758, factor práctica→partido).
> Todos salieron de scripts sueltos (`docs/research/2026-12-01-scripts/`), no de la app.
> Objetivo: que cualquier equipo con sesión iniciada pueda pedir ese mismo análisis
> de su equipo o de otro, en segundos y sin un analista.

## 1. Qué hicimos a mano y qué tiene ya la app

| # | Análisis (a mano, 1–2 dic) | Script | En la app hoy | Falta |
|---|---|---|---|---|
| A | Pulso de temporada: tendencia semanal, % de victoria por diferencia de TIPS, tasas de RP | `season-update.ts` | No | Dataset de toda la temporada |
| B | México contra mundo: percentiles por componente, semanas de atraso | `mxworld.py` | No | Dataset de temporada + tabla por robot y evento |
| C | Perfil por robot: npOPR, TIPS, TIPS en auto, LEAVE/PARK exactos por estación, "los 3 juntos" | `mx-export.ts` | Parcial: OPR por evento (`aggregation.ts`, `component-opr.ts`); `team-season-analysis.ts` usa promedio de alianza, no OPR | Componentes BIOBUZZ, L/PA/PE exactos, lugar en región y mundo |
| D | Partido a partido con fuerza de aliado y rivales | `sos.py`, `rows.py` | Parcial: lista de partidos sin fuerzas | Unir partido + modelo de fuerza |
| E | Fuerza de calendario: OPR dejando uno fuera, σ ajustada, RP esperado contra real, "facilidad" | `sos.py` | No | Módulo nuevo; reusa `win-probability.ts` y `rp-counts.ts` |
| F | Contrafactuales: "con tu LEAVE en Q33 había SWARM", "el foul de Q39 te costó el partido" | a mano | No | Reglas por temporada en `season-rules.ts` |
| G | Simulación de un evento futuro con escenarios y barrido ("qué npOPR necesito para top 2") | `analysis.py`, `sweep.py` | Parcial: `live-projection.ts` simula qualys **en curso** con punto de partida (#117) | Modo pre-evento, escenarios editables, barrido |
| H | P(SWARM) según lo que aporta tu robot, con aliados reales de la región | `analysis.py` | Parcial: `rp-counts.ts` | Distribución empírica por región |
| I | Sobre-rendimiento en playoffs (+38 contra +3 de los demás) | `team23758.py` | No | Barato con C + D |
| J | Historial multi-temporada: lugar, rol en alianza, premios, cruces con mi equipo | `team23758.py` | Parcial: `/team/[n]` muestra la temporada actual y premios | Temporadas previas, rol en alianza, cruces |
| K | Factor taller→partido (salidas, ciclos, TIPS por salida) | sesión Biobuzz + logs | Parcial: `/workshop` (`practice_runs`), `/robot` (logs privados) | Cruce de práctica, logs y partido oficial |
| L | Valor de pareja para la selección (suma de npOPR, complementariedad de L+P) | a mano | Parcial: Oracle greedy, picklist | Complementariedad y escenarios de nivel |
| M | Documento PDF entregable | reportlab | Parcial: Briefing imprimible (CSS @print) | Reporte imprimible largo |

**Conclusión:** el 70 % de las matemáticas ya existe en `lib/` (OPR, modelo de victoria,
SWARM exacto, Monte Carlo, punto de partida). Lo que falta es (1) **un dataset de toda la temporada**
y (2) **módulos de análisis puros que lo consuman**, más las pantallas.

## 2. Principios

1. **Los números los calcula el motor determinista, siempre.** Funciones puras en `lib/analysis/`, con tests y
   el mismo resultado en servidor, navegador y offline. Ningún número sale de un LLM.
2. **El LLM, si se usa, solo redacta sobre lo calculado** (§7). Si se apaga, el producto pierde la prosa, no el análisis.
3. **Calcular una vez, leer muchas.** Lo que es de toda la temporada (benchmarks, tabla por robot) se precalcula
   con un cron. Lo que depende de escenarios (simulaciones) corre en el navegador, en un Web Worker.
4. **La privacidad sigue la regla actual:** los datos públicos de FIRST son para cualquiera con sesión. El scouting,
   los logs y la práctica son solo del propio equipo. Un reporte sobre otro equipo nunca mezcla datos privados de un tercero.
5. **Cada cifra trae su "por qué":** método, tamaño de muestra e intervalo. Lo hicimos en los PDF y evitó errores
   (los fouls son por alianza, el OPR de 6 partidos tiene ±0.5 TIPS).

## 3. Datos: el dataset de temporada

**Problema:** hoy la app trae los datos evento por evento, cuando alguien abre la página. Los análisis B, A y G
necesitan **todos** los eventos de la temporada (al 1-dic: 416 eventos, 18,356 filas de alianza-partido).

**Propuesta:**

- **Cron incremental** con el patrón que ya existe (`app/api/cron/live`: Cloud Scheduler + `X-Cron-Secret`):
  `app/api/cron/season` cada 6 h en temporada.
  - Lista los eventos de la temporada y solo descarga los que tienen partidos nuevos
    (un evento terminado no cambia; ya tenemos la regla de TTL de 30 días).
  - Es lo mismo que `scripts/biobuzz-season-pull.ts`, movido a `lib/` y hecho incremental.
- **Almacenamiento:**
  - **Crudo:** Cloud Storage, `season/{season}/events/{code}.json.gz`. Firestore no sirve: tiene 1 MiB por documento.
  - **Derivado, en Firestore** (consultable y pequeño):
    - `robot_event_stats/{season}_{event}_{team}`: npOPR, tipsOPR, autoTipsOPR, autoOPR, tasas L/PA/PE exactas,
      full13, fouls de alianza, n, región, semana. ~1 KB × ~9,000 robot-eventos.
    - `benchmarks/{season}_{scope}`: percentiles por componente para mundo, región y semana.
      Es lo que hoy calcula `mxworld.py`.
    - `season_pulse/{season}`: tendencia semanal, % de victoria por diferencia de TIPS y tasas de RP (análisis A).
- **El cálculo derivado es una función pura** `buildSeasonDerived(events) → {robotStats, benchmarks, pulse}`,
  testeada con fixtures. Así el cron solo hace E/S.
- **Licencia de la API de FIRST:** uso no comercial y con caché (ya es nuestra política, ver memoria
  "Apertura y monetización"). El cron baja muchas menos peticiones que el script actual, porque es incremental.
- **Roster de eventos futuros:** la API publica los equipos de un evento tarde.
  - ma-assist.com los tiene antes, pero hacerle scraping a un tercero es frágil.
  - **Recomendación:** que un superadmin pegue el roster en `/admin` (texto `número<TAB>nombre`) y la API lo reemplace en cuanto lo publique.

## 4. Motor de análisis (`lib/analysis/`, puro, con tests)

| Módulo | Qué hace | Base existente |
|---|---|---|
| `robot-profile.ts` | Perfil por robot en un evento y en la temporada: componentes, L/PA/PE exactos, lugar en región y mundo, percentiles | `component-opr.ts`, `score-breakdown.ts` |
| `match-context.ts` | Partido a partido: aliado/rivales con su fuerza "dejando uno fuera", P(ganar), RP esperado contra real | `win-probability.ts`, `rp-counts.ts` |
| `schedule-strength.ts` | Facilidad del calendario, RS esperado, "robot promedio en tu calendario", suerte | port de `sos.py` |
| `counterfactuals.ts` | Por partido: RP perdidos por LEAVE/PARK propio, por fouls de la alianza, por empate en TIPS; ranking contrafactual | `season-rules.ts` (umbral SWARM, RP) |
| `event-forecast.ts` | Simulación **pre-evento y en vivo** con escenarios: sobrescribir la fuerza, los TIPS y las tasas L/P de cualquier robot; barrido de un parámetro | generalizar `live-projection.ts` (sin duplicarlo) + `starting-points.ts` |
| `swarm-odds.ts` | P(SWARM) según la aportación propia, con la distribución empírica de la región | `rp-counts.ts` |
| `playoff-delta.ts` | Rendimiento en playoffs contra lo que predecía su OPR, comparado con el resto del evento | nuevo, chico |
| `team-history.ts` | Temporadas previas: lugar y percentil, rol en alianza (capitán, pick, backup), premios, cruces con mi equipo | `ftc-api.ts` (añadir alianzas y premios por temporada, caché larga) |
| `pair-value.ts` | Valor de una pareja: suma de fuerzas, complementariedad de L+P y TIPS, P(ganar) contra alianzas probables | `alliance-utils.ts` |
| `practice-transfer.ts` | Factor taller→partido por componente (salidas, ciclo, TIPS por salida, park) | `practice-stats.ts`, `robot-logs/` |

Validación: cada módulo nuevo entra con tests y, donde hay predicción (forecast, schedule), con un **backtest**
contra eventos terminados, como hicimos con el Oracle (#94). El forecast pre-evento se califica con el
`prediction-ledger.ts` que ya existe.

**Costo de cómputo:** la simulación de Guadalajara (23 equipos, 6 rondas, 5,000 corridas) tarda ~2 s en Python.
En TS, dentro de un Web Worker, debe tardar menos y no le cuesta nada al servidor. Además funciona offline,
que es nuestro contrato (§ Offline-first). El barrido (12 puntos × 3,000) se puede hacer progresivo.

## 5. Pantallas

| Dónde | Qué | Corresponde a |
|---|---|---|
| `/team/[n]` → pestaña **Análisis** (con sesión) | Perfil por componentes con lugar en México y mundo, partido a partido con fuerzas, calendario/suerte, playoffs, historial y **cara a cara con mi equipo** | C, D, E, I, J |
| `/event/[code]` → **Pronóstico** (con sesión; antes y durante el evento) | Fuerza estimada por equipo, simulación con escenarios ("mi robot con LEAVE+PARK fiables", "+1 TIP"), barrido "qué npOPR necesito para top k", lugar esperado de cualquier equipo | G, H |
| **Hoy / Estrategia** (mi equipo) | Metas automáticas: "para top 2 en tu próximo evento: npOPR ~60 = 2.2 TIPS"; "qué te costó cada partido" (contrafactuales); P(SWARM) por tu aportación | F, G, H |
| `/season` **Temporada** (pública, es agregada) | Pulso de temporada, resumen semanal, listón, escalera de desarrollo y región contra mundo. Diseño completo en `docs/plan-vista-temporada.md` (fase 1b) | A, B |
| **Taller** | Factor taller→partido y meta de taller ("con tu conversión, 3 TIPS por corrida") | K |
| **Selección / Picklist** | Valor de pareja y escenarios de nivel (qualys contra playoffs) | L |
| `/report/team/[n]` imprimible | El "PDF" del equipo: CSS @print (como el Briefing), **dos modos**: *interno* (con mi scouting) y *para compartir* (solo datos públicos) | M |

Lo de compartir sale del caso 37413: les entregamos un reporte sin nada privado de 30311.
El modo "para compartir" lo garantiza en código (el componente no recibe datos privados), no por disciplina.

## 6. Acceso

| Quién | Ve |
|---|---|
| Anónimo | Lo de hoy (eventos, equipos, ranking, Oracle público) + pulso de temporada agregado |
| Con sesión, **sin equipo aprobado** | Pantalla de "registra o únete a tu equipo" (los análisis no se abren, para evitar abuso del cómputo y del cron) |
| **Miembro de equipo aprobado** (`callerWithTeam()`) | Todos los análisis deterministas de **cualquier** equipo y evento (son datos públicos de FIRST), con los datos privados de **su** equipo encima |
| `lead` / `admin` del equipo | Igual, más exportar el reporte "para compartir" y configurar metas del equipo |
| Lista de acceso al análisis con LLM (§7) | Además, narrativa y preguntas con LLM |
| Superadmin | Roster manual de eventos, estado del cron, presupuesto del LLM, lista de acceso |

Límites: `allowUser()` en las acciones que leen el dataset; los cálculos pesados corren en el cliente.

## 7. Capa de LLM opcional (análisis "premium")

**Importante: "premium" no puede ser de pago.** La licencia de la API de FIRST prohíbe el uso comercial
(decisión ya tomada: no se cobra). Premium = **acceso por invitación**, con presupuesto pagado por nosotros.

- **Para qué sí:**
  - Redactar el "en una frase" y el resumen de un reporte a partir del JSON del motor.
  - Contestar preguntas sobre un análisis ya calculado ("¿por qué LamBot es buen pick?").
  - Resumir las **notas libres** del scouting propio.
  - Traducir entre español e inglés.
- **Para qué no:**
  - Calcular, estimar o "completar" números.
  - Leer datos que el usuario no puede ver.
- **Anclaje verificable:** el LLM recibe solo el JSON del motor (lo que el usuario ya ve). Un validador
  determinista rechaza la respuesta si contiene una cifra que no está en el JSON (con tolerancia de redondeo)
  y regenera o cae al texto sin LLM. Así un error del modelo no llega al usuario como dato.
- **Control:**
  - Flag `aiAnalysis` en `app_config`, aparte del `aiAssistant` actual, con kill switch por env.
  - Lista de acceso `aiAnalysisAccess: {orgIds[], uids[]}` editable en `/admin`.
  - Presupuesto mensual por organización (tokens), contador en `server_counters`, cada uso en `admin_audit`.
  - Caché por (análisis, versión de datos, pregunta normalizada).
- **Proveedor:** hoy `app/actions/ai.ts` usa Gemini con sus guardas (auth, allow-list de modelo, rate limit,
  topes de entrada). Propongo una interfaz de proveedor (`lib/ai/provider.ts`) para elegir modelo sin tocar la
  lógica. El proveedor y el presupuesto son decisión de Héctor.

## 8. Fases sugeridas

**No arrancar antes de Guadalajara:** los 8 días son del robot. Empezar el 13-dic.

| Fase | Entrega | Valor | Esfuerzo aprox. |
|---|---|---|---|
| 1 | Cron + dataset de temporada + `robot-profile` + pestaña Análisis (perfil, partido a partido, lugar en México y mundo) | Responde "¿qué tan bueno es este robot y en qué?" para cualquier equipo | 2–3 sesiones |
| 2 | `event-forecast` pre-evento con escenarios y barrido + roster manual | Responde "¿qué necesito para top k?" (la pregunta del 1-dic) | 2 sesiones |
| 3 | `schedule-strength` + `counterfactuals` + `playoff-delta` + `team-history` / cara a cara | El análisis de rookies y de LamBot, automático | 2 sesiones |
| 4 | Reporte imprimible interno / para compartir | Reemplaza los PDF a mano | 1 sesión |
| 5 | `practice-transfer` (Taller + /robot + oficial) | Meta de taller realista | 1–2 sesiones |
| 6 | Capa de LLM por invitación | Narrativa y preguntas | 1–2 sesiones |

Cada fase pasa por plan mode (es arquitectura nueva), tests, revisor y backtest donde aplique.
Las decisiones van a `docs/memory/decisions.md`.

## 9. Decisiones pendientes de Héctor

1. ¿Los análisis de otros equipos requieren **equipo aprobado**, o basta con tener sesión? Recomiendo equipo aprobado.
2. Roster de eventos futuros: ¿pegado a mano en `/admin` (recomendado) o scraping de ma-assist?
3. Capa de LLM: proveedor, presupuesto mensual y quiénes entran en la primera lista.
4. ¿El reporte "para compartir" puede llevar la marca PRIDE / 30311, o sale neutro?
5. ✅ **Decidido 7-dic:** el pulso de temporada y la comparación región contra mundo son públicos; además, la Temporada es la portada para visitantes sin equipo seguido (ver `docs/plan-vista-temporada.md` §10).
