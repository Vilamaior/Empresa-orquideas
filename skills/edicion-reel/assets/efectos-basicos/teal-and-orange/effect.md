# teal-and-orange (Teal and orange)

**Que hace:** sombras en azul/turquesa, piel en naranja: el look de color de cualquier trailer de blockbuster,
con un filtro CSS sobre el vídeo real (nada se recorta ni se anima: dura todo el slot). **Trabajo:** dar un
acabado de "cine" a un tramo entero. **Frases disparadoras:** "ponle el grado teal and orange a este tramo",
"dale un look de pelicula", "que se vea como un trailer".

## Plano que necesita
Cualquiera; funciona mejor sobre piel con algo de luz (no a oscuras). `measure.py` mide el brillo y la saturacion
reales del tramo y sugiere `INTENSITY` para que no queme las luces en un plano ya muy claro ni ensucie un plano
oscuro.

## Entradas del slot
`assets/aroll.mp4`, `clip.json`. No hace falta `words.json` ni recorte de fondo.

## Bloque CLIP (arriba de build.py)
| campo | que es | como se decide |
|---|---|---|
| `INTENSITY` | fuerza del grado (0.5 suave - 1.5 fuerte) | `measure.py` sugiere uno segun el brillo/saturacion reales; nunca a ciegas |
| `CENTER` | `(x%, y%)` del centro del degradado naranja-piel | `(50, 42)` por defecto (altura tipica de una cara centrada); muevelo si la cara no esta ahi |
| `SATURATE`, `CONTRAST` | ajuste base del vídeo antes del grado | 1.18, 1.08 (los del catalogo); bajalos si `measure.py` avisa de saturacion ya alta |

## Interruptores
Ninguno especial (no usa `SAFE`: no hay texto ni zona segura que cuidar, es un filtro de imagen).

## Orden de comandos
```
PY "SK/scripts/fx_run.py" "<slot>" measure.py      # brillo y saturacion reales, INTENSITY sugerido
# edita el bloque CLIP en build.py
PY "SK/scripts/fx_run.py" "<slot>" build.py
PY "SK/scripts/fx_run.py" "<slot>" hf lint
PY "SK/scripts/fx_run.py" "<slot>" hf snapshot --at 0.3,1.5,3.0
PY "SK/scripts/fx_run.py" "<slot>" hf render
PY "SK/scripts/fx_run.py" "<slot>" check.py
```
Ultimo paso: `PY "SK/scripts/fx_place.py" "<proyecto>" "<slot>"`.

## Que mirar
- Las luces (frente, pared clara) no se queman a blanco puro; las sombras se ven turquesa, no negro sucio.
- La piel se ve calida pero natural, no naranja de autobronceador.
- `check.py` compara la saturacion media antes/despues: si es casi igual, el grado no se nota a tamano de movil.

## Trampas
- Un plano ya muy saturado (luz de neon, fondo de colores vivos) con `INTENSITY` alto se ve sucio: baja a 0.6-0.8.
- Un plano muy oscuro no tiene luces que calentar: el efecto se nota poco por mucho que subas `INTENSITY` -- es
  una limitacion de la toma, no del efecto.
- Esto es un filtro de IMAGEN, no corrige exposicion ni balance de blancos real: sobre un plano mal expuesto, el
  grado amplifica el problema en vez de arreglarlo.
