# palabra-detras-cabeza (Palabra gigante detras de la cabeza)

**Que hace:** una palabra enorme aparece en el centro del encuadre, con la parte de abajo tapada por la silueta
de la alumna (necesita recorte de fondo real: no es un truco de capas sin recortar, es composicion de verdad).
**Trabajo:** dar peso visual a UNA palabra clave sin tapar la cara. **Frases disparadoras:** "pon la palabra X
gigante detras de mi", "quiero mi palabra clave de fondo, tapada por mi cuerpo", "efecto tipografico tipo pared
de palabras".

## Unico de los 10 que necesita recorte de fondo real
Este es el unico de los 7 efectos nuevos que necesita `cutout: layer` (phone-mockup, chart-grow y orbit, los 3
que vienen de reel-edita-studio, tambien lo necesitan). Hace falta tener hecho `PY setup_matting.py` una vez
(ver `02-diagnostico-entorno.md`).

## Plano que necesita
- **Plano:** medio o entero, con la cabeza mas o menos centrada y algo de pared libre arriba.
- **Camara:** fija o con deriva pequena (la palabra no seria glued a la pared, va fija en pantalla).
- **Recorte:** OBLIGATORIO y limpio; un recorte con ruido en los bordes del pelo hace que la palabra "sangre" por
  los lados de la silueta.
- **Lo que lo rompe:** un plano muy cerrado (la cabeza no deja sitio para que la palabra se lea entera arriba);
  una palabra demasiado larga para 1080px incluso al tamano minimo.

## Entradas del slot
`assets/aroll.mp4`, `assets/subject.webm` (recorte REQUERIDO), `clip.json`. `words.json` opcional (para anclar
`WORD_AT`).

## Bloque CLIP (arriba de build.py)
| campo | que es | como se decide |
|---|---|---|
| `WORD` | la palabra (o frase corta de 1-2 palabras) | la idea clave de la alumna; nunca inventada |
| `FONT_SIZE` | tamano de letra | `'auto'` (measure.py calcula el mas grande que cabe en 1080px con margen) |
| `TOP` | altura donde empieza el texto | `'auto'` (measure.py la coloca para que la parte de abajo de la letra quede sobre el pecho/hombros de la silueta) |
| `INK` | color del texto | paleta de la alumna (oscuro sobre fondo claro, claro sobre fondo oscuro -- measure.py sugiere segun el brillo de la pared) |
| `WORD_AT`, `HOLD` | cuando aparece y cuanto dura | `'auto'` = desde el principio del slot, toda su duracion; o una palabra de `words.json` |

## Interruptores
`SAFE=1` guia de zona segura (solo capturas).

## Orden de comandos
```
PY "SK/scripts/fx_run.py" "<slot>" measure.py      # silueta real: altura de cabeza/hombros, tamano de letra sugerido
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
- La palabra se lee entera (no se sale de los 1080px).
- La parte de abajo de la letra queda realmente detras del cuerpo en la mayoria de fotogramas (si la silueta es
  mas baja o mas alta de lo medido, measure.py avisa para que se ajuste `TOP` a mano).
- Sin halo ni recorte sucio donde la silueta tapa la letra (si lo hay, el recorte de fondo necesita mejorar, no
  el efecto).

## Trampas
- Una silueta que se mueve mucho horizontalmente durante el slot puede dejar la letra sin tapar en algunos
  fotogramas: elige un tramo donde la alumna este relativamente quieta.
- `FONT_SIZE` manual sin pasar por `'auto'` puede sacar la palabra de los 1080px: measure.py avisa si se la has
  fijado demasiado grande.
