#!/usr/bin/env python3
"""Corre un paso de un slot de efecto. Un unico estilo de comando para zsh, bash, Git Bash y PowerShell: los
interruptores de un efecto se escriben como palabras NOMBRE=valor, asi no hace falta `cd` ni variables de shell.

  PY fx_run.py <carpeta-del-slot> <script.py> [argumentos] [NOMBRE=valor ...]     uno de los scripts del efecto
  PY fx_run.py <carpeta-del-slot> hf lint
  PY fx_run.py <carpeta-del-slot> hf snapshot --at 0.2,1.0,2.0     -> <slot>/work/snap/ (contact-sheet.jpg)
  PY fx_run.py <carpeta-del-slot> hf render                        -> <slot>/renders/<carpeta>.mp4

De que se encarga:
  - el script corre dentro del slot, con UTF-8 en la salida
  - `hf` es Hyperframes (via npx, version fijada). snapshot recibe `--no-end --describe false -o work/snap` si no
    se los das tu. render recibe `-o renders/<carpeta>.mp4 --quality high`, SE NIEGA a correr mientras la guia roja
    de zona segura siga en index.html, y despues comprueba que el render tiene exactamente los fotogramas del slot.
"""
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fxenv  # noqa: E402
import fxlib  # noqa: E402

ENV_WORD = re.compile(r'^[A-Z][A-Z0-9_]*=')


def main():
    fxenv.utf8_stdio()
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    slot = os.path.abspath(fxenv.path_arg(sys.argv[1]))
    if not os.path.isfile(os.path.join(slot, 'clip.json')):
        sys.exit(f'{slot} no es un slot de efecto (falta clip.json). Monta uno con fx_new.py.')
    words = sys.argv[2:]
    switches = dict(w.split('=', 1) for w in words if ENV_WORD.match(w))
    args = [w for w in words if not ENV_WORD.match(w)]
    if not args:
        sys.exit('nada que correr: pasa un script (build.py) o hf lint / snapshot / render')
    name = os.path.basename(slot)
    clip = fxlib.read(os.path.join(slot, 'clip.json'), {}) or {}
    index = os.path.join(slot, 'index.html')

    if args[0] == 'hf':
        hf = args[1:]
        if not hf:
            sys.exit('hf que? lint, snapshot --at <tiempos>, o render')
        if hf[0] == 'snapshot':
            if '--no-end' not in hf:
                hf.append('--no-end')
            if '--describe' not in hf:
                hf += ['--describe', 'false']
            if '-o' not in hf and '--output' not in hf:
                hf += ['-o', 'work/snap']
        if hf[0] == 'render':
            try:
                with open(index, encoding='utf-8') as fh:
                    page = fh.read()
            except OSError:
                sys.exit('falta index.html: corre build.py primero.')
            if fxenv.SAFE_MARK in page:
                sys.exit('NO RENDERIZADO: la guia roja de zona segura sigue en index.html. Corre build.py otra vez '
                         'SIN SAFE=1 (con los mismos otros interruptores), y luego renderiza.')
            if '-o' not in hf and '--output' not in hf:
                hf += ['-o', f'renders/{name}.mp4']
            if '--quality' not in hf:
                hf += ['--quality', 'high']
        code = fxenv.run_hyperframes(hf, cwd=slot)
        if hf[0] == 'render' and code == 0:
            out = os.path.join(slot, hf[hf.index('-o') + 1]) if '-o' in hf else None
            if out and os.path.isfile(out):
                got, want = fxenv.probe_frames(out), int(clip.get('frames') or 0)
                size = fxenv.probe_size(out)
                ok = got == want and size == (1080, 1920)
                print(f'render: {out}  {got} fotogramas (slot tiene {want})  {size[0]}x{size[1]}  ' +
                      ('OK' if ok else '!! NO ES UN SLOT LIMPIO: fotogramas y 1080x1920 tienen que coincidir exactamente'))
                if not ok:
                    code = 3
        sys.exit(code)

    buyer = (fxlib.read(os.path.join(slot, 'slot.json'), {}) or {}).get('buyer_folder')
    if buyer:
        bdir = os.path.join(slot, buyer['name'])
        have = len([f for f in os.listdir(bdir) if not f.startswith('.')]) if os.path.isdir(bdir) else 0
        if have < (1 if buyer.get('min') is None else int(buyer['min'])):
            sys.exit(f'FALTA material de la alumna: {buyer["what"]}, minimo {buyer.get("min", 1)}, en '
                     f'"{fxenv.shell_path(bdir)}" y hay {have}.')
    script = os.path.join(slot, args[0])
    if not os.path.isfile(script):
        have = sorted(f for f in os.listdir(slot) if f.endswith('.py'))
        sys.exit(f'{args[0]} no esta en este slot. Scripts aqui: ' + ', '.join(have))
    env = dict(os.environ)
    env.update({'PYTHONUTF8': '1', 'PYTHONIOENCODING': 'utf-8', 'PYTHONDONTWRITEBYTECODE': '1'})
    if 'SFX' not in switches:
        switches['SFX'] = '0'      # efectos-basicos no trae banco de sonidos propio: el SFX de cuidandoorquideas va aparte (03-sfx-y-qc.md)
    env.update(switches)
    shown = ' '.join(f'{k}={v}' for k, v in switches.items())
    print(f'[{name}] {" ".join(args)}' + (f'   ({shown})' if shown else ''), flush=True)
    sys.exit(subprocess.run([sys.executable, script] + args[1:], cwd=slot, env=env).returncode)


if __name__ == '__main__':
    main()
