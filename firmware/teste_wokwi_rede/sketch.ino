// Teste de rede do ESP32 no Wokwi.
// Objetivo: confirmar que o ESP32 simulado consegue conectar no Wi-Fi e pedir uma página
// de internet pública (saída). Se aparecer "Codigo HTTP: 200" no monitor serial, a rede está ok.
// Este teste não usa a API do projeto ainda: é só o primeiro passo.

#include <WiFi.h>
#include <HTTPClient.h>

const char* WIFI_NOME = "Wokwi-GUEST";   // rede aberta do simulador, sem senha
const char* WIFI_SENHA = "";
const int WIFI_CANAL = 6;

// Serviço público de teste que devolve o que foi enviado (só para ver se a conexão funciona).
const char* URL_TESTE = "http://httpbin.org/get";

void setup() {
  Serial.begin(115200);
  delay(500);
  Serial.println("Conectando no Wi-Fi do simulador...");
  WiFi.begin(WIFI_NOME, WIFI_SENHA, WIFI_CANAL);

  // Espera sem limite de tentativas (o simulador pode demorar alguns segundos).
  // Mostra o status a cada 2 segundos para diagnóstico.
  unsigned long inicio = millis();
  while (WiFi.status() != WL_CONNECTED) {
    delay(200);
    if (millis() - inicio > 60000) {
      Serial.println("\nFalha: 60 segundos sem conectar. Status: " + String(WiFi.status()));
      return;
    }
    if ((millis() - inicio) % 2000 < 200) {
      Serial.println("\nAguardando Wi-Fi... status " + String(WiFi.status()));
    }
  }
  Serial.println("\nWi-Fi conectado. IP do ESP32: " + WiFi.localIP().toString());

  Serial.println("Pedindo: " + String(URL_TESTE));
  HTTPClient http;
  http.begin(URL_TESTE);
  int codigo = http.GET();
  Serial.println("Codigo HTTP: " + String(codigo));
  if (codigo > 0) {
    String corpo = http.getString();
    Serial.println("Inicio da resposta:");
    Serial.println(corpo.substring(0, 300));
  } else {
    Serial.println("Erro na requisição: " + http.errorToString(codigo));
  }
  http.end();
}

void loop() {
  delay(5000);
}
