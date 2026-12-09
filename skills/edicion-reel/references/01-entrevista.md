# FASE A — Entrevista (8 bloques)

Objetivo: sacar el **perfil de estilo** que define la skill de edición personal. Reglas:

- **Una decisión cada vez.** No sueltes las 30 preguntas de golpe. Avanza bloque a bloque.
- **Lenguaje claro**, ejemplos concretos, y **una recomendación** en cada punto (la persona puede no ser técnica).
- Si alguien no sabe qué contestar (típico en colores/tipografías), **ofrece elegir por él** con 2-3 propuestas.
- Acepta respuestas en lenguaje natural y tradúcelas al esquema.
- Al final: **resume el perfil en una tabla**, confirma, y guarda `perfil.json`.

Cada pregunta indica **→ campo** del `perfil.json`.

---

**Regla de oro de esta fase:** ningún término se pregunta "en seco". Antes de cada opción con nombre técnico, suéltala en una frase de andar por casa con un ejemplo que se pueda visualizar ("como cuando..."), y solo entonces preguntas. Los textos entre paréntesis de abajo son la explicación que le das a la persona, no jerga que se lee tal cual.

## Bloque 1 · Qué editas

1. **¿Qué tipo de vídeos vas a editar principalmente?** → `contenido.tipo`
   - **Cara a cámara**: hablas tú directamente al objetivo, como si hablaras con un amigo.
   - **Enseñando la pantalla del ordenador** (a esto se le llama "screenshare" o "demo"): grabas lo que haces en tu pantalla, con o sin tu cara.
   - **Sin aparecer tú** (se llama "faceless"): solo se oye tu voz mientras se ven imágenes, capturas o vídeos de apoyo.
   - **Mixto**: combinas varias de las anteriores según el vídeo.
2. **¿Para qué son estos vídeos?** → `contenido.finalidad`
   - **Contenido para educar o dar a conocer tu marca** (a esto se le llama "contenido orgánico"): son los vídeos que publicas en redes para que te conozcan.
   - **Vídeos pensados para vender algo directamente** (publicidad).
   - **Material de tu propio curso o formación**: lecciones o clases grabadas para tus alumnos, no para publicar en redes.
   - O una combinación de las anteriores.
   - *Si dice publicidad:* pregunta si quiere un **cierre fijo con una llamada a la acción** (a esto se le llama "endcard" o "CTA": la pantalla final con tu oferta, tu web, o un "link en mi perfil") → `contenido.cta`
   - *Si usa el editor tanto para redes como para su curso:* avisa de que el ritmo y el tratamiento suelen ser distintos (un vídeo de curso no necesita el mismo cold open de impacto ni la misma velocidad ágil que un reel de captación) — puede convenirle tratarlo casi como dos perfiles distintos dentro de la misma skill, o al menos organizar la entrega (Bloque 7) en carpetas separadas por sistema.
3. **¿Dónde publicas estos vídeos?** → `contenido.plataformas` (Instagram Reels / TikTok / YouTube Shorts / varias)
4. **¿Cómo son tus grabaciones antes de editar** (a la grabación sin editar se le llama "el bruto")? → `contenido.bruto`
   - Largas, con varias tomas repetidas y algún error (necesitas un corte fuerte que limpie mucho) · Ya bastante limpias, casi listas · Clips sueltos que hay que unir
5. **¿En qué idioma hablas en tus vídeos?** → `contenido.idioma` (esto afecta a cómo se transcribe tu voz y a los subtítulos)

## Bloque 2 · Cómo sales en pantalla

6. **¿Apareces tú en cámara en tus vídeos?** → `pantalla.aparece` (sí / no / a veces)
7. **Si apareces, ¿cómo prefieres que se vea?** → `pantalla.formato` — explica las 4 opciones con ejemplos antes de preguntar:
   - **Pantalla completa**: tu cámara ocupa toda la pantalla, como una videollamada normal.
   - **PiP** (viene de "picture-in-picture", imagen dentro de imagen; es como cuando en las noticias hay un intérprete de lengua de signos en una esquina, o como cuando en un vídeo de gaming se ve la cara del jugador en un círculo pequeño mientras de fondo se ve el juego): tu cámara aparece pequeña, flotando en una esquina, con otra cosa de fondo (una captura, un gráfico, etc.).
   - **Pantalla partida** (se le llama "split"): la pantalla se reparte en dos mitades, tú en un lado y lo que ilustras en el otro, como una entrevista de televisión con dos invitados en pantalla a la vez.
   - **Alternar**: cambias entre las anteriores según lo que convenga en cada momento del vídeo.
8. **Si enseñas tu pantalla de ordenador** (screenshare): ¿quieres tu cara en pequeño encima (PiP, la explicación de arriba), o solo se ve la pantalla sin tu cara? → `pantalla.screenshare`
9. **Si eliges PiP, ¿en qué esquina prefieres tu cámara?** → `pantalla.pip_pos` (abajo a la derecha por defecto, es la posición más habitual / u otra esquina)

## Bloque 3 · Identidad visual (lo que sustituye al estilo del autor original)

10. **Tus colores de marca.** Dame 2-4 (puedes pegar los códigos de color si los tienes — se llaman "hex", tipo `#FF6A00` —, o simplemente decir "no sé"). → `marca.colores` (`{base, fondo, acento, texto}`)
    - Si no sabe: propón 2-3 combinaciones de colores ya pensadas (p. ej. "oscuro y cálido con un toque ámbar", "claro tipo revista con un toque azul", "blanco y negro con un toque neón") y deja que elija la que más le guste, con un ejemplo visual si puedes describirlo.
11. **Tipografías** (el tipo de letra que se usa en los textos del vídeo). ¿Tienes ya un tipo de letra que uses en tu marca, o prefieres que te recomiende yo? → `marca.fuentes` (`{display, texto}`)
    - Recomendación segura si no sabe: un tipo de letra con carácter para los títulos grandes + una letra sencilla y clara para el texto normal.
12. **¿Tienes un logo o una marca de agua** (tu nombre o símbolo pequeño que aparece siempre en el vídeo, como el logo de un canal de televisión en una esquina)? ¿Dónde quieres que aparezca? → `marca.logo` (`{tiene, archivo, posicion}`)
13. **¿Cómo describirías el estilo general que quieres?** → `marca.estetica` — dale ejemplos con palabras sencillas: sobrio y elegante · con mucha energía y punch · minimalista y limpio · colorido y divertido
14. **¿Hay algún creador cuyo montaje de vídeo te gusta** y quieres usarlo como referencia (sin copiarlo idéntico, solo como inspiración)? → `marca.referencia`
    - Si da una URL y existe la skill `/analiza-edicion`, ofréce extraer ese estilo con ella y usarlo como base. Si no, anota la descripción.

## Bloque 4 · Ritmo y energía

15. **¿Prefieres una edición rápida y ágil, o con más pausas y aire?** → `ritmo.velocidad` (ágil-rápido / media / con aire-pausado)
16. **¿Quieres un arranque de impacto** (se llama "cold open": los primeros 1-3 segundos del vídeo, antes incluso de saludar, enseñan ya el resultado o el gancho más fuerte, para que quien lo vea no siga haciendo scroll)? → `ritmo.cold_open` (sí, recomendado / no)
17. **¿Quieres música de fondo, solo pequeños efectos de sonido (como un "pop" al aparecer un texto), o nada?** → `ritmo.musica` (con música / solo efectos de sonido sutiles / nada)
18. **Si eliges efectos de sonido** (a esto se le llama "SFX"): ¿los quieres sutiles (apenas se notan) o marcados (se notan claramente)? → `ritmo.sfx` (sutiles / marcados / ninguno)

## Bloque 5 · Cómo ilustras lo que dices

19. **¿Quieres capturas o imágenes reales de apoyo** (a esto se le llama "B-roll": son las imágenes que aparecen de fondo mientras hablas — capturas de una web, el logo de una marca que mencionas, una foto de producto)? → `broll.real` (sí → activa una herramienta llamada firecrawl / no)
20. **¿Quieres que se generen imágenes con inteligencia artificial** (para portadas o ideas visuales que no existen como foto real)? → `broll.ia` (sí → activa fal.ai, que **es de pago** / no)
21. **¿Vas a aportar tú tus propias imágenes o clips** para usar de apoyo? ¿Cómo los vas a entregar (en qué carpeta)? → `broll.propios` (`{usa, carpeta}`)
22. **¿Quieres frases animadas que aparecen en pantalla** (rótulos, a veces llamado "texto cinético")? → `broll.rotulos` (mucho / lo justo / nada)
23. **¿Quieres gráficas o esquemas** (por ejemplo una barra que sube, o un diagrama con flechas)? → `broll.dataviz` (sí / no)
24. **¿Quieres incluir en tu skill la capacidad de que haga alguno de estos efectos de video?** Pregunta explícita,
    por nombre, no la des por respondida con lo de arriba. Para que elija con criterio dale LAS DOS cosas a la vez:
    - **El catálogo en vídeo real:** `catalogo-efectos/catalogo-visual.html` (enlace dentro de la pestaña "Edición
      de vídeo" de los apuntes de la sesión — usa esa ruta tal cual, no inventes otra ni la cambies de sitio).
    - **La lista en texto** (por si no tiene el enlace a mano o prefiere leer):
      1. **Mockup de móvil** — un móvil 3D entra a tu lado y reproduce una pantalla (tuya o una tarjeta con tus palabras).
      2. **Gráfico que crece** — una línea se dibuja en la pared detrás tuyo y despega en tu color justo en la palabra que digas.
      3. **Tarjeta de título** — una pantalla de texto (antetítulo + titular) se ve unos segundos y funde con el vídeo.
      4. **Fotograma congelado con etiqueta** — el vídeo se congela en un instante exacto y aparece una nota señalando algo.
      5. **Antes y después** — el clip en bruto se ve y, en la palabra de pago, un barrido revela la versión "editada" del mismo instante.
      6. **Pantalla dividida** — dos instantes de tu propio vídeo, lado a lado, para comparar sin cortar ninguno.
      7. **Teal and orange** — el filtro de color de cine (sombras azul/turquesa, piel en naranja).
      8. **Subtítulo karaoke** — resalta la palabra exacta que se está diciendo en cada instante.
      9. **Palabra gigante detrás de la cabeza** — una palabra enorme con la parte de abajo tapada de verdad por tu silueta (necesita recorte de fondo).
      10. **Órbita** — tus propias portadas de reel giran a tu alrededor en una órbita (necesita recorte de fondo + tus
          propias portadas, mínimo 4; plano centrado, con la barbilla por encima de ~y1000 para que quepa una tarjeta).
    - Puede elegir ninguno, uno o varios; no hace falta explicarle el mecanismo técnico (medición/recorte de fondo),
      solo el resultado visual de cada uno. → `efectos.incluidos` (lista de keys: `phone-mockup`, `chart-grow`,
      `title-card`, `freeze-frame`, `before-and-after`, `split-screen`, `teal-and-orange`,
      `subtitulo-karaoke`, `palabra-detras-cabeza`, `orbit`; `[]` si no quiere ninguno)
    - Si elige `phone-mockup`, `chart-grow`, `palabra-detras-cabeza` u `orbit`, avisa en una frase de que esos 4
      necesitan "recortar" su silueta del fondo (una descarga única de ~105 MB la primera vez, gratis): lo resuelve
      la Fase B, aquí solo se anota la elección.

## Bloque 6 · Texto en pantalla

25. **¿Quieres subtítulos?** Si sí: ¿con alguna palabra clave resaltada en tu color, o subtítulos normales sin resaltar nada? → `texto.subtitulos` (siempre, con palabra-clave resaltada en tu acento / siempre normales / no)
    - *Regla fija del motor (no se pregunta, se aplica):* todo el texto va **a la altura del micrófono/pecho**, nunca pegado al borde inferior — la propia app de Reels/TikTok tapa con sus botones el tercio de abajo de la pantalla.
26. **Si eliges resaltar palabras:** ¿qué tipo de palabras quieres que se resalten? → `texto.keywords_tipo` (cifras / nombres de marca / conceptos potentes / todas)

## Bloque 7 · Entrega

27. **¿A qué tamaño quiere salir el vídeo final?** → `entrega.resolucion` (heredar el tamaño de tu grabación original = recomendado / forzar un tamaño concreto de reel)
28. **¿Dónde quieres que se guarden los vídeos ya montados?** → `entrega.carpeta` (la carpeta de tu ordenador donde quieres que aparezcan)
   - *Si en la pregunta 2 dijo que edita para redes Y para su propio curso a la vez:* pregunta si quiere carpetas de entrada/salida SEPARADAS para cada sistema (p. ej. una para contenido de captación/redes y otra para material de producción del curso), en vez de mezclarlo todo en un solo sitio. Anótalo como dos rutas si es que sí, en vez de forzar `entrega.carpeta` a un único valor.
29. **¿Cómo prefieres revisar el resultado final** antes de darlo por bueno? → `entrega.revision` (verlo tú misma en tu ordenador / que te avise cuando esté listo / etc.)

## Bloque 8 · Control y automatización

30. **¿Quieres que se active un control de calidad automático** (una revisión final que comprueba que no hay repeticiones ni nada que "huela a hecho con IA" antes de dártelo por terminado)? → `control.revisor` (sí, recomendado / no)
31. **¿Cuánto quieres que te consulte durante el proceso** frente a que decida ella sola y te enseñe el resultado ya hecho? → `control.autonomia` (me consulta en cada paso / decide y me enseña el resultado)

---

## Esquema `perfil.json`

Guarda en la carpeta de trabajo. Ejemplo con valores:

```json
{
  "marca_slug": "lucia-ia",
  "marca_nombre": "Lucía IA",
  "contenido": {
    "tipo": "cara-a-camara",
    "finalidad": "organico",
    "_finalidad_valores_posibles": "organico | publicidad | curso | combinacion (ver Bloque 1, pregunta 2)",
    "cta": null,
    "plataformas": ["reels", "tiktok"],
    "bruto": "largas-con-tomas",
    "idioma": "es"
  },
  "pantalla": {
    "aparece": "si",
    "formato": "pip",
    "screenshare": "pip-encima",
    "pip_pos": "abajo-dcha"
  },
  "marca": {
    "colores": { "base": "#0E1116", "fondo": "#0E1116", "acento": "#F5A623", "texto": "#F7F7F2" },
    "fuentes": { "display": "Fraunces", "texto": "Inter" },
    "logo": { "tiene": true, "archivo": "assets/logo.png", "posicion": "arriba-dcha" },
    "estetica": "sobria-editorial",
    "referencia": null
  },
  "ritmo": { "velocidad": "agil", "cold_open": true, "musica": "solo-sfx", "sfx": "sutiles" },
  "broll": {
    "real": true, "ia": false,
    "propios": { "usa": true, "carpeta": "assets/mios" },
    "rotulos": "lo-justo", "dataviz": false
  },
  "efectos": { "incluidos": ["freeze-frame", "subtitulo-karaoke"] },
  "texto": { "subtitulos": "resaltado", "keywords_tipo": ["cifras", "marcas"] },
  "entrega": { "resolucion": "heredar", "carpeta": "reels", "revision": "local" },
  "_entrega_carpeta_nota": "si finalidad = combinacion y quiere carpetas separadas, 'carpeta' pasa a ser un objeto {captacion: '...', produccion: '...'} en vez de un string único",
  "control": { "revisor": true, "autonomia": "consulta" },
  "_deps_necesarias": ["ffmpeg", "node", "hyperframes", "groq"]
}
```

`_deps_necesarias` lo rellenas TÚ derivándolo de las respuestas (ver `02-diagnostico-entorno.md`): firecrawl solo si `broll.real`, fal solo si `broll.ia`, numpy/Pillow/scipy si `efectos.incluidos` no está vacío, onnxruntime además si incluye `phone-mockup`, `chart-grow`, `palabra-detras-cabeza` u `orbit`.
