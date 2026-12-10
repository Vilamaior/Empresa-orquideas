# subtitulo-karaoke (Subtitulo estilo karaoke)

**Que hace:** una pildora con el texto que se esta diciendo, y dentro de ella la palabra EXACTA que suena en ese
instante cambia de color (resaltado palabra a palabra, sincronizado al habla real). **Trabajo:** el estandar de
facto de TikTok/Reels desde 2022; sube la retencion porque el ojo sigue el texto a la vez que el oido sigue la
voz. **Frases disparadoras:** "ponme subtitulos tipo karaoke", "resalta la palabra que estoy diciendo", "subtitulo
con la palabra activa en mi color".

## De donde sale el texto
Del `words.json` REAL del slot (el transcript del corte, recortado a este tramo) -- nunca un texto inventado o
tecleado a mano. Si `words.json` esta vacio o no cuadra con lo que se dice, hay que volver a transcribir el corte
(ver `01-corte-y-limpieza.md`), no escribir los subtitulos a mano.

## Entradas del slot
`assets/aroll.mp4`, `words.json` (obligatorio, con texto real), `clip.json`. No hace falta recorte de fondo. La
medicion de ancho de texto para partir lineas y ajustar el tamano de letra se hace en el propio navegador
(Hyperframes usa un canvas real), no en Python: por eso es exacta para cualquier idioma o fuente.

## Bloque CLIP (arriba de build.py)
| campo | que es | como se decide |
|---|---|---|
| `KEYWORD_COLOR`, `BASE_COLOR` | color de la palabra activa / del resto | la paleta de acento de la alumna / un gris que combine con su fondo de pildora |
| `PILL_BG` | fondo de la pildora | claro u oscuro segun el estilo de la alumna |
| `FONT` | familia tipografica | la fuente de texto de la alumna (09-efectos-basicos.md la hereda del perfil) |
| `MAX_WORDS_PER_GROUP` | palabras por pildora como mucho | 4 (mas se vuelve ilegible a tamano movil) |
| `BOTTOM` | altura del pie de la zona de subtitulos | 360px desde abajo (altura de pecho/microfono, la regla de cuidandoorquideas) |

## Interruptores
Ninguno especial.

## Orden de comandos
```
PY "SK/scripts/fx_run.py" "<slot>" measure.py      # ajusta el inicio real de cada palabra, avisa de huecos raros
# edita el bloque CLIP en build.py (normalmente solo colores/fuente)
PY "SK/scripts/fx_run.py" "<slot>" build.py
PY "SK/scripts/fx_run.py" "<slot>" hf lint
PY "SK/scripts/fx_run.py" "<slot>" hf snapshot --at 0.5,1.5,2.5
PY "SK/scripts/fx_run.py" "<slot>" hf render
PY "SK/scripts/fx_run.py" "<slot>" check.py
```
Ultimo paso: `PY "SK/scripts/fx_place.py" "<proyecto>" "<slot>"`.

## Que mirar
- El color de cada palabra cambia justo cuando se oye, no antes ni despues (check.py no puede medir esto de forma
  fiable por color -- mira y escucha un tramo a mano).
- Ninguna palabra se corta entre dos lineas de forma rara; el tamano de letra baja solo si hace falta.
- La pildora esta a la altura del pecho/microfono (nunca pegada abajo del todo, la tapa la UI de la app).

## Trampas
- `words.json` con huecos grandes entre palabras (silencios largos sin recortar) deja la pildora vacia en pantalla
  un buen rato: measure.py avisa de huecos mayores de 1.2s para que se revise el corte, no el efecto.
- No confundir con los subtitulos normales de cuidandoorquideas (`07-subtitulos.md`, generados si la alumna activo
  subtitulos en la entrevista): este es un EFECTO puntual para un tramo concreto, no el subtitulado de todo el reel.
