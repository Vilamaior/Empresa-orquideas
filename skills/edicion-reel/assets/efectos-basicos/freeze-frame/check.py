#!/usr/bin/env python3
"""freeze-frame / check.py: fotogramas, tamano, y que el tramo congelado este REALMENTE quieto (compara fotogramas
consecutivos dentro del HOLD: la diferencia debe ser ~0). Escribe work/check/sheet.jpg.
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
W, H = 270, 480


def video(path):
    raw = subprocess.run([fxenv.tool('ffmpeg'), '-v', 'error', '-i', path, '-vf', f'scale={W}:{H}:flags=area', '-pix_fmt',
                          'rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    n = len(raw) // (W * H * 3)
    return np.frombuffer(raw[:n * W * H * 3], np.uint8).reshape(n, H, W, 3)


def main():
    b = fxlib.read(os.path.join(HERE, 'work', 'build.json'))
    if not os.path.isfile(OUT) or not b:
        sys.exit(f'{OUT} o work/build.json no existen: build y render primero')
    got, size = fxenv.probe_frames(OUT), fxenv.probe_size(OUT)
    ok = got == b['frames'] and size == (1080, 1920)
    print(f'{OUT}: {got} fotogramas (slot {b["frames"]}), {size[0]}x{size[1]}  ' + ('ok' if ok else '!! MAL'))
    r = video(OUT)
    f0, hold_frames = b['freeze_frame'], int(round(b['hold'] * 30))
    seg = r[f0:min(len(r), f0 + hold_frames)].astype(np.int16)
    if len(seg) > 2:
        diffs = np.abs(seg[1:] - seg[:-1]).mean(axis=(1, 2, 3))
        print(f'congelado {f0}..{f0 + len(seg) - 1}: diferencia media entre fotogramas sucesivos = {diffs.mean():.3f} '
              '(cerca de 0 = de verdad quieto)')
        if diffs.mean() > 1.0:
            print('!! el tramo "congelado" se sigue moviendo: revisa que #base-video quede tapado por #freeze-still')
    os.makedirs(os.path.join(HERE, 'work', 'check'), exist_ok=True)
    picks = [max(0, f0 - 3), f0, f0 + max(1, hold_frames // 2), min(got - 1, f0 + hold_frames - 2), min(got - 1, f0 + hold_frames + 5)]
    FF = fxenv.tool('ffmpeg')
    for i, f in enumerate(picks):
        subprocess.run([FF, '-v', 'error', '-y', '-i', OUT, '-vf', f"select='eq(n,{f})'", '-frames:v', '1', '-q:v', '3',
                        os.path.join(HERE, 'work', 'check', f'frame-{i}.jpg')])
    print(f'contact sheet (fotogramas {picks}) en work/check/')


if __name__ == '__main__':
    main()
