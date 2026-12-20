
#include <Arduino.h>

/*
  ============================================
  API MUSIC CONTROLLER
  MULTI MUSIC EDITION
  Arduino Uno R3

  D5  = Buzzer passivo
  D6  = LED vermelho
  D7  = LED verde
  D12 = Botao fisico (outro terminal no GND)

  Serial: 9600 baud
  ============================================
*/

const byte BUZZER = 5;
const byte LED_VERMELHO = 6;
const byte LED_VERDE = 7;
const byte BOTAO = 12;

const int BPM = 120;
const unsigned long TEMPO_BOTAO = 180000UL;

struct Nota {
  int frequencia;
  byte divisor;
};

// Frequencias das notas
#define NOTE_A3  220
#define NOTE_AS3 233
#define NOTE_B3  247
#define NOTE_C4  262
#define NOTE_CS4 277
#define NOTE_D4  294
#define NOTE_DS4 311
#define NOTE_E4  330
#define NOTE_F4  349
#define NOTE_FS4 370
#define NOTE_G4  392
#define NOTE_GS4 415
#define NOTE_A4  440
#define NOTE_AS4 466
#define NOTE_B4  494
#define NOTE_C5  523
#define NOTE_CS5 554
#define NOTE_D5  587
#define NOTE_DS5 622
#define NOTE_E5  659
#define NOTE_F5  698
#define NOTE_FS5 740
#define NOTE_G5  784
#define NOTE_GS5 831
#define NOTE_A5  880

bool executando = false;

// ============================================
// 1. MARCHA IMPERIAL
// Melodia original enviada pelo usuario
// 42 notas, com duracoes originais
// ============================================

const Nota marcha[] = {
  {NOTE_A4, 4}, {NOTE_A4, 4}, {NOTE_A4, 4},
  {NOTE_F4, 8}, {NOTE_C5, 16}, {NOTE_A4, 4},
  {NOTE_F4, 8}, {NOTE_C5, 16}, {NOTE_A4, 2},

  {NOTE_E5, 4}, {NOTE_E5, 4}, {NOTE_E5, 4},
  {NOTE_F5, 8}, {NOTE_C5, 16}, {NOTE_GS4, 4},
  {NOTE_F4, 8}, {NOTE_C5, 16}, {NOTE_A4, 2},

  {NOTE_A5, 4}, {NOTE_A4, 8}, {NOTE_A4, 16},
  {NOTE_A5, 4}, {NOTE_GS5, 8}, {NOTE_G5, 16},
  {NOTE_FS5, 16}, {NOTE_F5, 16}, {NOTE_FS5, 16},

  {NOTE_AS4, 8}, {NOTE_DS5, 4}, {NOTE_D5, 8},
  {NOTE_CS5, 16}, {NOTE_C5, 16}, {NOTE_B4, 16},
  {NOTE_C5, 16},

  {NOTE_F4, 8}, {NOTE_GS4, 4}, {NOTE_F4, 8},
  {NOTE_A4, 4}, {NOTE_C5, 8}, {NOTE_A4, 4},
  {NOTE_C5, 8}, {NOTE_E5, 2}
};

// ============================================
// 2. ODE A ALEGRIA
// ============================================

const Nota ode[] = {
  {NOTE_E4,4}, {NOTE_E4,4}, {NOTE_F4,4}, {NOTE_G4,4},
  {NOTE_G4,4}, {NOTE_F4,4}, {NOTE_E4,4}, {NOTE_D4,4},
  {NOTE_C4,4}, {NOTE_C4,4}, {NOTE_D4,4}, {NOTE_E4,4},
  {NOTE_E4,4}, {NOTE_D4,8}, {NOTE_D4,2},

  {NOTE_E4,4}, {NOTE_E4,4}, {NOTE_F4,4}, {NOTE_G4,4},
  {NOTE_G4,4}, {NOTE_F4,4}, {NOTE_E4,4}, {NOTE_D4,4},
  {NOTE_C4,4}, {NOTE_C4,4}, {NOTE_D4,4}, {NOTE_E4,4},
  {NOTE_D4,4}, {NOTE_C4,8}, {NOTE_C4,2}
};

// ============================================
// 3. FRERE JACQUES
// ============================================

const Nota frere[] = {
  {NOTE_C4,4}, {NOTE_D4,4}, {NOTE_E4,4}, {NOTE_C4,4},
  {NOTE_C4,4}, {NOTE_D4,4}, {NOTE_E4,4}, {NOTE_C4,4},

  {NOTE_E4,4}, {NOTE_F4,4}, {NOTE_G4,2},
  {NOTE_E4,4}, {NOTE_F4,4}, {NOTE_G4,2},

  {NOTE_G4,8}, {NOTE_A4,8}, {NOTE_G4,8},
  {NOTE_F4,8}, {NOTE_E4,4}, {NOTE_C4,4},

  {NOTE_G4,8}, {NOTE_A4,8}, {NOTE_G4,8},
  {NOTE_F4,8}, {NOTE_E4,4}, {NOTE_C4,4},

  {NOTE_C4,4}, {NOTE_G4,4}, {NOTE_C4,2},
  {NOTE_C4,4}, {NOTE_G4,4}, {NOTE_C4,2}
};

// ============================================
// 4. BRILHA, BRILHA, ESTRELINHA
// ============================================

const Nota estrela[] = {
  {NOTE_C4,4}, {NOTE_C4,4}, {NOTE_G4,4}, {NOTE_G4,4},
  {NOTE_A4,4}, {NOTE_A4,4}, {NOTE_G4,2},

  {NOTE_F4,4}, {NOTE_F4,4}, {NOTE_E4,4}, {NOTE_E4,4},
  {NOTE_D4,4}, {NOTE_D4,4}, {NOTE_C4,2},

  {NOTE_G4,4}, {NOTE_G4,4}, {NOTE_F4,4}, {NOTE_F4,4},
  {NOTE_E4,4}, {NOTE_E4,4}, {NOTE_D4,2},

  {NOTE_G4,4}, {NOTE_G4,4}, {NOTE_F4,4}, {NOTE_F4,4},
  {NOTE_E4,4}, {NOTE_E4,4}, {NOTE_D4,2},

  {NOTE_C4,4}, {NOTE_C4,4}, {NOTE_G4,4}, {NOTE_G4,4},
  {NOTE_A4,4}, {NOTE_A4,4}, {NOTE_G4,2},

  {NOTE_F4,4}, {NOTE_F4,4}, {NOTE_E4,4}, {NOTE_E4,4},
  {NOTE_D4,4}, {NOTE_D4,4}, {NOTE_C4,2}
};

// ============================================
// CONTROLE DOS COMPONENTES
// ============================================

void desligarTudo() {
  noTone(BUZZER);
  digitalWrite(LED_VERMELHO, LOW);
  digitalWrite(LED_VERDE, LOW);
}

void piscarSucesso() {
  for (byte i = 0; i < 3; i++) {
    digitalWrite(LED_VERDE, HIGH);
    delay(250);

    digitalWrite(LED_VERDE, LOW);
    delay(250);
  }
}

bool aguardarClique() {
  unsigned long inicio = millis();

  // Se o botao ja estiver pressionado, espera soltar.
  while (digitalRead(BOTAO) == LOW) {
    if (millis() - inicio >= TEMPO_BOTAO) {
      return false;
    }
    delay(10);
  }

  // Aguarda um novo clique.
  while (millis() - inicio < TEMPO_BOTAO) {
    if (digitalRead(BOTAO) == LOW) {
      delay(40);

      if (digitalRead(BOTAO) == LOW) {
        while (digitalRead(BOTAO) == LOW) {
          if (millis() - inicio >= TEMPO_BOTAO) {
            return false;
          }
          delay(10);
        }

        delay(40);
        return true;
      }
    }

    delay(5);
  }

  return false;
}

// ============================================
// REPRODUCAO DA MUSICA
// ============================================

void tocarMusica(const Nota notas[], int total) {
  const int duracaoBase = 60000 / BPM;

  for (int i = 0; i < total; i++) {
    int frequencia = notas[i].frequencia;
    int duracao = (duracaoBase * 4) / notas[i].divisor;

    // Alternancia dos LEDs acompanhando as notas.
    if (i % 2 == 0) {
      digitalWrite(LED_VERMELHO, HIGH);
      digitalWrite(LED_VERDE, LOW);
    } else {
      digitalWrite(LED_VERMELHO, LOW);
      digitalWrite(LED_VERDE, HIGH);
    }

    if (frequencia > 0) {
      tone(BUZZER, frequencia);
    } else {
      noTone(BUZZER);
    }

    // Pequena separacao entre as notas.
    int pausa = max(20, duracao / 10);
    delay(duracao - pausa);

    noTone(BUZZER);
    digitalWrite(LED_VERMELHO, LOW);
    digitalWrite(LED_VERDE, LOW);

    delay(pausa);
  }
}

// ============================================
// FLUXO DE EXECUCAO
// ============================================

void executarMusica(
  const String &id,
  const Nota notas[],
  int total
) {
  executando = true;

  digitalWrite(LED_VERMELHO, HIGH);
  digitalWrite(LED_VERDE, LOW);

  Serial.print("WAIT_BUTTON:");
  Serial.println(id);

  if (!aguardarClique()) {
    desligarTudo();
    Serial.println("ERROR:BUTTON_TIMEOUT");
    executando = false;
    return;
  }

  Serial.print("PLAYING:");
  Serial.println(id);

  tocarMusica(notas, total);

  digitalWrite(LED_VERMELHO, LOW);
  piscarSucesso();

  desligarTudo();
  delay(1000);

  Serial.print("DONE:");
  Serial.println(id);

  executando = false;
}

// ============================================
// COMANDOS RECEBIDOS DO PYTHON
// ============================================

void processarComando(String comando) {
  comando.trim();

  if (comando == "START:imperial") {
    executarMusica(
      "imperial",
      marcha,
      sizeof(marcha) / sizeof(marcha[0])
    );
  }
  else if (comando == "START:ode") {
    executarMusica(
      "ode",
      ode,
      sizeof(ode) / sizeof(ode[0])
    );
  }
  else if (comando == "START:frere") {
    executarMusica(
      "frere",
      frere,
      sizeof(frere) / sizeof(frere[0])
    );
  }
  else if (comando == "START:estrela") {
    executarMusica(
      "estrela",
      estrela,
      sizeof(estrela) / sizeof(estrela[0])
    );
  }
  else {
    Serial.println("ERROR:UNKNOWN_COMMAND");
  }
}

// ============================================
// SETUP
// ============================================

void setup() {
  pinMode(BUZZER, OUTPUT);
  pinMode(LED_VERMELHO, OUTPUT);
  pinMode(LED_VERDE, OUTPUT);
  pinMode(BOTAO, INPUT_PULLUP);

  desligarTudo();

  Serial.begin(9600);
  Serial.setTimeout(1000);

  Serial.println("READY");
}

// ============================================
// LOOP
// ============================================

void loop() {
  if (Serial.available() > 0 && !executando) {
    String comando = Serial.readStringUntil('\n');
    comando.trim();

    if (comando.length() > 0) {
      processarComando(comando);
    }
  }
}
