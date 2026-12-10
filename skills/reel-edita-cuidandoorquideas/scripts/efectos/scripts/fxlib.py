#!/usr/bin/env python3
"""Ayudas compartidas de los slots de efecto (fx_new.py, fx_run.py, fx_place.py). Solo libreria estandar.

Un efecto en efectos-basicos/index.json es uno de dos tipos ("status"):
  listo     empaquetado: efectos-basicos/<key>/ trae measure.py + build.py + check.py (+ prep.py si hace falta)
            y slot.json (que necesita, si usa recorte de fondo). fx_new.py monta el slot, se rellena el bloque
            CLIP, se corren los comandos de effect.md y se añade con fx_place.py.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
EFFECTS = os.path.dirname(HERE)      # assets/efectos-basicos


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


def index():
    """-> {key: entry} desde efectos-basicos/index.json"""
    return {e['key']: e for e in (read(os.path.join(EFFECTS, 'index.json'), {}) or {}).get('efectos', [])}


def slot_meta(key):
    return read(os.path.join(EFFECTS, key, 'slot.json'))


def ready_keys():
    return sorted(k for k, e in index().items() if e.get('status') == 'listo' and slot_meta(k))


# ------------------------------------------------------------------ palabras: el inicio real de cada una
def word_onsets(words, db_hop_sec=0.01):
    """Ajusta el 'start' de cada palabra (words.json, Whisper) a la subida de volumen real: Whisper se adelanta
    hasta 0.3s. `words` ya trae {'text','start','end'}; se les añade 'onset' (segundos) y 'frame' (a 30fps).
    Recibe en vez del audio ya la envolvente de dB por si varios efectos la calculan una sola vez (ver loudness_db)."""
    return words  # los efectos concretos llaman snap_onsets() de más abajo con su propia envolvente


def loudness_db(samples_i16, rate, hop_sec=0.01):
    """Envolvente de volumen (dB) de una pista mono PCM 16-bit, una ventana de hop_sec."""
    import array
    hop = max(1, int(rate * hop_sec))
    n = len(samples_i16) // hop
    out = []
    for i in range(n):
        chunk = samples_i16[i * hop:(i + 1) * hop]
        if not chunk:
            out.append(-90.0)
            continue
        s = sum(x * x for x in chunk) / len(chunk)
        rms = s ** 0.5 / 32768.0
        out.append(20 * (0 if rms <= 1e-9 else __import__('math').log10(rms)))
    return out


def snap_onsets(words, db, hop_sec=0.01, fps=30):
    """words con 'start'/'end' (segundos, Whisper) -> copia con 'onset' (segundos, ajustado a la subida de volumen
    mas cercana) y 'frame' (onset * fps). Busca la mayor subida entre 0.12s antes y 0.35s despues del start de
    Whisper, nunca mas alla del end. Si no hay subida clara, se queda con el tiempo de Whisper."""
    out = []
    prev_end_idx = -1
    for w in words:
        a = max(prev_end_idx + 1, int((w['start'] - 0.12) / hop_sec))
        b = min(len(db) - 2, int(min(w['start'] + 0.35, w.get('end', w['start'] + 0.4) - 0.03) / hop_sec))
        best, best_rise = None, 0.0
        for i in range(max(0, a), max(0, b)):
            rise = db[i + 1] - db[i]
            if rise > best_rise and db[i + 1] > -45:
                best_rise, best = rise, i
        onset = best * hop_sec if best is not None and best_rise >= 4 else w['start']
        w2 = dict(w)
        w2['onset'] = round(onset, 3)
        w2['frame'] = int(round(onset * fps))
        w2['rise_db'] = round(best_rise, 1)
        out.append(w2)
        prev_end_idx = int(w2['end'] / hop_sec) if w2.get('end') else (best or 0)
    return out


# ------------------------------------------------------------------ lo que todo build.py necesita del slot
def load_clip(here='.'):
    c = read(os.path.join(here, 'clip.json'))
    if not c:
        sys.exit('falta clip.json: este script corre dentro de un slot montado con fx_new.py')
    return c


def load_words(here='.'):
    return read(os.path.join(here, 'words.json'), []) or []


def has_cutout(here='.'):
    return os.path.isfile(os.path.join(here, 'assets', 'subject.webm'))


# ------------------------------------------------------------------ el documento Hyperframes de un slot
HTML_DOC = """<!doctype html>
<html lang="es" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>{title}</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<link rel="stylesheet" href="assets/fonts/fonts.css" />
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{margin:0;width:1080px;height:1920px;overflow:hidden;background:{bg}}}
{style}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{duration}" data-width="1080" data-height="1920">
{body}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{paused:true}});
{script}
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""


def write_index(here, title, duration, body, style='', script='', bg='#000'):
    """Escribe <here>/index.html con el esqueleto estandar de un slot (ver HTML_DOC)."""
    html = HTML_DOC.format(title=title, bg=bg, duration=f'{duration:.4f}', body=body, style=style, script=script)
    with open(os.path.join(here, 'index.html'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(html)


def find_word(words, phrase, nth=1):
    """indice de la primera palabra de `phrase` dentro de `words` (la n-esima vez que se dice), o None."""
    def norm(s):
        return ''.join(ch for ch in s.lower() if ch.isalnum())
    want = [norm(x) for x in phrase.split()]
    have = [norm(w['text']) for w in words]
    seen = 0
    for i in range(len(have) - len(want) + 1):
        if have[i:i + len(want)] == want:
            seen += 1
            if seen == nth:
                return i
    return None
