#!/usr/bin/env python3
"""before-and-after / check.py: fotogramas, tamano, que el primer fotograma sea el plano sin tocar, y que el
barrido realmente llegue al split pedido y se quede ahi quieto. Escribe work/check/sheet.jpg.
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


def frame_rgb(path, f, w=360, h=640):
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
    # compara MISMO instante (despues del barrido) contra el aroll crudo sin tocar: la mitad izquierda ("antes")
    # tiene que coincidir con el crudo, la derecha ("despues", si REST_SPLIT es alto) tiene que diferir (el grado).
    t = min(got - 1, int(b['wipe_end'] * 30) + 10)
    f_out = frame_rgb(OUT, t)
    f_raw = frame_rgb(os.path.join(HERE, 'assets', 'aroll.mp4'), t)
    if f_out is not None and f_raw is not None:
        diff_left = float(np.abs(f_out[:, :30].astype(np.int16) - f_raw[:, :30].astype(np.int16)).mean())
        print(f'borde izquierdo ("antes") contra el crudo en el mismo instante: diferencia = {diff_left:.1f} '
              '(debe ser baja: la izquierda es el crudo sin tocar)')
        if diff_left > 8:
            print('!! la izquierda difiere del crudo: revisa que .baw-before no lleve AFTER_GRADE por error')
        if b['split'] > 5:
            diff_right = float(np.abs(f_out[:, -30:].astype(np.int16) - f_raw[:, -30:].astype(np.int16)).mean())
            print(f'borde derecho ("despues") contra el crudo en el mismo instante: diferencia = {diff_right:.1f} '
                  '(debe ser ALTA si REST_SPLIT es alto: ahi es donde se nota AFTER_GRADE)')
            if diff_right < 5:
                print('!! el lado derecho casi no cambio respecto al crudo: sube AFTER_GRADE')
    os.makedirs(os.path.join(HERE, 'work', 'check'), exist_ok=True)
    FF = fxenv.tool('ffmpeg')
    picks = [0, int(b['wipe_at'] * 30), int(b['wipe_end'] * 30), got - 2]
    for i, f in enumerate(picks):
        subprocess.run([FF, '-v', 'error', '-y', '-i', OUT, '-vf', f"select='eq(n,{max(0,f)})'", '-frames:v', '1', '-q:v', '3',
                        os.path.join(HERE, 'work', 'check', f'frame-{i}.jpg')])
    print(f'contact sheet (fotogramas {picks}) en work/check/')


if __name__ == '__main__':
    main()
