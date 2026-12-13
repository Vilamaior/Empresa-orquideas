#!/usr/bin/env python3
"""split-screen / measure.py: duracion del video COMPLETO (no solo el tramo del slot), para elegir TOP_AT y
BOTTOM_AT con margen. Solo ffprobe.
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '_shared'))
import fxlib  # noqa: E402
import fxenv  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    clip = fxlib.load_clip(HERE)
    n, dur = clip['frames'], clip['duration']
    src = clip.get('src')
    if not src or not os.path.isfile(src):
        sys.exit('clip.json no tiene una ruta valida a "src" (el video completo): vuelve a montar el slot con fx_new.py')
    out = subprocess.run([fxenv.tool('ffprobe'), '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src],
                         **fxenv.TEXT).stdout.strip()
    full_dur = float(out or 0)
    print(f'slot: {n} fotogramas ({dur:.2f}s)')
    print(f'video completo: {os.path.basename(src)}, {full_dur:.2f}s')
    print(f'\nTOP_AT y BOTTOM_AT tienen que cumplir  0 <= AT  y  AT + {dur:.2f} <= {full_dur:.2f}')
    print(f'  rango valido: 0 a {max(0, full_dur - dur):.2f}s')
    print(f'  el propio tramo de este slot empieza en {clip["in"]:.2f}s: usalo como una de las dos mitades si quieres '
          'comparar "este instante" contra otro.')


if __name__ == '__main__':
    main()
