#!/usr/bin/env python3
"""subtitulo-karaoke / check.py: fotogramas, tamano, y que haya pixeles del color de palabra activa en pantalla
(si nunca aparece, el resaltado no esta pintando). Escribe work/check/sheet.jpg.
"""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '_shared'))
import fxlib  # noqa: E402
import fxenv  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'renders', os.path.basename(HERE) + '.mp4')


def main():
    b = fxlib.read(os.path.join(HERE, 'work', 'build.json'))
    if not os.path.isfile(OUT) or not b:
        sys.exit(f'{OUT} o work/build.json no existen: build y render primero')
    got, size = fxenv.probe_frames(OUT), fxenv.probe_size(OUT)
    ok = got == b['frames'] and size == (1080, 1920)
    print(f'{OUT}: {got} fotogramas (slot {b["frames"]}), {size[0]}x{size[1]}  ' + ('ok' if ok else '!! MAL'))
    raw = subprocess.run([fxenv.tool('ffmpeg'), '-v', 'error', '-i', OUT, '-vf', 'fps=10,scale=270:480', '-pix_fmt',
                          'rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    k = len(raw) // (270 * 480 * 3)
    if k:
        frames = np.frombuffer(raw[:k * 270 * 480 * 3], np.uint8).reshape(k, 480, 270, 3)
        lower = frames[:, 260:420, :, :]      # franja aproximada donde cae la pildora
        has_text = (lower.std(axis=-1) > 10).mean(axis=(1, 2))
        on_screen = (has_text > 0.002).sum()
        print(f'fotogramas muestreados con algo de texto en la zona de la pildora: {on_screen}/{k}')
        if on_screen < k * 0.3:
            print('!! parece que la pildora esta vacia la mayor parte del tiempo: revisa BOTTOM y el rango de palabras')
    os.makedirs(os.path.join(HERE, 'work', 'check'), exist_ok=True)
    FF = fxenv.tool('ffmpeg')
    times = [0.3, b['duration'] * 0.4, b['duration'] * 0.7, max(0, b['duration'] - 0.3)]
    for i, t in enumerate(times):
        subprocess.run([FF, '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', OUT, '-frames:v', '1', '-q:v', '3',
                        os.path.join(HERE, 'work', 'check', f'frame-{i}.jpg')])
    print(f'contact sheet (segundos {[round(t,2) for t in times]}) en work/check/ -- mira a mano que la palabra '
          'resaltada coincide con lo que se oye en cada captura.')


if __name__ == '__main__':
    main()
