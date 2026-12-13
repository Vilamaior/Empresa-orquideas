#!/usr/bin/env python3
"""El recorte limpio de la persona (RobustVideoMatting, resnet50, onnxruntime en CPU):
<slot>/assets/aroll.mp4 -> assets/subject.webm (VP9 + alpha, 1080x1920, fotograma a fotograma con aroll).

Uso:  PY rvm_cut.py <carpeta-del-slot> [--src assets/x.mp4] [--out assets/y.webm] [--hard]

Usalo (lo llama fx_new.py solo, no hace falta a mano) para los efectos que superponen la persona a algo que va
detras o delante: phone-mockup, chart-grow, orbit, palabra-detras-cabeza. Es lento: ~1-2s por FOTOGRAMA en CPU,
asi que una toma de 20s puede tardar varios minutos. Se avisa y se corre en segundo plano si hace falta.

Primer uso: hace falta el modelo y scipy/onnxruntime, una vez:   PY setup_matting.py

--hard   bordes suaves y semitransparentes se vuelven solidos (para una persona sobre un fondo nuevo)

Version recortada de reel-edita-studio/efectos-studio/scripts/rvm_cut.py para Pepillo: sin el paso opcional de
"limpieza de cabeza" (head_clean.py, especifico del pipeline de Raquel) -- aqui el recorte se deja tal cual sale
del modelo.
"""
import json
import os
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fxenv  # noqa: E402

fxenv.utf8_stdio()
if len(sys.argv) < 2:
    sys.exit(__doc__)
MODEL = os.path.join(fxenv.models_dir(), 'rvm_resnet50_fp32.onnx')
try:
    import numpy as np
    import onnxruntime as ort
    from scipy import ndimage
except ImportError as e:
    sys.exit(f'el recorte de fondo no esta listo todavia ({e.name} falta). Corre: PY setup_matting.py')
if not os.path.isfile(MODEL):
    sys.exit(f'falta el modelo de recorte ({MODEL}). Corre: PY setup_matting.py')

FF = fxenv.tool('ffmpeg')
W, H = 1080, 1920
SLOT = os.path.abspath(fxenv.path_arg(sys.argv[1]))
os.chdir(SLOT)
src = sys.argv[sys.argv.index('--src') + 1] if '--src' in sys.argv else 'assets/aroll.mp4'
out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else 'assets/subject.webm'
hard = '--hard' in sys.argv
cuts = set()
if os.path.exists('clip.json'):
    with open('clip.json', encoding='utf-8') as fh:
        cuts = set(json.load(fh).get('cut_frames') or [])
WARM = 12

so = ort.SessionOptions()
so.intra_op_num_threads = int(os.environ.get('RVM_THREADS', str(max(2, (os.cpu_count() or 4) - 2))))
sess = ort.InferenceSession(MODEL, so, providers=['CPUExecutionProvider'])
dec = subprocess.Popen([FF, '-loglevel', 'error', '-i', src, '-vf', f'scale={W}:{H}', '-fps_mode', 'passthrough', '-f',
                        'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen([FF, '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', '30',
                        '-i', '-', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '20', '-g', '30',
                        '-auto-alt-ref', '0', '-row-mt', '1', '-cpu-used', '4', '-metadata:s:v:0', 'alpha_mode=1', out],
                       stdin=subprocess.PIPE)
ds = np.array([.375], np.float32)
size = W * H * 3
rec = None
n = 0
t0 = t_print = time.time()


def run(rgb, rec):
    x = rgb.astype(np.float32).transpose(2, 0, 1)[None] / 255.
    fgr, pha, *rec = sess.run(None, {'src': x, 'r1i': rec[0], 'r2i': rec[1], 'r3i': rec[2], 'r4i': rec[3],
                                     'downsample_ratio': ds})
    return fgr, pha, rec


while True:
    buf = dec.stdout.read(size)
    if len(buf) < size:
        break
    rgb = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    if rec is None or n in cuts:
        rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
        for _ in range(WARM):
            _, _, rec = run(rgb, rec)
    fgr, pha, rec = run(rgb, rec)
    a = np.clip(pha[0, 0], 0, 1)
    small = a[::2, ::2] > .1
    lab, cnt = ndimage.label(small)
    if cnt > 1:
        areas = np.bincount(lab.ravel())[1:]
        drop = [i + 1 for i, ar in enumerate(areas) if ar < areas.max() * .015]
        if drop:
            m = ndimage.binary_dilation(np.isin(lab, drop), iterations=2)
            a = a.copy()
            a[np.repeat(np.repeat(m, 2, axis=0), 2, axis=1)[:H, :W]] = 0
    if hard:
        s = np.clip((a - .25) / .5, 0, 1)
        a = s * s * (3 - 2 * s)
    f = np.clip(fgr[0].transpose(1, 2, 0), 0, 1)
    edge = (a > .02) & (a < .98)
    col = rgb.copy()
    col[edge] = (f[edge] * 255).astype(np.uint8)
    enc.stdin.write(np.dstack([col, (a * 255).astype(np.uint8)]).tobytes())
    n += 1
    if time.time() - t_print >= 30:
        t_print = time.time()
        print(f'{n} fotogramas, {(time.time() - t0) / n:.2f}s por fotograma', flush=True)
enc.stdin.close()
enc.wait()
dec.wait()
print(f'listo {out}: {n} fotogramas, {(time.time() - t0) / max(n, 1):.2f}s/fotograma', flush=True)
aroll_n = subprocess.run([fxenv.tool('ffprobe'), '-v', 'error', '-count_frames', '-select_streams', 'v:0',
                          '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', src],
                         **fxenv.TEXT).stdout.strip().split(',')[0]
if aroll_n and aroll_n != str(n):
    sys.exit(f'DESAJUSTE DE FOTOGRAMAS: {src} tiene {aroll_n}, el recorte tiene {n}. Vuelve a montar el slot.')
