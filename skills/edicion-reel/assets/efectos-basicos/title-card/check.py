#!/usr/bin/env python3
"""title-card / check.py: fotogramas, tamano, y que el video quede a pantalla completa despues del cruce.
Corre desde la carpeta del slot, despues del render. Escribe work/check/sheet.jpg.
"""
import os
import subprocess
import sys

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
    frames = [0, int(b['card_duration'] * 15), int(b['card_duration'] * 30) - 1,
              int((b['card_duration'] + b['crossfade']) * 30) + 2, b['frames'] - 2]
    os.makedirs(os.path.join(HERE, 'work', 'check'), exist_ok=True)
    FF = fxenv.tool('ffmpeg')
    for i, f in enumerate(frames):
        subprocess.run([FF, '-v', 'error', '-y', '-i', OUT, '-vf', f"select='eq(n,{max(0, f)})'", '-frames:v', '1',
                        '-q:v', '3', os.path.join(HERE, 'work', 'check', f'frame-{i}.jpg')])
    print(f'contact sheet (fotogramas {frames}) en work/check/')
    print('mira a mano: la tarjeta se lee entera, el cruce no deja texto fantasma sobre la cara, y el ultimo '
          'fotograma es el video solo (sin tarjeta).')


if __name__ == '__main__':
    main()
