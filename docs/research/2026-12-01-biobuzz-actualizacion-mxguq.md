# BIOBUZZ: actualización al 1-dic-2026 y preparación para Guadalajara (MXGUQ, 11–12 dic)

**Qué es este documento.** Actualiza [2026-11-14-biobuzz-temporada.md](2026-11-14-biobuzz-temporada.md) con dos semanas y media más de datos. Agrega lo que antes no existía: los primeros eventos de México (MXMOQ y MXTLQ, 27–28 nov), el desempeño de 30311 en MXMOQ y el roster de Guadalajara.

**Fuente.** API oficial de FIRST (`/matches`, `/scores`, `/rankings`, `/alliances`, `/awards`), descargada el 1-dic.
- **Volumen:** 416 eventos con partidos, 8,543 qualys y 635 playoffs. El 14-nov eran 293 eventos y 5,665 qualys.
- **Roster de MXGUQ:** registro de FIRST México (ma-assist.com, sede 4), con 23 de 24 lugares ocupados. La API aún no lo publica.
- **Validación:** el ranking de MXMOQ que reconstruye el script coincide **exactamente** con el oficial en los 30 lugares.
- **Script:** `season-update.ts` y `mx-extra.ts`, en el scratchpad de la sesión del 1-dic (sin versionar). Leen `data/season-pull/2026/`, que se refresca con `scripts/biobuzz-season-pull.ts`.

---

## 1. Qué cambió en el mundo desde el 14-nov

| Métrica (qualys) | 14-nov | Semana del 23–29 nov |
|---|---|---|
| Puntaje sin fouls p50 / p90 | 43 / 85 | **59 / 133** |
| TIPS por alianza (media) | 1.42 | **2.28** |
| Alianzas con TIP en autónomo | 27 % | **44 %** |
| SWARM | 66 % | 69 % |
| POLLINATOR 1 (≥ 4 TIPS) | 8.8 % | **21.8 %** |
| POLLINATOR 2 (≥ 7 TIPS) | 0.8 % | 5.1 % |
| FLOWER usada | 0.8 % | < 0.1 % |

- **El nivel subió más rápido de lo previsto.** Se esperaban ~3 puntos de mediana por semana y en las últimas dos fueron ~5. Los TIPS por alianza subieron 60 % en dos semanas.
- **Los TIPS ya son 60 % del puntaje** (teleop 45.6 % + auto 14.2 %, qualys desde el 15-nov). El resto: PARK final 13 %, PARK auto 9 %, CELL al final 9 %, LEAVE 7 %, GARDEN 2 %, FLOWER 0.1 %.
- **El POLLINATOR ya pesa.** Aporta 0.17 RP por alianza-partido, contra 0.07 el 14-nov. Promedio total: 2.36 RP (1.50 por victorias, 0.69 por SWARM, 0.17 por POLLINATOR).
- **Playoffs:** mediana de 86 puntos y 3.7 TIPS por alianza.

### Lo que se sostiene (qualys desde el 15-nov)

- **Un TIP más que el rival gana el 94.9 %; dos o más, el 99.5 %.** Sigue siendo la regla número uno.
- **El 27 % de los partidos empata en TIPS** (antes 31 %). Ahí el ganador tuvo más LEAVE + PARK en el 65 % de los casos, con un margen medio de 4.3 puntos.
- **TIP en autónomo:** quien lo logra gana el 67 % (sin él, el 39 %) y hace POLLINATOR 1 el 32 % de las veces (sin él, el 2.7 %). Dos TIPS en autónomo, solo el 4.2 %.
- **El SWARM se pierde por el LEAVE:** en el 92 % de los SWARM fallidos faltó el LEAVE de algún robot, y en el 71 %, algún PARK final.
- **Las FLOWERS siguen muertas** (< 0.1 % de alianzas, ni en playoffs). Se mantiene ignorarlas.
- **Fouls:** deciden el 3.8 % de los partidos en el mundo, con 0.12 fouls mayores por alianza-partido.

### Metas por robot (npOPR del último evento de cada equipo, 4,105 robots con ≥ 5 qualys)

| Percentil mundial | npOPR | TIPS aportados | LEAVE | PARK final |
|---|---|---|---|---|
| top 1 % | ≥ 96 | ~4.8 | 95 % | 82 % |
| top 5 % | ≥ 62 | ~3.0 | 91 % | 86 % |
| top 10 % | ≥ 48 | ~2.0 | 87 % | 86 % |
| top 25 % | ≥ 32 | ~1.3 | 81 % | 86 % |
| mediana | ≥ 23 | ~0.7 | 74 % | 85 % |

Todo se movió hacia arriba. Al 14-nov el top 10 % pedía npOPR 41 y 1.4 TIPS.

### Corte para top 4 en un qualifier (29 qualifiers desde el 15-nov, mediana de 24 equipos)

- **RS del 4º lugar:** mediana 3.40 (p10–p90: 2.80–4.67). **RS del 8º:** 2.80.
- **Las alianzas de los top 4** promedian **3.7 TIPS** y **100 puntos** por partido; el promedio del evento es 68.

---

## 2. México: los primeros dos qualifiers (27–28 nov)

| Qualys | MXMOQ (San Pedro) | MXTLQ (CDMX) | Mundo, mismo fin de semana (7 qualifiers) |
|---|---|---|---|
| Equipos | 30 | 27 | — |
| Puntaje p50 / p90 | 55 / 109 | 46 / 68 | 65 / 150 |
| TIPS por alianza | 1.93 | 1.15 | 2.68 |
| TIP en autónomo | 29 % | 20 % | 49 % |
| **LEAVE por robot** | **46 %** | **57 %** | 75 % |
| PARK final por robot | 71 % | 71 % | 79 % |
| **SWARM** | **39 %** | **40 %** | 73 % |
| POLLINATOR 1 | 16 % | 0 % | 31 % |
| Fouls mayores por alianza-partido | **0.29** | 0.09 | 0.24 |
| RS del 4º / 8º lugar | 3.33 / 2.67 | 3.00 / 2.33 | 3.40 / 2.80 |

**Lectura:**
- **En México el LEAVE es el punto débil.** La mitad de los robots no hace LEAVE, así que el SWARM sale en solo ~40 % de los partidos, contra 73 % en el mundo. Un equipo con SWARM confiable gana ~0.3 RP por partido sobre sus rivales de ranking, sin hacer un solo TIP extra.
- **MXMOQ fue más fuerte que MXTLQ.** El 1.º, 21802 (PrepaTec VOLTEC Nova), promedió 132 puntos y 5.2 TIPS, nivel top 1 % mundial. Ninguno de los cinco primeros de MXMOQ viene a Guadalajara.
- **El historial predice bien en México:** la correlación entre el z de historial (`lib/data/starting-history-2026.json`) y el npOPR del evento fue r = 0.56 en MXMOQ y 0.45 en MXTLQ.

---

## 3. 30311 en MXMOQ

**Resultado:** lugar **13 de 30**, RS 2.00, récord 3-3. No fuimos elegidos (6 alianzas, 12 elegidos). Ganamos el **Think Award**.
- **Robot:** npOPR 33.3 (top 24 % mundial), TIPS 1.0, auto 8.1.
- **Fiabilidad exacta por robot:** LEAVE 3/6, PARK en auto 4/6, PARK final 5/6.

| Partido | Resultado | Puntaje sin fouls | TIPS (auto + teleop) / rival | Nuestro L / PA / PE | SWARM | RP | Fouls de la alianza |
|---|---|---|---|---|---|---|---|
| Q6 | L | 59–80 | 0+2 / 3 | ✓ / ✗ / ✓ | ✓ | 1 | — |
| Q15 | W | 77–51 | 0+3 / 2 | ✓ / ✗ / ✓ | ✓ | 4 | — |
| Q20 | W | 58–41 | 0+2 / 1 | ✗ / ✓ / ✓ | ✗ | 3 | — |
| Q25 | L | 78–106 | 0+2 / 4 | ✓ / ✓ / ✓ | ✓ | 1 | 2 menores + 2 mayores |
| Q33 | W | 61–23 | **1**+1 / 0 | ✗ / ✓ / ✗ | ✗ | 3 | — |
| Q39 | L | **49–42** | **1**+0 / 1 | ✗ / ✓ / ✓ | ✗ | 0 | **1 mayor** |

L = LEAVE, PA = PARK en auto, PE = PARK final.

**Lo que dicen los datos:**
1. **Cuando el park se completó (Q20, Q33, Q39), no hubo LEAVE.** *Corregido con los logs del robot el 1-dic:* en los 6 partidos corrió el mismo autónomo (Garden Zone), y el robot siempre se despegó de la pared a los ~0.7 s. El problema es el final: el objetivo del park está a x = 9.8 in de la pared oeste y el robot mide ~18 in, así que termina tocándola. El LEAVE se evalúa al final del AUTO. En Q6 y Q15 no se completó el park (llegó tarde, y en Q15 hubo un falso TIP), y por eso hubo LEAVE sin PARK. **Arreglo:** objetivo del park a x ≈ 14 in y park completo a los ≤ 25 s. La hipótesis inicial (que el autónomo de tiro no despegaba) queda descartada.
   - **Además, el TeleOp se reinició en 3 de 6 partidos** (Q25, Q33, Q39; en Q39, ~61 s sin programa). Sin reinicios, el robot sacó 18–19 piezas por partido; con ellos, 8–11. La causa no se conoce: falta el log del Control Hub.
   - Detalle completo en el PDF maestro: `docs/research/2026-12-01-biobuzz-documento-maestro-mxguq.pdf`, §4.
2. **Esos LEAVE costaron el ranking.** En Q33 y Q39 la alianza quedó en 15 puntos de LEAVE + PARK, a uno del SWARM (16). Con nuestro LEAVE habría salido el SWARM en ambos: +2 RP.
3. **El foul mayor de nuestra alianza en Q39 nos costó el partido.** Ganábamos 49–42 en juego y perdimos 49–62. En total, nuestras alianzas cometieron 3 mayores y 2 menores en 6 partidos: 70 puntos regalados, contra ~26 de una alianza mexicana promedio. La API registra los fouls por alianza, no por robot, así que falta ver en video si fueron nuestros o del aliado.
4. **Contrafactual:** con LEAVE en Q33 y Q39 y sin el foul de Q39, el RS habría sido 2.83, lugar 8. El 8.º de MXMOQ (28076) terminó **capitán** de la alianza 6, porque los lugares 3 y 6 fueron elegidos.
5. **TIPS:** 2.0 por partido como alianza; los top 4 de MXMOQ promediaron 2.3–5.2. Los TIPS en teleop estuvieron bien para el nivel mexicano. Lo que faltó fue el TIP en autónomo combinado con LEAVE.

---

## 4. Guadalajara (MXGUQ): el roster

- **Formato:** 23 equipos inscritos. Con ese tamaño probablemente sean 5–6 qualys por equipo y 4 alianzas (a confirmar con el schedule).
- **Equipos con datos de esta temporada:** solo 7, incluido 30311.
- **El resto se estima** con el z de historial: z > 0 es mejor que el promedio de su evento; sirve solo como orden, con r ≈ 0.5.

| Equipo | 2026 | Lugar | npOPR | TIPS | LEAVE | PA | PE | z historial |
|---|---|---|---|---|---|---|---|---|
| **37669** Salvador Novo / Novotronics | MXMOQ | 4/30, capitán 3 | **42.6** | 1.52 | 83 % | 50 % | 100 % | — |
| **30311** Iron Lion | MXMOQ | 13/30 | 33.3 | 1.00 | 50 % | 67 % | 83 % | 0.61 |
| 23758 LamBot | MXTLQ | 9/27 | 30.2 | 1.01 | 83 % | 50 % | 50 % | 0.06 |
| 30813 ThundeRoar | MXMOQ | 9/30, Inspire 2.º | 28.7 | 1.08 | 67 % | 0 % | 67 % | −0.19 |
| 26034 PYROX PRIMEX | MXMOQ | 15/30, Innovate | 19.0 | 0.59 | 17 % | 17 % | 83 % | −0.42 |
| 13531 Botbusters | MXMOQ | 20/30 | 17.1 | 0.48 | 17 % | 33 % | 0 % | 0.72 |
| 26255 PYROX LUNIX | MXMOQ | 18/30 | 8.1 | 0.11 | 0 % | 17 % | 33 % | −0.53 |
| **16255 Minerva Warriors** | — | — | — | — | — | — | — | **1.25** |
| 16508 Minerva Legion | — | — | — | — | — | — | — | 0.01 |
| 30767 MinerZ Jr | — | — | — | — | — | — | — | −0.09 |
| 26376 PrepaTec Ikarus | — | — | — | — | — | — | — | −0.14 |
| 28326 Arcadia Ámbar (host) | — | — | — | — | — | — | — | −0.18 |
| 25517 PrepaTec JellyBots | — | — | — | — | — | — | — | −0.36 |
| 18562 TecsAhoy | — | — | — | — | — | — | — | −0.37 |
| 16388 PrepaTec Megabyte | — | — | — | — | — | — | — | −0.42 |
| 24883 STARTECH Sirio | — | — | — | — | — | — | — | −0.46 |
| 23639 YaquiBots | — | — | — | — | — | — | — | −0.47 |
| 24198 Vitronik Ragnarok | — | — | — | — | — | — | — | −0.51 |
| 27697 Arcadia Amatista | — | — | — | — | — | — | — | −0.57 |
| 22372 PrepaTec Resistors | — | — | — | — | — | — | — | −0.62 |
| 37400 Falken MinerZ, 37556 YaquiBots Blue, 38015 YaquiBots Bellavista | — | — | — | — | — | — | — | sin historial (novatos) |

**Lectura:**
- **El campo es más débil que MXMOQ.** De los que ya jugaron, solo 37669 está por encima de nosotros. Del resto, solo **16255 Minerva Warriors** tiene un historial claramente fuerte; los demás están en z ≤ 0 o son novatos.
- **30311 es, con los datos de hoy, uno de los 2–3 mejores robots del evento.** Ser seed top 4, y por lo tanto capitán, es realista. Por el corte de MXTLQ y MXMOQ, el objetivo es un **RS ≥ 3.0**.
- **El LEAVE de los posibles aliados es pobre:** PYROX PRIMEX, Botbusters y PYROX LUNIX hicieron LEAVE en ≤ 17 % de sus partidos. No podemos depender del aliado para el SWARM.

---

## 5. Qué hacer antes de Guadalajara (en orden)

1. **Estacionarse sin tocar la pared:** objetivo del park a x ≈ 14 in (hoy 9.8 in) y park completo a los ≤ 25 s. Es el arreglo más barato y más rentable: 3 puntos por partido y la mitad del SWARM. En seguida: **eliminar los reinicios del TeleOp** (ver punto 1 de §3).
2. **Llevar 13 puntos propios de LEAVE + PARK** (LEAVE + PARK en auto + PARK final). El SWARM necesita ≥ 16 de la alianza:

   | Lo que aportamos | El aliado tiene que aportar | Probabilidad de SWARM en México |
   |---|---|---|
   | 13 | ≥ 3 | **82–88 %** |
   | 8 | ≥ 8 | **54 %** |

   Con aliados mexicanos, esta es la diferencia entre ~0.85 y ~0.55 RP de SWARM por partido. Requiere que el autónomo de tiro termine en la LOADING ZONE, lo que ya pasó en Q33 y Q39.
3. **TIP en autónomo + LEAVE en el mismo programa.** El TIP en autónomo es el mayor salto de victoria (39 % → 67 %) y la puerta al POLLINATOR. Ya lo logramos 2 veces de 6; falta que no sacrifique el LEAVE. Se mantiene la política de riesgo del 15-nov: en qualys nunca se arriesga el LEAVE + PARK.
4. **Cero fouls mayores.** Un foul mayor (20 puntos) nos costó Q39. Revisar con el drive team qué fouls fueron en Q25 y Q39 (video o reporte del árbitro) y entrenar esas situaciones.
5. **Subir TIPS en teleop.** Ser seed top 4 en un evento mexicano pide ~2.3–3 TIPS por alianza (en el mundo, 3.7). Hoy aportamos ~1.0 TIP por partido como robot. Llegar a ~2.0 es nivel top 10 % mundial y nos haría el mejor robot de Guadalajara.
6. **Antes de cada qualy:** confirmar con el aliado que hará LEAVE y PARK final, y quién hará el PARK en auto. Es lo más barato de coordinar y en México falla la mitad de las veces.
7. **Para elegir aliado (si somos capitanes):** primero TIPS, después LEAVE + PARK exactos (en la tabla de §4). Hoy el candidato natural es **37669**; si no está disponible, 23758 o 30813. A **16255** hay que scoutearlo en vivo, porque es la mayor incógnita.

---

## 6. Pendientes

- **Re-correr el 10-dic:** la descarga y el análisis, para incluir MXCUQ (9-dic). Ninguno de los equipos de Guadalajara juega ahí, pero sirve como referencia del nivel mexicano.
- **El 11-dic, con el schedule publicado:** ver contra quién y con quién nos toca, y simularlo en la pestaña Live Ranking de la app.
- **Confirmar con los estudiantes** qué autónomo corrió en cada partido de MXMOQ (§3, punto 1).
- **Versionar el script** de esta actualización en `scripts/` si se va a reutilizar; hoy vive en el scratchpad.
