#!/usr/bin/env python3
"""teal-and-orange / check.py: fotogramas, tamano, y que el grado de verdad cambio el color (compara saturacion y
balance naranja/turquesa antes vs. despues) sin quemar luces. Escribe work/check/sheet.jpg.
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


def sample(path, w=96, h=170, fps=3):
    raw = subprocess.run([fxenv.tool('ffmpeg'), '-v', 'error', '-i', path, '-vf', f'fps={fps},scale={w}:{h}', '-pix_fmt',
                          'rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    k = len(raw) // (w * h * 3)
    return np.frombuffer(raw[:k * w * h * 3], np.uint8).reshape(k, h, w, 3).astype(np.float32) if k else None


def main():
    b = fxlib.read(os.path.join(HERE, 'work', 'build.json'))
    if not os.path.isfile(OUT) or not b:
        sys.exit(f'{OUT} o work/build.json no existen: build y render primero')
    got, size = fxenv.probe_frames(OUT), fxenv.probe_size(OUT)
    ok = got == b['frames'] and size == (1080, 1920)
    print(f'{OUT}: {got} fotogramas (slot {b["frames"]}), {size[0]}x{size[1]}  ' + ('ok' if ok else '!! MAL'))
    before, after = sample(os.path.join(HERE, 'assets', 'aroll.mp4')), sample(OUT)
    if before is not None and after is not None:
        n = min(len(before), len(after))
        rb = float(before[:n, :, :, 0].mean())
        ra = float(after[:n, :, :, 0].mean())
        bb = float(before[:n, :, :, 2].mean())
        ba = float(after[:n, :, :, 2].mean())
        burned = float((after[:n].max(axis=-1) > 253).mean())
        print(f'rojo medio: {rb:.0f} -> {ra:.0f}   azul medio: {bb:.0f} -> {ba:.0f}')
        if abs(ra - rb) < 2 and abs(ba - bb) < 2:
            print('!! el grado casi no cambio el color: revisa que #grade/#vignette se esten pintando (mix-blend-mode soportado)')
        print(f'pixeles quemados a blanco puro despues del grado: {burned * 100:.2f}%' +
              ('  !! demasiados: baja INTENSITY' if burned > 0.05 else ''))
    os.makedirs(os.path.join(HERE, 'work', 'check'), exist_ok=True)
    FF = fxenv.tool('ffmpeg')
    for i, f in enumerate([0, got // 2, got - 1]):
        subprocess.run([FF, '-v', 'error', '-y', '-i', OUT, '-vf', f"select='eq(n,{f})'", '-frames:v', '1', '-q:v', '3',
                        os.path.join(HERE, 'work', 'check', f'frame-{i}.jpg')])
    print('contact sheet en work/check/')


if __name__ == '__main__':
    main()
