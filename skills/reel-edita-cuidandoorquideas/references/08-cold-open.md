# Arranque de impacto (cold open) — cuidandoorquideas

Los primeros 1-2 s enseñan lo más llamativo ANTES de explicar nada, para que no deslicen.

## Estilos (elige según el vídeo)
1. **Resultado real (por defecto):** la orquídea en flor, raíces sanas, la vitrina iluminada. Un plano de 1-2 s del
   final del vídeo puesto al principio.
2. **Texto-gancho sobre plano real:** pregunta o dato corto en blanco hueso con la palabra clave en verde salvia
   ("¿Tu orquídea no vuelve a florecer?"), sobre el plano más bonito, caja negro carbón.
3. **Contraste rápido:** 1 s del problema (raíz podrida) + corte seco a 1 s del resultado.

Sin imágenes de IA (desactivado en el perfil).

## Cómo se monta
El cold open se monta como **clip aparte** y se antepone con `ffmpeg concat` al render final, no dentro del
timeline de Hyperframes, para no desplazar la sincronía de subtítulos y animaciones.
