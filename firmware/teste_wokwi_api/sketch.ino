// ESP32 no Wokwi pedindo decisão ao controlador (API) pela internet, com previsão das próximas horas.
// 1) GET /oi  2) POST /decisao com a situação da hora e a previsão de sol
// No monitor serial deve aparecer: código 200 e a decisão de cada pilha (carga A e carga BC).

#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>

const char* WIFI_NOME = "Wokwi-GUEST";
const char* WIFI_SENHA = "";
const int WIFI_CANAL = 6;

// Endereço público da API (túnel de teste). Se o túnel reiniciar, este endereço muda.
const char* URL_API = "https://dip-staffing-transit-planner.trycloudflare.com";

void conectarWifi() {
  Serial.println("Conectando no Wi-Fi do simulador...");
  WiFi.begin(WIFI_NOME, WIFI_SENHA, WIFI_CANAL);
  unsigned long inicio = millis();
  while (WiFi.status() != WL_CONNECTED) {
    delay(200);
    if (millis() - inicio > 60000) {
      Serial.println("Falha: 60 segundos sem conectar.");
      return;
    }
  }
  Serial.println("Wi-Fi conectado. IP do ESP32: " + WiFi.localIP().toString());
}

void setup() {
  Serial.begin(115200);
  delay(500);
  conectarWifi();
  if (WiFi.status() != WL_CONNECTED) return;

  WiFiClientSecure cliente;
  cliente.setInsecure();   // teste: não confere o certificado
  HTTPClient http;

  Serial.println("\nPergunta 1: GET /oi");
  http.begin(cliente, String(URL_API) + "/oi");
  int codigo = http.GET();
  Serial.println("Codigo HTTP: " + String(codigo));
  if (codigo > 0) Serial.println("Resposta: " + http.getString());
  http.end();

  // Situação das 9h: sol de 750 kW agora e previsão do sol para as próximas horas (kW).
  Serial.println("\nPergunta 2: POST /decisao (9h, sol 750 kW, previsão para 12 horas)");
  http.begin(cliente, String(URL_API) + "/decisao");
  http.addHeader("Content-Type", "application/json");
  String pedido = "{\"hora\":9,\"potencia_disponivel_kw\":750,"
                  "\"previsao_kw\":[800,820,780,700,600,450,300,150,60,20,0,0],"
                  "\"preco_rs_mwh\":0}";
  codigo = http.POST(pedido);
  Serial.println("Codigo HTTP: " + String(codigo));
  if (codigo > 0) Serial.println("Resposta: " + http.getString());
  http.end();

  Serial.println("\nFim do teste.");
}

void loop() {
  delay(5000);
}
