#!/usr/bin/env python3
"""split-screen / build.py: escribe index.html con dos mitades del VIDEO COMPLETO (clip.json["src"]), cada una
desde su propio instante, reproducidas durante toda la duracion del slot. Interruptores: SAFE=1.
"""
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '_shared'))
import fxlib  # noqa: E402
import fxenv  # noqa: E402

# =====================================================================================  BLOQUE CLIP
TOP_AT = 3.0
BOTTOM_AT = 15.0
TOP_LABEL = 'GRABACION'
BOTTOM_LABEL = 'RESULTADO'
ORIENTATION = 'horizontal'      # 'horizontal' (arriba/abajo) | 'vertical' (izq/dcha)
ACCENT = '#ff6a00'
# =====================================================================================

SAFE = os.environ.get('SAFE') == '1'
HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    clip = fxlib.load_clip(HERE)
    n, dur = clip['frames'], clip['duration']
    src = clip.get('src')
    if not src or not os.path.isfile(src):
        sys.exit('clip.json no tiene "src" valido: vuelve a montar el slot')
    full_dur = float(subprocess.run([fxenv.tool('ffprobe'), '-v', 'error', '-show_entries', 'format=duration',
                                     '-of', 'csv=p=0', src], **fxenv.TEXT).stdout.strip() or 0)
    for name, at in (('TOP_AT', TOP_AT), ('BOTTOM_AT', BOTTOM_AT)):
        if at < 0 or at + dur > full_dur + 0.05:
            sys.exit(f'!! {name}={at} + {dur:.2f}s se sale del video completo ({full_dur:.2f}s): corre measure.py')

    base = os.path.join(HERE, 'assets', 'base.mp4')
    base_b = os.path.join(HERE, 'assets', 'base_b.mp4')
    if not os.path.isfile(base):
        shutil.copyfile(src, base)
    if not os.path.isfile(base_b):
        shutil.copyfile(src, base_b)     # mismo material, archivo distinto: dos <video> del mismo .mp4 se fusionan

    horiz = ORIENTATION == 'horizontal'
    style = f"""
#root{{position:relative;width:100%;height:100%;background:#000}}
.half{{position:absolute;overflow:hidden;background:#000}}
.half video{{position:absolute;top:0;left:0;object-fit:cover}}
#top-half{{{"top:0;left:0;width:1080px;height:960px" if horiz else "top:0;left:0;width:540px;height:1920px"}}}
#bottom-half{{{"top:960px;left:0;width:1080px;height:960px" if horiz else "top:0;left:540px;width:540px;height:1920px"}}}
.half video{{{"width:1080px;height:960px" if horiz else "width:540px;height:1920px"}}}
#divider{{position:absolute;{"left:0;top:957px;width:1080px;height:6px" if horiz else "top:0;left:537px;width:6px;height:1920px"};
  background:{ACCENT};box-shadow:0 0 18px {ACCENT}aa;z-index:10}}
.label{{position:absolute;z-index:10;display:inline-flex;align-items:center;padding:14px 28px;border-radius:8px;
  background:rgba(10,10,10,.55);border-left:5px solid {ACCENT};color:#fff;font-size:40px;font-weight:700;
  letter-spacing:.06em;text-transform:uppercase}}
#label-top{{{"top:40px;left:40px" if horiz else "top:40px;left:40px"}}}
#label-bottom{{{"top:1000px;left:40px" if horiz else "top:40px;left:580px"}}}
"""
    if SAFE:
        style += "#safe{position:absolute;inset:0;border:35px solid rgba(255,0,0,.28);z-index:99;pointer-events:none}\n"
    body = f"""
<div id="top-half" class="half">
  <video id="video-top" class="clip" src="assets/base.mp4" playsinline data-start="0" data-duration="{dur:.3f}"
         data-media-start="{TOP_AT:.3f}" data-track-index="0" data-has-audio="true" data-volume="1"></video>
</div>
<div id="bottom-half" class="half">
  <video id="video-bottom" class="clip" src="assets/base_b.mp4" playsinline muted data-start="0" data-duration="{dur:.3f}"
         data-media-start="{BOTTOM_AT:.3f}" data-track-index="1"></video>
</div>
<div id="divider" class="clip" data-start="0" data-duration="{dur:.3f}" data-track-index="2"></div>
<div id="label-top" class="label clip" data-start="0" data-duration="{dur:.3f}" data-track-index="3">{TOP_LABEL}</div>
<div id="label-bottom" class="label clip" data-start="0" data-duration="{dur:.3f}" data-track-index="4">{BOTTOM_LABEL}</div>
{'<div id="safe"></div>' if SAFE else ''}
"""
    script = """
tl.fromTo("#divider",{scaleX:0,scaleY:0,transformOrigin:"center center"},{scaleX:1,scaleY:1,duration:.4,ease:"power2.out"},0);
tl.fromTo("#label-top",{opacity:0,y:-16},{opacity:1,y:0,duration:.35,ease:"power2.out"},.15);
tl.fromTo("#label-bottom",{opacity:0,y:16},{opacity:1,y:0,duration:.35,ease:"power2.out"},.15);
"""
    fxlib.write_index(HERE, 'split-screen', dur, body, style, script, bg='#000')
    fxlib.write(os.path.join(HERE, 'work', 'build.json'),
                {'frames': n, 'duration': dur, 'top_at': TOP_AT, 'bottom_at': BOTTOM_AT, 'safe': SAFE})
    print(f'arriba desde {TOP_AT:.2f}s, abajo desde {BOTTOM_AT:.2f}s del video completo, {dur:.2f}s cada una')
    print('clean' if not SAFE else '!! guia de zona segura activa (SAFE=1): no renderices el final asi')


if __name__ == '__main__':
    main()
