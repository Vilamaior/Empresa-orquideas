# Subtítulos — cuidandoorquideas

Siempre llevan subtítulos, con la palabra clave resaltada en verde salvia `#A8C69F`.

## Estilo por defecto: subtítulo karaoke
Usa el efecto `subtitulo-karaoke` (ver `09-efectos-basicos.md`): píldora negro carbón, texto blanco hueso, la palabra
que suena en verde salvia, Inter, máximo 4 palabras por píldora, pie a ~520 px del borde inferior.

## Alternativa ligera: beats con `captions.py`
Para tramos cortos o si el karaoke da problemas:
```bash
python3 scripts/captions.py --transcript edicion/transcript-final.json --max-words 3 \
  --keywords "<lista>" --out motion/captions.json
```
Palabra resaltada en `var(--accent)`; texto Inter 800 blanco hueso con contorno/sombra negro carbón.

## Qué resaltar (`--keywords`)
Todo lo siguiente, sacado del contenido real de CADA vídeo:
- **Cifras:** días, °C, % de humedad, horas de luz, minutos de remojo.
- **Nombres de orquídeas y partes:** Phalaenopsis, Paphiopedilum, Masdevallia, Dendrobium, raíz, vara, keiki...
- **Consejos clave:** la acción que resume el paso ("inmersión", "corta", "no riegues").
Revisa la ortografía de los nombres botánicos antes de renderizar.

## Reglas
- Máximo 2 líneas y ~32 caracteres por línea.
- Nunca en el 20 % inferior; si tapan lo que se enseña de la planta, sube la zona de subtítulos.
- El texto sale SIEMPRE de la transcripción real del corte, nunca escrito a mano de memoria.
