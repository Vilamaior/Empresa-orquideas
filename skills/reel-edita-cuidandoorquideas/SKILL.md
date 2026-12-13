---
name: reel-edita-cuidandoorquideas
description: Convierte clips cortos del móvil (manos y orquídeas con la voz de Zalo) en un reel vertical de máximo 50 s con el estilo de cuidandoorquideas — une y limpia los clips, corta silencios y repeticiones, propone un tratamiento según el contenido, monta subtítulos karaoke, rótulos y gráficos con datos reales en negro y verde, y deja el MP4 y las descripciones por red. Úsala cuando se diga "edita este reel", "hazme el reel de estos clips", "/reel-cuidandoorquideas", "monta el vídeo de la carpeta Material bruto", o se pasen clips verticales para publicar en Reels, TikTok, YouTube Shorts o Pinterest.
---

# reel-edita-cuidandoorquideas — Clips del móvil → reel producido

Coges los clips cortos que graba Zalo (sus manos cuidando orquídeas, vitrinas y kits, con su voz) y los conviertes
en un reel vertical llamativo con el estilo de cuidandoorquideas. **No hay un molde fijo:** tras limpiar el corte,
lees el vídeo y propones el tratamiento que encaja con ESE contenido. La identidad visual está en
`references/estilo.md`. Responde siempre en español de España.

> Estado: **versión 1, en afinado.** Zalo y Claude van a montar 3 reels juntos; cuando uno le convenza, se
> actualiza esta skill con lo aprendido. Anota en cada entrega qué le gustó y qué no.

## Reglas de oro (léelas antes que nada)

1. **El corte de audio se BLOQUEA y se aprueba ANTES de tocar una sola animación.** Las animaciones se sincronizan
   a timestamps del corte; si recortas después, toda la línea de tiempo se desplaza.
2. **El corte se decide por SILENCEDETECT, no por timestamps de Whisper** (imprecisos ±0.2-0.3 s). Islotes de voz
   por energía de audio, ÚLTIMA toma de cada frase, islotes pegados sin pausas. Whisper solo etiqueta/verifica.
3. **Nada se monta sin pasar la COMPUERTA DURA:** `verify-cut.py` exit 0 antes de animar. (Revisor automático
   desactivado en el perfil: revisa Zalo.)
4. **No inventar datos.** Humedad, temperatura, lux, días o precios solo si los dice Zalo o se ven en pantalla.
5. **Su voz es la suya.** Nunca clonar ni sintetizar voz. Música de fondo original suave bajo la voz + sonido de impacto en el arranque (ver Preferencias).

## Entrada, carpetas y entorno

- **Entrada:** carpeta de Google Drive "Material bruto" (Negocios / Macetas orquidias / Vídeos y fotos,
  id `1qO2rylLdJ5ejC7jFeDnlMGMGGCZgSaUI`). Descarga los clips a una carpeta de trabajo; **nunca toques los
  originales**.
- **Salida:** sube el MP4 final a "Material a revisar (por ceo)" (id `17Lk8Igcar_Vok6o-Lf27nRgJd-wtFMiA`) con un
  nombre `AAAA-MM-DD_<slug>.mp4`, y envíalo también en el chat.
- **Workspace:** `reels/<slug>/` con `bruto/` (copias), `edicion/` (unión, corte, transcripts) y `motion/`
  (proyecto Hyperframes).
- **Comprueba al empezar:** `ffmpeg`, `npx hyperframes --version` (o `hyperframes --version`), y que Groq responde.
  En la nube de Claude la clave de Groq la inyecta el entorno (secreto de red de `api.groq.com`): exporta
  `GROQ_API_KEY=placeholder` antes de llamar a `scripts/transcribe_groq.py`. Fuera de la nube, `.env.local`.
- Transcribe SIEMPRE con `scripts/transcribe_groq.py --language es` (nunca a mano) y convierte su salida con
  `python3 scripts/to_motor_json.py <in> <out>` antes de `islands.py`/`verify-cut.py`/`captions.py` (formatos distintos). Si hay nombres botánicos
  difíciles, `--prompt` con una lista corta de palabras sueltas (p. ej. "Phalaenopsis, Paphiopedilum, keiki").
- **Resolución:** 1080x1920, 30 fps. **Duración máxima: 50 s.**
- **Red de destino:** Zalo dice para qué red es cada vídeo. Si no lo dice, pregunta; si no está, prepara
  descripciones para las cuatro.

---

## FASE 0 — UNIR LOS CLIPS
Los brutos son clips sueltos del móvil. `ffprobe` cada uno (duración, resolución, rotación, audio). Normaliza a
1080x1920/30 fps sin deformar (escala + recorte), ordénalos (por nombre/hora o como diga Zalo) y únelos en
`edicion/bruto-unido.mp4` con `ffmpeg concat`. Ese es el "bruto" del resto del flujo.

## FASE 1 — BLOQUEAR EL CORTE (determinista) · `references/01-corte-y-limpieza.md`
1. Transcribe el bruto unido una vez, word-level (Groq). Reutilízalo.
2. `python3 scripts/islands.py --media edicion/bruto-unido.mp4 --transcript edicion/bruto-word.json --out edicion/islands.json`
   → revisa KEEP/DROP (fallos, falsos arranques, repeticiones). Regla: última toma.
3. `python3 scripts/cut.py --islands edicion/islands.json --out edicion/corte-final.mp4`.
4. **COMPUERTA DURA:** re-transcribe el corte y `python3 scripts/verify-cut.py --media edicion/corte-final.mp4 --transcript edicion/transcript-final.json`. Itera hasta exit 0.
5. **LECTURA HUMANA:** lee el texto corrido del corte entero buscando repeticiones o reinicios.
6. Si pasa de 50 s, propone qué quitar. Presenta el corte (duración, qué se quitó).
Nota: el doc de motor habla de cortes de 60-90 s; aquí manda el perfil: **≤ 50 s**.
Voz: `afftdn` + `loudnorm` (~-14 LUFS) sobre el audio del corte.

## FASE 1.5 — LEER EL VÍDEO Y PROPONER TRATAMIENTO · `references/04-recetas.md`
1. Extrae pocos fotogramas representativos (1 cada 3-4 s, a resolución reducida: ahorra créditos) y míralos.
2. Elige/combina un tratamiento de `04-recetas.md` y decide el ARRANQUE DE IMPACTO (`references/08-cold-open.md`).
3. Propón a Zalo 2-3 opciones en 3-6 líneas (orden de planos, gancho, rótulos, gráfico si hay dato real) con tu
   recomendación. **Espera su "ok" antes de montar.**

## FASE 2 — PLANIFICAR EL MONTAJE · `references/02-motion-graphics.md`
Re-transcribe el corte aprobado → timings → **beat sheet**: cada tramo, ritmo ágil, qué rótulo/gráfico/zoom va
en cada beat (≤ 4 s entre cambios visuales).

## FASE 3 — CONSTRUIR (Hyperframes) · `02-motion-graphics.md` + `estilo.md`
`npx hyperframes init` → `index.html` a 1080x1920 con las capas:
1. Vídeo full-frame de manos y plantas (`#camera` sin PiP) + snap-zoom suave en palabras clave.
2. Subtítulos karaoke con la palabra clave en verde salvia · `references/07-subtitulos.md` + `09-efectos-basicos.md`.
3. Rótulos lo justo (pasos, datos clave) en la franja media, estilo de `estilo.md`.
4. Gráfico sencillo SOLO con datos reales (línea/barra en verde salvia sobre caja negro carbón).
5. Cold open como clip separado, antepuesto con `ffmpeg concat` (no dentro del timeline).
6. Cierre 2-3 s: fondo negro carbón, titular blanco hueso + 2ª línea verde salvia, línea verde bosque. Fase de
   comunidad: invitación a seguir/comentar ("Sígueme para más cuidados"); fase de venta: llamada a la acción que
   diga Zalo.
`lint` + `inspect` a 0 errores, y `python3 scripts/lint-timeline.py motion/index.html` sin huecos > 4 s.

## FASE 4 — QC Y ENTREGA · `references/03-sfx-y-qc.md` (sin SFX)
1. Render `--quality standard` → QC con pocos fotogramas (inicio, mitad, final, y cada rótulo): huecos, solapes,
   sincronía de subtítulos, que nada tape la planta ni caiga en el 20 % inferior → arreglar.
2. Render `--quality high` final + cold open antepuesto. H.264, AAC 128k, `+faststart`.
3. Sube a "Material a revisar (por ceo)" y entrega en el chat con la descripción para la red pedida:
   - **Instagram Reels:** 1ª línea gancho, 2-4 líneas de valor, llamada a la acción, 5-8 hashtags de nicho
     (#orquideas #phalaenopsis #cuidadoorquideas #vitrinaorquideas #plantasdeinterior).
   - **TikTok:** 1-2 frases + 3-5 hashtags.
   - **Portada:** genera siempre la portada con el modelo aprobado (ver "Portada" en Preferencias).
   - **YouTube Shorts:** título < 60 caracteres con la palabra clave al principio, 2-3 líneas de descripción.
   - **Pinterest:** título ≤ 100 caracteres con palabras de búsqueda al principio, 2-4 frases con palabras clave
     naturales, enlace de destino si existe, tablero sugerido ("Cuidado de orquídeas", "Vitrinas y terrarios").
4. Pregunta a Zalo qué cambiaría y anótalo (afinado de la v1).

## Lecciones del afinado (reel 1, 2026-12-10)
- **Descarga desde Drive:** el conector devuelve el archivo en base64 y no sirve para vídeos; pide a Zalo que
  adjunte el clip en el chat (o usa una carpeta conectada del Mac).
- **Subida a Drive:** el conector acepta como mucho ~7 MB. Sube una versión a ~1,8 Mbps
  (`-b:v 1.8M -maxrate 2M -bufsize 4M`) y entrega la versión completa en el chat.
- **Clips de WhatsApp** llegan a ~480x850: avisa de que se verán algo borrosos y pide el original del móvil.
- **Altura de subtítulos:** con objetos en el suelo, `BOTTOM = 820` (franja media) evita tapar macetas y placas.
  Comprueba en el plan dónde están los objetos y ajusta.
- **Rótulos:** chips arriba a la izquierda/derecha (`top:150px`), etiqueta pequeña en verde salvia + nombre en
  blanco hueso, sobre caja negro carbón con barra verde bosque.

## Preferencias confirmadas por Zalo (reel 1)
- **Arranque con "explosión":** el cold open (2 s) empieza con un golpe visual: destello, zoom de impacto de 1.45 a 1,
  temblor corto, anillos verde salvia/bosque que se expanden, partículas y el texto-gancho que entra de golpe.
  Plantilla Hyperframes: `assets/coldopen-explosion.html` (cambia `assets/co.mp4` y el texto). Lleva un sonido de
  impacto (`boom` + `whoosh` de `scripts/make-sfx.sh`) en esos 2 s; luego voz + música de fondo suave (abajo).
- **Subtítulos en verde:** palabras aún no dichas en verde apagado `#6E8C68`, la que suena y las ya dichas en verde
  salvia `#A8C69F` (en `build.py` del karaoke: `BASE_COLOR`/`KEYWORD_COLOR`).

- **Música de fondo (2026-12-11):** el vídeo solo con voz "se siente vacío". Por defecto, música ORIGINAL generada
  con `python3 assets/musica/generar_musica.py salida.wav <segundos>` (instrumental suave, sin derechos de nadie:
  vale para YouTube, Instagram, TikTok y Pinterest). Mezcla: entra tras el arranque (`adelay`), `volume=0.22`
  (~13 dB por debajo de la voz), `sidechaincompress` con la voz y `loudnorm` final a -14 LUFS. Si Zalo aporta un
  tema de Uppbeat/otra biblioteca, usarlo y poner el crédito que pida su licencia en la descripción.

- **Efecto "escáner" al presentar piezas/productos (2026-12-11):** cuando aparece en pantalla una pieza clave
  (placa, báscula, sensor, kit), destello suave + viñeta con brillo verde bosque + línea de escaneo verde salvia que
  barre la pantalla + 4 esquinas de visor que entran de golpe, con `whoosh` + `ding` suaves. Funciones `hud()` y
  `chip()` en `assets/reel01-main-ejemplo.html` (no depende de la posición del objeto: vale con cámara en mano).

- **Portada del Short/Reel (modelo aprobado 2026-12-11):** 1080x1920, franja superior negro carbón con
  "cuidandoorquideas" + línea verde bosque, fotograma del vídeo oscurecido, píldora verde bosque ("PARTE 1"…),
  titular grande blanco hueso con UNA palabra clave en verde salvia subrayada, y **borde verde** (marco verde bosque
  28 px + línea interior verde salvia 5 px). Script: `assets/portada/generar_portada.py` (ejemplo aprobado:
  `assets/portada/portada-ejemplo-reel01.png`). Saca el fotograma de `edicion/corte-final.mp4` (sin subtítulos):
  `ffmpeg -ss <seg> -i edicion/corte-final.mp4 -frames:v 1 f.png`, y luego
  `python3 assets/portada/generar_portada.py --frame f.png --salida portada.png --titulo "¿Una maceta|que se riega|*sola?" --etiqueta "PARTE 1"`.
  Entrégala en Drive junto al vídeo.

## Reel de referencia: línea a seguir (v4 del reel 1, aprobada 2026-12-11)
Los siguientes reels se hacen en esta línea salvo que Zalo pida otra cosa:
1. **Arranque "explosión"** de 2 s con el gancho (`assets/coldopen-explosion.html`) + `boom`/`whoosh`.
2. **Cuerpo** cortado por silencios, karaoke en verde (`BOTTOM = 820`), chips de rótulo arriba.
3. **Efecto escáner** cada vez que se presenta una pieza clave (funciones `hud()`/`chip()` de
   `assets/reel01-main-ejemplo.html`, que es la composición completa de la v4).
4. **Música original** de `assets/musica/generar_musica.py` bajo la voz, con la mezcla de arriba (-14 LUFS final).
5. **Cierre** con tarjeta final de marca (en la misma composición de ejemplo).
6. **Portada** con borde verde (`assets/portada/`).
Vídeo de referencia: archivos del proyecto `editor-video/2026-12-10_presentacion-maceta_v4.mp4` y en Drive
"Material a revisar (por ceo)" (id 1N06y8sTTIXn8KkSt1ZMZDyJCHBHLrRjK).

## Reglas que no se negocian
- Brutos intactos. Salida en `edicion/` y `motion/`, entrega en Drive.
- Corte por silencedetect (islands → cut → verify), nunca por timestamps de Whisper.
- Compuerta `verify-cut.py` (exit 0) antes de animar.
- Tratamiento propuesto según el contenido, no molde fijo; plan aprobado por Zalo antes de montar.
- Texto nunca en el 20 % inferior ni tapando lo que se enseña de la planta.
- Beat visual ≤ 4 s (`scripts/lint-timeline.py`). Cero repeticiones y cero silencios en el cuerpo.
- Máximo 50 s. Voz de Zalo + música original suave + SFX solo en arranque y escáner. Sin imágenes de IA. Datos solo reales.
- Que NO parezca hecho por IA: nada de píldoras-capítulo genéricas ni etiquetas tipo "EL PROBLEMA".
- Determinismo Hyperframes: sin `Math.random()`/`Date.now()`; `repeat` finito; timelines `paused`.
- Ahorra créditos: pocos fotogramas a baja resolución para revisar, y no rehacer sin el "ok" de Zalo.
