#!/usr/bin/env python3
"""split-screen / check.py: fotogramas, tamano, y que las dos mitades sean de verdad distintas (si salen casi
identicas, TOP_AT/BOTTOM_AT estan mal puestos). Escribe work/check/sheet.jpg.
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


def frame(path, f, w=360, h=640):
    raw = subprocess.run([fxenv.tool('ffmpeg'), '-v', 'error', '-i', path, '-vf', f"select='eq(n,{f})',scale={w}:{h}",
                          '-frames:v', '1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(raw[:w * h * 3], np.uint8).reshape(h, w, 3) if len(raw) >= w * h * 3 else None


def main():
    b = fxlib.read(os.path.join(HERE, 'work', 'build.json'))
    if not os.path.isfile(OUT) or not b:
        sys.exit(f'{OUT} o work/build.json no existen: build y render primero')
    got, size = fxenv.probe_frames(OUT), fxenv.probe_size(OUT)
    ok = got == b['frames'] and size == (1080, 1920)
    print(f'{OUT}: {got} fotogramas (slot {b["frames"]}), {size[0]}x{size[1]}  ' + ('ok' if ok else '!! MAL'))
    mid = got // 2
    f = frame(OUT, mid)
    if f is not None:
        top, bot = f[:f.shape[0] // 2], f[f.shape[0] // 2:]
        diff = float(np.abs(top.astype(np.int16) - bot.astype(np.int16)).mean())
        print(f'diferencia media entre las dos mitades en el fotograma {mid}: {diff:.1f} '
              '(si sale por debajo de 3-4, TOP_AT y BOTTOM_AT estan demasiado cerca: elige instantes mas distintos)')
    os.makedirs(os.path.join(HERE, 'work', 'check'), exist_ok=True)
    FF = fxenv.tool('ffmpeg')
    for i, fr in enumerate([0, got // 3, mid, got - 1]):
        subprocess.run([FF, '-v', 'error', '-y', '-i', OUT, '-vf', f"select='eq(n,{fr})'", '-frames:v', '1', '-q:v', '3',
                        os.path.join(HERE, 'work', 'check', f'frame-{i}.jpg')])
    print('contact sheet en work/check/')


if __name__ == '__main__':
    main()
