#!/usr/bin/env python3
"""Coloca un slot de efecto ya renderizado dentro del proyecto de cuidandoorquideas: comprueba el render, lo copia a
motion/assets/fx/ y escribe las instrucciones exactas para engancharlo en motion/index.html.

A diferencia de reel-edita-studio (que recompone el reel entero con ffmpeg via build_reel.py), cuidandoorquideas ya edita
UN solo index.html con Hyperframes: la camara (#camera) ya es un <video> normal dentro de ese timeline. Por eso
aqui NO se reconstruye nada con ffmpeg -- el render del slot (que ya lleva la camara + el efecto quemados en esos
fotogramas) se mete como una capa de video mas en el MISMO index.html, visible solo durante su ventana, tapando a
#camera ese rato. Composicion en el navegador, no en ffmpeg: coherente con como cuidandoorquideas ya monta B-roll vs camara.

Uso:  PY fx_place.py <carpeta-del-proyecto> <carpeta-del-slot>

Que hace:
  - comprueba que <slot>/renders/<carpeta>.mp4 existe, es 1080x1920 y tiene EXACTAMENTE los fotogramas del slot
  - comprueba que el render es mas nuevo que index.html y que la guia roja ya no esta
  - copia el render a <proyecto>/motion/assets/fx/<carpeta>.mp4
  - escribe <proyecto>/motion/fx-manifest.json (lista de efectos colocados: key, slot, from, to, archivo)
  - escribe <slot>/SPLICE.md con el <video> y las lineas de timeline exactas para pegar en motion/index.html
"""
import os
import shutil
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fxenv  # noqa: E402
import fxlib  # noqa: E402


def main():
    fxenv.utf8_stdio()
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    proj, slot = os.path.abspath(fxenv.path_arg(sys.argv[1])), os.path.abspath(fxenv.path_arg(sys.argv[2]))
    name = os.path.basename(slot)
    clip = fxlib.read(os.path.join(slot, 'clip.json'))
    if not clip:
        sys.exit(f'{slot} no es un slot de efecto (falta clip.json).')
    key = clip.get('key') or clip.get('effect')
    meta = fxlib.read(os.path.join(slot, 'slot.json'), {}) or {}
    entry = fxlib.index().get(key, {})
    label = entry.get('nombre', key)
    render = os.path.join(slot, 'renders', name + '.mp4')
    index = os.path.join(slot, 'index.html')
    if not os.path.isfile(render):
        sys.exit(f'todavia no hay render: {render}. Termina los comandos del slot (mira {os.path.join(slot, "RUN.txt")}).')
    frames, f0 = int(clip['frames']), int(clip['frame'])
    got, size = fxenv.probe_frames(render), fxenv.probe_size(render)
    if got != frames or size != (1080, 1920):
        sys.exit(f'el render tiene {got} fotogramas a {size[0]}x{size[1]}; el slot es {frames} fotogramas a 1080x1920. '
                 'Un slot tiene que devolver EXACTAMENTE lo que recibio: revisa build.py y vuelve a renderizar.')
    try:
        with open(index, encoding='utf-8') as fh:
            page = fh.read()
    except OSError:
        page = ''
    if fxenv.SAFE_MARK in page:
        sys.exit('la guia roja de zona segura esta en index.html. Corre build.py sin SAFE=1, renderiza otra vez, y coloca.')
    if page and os.path.getmtime(index) > os.path.getmtime(render) + 1:
        sys.exit('index.html cambio despues del render (volviste a correr build.py). Renderiza otra vez y coloca.')

    t0, t1 = f0 / 30, (f0 + frames) / 30
    dst_dir = os.path.join(proj, 'motion', 'assets', 'fx')
    os.makedirs(dst_dir, exist_ok=True)
    dst = os.path.join(dst_dir, name + '.mp4')
    shutil.copyfile(render, dst)
    rel = 'assets/fx/' + name + '.mp4'

    manifest_path = os.path.join(proj, 'motion', 'fx-manifest.json')
    manifest = fxlib.read(manifest_path, {'efectos': []}) or {'efectos': []}
    manifest['efectos'] = [e for e in manifest['efectos'] if e.get('slot') != name]
    manifest['efectos'].append({'key': key, 'slot': name, 'nombre': label, 'src': rel, 'from': round(t0, 3),
                                 'to': round(t1, 3), 'frames': frames,
                                 'texto_propio': meta.get('reel_captions') == 'hide'})
    manifest['efectos'].sort(key=lambda e: e['from'])
    fxlib.write(manifest_path, manifest)

    splice = f"""# {label}: enganchar en motion/index.html

Render colocado en `{rel}` ({frames} fotogramas, {t0:.3f}s a {t1:.3f}s del corte final).

## 1. el elemento de video (mismo sitio y tamano que #camera a pantalla completa)

```html
<video id="fx_{name}" class="clip" src="{rel}" muted playsinline
       data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" data-track-index="6"
       style="position:absolute;top:0;left:0;width:1080px;height:1920px;object-fit:cover;z-index:6;opacity:0"></video>
```

## 2. en el timeline (tl), tapa la camara mientras dura el efecto y restaurala despues

```js
tl.set("#camera", {{opacity: 0}}, {t0:.3f});
tl.set("#fx_{name}", {{opacity: 1}}, {t0:.3f});
tl.set("#fx_{name}", {{opacity: 0}}, {t1:.3f});
tl.set("#camera", {{opacity: 1}}, {t1:.3f});
```

Si en ese tramo la camara estaba en PiP (`camPiP`), vuelve a ponerla a pantalla completa (`camFull`) un poco antes
de `{t0:.3f}` (el render del efecto es siempre a pantalla completa) y a PiP otra vez despues de `{t1:.3f}` si el
guion lo pedia.

## 3. subtitulos de cuidandoorquideas durante este tramo

{'Este efecto ya lleva su propio texto en pantalla: OCULTA los subtitulos de cuidandoorquideas entre '
 f'{t0:.3f}s y {t1:.3f}s (revisa 07-subtitulos.md si la alumna los lleva activados).' if meta.get('reel_captions') == 'hide'
 else 'Este efecto no tapa el audio ni compite con el texto: los subtitulos de cuidandoorquideas pueden seguir encendidos.'}

## 4. el audio

El render NO lleva su propio audio util (va `muted`): la voz sigue siendo la del `<video id="camera">` /
`<audio>` principal del proyecto, que no se toca. No dupliques pistas de audio.
"""
    splice_path = os.path.join(slot, 'SPLICE.md')
    with open(splice_path, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(splice)
    print(f'colocado {label}: {t0:.3f}s a {t1:.3f}s ({frames} fotogramas) -> {rel}')
    print(f'manifiesto: {manifest_path}')
    print(f'instrucciones para index.html: {splice_path}')


if __name__ == '__main__':
    main()
