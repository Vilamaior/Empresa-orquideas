# Fase 1 — Bloquear el corte (determinista por silencedetect)

Meta: corte ágil (≈60-90s), **sin silencios en el cuerpo, sin errores, sin una sola repetición**, validado por `verify-cut.py` (exit 0) antes de animar nada.

## MÉTODO CANÓNICO — scripts, no a mano

Los timestamps de Whisper son imprecisos → cortar por ellos deja silencios y repeticiones. El corte se hace por **islotes de voz de `silencedetect`** + **última toma** + **concat sin pausas**, con tres scripts (rutas relativas a esta skill: `scripts/`):

```bash
# 0) transcribir el bruto UNA vez (word-level). Reutilizar para todo.
python3 scripts/transcribe_groq.py bruto.mp4 --language es -o edicion/bruto-word.json
#    Usa SIEMPRE este script, nunca una llamada a mano a la API: fuerza idioma es y no manda
#    ningun prompt largo por defecto (un prompt descriptivo hace que Whisper "alucine" ese
#    mismo texto en tramos de audio inciertos -- confirmado, se tragaba habla real de verdad).
#    Si el alumno tiene nombres propios dificiles, pasa --prompt con una lista corta de
#    palabras sueltas, nunca una frase.

# 1) islotes + propuesta última-toma (silencedetect)
python3 scripts/islands.py \
  --media bruto.mp4 --transcript edicion/bruto-word.json --out edicion/islands.json
#    -> revisa la tabla KEEP/DROP. Corrige a mano en islands.json los DROP que
#       la heurística no pilla: bloopers, falsos arranques, tangentes, fragmentos.

# 2) montar el corte (pega islotes sin pausas; pad hacia dentro del silencio)
python3 scripts/cut.py \
  --islands edicion/islands.json --out edicion/corte-final.mp4

# 3) COMPUERTA DURA (bloqueante): re-transcribir el corte y verificar
ffmpeg -i edicion/corte-final.mp4 -vn -ac 1 -b:a 64k -y edicion/cf.m4a
# re-transcribe
python3 scripts/verify-cut.py \
  --media edicion/corte-final.mp4 --transcript edicion/transcript-final.json
#    exit 0 = PASA. exit 1 = arregla islands.json (silencio/repetición que indique),
#    re-cut.py, re-verifica. ITERA hasta exit 0. No animes sin PASS.
```

**Por qué funciona:** silencedetect da límites exactos (no jitter), pegar islotes elimina las pausas internas, y quedarse con la última toma elimina las repeticiones. La compuerta caza lo que el ojo deja pasar.

---

## Apoyo: conocimiento de patrones (para el ajuste semántico del paso 1)

## 1. Transcripción word-level

```bash
python3 scripts/transcribe_groq.py bruto.mp4 --language es -o edicion/bruto-word.json
```
(`scripts/transcribe_groq.py`, Groq `whisper-large-v3`, `GROQ_API_KEY` de `.env.local` o variable de entorno, idioma del perfil, granularidad palabra. Si el audio >24MB, trocear con `ffmpeg -f segment` y concatenar antes de transcribir cada trozo.)

## 2. Detectar repeticiones, falsos arranques y tomas dobladas

Patrones a buscar sobre el transcript:
- **Segmentos casi-duplicados** (near-dup, sim≥0.5) — tomas repetidas obvias.
- **Trigramas word-level repetidos** — capturan repeticiones DENTRO de la frase que el nivel de segmento no ve. Ignora los que son contexto distinto a propósito.
- **Palabras dragueadas** (duración >1.5s) — candidatas a toma doblada: una palabra que dura 3-7s casi siempre esconde un silencio o que la dijo dos veces. Confírmalo con silencedetect.

Para una palabra dragueada o zona sospechosa, mira la estructura habla/silencio:
```bash
ffmpeg -i corte.mp4 -af "silencedetect=noise=-30dB:d=0.18" -f null - 2>&1 | grep silence_start
```
Si ves habla–silencio–habla dentro de lo que el transcript marca como una palabra/frase → la dijo dos veces (toma doblada) o reinició la frase (falso arranque).

**Patrones típicos** (para que sepas qué buscar):
- *Toma doblada de palabra*: una palabra dicha 2 veces con un micro-silencio entre medias.
- *Falso arranque*: frase incompleta y reinicio con la frase completa.
- *Restatement redundante*: una palabra dicha dos veces por reformulación en directo.
- *Toma con/sin detalle*: dos versiones de la misma frase con distinto nivel de detalle → quédate con la última.
- *Eco al final*: pregunta retórica repetida ("¿no?", "¿verdad?").

## 3. Regla de decisión: ÚLTIMA toma

Ante cualquier repetición, **conserva la ÚLTIMA toma completa** y elimina las anteriores. Excepción de sentido común: si la última está incompleta y la anterior es la completa, quédate con la completa — el criterio real es *que no suene repetido y tenga coherencia al leerlo seguido*.

## 4. Ejecutar el corte

Construye una lista de **keep-ranges** (segundos sobre el bruto) que excluya las tomas malas. Córtalo con ffmpeg `filter_complex` (trim+concat, re-encode, precisión de frame). Patrón:

```python
# keeps = [(start,end), ...]  en segundos
parts=[f"[0:v]trim={s}:{e},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS[a{i}]" for i,(s,e) in enumerate(keeps)]
concat="".join(f"[v{i}][a{i}]" for i in range(len(keeps)))+f"concat=n={len(keeps)}:v=1:a=1[v][a]"
# ffmpeg -y -i bruto -filter_complex "<parts;concat>" -map [v] -map [a] -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k corte-content.mp4
```

**Cortes mid-frase (quitar una repetición dentro de una frase):** los timestamps de whisper son imprecisos (±0.2-0.3s). NO cortes a ciegas por el timestamp de whisper — usa `silencedetect` para encontrar los límites de silencio reales alrededor de lo que quieres quitar y corta entre silencios. Verifica SIEMPRE re-transcribiendo (paso 5).

## 5. RE-VERIFICAR (sobre el corte ya hecho)

Lee el texto completo del corte de principio a fin buscando frases reiniciadas o conceptos repetidos. **Si aparece cualquier repetición, recórtala (sobre el corte actual) y vuelve a re-verificar.** Itera hasta que solo queden falsos positivos de contexto distinto. Solo entonces el corte está limpio.

> Comprueba la duración: objetivo 1–3 min. Si quedó <1 min, avisa (quizá cortaste de más).

## 6. COMPUERTA — aprobación

Presenta: duración final, nº de cortes, **lista de qué se eliminó y por qué** (cada repetición/error). Abre el corte para que se vea. **Espera el OK explícito.** No empieces la Fase 2 hasta que se apruebe el corte. Este es el punto donde se evita el re-trabajo caro: una vez animes, recortar obliga a re-sincronizar todo.
