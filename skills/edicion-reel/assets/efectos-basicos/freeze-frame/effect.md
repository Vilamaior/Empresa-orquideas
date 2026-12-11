# freeze-frame (Fotograma congelado con etiqueta)

**Que hace:** el vídeo se congela en un instante exacto (el audio sigue) y aparece una etiqueta senalando algo en
pantalla; al terminar la pausa, sigue reproduciendose con normalidad. **Trabajo:** llamar la atencion sobre un
gesto, una expresion o un detalle justo cuando pasa. **Frases disparadoras:** "congela el video cuando haga X y
pon una etiqueta", "pausa en ese gesto con una nota", "freeze frame estilo capturas de pantalla".

## Plano que necesita
Cualquiera. Lo unico que importa es que el instante elegido NO sea un fotograma de movimiento (parpadeo, mano
cruzando la cara, cambio de postura a medias): measure.py descarta esos solo mirando el propio clip, no a ojo.

## Entradas del slot
`assets/aroll.mp4`, `clip.json`. `words.json` opcional (para anclar el congelado a una palabra). No hace falta
recorte de fondo. Solo numpy (measure.py); build.py y check.py solo ffmpeg.

## Bloque CLIP (arriba de build.py)
| campo | que es | como se decide |
|---|---|---|
| `FREEZE_AT` | cuando se congela | `'auto'` (measure.py elige el instante mas quieto y mas nitido del slot), una palabra de `words.json`, o segundos |
| `HOLD` | cuanto dura congelado | 1.5-2.0s (measure.py avisa si no cabe en el slot) |
| `LABEL` | texto de la etiqueta | la frase de la alumna sobre lo que pasa en ese instante; nunca inventada |
| `LABEL_POS` | donde sale la etiqueta | `'auto'` (centro-bajo, como en el catalogo); `(x,y)` en px si tapa algo |
| `BG`, `INK` | color de fondo y texto de la etiqueta | paleta de la alumna |

## Interruptores
`SAFE=1` guia de zona segura (solo capturas).

## Orden de comandos
```
PY "SK/scripts/fx_run.py" "<slot>" measure.py      # candidatos a congelar, ordenados de mas a menos quietos
# edita el bloque CLIP en build.py
PY "SK/scripts/fx_run.py" "<slot>" build.py SAFE=1
PY "SK/scripts/fx_run.py" "<slot>" hf lint
PY "SK/scripts/fx_run.py" "<slot>" hf snapshot --at <tiempos que build.py imprime>
PY "SK/scripts/fx_run.py" "<slot>" build.py
PY "SK/scripts/fx_run.py" "<slot>" hf render
PY "SK/scripts/fx_run.py" "<slot>" check.py
```
Ultimo paso: `PY "SK/scripts/fx_place.py" "<proyecto>" "<slot>"`.

## Que mirar
- El fotograma congelado se ve nitido, no es un fotograma de transicion entre dos poses.
- La etiqueta no tapa la cara ni sale de la zona segura (35px de los lados, 220px arriba, 450px desde abajo).
- Al terminar el `HOLD`, el vídeo retoma el movimiento sin salto brusco (el audio nunca se pausa: solo la imagen).

## Trampas
- measure.py mide movimiento por diferencia entre fotogramas sucesivos a baja resolucion: un plano muy estatico
  de por si (alguien sentado, quieto) puede dar muchos candidatos casi iguales; elige el que mejor acompane a la
  palabra que se esta diciendo en ese instante.
- `FREEZE_AT` en el primer o ultimo 0.3s del slot no deja margen para la animacion de entrada/salida de la
  etiqueta: measure.py avisa si pasa.
