# Pendientes — PRIDE

**Última actualización:** 18 nov 2026 (sesión 22: FIRST-only + base FRC #118, consola superadmin #119 y Salud del robot #120, todo desplegado; producción = `main` 1251898)
**Premier Event objetivo:** julio 2026 — ✅ CUMPLIDO (FPEMX, ver `docs/memory/history.md` sesión 15)

## 🩺 Salud del robot (#120, 16-nov-2026) — `/robot`, spec `docs/architecture/pride-log-v1.md`

- **Desplegado el 16-nov** (reglas Firestore + Storage, luego App Hosting; `main` 1251898): análisis en navegador (`lib/robot-logs/`), reglas privadas por equipo (Firestore + Storage, con tests), UI (subir, detalle, tendencias), flag `robotHealth`.
- **Falta:** prueba con sesión iniciada en producción (subir los 5 CSV sintéticos, ver tendencias y confirmar que otro equipo no ve nada).
- **Piloto 30311 antes de MXMOQ (27–28 nov):** pedir un `motor_diag_*.csv` real de una práctica y calibrar umbrales.
- **Librería `pride-telemetry`** (MIT, alumnos + Héctor): repo aparte; leer `meta.json` en PRIDE cuando exista.
- **Seguimiento de la revisión:**
  - un lote de archivos comparte etiqueta (se editan uno por uno después);
  - `chartRows` solo conserva picos del primer canal;
  - el service worker podría cachear CSVs de Storage (igual que el media del Trading Card): evaluar NetworkOnly para `firebasestorage.googleapis.com`;
  - `channels` se guarda y no se usa;
  - claves i18n sin uso;
  - sin deduplicación ni tope de logs por equipo.

## 🧭 Plan FIRST-only + FRC (#118, 16-nov-2026) — ver `docs/plan-first-api-y-frc.md`

- **Hecho:**
  - archivo FTC de FIRST 2022–2026;
  - historial y scripts sin FTCScout;
  - punto de partida con eventos previos;
  - cliente FRC v3;
  - reglas REBUILT;
  - Oracle FRC (3 robots, serpiente, final al mejor de 3).
- **Desplegado el 16-nov** (`main` 4de05d3 + hotfix `40231a7`, circuit breaker de 8 s).
- **En pausa por decisión de Héctor (16-nov).** Los secretos `FRC_API_*` ya están en Secret Manager, pero la API de FRC rechazaba conexiones. Retomar con `scripts/frc-verify.mjs`.
- **Pendiente de Héctor:** revocar el token viejo de FTC.
- **Siguiente:**
  - rutas `/frc/*` y UI;
  - archivo FRC 2023–2026 y calibración (necesitan el token);
  - clave de org compuesta (`FRC-4977`);
  - regenerar `lib/reports/*` desde el archivo de FIRST.

## 🎯 Punto de partida del pronóstico (decisión #117, 15-nov-2026)

- **Hecho, en el árbol de trabajo:** historial de 3 temporadas como tabla precalculada (`lib/data/starting-history-2026.json`). Da pronóstico desde la Q1.
- **Eventos previos de la temporada (#114): hechos el 16-nov** con la API de FIRST (#118).
- **Cada temporada nueva (antes del 1-sep):**
  1. Correr `node scripts/run-ts.mjs scripts/build-history-table.ts <S> --pull`.
  2. Agregar la tabla a `TABLES` en `lib/starting-points-server.ts`.
  3. Commit y despliegue.
  - Sin ese paso, el pronóstico vuelve en silencio a arrancar de cero.
- **Antes de la tabla de 2027:** decidir si los eventos `NonAdvancement` (nuevos en 2026, ~25 % de los eventos con stats) cuentan como oficiales en `teamSeasonProfiles`. Los coeficientes se ajustaron sin ellos.
- **Sin validar con solo historial:**
  - la proyección del ranking (su incertidumbre ignora el prior, lo que la deja conservadora);
  - el OPR del picklist;
  - el +0.5 pp en playoffs, que salió del modelo completo.

## ▶️ RETOMAR AQUÍ — federación, Taller y Préstamos para MXTLQ (13-nov-2026, sesión 21)

Plan aprobado (13-nov): `~/.claude/plans/replicated-cooking-elephant.md`. Héctor pidió las tres funciones **listas y completas antes de MXTLQ (27-nov)** para invitar a otros equipos. Decisiones: el pool lo ve **quien aporta en el evento**, con **atribución seudónima**. Todo se construyó sobre `etapa1/foundations`, que se despliega **antes** de MXTLQ (se adelanta la Aprobación B).

**Producción (`main` 0f4d937, desplegado el 13-nov):**
- **Hasta #99:** todo lo anterior.
- **Hotfix de superadmin:** cuenta horno3 como superadmin.
- **#100, scouting por evento explícito:** lista de inscritos de FIRST, agregar equipos por número y el correo ya no se guarda en el pit.
- **Verificado:** rutas en 200, MXTLQ seleccionable y sin errores en logs.

**Rama `etapa1/foundations` (sin desplegar), sobre lo que ya tenía (armazón, i18n, "Hoy"):**
- **#101:** contexto de cada observación y autorreporte BIOBUZZ en la Trading Card.
- **#102:** pool compartido desde el servidor, con gate de ≥5 capturas y alias por evento. Pestaña Pool en `/scouting` y en `/strategy`.
- **#103:** tablero de reparto de scouts en `/scouting` ("Reparto de scouts").
- **#104:** `/lending` con inventario, solicitudes y préstamos; recordatorio en "Hoy".
- **#105:** `/workshop` con reloj oficial, marcador, historial y avance.
- **Estrategia:** usa el evento elegido en `/scouting`.
- **Trading Card v2 (#106/#107):**
  - fotos, clips y YouTube con foto de perfil, solo para equipos aprobados;
  - preguntas generales más las de la temporada por categoría;
  - `/card/[team]` para ver otras tarjetas;
  - moderación de reportes en `/admin`.
- **Bucket de Storage:** creado el 13-nov.
- **Recorrido en navegador con horno3 (14-nov, datos de prueba borrados):** medios, `/card/30311`, pool, préstamos y Taller funcionan. Arreglos (a9e00b8): temporada de `/card/[team]`, aviso de temporada pasada, auth del Admin SDK en local, tiempos relativos en préstamos y placeholder sin nombres.
- **#108:** Pit de BIOBUZZ = preguntas de la Trading Card (generales + temporada); modo cuestionario (sin respuestas inventadas); el botón Editar del Pit ya no envía el formulario.
- **Pendientes del recorrido:**
  - el evento por defecto es MXMOQ (mismo día que MXTLQ; gana por orden alfabético): elegir MXTLQ o compartir `/scouting?event=MXTLQ`;
  - los equipos agregados a mano se pierden al recargar mientras FIRST no publica la lista;
  - el botón para elegir la foto de perfil solo aparece en el visor;
  - el reparto de scouts solo se puede probar cuando salga el calendario de qualys;
  - falta una prueba con un segundo equipo aprobado.
- **Pruebas:** 551 unitarias; reglas 30/30 con los emuladores de Firestore y Storage.

**Antes del deploy (orden):**
1. **Revisión independiente:** aplicar los hallazgos.
2. **Revisión en navegador:** celular y escritorio, claro y oscuro, con dos cuentas de equipos distintos.
3. **Rendimiento:** comparar contra `docs/perf/`.
4. **OK de Héctor para el deploy:**
   - primero `firebase deploy --only firestore:rules,firestore:indexes,storage` (la primera vez pide el permiso IAM de las reglas cruzadas);
   - luego CORS del bucket (`gcloud storage buckets update gs://ironlion-scouting.firebasestorage.app --cors-file=…`) para el dominio de producción y localhost;
   - después App Hosting.
5. **Prueba real con 2 equipos:**
   - pool: llegar a 5 capturas desbloquea;
   - reparto: dos navegadores;
   - préstamo: A presta a B → B marca devuelto → A confirma;
   - Taller: una práctica sin conexión.

**Pendientes heredados:**
- Captura de scouting de prueba y canje de invitación en producción. Héctor lo hace y yo verifico en Firestore; la captura de prueba en MXTLQ se borra después.
- ✅ Presupuesto de GCP con alerta: 100 USD/mes (lo creó Héctor el 13-nov). Siguen pendientes las alertas de caída.
- ✅ 13-nov: reglas de Firestore y Storage desplegadas en producción, rol `firebaserules.firestoreServiceAgent` otorgado al agente de Storage y CORS del bucket aplicado (`storage-cors.json`).
- Desactivar el login con email y contraseña.
- Borrar los secretos `UPSTASH_*`.

**Siguiente trabajo lógico (después de MXTLQ):**
- quitar los supuestos de un solo equipo (región MX, 30311, "Iron Lion Intelligence", prompt del asistente);
- `/event/[code]` dividido en rutas;
- un solo Oracle y un solo simulador;
- avisos por Discord de solicitudes de préstamo;
- marcador de alianza con 2 robots en el Taller;
- `apiPriorCV` con scouting real.

**Reglas de trabajo:** nada de `git add -A`; servidores locales se detienen por PID; cada cambio de UI se mide con `scripts/perf-baseline.mjs`.

## Historial: arranque de temporada BIOBUZZ (sesión 21, 13 nov)

**Mergeado a `main` y DESPLEGADO el 13-nov** (merge `9fa483b`, con los parches de seguridad de oct-2026). Reglas + índices de Firestore desplegados antes del rollout. Research: `docs/research/2026-11-13-biobuzz.md`. Decisiones #86–#88. **Primer qualifier MX: MXTLQ 27-nov; MXCUQ 9-dic.**

1. **Caché del servidor en Firestore — DESPLEGADA 13-nov (decisión #89, merge `5fe3742`).** Medido en producción, de la 2.ª pasada en adelante: `/` 0.3–0.5 s, `/event` 0.2–0.3 s, `/team/30311` 0.5–0.7 s (antes 48–65 s sin caché y 2.4 s con Upstash). 86 docs en `server_cache`, el mayor `events_2025` con 150 KB comprimido. Sin logs `[cache]` de falla. **Pendiente de Héctor:** OK para borrar los secretos `UPSTASH_REDIS_REST_*` de Secret Manager y cerrar la cuenta de Upstash.
2. **Verificación visual en dev (no hecha):** formulario BIOBUZZ en `/scouting` con temporada 2026 (guarda `season: 2026`, `gameSchemaVersion: 3`); `/event/AUBRQ1?season=2026` con breakdown real; AlliancePredictor 2026 (razones POLLINATOR/SWARM); pit con sección BIOBUZZ; temporada 2025 intacta.
3. **Pendientes de sesión 20:** reglas + índices ya desplegados (13-nov, 12 índices READY); falta test cross-org (org A no lee scouting de org B) y verificación visual del panel "Hoy".
4. **P1 BIOBUZZ, antes del 2.º evento:**
   - ✅ Live Ranking con desempates oficiales (proyección v2, #95, rama p1). Falta el briefing.
   - ✅ `WIN_PROB_LOGISTIC_K` = 3.5 (#94). `apiPriorCV` espera scouting real de 2026.
   - ✅ SWARM calibrado con 201 eventos (#96).
   - ✅ EventViewManager 2026 recibe las probabilidades de RP del servidor (#95).
   - Ground truth por robot con `autoRobot{1,2}Leave/Park` y `teleopRobot{1,2}Park`.
   - Atribuir TIPs por proporción de lanzamientos contra los TIPs oficiales de la alianza.
   - Calibrar FLOWER (hoy es cota superior, ×2 sin verificar dueño) con los arreglos `*Flower`.
   - Umbrales de RP para Regional/CMP y Premier MX → `RP_THRESHOLD_OVERRIDES`.
5. **P2:** lint baseline: el merge con los parches de seguridad de `main` subió `eslint-plugin-react-hooks` 7.0.1→7.1.1 y aflora 16 errores en código previo (`set-state-in-effect` en OnlineSync/AdminConsole/CalibrationDashboard/DiscordSettings/TodayPanel/LiveRankingProjection; `static-components` en EventStats) — no afectan runtime, volver a lint 0 · insights de FLOWER (nadie los ofrece) · OPR por componente + "RS Bonus OPR" en UI · listas `*_EVENTS_2025` en `lib/constants.ts` · borrar `FTC_DecodeForm.tsx` · texto "Dual Parking" en pit · strength of schedule.
6. **Riesgo conocido:** el backtest de RP es de eventos no mexicanos de noviembre; la escala de TIPs cambiará rápido conforme suban las FLOWERS (hoy 0.8% de alianzas).

---

## 🚦 NUEVA FASE — leer `docs/ESTRATEGIA-PRODUCTO-Y-APERTURA.md` antes de retomar

La sesión 18 cambió la dirección del producto. El documento de estrategia es ahora insumo obligatorio junto a este archivo. Resumen de lo que decidió:

- **No se monetiza.** La API de FIRST lo prohíbe contractualmente (decisión #74). Sostenibilidad = patrocinio de infraestructura.
- **Se abre la app con reciprocidad**, 4 anillos (decisión #75). **El gate de lectura va ANTES de invitar a nadie.**
- **Se invierte el primitivo del scouting** a autorreporte federado (decisión #76).
- **Inglés por defecto + i18n** (decisión #77).

### 🟢 Gate de lectura de Firestore — FASE 1 HECHA (29 jul, sesión 19)

**Lockdown a org propia.** `match_scouting` y `pit_scouting` ya no son `allow read: if isAuthed()`: la regla exige `resource.data.orgId == myOrgId()`. Como las reglas de Firestore **no son filtros**, cada query de lista añade `where("orgId","==", miOrg)` (si no, se rechaza entera); un cliente que filtre por otra org recibe deny porque `myOrgId()` sigue siendo el suyo. Esto cierra **todas** las fugas de golpe: notas privadas de pit, ratings subjetivos (super scouting vive en `match_scouting` con `scoutingMode:"super"`) y el pool objetivo. No hizo falta separar pit todavía —solo lees tus propios docs—; eso es Fase 2. Decisión #78.

- **Reglas** (`firestore.rules`): `match_scouting` + `pit_scouting` read scopeado a org propia, con guarda `resource == null` (para el existence-probe de create-if-not-exists y el fallback de `getPitScouting`) y rama legacy para docs pre-1.4 sin `orgId` (implícitamente 30311).
- **Índices** (`firestore.indexes.json`): +2 compuestos `[orgId, season, eventCode, timestamp]` y `[orgId, season, teamNumber, timestamp]`.
- **Servicio** (`lib/scouting-service.ts`): `listenToMatchScouting` / `getMatchScoutingOnce` / `getMatchScoutingForTeam` reciben `orgId` y filtran; `getPublicPitSummaries` deshabilitada (stub `[]`, es seam de Fase 2).
- **6 callers** cableados con su `effectiveOrgId`: MatchBriefingCard, ScoutingClient, AllianceSelector, MatchSimulator, EventViewManager, AssistantChat.
- Verificado: typecheck 0, lint 0, 307 tests, `firebase_validate_security_rules` OK, build de producción OK (sin regresión del chunk público de `/event`).

**⚠️ Acción de usuario ANTES de que aplique:** `firebase deploy --only firestore:rules,firestore:indexes`. Y testear en dev: un usuario de org A **no** puede leer `match_scouting`/`pit_scouting` de org B (query con `where(orgId==B)` → permission-denied), y 30311 sigue viendo lo suyo.

**Caveat legacy:** entradas `match_scouting` pre-Sprint-1 sin `orgId` quedan **fuera de las listas** (el filtro `where(orgId==)` no matchea campo ausente). Los gets sí las alcanzan (rama legacy). Si existieran y hicieran falta en listas, un backfill puntual les pone `orgId="30311"`. Improbable que haya: las escrituras setean `orgId` desde Sprint 1.

### 🔴 Bloqueante de la apertura — FASE 2 (con la primera invitación)

**Federación selectiva cross-org.** Recién cuando se onboardee la org #2 (y se pueda probar con 2 orgs): (1) marcador `event_participation/{org__season__event}` para gatear el pool objetivo por contribución (contribuir-para-leer), (2) mover super scouting a colección propia org-privada, (3) separar pit en doc privado (notas+specs) + colección pública `public_pit_summaries` (solo `publicSummary`, para que las notas nunca viajen con el resumen), (4) allowlist de login. Ver `docs/ESTRATEGIA-PRODUCTO-Y-APERTURA.md` Parte IV.

### 🟢 Incumplimiento de licencia — RESUELTO EN CÓDIGO (30 jul, sesión 20)

Atribución con enlace de retorno a `firstinspires.org` en el footer del sidebar (i18n, namespace `Attribution`). Commit `8bc90a0`. **Aplica en producción con el próximo deploy de App Hosting** (requiere OK de Héctor).

### 🟢 Motor de juego declarativo — CONECTADO (29 jul, sesión 19)

**Cutover FTC hecho.** La rama FTC de `MatchScoutingForm` ya no usa el form hardcodeado; renderiza `GameScoutingForm` con `FTC_DECODE_2025`. Adaptarse al juego 2026-27 (septiembre) es ahora **escribir un archivo de definición + cambiar un import**. Decisión #79.

- La infra estaba a **medio construir**: `DynamicGameForm` era solo el render de inputs; faltaba el wrapper (useForm + mapeo + guardado + lista). Se construyó `GameScoutingForm` (genérico) + `lib/games/build-entry.ts` (mapeo, única fuente de verdad).
- **Trampa de paridad resuelta:** el form hardcodeado *derivaba* `autoParked` de `endgameBaseParking` y lo persistía, y `scouting-aggregation.ts` lo lee. La definición no podía expresar derivados → se añadió el contrato `toEntry` a `GameDefinition`. DECODE deriva `autoParked` + `autoPoints:0` ahí.
- **Tests de paridad** (`lib/games/decode-parity.test.ts`, 6 tests): mismas claves de schema, mismos valores en input válido, y `buildEntryGameFields` produce **la entrada idéntica** al form hardcodeado. Bounds de la definición son más estrictos (max por campo vs 999) — mejor, no regresión.
- **`docs/architecture/game-schema-migration.md` ESCRITO** (era citado 3× y no existía) — runbook de septiembre.
- Verificado: typecheck 0, lint 0, 312 tests, build OK.

`FTC_DecodeForm.tsx` queda como **referencia**; nadie lo importa. Borrar tras validar el camino declarativo en un evento en vivo. FRC sigue en su form hardcodeado (mismo patrón cuando haga falta).

### 🟢 Matar — HECHO (30 jul, sesión 20, commit `8bc90a0`)

Datos FRC fabricados eliminados (`app/scouting/page.tsx` — FRC muestra vacío hasta que TBA esté conectado), toggle FTC/FRC oculto del sidebar (el store `program-store` y sus consumidores quedan intactos), `share_target` fuera del manifest, y sección fantasma react-hooks borrada de este archivo. Gate: tsc 0, lint 0 (restaurado en `eaa62b5`), 338 tests, build OK.

**Conservar sin activar** (253 loc correctas, semilla real de FRC): `lib/tba-api.ts`, `lib/frc-alliance-utils.ts`.

### 🎨 Arquitectura de información

Diagnóstico: **la app está organizada por conjuntos de datos, no por el momento en que estás.** ~~Mayor palanca: `/` se vuelve "Hoy"~~ ✅ HECHO 30 jul (decisión #83, commit `e4b9ebb`): panel "Hoy" (próximo partido, rank actual→proyectado, prob. de alianza, cobertura de scouting) para usuario con sesión cuya org compite en evento vivo; home público intacto y bundle protegido (+3.6 KB, Firebase sigue en 0 KB). **Pendiente: verificación visual con sesión + evento en vivo** (mismo caveat que el pill offline de #66) — la tabla global sigue debajo; convertir `/` por completo a "Hoy" queda para cuando el panel se valide en un evento real.

Otros: el Oracle se monta en 2 lugares (2 clics vs 5 niveles); hay **dos simuladores que no se conocen** (`TournamentSimulator`, 1164 líneas, está enterrado); ~~`TeamSeasonReport` cableado a 30311~~ ✅ RESUELTO 30 jul (decisión #82, commit `8cacea3`): **Season Analysis en vivo para cualquier equipo** con ≥2 eventos (consistencia + prob. de alianza, proxy avgNP con nota de metodología); el retrospectivo curado queda exclusivo de 30311; renombrar "Iron Lion Intelligence" en `/pro`; nav en un solo idioma; **`lead` y `admin` son indistinguibles** (ningún check en el repo los separa).

### 🌐 i18n — ANDAMIAJE CONECTADO + patrón probado (29 jul, sesión 19)

Inglés por defecto + `es`, `next-intl` **cookie-based sin routing de URL** (decisión #80). Detalle completo en `docs/architecture/i18n.md`.

- **Andamiaje:** `i18n/config.ts` + `i18n/locale.ts` (server actions cookie) + `i18n/request.ts`, plugin en `next.config.ts`, `<NextIntlClientProvider>` + `<html lang>` en el layout, `messages/{en,es}.json`, y **`LocaleSwitcher` visible en el sidebar** (escribe cookie + `router.refresh()`).
- **Patrón de capa de análisis probado en `draft-odds.ts`** (el caso que la memoria marcaba): `basis` pasó de frase a `DraftBasis` discriminado (**clave + params**); consumidor `ConsistencyTracker` lo traduce con `useTranslations`. Test asserta estructura, no cadena.
- Verificado: typecheck 0, lint 0, 313 tests, build OK.

**Barrido de capa de análisis — HECHO 8 de los módulos de prosa** (sesión 19, decisión #80). draft-odds (yo) + 7 vía 2 agentes Sonnet en paralelo: `consistency`, `event-selector`, `projections`, `alliance-utils`, `briefings/briefing-data`, `reports/growth-curves`, `reports/team-30311-decode`. Namespaces `Consistency/EventSelector/GrowthCurves/TeamReport/Projections/AllianceUtils/Briefing` en los catálogos (paridad en/es 118 claves). 336 tests, build OK.

**Pendiente i18n:**
- **`constants.ts`: nada** — los "strings en español" son nombres propios de eventos ("Regional Cuautitlán", "México"), no se traducen.
- ~~**i18n de mensajes de error/validación**~~ ✅ COMPLETO 30 jul (decisión #84, commits `927a755` + `8bad04b`): patrón de códigos estables (`lib/errors.ts` + namespace `Errors`, 30 códigos) aplicado a invite/orgs/onboarding/Zod Y a los 4 actions de admin + todos sus consumidores; `useZodMessage()` en los 9 sitios RHF; el `reason` ad-hoc de `notifyDiscordAction` plegado al patrón. De paso: **5 fugas de mensajes internos al navegador cerradas** (redeem-invite, InviteGenerator, ground-truth, calibration ×2). Único resto: **errorMap global de Zod** para los defaults ingleses (bounds/type) — mecánico, baja prioridad.
- ~~**`games/ftc-decode-2025.ts` (labels-como-data)**~~ ✅ HECHO 30 jul (decisión #85, commit `e6158f1`): la definición lleva claves (`Games.decode.*`), el renderer traduce con fallback `t.has()` (idiom de #84); convención documentada en el runbook de septiembre; contrato de datos intacto.
- **Grueso de strings de UI en componentes** (nav, botones, JSX estático): extracción incremental al tocar cada archivo.
- **errorMap global de Zod** (defaults ingleses de bounds/type): mecánico, baja prioridad.

**Regla activa: ningún string nuevo hardcodeado.**

El andamiaje va **antes** de construir "Hoy" y las vistas de red (ya está) para no escribir esos strings dos veces.

### 🃏 Trading Card / autorreporte — V1 HECHA (sesión 19, decisión #81)

Primera pieza concreta del autorreporte federado (#76), disparada por el benchmark de **WikiScout** (competidor directo confirmado; su Trading Card es este mismo modelo **sin ancla de ground-truth**). En `/card`: editor de autodescripción de tu equipo (capacidades, rangos de puntos auto/teleop/endgame, descripciones, foto por URL) → colección `team_profiles` (pública, write solo a tu propio equipo; distinta de pit). **Diferenciador ya presente:** la carta muestra los rangos autorreportados junto a rank/récord/puntos **medidos** de la FIRST API. i18n desde el inicio. 338 tests, build OK.

**Fase 2 (con la federación):** vista pública de cartas de OTROS equipos (link/QR compartible), reconciliación formal del autorreporte contra ground-truth (hoy solo se yuxtapone), OPR/SoS medidos en el strip (agregación event-wide), y subida real de foto (hoy URL).

**Otras ideas del benchmark WikiScout (no arrancadas):** home "Hoy" + panel "Your Team" + des-hardcodear el reporte de 30311 (mayor palanca de IA, desbloquea apertura); rankings tri-columna + tag "UNLUCKY"; scouts nombrados bajo la org con scoutId estable (día de evento sin OAuth por persona, adaptado al modelo de confiabilidad); Custom Questions = exponer edición de la definición del motor de juego al usuario.

---

## ✅ Producción al día (desplegado 2026-07-29)

En vivo en https://ftc-stats--ironlion-scouting.us-central1.hosted.app.
Reglas de Firestore desplegadas (bloques `app_config` + `ground_truth_runs`) y rollout de App Hosting completo.

Este despliegue llevó 12 commits: página pública `/oracle`, secciones de consistencia / trayectoria / probabilidad de alianza en el reporte de equipo, ground-truth idempotente, cola offline de pit scouting, panel de entradas atascadas, fallback offline en `/event`, y el trabajo de bundle.

Verificado en producción: las 7 rutas responden 200; `/oracle` sirve las cifras del expediente (21,436 partidos, 74.8%, diagrama de fiabilidad); el reporte muestra las tres secciones nuevas; y **Firebase quedó en 0 KB en la carga inicial de `/`, `/event`, `/team` y `/oracle`**, conservándose sólo en `/scouting` (397 KB), que es donde corresponde.

**Pendiente de acción del usuario**: `SUPERADMIN_EMAILS` en `.env.local` para abrir `/admin` en dev (en producción ya va por `apphosting.yaml`).

---

## 🔭 Siguientes análisis/features propuestos (no arrancados)

- **Vista pública "Temporada" (7-dic-2026, propuesta):** estadística de toda la temporada + boletín semanal automático sin LLM (mundo, país, región, equipo), en lenguaje para rookies. Plan en `docs/plan-vista-temporada.md`; recomendado como fase 1b, justo después del dataset de temporada.
- **Análisis profundo en la app (2-dic-2026, propuesta):** llevar a PRIDE los análisis hechos a mano para MXGUQ (perfil por componentes, calendario, contrafactuales, pronóstico pre-evento con escenarios, historial/cara a cara, reporte imprimible, factor taller→partido) con motor determinista + LLM opcional por invitación. Plan y decisiones pendientes en `docs/plan-analisis-en-app.md`. Arrancar después de Guadalajara (13-dic).

Del menú discutido en sesión 16 (los 3 primeros ya se hicieron: schedule strength, modelo de eliminatorias, selector de eventos):
- ~~**Detector de meta defensivo**~~ ❌ DESCARTADO 29 jul tras probar la premisa (decisión #70, `scripts/oracle-noise-analysis.mjs`). La σ por evento **ya** absorbe la dificultad: al subir σ, precisión y confianza bajan juntas y la brecha se mantiene. Normalizado por escala, el ruido no predice nada. Además todas las brechas son negativas (infra-confianza), así que ensanchar σ empeoraría la calibración. Power Play fue la temporada **mejor calibrada** de las siete.
- ~~**Curvas de crecimiento** rookie→veterano~~ ✅ HECHO 29 jul para México (decisión #71). Sección 05 del reporte de equipo + `scripts/growth-curves.mjs` (acepta cualquier región). Medido en percentil, no OPR (no comparable entre juegos), con control de sesgo de supervivencia. 30311 está en el p79.2 como rookie — el nivel que un programa mexicano típico alcanza en su 6ª temporada. **Pendiente opcional**: correr otras regiones para comparar la FORMA de la progresión (los percentiles son intra-región, así que no comparan fuerza absoluta).
- ~~**Ciencia del draft**~~ ✅ HECHO 29 jul (decisión #72). 606 eventos / 15,186 observaciones de 2025; alianzas reconstruidas desde composición de playoffs. `lib/draft-odds.ts` + columna "Prob. de alianza" en el reporte. Hallazgo: a igualdad de seed (7-12), estar en el decil alto de OPR sube la selección de 50% a 94%.
- ~~**Página pública de calibración**~~ ✅ HECHO 29 jul (decisión #69). `/oracle`, enlazada en el nav. Cifras recomputadas desde la data cruda, no transcritas. Incluye el diagrama de fiabilidad con la curva del modelo original (sobreconfiado) junto a la corregida.
- ~~**Tracker de consistencia 30311**~~ ✅ HECHO 28 jul (decisión #61). `lib/consistency.ts` +24 tests, sección 02 del reporte de equipo. Hallazgo: la dispersión es **crecimiento** (r² 0.77, +8.4 OPR/evento), no volatilidad — y el OPR público va 15.2 puntos por detrás de la forma actual. El driver de volatilidad real es **teleop**, no auto (contradice el learning previo del reporte, que habría que actualizar).
- ~~**consDiff** en el modelo de eliminatorias~~ ✅ HECHO 29 jul (decisión #73). De paso se descubrió que el −0.13 de #59 era un **bug de convergencia** del fit (real: −0.696, 5× mayor); corregido el fit y la decisión. Se verificó además que el efecto es lineal, no una interacción con z.

Este documento es la **fuente autoritativa** de qué falta. Leer al iniciar cualquier sesión nueva. Después de hacer trabajo, actualizar moviendo items entre secciones.

---

## ✅ Completado desde el cierre de sesión 9 (auditoría 2026-07-08/09)

Auditoría completa del repo (algoritmos, seguridad, datos/offline) seguida de remediación por tareas, cada una con tests de regresión y commit propio. Detalle completo por fix en `docs/memory/decisions.md` #29-#38. Todo en rama `feat/oracle-alliance_maker-260210`, 211 tests verdes, typecheck limpio.

- **Correctness estadística**: blend bayesiano (proyecciones), reliability de scouts (ground-truth), descomposición train/serve de features RP (**modelo RP cache bump a v2 — ver acción de usuario abajo**), unificación de win-probability (un solo modelo Φ/logística en vez de dos fórmulas divergentes).
- **Seguridad**: `app/actions/ai.ts` hardening (auth + rate-limit + input caps), IDOR en ground-truth validation (scopeado por org), escrituras de scouting idempotentes (elimina duplicados en red inestable), RBAC de membresía de orgs (reglas Firestore bloquean auto-escalación de rol), DoS de analytics (cap + saneo de `eventCodes`).
- **Bugs mecánicos**: crash de hooks en `RankingTable.tsx`, poison-pill + race condition en `OnlineSync`'s drain queue, `updatePicklist` filtrando campos del cliente hacia Firestore.
- **Lint**: barrido completo de `no-explicit-any`/`no-unused-vars`/`no-unescaped-entities` (213→0), `public/sw.js` excluido de ESLint (generado).

---

## 🔴 Bloqueantes para Premier (acción del usuario, NO código)

Ninguno de estos los puede hacer Claude. Son setup operativo:

### Credenciales en `.env.local` + Firebase App Hosting

| Var | Dónde se obtiene | Sin esto |
|---|---|---|
| `UPSTASH_REDIS_REST_URL` + `UPSTASH_REDIS_REST_TOKEN` | console.upstash.com → Create Redis DB (REST API enabled) | Cache analítico no-op → app más lenta pero funcional |
| `FIREBASE_SERVICE_ACCOUNT_KEY` (JSON one-line) | Firebase Console → Project Settings → Service Accounts → Generate new private key | **Bloquea** ground-truth validation, calibration log, RP model training. **Además**: el fix M8 (2026-07-08) bumpeó la cache key de modelos RP a `v2` — cualquier modelo entrenado antes de esa fecha ya no se sirve; hay que reentrenar desde cero una vez configurada esta variable |
| `NEXT_PUBLIC_SENTRY_DSN` + `SENTRY_ORG` + `SENTRY_PROJECT` + `SENTRY_AUTH_TOKEN` | sentry.io → crear proyecto Next.js | Sin error tracking en prod (no crítico para julio) |

### Deploy de Firestore rules + indexes

```bash
firebase deploy --only firestore:rules,firestore:indexes
```

Sin esto:
- Onboarding modal falla al escribir `users/{uid}` doc
- Picklists no persisten
- Calibration log no persiste
- Org secrets (Discord webhook) inaccesible

**Además (fix M4, 2026-07-08)**: las reglas de `users/{uid}` se endurecieron para bloquear auto-escalación de rol/orgId (no se pudo testear con emulador en el entorno de desarrollo de esa sesión). **Tras este deploy, correr ambos flujos de onboarding en el proyecto dev antes de dar por buenas las reglas**: (1) crear org nueva → debe quedar `admin`, (2) redimir código de invitación → debe quedar `scout` sin poder tocar su propio `orgId`/`role` de otra forma. Detalle en `docs/memory/decisions.md` #35.

### Códigos oficiales de eventos Premier

Actualizar `lib/constants.ts` con los `eventCode` reales del:
- Premier Evento de México (julio 2026)
- 1-2 eventos Premier previos (junio/inicio julio) para validación

### Operativo (no código)

- **Drill offline** pre-evento — DevTools Network "Offline" + validar Dexie + QR fallback (1h con el equipo)
- **Training material para scouts** — 1 página escrita + video corto demostrando flow (Pit → Match → Super)
- **PWA install** en cada tablet del equipo (Chrome móvil → "Add to Home Screen")
- **Hotspots** disponibles per 2 scouts como Wi-Fi backup
- **Paper backup sheets** impresos por si todo cae (ver `docs/failover-runbook.md` §1.1)

---

## 🟠 Alta prioridad — recomendable antes de Premier

### Próxima sesión (~3-5h trabajo)

1. **Validar en dev que todo lo construido funciona end-to-end**
   - Recorrer todas las pantallas con credenciales reales puestas
   - Probar el flow federado completo: crear org → invitar otro user → ambos capturar match → validar consensus
   - Probar offline en venue-like conditions (DevTools Offline + recargar)
   - Capturar issues en este mismo documento bajo "🟡 Encontrado en QA"

2. **Wire `HydrateAndCache`** — ✅ `/event/[code]` HECHO 29 jul (decisión #67), verificado end-to-end en navegador. Antes mostraba "Event Not Found" cuando la API no respondía. **Falta `/analytics`** (menos crítico: sus datos ya son secundarios y la pestaña Data Lab es exploratoria).

3. **Splash screens iOS reales** (`scripts/generate-pwa-assets.ts` ampliar)
   - `pwa-asset-generator` o agregar al script las 20+ resoluciones iOS device-specific
   - Sin esto iOS hace splash genérico (negro)
   - ~30 min

### Si hay tiempo extra antes de Premier

4. ~~**Firebase Auth lazy-load**~~ ✅ HECHO 29 jul (decisión #65). El diagnóstico de este item era incorrecto: no era *dónde se monta* `AuthProvider` sino que `Sidebar -> InviteGenerator -> lib/orgs -> lib/firebase` metía el SDK en el chunk de toda página pública. `/event` pasó de **1271 KB a 762 KB (−40%)** y Firebase salió por completo de `/`, `/event`, `/analytics` y `/team`. Sólo `/scouting` y `/strategy` lo conservan, que es lo correcto.

5. **Entrenar modelos RP con datos reales**
   - Una vez `FIREBASE_SERVICE_ACCOUNT_KEY` + `UPSTASH_REDIS_REST_URL` configurados
   - Sidebar admin → "Entrenar modelos" → corre `trainRpModelsAction(2025)`
   - Reentrenar antes de cada validación

6. **Acumular calibration data**
   - Cada briefing generado auto-loggea predicción a `calibration_log`
   - Después de validación 1, correr ground-truth validator (sidebar admin) para settle outcomes
   - Calibration dashboard en /analytics empieza a mostrar Brier real

### De la auditoría 2026-07-08/09 (código)

7. ~~**M1 — Cache stampede / single-flight en `lib/ftc-api.ts`**~~ ✅ HECHO 16 jul (commit `d5186a5`, decisión #39). Single-flight in-process (`lib/single-flight.ts` + `readThrough`), 9 fetchers refactorizados. Verificado en navegador.

8. ~~**Residual M4 (vector 2) — unirse a org ajena como scout**~~ ✅ HECHO 16 jul (commit `3f42662`, decisión #40). Redención movida a server-action Admin-SDK + regla `users/{uid}` endurecida. **⚠️ FALTA acción usuario**: testear reglas post `firebase deploy --only firestore:rules` en dev (ambos flujos onboarding + confirmar que write directo de orgId→org ajena es rechazado). Sin `FIREBASE_SERVICE_ACCOUNT_KEY` el action no corre e2e en dev.

9. ~~**React Compiler — backlog react-hooks (42 hallazgos)**~~ ✅ HECHO 16 jul (commit `deab1f6`, decisión #41). Los 42 → 0. Verificado en navegador (Oracle prop-sync, bracket derivado, RankingTable sorting). De paso se arregló un bug real: `MatchSimulator` no recalculaba la proyección al ajustar puntos manualmente (`manualAdjustments` faltaba en deps). Sin cambios de comportamiento en el resto.

### De la auditoría 2026-07-24/25 (medios — pueden esperar post-Premier)

Los críticos/altos de esa auditoría (identidad season/eventCode, captura FTC offline-first, caché de fallos, TTL UTC, payload del home, StatsTable, región "All", RP trainer global, listeners sin error callback) quedaron **resueltos y desplegados** en la misma sesión (decisiones #42–#44). Quedan los medios:

10. ~~**`app/actions/pro-scouting.ts`** — NaN en consistency + join que nunca empata~~ ✅ HECHO 28 jul (Sonnet, revisado por Opus). `computeStdDev()` guarda el caso vacío; `levelsMatch()` normaliza igual que `analytics.ts:168`; además se encontró y arregló un tercer bug relacionado: el lookup de `scoreBreakdown` asumía que un score entry contenía ambas alianzas anidadas (`?.['red'] || ?.['Red']`), pero `FTCMatchScoreEntry` real (`lib/ftc-api.ts:26-31`) tiene un entry POR alianza con su propio campo `alliance` — se corrigió a buscar por `alliance` + usar `scoreBreakdown` directo, igual que `analytics.ts:172-173`. Se eliminaron los tipos locales duplicados a favor de `FTCMatchScoreEntry`/`FTCAllianceScoreBreakdown` de `lib/ftc-api.ts`. 7 tests nuevos en `pro-scouting.test.ts` (249 total). **Queda pendiente, fuera de esta pasada**: el dashboard Pro sigue haciendo 1 server action por equipo (~30-40 round-trips) — no se tocó por ser un cambio de UX (perdería el progressive loading actual), requiere decisión de diseño.
11. ~~**Ground-truth validation no idempotente**~~ ✅ HECHO 29 jul (decisión #63). Marcador `ground_truth_runs` con IDs de entradas consumidas + `WriteBatch` atómico; re-ejecutar es incremental, no doble-aplica. 4 tests nuevos. **Requiere deploy de `firestore.rules`** (colección nueva).
12. ~~**Dead-letter invisible en la cola offline**~~ ✅ HECHO 29 jul (Sonnet + revisión Opus). El badge "N pend." ya sólo cuenta filas dentro de su presupuesto de reintentos; las atascadas salen en un pill rojo aparte con panel de inspección (equipo/match/evento/error), **Reintentar**, **Reintentar todas** y **Exportar JSON** (funciona sin red). 4 tests nuevos (281 total). **Falta verificación visual con sesión iniciada** — el pill sólo renderiza para usuario autenticado, así que no lo pude ver en navegador.
13. ~~**Server actions que lanzan en vez de `{ok:false}`**~~ ✅ HECHO 29 jul (decisión #64, Sonnet + revisión Opus). Los 4 archivos + `CalibrationDashboard.refresh()`.
14. ~~**`fetchTeam` cachea `null`**~~ ✅ HECHO 29 jul (decisión #64). Ya no escribe `null`: `readThrough` trata falsy como miss, así que era una escritura inútil.
15. ~~**Pit scouting sin cola offline**~~ ✅ HECHO 29 jul (decisión #66, Sonnet + revisión Opus). Tabla Dexie `pendingPits` (esquema v2, migración probada), `useSavePitScouting` con fallback remote→local, drenado en `OnlineSync`. De paso: el hook era **código muerto** — `ScoutingClient` llamaba `savePitScouting` directo; ya está cableado. **Falta verificación visual con sesión iniciada** (igual que #12).
16. **Juego 2026-2027** — ✅ renombre HECHO 29 jul (decisión #68) + ✅ **motor declarativo CONECTADO** 29 jul (decisión #79, ver sección "🟢 Motor de juego declarativo" arriba). Cuando salga el juego nuevo: escribir `lib/games/ftc-<nombre>-2026.ts` + cambiar un import, según `docs/architecture/game-schema-migration.md`.

---

## 🟡 Encontrado en QA

(Vacío por ahora — agregar aquí cualquier issue al revisar dev real.)

---

## 🟢 Backlog post-Premier

### Limpieza estructural (Direction A — Design System Foundation, ~6-10h)

Documentado en sesión 9 análisis UX. Mover ANTES de cualquier rediseño visual.

- Eliminar sección "Force overrides for hardcoded classes" en `app/globals.css`
- Find/replace agresivo: `text-white` → `text-foreground`, `bg-white/5` → `bg-card`, etc. en los ~50 componentes
- Definir 3 surfaces semánticas (surface-1/2/3) en lugar de mezclar `bg-white/[0.02]`, `bg-black/40`, `bg-card`
- Reducir paleta a 2 acentos (primary + status). Eliminar uso decorativo de cyan/purple/etc.
- Escala tipográfica fija: 4 tamaños + 3 weights
- Primitives shadcn-style: `<Button variant size>`, `<Card>`, `<Badge>` con variantes (selectivo, no la CLI completa)

### Rediseño visual (Direction C — Modern Technical, ~8-12h)

Solo después de A. Dirección guardada en memoria: **Modern technical (Linear / Vercel / Statbotics)**.

- Background más cálido (no `#030712` azul-negro frío)
- Primary candidate: violet `#8b5cf6` o cyan `#06b6d4` en lugar de orange
- Cards sólidas con borde fino + sombra leve (no translúcido)
- Sin neon glows ni `blur-3xl` decorativos
- Tipografía respirada, hero treatments
- Color como herramienta semántica (status), no decoración
- **NO redesignar el form de scouting si scouts ya entrenaron con el actual**

### Features deferidas

- **Migración `FTC_IntoTheDeepForm` → `<DynamicGameForm>` con `FTC_DECODE_2025` definition**
  - Infra lista; switch es one-line en `MatchScoutingForm`
  - Requiere QA exhaustivo de paridad antes de hacer cutover
  - Beneficio real recién en septiembre 2026 (nueva temporada)
- **Per-RP logistic regression entrenado con datos mexicanos** (esperar Premier para tener data)
- **Marginal accuracy v2**: weight por contribución share (no solo presencia binaria)
- **EPA-style model port** completo de Statbotics (post-Premier work, semanas)
- **Vertical features pendientes Sept 1.7-1.13**:
  - `share_target` parsing real (hoy aterriza pero ignora params)
  - Heatmap 12×6 grid en match form (ScoutingPASS-style)
  - Robot iteration log season-long
  - Virtual Pit profiles públicos (modelo FTC Bonfire)
  - OCR scoreboard photo entry

### Documentación

- README.md actualizar (lleva info desactualizada de pre-Sprint 0)
- Diagrama de arquitectura (Mermaid) en `docs/architecture/overview.md`
- Tutorial scout en 1 página (puede ser un PDF generado desde la app misma)

---

## 📋 Checklist condensado pre-Premier (24h antes del evento)

Copiado del `failover-runbook.md` §5:

- [ ] Visit `/` en dev account, confirmar no errors
- [ ] Visit `/scouting`, capturar test entry, confirmar guarda
- [ ] Visit `/strategy` → todas las 5 tabs renderean sin errors
- [ ] Visit `/analytics` → Calibración tab carga
- [ ] `npm run build` localmente debe pasar
- [ ] Firestore rules deployadas (comparar con archivo local)
- [ ] Upstash dashboard muestra cache reads
- [ ] Sentry dashboard recibe events (prod-only)
- [ ] Imprimir `docs/failover-runbook.md` + paper backup sheets
- [ ] 1+ hotspot por 2 scouts
- [ ] PWA instalado en cada device del scout
- [ ] Tablets cargadas + power banks de respaldo

---

## 🗂️ Mapa de archivos clave para retomar

| Si necesitas… | Mirar… |
|---|---|
| Entender qué hace el código sin leer todo | `CLAUDE.md` |
| Saber por qué se decidió X | `docs/memory/decisions.md` |
| Resumen de sesiones anteriores | `docs/memory/history.md` |
| Game-day decision tree | `docs/failover-runbook.md` |
| Arquitectura federada de scouting | `docs/architecture/collaborative-scouting-model.md` |
| Cómo migrar al juego 2026-2027 | `docs/architecture/game-schema-migration.md` |
| Memorias persistentes Claude | `~/.claude/projects/.../memory/MEMORY.md` |
