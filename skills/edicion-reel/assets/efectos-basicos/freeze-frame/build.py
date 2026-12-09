#!/usr/bin/env python3
"""freeze-frame / build.py: extrae el fotograma a congelar y escribe index.html.
Interruptores: SAFE=1 (guia de zona segura, solo capturas).
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '_shared'))
import fxlib  # noqa: E402
import fxenv  # noqa: E402

# =====================================================================================  BLOQUE CLIP
FREEZE_AT = 'auto'        # 'auto' | palabra de words.json | segundos (float) | fotograma (int con FRAME=True abajo)
HOLD = 1.8
LABEL = 'Este gesto'
LABEL_POS = 'auto'        # 'auto' | (x, y) del CENTRO de la etiqueta en px
BG = '#2f4156'
INK = '#ffffff'
ACCENT = '#ff6a00'
# =====================================================================================

SAFE = os.environ.get('SAFE') == '1'
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30


def resolve_freeze_frame(n, dur):
    if FREEZE_AT == 'auto':
        m = fxlib.read(os.path.join(HERE, 'work', 'measure.json'))
        if not m or not m.get('candidates'):
            sys.exit('FREEZE_AT=\'auto\' necesita work/measure.json: corre measure.py primero')
        return m['candidates'][0]['frame']
    if isinstance(FREEZE_AT, (int, float)) and not isinstance(FREEZE_AT, bool):
        return int(round(FREEZE_AT * FPS))      # FREEZE_AT numerico = SEGUNDOS, siempre
    words = fxlib.load_words(HERE)
    i = fxlib.find_word(words, str(FREEZE_AT))
    if i is None:
        sys.exit(f'no se encuentra la palabra "{FREEZE_AT}" en words.json')
    return int(round(words[i]['start'] * FPS))


def main():
    clip = fxlib.load_clip(HERE)
    n, dur = clip['frames'], clip['duration']
    f0 = resolve_freeze_frame(n, dur)
    margin = max(9, int(0.3 * FPS))
    if f0 < margin or f0 > n - margin:
        print(f'!! el fotograma {f0} esta a menos de {margin} fotogramas de un borde del slot: deja menos margen '
              'para la etiqueta o elige otro instante')
    t0 = f0 / FPS
    if t0 + HOLD > dur - 0.05:
        sys.exit(f'!! HOLD {HOLD}s desde {t0:.2f}s no cabe en los {dur:.2f}s del slot: baja HOLD o mueve FREEZE_AT')

    png = os.path.join(HERE, 'assets', 'freeze-frame.png')
    FF = fxenv.tool('ffmpeg')
    subprocess.run([FF, '-v', 'error', '-y', '-i', os.path.join(HERE, 'assets', 'aroll.mp4'), '-vf',
                    f"select='eq(n,{f0})'", '-frames:v', '1', png], check=True)

    cx, cy = (540, 1210) if LABEL_POS == 'auto' else LABEL_POS
    style = f"""
.fill{{position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover}}
#label-wrap{{position:absolute;inset:0;pointer-events:none}}
#label-box{{position:absolute;left:{cx - 240}px;top:{cy - 52}px;width:480px;height:104px;background:{BG};
  border-radius:20px;display:flex;align-items:center;justify-content:center;box-shadow:0 10px 30px rgba(0,0,0,.35)}}
#label-text{{color:{ACCENT};font-family:Arial,Helvetica,sans-serif;font-weight:700;font-size:40px;letter-spacing:1px;
  text-transform:uppercase;text-align:center;padding:0 20px}}
#label-tail{{position:absolute;left:{cx - 18}px;top:{cy + 52}px;width:0;height:0;border-left:18px solid transparent;
  border-right:18px solid transparent;border-top:26px solid {BG}}}
"""
    if SAFE:
        style += "#safe{position:absolute;top:220px;left:35px;right:35px;bottom:450px;border:2px solid rgba(255,0,0,.28);z-index:99;pointer-events:none}\n"
    body = f"""
<video id="base-video" class="clip fill" src="assets/aroll.mp4" data-start="0" data-duration="{dur:.3f}"
       data-media-start="0" data-track-index="0" playsinline data-has-audio="true"></video>
<img id="freeze-still" class="clip fill" src="assets/freeze-frame.png" data-start="{t0:.3f}" data-duration="{HOLD:.3f}" data-track-index="1" />
<div id="label-clip" class="clip" data-start="{t0:.3f}" data-duration="{HOLD:.3f}" data-track-index="2">
  <div id="label-wrap">
    <div id="label-box"><div id="label-text">{LABEL}</div></div>
    <div id="label-tail"></div>
  </div>
</div>
{'<div id="safe"></div>' if SAFE else ''}
"""
    pop_out = t0 + HOLD - 0.08
    script = f"""
tl.fromTo(["#label-box","#label-tail"],{{opacity:0,scale:.82,transformOrigin:"50% 100%"}},
  {{opacity:1,scale:1,duration:.18,ease:"back.out(2.2)"}},{t0:.3f})
  .to(["#label-box","#label-tail"],{{opacity:0,duration:.14,ease:"power1.in"}},{pop_out:.3f});
"""
    fxlib.write_index(HERE, 'freeze-frame', dur, body, style, script, bg='#000')
    fxlib.write(os.path.join(HERE, 'work', 'build.json'),
                {'frames': n, 'duration': dur, 'freeze_frame': f0, 'hold': HOLD, 'safe': SAFE})
    print(f'congelado en fotograma {f0} ({t0:.2f}s), {HOLD}s, etiqueta "{LABEL}" en ({cx},{cy})')
    print('clean' if not SAFE else '!! guia de zona segura activa (SAFE=1): no renderices el final asi')


if __name__ == '__main__':
    main()
