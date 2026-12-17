#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>
#include <SPI.h>
#include <MFRC522.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

#define SS_PIN D8
#define RST_PIN D0     // YOUR wiring
#define BUZZER D3      // Changed for safety

MFRC522 rfid(SS_PIN, RST_PIN);
LiquidCrystal_I2C lcd(0x27, 16, 2);

const char* ssid = "YOUR_WIFI_NAME";
const char* password = "YOUR_WIFI_PASSWORD";
const char* serverUrl = "http://YOUR_SERVER_IP:5000/receive";

WiFiClient client;

void beep() {
  digitalWrite(BUZZER, HIGH);
  delay(120);
  digitalWrite(BUZZER, LOW);
}

void setup() {
  Serial.begin(115200);
  SPI.begin();
  rfid.PCD_Init();

  pinMode(BUZZER, OUTPUT);
  digitalWrite(BUZZER, LOW);

  lcd.init();
  lcd.backlight();

  lcd.setCursor(0,0);
  lcd.print("Connecting WiFi");

  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    lcd.setCursor(0,1);
    lcd.print("Please Wait...");
  }

  lcd.clear();
  lcd.setCursor(0,0);
  lcd.print("WiFi Connected");
  delay(1500);

  lcd.clear();
  lcd.setCursor(0,0);
  lcd.print("Ready to Scan");
}

void loop() {

  if (!rfid.PICC_IsNewCardPresent() || !rfid.PICC_ReadCardSerial())
    return;

  beep();   // Only beep when scanned

  String uid = "";
  for (byte i = 0; i < rfid.uid.size; i++) {
    uid += String(rfid.uid.uidByte[i], HEX);
  }
  uid.toUpperCase();

  lcd.clear();
  lcd.setCursor(0,0);
  lcd.print("Checking...");
  lcd.setCursor(0,1);
  lcd.print(uid);

  if (WiFi.status() == WL_CONNECTED) {

    HTTPClient http;
    http.begin(client, serverUrl);
    http.addHeader("Content-Type", "application/x-www-form-urlencoded");

    String postData = "uid=" + uid;
    int httpCode = http.POST(postData);

    if (httpCode > 0) {
      String response = http.getString();

      lcd.clear();
      lcd.setCursor(0,0);
      lcd.print("Card:");
      lcd.print(uid);

      lcd.setCursor(0,1);
      lcd.print(response);   // PRESENT / UNAUTHORIZED
    } 
    else {
      lcd.clear();
      lcd.setCursor(0,0);
      lcd.print("Server Error");
    }

    http.end();
  }

  delay(3000);

  lcd.clear();
  lcd.setCursor(0,0);
  lcd.print("Ready to Scan");

  rfid.PICC_HaltA();
}
