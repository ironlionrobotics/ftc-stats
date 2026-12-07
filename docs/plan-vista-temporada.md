# Plan: vista "Temporada" — estadística general y resumen semanal (propuesta, 7-dic-2026)

> Complementa `docs/plan-analisis-en-app.md` (§3 dataset, §5 pantalla "Temporada"). Aquí se diseña esa
> pantalla como **cara pública** de PRIDE: lo que cualquier equipo, rookie o veterano, viene a revisar cada semana.

## 1. Respuesta corta

**Sí se puede, y casi todo el trabajo pesado ya existe.**

- **Ya existe:**
  - **Los datos:** `scripts/biobuzz-season-pull.ts` baja la temporada completa en 30 MB, hoy 546 eventos y 66 regiones.
  - **Las métricas:** `season-update.ts` y `mxworld.py` calculan a mano lo que esta vista necesita: tendencia semanal, composición del puntaje, umbrales por robot, confiabilidad de LEAVE/PARK, qué decide partidos y región contra mundo.
- **Lo que falta:**
  1. El cron de temporada (fase 1 del plan de análisis).
  2. Una capa de **resúmenes automáticos sin LLM** (§6).
  3. La pantalla, con reglas de lenguaje para no expertos (§4).

**Hasta donde sabemos, nadie lo hace.** FTCScout y Control Scout muestran tablas y OPR. Ninguna da "qué pasó esta semana y qué significa para tu robot" en lenguaje llano y en español.

## 2. A quién le responde qué

| Quién | Su pregunta | Qué le damos |
|---|---|---|
| Rookie | "¿Qué tiene que hacer mi robot para competir?" | **Escalera de desarrollo** (§3.4) en unidades del juego |
| Veterano | "¿Cómo se mueve el nivel y dónde estoy yo?" | **El listón** y **tu equipo en el tiempo** (§3.2, §3.6) |
| Estratega / drive coach | "¿Qué decide los partidos?" | **Qué gana partidos** (§3.3) |
| Mentor / región | "¿Cómo va mi región contra el mundo?" | **Tu región** (§3.5) |

## 3. Contenido (de arriba hacia abajo, móvil primero)

```
┌──────────────────────────────────────────┐
│ Temporada BIOBUZZ · semana 49            │
│ Datos al dom 6-dic · 546 eventos · 66 reg│
│ [Mundo ▾] [México ▾] [Mi equipo]         │
├──────────────────────────────────────────┤
│ LA SEMANA EN 30 SEGUNDOS                 │
│ • El nivel se mantuvo: alianza típica    │
│   50 pts (igual que hace 2 semanas)      │
│ • Ser top 10 % ya pide 50 pts por robot  │
│   (+2.3 en una semana)                   │
│ • 39 % de alianzas voltea en auto…       │
├──────────────────────────────────────────┤
│ EL LISTÓN   (qué necesita UN robot)      │
│ Mitad de arriba  23 pts · 0.8 TIPS · 74 %│
│ Top 25 %         34 pts · 1.4 TIPS · 81 %│
│ Top 10 %         50 pts · 2.1 TIPS · 87 %│
├──────────────────────────────────────────┤
│ QUÉ GANA PARTIDOS                        │
│ +1 TIP sobre el rival → ganas 95 de 100  │
│ Empate en TIPS → LEAVE+PARK desempata    │
├──────────────────────────────────────────┤
│ CÓMO VA EVOLUCIONANDO  (gráfica semanal) │
├──────────────────────────────────────────┤
│ ESCALERA DE TU ROBOT  · TU REGIÓN · TÚ   │
└──────────────────────────────────────────┘
```

### 3.1 La semana en 30 segundos

De 3 a 5 hallazgos generados por reglas (§6), cada uno con su número, la comparación y un "¿por qué importa?".
Cada semana queda **congelada como boletín** con URL propia (`/season/2026/w49`), para poder enlazarla y compartirla.

### 3.2 El listón

Lo que necesita un robot para estar en la mitad de arriba, el top 25 % y el top 10 %, en **mundo y en tu región**.

- Se expresa en unidades del juego: puntos que aporta, TIPS por partido, % de LEAVE y % de PARK.
- Se muestra cuánto se movió en la semana.
- Mensaje clave, con datos reales: *30311 pasó del top 23.9 % al 26.6 % sin jugar*. El mundo mejora y quedarse quieto es bajar.
- Hay que mostrar "cuánto hay que mejorar por semana para no perder lugar".

### 3.3 Qué gana partidos

Las verdades estables de la temporada, con su tamaño de muestra. Al 6-dic:

| Hecho | Casos |
|---|---|
| +1 TIP sobre el rival gana el 95 % | 2,261 |
| +2 TIPS gana el 99.5 % | 2,065 |
| Con TIPS empatados, el que hizo más LEAVE+PARK gana el 68 % | — |
| Con un TIP en auto, POLLINATOR el 32 % (sin él, 2 %) | — |
| El 92 % de los SWARM fallados tuvo un robot sin LEAVE | — |
| Las faltas deciden el 3.6 % de los partidos | — |

Se actualiza solo y avisa cuando una "verdad" cambia de forma significativa.

### 3.4 Escalera de desarrollo del robot

Es la pieza para rookies: niveles de capacidad en orden de costo y beneficio. Para cada nivel:
- qué % de robots del mundo y de tu región ya lo tiene;
- cuánto sube la probabilidad de ganar y de cada RP.

Niveles:

1. LEAVE y PARK confiables (≥ 90 %).
2. 1 TIP por partido.
3. TIP en autónomo.
4. 2 o más TIPS por partido.
5. Ciclo y precisión de élite.

Es el análisis de esta semana con 30311, pero generalizado: arreglar el LEAVE y el PARK más que duplica la probabilidad de quedar top 4 (20 % → 46 %).
Cada temporada nueva solo cambian los niveles. Se definen en la definición del juego, junto a `score()`.

### 3.5 Tu región

- Tu región contra el mundo en el listón y en la composición del puntaje.
- "Tu región va N semanas atrás del mundo": la semana en que el mundo tenía el nivel actual de tu región.
- Los mejores robots de la región por componente.
- **Limitación real:** la mitad de las combinaciones región-semana tienen un solo evento (112 de 207), y México tiene 2 eventos. Por eso la región se muestra **acumulada y en ventana de 3 semanas**, nunca semana a semana suelta.

### 3.6 Tu equipo (equipo seguido, sin cuenta; cookie `pride_team`)

Un equipo juega un evento cada 2 a 4 semanas, así que su "semana" es **por evento**:
- trayectoria evento a evento;
- percentil en el tiempo (que también cambia sin jugar);
- la escalera marcada con dónde está;
- "el siguiente paso que más te mueve".

El detalle profundo (contrafactuales, calendario) sigue en la pestaña Análisis, con sesión, como dice el plan de análisis.

## 4. Reglas para que se entienda sin matemáticas

1. **Unidades del juego, no estadística.**
   - Decir "puntos que aporta tu robot", no "npOPR".
   - Decir "TIPS por partido", no "tipsOPR".
   - El término técnico va en un "¿cómo se calcula?" plegable.
2. **Percentiles como frecuencias:** "mejor que 7 de cada 10 robots", no "percentil 70".
3. **Un número, una comparación, una consecuencia.** Por ejemplo: "2.1 TIPS (+0.1 en la semana): con eso estás en el top 10 %".
4. **La confianza en palabras, con el n a la vista:**
   - **Sólido** (n grande y estable);
   - **Probable**;
   - **Poca data** (en gris, sin conclusiones).
5. **Revelado progresivo:** la tarjeta para rookies arriba, y "ver detalle" abre las distribuciones, los intervalos y el método.
6. **Gráficas sobrias:** líneas semanales con banda de rango típico y anotaciones de eventos clave ("semana 48: pocos eventos, no comparar").
7. **Bilingüe ES/EN** desde el inicio, con el patrón de i18n ya decidido. Las plantillas de §6 son claves + parámetros, no frases.

## 5. Confiabilidad: trampas que ya pisamos y cómo se evitan

| Trampa | Ejemplo real | Defensa |
|---|---|---|
| Composición de la semana | La semana 48 dio 59 pts porque hubo pocos eventos (Thanksgiving) | Mínimo de n por semana; marcar "semana atípica"; comparar en ventana móvil |
| Mezclar tipos de evento | Las reuniones de liga y los qualifiers juegan distinto | Filtro por tipo y referencias de qualifier por separado (el top 4 ya se calcula solo con qualifiers) |
| OPR con pocos partidos | Robots con 5–6 partidos | Ridge y contracción hacia la media, que ya usamos; no publicar percentil individual con n < 5 |
| Región dispersa | 1 evento por región-semana | Acumulado y ventana de 3 semanas (§3.5) |
| "Cambió" por ruido | El top 10 % subió 2.3: ¿es real? | Bootstrap por evento; solo se dice "subió" si el intervalo no cruza cero |
| Sesgo de supervivencia | Los playoffs solo tienen a los buenos | Playoffs como sección aparte, nunca mezclados con quals |
| Datos atrasados | Eventos que FIRST publica tarde | Sello visible: "Datos al dom 6-dic 23:00 · 546 eventos"; el boletín se cierra el martes |

Las "verdades" de §3.3 y los efectos de la escalera se **validan con el ledger de predicciones**: si dijimos "95 %", medimos que siga pasando.

## 6. Resúmenes automáticos sin LLM

**Catálogo de detectores** en `lib/analysis/season-insights.ts`, puro y con tests. Cada detector:

- calcula sus números a partir del derivado semanal;
- pasa una **prueba** (n mínimo y cambio fuera del ruido);
- tiene un **puntaje de relevancia** (tamaño del cambio × a cuántos equipos afecta × novedad);
- devuelve `{ key, params, confidence, scope }`, que el front traduce.

Detectores iniciales:

- cambio del nivel típico;
- movimiento del listón;
- nueva marca de temporada;
- región que sube más rápido que el mundo;
- componente en alza (por ejemplo, el TIP en auto pasó de 23 % a 39 % de las alianzas);
- "verdad" que cambia;
- tu equipo bajó o subió de percentil sin jugar;
- siguiente escalón para tu equipo;
- semana atípica.

La portada muestra los 3 a 5 de mayor puntaje. **El LLM opcional** (fase 6 del plan de análisis) solo podría redactar más bonito sobre estos mismos JSON y con el validador de números; la vista funciona completa sin él.

## 7. Datos y arquitectura

- **Fuente:** el cron de temporada de la fase 1 del plan de análisis (crudo en Cloud Storage, derivado en Firestore).
- **Derivado nuevo:**
  - `season_weekly/{season}_{week}_{scope}`, con `scope` = `world`, `country:MX` o `region:USMI`. Guarda el listón, la composición, las verdades, la escalera y los hallazgos.
  - Es un documento pequeño por combinación, y queda congelado al cerrar la semana.
- **Render:**
  - Server Component con ISR (revalidar al correr el cron).
  - Pública y sin sesión, porque son agregados.
  - Ligera para celular: una gráfica en lazy-load y el resto texto y tablas.
  - Caché offline con `CacheWriter` como las demás páginas.
- **Compartir:**
  - Imagen Open Graph del boletín (útil para WhatsApp y Discord de equipos).
  - Más adelante: suscripción por correo o Discord al boletín semanal.
- **Licencia de FIRST:** uso no comercial, con atribución de "datos: FIRST Tech Challenge Events API" en el pie.

## 8. Dónde vive en la navegación

- **Nueva vista `/season`**, alcanzable desde **Eventos** (pestaña "Temporada") y desde "Más".
- **Hoy:** tarjeta "Esta semana en FTC" con los 2 hallazgos principales y el escalón siguiente del equipo seguido.
- **Visitante sin equipo seguido:** Hoy hoy queda casi vacío; ahí conviene **mostrar la Temporada como portada**. Es la mejor carta de presentación de PRIDE.
- `/analytics` (Data Lab, Calibración) queda como herramienta avanzada.

## 9. Fases (se integra al plan de análisis)

| Fase | Entrega | Esfuerzo |
|---|---|---|
| 1 (ya planeada) | Cron + dataset de temporada | 2–3 sesiones |
| **1b (nueva)** | `season_weekly` mundo + país; listón, verdades, gráfica semanal y 5 detectores; `/season` pública; tarjeta en Hoy | 2 sesiones |
| 1c | Escalera de desarrollo + tu equipo + región con ventana de 3 semanas + boletín congelado y OG | 2 sesiones |
| 1d | Boletín por correo (doble confirmación, baja en un clic, envío del martes) | 1 sesión |
| Después | Canales extra (Discord, Instagram/Facebook, compartir por WhatsApp); más detectores; comparativa histórica entre temporadas (solo en percentiles, porque los OPR no son comparables entre temporadas) | — |

**Recomiendo 1b justo después del dataset y antes del resto del plan de análisis.** Es pública, sirve a todos los equipos y es la mejor razón para que un equipo nuevo entre a PRIDE. El resto (análisis por equipo con sesión) se apoya en los mismos datos.

## 10. Decisiones (Héctor, 7-dic-2026)

1. **Portada para visitantes sin equipo seguido: sí.** Hoy, sin equipo, muestra la Temporada.
2. **Ámbitos iniciales:** mundo, país y las regiones con 5 eventos o más.
3. **El boletín cierra el martes:** la semana ISO termina el domingo y FIRST publica con retraso.
4. **Difusión: correo por default.** Otros canales se agregan después con la misma pieza:
   - **Correo (v1):**
     - Suscripción con doble confirmación y baja en un clic en cada envío.
     - Pensada para mentores y adultos. Muchos alumnos son menores, así que no pedimos más dato que el correo y no lo usamos para nada más.
     - Proveedor transaccional (extensión "Trigger Email" de Firebase o similar). Se envía desde el cron del martes.
     - Lista en `newsletter_subscribers`, solo servidor por default-deny.
   - **Después, en este orden por costo y facilidad:**
     1. **Discord:** webhook a canales que el equipo o la región configuren; ya existe el patrón en `org_secrets`.
     2. **Instagram y Facebook:** publicación en la página propia de PRIDE con la API de Meta. La imagen OG del boletín sirve como post y carrusel.
     3. **WhatsApp:** los Canales no tienen API pública. La API de WhatsApp Business cobra por mensaje y choca con el "sin costo / no comercial". Por ahora, un botón "compartir por WhatsApp" con link e imagen OG.
   - **Diseño:**
     - El boletín se genera **una vez** como `{hallazgos, listón, imagen OG, URL}`.
     - Cada canal es un adaptador (`lib/digest/channels/*`) que solo formatea y envía.
     - Cada envío queda en una bitácora para no duplicar.

**Arranque:** después de Guadalajara (13-dic), en este orden: fase 1 (dataset), 1b y 1c, y después correo.
