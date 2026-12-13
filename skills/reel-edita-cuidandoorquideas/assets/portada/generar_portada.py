#!/usr/bin/env python3
"""Portada de Short/Reel de cuidandoorquideas (modelo aprobado por Zalo, 2026-12-11).

Diseño: 1080x1920. Franja superior negro carbón con "cuidandoorquideas" + línea verde bosque,
fotograma del vídeo oscurecido, píldora verde bosque (p. ej. "PARTE 1"), titular grande en blanco hueso
con UNA palabra clave en verde salvia subrayada, y borde verde: marco verde bosque (28 px) + línea
interior verde salvia (5 px). Letra Inter.

Uso:
  python3 generar_portada.py --frame fotograma.png --salida portada.png \
      --titulo "¿Una maceta|que se riega|*sola?" --etiqueta "PARTE 1"
  - "|" separa líneas; la palabra que empieza por "*" va en verde salvia y subrayada.
  - Saca el fotograma con: ffmpeg -ss <seg> -i video.mp4 -frames:v 1 fotograma.png
  - --sin-borde para la versión sin marco.
"""
import argparse
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

W, H = 1080, 1920
NEGRO = (11, 13, 11)
BOSQUE = (31, 90, 58)
SALVIA = (168, 198, 159)
HUESO = (244, 241, 234)
F = "/usr/share/fonts/opentype/inter/Inter-{}.otf"


def font(peso, tam):
    try:
        return ImageFont.truetype(F.format(peso), tam)
    except OSError:
        return ImageFont.load_default()


def cover(img):
    r = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * r), round(img.height * r)), Image.LANCZOS)
    x, y = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((x, y, x + W, y + H))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--frame", required=True)
    a.add_argument("--salida", required=True)
    a.add_argument("--titulo", required=True)
    a.add_argument("--etiqueta", default="")
    a.add_argument("--marca", default="cuidandoorquideas")
    a.add_argument("--sin-borde", action="store_true")
    o = a.parse_args()

    img = cover(Image.open(o.frame).convert("RGB"))
    img = ImageEnhance.Brightness(img).enhance(0.62)
    d = ImageDraw.Draw(img)

    # Franja superior con la marca
    d.rectangle((0, 0, W, 260), fill=NEGRO)
    fm = font("SemiBold", 40)
    tw = d.textlength(o.marca, font=fm)
    d.text(((W - tw) / 2, 128), o.marca, font=fm, fill=HUESO)
    d.rectangle(((W - tw) / 2, 188, (W + tw) / 2, 193), fill=BOSQUE)

    y = 320
    if o.etiqueta:
        fe = font("Bold", 36)
        ew = d.textlength(o.etiqueta, font=fe)
        d.rounded_rectangle(((W - ew) / 2 - 32, y, (W + ew) / 2 + 32, y + 62), radius=31, fill=BOSQUE)
        d.text(((W - ew) / 2, y + 10), o.etiqueta, font=fe, fill=HUESO)
        y += 130

    ft = font("Bold", 112)
    lh = 138
    for linea in o.titulo.split("|"):
        palabras = linea.split()
        limpias = [p.lstrip("*") for p in palabras]
        esp = d.textlength(" ", font=ft)
        total = sum(d.textlength(p, font=ft) for p in limpias) + esp * (len(palabras) - 1)
        x = (W - total) / 2
        for p, lp in zip(palabras, limpias):
            clave = p.startswith("*")
            d.text((x + 3, y + 4), lp, font=ft, fill=(0, 0, 0))  # sombra
            d.text((x, y), lp, font=ft, fill=SALVIA if clave else HUESO)
            pw = d.textlength(lp, font=ft)
            if clave:
                d.rectangle((x, y + lh + 10, x + pw, y + lh + 16), fill=SALVIA)
            x += pw + esp
        y += lh

    if not o.sin_borde:
        d.rectangle((0, 0, W - 1, H - 1), outline=BOSQUE, width=28)
        d.rectangle((28, 28, W - 29, H - 29), outline=SALVIA, width=5)

    img.save(o.salida)
    print("OK", o.salida)


if __name__ == "__main__":
    main()
