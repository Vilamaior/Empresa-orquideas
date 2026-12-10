#!/usr/bin/env python3
"""cuidandoorquideas / efectos-basicos: pequenas ayudas compartidas por fx_new.py, fx_run.py, fx_place.py y por los
measure.py/build.py/check.py de cada efecto. Solo libreria estandar (salvo donde se diga lo contrario).

No hay instalador propio como el de reel-edita-studio: cuidandoorquideas asume que `references/02-diagnostico-entorno.md`
(Fase B) ya comprobo ffmpeg, node/npx y Hyperframes antes de llegar aqui. Esto solo localiza esas herramientas.
"""
import json
import os
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True

HF_VERSION = '0.8.34'      # misma version que ya fija motor-refs/02-motion-graphics.md vía npx


def utf8_stdio():
    for name in ('stdout', 'stderr'):
        s = getattr(sys, name)
        try:
            s.reconfigure(encoding='utf-8', errors='replace')
        except (AttributeError, ValueError):
            pass


def path_arg(p):
    """Una ruta tecleada en linea de comandos: expande ~ (PowerShell no lo hace por ti)."""
    return os.path.normpath(os.path.expanduser(p))


def shell_path(p):
    """Ruta pegable entre comillas dobles en bash, Git Bash y PowerShell por igual (barras, no backslashes)."""
    return p.replace('\\', '/') if p else p


def tool(name):
    """Ruta de ffmpeg/ffprobe/npx en este equipo, o el nombre a secas (el error entonces nombra lo que falta)."""
    found = shutil.which(name)
    return found or name


def cache_dir():
    """Carpeta de cache de la alumna para lo que NO se reparte con la skill (el modelo de recorte, ~105 MB):
    fuera de la carpeta de la skill, para que sobreviva a una reinstalacion de cuidandoorquideas o de la skill hija."""
    base = os.path.join(os.path.expanduser('~'), '.cache', 'cuidandoorquideas-efectos')
    os.makedirs(base, exist_ok=True)
    return base


def models_dir():
    d = os.path.join(cache_dir(), 'models')
    os.makedirs(d, exist_ok=True)
    return d


TEXT = {'capture_output': True, 'encoding': 'utf-8', 'errors': 'replace'}


def read(path, fallback=None):
    try:
        with open(path, encoding='utf-8') as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return fallback


def write(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(data, fh, indent=1, ensure_ascii=False)
        fh.write('\n')


def probe_frames(path):
    out = subprocess.run([tool('ffprobe'), '-v', 'error', '-count_frames', '-select_streams', 'v:0',
                          '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', path], **TEXT).stdout
    try:
        return int(out.strip().split(',')[0])
    except ValueError:
        return 0


def probe_size(path):
    out = subprocess.run([tool('ffprobe'), '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                          'stream=width,height', '-of', 'csv=p=0', path], **TEXT).stdout.strip().split(',')
    try:
        return int(out[0]), int(out[1])
    except (ValueError, IndexError):
        return 0, 0


def luma(path, frame):
    """Brillo medio (0-255) de un fotograma, sobre una copia pequena en gris."""
    raw = subprocess.run([tool('ffmpeg'), '-v', 'error', '-i', path, '-vf',
                          f"select='eq(n\\,{int(frame)})',scale=108:192,format=gray", '-frames:v', '1', '-f',
                          'rawvideo', '-'], capture_output=True).stdout
    return sum(raw) / len(raw) if raw else 0.0


def hyperframes_env():
    env = dict(os.environ)
    env.setdefault('HYPERFRAMES_NO_TELEMETRY', '1')
    env.setdefault('PYTHONUTF8', '1')
    env.setdefault('PYTHONIOENCODING', 'utf-8')
    return env


def run_hyperframes(args, cwd=None):
    """`npx --yes hyperframes@HF_VERSION <args>` en `cwd`. -> returncode."""
    npx = shutil.which('npx') or shutil.which('npx.cmd')
    if not npx:
        sys.exit('npx no esta en el PATH: revisa la Fase B (node/npx) de 02-diagnostico-entorno.md')
    cmd = [npx, '--yes', f'hyperframes@{HF_VERSION}'] + list(args)
    return subprocess.run(cmd, cwd=cwd, env=hyperframes_env()).returncode


SAFE_MARK = 'rgba(255,0,0,.28)'      # guia roja de zona segura que todo build.py dibuja con SAFE=1
