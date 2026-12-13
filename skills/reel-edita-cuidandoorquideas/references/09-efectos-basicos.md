# Efectos incluidos — cuidandoorquideas

Solo hay un efecto en este editor (el elegido en la entrevista). Vive en `scripts/efectos/subtitulo-karaoke/`.

## Subtítulo karaoke (`subtitulo-karaoke`)
**Qué hace:** una píldora con el texto que se está diciendo, y dentro de ella la palabra EXACTA que suena en ese
instante cambia de color (resaltado palabra a palabra, sincronizado al habla real).
**Necesita:** el `words.json` real del corte (transcripción), no texto a mano. No necesita recorte de fondo.
**Frases disparadoras:** "ponme subtítulos tipo karaoke", "resalta la palabra que estoy diciendo", "subtítulo con
la palabra activa en verde salvia (#A8C69F)".

Colores ya fijados en el bloque CLIP de `build.py`: palabra activa `#A8C69F` (verde salvia), resto `#F4F1EA`
(blanco hueso), píldora `rgba(11,13,11,.88)` (negro carbón), letra Inter, 4 palabras por píldora, pie a 520 px.

## Comandos
```bash
python3 scripts/efectos/scripts/fx_new.py subtitulo-karaoke --project <carpeta-del-video> --from <seg> --to <seg>
python3 scripts/efectos/scripts/fx_run.py "<slot>" measure.py
python3 scripts/efectos/scripts/fx_run.py "<slot>" build.py
python3 scripts/efectos/scripts/fx_run.py "<slot>" hf lint
python3 scripts/efectos/scripts/fx_run.py "<slot>" hf snapshot --at 0.5,1.5,2.5
python3 scripts/efectos/scripts/fx_run.py "<slot>" hf render
python3 scripts/efectos/scripts/fx_run.py "<slot>" check.py
python3 scripts/efectos/scripts/fx_place.py "<proyecto>" "<slot>"
```
`measure.py` mide tu clip real antes de montar nada; nunca copies el bloque CLIP de otro vídeo sin volver a medir.
Mientras el karaoke está en pantalla, oculta los subtítulos normales (no dupliques texto).
