#!/usr/bin/env python3
"""teal-and-orange / build.py: escribe index.html con el grado de color sobre todo el slot. Sin interruptores
(es un filtro de imagen estatico, no hay guia de zona segura que cuidar)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '_shared'))
import fxlib  # noqa: E402

# =====================================================================================  BLOQUE CLIP
INTENSITY = 1.0        # 0.5 suave - 1.5 fuerte; measure.py sugiere uno segun el plano real
CENTER = (50, 42)      # % del centro del degradado naranja-piel / turquesa-sombras
SATURATE = 1.18
CONTRAST = 1.08
# =====================================================================================

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    clip = fxlib.load_clip(HERE)
    n, dur = clip['frames'], clip['duration']
    cx, cy = CENTER
    i = max(0.3, min(1.8, INTENSITY))
    body = f"""
<video id="a-roll" class="clip" src="assets/aroll.mp4" muted playsinline data-start="0" data-duration="{dur:.3f}"
       data-track-index="0" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;
       filter:saturate({SATURATE}) contrast({CONTRAST})"></video>
<div id="vignette" style="position:absolute;inset:0;pointer-events:none;mix-blend-mode:multiply;
  background:radial-gradient(circle at {cx}% {cy}%, rgba(255,255,255,1) 38%, rgba(225,225,225,1) 62%, rgba(188,188,188,1) 100%)"></div>
<div id="grade" style="position:absolute;inset:0;pointer-events:none;mix-blend-mode:soft-light;
  background:radial-gradient(circle at {cx}% {cy}%,
    rgba(255,150,70,{0.6 * i:.3f}) 0%, rgba(255,130,60,{0.32 * i:.3f}) 30%,
    rgba(40,110,115,{0.4 * i:.3f}) 58%, rgba(10,55,75,{0.68 * i:.3f}) 100%)"></div>
<audio id="a-roll-audio" src="assets/aroll.mp4" data-start="0" data-duration="{dur:.3f}" data-track-index="2" data-volume="1"></audio>
"""
    fxlib.write_index(HERE, 'teal-and-orange', dur, body, '', '', bg='#000')
    fxlib.write(os.path.join(HERE, 'work', 'build.json'), {'frames': n, 'duration': dur, 'intensity': i})
    print(f'grado teal/orange, INTENSITY={i}, centro ({cx}%,{cy}%)')
    print('clean')


if __name__ == '__main__':
    main()
