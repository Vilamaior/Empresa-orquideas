# Hoja de marca — cuidandoorquideas

El motor consulta este archivo en cada vídeo. Todo lo visual sale de aquí.

## Idea
Negro = marca premium. Verde = marca ecológica y natural. Elegante, sobrio, nada de neón ni colores chillones.
El protagonista es la planta real: los gráficos acompañan, no tapan.

## Paleta
| Uso | Nombre | Hex |
|---|---|---|
| Fondo de cajas, chips, pantalla de cierre, contorno de subtítulos | Negro carbón | `#0B0D0B` |
| Secundario: barra lateral de cajas, líneas finas, botón de llamada a la acción | Verde bosque | `#1F5A3A` |
| ACENTO: palabra clave, etiqueta pequeña ("PASO 2"), segunda línea de titulares | Verde salvia | `#A8C69F` |
| Texto principal (en vez de blanco puro) | Blanco hueso | `#F4F1EA` |

Cajas de texto: negro carbón al ~88-90 % de opacidad. Fondos de B-roll/escena: negro carbón con un brillo radial
muy suave en verde bosque; nunca color plano chillón.

## Tipografía
Inter (en `scripts/efectos/_shared/fonts/`, con `fonts.css`). Bold/800 para titulares y subtítulos, SemiBold para
etiquetas. Sin segunda familia decorativa.

## Encuadre
No sale nadie a cámara: se ven las MANOS y las PLANTAS/VITRINAS, con la voz de Zalo por encima.
- Plano completo (full-frame) siempre; no hay PiP ni pantalla partida de cámara.
- Detalle (raíces, hojas, flor, sensores) en primer plano: usa snap-zoom suave sobre `#vidzoom` en palabras clave.
- Nunca deformar: recortar/escalar a 1080x1920 conservando proporción.

## Logo
Todavía no hay logo. Cuando exista: pequeño, arriba a la derecha, lejos del tercio inferior.

## Estética y ritmo
- "Sobrio-premium-natural" con ritmo ÁGIL: vídeos cortos y llamativos para atraer público.
- Duración máxima 50 s. Beat visual ≤ 4 s (algo cambia en pantalla al menos cada 4 s).
- Transiciones: cortes secos o fundidos cortos a negro. Sin efectos llamativos.
- Corrección de color suave: negros profundos, verdes naturales de las hojas. No cambiar el color real de las flores.

## Sonido
Solo la voz de Zalo, salvo un sonido de impacto en el arranque de 2 s. Sin música (la música, si la quiere, la añade él en la app al publicar).
Voz limpia: `afftdn` + `loudnorm` a unos -14 LUFS.

## Posición del texto (regla del motor)
Sin cara en plano, el texto va en la franja media-baja: ancla rótulos en `top:1040px` y subtítulos con el pie a
~520 px del borde inferior. NUNCA en el 20 % inferior (lo tapa la interfaz de las apps) ni tapando la planta
cuando la planta es lo que se enseña (si choca, sube el texto o muévelo arriba a la izquierda).
