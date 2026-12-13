#!/usr/bin/env python3
"""before-and-after / build.py: escribe index.html con el barrido antes/despues (dos capas del mismo clip, una con
AFTER_GRADE). Interruptores: SAFE=1."""
import os
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '_shared'))
import fxlib  # noqa: E402

# =====================================================================================  BLOQUE CLIP
COMMIT = 'auto'          # palabra de words.json, o segundos
WIPE_AT = 'auto'         # 'auto' = COMMIT - 0.3s
REST_SPLIT = 100         # 0-100: hasta donde llega el barrido
LABELS = ('ANTES', 'DESPUES')
ACCENT = '#ff6a00'
AFTER_GRADE = 'contrast(1.18) saturate(1.16)'
# =====================================================================================

SAFE = os.environ.get('SAFE') == '1'
HERE = os.path.dirname(os.path.abspath(__file__))


def resolve_commit(dur, words):
    if COMMIT == 'auto':
        return dur / 2
    if isinstance(COMMIT, (int, float)) and not isinstance(COMMIT, bool):
        return float(COMMIT)
    i = fxlib.find_word(words, str(COMMIT))
    if i is None:
        sys.exit(f'no se encuentra la palabra "{COMMIT}" en words.json')
    return words[i]['start']


def main():
    clip = fxlib.load_clip(HERE)
    n, dur = clip['frames'], clip['duration']
    words = fxlib.load_words(HERE)
    commit = resolve_commit(dur, words)
    wipe_at = commit - 0.3 if WIPE_AT == 'auto' else float(WIPE_AT)
    wipe_at = max(0.0, wipe_at)
    wipe_dur = 1.05
    if wipe_at + wipe_dur > dur - 0.3:
        sys.exit(f'!! WIPE_AT {wipe_at:.2f}s + el barrido (1.05s) casi no deja tiempo de ver el resultado en los '
                 f'{dur:.2f}s del slot: adelanta COMMIT o alarga el tramo')

    aroll = os.path.join(HERE, 'assets', 'aroll.mp4')
    aroll_b = os.path.join(HERE, 'assets', 'aroll_b.mp4')
    if not os.path.isfile(aroll_b):
        shutil.copyfile(aroll, aroll_b)     # mismo material, archivo distinto: dos <video> del mismo .mp4 se fusionan

    split = max(0, min(100, REST_SPLIT))
    label_a, label_b = LABELS
    style = f"""
.baw-stage{{position:absolute;inset:0;--split:0}}
.baw-panel{{position:absolute;inset:0;overflow:hidden}}
.baw-panel video{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.baw-after{{clip-path:inset(0 calc((100 - var(--split)) * 1%) 0 0)}}
.baw-after video{{filter:{AFTER_GRADE}}}
.baw-chip{{position:absolute;z-index:4;top:60px;padding:14px 28px;border:2px solid {ACCENT}cc;border-radius:999px;
  background:rgba(6,14,28,.92);color:{ACCENT};font-family:'Inter Tight',sans-serif;font-size:34px;font-weight:800;
  letter-spacing:.06em;text-transform:uppercase;white-space:nowrap}}
.baw-chip-a{{right:40px}}
.baw-chip-b{{left:40px;opacity:0}}
#divider{{position:absolute;top:0;bottom:0;left:calc(var(--split) * 1%);width:5px;transform:translateX(-50%);
  background:#fff;z-index:5;opacity:0}}
#divider::after{{content:"";position:absolute;left:50%;top:50%;width:64px;height:64px;transform:translate(-50%,-50%);
  border:4px solid {ACCENT};border-radius:50%;background:#fff}}
"""
    if SAFE:
        style += "#safe{position:absolute;top:220px;left:35px;right:35px;bottom:450px;border:2px solid rgba(255,0,0,.28);z-index:99;pointer-events:none}\n"
    body = f"""
<div class="baw-stage">
  <section class="baw-panel baw-before">
    <video id="baw-video-before" class="clip" src="assets/aroll.mp4" muted playsinline data-start="0" data-duration="{dur:.3f}"
           data-media-start="0" data-track-index="0"></video>
    <div class="baw-chip baw-chip-a">{label_a}</div>
  </section>
  <section class="baw-panel baw-after">
    <video id="baw-video-after" class="clip" src="assets/aroll_b.mp4" muted playsinline data-start="0" data-duration="{dur:.3f}"
           data-media-start="0" data-track-index="1"></video>
    <div class="baw-chip baw-chip-b">{label_b}</div>
  </section>
  <div id="divider"></div>
</div>
<audio id="a-roll-audio" class="clip" src="assets/aroll.mp4" data-start="0" data-duration="{dur:.3f}"
       data-track-index="5" data-volume="1"></audio>
{'<div id="safe"></div>' if SAFE else ''}
"""
    wipe_end = wipe_at + wipe_dur
    # con REST_SPLIT=100 el barrido cubre todo el frame con "despues": la etiqueta "antes" (ANCLADA arriba a la
    # derecha, donde quedaria el ultimo trozo visible de "antes") ya no tiene nada que etiquetar y se apaga sola.
    chip_a_fade = f'tl.to(".baw-chip-a",{{opacity:0,duration:.22,ease:"power1.in"}},{wipe_end:.3f});' if split >= 99 else ''
    script = f"""
gsap.set(".baw-stage",{{"--split":0}});
tl.to(".baw-stage",{{"--split":{split},duration:{wipe_dur:.3f},ease:"sine.inOut"}},{wipe_at:.3f});
tl.fromTo("#divider,.baw-chip-b",{{opacity:0}},{{opacity:1,duration:.22,ease:"power1.out"}},{wipe_at:.3f});
{chip_a_fade}
"""
    fxlib.write_index(HERE, 'before-and-after', dur, body, style, script, bg='#000')
    fxlib.write(os.path.join(HERE, 'work', 'build.json'),
                {'frames': n, 'duration': dur, 'wipe_at': wipe_at, 'wipe_end': wipe_end, 'split': split, 'safe': SAFE})
    print(f'COMMIT={commit:.2f}s, barrido {wipe_at:.2f}s a {wipe_end:.2f}s, llega al {split}%')
    print('clean' if not SAFE else '!! guia de zona segura activa (SAFE=1): no renderices el final asi')


if __name__ == '__main__':
    main()
