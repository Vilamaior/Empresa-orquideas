#!/usr/bin/env python3
"""subtitulo-karaoke / measure.py: ajusta el inicio real de cada palabra de words.json a la subida de volumen
(Whisper se adelanta hasta 0.3s) y avisa de huecos de silencio largos (la pildora se quedaria vacia en pantalla).
Escribe work/words-ajustadas.json (lo que build.py usa de verdad). numpy obligatorio.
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
    words = fxlib.load_words(HERE)
    if not words:
        sys.exit('words.json esta vacio: no hay texto real que mostrar. Revisa que el corte tenga transcript '
                  '(01-corte-y-limpieza.md) y vuelve a montar el slot con --words <transcript>.')
    aroll = os.path.join(HERE, 'assets', 'aroll.mp4')
    pcm = subprocess.run([fxenv.tool('ffmpeg'), '-v', 'error', '-i', aroll, '-vn', '-ac', '1', '-ar', '16000', '-f',
                          's16le', '-'], capture_output=True).stdout
    samples = np.frombuffer(pcm, np.int16)
    db = fxlib.loudness_db(samples.tolist(), 16000, hop_sec=0.01) if len(samples) else []
    if db:
        snapped = fxlib.snap_onsets(words, db, hop_sec=0.01)
    else:
        snapped = [dict(w, onset=w['start'], frame=int(round(w['start'] * 30))) for w in words]
        print('!! no se pudo leer audio para ajustar los inicios: se usan los tiempos de Whisper tal cual')

    fxlib.write(os.path.join(HERE, 'work', 'words-ajustadas.json'), snapped)
    print(f'{n} fotogramas ({dur:.2f}s), {len(snapped)} palabras')
    print(f'{"texto":16s} {"whisper":>8s} {"ajustado":>9s}')
    prev_end = 0.0
    for w in snapped:
        gap = w['start'] - prev_end
        flag = f'  !! hueco de {gap:.2f}s antes' if gap > 1.2 else ''
        print(f"{w['text']:16s} {w['start']:8.2f} {w['onset']:9.2f}{flag}")
        prev_end = w.get('end', w['start'])
    if snapped[-1].get('end', 0) < dur - 1.5:
        print(f'\n!! la ultima palabra termina en {snapped[-1].get("end", 0):.2f}s pero el slot dura {dur:.2f}s: '
              'la pildora desaparece y deja {:.1f}s de video sin subtitulo al final'.format(dur - snapped[-1].get('end', 0)))
    print('\nwork/words-ajustadas.json listo: build.py lo usa en vez de words.json directamente.')


if __name__ == '__main__':
    main()
