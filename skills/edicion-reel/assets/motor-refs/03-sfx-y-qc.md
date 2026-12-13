# Fase 4 — SFX, QC y entrega

## SFX (sintéticos, sin descargar nada)

Si el perfil pide SFX sutiles sin música, se sintetizan con ffmpeg y se mezclan en POST (no dentro de Hyperframes — más simple y desacoplado).

Genera la paleta una vez por proyecto:
```bash
bash scripts/make-sfx.sh motion/sfx
```
Crea: `whoosh` (transiciones), `pop` (chips), `type` (tecleo terminal), `buzz` (error), `boom` (impacto/reveal), `ding` (check / cifra clavada), `riser` (subida antes de un reveal).

Mezcla los SFX en el render con una lista de eventos `[ [sfx, tiempo], ... ]`:
```bash
python3 scripts/mix-sfx.py \
  --base motion/renders/reel-full.mp4 \
  --sfx-dir motion/sfx \
  --out motion/renders/REEL-FINAL.mp4 \
  --events '[["boom",0.0],["riser",0.2],["whoosh",0.8],["pop",0.98], ...]'
```
Pon un evento donde haya una entrada/transición/impacto. Volúmenes ya vienen bajos (acentos bajo la voz) y la mezcla aplica un `alimiter` para no saturar. Si re-cortas o re-sincronizas, **re-temporiza también los eventos** (sus tiempos cambian con la duración).

**Impact-landing en cambios de sección:** una transición se siente "producida" cuando el whoosh **aterriza** en un golpe corto justo en el corte. En los cambios de sección fuertes (y en el corte del cold open al cuerpo) encadena `riser`/`whoosh` que sube → `boom`/`ding` que cae EXACTO en el frame del cambio: `[["whoosh",t-0.4],["boom",t]]`. No en cada corte (cansa); solo en los beats que marcan sección. SFX siempre bajo la voz.

## QC extrayendo fotogramas (obligatorio)

No te fíes de mirar 3 frames sueltos: extrae frames de TODO el render y míralos.
```bash
ffmpeg -i motion/renders/reel-full.mp4 -vf "fps=1" motion/qc/frame-%03d.jpg
```
Ajusta el `fps` según la duración (más frames por segundo en vídeos cortos, menos en largos, para no pasarte de 30-40 imágenes). Luego revisa: **huecos vacíos** en el B-roll (rellénalos), **solapes** de texto, **sincronía** (cada chip/escena con lo que dice en ese momento), **legibilidad**, que la cara no quede tapada y que los títulos estén a la altura del micro.

**Chequeo de ritmo medible:** cuenta los cambios visuales (corte, movimiento de cámara, aparición de chip, zoom, escena B-roll, reveal) por cada 10s. Diana: **5-7 cambios/10s** en los tramos ágiles. <4 = se lee lento (mete movimiento/B-roll); >8 = ruido (quita). **Excepción deliberada:** los tramos "denso → aire" van por debajo a propósito — no los infles a fuerza de cortes.

**🔴 REGLA DURA DE RITMO: nunca más de 3-4 s sin que pase algo visual.** Cada ≤4 s tiene que entrar un beat: animación, B-roll, zoom/punch (`snap`), chip/rótulo cinético, sello, movimiento de cámara (PiP/full), reveal o un float continuo perceptible. **Los subtítulos NO cuentan** como beat — son base permanente del vídeo. QC obligatorio: recorre la timeline listando los beats no-subtítulo y mide los huecos; cualquier hueco >4 s se rellena (un `snap` o un sello cinético sincronizado con una palabra-ancla basta).

Si re-sincronizaste tras un re-corte, verifica con frames exactos los puntos que se desplazaron:
```bash
for t in 62 75 90 93.4; do ffmpeg -ss $t -i render.mp4 -frames:v 1 -y qc/chk_$t.jpg -loglevel error; done
```

## Render

```bash
npx hyperframes render --quality standard --output renders/reel-full.mp4   # para QC
npx hyperframes render --quality high     --output renders/reel-full-hi.mp4 # entrega final
```
`draft` para iterar rápido un trozo; `standard` para revisar; `high` para entregar. Verifica duración con `ffprobe`.

**Truco de eficiencia:** para validar un look nuevo, renderiza solo los primeros ~20s (baja `data-duration` temporalmente) como proof-of-concept antes de renderizar el minuto y medio entero.

## Orden final de la Fase 4

1. `make-sfx.sh` (una vez, si hay SFX en el perfil).
2. Render `standard` → QC de fotogramas → arreglar → re-render hasta que esté pulido.
3. Render `high` final.
4. `mix-sfx.py` sobre el render high → `REEL-FINAL.mp4` (si hay SFX).
5. Última pasada de QC de fotogramas sobre el final.

## Entrega

Deja `REEL-<slug>-FINAL.mp4` (alta calidad, resolución del perfil) en `motion/renders/`. Avisa con la ruta.

## Loop de retención (post-publicación)

El reel no acaba al entregarlo: cierra el loop con los datos. Cuando se publique, conviene revisar la **retención a 3s**:
- Caída en el **segundo 1** → el cold open visual/sonoro es débil (primer frame más fuerte, más contraste/impacto).
- Caída en el **segundo 3** → paró el scroll pero la **promesa es floja** (reescribir la frase-gancho del cold open).
- Caída a mitad → mete un cambio visual fuerte (B-roll, punch-in, rótulo grande) en el segundo donde cae.

Esto alimenta el cold open y el ritmo del SIGUIENTE reel.
