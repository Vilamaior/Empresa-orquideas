/*
  Cámara ESP32-S3-CAM -> Google Drive  (v0.1)
  -------------------------------------------
  Qué hace:
   - Saca una foto cada MINUTOS_ENTRE_FOTOS y la sube a una carpeta de tu
     Google Drive ("Fotos cámara orquídeas"), con la fecha y hora en el nombre.
   - Página web con vídeo en directo, foto suelta y botón "Subir foto a Drive".

  Necesita: secrets.h con tu WiFi y la URL del script de Google
  (ver README.md, paso a paso).

  Configuración del Arduino IDE (probada en la placa de Zalo):
   Placa "ESP32S3 Dev Module" | Flash Mode QIO 80MHz | Flash Size 16MB
   PSRAM "OPI PSRAM" | USB CDC On Boot "Disabled" | Upload Speed 115200
*/

#include "esp_camera.h"
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include "esp_http_server.h"
#include "mbedtls/base64.h"
#include "secrets.h"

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
const unsigned long MINUTOS_ENTRE_FOTOS = 10;   // cada cuánto sube una foto (0 = nunca automático)
const framesize_t TAMANO_IMAGEN = FRAMESIZE_UXGA; // 1600x1200, la máxima de la OV2640
const int CALIDAD_JPEG = 10;                      // 10 = buena calidad

httpd_handle_t servidor = NULL;
unsigned long ultimaSubida = 0;
volatile bool subirAhora = false;
String ultimoResultado = "todavía ninguna";

static const char PAGINA[] = R"rawliteral(
<html><body style="background:#000;color:#3c3;font-family:sans-serif;text-align:center"
 onload="directo=function(){var c=document.getElementById('caja');c.innerHTML='';var v=document.createElement('img');v.style.maxWidth='100%';v.setAttribute('src',location.protocol+'//'+location.hostname+':81/stream');c.appendChild(v);};directo();">
<h2>Cámara orquídeas</h2>
<div id="caja"></div>
<button style="font-size:18px;padding:12px;margin:8px" onclick="directo()">Vídeo en directo</button>
<button style="font-size:18px;padding:12px;margin:8px" onclick="window.open('/foto')">Ver foto</button>
<button style="font-size:18px;padding:12px;margin:8px" onclick="fetch('/subir').then(r=>r.text()).then(t=>alert(t))">Subir foto a Drive</button>
<p><button style="font-size:14px;padding:6px" onclick="fetch('/estado').then(r=>r.text()).then(t=>alert(t))">Última subida</button></p>
</body></html>
)rawliteral";

static esp_err_t pagina_handler(httpd_req_t *req) {
  httpd_resp_set_type(req, "text/html; charset=utf-8");
  return httpd_resp_send(req, PAGINA, HTTPD_RESP_USE_STRLEN);
}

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

// Pide una subida: se hace en loop() para no bloquear el servidor web
static esp_err_t subir_handler(httpd_req_t *req) {
  subirAhora = true;
  httpd_resp_set_type(req, "text/plain; charset=utf-8");
  return httpd_resp_sendstr(req, "Subiendo foto a Drive... pulsa 'Última subida' en unos segundos.");
}

static esp_err_t estado_handler(httpd_req_t *req) {
  httpd_resp_set_type(req, "text/plain; charset=utf-8");
  return httpd_resp_sendstr(req, ultimoResultado.c_str());
}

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
  httpd_uri_t uri_pagina = { "/",       HTTP_GET, pagina_handler, NULL };
  httpd_uri_t uri_foto   = { "/foto",   HTTP_GET, foto_handler,   NULL };
  httpd_uri_t uri_subir  = { "/subir",  HTTP_GET, subir_handler,  NULL };
  httpd_uri_t uri_estado = { "/estado", HTTP_GET, estado_handler, NULL };
  if (httpd_start(&servidor, &config) == ESP_OK) {
    httpd_register_uri_handler(servidor, &uri_pagina);
    httpd_register_uri_handler(servidor, &uri_foto);
    httpd_register_uri_handler(servidor, &uri_subir);
    httpd_register_uri_handler(servidor, &uri_estado);
  }
  httpd_handle_t servidor_stream = NULL;
  config.server_port += 1;
  config.ctrl_port += 1;
  httpd_uri_t uri_stream = { "/stream", HTTP_GET, stream_handler, NULL };
  if (httpd_start(&servidor_stream, &config) == ESP_OK) {
    httpd_register_uri_handler(servidor_stream, &uri_stream);
  }
}

// ---------- Subida a Google Drive ----------
bool subirFotoADrive() {
  camera_fb_t *fb = esp_camera_fb_get();
  if (!fb) { ultimoResultado = "Error: no se pudo sacar la foto"; return false; }

  // Pasar la foto a base64 (texto), que es lo que entiende el script de Google
  size_t largo64 = 0;
  mbedtls_base64_encode(NULL, 0, &largo64, fb->buf, fb->len);
  unsigned char *b64 = (unsigned char *)ps_malloc(largo64 + 1);
  if (!b64) { esp_camera_fb_return(fb); ultimoResultado = "Error: sin memoria"; return false; }
  mbedtls_base64_encode(b64, largo64 + 1, &largo64, fb->buf, fb->len);
  size_t bytesFoto = fb->len;
  esp_camera_fb_return(fb);

  WiFiClientSecure cliente;
  cliente.setInsecure();              // no comprobamos el certificado (suficiente para pruebas)
  HTTPClient http;
  http.setTimeout(30000);
  // Google contesta con una redirección cuando ya ha guardado la foto: no hace falta seguirla
  http.setFollowRedirects(HTTPC_DISABLE_FOLLOW_REDIRECTS);
  String url = String(URL_SCRIPT) + "?clave=" + CLAVE_SCRIPT;
  bool ok = false;
  if (http.begin(cliente, url)) {
    http.addHeader("Content-Type", "text/plain");
    int codigo = http.POST(b64, largo64);
    ok = (codigo == 200 || codigo == 302);
    ultimoResultado = ok
      ? "Foto subida a Drive (" + String(bytesFoto / 1024) + " KB), hace un momento"
      : "Error al subir: código HTTP " + String(codigo);
    http.end();
  } else {
    ultimoResultado = "Error: no se pudo conectar con Google";
  }
  free(b64);
  Serial.println(ultimoResultado);
  return ok;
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

void conectarWiFi() {
  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("Conectando a la WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println();
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  Serial.println("\n=== Cámara orquídeas -> Google Drive ===");

  if (!iniciarCamara()) {
    while (true) delay(1000);
  }
  conectarWiFi();
  iniciarServidor();
  Serial.print("¡Listo! Abre en el navegador:  http://");
  Serial.println(WiFi.localIP());

  subirAhora = true;  // sube una primera foto nada más arrancar
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi perdida, reconectando...");
    conectarWiFi();
  }
  bool toca = MINUTOS_ENTRE_FOTOS > 0 &&
              millis() - ultimaSubida >= MINUTOS_ENTRE_FOTOS * 60UL * 1000UL;
  if (subirAhora || toca) {
    subirAhora = false;
    ultimaSubida = millis();
    subirFotoADrive();
  }
  delay(200);
}
