#include "esp_camera.h"
#include <WiFi.h>
#include <WebServer.h>

// ================= WIFI SETTINGS =================

const char* ssid = "YOUR_WIFI_NAME";
const char* password = "YOUR_WIFI_PASSWORD";

#define FLASH_LED_PIN 4

WebServer server(80);

// ================= AI THINKER PIN CONFIG =================

#define PWDN_GPIO_NUM     32
#define RESET_GPIO_NUM    -1
#define XCLK_GPIO_NUM      0
#define SIOD_GPIO_NUM     26
#define SIOC_GPIO_NUM     27
#define Y9_GPIO_NUM       35
#define Y8_GPIO_NUM       34
#define Y7_GPIO_NUM       39
#define Y6_GPIO_NUM       36
#define Y5_GPIO_NUM       21
#define Y4_GPIO_NUM       19
#define Y3_GPIO_NUM       18
#define Y2_GPIO_NUM        5
#define VSYNC_GPIO_NUM    25
#define HREF_GPIO_NUM     23
#define PCLK_GPIO_NUM     22

// ================= CAMERA CAPTURE =================

void handleCapture() {

  Serial.println("Capturing image...");

  digitalWrite(FLASH_LED_PIN, HIGH);
  delay(600);

  camera_fb_t *fb = esp_camera_fb_get();

  if (!fb) {
    digitalWrite(FLASH_LED_PIN, LOW);
    server.send(500, "text/plain", "Capture failed");
    Serial.println("Camera capture failed");
    return;
  }

  WiFiClient client = server.client();

  size_t imageSize = fb->len;
  size_t sent = 0;

  // HTTP response headers
  client.print("HTTP/1.1 200 OK\r\n");
  client.print("Content-Type: image/jpeg\r\n");
  client.print("Content-Length: ");
  client.print(imageSize);
  client.print("\r\n");
  client.print("Connection: close\r\n");
  client.print("\r\n");

  // Send JPEG in smaller chunks
  unsigned long lastProgress = millis();

  while (sent < imageSize && client.connected()) {

    size_t chunkSize = imageSize - sent;

    if (chunkSize > 1024) {
      chunkSize = 1024;
    }

    size_t written = client.write(fb->buf + sent, chunkSize);

    if (written > 0) {
      sent += written;
      lastProgress = millis();
    }
    else {
      if (millis() - lastProgress > 10000) {
        Serial.println("Image transmission timeout");
        break;
      }

      delay(1);
    }
  }

  client.flush();

  Serial.print("Image size: ");
  Serial.println(imageSize);

  Serial.print("Bytes sent: ");
  Serial.println(sent);

  if (sent == imageSize) {
    Serial.println("Image transmission successful!");
  }
  else {
    Serial.println("Image transmission incomplete!");
  }

  esp_camera_fb_return(fb);

  digitalWrite(FLASH_LED_PIN, LOW);
}

// ================= SETUP =================

void setup() {

  Serial.begin(115200);

  pinMode(FLASH_LED_PIN, OUTPUT);
  digitalWrite(FLASH_LED_PIN, LOW);

  camera_config_t config;

  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;

  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;

  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;

  config.pin_sscb_sda = SIOD_GPIO_NUM;
  config.pin_sscb_scl = SIOC_GPIO_NUM;

  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;

  config.xclk_freq_hz = 20000000;
  config.pixel_format = PIXFORMAT_JPEG;

  config.frame_size = FRAMESIZE_VGA;
  config.jpeg_quality = 10;
  config.fb_count = 1;

  // Initialize camera
  if (esp_camera_init(&config) != ESP_OK) {
    Serial.println("Camera init failed");
    return;
  }

  // ================= SENSOR SETTINGS =================

  sensor_t *s = esp_camera_sensor_get();

  s->set_brightness(s, 2);
  s->set_contrast(s, 1);
  s->set_saturation(s, 1);
  s->set_gainceiling(s, GAINCEILING_128X);
  s->set_exposure_ctrl(s, 1);
  s->set_aec2(s, 1);
  s->set_ae_level(s, 2);
  s->set_awb_gain(s, 1);

  // ================= WIFI CONNECTION =================

  WiFi.begin(ssid, password);

  Serial.print("Connecting");

  while (WiFi.status() != WL_CONNECTED) {
    delay(800);
    Serial.print(".");
  }

  Serial.println();
  Serial.print("Camera Ready! IP: ");
  Serial.println(WiFi.localIP());

  // ================= WEB SERVER =================

  server.on("/capture", HTTP_GET, handleCapture);

  server.begin();

  Serial.println("Camera server started!");
}

// ================= LOOP =================

void loop() {

  server.handleClient();

}
