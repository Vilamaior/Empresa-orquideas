# Cámara ESP32-S3-CAM → Google Drive (v0.1)

Saca una foto cada 10 minutos (configurable) y la guarda en tu Google Drive,
en la carpeta **"Fotos cámara orquídeas"**, con nombres tipo `2026-12-14_20-50-00.jpg`.
También tiene página web con vídeo en directo y un botón **"Subir foto a Drive"**.

Funciona así: la placa manda la foto a un pequeño **script de Google** (Google Apps Script)
que está en tu cuenta, y el script la guarda en tu Drive. Así la placa no necesita tu contraseña de Google.

## Paso 1. Crear el script de Google (una sola vez)
1. Entra en https://script.google.com con tu cuenta de Google → **Proyecto nuevo**.
2. Borra lo que hay y pega el contenido de `google-apps-script.gs`.
3. Cambia `CLAVE` por una palabra secreta tuya (la usarás también en `secrets.h`).
4. Guarda (icono del disquete). Ponle de nombre "Cámara orquídeas".
5. Arriba, elige la función **probarPermisos** y pulsa **Ejecutar**. Google pide permisos:
   **Revisar permisos** → tu cuenta → *Configuración avanzada* → *Ir a Cámara orquídeas* → **Permitir**.
6. **Implementar → Nueva implementación** → tipo (rueda dentada) **Aplicación web**:
   - Ejecutar como: **Yo**
   - Quién tiene acceso: **Cualquier usuario**
   - Pulsa **Implementar** y copia la **URL de la aplicación web** (termina en `/exec`).

> "Cualquier usuario" significa que cualquiera con la URL podría enviar fotos, por eso
> el script pide la clave. No compartas la URL ni la clave.

## Paso 2. Preparar la placa
1. Copia `secrets.h.example` como `secrets.h` y rellena WiFi, URL del script y la clave.
   La WiFi tiene que tener Internet (2,4 GHz).
2. Configuración del Arduino IDE (probada en tu placa):
   - Placa **ESP32S3 Dev Module** · Flash Mode **QIO 80MHz** · Flash Size **16MB**
   - Partition Scheme **16M Flash (3MB APP/9.9MB FATFS)** · PSRAM **OPI PSRAM**
   - USB CDC On Boot **Disabled** · Upload Speed **115200**
3. Sube el programa y abre el Monitor Serie a 115200. Al arrancar sube una primera foto y verás
   `Foto subida a Drive (… KB)`.

## Ajustes (al principio del `.ino`)
- `MINUTOS_ENTRE_FOTOS`: cada cuánto sube una foto (0 = solo con el botón).
- `TAMANO_IMAGEN`: por defecto 1600x1200 (la máxima de la OV2640).
- `CALIDAD_JPEG`: 10 = buena calidad.

## Problemas típicos
| Mensaje | Causa |
|---|---|
| `Error al subir: código HTTP 401/403` | El script no está publicado con acceso "Cualquier usuario" |
| `Error al subir: código HTTP -1` o `-11` | Sin Internet o la foto tarda demasiado: prueba `TAMANO_IMAGEN = FRAMESIZE_SVGA` |
| Llega la foto pero no aparece en Drive | Revisa la clave: tiene que ser igual en el script y en `secrets.h` |
| Si cambias el script | Hay que hacer **Implementar → Gestionar implementaciones → Editar → Nueva versión** |
