// Sensor de temperatura da pilha A (software próprio, no Wokwi).
// A cada 3 segundos pergunta ao endereço central (gateway) a temperatura da pilha e mostra no LCD
// e no monitor serial. O valor vem da planta virtual; o sensor não inventa número.

#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

const char* WIFI_NOME = "Wokwi-GUEST";
const char* WIFI_SENHA = "";
const int WIFI_CANAL = 6;

// Endereço público do gateway dos sensores (túnel de teste; muda se o túnel reiniciar).
const char* URL_GATEWAY = "https://slow-upgrade-streams-occasion.trycloudflare.com";

LiquidCrystal_I2C lcd(0x27, 16, 2);

void mostrar(const String& linha1, const String& linha2) {
  lcd.clear();
  lcd.setCursor(0, 0); lcd.print(linha1.substring(0, 16));
  lcd.setCursor(0, 1); lcd.print(linha2.substring(0, 16));
}

void setup() {
  Serial.begin(115200);
  lcd.init();
  lcd.backlight();
  mostrar("Sensor temp.", "conectando...");
  WiFi.begin(WIFI_NOME, WIFI_SENHA, WIFI_CANAL);
  unsigned long inicio = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - inicio < 60000) delay(200);
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("Wi-Fi conectado. IP: " + WiFi.localIP().toString());
    mostrar("Sensor temp.", "Wi-Fi ok");
  } else {
    Serial.println("Falha: sem Wi-Fi em 60 s");
    mostrar("Sem Wi-Fi", "");
  }
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) { delay(3000); return; }
  WiFiClientSecure cliente;
  cliente.setInsecure();          // teste: não confere o certificado
  HTTPClient http;
  http.begin(cliente, String(URL_GATEWAY) + "/temperatura_pilha_A");
  int codigo = http.GET();
  if (codigo == 200) {
    String corpo = http.getString();
    int i = corpo.indexOf("temperatura_pilha_A_C\":");
    String valor = i >= 0 ? corpo.substring(i + 23, corpo.indexOf(',', i + 23)) : "?";
    Serial.println("temperatura da pilha A: " + valor + " C");
    mostrar("Pilha A: " + valor + " C", "sensor temp. OK");
  } else {
    Serial.println("erro HTTP " + String(codigo));
    mostrar("Erro leitura", "HTTP " + String(codigo));
  }
  http.end();
  delay(3000);
}
