#!/usr/bin/env python3
"""freeze-frame / measure.py: mide movimiento y nitidez fotograma a fotograma en assets/aroll.mp4 para encontrar
el mejor instante para congelar (poco movimiento, nada borroso). numpy obligatorio.

Escribe work/measure.json (movimiento y nitidez por fotograma, candidatos ordenados) y work/measure.jpg
(contact sheet de los 3 mejores candidatos). Imprime la tabla y, si hay words.json, que palabra suena en cada
candidato (para elegir el que mejor acompane el texto).
"""
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '_shared'))
import fxlib  # noqa: E402
import fxenv  # noqa: E402

W, H = 192, 108
FPS = 30


def decode_gray(path, w, h):
    raw = subprocess.run([fxenv.tool('ffmpeg'), '-v', 'error', '-i', path, '-vf', f'scale={w}:{h}:flags=area,format=gray',
                          '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    n = len(raw) // (w * h)
    return np.frombuffer(raw[:n * w * h], np.uint8).reshape(n, h, w).astype(np.float32)


def sharpness(frame):
    """varianza del gradiente: mas alto = mas nitido (menos desenfoque de movimiento)."""
    gy, gx = np.gradient(frame)
    return float((gx ** 2 + gy ** 2).var())


def main():
    clip = fxlib.load_clip(HERE)
    n, dur = clip['frames'], clip['duration']
    aroll = os.path.join(HERE, 'assets', 'aroll.mp4')
    gray = decode_gray(aroll, W, H)[:n]
    if len(gray) < n:
        sys.exit(f'solo se decodificaron {len(gray)} de {n} fotogramas: revisa assets/aroll.mp4')
    motion = np.zeros(n)
    motion[1:-1] = (np.abs(gray[2:] - gray[:-2])).mean(axis=(1, 2))        # diferencia con vecino anterior Y siguiente
    motion[0] = motion[1]
    motion[-1] = motion[-2]
    sharp = np.array([sharpness(gray[f]) for f in range(n)])
    # margen: no pegado a los bordes del slot (hace falta tiempo para la entrada/salida de la etiqueta)
    margin = max(9, int(0.3 * FPS))
    lo, hi = margin, n - margin
    if hi <= lo:
        sys.exit(f'el slot es demasiado corto ({dur:.2f}s) para dejar margen de entrada/salida de la etiqueta')
    m_norm = (motion[lo:hi] - motion[lo:hi].min()) / max(1e-6, float(np.ptp(motion[lo:hi])))
    s_norm = (sharp[lo:hi] - sharp[lo:hi].min()) / max(1e-6, float(np.ptp(sharp[lo:hi])))
    score = s_norm - 1.6 * m_norm          # mas nitido, menos movimiento
    order = np.argsort(-score)[:8] + lo
    words = fxlib.load_words(HERE)

    def word_at(f):
        t = f / FPS
        for w in words:
            if w['start'] <= t <= w['end']:
                return w['text']
        return ''

    cands = [{'frame': int(f), 't': round(f / FPS, 3), 'motion': round(float(motion[f]), 2),
              'sharp': round(float(sharp[f]), 1), 'word': word_at(f)} for f in order]
    os.makedirs(os.path.join(HERE, 'work'), exist_ok=True)
    fxlib.write(os.path.join(HERE, 'work', 'measure.json'), {'frames': n, 'duration': dur, 'candidates': cands})

    try:
        from PIL import Image
        full = subprocess.run([fxenv.tool('ffmpeg'), '-v', 'error', '-i', aroll, '-vf', 'scale=360:640', '-pix_fmt', 'rgb24',
                              '-f', 'rawvideo', '-'], capture_output=True).stdout
        fn = len(full) // (360 * 640 * 3)
        frames_rgb = np.frombuffer(full[:fn * 360 * 640 * 3], np.uint8).reshape(fn, 640, 360, 3)
        sheet = Image.new('RGB', (360 * 3, 640))
        for i, c in enumerate(cands[:3]):
            sheet.paste(Image.fromarray(frames_rgb[min(c['frame'], fn - 1)]), (i * 360, 0))
        sheet.save(os.path.join(HERE, 'work', 'measure.jpg'), quality=85)
    except ImportError:
        pass

    print(f'{n} fotogramas ({dur:.2f}s). Candidatos a congelar (nitido y quieto, de mejor a peor):')
    for c in cands:
        mark = f"  <- se dice \"{c['word']}\"" if c['word'] else ''
        print(f"  fotograma {c['frame']:4d}  {c['t']:5.2f}s   movimiento {c['motion']:6.2f}  nitidez {c['sharp']:8.1f}{mark}")
    print(f'\nFREEZE_AT = \'auto\' usa el fotograma {cands[0]["frame"]} ({cands[0]["t"]:.2f}s). work/measure.jpg: '
          'los 3 mejores, uno al lado del otro.')


if __name__ == '__main__':
    main()
