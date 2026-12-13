# before-and-after (Antes y despues)

**Que hace:** el clip en bruto se ve tal cual, y una linea de barrido con un tirador redondo entra y, en la
palabra de pago, cruza de izquierda a derecha dejando a la vista la version "editada" del mismo instante (grado
de color, un poco de contraste/empuje). **Trabajo:** demostrar una transformacion o un resultado sin cortar a otro
plano. **Frases disparadoras:** "haz un barrido antes/despues en esta frase", "ensena el antes y el despues del
mismo clip", "efecto comparador tipo reforma".

> Esta es la version propia de Raquel (barrido con un solo mecanismo CSS, sin dependencias de ningun plugin de
> edicion). No lleva recorte de fondo: compara la MISMA toma dos veces, con un tratamiento distinto, no un
> "antes" y un "despues" de dos vídeos distintos (para eso esta `split-screen`).

## Plano que necesita
Cualquiera; el barrido funciona sobre cualquier encuadre porque las dos mitades son el mismo fotograma a fotograma.

## Entradas del slot
`assets/aroll.mp4`, `words.json` (para anclar `COMMIT` a una palabra), `clip.json`. No hace falta recorte de fondo.

## Bloque CLIP (arriba de build.py)
| campo | que es | como se decide |
|---|---|---|
| `COMMIT` | palabra de pago: el barrido cruza aqui | una palabra de `words.json`, o segundos |
| `WIPE_AT` | segundos desde el inicio del slot en que arranca el barrido | `'auto'` = 0.3s antes de `COMMIT` |
| `REST_SPLIT` | hasta donde llega el barrido (0-100%) | 100 = revela todo; menos si quieres dejarlo a medias |
| `LABELS` | las dos etiquetas | `('ANTES', 'DESPUES')` o las palabras propias de la alumna; nunca un numero o resultado que no diga ella |
| `ACCENT` | color del tirador y la etiqueta "despues" | paleta de la alumna |
| `AFTER_GRADE` | filtro CSS del lado "despues" | p. ej. `'contrast(1.18) saturate(1.16)'`; este filtro ES el efecto |

## Interruptores
Ninguno especial.

## Orden de comandos
```
PY "SK/scripts/fx_run.py" "<slot>" measure.py      # localiza COMMIT, comprueba tiempo antes/despues
# edita el bloque CLIP en build.py
PY "SK/scripts/fx_run.py" "<slot>" build.py
PY "SK/scripts/fx_run.py" "<slot>" hf lint
PY "SK/scripts/fx_run.py" "<slot>" hf snapshot --at 0.2,1.5,3.0
PY "SK/scripts/fx_run.py" "<slot>" hf render
PY "SK/scripts/fx_run.py" "<slot>" check.py
```
Ultimo paso: `PY "SK/scripts/fx_place.py" "<proyecto>" "<slot>"`.

## Que mirar
- Un solo barrido limpio, sin salto de fotograma donde pasa la linea (si salta, las dos pistas de vídeo no estan
  bien sincronizadas: revisa que ambas usen `assets/aroll_b.mp4`/`assets/aroll.mp4`, el mismo material).
- El cambio se nota a tamano de movil; si no, sube `AFTER_GRADE`.
- Las etiquetas caben dentro de la zona segura y no tapan la cara.

## Trampas
- Dos `<video>` sobre el MISMO archivo se fusionan en el renderizador: por eso build.py copia `assets/aroll.mp4` a
  `assets/aroll_b.mp4` para el lado "despues" (misma toma, archivo distinto).
- `COMMIT` en el primer 0.3s del slot no deja tiempo para el barrido: measure.py avisa.
- `AFTER_GRADE` es solo un filtro CSS de imagen: no corrige nada que la toma no tuviera ya (igual que
  `teal-and-orange`).
