# Prueba de cámara ESP32-S3-CAM (v0.1)

Primer programa para ver qué imagen saca la cámara. Crea una página web
con **vídeo en directo** y un botón para **sacar una foto** (se abre como JPG
y se puede guardar desde el navegador).

## Placa
- ESP32-S3-CAM con PSRAM (tipo Freenove / GOOUUU, N8R8 o N16R8).
- Cámara OV2640 (u OV3660/OV5640, también valen).
- Los pines están al principio del `.ino`, en el bloque **PINES DE LA CÁMARA**.
  Si tu placa es de otro modelo y da "Error al iniciar la cámara", hay que cambiar ese bloque.

## Librerías
Ninguna extra: todo viene con el paquete de placas **esp32 de Espressif**
(Arduino IDE > Gestor de placas > "esp32" de Espressif Systems).

## Pasos
1. Copia `secrets.h.example` como `secrets.h` en esta carpeta y escribe tu WiFi (red de 2,4 GHz).
2. En el Arduino IDE, menú **Herramientas** (configuración probada con la placa de Zalo el 2026-12-14):
   - Placa: **ESP32S3 Dev Module** (¡no "ESP32 Dev Module" ni "ESP32S3 Dev Module Octal (WROOM2)"!)
   - Flash Mode: **QIO 80MHz** (con "OPI" el programa se cuelga y la placa se reinicia cada 8 s)
   - Flash Size: **16MB**
   - Partition Scheme: **16M Flash (3MB APP/9.9MB FATFS)**
   - PSRAM: **OPI PSRAM**
   - USB CDC On Boot: **Disabled** (la placa usa el puerto `/dev/cu.usbserial-…`)
   - Upload Speed: **115200** (a 921600 falla con "The chip stopped responding")
3. Conecta la placa por USB y pulsa **Subir**.
4. Abre el **Monitor Serie** a **115200** baudios. Verás algo así:
   ```
   Sensor detectado: PID 0x26
   ¡Listo! Abre en el navegador:  http://192.168.1.45
   ```
5. Abre esa dirección en el móvil u ordenador (misma WiFi).
   - `http://IP/` → página con el vídeo en directo
   - `http://IP/foto` → una foto suelta en JPG

## Ajustes rápidos (en el `.ino`)
- `TAMANO_IMAGEN`: resolución (por defecto 800x600; `FRAMESIZE_UXGA` = 1600x1200 para la máxima de la OV2640).
- `CALIDAD_JPEG`: 10 = mejor calidad, números más altos = más ligera.
- `set_vflip` / `set_hmirror`: pon `1` si la imagen sale al revés o en espejo.

## Problemas típicos
| Síntoma | Causa probable |
|---|---|
| `Error al iniciar la cámara: 0x105` o `0x20004` | Cable plano mal metido o pines de otro modelo de placa |
| `Aviso: no se detecta PSRAM` | Herramientas > PSRAM no está en "OPI PSRAM" |
| Se queda en "Conectando a la WiFi....." | Nombre/contraseña mal o la red es solo de 5 GHz |
| Monitor Serie en blanco | USB CDC On Boot en "Disabled" o velocidad distinta de 115200 |
| Imagen verdosa o muy oscura los primeros segundos | Normal: el sensor ajusta la exposición |

## Dónde se guardan las fotos
En ningún sitio de la placa: la foto se abre en el navegador y la guardas tú
(en el móvil, mantener pulsada la imagen → Guardar; en el Mac, clic derecho → Guardar imagen).

## Versiones
- v0.1 (2026-12-14): vídeo en directo + foto. Sin compilar en la nube (la red no permite
  descargar el paquete ESP32); probar en el Arduino IDE.
