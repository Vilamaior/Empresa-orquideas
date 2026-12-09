# FASE B — Diagnóstico de entorno (instalación opt-in, adaptada al perfil)

Regla: **nada se instala ni se configura sin un "sí" explícito.** Y solo se propone lo que el
perfil necesita de verdad. Aconseja según lo que la persona quiere hacer.

## 1. Derivar qué hace falta (desde `perfil.json`)

| Dependencia | Nivel | Se necesita si… |
|---|---|---|
| `ffmpeg` | **Imprescindible** | Siempre (corte, render, SFX) |
| `node` + `npx` | **Imprescindible** | Siempre (Hyperframes corre sobre node) |
| **Hyperframes** | **Imprescindible** | Siempre (motor de motion graphics) |
| **Groq** (`GROQ_API_KEY`) | **Muy recomendado · GRATIS** | Siempre — transcripción + compuerta de corte + revisor |
| `python3` + paquete `requests` | **Imprescindible si hay Groq** | Lo usa `scripts/transcribe_groq.py` para llamar a la API |
| **fal.ai** (`FAL_KEY`) | Opcional · **de pago** | Solo si `broll.ia == true` |
| **firecrawl** | Opcional | Solo si `broll.real == true` |
| `python3` + `numpy` + `Pillow` | **Imprescindible si hay efectos** | Si `efectos.incluidos` no está vacío: lo usan `measure.py`/`build.py`/`check.py` de `assets/efectos-basicos/` para medir el clip real (palabras, movimiento, brillo, texto) en vez de recetas fijas |
| `scipy` + `onnxruntime` + modelo de recorte (~105 MB, **gratis**, una vez) | Opcional · solo 4 de los 10 efectos | Solo si `efectos.incluidos` trae `phone-mockup`, `chart-grow`, `orbit` o `palabra-detras-cabeza` (los que superponen la silueta recortada a algo). Se instala con `assets/efectos-basicos/scripts/setup_matting.py` |

Rellena `_deps_necesarias` en el perfil con la lista resultante.

## 2. Comprobar qué hay

Ejecuta y enseña el resultado en una tabla ✅/❌:

```bash
which ffmpeg; which ffprobe
node --version 2>/dev/null; npx --version 2>/dev/null
npx hyperframes --version 2>/dev/null || echo "hyperframes: no detectado"
python3 --version
python3 -c "import requests" 2>/dev/null && echo "requests: instalado" || echo "requests: no detectado (pip install requests)"
# claves (sin imprimir el valor):
[ -n "$GROQ_API_KEY" ] && echo "GROQ: en entorno" || grep -q '^GROQ_API_KEY=' .env.local 2>/dev/null && echo "GROQ: en .env.local" || echo "GROQ: ❌"
[ -n "$FAL_KEY" ] && echo "FAL: en entorno" || grep -q '^FAL_KEY=' .env.local 2>/dev/null && echo "FAL: en .env.local" || echo "FAL: ❌"
# solo si efectos.incluidos no esta vacio:
python3 -c "import numpy, PIL" 2>/dev/null && echo "numpy+Pillow: instalado" || echo "numpy+Pillow: no detectado"
# solo si ademas incluye phone-mockup, chart-grow, orbit o palabra-detras-cabeza:
python3 "assets/efectos-basicos/scripts/setup_matting.py" --check 2>/dev/null || echo "recorte de fondo: no comprobado"
```

## 3. Resolver cada falta (pregunta sí/no, guía el paso a paso)

**ffmpeg** (imprescindible)
- macOS: `brew install ffmpeg` · Windows: `winget install Gyan.FFmpeg` · Linux: `sudo apt install ffmpeg`
- Si no lo quiere instalar: no se puede continuar; explícalo con cariño.

**node / npx** (imprescindible)
- macOS: `brew install node` · Windows: `winget install OpenJS.NodeJS` · o nvm.
- Comprueba `node --version` ≥ 18.

**Hyperframes** (imprescindible — el motor de motion)
- Se usa vía `npx hyperframes ...` (no requiere instalación global). Confirma que `npx hyperframes --version` responde; si no, `npm i -g hyperframes` (pregunta antes).
- Explica en una frase qué es: "el motor que convierte código en las animaciones del reel".

**Groq** (gratis, muy recomendado)
- Explica: "Es lo que escribe la transcripción del vídeo y permite cortar bien y revisar repeticiones. Tiene un plan **gratis** generoso."
- Paso a paso: crear cuenta en console.groq.com → API Keys → crear key → pégala. Guarda en `.env.local` del proyecto como `GROQ_API_KEY=...` (pregunta antes de escribir el archivo; nunca la imprimas).
- Si dice que no: avísale de que el corte automático y el control de repeticiones quedarán desactivados (degradación).
- Si falta el paquete `requests` de Python: `pip install requests` (una vez, silencioso).

**fal.ai** (de pago — solo si pidió imágenes IA)
- Explica: "Genera las portadas/imágenes IA del cold open. **Es de pago** (céntimos por imagen). Solo hace falta si quieres ese tipo de visual."
- Si dice sí: cuenta en fal.ai → API key → `FAL_KEY=...` en `.env.local` (pregunta antes).
- Si dice no: marca `broll.ia=false`; el cold open usará resultado real / texto en vez de imagen IA.

**firecrawl** (opcional — solo si pidió B-roll real)
- Explica: "Sirve para traer capturas reales de webs/marcas que se vean en el vídeo."
- Si no lo tiene/quiere: el B-roll real se hará con capturas que aporte la persona, o se omite.

**numpy + Pillow** (imprescindible si `efectos.incluidos` no está vacío)
- Explica: "Es lo que usa cada efecto para medir tu vídeo real (dónde está tu cara, cuándo dices cada palabra, qué
  tan movido está el plano) antes de generarlo, en vez de aplicar una receta fija."
- `pip install numpy Pillow` (una vez, silencioso).

**scipy + onnxruntime + modelo de recorte** (opcional, gratis — solo si `efectos.incluidos` trae `phone-mockup`,
`chart-grow`, `orbit` o `palabra-detras-cabeza`)
- Explica: "Estos 4 efectos necesitan 'recortar' tu silueta del fondo para poder poner algo detrás o delante tuyo.
  La primera vez hay que descargar un modelo de ~105 MB, gratis, una sola vez; luego queda guardado para siempre."
- Si dice sí: `python3 assets/efectos-basicos/scripts/setup_matting.py` (instala `scipy`/`onnxruntime` por pip y
  descarga el modelo).
- Si dice que no/no quiere la descarga: deja esos efectos concretos fuera de `efectos.incluidos` (degradación: los
  otros 6 efectos siguen disponibles sin esta dependencia).

## 4. Cierre de fase

Enseña una tabla final: dependencia · estado · acción tomada. Confirma que el entorno está listo
(o que se continúa en modo degradado con X capacidades fuera) y pasa a la Fase C.
