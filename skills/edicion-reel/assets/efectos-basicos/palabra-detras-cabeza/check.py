#!/usr/bin/env python3
"""palabra-detras-cabeza / check.py: fotogramas, tamano, y que la silueta tape de verdad una parte de la palabra
durante una buena porcion del tiempo en pantalla (si no, TOP esta mal puesto o la silueta no llega ahi).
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
CELL = 8
GW, GH = 1080 // CELL, 1920 // CELL


def alpha_mask(path, n):
    raw = subprocess.run([fxenv.tool('ffmpeg'), '-v', 'error', '-c:v', 'libvpx-vp9', '-i', path, '-vf',
                          f'alphaextract,scale={GW}:{GH}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, GH, GW)
    return (a[:n] > 60) if len(a) >= n else None


def main():
    b = fxlib.read(os.path.join(HERE, 'work', 'build.json'))
    if not os.path.isfile(OUT) or not b:
        sys.exit(f'{OUT} o work/build.json no existen: build y render primero')
    got, size = fxenv.probe_frames(OUT), fxenv.probe_size(OUT)
    ok = got == b['frames'] and size == (1080, 1920)
    print(f'{OUT}: {got} fotogramas (slot {b["frames"]}), {size[0]}x{size[1]}  ' + ('ok' if ok else '!! MAL'))
    sub = os.path.join(HERE, 'assets', 'subject.webm')
    masks = alpha_mask(sub, b['frames'])
    if masks is not None:
        # fila de la rejilla donde cae la BASE del texto (top + ~0.8 * tamano de letra, muy aproximado)
        text_bottom_px = b['top'] + int(b['size'] * 0.85)
        row = min(GH - 1, text_bottom_px // CELL)
        covered = [masks[f, row, GW // 2 - 8:GW // 2 + 8].mean() for f in range(0, b['frames'], max(1, b['frames'] // 30))]
        share = float(np.mean(covered)) if covered else 0.0
        print(f'parte del texto tapada por la silueta (franja central, altura de la base de la letra): {share * 100:.0f}% '
              'de los fotogramas muestreados')
        if share < 0.15:
            print('!! la silueta casi nunca tapa el texto: baja TOP (la letra queda muy alta) o revisa que la '
                  'alumna este centrada en el plano')
    os.makedirs(os.path.join(HERE, 'work', 'check'), exist_ok=True)
    FF = fxenv.tool('ffmpeg')
    mid = int((b['word_at'] + b['hold'] / 2) * 30)
    for i, f in enumerate([0, max(0, int(b['word_at'] * 30) + 5), mid, got - 2]):
        subprocess.run([FF, '-v', 'error', '-y', '-i', OUT, '-vf', f"select='eq(n,{f})'", '-frames:v', '1', '-q:v', '3',
                        os.path.join(HERE, 'work', 'check', f'frame-{i}.jpg')])
    print('contact sheet en work/check/ -- mira a mano que no haya halo sucio donde la silueta tapa la letra.')


if __name__ == '__main__':
    main()
