#!/usr/bin/env python3
"""palabra-detras-cabeza / measure.py: mide la silueta real (assets/subject.webm) para saber donde cae la cabeza
y los hombros, y sugerir FONT_SIZE y TOP para que la palabra quede tapada por el cuerpo de verdad. numpy obligatorio.
"""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '_shared'))
import fxlib  # noqa: E402
import fxenv  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CELL = 8
GW, GH = 1080 // CELL, 1920 // CELL


def alpha_mask(path, n):
    raw = subprocess.run([fxenv.tool('ffmpeg'), '-v', 'error', '-c:v', 'libvpx-vp9', '-i', path, '-vf',
                          f'alphaextract,scale={GW}:{GH}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, GH, GW)
    return (a[:n] > 60) if len(a) >= n else None


def text_width(word, size):
    try:
        from PIL import ImageFont
        for name in ('arialbd.ttf', 'Arial Bold.ttf', 'DejaVuSans-Bold.ttf'):
            try:
                return ImageFont.truetype(name, size).getlength(word)
            except OSError:
                continue
    except ImportError:
        pass
    return len(word) * size * 0.62


def main():
    clip = fxlib.load_clip(HERE)
    n, dur = clip['frames'], clip['duration']
    sub = os.path.join(HERE, 'assets', 'subject.webm')
    if not os.path.isfile(sub):
        sys.exit('falta assets/subject.webm (recorte de fondo): vuelve a montar el slot sin --no-cutout, con '
                 'setup_matting.py ya hecho')
    masks = alpha_mask(sub, n)
    if masks is None:
        sys.exit('el recorte tiene menos fotogramas de los que hacen falta: vuelve a montar el slot')
    union = masks.any(axis=0)
    rows = np.where(union.sum(axis=1) >= 2)[0]
    if len(rows) == 0:
        sys.exit('no se encuentra a nadie en el recorte: revisa assets/subject.webm a ojo')
    head_top_cell = int(rows[0])
    # hombros: fila donde el ancho del cuerpo crece de golpe respecto a la cabeza
    widths = union.sum(axis=1)
    shoulders_cell = head_top_cell + 30
    for r in range(head_top_cell + 4, min(GH, head_top_cell + 50)):
        if widths[r] > 1.5 * max(1, np.median(widths[head_top_cell + 2:r])):
            shoulders_cell = r
            break
    head_top, shoulders = head_top_cell * CELL, shoulders_cell * CELL
    # deriva horizontal de la silueta a lo largo del slot (cuanto se mueve el centro de masa)
    centers = [np.where(masks[f].any(axis=0))[0] for f in range(0, n, max(1, n // 20))]
    centers = [float(c.mean()) * CELL for c in centers if len(c)]
    drift = (max(centers) - min(centers)) if centers else 0.0

    print(f'{n} fotogramas ({dur:.2f}s). cabeza empieza en y={head_top}px, hombros en y={shoulders}px '
          f'(sobre 1920). deriva horizontal de la silueta: {drift:.0f}px')
    if drift > 150:
        print('!! la silueta se mueve bastante en horizontal: la palabra puede quedar sin tapar en algunos '
              'fotogramas. Elige un tramo mas quieto si puedes.')

    fxlib.write(os.path.join(HERE, 'work', 'measure.json'),
                {'frames': n, 'duration': dur, 'head_top': head_top, 'shoulders': shoulders, 'drift_px': round(drift, 1)})

    top = max(60, head_top - 40)
    size = 1
    for s in range(460, 120, -10):
        if text_width('AAAA', s) < 1080:     # placeholder: el ancho real depende de WORD, aqui solo acotamos techo
            size = s
            break
    print(f'\nTOP sugerido (donde empieza la letra): {top}px')
    print(f'FONT_SIZE techo orientativo: ~{size}px para una palabra de 4 letras mayusculas (ajusta segun tu palabra real)')
    print('prueba tu palabra real: measure.py "TUPALABRA" [tamano]')
    if len(sys.argv) > 1:
        word = sys.argv[1].upper()
        trial_sizes = [int(sys.argv[2])] if len(sys.argv) > 2 else [460, 400, 340, 280, 220, 170]
        for s in trial_sizes:
            w = text_width(word, s)
            mark = '!! SE SALE de 1080px' if w > 1040 else 'ok'
            print(f'  "{word}" a {s}px  ~{w:.0f}px de ancho  {mark}')


if __name__ == '__main__':
    main()
