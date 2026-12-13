#!/usr/bin/env python3
"""Transcripcion por Groq (whisper-large-v3) a nivel de palabra, para el motor de cuidandoorquideas.

Antes de este script, la transcripcion la improvisaba el propio agente en cada ejecucion
(llamada a mano, sin idioma forzado ni prompt corto). Eso deja abierto el mismo riesgo que
se confirmo y arreglo en otra skill hermana: un prompt largo descriptivo hace que Whisper
"alucine" ese mismo texto de vuelta en tramos de audio inciertos (se llego a tragar ~30s de
habla real, reproducible). Por eso aqui:
  - el idioma se fuerza siempre a "es" salvo que el perfil del alumno diga otra cosa,
  - no hay ningun prompt largo por defecto (vacio, o un prompt corto SOLO con nombres propios
    que el propio alumno escriba en su entrevista -- nunca una frase descriptiva larga).

Formato de salida: [{"text": str, "start": float, "end": float}, ...] a nivel de PALABRA --
el formato que ya esperan islands.py / verify-cut.py / captions.py de este mismo motor.

Uso como libreria:
    from transcribe_groq import transcribe_words
    words = transcribe_words("<video o audio>", language="es")

Uso como script (debug / prueba suelta):
    PY transcribe_groq.py <video_o_audio> [--prompt "..."] [--language es]
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import requests

GROQ_URL = "https://api.groq.com/openai/v1/audio/transcriptions"
GROQ_MODEL = "whisper-large-v3"
AUDIO_EXT = {'.wav', '.flac', '.mp3', '.m4a', '.ogg'}
VIDEO_EXT = {'.mp4', '.mov', '.m4v', '.mkv', '.webm'}
TEMP_ROOT = Path(os.environ.get('TEMP', tempfile.gettempdir())) / 'cuidandoorquideas-groq'


def _find_env_file(start=None):
    """-> ruta a un .env.local o .env con GROQ_API_KEY, buscando hacia arriba desde este
    script y desde el directorio de trabajo actual. No asume ninguna unidad ni carpeta fija:
    cada alumno tiene su propio ordenador y su propia carpeta de proyecto."""
    candidates = [Path(start) if start else Path.cwd(), Path(__file__).resolve()]
    seen = set()
    for base in candidates:
        for parent in [base] + list(base.parents):
            if parent in seen:
                continue
            seen.add(parent)
            for name in ('.env.local', '.env'):
                f = parent / name
                if f.exists():
                    return f
    return None


def load_api_key():
    key = os.environ.get('GROQ_API_KEY')
    if key:
        return key
    envfile = _find_env_file()
    if envfile:
        for line in envfile.read_text(encoding='utf-8').splitlines():
            if line.strip().startswith('GROQ_API_KEY='):
                return line.split('=', 1)[1].strip().strip('"\'')
    return None


def _extract_flac(media_path):
    """Audio a FLAC 16kHz mono en TEMP local (nunca en la carpeta del proyecto). Groq limita
    25MB por archivo -- si el audio es mas largo, trocealo tu antes de llamar a esta funcion."""
    TEMP_ROOT.mkdir(parents=True, exist_ok=True)
    out = TEMP_ROOT / (Path(media_path).stem + '_groq.flac')
    result = subprocess.run(
        ['ffmpeg', '-y', '-i', str(media_path), '-vn', '-ac', '1', '-ar', '16000', '-c:a', 'flac', str(out)],
        capture_output=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f'sin pista de audio o fallo ffmpeg: {result.stderr.decode(errors="ignore")[-400:]}')
    return out


def _content_type(path):
    return {'.flac': 'audio/flac', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.m4a': 'audio/mp4',
            '.ogg': 'audio/ogg'}.get(Path(path).suffix.lower(), 'audio/wav')


def transcribe_words(media_path, prompt=None, language='es', api_key=None):
    """-> [{"text", "start", "end"}, ...] a nivel de PALABRA, via Groq whisper-large-v3.

    Acepta un video (.mp4/.mov/...) -- se extrae el audio a FLAC primero -- o un audio ya
    extraido (.wav/.flac/...) -- se sube tal cual.

    `prompt`: deja en None salvo que el alumno tenga nombres propios dificiles (su propio
    nombre, el de su marca, terminos tecnicos de su sector) -- en ese caso, una lista corta
    de palabras sueltas, NUNCA una frase descriptiva larga (eso es justo lo que causa la
    alucinacion que este script evita).
    """
    api_key = api_key or load_api_key()
    if not api_key:
        raise RuntimeError(
            'GROQ_API_KEY no encontrada (variable de entorno, o .env.local/.env en la carpeta '
            'del proyecto o en alguna carpeta por encima)')

    media_path = Path(media_path)
    is_video = media_path.suffix.lower() in VIDEO_EXT
    tmp_audio = _extract_flac(media_path) if is_video else None
    upload_path = tmp_audio if tmp_audio else media_path
    try:
        with open(upload_path, 'rb') as fh:
            resp = requests.post(
                GROQ_URL,
                headers={'Authorization': f'Bearer {api_key}'},
                files={'file': (upload_path.name, fh, _content_type(upload_path))},
                data={
                    'model': GROQ_MODEL,
                    'language': language,
                    'temperature': 0,
                    'prompt': prompt or '',
                    'response_format': 'verbose_json',
                    'timestamp_granularities[]': ['word'],
                },
                timeout=300,
            )
        resp.raise_for_status()
        data = resp.json()
    finally:
        if tmp_audio:
            tmp_audio.unlink(missing_ok=True)

    words = []
    for w in data.get('words', []):
        t = (w.get('word') or '').strip()
        if not t:
            continue
        start, end = round(w['start'], 3), round(w['end'], 3)
        # un token partido como "-6" o ".1" se pega a la palabra anterior en vez de quedar suelto
        if words and t[:1] in '-.' and len(t) > 1 and t[1:2].isdigit():
            words[-1]['text'] += t
            words[-1]['end'] = end
            continue
        words.append({'text': t, 'start': start, 'end': end})
    return words


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('media')
    ap.add_argument('--prompt', default=None)
    ap.add_argument('--language', default='es')
    ap.add_argument('-o', '--out', default=None, help='escribe el JSON aqui en vez de solo imprimirlo')
    args = ap.parse_args()
    words = transcribe_words(args.media, prompt=args.prompt, language=args.language)
    if args.out:
        with open(args.out, 'w', encoding='utf-8') as fh:
            json.dump(words, fh, indent=1, ensure_ascii=False)
        print(f'-> {args.out} ({len(words)} palabras)')
    print(' '.join(f"{w['text']}@{w['start']:.2f}" for w in words))


if __name__ == '__main__':
    main()
