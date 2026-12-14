/*
  Prueba de cámara ESP32-S3-CAM  (v0.1)
  ------------------------------------
  Qué hace: se conecta a tu WiFi y crea una página web donde ves
  la imagen de la cámara en directo y puedes sacar una foto.

  Uso:
   1. Copia secrets.h.example como secrets.h y pon tu WiFi.
   2. Placa: "ESP32S3 Dev Module"  |  PSRAM: "OPI PSRAM"
      Flash Size: el de tu placa (8 MB o 16 MB)  |  USB CDC On Boot: "Enabled"
   3. Sube el programa, abre el Monitor Serie a 115200 baudios
      y copia la dirección IP que aparece en el navegador (móvil u ordenador
      conectado a la misma WiFi).

  Pines: los de las placas "ESP32-S3-CAM" tipo Freenove / GOOUUU
  (mismo esquema que la ESP32-S3-EYE). Si tu placa es otra, solo
  hay que cambiar el bloque PINES DE LA CÁMARA.
*/

#include "esp_camera.h"
#include <WiFi.h>
#include "esp_http_server.h"
// Si existe secrets.h, se conecta a tu WiFi. Si no existe, la placa crea
// su propia red WiFi "Camara-Orquideas" (sin contraseña de tu casa):
// conéctate a ella con el móvil y abre http://192.168.4.1
#if __has_include("secrets.h")
  #include "secrets.h"
  #define USAR_WIFI_CASA 1
#else
  #define USAR_WIFI_CASA 0
#endif
#define RED_PROPIA_NOMBRE "Camara-Orquideas"
#define RED_PROPIA_CLAVE  "orquideas123"   // mínimo 8 caracteres

// ===== PINES DE LA CÁMARA =====
#define PWDN_GPIO_NUM   -1
#define RESET_GPIO_NUM  -1
#define XCLK_GPIO_NUM   15
#define SIOD_GPIO_NUM    4
#define SIOC_GPIO_NUM    5
#define Y9_GPIO_NUM     16
#define Y8_GPIO_NUM     17
#define Y7_GPIO_NUM     18
#define Y6_GPIO_NUM     12
#define Y5_GPIO_NUM     10
#define Y4_GPIO_NUM      8
#define Y3_GPIO_NUM      9
#define Y2_GPIO_NUM     11
#define VSYNC_GPIO_NUM   6
#define HREF_GPIO_NUM    7
#define PCLK_GPIO_NUM   13

// ===== AJUSTES =====
// Tamaño de imagen. Opciones: FRAMESIZE_VGA (640x480), FRAMESIZE_SVGA (800x600),
// FRAMESIZE_XGA (1024x768), FRAMESIZE_HD (1280x720), FRAMESIZE_UXGA (1600x1200)
const framesize_t TAMANO_IMAGEN = FRAMESIZE_SVGA;
const int CALIDAD_JPEG = 12;   // 10 = mejor calidad, 63 = peor (más ligera)

httpd_handle_t servidor = NULL;

// ---------- Página web ----------
static const char PAGINA[] = R"rawliteral(
<html><body style="background:#000;color:#3c3;font-family:sans-serif;text-align:center"
 onload="directo=function(){var c=document.getElementById('caja');c.innerHTML='';var v=document.createElement('img');v.style.maxWidth='100%';v.setAttribute('src',location.protocol+'//'+location.hostname+':81/stream');c.appendChild(v);};directo();">
<h2>Cámara ESP32-S3</h2>
<div id="caja"></div>
<button style="font-size:18px;padding:12px;margin:8px" onclick="directo()">Vídeo en directo</button>
<button style="font-size:18px;padding:12px;margin:8px" onclick="window.open('/foto')">Sacar foto</button>
</body></html>
)rawliteral";

static esp_err_t pagina_handler(httpd_req_t *req) {
  httpd_resp_set_type(req, "text/html; charset=utf-8");
  return httpd_resp_send(req, PAGINA, HTTPD_RESP_USE_STRLEN);
}

// ---------- Foto suelta (JPEG) ----------
static esp_err_t foto_handler(httpd_req_t *req) {
  camera_fb_t *fb = esp_camera_fb_get();
  if (!fb) {
    Serial.println("Error: no se pudo sacar la foto");
    httpd_resp_send_500(req);
    return ESP_FAIL;
  }
  httpd_resp_set_type(req, "image/jpeg");
  httpd_resp_set_hdr(req, "Content-Disposition", "inline; filename=foto.jpg");
  esp_err_t res = httpd_resp_send(req, (const char *)fb->buf, fb->len);
  Serial.printf("Foto enviada: %u bytes\n", fb->len);
  esp_camera_fb_return(fb);
  return res;
}

// ---------- Vídeo en directo (MJPEG) ----------
#define LIMITE "orquideaframe"
static const char *TIPO_STREAM = "multipart/x-mixed-replace;boundary=" LIMITE;
static const char *SEPARADOR   = "\r\n--" LIMITE "\r\n";
static const char *CABECERA    = "Content-Type: image/jpeg\r\nContent-Length: %u\r\n\r\n";

static esp_err_t stream_handler(httpd_req_t *req) {
  char cab[64];
  esp_err_t res = httpd_resp_set_type(req, TIPO_STREAM);
  if (res != ESP_OK) return res;
  httpd_resp_set_hdr(req, "Access-Control-Allow-Origin", "*");

  while (true) {
    camera_fb_t *fb = esp_camera_fb_get();
    if (!fb) { Serial.println("Error: fotograma perdido"); res = ESP_FAIL; break; }
    size_t n = snprintf(cab, sizeof(cab), CABECERA, fb->len);
    res = httpd_resp_send_chunk(req, SEPARADOR, strlen(SEPARADOR));
    if (res == ESP_OK) res = httpd_resp_send_chunk(req, cab, n);
    if (res == ESP_OK) res = httpd_resp_send_chunk(req, (const char *)fb->buf, fb->len);
    esp_camera_fb_return(fb);
    if (res != ESP_OK) break;   // el navegador se ha cerrado
  }
  return res;
}

void iniciarServidor() {
  httpd_config_t config = HTTPD_DEFAULT_CONFIG();

  httpd_uri_t uri_pagina = { "/",     HTTP_GET, pagina_handler, NULL };
  httpd_uri_t uri_foto   = { "/foto", HTTP_GET, foto_handler,   NULL };
  if (httpd_start(&servidor, &config) == ESP_OK) {
    httpd_register_uri_handler(servidor, &uri_pagina);
    httpd_register_uri_handler(servidor, &uri_foto);
  }

  // El vídeo va en otro puerto (81) para que la foto funcione a la vez
  httpd_handle_t servidor_stream = NULL;
  config.server_port += 1;
  config.ctrl_port += 1;
  httpd_uri_t uri_stream = { "/stream", HTTP_GET, stream_handler, NULL };
  if (httpd_start(&servidor_stream, &config) == ESP_OK) {
    httpd_register_uri_handler(servidor_stream, &uri_stream);
  }
}

bool iniciarCamara() {
  camera_config_t c = {};
  c.ledc_channel = LEDC_CHANNEL_0;
  c.ledc_timer   = LEDC_TIMER_0;
  c.pin_d0 = Y2_GPIO_NUM;  c.pin_d1 = Y3_GPIO_NUM;
  c.pin_d2 = Y4_GPIO_NUM;  c.pin_d3 = Y5_GPIO_NUM;
  c.pin_d4 = Y6_GPIO_NUM;  c.pin_d5 = Y7_GPIO_NUM;
  c.pin_d6 = Y8_GPIO_NUM;  c.pin_d7 = Y9_GPIO_NUM;
  c.pin_xclk = XCLK_GPIO_NUM;   c.pin_pclk = PCLK_GPIO_NUM;
  c.pin_vsync = VSYNC_GPIO_NUM; c.pin_href = HREF_GPIO_NUM;
  c.pin_sccb_sda = SIOD_GPIO_NUM; c.pin_sccb_scl = SIOC_GPIO_NUM;
  c.pin_pwdn = PWDN_GPIO_NUM;   c.pin_reset = RESET_GPIO_NUM;
  c.xclk_freq_hz = 20000000;
  c.pixel_format = PIXFORMAT_JPEG;
  c.frame_size   = TAMANO_IMAGEN;
  c.jpeg_quality = CALIDAD_JPEG;
  c.grab_mode    = CAMERA_GRAB_LATEST;

  if (psramFound()) {
    c.fb_location = CAMERA_FB_IN_PSRAM;
    c.fb_count = 2;
  } else {
    Serial.println("Aviso: no se detecta PSRAM. Revisa Herramientas > PSRAM: OPI PSRAM");
    c.fb_location = CAMERA_FB_IN_DRAM;
    c.frame_size = FRAMESIZE_VGA;
    c.fb_count = 1;
  }

  esp_err_t err = esp_camera_init(&c);
  if (err != ESP_OK) {
    Serial.printf("Error al iniciar la cámara: 0x%x (revisa el cable plano y los pines)\n", err);
    return false;
  }

  sensor_t *s = esp_camera_sensor_get();
  Serial.printf("Sensor detectado: PID 0x%x\n", s->id.PID);  // 0x26 = OV2640, 0x3660 = OV3660, 0x5640 = OV5640
  // Si la imagen sale al revés, cambia estos 0 por 1:
  s->set_vflip(s, 0);
  s->set_hmirror(s, 0);
  return true;
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  Serial.println("\n=== Prueba de cámara ESP32-S3-CAM ===");

  if (!iniciarCamara()) {
    while (true) delay(1000);  // sin cámara no hay nada que hacer
  }

#if USAR_WIFI_CASA
  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("Conectando a la WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println();
  IPAddress ip = WiFi.localIP();
#else
  WiFi.mode(WIFI_AP);
  WiFi.softAP(RED_PROPIA_NOMBRE, RED_PROPIA_CLAVE);
  Serial.printf("Red propia creada: %s  (clave: %s)\n", RED_PROPIA_NOMBRE, RED_PROPIA_CLAVE);
  IPAddress ip = WiFi.softAPIP();
#endif

  iniciarServidor();
  Serial.print("¡Listo! Abre en el navegador:  http://");
  Serial.println(ip);
}

void loop() {
  delay(10000);  // todo lo hace el servidor web
}
