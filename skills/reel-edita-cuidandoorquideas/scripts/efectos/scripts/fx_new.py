#!/usr/bin/env python3
"""Arranca un slot de efecto: un mini-proyecto Hyperframes autocontenido que coge N fotogramas del corte final
de la alumna y les aplica UN efecto (measure.py lo mide, build.py lo renderiza, check.py lo verifica). El slot
vive dentro del proyecto del vídeo, en motion/fx/<efecto>/, como hermano de motion/ (no lo toca).

Dentro de un proyecto de cuidandoorquideas (lo normal):
  PY fx_new.py <efecto> --project <carpeta-del-video> --from <seg> --to <seg>
      carpeta del slot   <proyecto>/motion/fx/<efecto>/        (--name <carpeta> para un segundo slot del mismo efecto)
      metraje            fotogramas de <proyecto>/edicion/corte-final.mp4 entre --from y --to (segundos del corte)
      palabras            <proyecto>/edicion/transcript-final.json, recortado al slot y con los tiempos contados
                          desde el inicio del slot
      recorte de fondo    si el efecto lo necesita (slot.json "cutout" != "none"): rvm_cut.py sobre las frames
                          del slot (unos 1-2s por fotograma en CPU; se avisa y tarda lo que tarda)

Cualquier clip (para probar un efecto suelto, sin un proyecto de cuidandoorquideas):
  PY fx_new.py <efecto> <carpeta-del-slot> --src <video> (--frame F | --in SEG) --frames N [--words <words.json>]

Opciones:
  --no-cutout             no recortar el fondo (efectos que no superponen a la persona)
  --buyer-files <carpeta> para un efecto que necesita material propio de la alumna (p. ej. orbit: sus portadas de
                          reel; phone-mockup: su grabacion de pantalla): copia esa carpeta dentro del slot
  --force                 sobreescribe los archivos del efecto que ya existan en el slot (se pierde el bloque CLIP
                          que hubieras rellenado)

Que queda en el slot: los scripts del efecto + effect.md, hyperframes.json, package.json, assets/fonts,
assets/aroll.mp4 (exactamente N fotogramas), words.json, clip.json, assets/subject.webm (si hace falta recorte).
Luego: lee <slot>/effect.md, rellena el bloque CLIP al principio de build.py, y corre los comandos que este script
imprime (tambien quedan guardados en <slot>/RUN.txt).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fxenv  # noqa: E402
import fxlib  # noqa: E402

EFFECTS = os.path.dirname(HERE)       # assets/efectos-basicos
SHARED = os.path.join(EFFECTS, '_shared')


def parse():
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument('effect', nargs='?')
    ap.add_argument('slot', nargs='?')
    ap.add_argument('--project')
    ap.add_argument('--from', dest='t_from', type=float)
    ap.add_argument('--to', dest='t_to', type=float)
    ap.add_argument('--name')
    ap.add_argument('--src')
    ap.add_argument('--frame', type=int)
    ap.add_argument('--in', dest='t_in', type=float)
    ap.add_argument('--frames', type=int)
    ap.add_argument('--words')
    ap.add_argument('--no-cutout', action='store_true')
    ap.add_argument('--buyer-files')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('-h', '--help', action='store_true')
    return ap.parse_args()


def copy_tree(src, dst, force, skip=()):
    for name in sorted(os.listdir(src)):
        if name in skip or name.startswith('.') or name == '__pycache__':
            continue
        sp, dp = os.path.join(src, name), os.path.join(dst, name)
        if os.path.isdir(sp):
            os.makedirs(dp, exist_ok=True)
            copy_tree(sp, dp, force)
        elif force or not os.path.exists(dp):
            shutil.copyfile(sp, dp)


def run(cmd):
    return subprocess.run(cmd, check=True)


def fps_of(path):
    out = subprocess.run([fxenv.tool('ffprobe'), '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                          'stream=r_frame_rate', '-of', 'csv=p=0', path], **fxenv.TEXT).stdout.strip().split(',')[0] or '30/1'
    num, den = (float(x) for x in (out.split('/') + ['1'])[:2])
    return num / den if den else 30.0


def main():
    fxenv.utf8_stdio()
    a = parse()
    ready = fxlib.ready_keys()
    if a.help or not a.effect:
        sys.exit(__doc__ + '\nEfectos listos: ' + ', '.join(ready))
    key = a.effect
    meta = fxlib.slot_meta(key)
    entry = fxlib.index().get(key)
    if not entry:
        sys.exit(f'"{key}" no es uno de los 10 efectos. Listos: ' + ', '.join(ready))
    if entry.get('status') != 'listo' or not meta:
        sys.exit(f'{entry.get("nombre", key)} no tiene slot.json: revisa efectos-basicos/INDEX.md')
    src_dir = os.path.join(EFFECTS, key)
    FF = fxenv.tool('ffmpeg')

    proj = fxenv.path_arg(a.project) if a.project else None
    if proj:
        if a.t_from is None or a.t_to is None:
            sys.exit('con --project pasa --from <seg> y --to <seg> (segundos del corte final)')
        src = os.path.join(proj, 'edicion', 'corte-final.mp4')
        if not os.path.isfile(src):
            sys.exit(f'{src} no existe: el corte tiene que estar APROBADO (Fase 1) antes de montar un efecto')
        total = fxlib.read_frames = None
        rate = 30.0
        frame0 = max(0, round(a.t_from * rate))
        n = round(a.t_to * rate) - frame0
        if n < 15:
            sys.exit(f'ese tramo son {n} fotogramas: un slot necesita al menos medio segundo')
        slot = os.path.join(proj, 'motion', 'fx', a.name or key)
        words_src = os.path.join(proj, 'edicion', 'transcript-final.json')
        t0 = frame0 / rate
    else:
        if not a.slot or not a.src or a.frames is None or (a.frame is None) == (a.t_in is None):
            sys.exit('pasa --project <carpeta> --from S --to S, o: <carpeta-del-slot> --src <video> (--frame F | --in SEG) --frames N')
        slot, src, n = fxenv.path_arg(a.slot), fxenv.path_arg(a.src), a.frames
        rate = fps_of(src)
        t0 = a.t_in if a.t_in is not None else a.frame / rate
        frame0 = a.frame if a.frame is not None else round(a.t_in * rate)
        words_src = fxenv.path_arg(a.words) if a.words else None
    slot = os.path.abspath(slot)
    for d in ('assets', 'work', 'renders'):
        os.makedirs(os.path.join(slot, d), exist_ok=True)
    dur = n / 30.0

    # ---- 1: archivos del efecto + plantilla Hyperframes + fuentes
    copy_tree(src_dir, slot, a.force, skip=('slot.json',))
    shutil.copyfile(os.path.join(src_dir, 'slot.json'), os.path.join(slot, 'slot.json'))
    for f in ('hyperframes.json', 'package.json'):
        if not os.path.exists(os.path.join(slot, f)):
            shutil.copyfile(os.path.join(SHARED, 'template', f), os.path.join(slot, f))
    shared_dst = os.path.join(slot, '_shared')
    os.makedirs(shared_dst, exist_ok=True)
    for f in ('fxlib.py', 'fxenv.py'):      # measure.py/build.py/check.py del slot los importan desde aqui
        shutil.copyfile(os.path.join(HERE, f), os.path.join(shared_dst, f))
    fonts_dst = os.path.join(slot, 'assets', 'fonts')
    os.makedirs(fonts_dst, exist_ok=True)
    copy_tree(os.path.join(SHARED, 'fonts'), fonts_dst, force=False)

    buyer = meta.get('buyer_folder')
    buyer_note = ''
    if buyer:
        bdir = os.path.join(slot, buyer['name'])
        os.makedirs(bdir, exist_ok=True)
        if a.buyer_files:
            given = fxenv.path_arg(a.buyer_files)
            if not os.path.isdir(given):
                sys.exit(f'--buyer-files: {given} no es una carpeta')
            for f in sorted(os.listdir(given)):
                if not f.startswith('.') and os.path.isfile(os.path.join(given, f)):
                    shutil.copyfile(os.path.join(given, f), os.path.join(bdir, f))
        have = len([f for f in os.listdir(bdir) if not f.startswith('.')])
        need = 1 if buyer.get('min') is None else int(buyer['min'])
        if need == 0:
            if not have:
                buyer_note = f'DE LA ALUMNA, si lo tiene: {buyer["what"]}. Archivos en "{fxenv.shell_path(bdir)}".'
        elif have < need:
            buyer_note = (f'DE LA ALUMNA, antes de nada: {buyer["what"]}. Minimo {need} archivos, en '
                          f'"{fxenv.shell_path(bdir)}" (o repite este comando con --buyer-files <su carpeta>). '
                          f'Si no los tiene: deja {entry.get("nombre", key)} fuera y diselo.')
        else:
            print(f'{buyer["name"]}: {have} archivo(s) de la alumna')

    # ---- 2: assets/aroll.mp4 (exactamente N fotogramas, 1080x1920, 30fps)
    seek = max(0.0, t0 - 0.001)
    fit = 'scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1'
    enc = ['-frames:v', str(n), '-fps_mode', 'cfr', '-r', '30', '-c:v', 'libx264', '-crf', '14', '-preset', 'medium',
           '-pix_fmt', 'yuv420p']
    aud = ['-af', f'apad,atrim=0:{dur:.4f}', '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-b:a', '192k']
    aroll = os.path.join(slot, 'assets', 'aroll.mp4')
    run([FF, '-v', 'error', '-y', '-ss', f'{seek:.4f}', '-i', src, '-t', f'{dur + 0.2:.4f}', '-vf', f'fps=30,{fit}']
        + enc + aud + [aroll])
    got = fxenv.probe_frames(aroll)
    if got != n:
        sys.exit(f'assets/aroll.mp4 tiene {got} fotogramas, se esperaban {n}: el origen es mas corto que el tramo pedido')
    clip = {'effect': key, 'key': key, 'src': os.path.abspath(src), 'src_fps': round(rate, 4), 'in': round(t0, 4),
            'frame': frame0, 'frames': n, 'duration': round(dur, 4)}
    if proj:
        clip['project'] = os.path.abspath(proj)
    fxlib.write(os.path.join(slot, 'clip.json'), clip)
    print(f'aroll: {n} fotogramas ({dur:.2f}s) desde {os.path.basename(src)} @ {t0:.3f}s (fotograma {frame0})')

    # ---- 3: palabras (del transcript del corte, recortadas y desplazadas al tiempo del slot)
    words_path = os.path.join(slot, 'words.json')
    reel_words = fxlib.read(words_src) if words_src and os.path.isfile(words_src) else None
    if isinstance(reel_words, dict):
        reel_words = reel_words.get('words') or reel_words.get('segments')
    if os.path.exists(words_path) and not a.force:
        pass
    elif reel_words:
        t1 = t0 + dur
        ws = [{'text': w.get('text') or w.get('word', ''),
               'start': round(max(0.0, w['start'] - t0), 3), 'end': round(min(dur, w['end'] - t0), 3)}
              for w in reel_words if w.get('end', 0) > t0 + .02 and w.get('start', 0) < t1 - .02]
        fxlib.write(words_path, ws)
        print('palabras (del transcript del corte): ' + ' '.join(f"{w['text']}@{w['start']:.2f}" for w in ws))
    else:
        print('words.json: no hay transcript del corte a mano (pasa --words <archivo> o deja que measure.py avise)')
        fxlib.write(words_path, [])

    # ---- 4: recorte de fondo (cutout), si el efecto lo necesita
    sub = os.path.join(slot, 'assets', 'subject.webm')
    need = meta.get('cutout', 'none')
    if a.no_cutout or need == 'none':
        print('recorte de fondo: no (' + ('--no-cutout' if a.no_cutout else 'este efecto no lo usa') + ')')
    elif os.path.isfile(sub) and fxenv.probe_frames(sub) == n and not a.force:
        print(f'recorte de fondo: se mantiene el que ya habia en el slot ({n} fotogramas)')
    else:
        print(f'recorte de fondo: procesando {n} fotogramas (RobustVideoMatting, CPU), ~1-2s por fotograma...', flush=True)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'rvm_cut.py'), slot])
        c = fxenv.probe_frames(sub) if r.returncode == 0 and os.path.isfile(sub) else 0
        if c == n:
            print(f'recorte de fondo: {c} fotogramas')
        else:
            print('recorte de fondo: NO HECHO. Si el aviso de arriba dice que falta el modelo, corre una vez: '
                  f'PY "{os.path.join(HERE, "setup_matting.py")}" y repite este comando.')

    # ---- que hacer ahora
    py = fxenv.shell_path(sys.executable)
    runner = f'"{py}" "{fxenv.shell_path(os.path.join(HERE, "fx_run.py"))}" "{fxenv.shell_path(slot)}"'
    lines = [f'# slot {entry.get("nombre", key)}: {n} fotogramas, corte {frame0 / 30:.3f}s a {(frame0 + n) / 30:.3f}s' if proj
             else f'# slot {entry.get("nombre", key)}: {n} fotogramas',
             f'# 1. lee "{fxenv.shell_path(slot)}/effect.md"   2. rellena el bloque CLIP en build.py   3. corre, en este orden:']
    if buyer_note:
        lines.append('# ' + buyer_note)
    for step in meta.get('steps') or []:
        kind, _, rest = step.partition(' ')
        if kind == 'run':
            lines.append(f'{runner} {rest}')
        elif kind == 'hf':
            lines.append(f'{runner} hf {rest}')
        else:
            lines.append(f'#    {step}')
    if proj:
        lines.append(f'"{py}" "{fxenv.shell_path(os.path.join(HERE, "fx_place.py"))}" "{fxenv.shell_path(proj)}" "{fxenv.shell_path(slot)}"')
    with open(os.path.join(slot, 'RUN.txt'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(lines) + '\n')
    print(f'\nslot listo: {slot}')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
