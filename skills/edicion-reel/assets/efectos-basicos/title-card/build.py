#!/usr/bin/env python3
"""title-card / build.py: escribe index.html (tarjeta de titulo + cruce con el video real).
Interruptores: SAFE=1 (guia de zona segura, solo capturas).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '_shared'))
import fxlib  # noqa: E402

# =====================================================================================  BLOQUE CLIP
KICKER = 'METODO'
HEADLINE = ['Como editar', 'sin abrir', 'un editor']
FOOTER = ''
CARD_DURATION = 2.2
CROSSFADE = 0.5
BG = '#2f4156'
INK = '#faf7f2'
# =====================================================================================

SAFE = os.environ.get('SAFE') == '1'
HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    clip = fxlib.load_clip(HERE)
    n, dur = clip['frames'], clip['duration']
    if CARD_DURATION + CROSSFADE > dur - 0.1:
        sys.exit(f'!! CARD_DURATION {CARD_DURATION} + CROSSFADE {CROSSFADE} no caben en los {dur:.2f}s del slot: '
                  'acorta la tarjeta o alarga el tramo (fx_new.py --from/--to)')
    style = f"""
#title-card{{position:absolute;inset:0;background:{BG};display:flex;flex-direction:column;align-items:center;
  justify-content:center;text-align:center;padding:0 90px}}
#kicker{{font-family:Helvetica,Arial,sans-serif;font-size:26px;font-weight:700;letter-spacing:.45em;color:{INK};
  opacity:.72;text-transform:uppercase}}
#rule{{width:140px;height:2px;background:{INK};margin:36px 0;opacity:.85}}
#headline{{font-family:Georgia,'Times New Roman',serif;font-weight:700;font-style:italic;font-size:104px;
  line-height:1.08;letter-spacing:-.01em;color:{INK};text-transform:uppercase;max-width:880px}}
#footer-mark{{position:absolute;bottom:120px;left:0;right:0;text-align:center;font-family:Helvetica,Arial,sans-serif;
  font-size:22px;letter-spacing:.35em;color:{INK};opacity:.55;text-transform:uppercase}}
#video-wrap{{background:#000}}
#persona{{width:100%;height:100%;object-fit:cover;display:block}}
"""
    if SAFE:
        style += "#safe{position:absolute;top:220px;left:35px;right:35px;bottom:450px;border:2px solid rgba(255,0,0,.28);z-index:99;pointer-events:none}\n"

    headline_html = ''.join(f'<div>{line}</div>' for line in HEADLINE)
    footer_html = f'<div id="footer-mark">{FOOTER}</div>' if FOOTER else ''
    safe_html = '<div id="safe"></div>' if SAFE else ''
    body = f"""
<div id="title-wrap" style="position:absolute;inset:0">
  <section id="title-card" class="clip" data-start="0" data-duration="{CARD_DURATION + CROSSFADE:.3f}" data-track-index="0">
    <div id="kicker">{KICKER}</div>
    <div id="rule"></div>
    <div id="headline">{headline_html}</div>
    {footer_html}
  </section>
</div>
<div id="video-wrap" style="position:absolute;inset:0;opacity:0">
  <video id="persona" class="clip" src="assets/aroll.mp4" playsinline data-has-audio="true" data-volume="1"
         data-start="0" data-duration="{dur:.3f}" data-track-index="1"></video>
</div>
{safe_html}
"""
    script = f"""
tl.fromTo("#kicker",{{opacity:0,y:14}},{{opacity:.72,y:0,duration:.45,ease:"power2.out"}},.08);
tl.fromTo("#rule",{{scaleX:0}},{{scaleX:1,duration:.5,ease:"power2.inOut",transformOrigin:"center center"}},.22);
tl.fromTo("#headline",{{opacity:0,y:26}},{{opacity:1,y:0,duration:.6,ease:"power3.out"}},.32);
tl.fromTo("#footer-mark",{{opacity:0}},{{opacity:.55,duration:.4,ease:"power2.out"}},.55);
tl.to("#title-wrap",{{opacity:0,duration:{CROSSFADE:.3f},ease:"power1.inOut"}},{CARD_DURATION:.3f});
tl.to("#video-wrap",{{opacity:1,duration:{CROSSFADE:.3f},ease:"power1.inOut"}},{CARD_DURATION:.3f});
"""
    fxlib.write_index(HERE, 'title-card', dur, body, style, script, bg=BG)
    fxlib.write(os.path.join(HERE, 'work', 'build.json'),
                {'frames': n, 'duration': dur, 'card_duration': CARD_DURATION, 'crossfade': CROSSFADE, 'safe': SAFE})
    print(f'tarjeta: {CARD_DURATION}s, cruce {CROSSFADE}s desde {CARD_DURATION}s, video entero a partir de {CARD_DURATION + CROSSFADE:.2f}s')
    print('clean' if not SAFE else '!! guia de zona segura activa (SAFE=1): no renderices el final asi')


if __name__ == '__main__':
    main()
