# efectos-basicos — 10 efectos medidos de verdad (no recetas a mano)

Banco de 10 efectos reutilizables para las skills hijas de Pepillo. A diferencia del motor "a mano" de
`motor-refs/02-motion-graphics.md` (el agente escribe el GSAP mirando el vídeo a ojo), cada efecto de aqui es un
**slot**: `measure.py` mide el clip real de la alumna (palabras, silueta, brillo, movimiento...), `build.py`
genera la composicion a partir de esa medida (nunca de numeros fijos) y `check.py` verifica el render terminado.

Mecanismo compartido en `scripts/` (`fx_new.py`, `fx_run.py`, `fx_place.py`, `fxlib.py`, `fxenv.py`, `rvm_cut.py`,
`setup_matting.py`): ver `references/09-efectos-basicos.md` (generado solo si la alumna eligio efectos en la
entrevista) para el paso a paso completo con rutas reales de su proyecto.

## Los 10, en espanol llano

| Efecto | Que hace | Necesita del plano | Frases disparadoras |
|---|---|---|---|
| **Mockup de movil** (`phone-mockup`) | Un movil 3D dibujado entra al lado tuyo y reproduce una pantalla (tuya o una tarjeta con tus palabras); un dedo toca la pantalla cuando lo dices. | Recorte de fondo. Plano medio o entero (uno cerrado funciona con el movil mas pequeno). | "pon un movil al lado mio con la pantalla de la app", "muestra esta captura en un movil mientras hablo" |
| **Grafico que crece** (`chart-grow`) | Una linea se dibuja en la pared detras tuyo y despega en el color de acento justo en la palabra que digas. | Recorte de fondo. Pared libre a un lado. | "pon un grafico detras mio que suba cuando diga crecimiento", "dibuja una linea que despegue en esta palabra" |
| **Orbita** (`orbit`) | Tus propias portadas de reel giran a tu alrededor en una orbita. | Recorte de fondo + tus propias portadas (minimo 4). Plano centrado, barbilla por encima de ~y1000. | "pon mis reels orbitando a mi alrededor", "que mis portadas giren mientras hablo" |
| **Tarjeta de titulo** (`title-card`) | Una pantalla de texto (antetitulo + titular + marca) se ve unos segundos y funde con el vídeo. | Nada especial. | "abre con una tarjeta que diga la idea principal", "pon un cartel de titulo antes de arrancar" |
| **Fotograma congelado con etiqueta** (`freeze-frame`) | El vídeo se congela en un instante exacto (el audio sigue) y aparece una etiqueta senalando algo. | Nada especial (measure.py busca el instante mas quieto y nitido solo). | "congela el video en ese gesto y pon una nota", "pausa con una etiqueta ahi" |
| **Antes y despues** (`before-and-after`) | El clip en bruto se ve y, en la palabra de pago, un barrido revela la version "editada" del mismo instante (grado de color). | Nada especial. (Version propia, sin recorte de fondo; para comparar DOS clips distintos a la vez, usa `split-screen`.) | "haz un barrido antes/despues en esta frase", "ensena el antes y el despues del mismo clip" |
| **Pantalla dividida** (`split-screen`) | Dos instantes distintos del MISMO vídeo en bruto, uno arriba y otro abajo, a la vez. | Nada especial. | "pon dos momentos lado a lado para comparar", "pantalla dividida entre la toma en bruto y el resultado" |
| **Teal and orange** (`teal-and-orange`) | Filtro de color de cine: sombras azul/turquesa, piel en naranja. | Nada especial (measure.py ajusta la fuerza segun el brillo real). | "ponle el grado teal and orange a este tramo", "dale un look de pelicula" |
| **Subtitulo karaoke** (`subtitulo-karaoke`) | Pildora de texto con la palabra EXACTA que suena resaltada, sincronizada de verdad al habla. | `words.json` real del corte (no texto a mano). | "ponme subtitulos tipo karaoke", "resalta la palabra que estoy diciendo" |
| **Palabra gigante detras de la cabeza** (`palabra-detras-cabeza`) | Una palabra enorme en el centro, con la parte de abajo tapada de verdad por tu silueta. | Recorte de fondo. Cabeza mas o menos centrada. | "pon mi palabra clave gigante detras de mi", "palabra tapada por mi cuerpo" |

10 filas, 10 efectos (`index.json` trae la lista limpia de las keys).

## Los 4 que necesitan recorte de fondo (cutout)
`phone-mockup`, `chart-grow`, `orbit`, `palabra-detras-cabeza`. El recorte usa RobustVideoMatting por CPU (lento,
~1-2s por fotograma) y una descarga de ~105 MB una sola vez (`scripts/setup_matting.py`). Es opt-in: solo se pide
si la alumna eligio alguno de estos 4 en la entrevista (ver `02-diagnostico-entorno.md`).

## Verificacion con render real (2026-10-22)
`setup_matting.py` se corrio de verdad (instala scipy+onnxruntime juntos y descarga el modelo: sin el bug de
reel-edita-studio donde solo instalaba scipy). Los 4 efectos de cutout se montaron en slots de prueba con metraje
real (staging local, nunca contra Drive) y se corrieron de principio a fin (measure/prep -> build -> hf lint ->
hf snapshot -> build limpio -> hf render -> check.py), con inspeccion real del canal alfa (no solo "sin error"):
- **`palabra-detras-cabeza`**: OK. Importante para quien toque este codigo: `assets/subject.webm` SOLO enseña su
  canal alfa real si se decodifica con `ffmpeg -c:v libvpx-vp9 -i ...` puesto ANTES de `-i`; sin ese decoder forzado
  (ej. `ffprobe` normal, o `ffmpeg -i` a secas) ffmpeg usa el decoder nativo de vp9 en esta maquina y entrega el vídeo
  como si fuera opaco (alfa plano a 255) aunque el recorte este bien. measure.py/check.py de este efecto ya lo hacen
  bien. Render limpio, check.py 100% de fotogramas con la palabra tapada por la silueta.
- **`phone-mockup`**: OK tras arreglar un falso positivo en su propio `check.py` (ver abajo). Render limpio, telefono
  dentro de zona segura, tap sin la cabeza delante.
- **`chart-grow`**: OK con plano medio (en el clip de prueba muy cerrado da, correctamente, `NO OPEN WALL` — no es
  un bug, es el efecto negandose con una toma sin pared libre). Con un plano menos cerrado del mismo rodaje: grafico
  bien pegado a la pared, recorte limpio, check.py en verde.
- **`orbit`: arreglado y verificado (2026-10-22, segunda pasada).** Causa real confirmada leyendo `prep.py`: la
  deteccion de "donde esta la cabeza/hombros" leia UN solo fotograma (el mas alto + el ancho que sigue hacia abajo),
  y una mano levantada o apoyada cerca de la cara en ESE fotograma se fusiona con la silueta de la cabeza (estan
  conectadas por el brazo en el canal alfa), ensanchando o alargando la "cabeza" medida hasta cubrir casi todo el
  encuadre. El arreglo (en `orbit/prep.py`, funcion `head_of` + `measure`): la caja de cabeza/hombros ahora se lee de
  la silueta MAYORITARIA a lo largo de todo el tiempo en pantalla del anillo (el pixel que esta presente en mas de
  la mitad de los fotogramas), no de un fotograma suelto — una mano que entra y sale de encuadre esta en minoria y
  desaparece de esa mascara, mientras que la cabeza y los hombros, que apenas se mueven, sobreviven intactos. El
  seguimiento por fotograma (para FOLLOW y para el aviso de "tarjeta toca la cara") queda ademas restringido a un
  entorno de esa caja estable, para que una mano que se sale del ancho de la cabeza tampoco la secuestre.
  Verificado: (1) comparacion directa ANTES/DESPUES sobre los clips reales `20260805_110251.mp4` y
  `VID-20260805-WA0010.mp4` — la caja de cara ANTES llegaba a medir prácticamente el ancho completo del fotograma
  (0 a 1076 px) y hasta 1660-1924 px de alto por culpa de las manos; DESPUES da una caja ajustada y estable,
  confirmada visualmente comparando la mascara de silueta mayoritaria contra la caja vieja y la nueva. (2) **Render
  real de principio a fin** (measure/prep -> build -> hf lint -> hf render) sobre el mismo metraje de gestos
  reencuadrado (escalado+con margen para cumplir el "barbilla por encima de y1000" que pide el efecto, ya que los 6
  clips brutos de este rodaje concreto estan grabados en plano muy cerrado): inspeccionando los fotogramas
  renderizados a lo largo de todo el hold, las tarjetas quedan siempre por debajo de la barbilla, incluso con las
  manos juntas justo debajo de la cara en varios fotogramas — ningun cruce. (3) Limitacion real, NO relacionada con
  este bug, que sigue en pie: los 6 clips brutos de `_ARCHIVO/Videos_Reels/` de este rodaje (incluido
  `VID-20260805-WA0010.mp4`) estan grabados en plano de selfie muy cerrado (barbilla hacia y1340-1584, no hay hueco
  para una tarjeta entre la barbilla y la zona segura) — `prep.py` lo rechaza correctamente con "the face reaches
  down to y ...: this shot is too close for orbit" sobre la medida YA correcta, no por confusion con las manos.
  Para estrenar `orbit` con metraje real hace falta grabar un plano medio/abierto (barbilla por encima de ~y1000),
  como ya pedia `orbit/effect.md`. Vuelve a `efectos.incluidos` en `references/01-entrevista.md`.

**Bug real encontrado y arreglado:** `phone-mockup/check.py` comparaba el primer/ultimo fotograma del render contra
el clip en bruto con un umbral fijo (`mean < 2.0`), pero el propio render de HyperFrames reintroduce ruido de
recodificacion de ~2.6-3.0 de media incluso en fotogramas sin ningun efecto encima (confirmado comparando varios
fotogramas "limpios" del mismo render). `chart-grow/check.py` ya resuelve esto bien con un "suelo de recodificacion"
calculado por render (`diff.min() + .4`) en vez de un numero fijo. Se aplico la misma logica a `phone-mockup/check.py`
y se volvio a correr sobre el render real: paso de `RESULT: !! fix the lines marked` a `RESULT: numbers OK`.

## Como se usa un efecto (resumen; el detalle completo esta en `references/09-efectos-basicos.md` generado)
1. `fx_new.py <efecto> --project <carpeta-del-video> --from S --to S` monta el slot.
2. Se lee `<slot>/effect.md`, se rellena el bloque CLIP de `build.py` con los datos REALES que measure.py midio.
3. Se corren los comandos de `effect.md` con `fx_run.py` (measure -> build -> lint -> snapshot -> build -> render -> check).
4. `fx_place.py <carpeta-del-video> <slot>` coloca el render en `motion/assets/fx/` y deja las instrucciones
   exactas para engancharlo en `motion/index.html` (una capa de vídeo mas sobre la camara, visible solo en su
   ventana de tiempo — Pepillo compone en el navegador, no reconstruye el vídeo con ffmpeg).

## Que falta/decisiones de diseño
- Ninguno de los 10 trae su propio banco de sonidos: corren con `SFX=0` por defecto. El sonido del reel lo pone
  el paso de SFX que ya tiene Pepillo (`03-sfx-y-qc.md`), aparte.
- `orbit` no trae `check.py` (tampoco lo traia en reel-edita-studio): revisa el render a ojo con los `hf snapshot`.
