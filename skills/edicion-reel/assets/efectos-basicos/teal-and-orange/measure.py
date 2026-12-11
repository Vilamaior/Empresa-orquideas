#!/usr/bin/env python3
"""teal-and-orange / measure.py: brillo y saturacion reales de assets/aroll.mp4 (muestreado, no todo el vídeo),
para sugerir INTENSITY sin quemar luces ni ensuciar sombras. numpy obligatorio.
"""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '_shared'))
import fxlib  # noqa: E402
import fxenv  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    clip = fxlib.load_clip(HERE)
    n, dur = clip['frames'], clip['duration']
    aroll = os.path.join(HERE, 'assets', 'aroll.mp4')
    raw = subprocess.run([fxenv.tool('ffmpeg'), '-v', 'error', '-i', aroll, '-vf', 'fps=3,scale=96:170', '-pix_fmt',
                          'rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    k = len(raw) // (96 * 170 * 3)
    if k == 0:
        sys.exit('no se pudo muestrear assets/aroll.mp4')
    frames = np.frombuffer(raw[:k * 96 * 170 * 3], np.uint8).reshape(k, 170, 96, 3).astype(np.float32)
    luma = (0.299 * frames[..., 0] + 0.587 * frames[..., 1] + 0.114 * frames[..., 2])
    avg_luma = float(luma.mean())
    mx, mn = frames.max(axis=-1), frames.min(axis=-1)
    sat = float(((mx - mn) / np.maximum(mx, 1)).mean())        # 0-1, saturacion media aproximada
    highlights_share = float((luma > 235).mean())               # ya quemado o a punto

    print(f'{n} fotogramas ({dur:.2f}s), {k} muestras')
    print(f'brillo medio: {avg_luma:.0f}/255   saturacion media: {sat:.2f}   luces ya al limite: {highlights_share * 100:.1f}%')

    intensity = 1.0
    notes = []
    if highlights_share > 0.08:
        intensity -= 0.3
        notes.append('luces ya al limite: baja INTENSITY para no quemarlas del todo')
    if avg_luma < 70:
        intensity -= 0.15
        notes.append('plano oscuro: el grado se va a notar poco de todas formas (es la toma, no el efecto)')
    if sat > 0.35:
        intensity -= 0.2
        notes.append('ya bastante saturado: INTENSITY alto lo ensuciaria')
    if avg_luma > 150 and sat < 0.2:
        intensity += 0.15
        notes.append('plano claro y poco saturado: aguanta mas INTENSITY')
    intensity = round(max(0.5, min(1.4, intensity)), 2)
    print(f'\nINTENSITY sugerido: {intensity}')
    for note in notes:
        print(f'  - {note}')
    if not notes:
        print('  - plano normal: el INTENSITY por defecto (1.0) deberia ir bien')


if __name__ == '__main__':
    main()
