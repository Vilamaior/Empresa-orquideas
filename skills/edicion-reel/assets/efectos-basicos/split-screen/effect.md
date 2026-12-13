# split-screen (Pantalla dividida)

**Que hace:** dos planos simultaneos lado a lado (o uno arriba, uno abajo), cada uno tomado de un instante
distinto del vídeo en bruto de la alumna, con una linea divisoria y una etiqueta en cada mitad. **Trabajo:**
comparar o reaccionar sin tener que cortar ninguno de los dos momentos. **Frases disparadoras:** "pon dos
momentos lado a lado para comparar", "divide la pantalla entre la toma en bruto y el resultado", "quiero
reaccionar a mi mismo en pantalla dividida".

## De donde salen las dos mitades
Las dos mitades NO son dos clips distintos que la alumna aporte: son **dos instantes del MISMO vídeo en bruto**
(`clip.json["src"]`, el corte final completo, no solo el tramo del slot), cada uno reproducido durante toda la
duracion del slot desde el segundo que se indique. Por eso `TOP_AT`/`BOTTOM_AT` son segundos del VIDEO COMPLETO,
no del slot.

## Entradas del slot
`clip.json` (trae la ruta y duracion del vídeo completo). No hace falta `words.json` ni recorte de fondo.

## Bloque CLIP (arriba de build.py)
| campo | que es | como se decide |
|---|---|---|
| `TOP_AT`, `BOTTOM_AT` | segundo del vídeo completo donde empieza cada mitad | measure.py imprime la duracion total; elige dos instantes claramente distintos |
| `TOP_LABEL`, `BOTTOM_LABEL` | texto de cada mitad | p. ej. "GRABACION" / "RESULTADO", o los nombres reales de lo que se compara |
| `ORIENTATION` | `'horizontal'` (arriba/abajo) o `'vertical'` (izq/dcha) | `'horizontal'` por defecto, va mejor en 9:16 |
| `ACCENT` | color de la linea divisoria y el borde de las etiquetas | paleta de la alumna |

## Interruptores
`SAFE=1` guia de zona segura (solo capturas).

## Orden de comandos
```
PY "SK/scripts/fx_run.py" "<slot>" measure.py      # duracion del origen completo
# edita el bloque CLIP en build.py
PY "SK/scripts/fx_run.py" "<slot>" build.py SAFE=1
PY "SK/scripts/fx_run.py" "<slot>" hf lint
PY "SK/scripts/fx_run.py" "<slot>" hf snapshot --at 0.3,1.5,3.0
PY "SK/scripts/fx_run.py" "<slot>" build.py
PY "SK/scripts/fx_run.py" "<slot>" hf render
PY "SK/scripts/fx_run.py" "<slot>" check.py
```
Ultimo paso: `PY "SK/scripts/fx_place.py" "<proyecto>" "<slot>"`.

## Que mirar
- Las dos mitades son de verdad distintas (check.py lo mide: si salen casi identicas, `TOP_AT`/`BOTTOM_AT` estan
  demasiado cerca o mal puestos).
- La linea divisoria y las dos etiquetas caben dentro de la zona segura.
- El audio que suena es el de la mitad de arriba (o la que se marque "con sonido"); la otra va muda, para no
  solapar dos voces.

## Trampas
- Si `TOP_AT + duracion_del_slot` o `BOTTOM_AT + duracion_del_slot` se pasan de la duracion del vídeo completo,
  measure.py avisa: mueve el instante o acorta el slot.
- Esto NO es el efecto `before-and-after` (ese hace un barrido con una sola imagen final, mas pensado para
  mostrar "antes vs. despues" con wipe); split-screen muestra las dos cosas A LA VEZ, todo el rato.
