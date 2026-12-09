# title-card (Tarjeta de titulo)

**Que hace:** una pantalla de texto (antetitulo pequeno, titular grande, marca al pie) se queda unos segundos y
luego funde con el vídeo real. **Trabajo:** anunciar una idea o un capitulo antes de seguir, estilo editorial.
**Frases disparadoras:** "abre con una tarjeta de titulo que diga X", "pon un cartel antes del video con la idea
principal", "estilo Tarantino, texto antes de arrancar".

## Plano que necesita
No hace falta nada especial del plano: la tarjeta tapa el vídeo entero al principio. Lo unico que importa es que
el tramo del slot sea mas largo que `CARD_DURATION + CROSSFADE` (si no, measure.py avisa).

## Entradas del slot
`assets/aroll.mp4`, `clip.json`. No hace falta `words.json` ni recorte de fondo. Fuente: Georgia/Times (titular) +
Helvetica (antetitulo/pie) del sistema -- sin descargas.

## Bloque CLIP (arriba de build.py)
| campo | que es | como se decide |
|---|---|---|
| `KICKER` | antetitulo pequeno, mayusculas | una palabra o frase corta que de contexto; `''` lo quita |
| `HEADLINE` | lineas del titular (lista de strings) | 2-4 lineas cortas, la idea central. measure.py avisa si una linea es demasiado ancha para 880px a 104px |
| `FOOTER` | marca al pie | nombre/marca de la alumna, o `''` |
| `CARD_DURATION` | segundos que se ve la tarjeta sola | 2.0-3.0 (measure.py sugiere uno si el slot es corto) |
| `CROSSFADE` | segundos de cruce tarjeta/video | 0.5 |
| `BG`, `INK` | fondo de la tarjeta, color del texto | los de la paleta de la alumna (nunca los del autor original) |

## Interruptores
`SAFE=1` guia de zona segura (solo capturas).

## Orden de comandos (PY y SK = los de SKILL.md del proyecto; `<slot>` = la carpeta del slot)
```
PY "SK/scripts/fx_run.py" "<slot>" measure.py      # cabe la tarjeta? cabe el titular?
# edita el bloque CLIP en build.py
PY "SK/scripts/fx_run.py" "<slot>" build.py SAFE=1
PY "SK/scripts/fx_run.py" "<slot>" hf lint
PY "SK/scripts/fx_run.py" "<slot>" hf snapshot --at 0.3,1.2,2.4,3.0
PY "SK/scripts/fx_run.py" "<slot>" build.py
PY "SK/scripts/fx_run.py" "<slot>" hf render
PY "SK/scripts/fx_run.py" "<slot>" check.py
```
Ultimo paso: `PY "SK/scripts/fx_place.py" "<proyecto>" "<slot>"`.

## Que mirar
- El titular no se corta ni se sale de los 880px de ancho a 104px de letra (measure.py lo mide antes de renderizar).
- El cruce no dura tan poco que parezca un corte seco, ni tanto que se vea el video fantasma debajo de la tarjeta
  demasiado tiempo.
- `FOOTER` vacio no deja un hueco raro abajo (el CSS ya lo contempla).

## Trampas
- Si `CARD_DURATION + CROSSFADE` es mayor que la duracion del slot, build.py para con un aviso: acorta la tarjeta
  o alarga el tramo con `fx_new.py --from/--to`.
- Nunca el nombre ni la paleta del autor original de Pepillo: `BG`/`INK`/`FOOTER` siempre de la alumna.
