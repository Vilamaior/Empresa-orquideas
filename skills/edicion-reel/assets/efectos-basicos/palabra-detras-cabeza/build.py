#!/usr/bin/env python3
"""palabra-detras-cabeza / build.py: escribe index.html con la palabra grande entre el fondo y el recorte de la
persona (la silueta tapa la parte de abajo de la letra de verdad, composicion con alpha real).
Interruptores: SAFE=1 (guia de zona segura, solo capturas).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '_shared'))
import fxlib  # noqa: E402

# =====================================================================================  BLOQUE CLIP
WORD = 'FOCO'
FONT_SIZE = 'auto'       # 'auto' = el mas grande que cabe en 1080px con 40px de margen a cada lado
TOP = 'auto'             # 'auto' = measure.py (head_top - 40), o px
INK = '#15213b'
WORD_AT = 0.0            # segundos desde el inicio del slot
HOLD = 'auto'            # 'auto' = hasta el final del slot
# =====================================================================================

SAFE = os.environ.get('SAFE') == '1'
HERE = os.path.dirname(os.path.abspath(__file__))


def text_width(word, size):
    try:
        from PIL import ImageFont
        for name in ('arialbd.ttf', 'Arial Bold.ttf', 'DejaVuSans-Bold.ttf'):
            try:
                return ImageFont.truetype(name, size).getlength(word)
            except OSError:
                continue
    except ImportError:
        pass
    return len(word) * size * 0.62


def resolve_font_size(word):
    if FONT_SIZE != 'auto':
        w = text_width(word, FONT_SIZE)
        if w > 1040:
            print(f'!! "{word}" a {FONT_SIZE}px mide ~{w:.0f}px: se sale de 1080px con margen. Usa FONT_SIZE="auto".')
        return FONT_SIZE
    for s in range(460, 100, -10):
        if text_width(word, s) <= 1000:
            return s
    return 100


def main():
    clip = fxlib.load_clip(HERE)
    n, dur = clip['frames'], clip['duration']
    if not os.path.isfile(os.path.join(HERE, 'assets', 'subject.webm')):
        sys.exit('falta assets/subject.webm: este efecto necesita recorte de fondo (cutout). Monta el slot sin --no-cutout.')

    word = WORD.upper()
    size = resolve_font_size(word)
    m = fxlib.read(os.path.join(HERE, 'work', 'measure.json')) if TOP == 'auto' else None
    top = max(60, (m or {}).get('head_top', 300) - 40) if TOP == 'auto' else TOP
    word_at = WORD_AT
    hold = (dur - word_at) if HOLD == 'auto' else HOLD
    if word_at + hold > dur + 0.02:
        sys.exit(f'!! WORD_AT {word_at} + HOLD {hold} se sale de los {dur:.2f}s del slot')

    style = f"""
.layer-full{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
#word-layer{{position:absolute;top:{top}px;left:0;width:100%;text-align:center;z-index:2;opacity:0}}
#word-layer h1{{margin:0;display:inline-block;font-size:{size}px;font-weight:900;line-height:1;
  letter-spacing:-{int(size * 0.027)}px;color:{INK};white-space:nowrap;font-family:Arial,'Helvetica Neue',sans-serif}}
#cutout-wrap{{position:absolute;inset:0;z-index:3}}
"""
    if SAFE:
        style += "#safe{position:absolute;top:220px;left:35px;right:35px;bottom:450px;border:2px solid rgba(255,0,0,.28);z-index:99;pointer-events:none}\n"
    body = f"""
<video id="bg" class="layer-full clip" src="assets/aroll.mp4" data-has-audio="true" data-start="0"
       data-duration="{dur:.3f}" data-track-index="0" playsinline></video>
<div id="word-layer" class="clip" data-start="{word_at:.3f}" data-duration="{hold:.3f}" data-track-index="4">
  <h1 id="word">{word}</h1>
</div>
<div id="cutout-wrap">
  <video id="cutout" class="layer-full clip" src="assets/subject.webm" data-start="0" data-duration="{dur:.3f}"
         data-track-index="1" muted playsinline></video>
</div>
{'<div id="safe"></div>' if SAFE else ''}
"""
    fade_in = min(0.3, hold / 3)
    fade_out = min(0.3, hold / 3)
    out_at = word_at + hold - fade_out
    script = f"""
tl.fromTo("#word-layer",{{opacity:0,scale:1.04}},{{opacity:1,scale:1,duration:{fade_in:.3f},ease:"power2.out"}},{word_at:.3f});
tl.to("#word-layer",{{opacity:0,duration:{fade_out:.3f},ease:"power2.in"}},{out_at:.3f});
"""
    fxlib.write_index(HERE, 'palabra-detras-cabeza', dur, body, style, script, bg='#000')
    fxlib.write(os.path.join(HERE, 'work', 'build.json'),
                {'frames': n, 'duration': dur, 'word': word, 'size': size, 'top': top, 'word_at': word_at,
                 'hold': hold, 'safe': SAFE})
    print(f'"{word}" a {size}px, TOP={top}px, en pantalla de {word_at:.2f}s a {word_at + hold:.2f}s')
    print('clean' if not SAFE else '!! guia de zona segura activa (SAFE=1): no renderices el final asi')


if __name__ == '__main__':
    main()
