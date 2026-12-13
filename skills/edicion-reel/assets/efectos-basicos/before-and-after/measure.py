#!/usr/bin/env python3
"""before-and-after / measure.py: localiza la palabra COMMIT en words.json y comprueba que queda tiempo para el
barrido (~1.3s desde WIPE_AT) y para que se vea el resultado despues.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '_shared'))
import fxlib  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    clip = fxlib.load_clip(HERE)
    n, dur = clip['frames'], clip['duration']
    words = fxlib.load_words(HERE)
    print(f'{n} fotogramas ({dur:.2f}s), {len(words)} palabras')
    if words:
        print(f'{"texto":16s} {"inicio":>7s}')
        for w in words:
            print(f"{w['text']:16s} {w['start']:7.2f}")
    mid = words[len(words) // 2]['start'] if words else dur / 2
    print(f'\nCOMMIT sugerido si no hay una palabra clara de "pago": ~{mid:.2f}s (mitad del tramo)')
    wipe_at = max(0.0, mid - 0.3)
    hold = dur - (wipe_at + 1.05)
    print(f'con COMMIT={mid:.2f}s: WIPE_AT~{wipe_at:.2f}s, barrido ~1.05s, quedarian {hold:.2f}s para ver el '
          'resultado' + ('  !! muy poco, el "despues" casi no se ve: mueve COMMIT antes o alarga el slot' if hold < 1.0 else ''))


if __name__ == '__main__':
    main()
