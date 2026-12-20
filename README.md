# API Music Controller 🎵

Controle um Arduino pela web: uma API em Python recebe o pedido pelo navegador e manda o Arduino tocar músicas no buzzer, com LEDs indicando o estado.

## Como funciona
- `api/api_musica.py` — servidor HTTP em Python (sem framework, só biblioteca padrão + pyserial) com página de controle e rotas `GET /api/status` e `POST /api/musica`
- `arduino/imperial_march.ino` — firmware do Arduino Uno: buzzer passivo, LED vermelho/verde e botão físico

Músicas: Marcha Imperial, Ode à Alegria, Frère Jacques e Brilha, Brilha, Estrelinha.

## Ligação
| Componente | Pino |
|---|---|
| Buzzer passivo | D5 |
| LED vermelho | D6 |
| LED verde | D7 |
| Botão (outro terminal no GND) | D12 |

## Rodando
1. Suba o sketch `arduino/imperial_march.ino` no Arduino Uno
2. Instale a dependência: `pip install pyserial`
3. Ajuste `PORTA_SERIAL` no topo de `api/api_musica.py` para a porta do seu Arduino
4. Rode `python api/api_musica.py` e abra `http://127.0.0.1:8000`

---
Feito por **Victor Miranda Oliveira** (Minas Gerais) — [@victor.labz](https://instagram.com/victor.labz)
