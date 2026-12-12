/*
  Módulo de monitoramento do filtro e do ripple do eletrolisador PEM (TCC, simulação).

  ATENÇÃO: este programa NÃO foi testado em hardware. A lógica de decisão (logica_modulo.h) foi
  compilada no computador e confere com a lógica em Python (python -m simulacao.verificar_firmware).
  Tudo que fala com o ADC, com o Wi-Fi e com os relés é o esqueleto de como seria a montagem.

  O que o módulo faz:
   1. Lê dois sensores de corrente (antes e depois do filtro) com dois ADCs externos de 16 bits,
      a 200 mil amostras por segundo cada, em janelas de 50 ms (10.000 amostras).
   2. Passa cada par de janelas pela lógica (Goertzel em 10 kHz, média, histerese, atenuação do filtro).
   3. Manda o resultado em JSON por MQTT a cada segundo, e alertas na hora em que mudam.
   4. Aciona duas saídas para o comando do eletrolisador: modo mínimo e espera.

  Bibliotecas (Gerenciador de Bibliotecas da Arduino IDE): WiFi (já vem com o ESP32), PubSubClient.
  Placa: ESP32-S3 DevKitC. Os pinos abaixo são exemplos; confira com o esquema em docs/projeto_sistema.md.
*/
#include <PubSubClient.h>
#include <SPI.h>
#include <WiFi.h>

#include "../logica_modulo.h"  // lógica comum (a mesma testada no computador)

// ---------------------------------------------------------------- configuração local
const char* WIFI_SSID = "REDE_DA_PLANTA";
const char* WIFI_SENHA = "TROCAR";
const char* MQTT_SERVIDOR = "192.168.0.10";  // broker (por exemplo, Mosquitto) na rede da planta
const int MQTT_PORTA = 1883;
const char* MQTT_TOPICO_DADOS = "planta/pecem/modulo1/dados";
const char* MQTT_TOPICO_ALERTA = "planta/pecem/modulo1/alerta";

// Pinos (exemplos)
const int PINO_SPI_SCK = 12, PINO_SPI_MISO_A = 13, PINO_SPI_MISO_B = 11, PINO_CS_A = 10, PINO_CS_B = 9;
const int PINO_CMD_MINIMO = 4;  // saída para o relé do modo de corrente mínima (via optoacoplador)
const int PINO_CMD_ESPERA = 5;  // saída para o relé de espera
const int PINO_LED_ALERTA = 2;

// ---------------------------------------------------------------- amostragem
// Dois buffers de janela por sensor: enquanto um enche (na interrupção do timer), o outro é processado.
static uint16_t buf_a[2][JANELA_AMOSTRAS];
static uint16_t buf_b[2][JANELA_AMOSTRAS];
volatile int buf_enchendo = 0;
volatile int pos = 0;
volatile int janela_pronta = -1;  // índice do buffer pronto para processar, ou -1
hw_timer_t* timer = nullptr;

// Lê um ADC de 16 bits (por exemplo, ADS8860) por SPI. Aqui só o esqueleto: o ADC real
// precisa do tempo de conversão e dos pulsos de CS do datasheet.
static inline uint16_t ler_adc(int pino_cs) {
  digitalWrite(pino_cs, LOW);
  uint16_t v = SPI.transfer16(0);
  digitalWrite(pino_cs, HIGH);
  return v;
}

void IRAM_ATTR aoTimer() {  // chamada 200.000 vezes por segundo
  buf_a[buf_enchendo][pos] = ler_adc(PINO_CS_A);
  buf_b[buf_enchendo][pos] = ler_adc(PINO_CS_B);
  if (++pos >= JANELA_AMOSTRAS) {
    pos = 0;
    janela_pronta = buf_enchendo;
    buf_enchendo ^= 1;
  }
}

// ---------------------------------------------------------------- lógica e comunicação
modulo::Logica logica(modulo::parametros_padrao());
WiFiClient wifi;
PubSubClient mqtt(wifi);
int filtro_anterior = modulo::FILTRO_OK, cmd_anterior = modulo::CMD_NORMAL;
unsigned long ultimo_envio_ms = 0;

void conectar() {
  if (WiFi.status() != WL_CONNECTED) {
    WiFi.begin(WIFI_SSID, WIFI_SENHA);
    return;  // tenta de novo no próximo ciclo, sem travar a medição
  }
  if (!mqtt.connected()) mqtt.connect("modulo1");
}

void enviar_alerta(const char* tipo, const char* texto) {
  char msg[160];
  snprintf(msg, sizeof(msg), "{\"tipo\":\"%s\",\"mensagem\":\"%s\"}", tipo, texto);
  if (mqtt.connected()) mqtt.publish(MQTT_TOPICO_ALERTA, msg);
}

void enviar_dados(const modulo::Saida& s) {
  static const char* nomes_filtro[] = {"ok", "aviso", "troca"};
  static const char* nomes_cmd[] = {"normal", "minimo", "espera"};
  char msg[220];
  snprintf(msg, sizeof(msg),
           "{\"t\":%lu,\"antes_pp\":%.4f,\"depois_pp\":%.4f,\"c_est\":%.4f,\"filtro\":\"%s\",\"cmd\":\"%s\"}",
           millis() / 1000UL, s.pp_antes, s.pp_depois, s.c_est, nomes_filtro[s.filtro], nomes_cmd[s.cmd]);
  if (mqtt.connected()) mqtt.publish(MQTT_TOPICO_DADOS, msg);
}

void aplicar_comando(int cmd) {
  // Saída segura: sem energia nos relés, o eletrolisador segue o controle normal da planta.
  digitalWrite(PINO_CMD_MINIMO, cmd == modulo::CMD_MINIMO ? HIGH : LOW);
  digitalWrite(PINO_CMD_ESPERA, cmd == modulo::CMD_ESPERA ? HIGH : LOW);
}

void setup() {
  pinMode(PINO_CMD_MINIMO, OUTPUT);
  pinMode(PINO_CMD_ESPERA, OUTPUT);
  pinMode(PINO_LED_ALERTA, OUTPUT);
  pinMode(PINO_CS_A, OUTPUT);
  pinMode(PINO_CS_B, OUTPUT);
  digitalWrite(PINO_CS_A, HIGH);
  digitalWrite(PINO_CS_B, HIGH);
  SPI.begin(PINO_SPI_SCK, PINO_SPI_MISO_A, -1, -1);
  SPI.setFrequency(20000000);
  mqtt.setServer(MQTT_SERVIDOR, MQTT_PORTA);
  WiFi.mode(WIFI_STA);
  timer = timerBegin(1000000);                 // base de 1 MHz
  timerAttachInterrupt(timer, &aoTimer);
  timerAlarm(timer, 5, true, 0);               // 5 microssegundos = 200 kHz
}

void loop() {
  conectar();
  mqtt.loop();
  if (janela_pronta >= 0) {
    const int k = janela_pronta;
    janela_pronta = -1;
    const modulo::Saida s = logica.processar_janela(buf_a[k], buf_b[k], JANELA_AMOSTRAS, FS_HZ);
    aplicar_comando(s.cmd);
    digitalWrite(PINO_LED_ALERTA, s.filtro != modulo::FILTRO_OK);
    if (s.filtro != filtro_anterior) {
      if (s.filtro == modulo::FILTRO_AVISO) enviar_alerta("aviso", "Capacitancia do filtro abaixo do limite de aviso.");
      if (s.filtro == modulo::FILTRO_TROCA) enviar_alerta("troca", "Trocar o filtro de filme.");
      filtro_anterior = s.filtro;
    }
    if (s.cmd != cmd_anterior) {
      if (s.cmd != modulo::CMD_NORMAL) enviar_alerta("ripple", "Ripple nocivo depois do filtro: comando enviado ao eletrolisador.");
      cmd_anterior = s.cmd;
    }
    if (millis() - ultimo_envio_ms >= 1000) {
      enviar_dados(s);
      ultimo_envio_ms = millis();
    }
  }
}
