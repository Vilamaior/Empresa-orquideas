#!/usr/bin/env python3
"""title-card / measure.py: cuanto dura el slot, y si un titular de prueba cabria en el ancho de la tarjeta.
No hace falta nada mas que clip.json (ni words.json ni recorte de fondo). Si hay Pillow, mide el ancho real del
texto con una fuente serif del sistema; si no, usa una estimacion por caracter (mas conservadora).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '_shared'))
import fxlib  # noqa: E402

MAX_W = 880        # ancho util del titular (1080 - 2*90 de padding lateral, como en el CSS de build.py)
FONT_SIZE = 104


def text_width(line, size=FONT_SIZE):
    try:
        from PIL import ImageFont
        for name in ('georgiab.ttf', 'Georgia Bold Italic.ttf', 'DejaVuSerif-Bold.ttf'):
            try:
                f = ImageFont.truetype(name, size)
                return f.getlength(line)
            except OSError:
                continue
    except ImportError:
        pass
    return len(line) * size * 0.56      # estimacion: ancho medio de una serif bold italic en mayusculas


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    clip = fxlib.load_clip(here)
    n, dur = clip['frames'], clip['duration']
    print(f'{n} fotogramas ({dur:.2f}s)')
    default_card, default_cross = 2.2, 0.5
    if dur < default_card + default_cross + 0.5:
        sug = max(1.0, round(dur * 0.55, 1))
        print(f'!! el slot dura poco para CARD_DURATION {default_card}+CROSSFADE {default_cross}: prueba CARD_DURATION={sug}, '
              f'CROSSFADE={round(dur - sug, 1)}')
    else:
        print(f'CARD_DURATION {default_card} + CROSSFADE {default_cross} caben de sobra en {dur:.2f}s')
    print(f'\nancho util del titular: {MAX_W}px a {FONT_SIZE}px de letra (Georgia bold italic, mayusculas)')
    print('prueba tus lineas (measure.py "LINEA 1" "LINEA 2" ...) o ajusta a ojo si una se sale:')
    for line in sys.argv[1:]:
        w = text_width(line.upper())
        mark = '!! SE SALE' if w > MAX_W else 'ok'
        print(f'  "{line}"  ~{w:.0f}px  {mark}')
    if not sys.argv[1:]:
        print('  (sin lineas de prueba: pasalas como argumentos para medirlas, o confia en que 2-4 palabras por '
              'linea casi siempre caben)')


if __name__ == '__main__':
    main()
