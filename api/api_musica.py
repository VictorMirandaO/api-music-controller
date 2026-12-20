import json
import time
import threading
import serial

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


# ==========================================
# CONFIGURACAO
# ==========================================

PORTA_SERIAL = "COM6"  # Altere se o Arduino estiver em outra porta
BAUD_RATE = 9600

HOST = "127.0.0.1"
PORTA_API = 8000

TEMPO_LIMITE = 190

MUSICAS = {
    "imperial": "Marcha Imperial",
    "ode": "Ode à Alegria",
    "frere": "Frère Jacques",
    "estrela": "Brilha, Brilha, Estrelinha"
}


# ==========================================
# ESTADO DO SISTEMA
# ==========================================

bloqueio = threading.Lock()
estado_lock = threading.Lock()

estado = {
    "status": "offline",
    "mensagem": "Inicializando comunicação com o Arduino...",
    "musica": None,
    "conectado": False
}

arduino = None


def atualizar_estado(status, mensagem, musica=None, conectado=None):
    with estado_lock:
        estado["status"] = status
        estado["mensagem"] = mensagem
        estado["musica"] = musica
        if conectado is not None:
            estado["conectado"] = conectado


# ==========================================
# CONEXAO COM ARDUINO
# ==========================================

def conectar_arduino():
    global arduino

    try:
        print("Conectando ao Arduino em", PORTA_SERIAL, "...")
        arduino = serial.Serial(PORTA_SERIAL, BAUD_RATE, timeout=0.2)
        time.sleep(2)
        arduino.reset_input_buffer()

        atualizar_estado(
            "ready",
            "Arduino conectado. Escolha uma música.",
            conectado=True
        )
        print("Arduino conectado com sucesso!")
        return True

    except serial.SerialException as erro:
        arduino = None
        atualizar_estado(
            "offline",
            "Arduino não encontrado. Verifique a USB e a porta serial.",
            conectado=False
        )
        print("Falha ao conectar ao Arduino:", erro)
        return False


# ==========================================
# INTERFACE WEB
# ==========================================

HTML = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#101114">
<title>Music Controller</title>
<style>
:root {
    color-scheme: dark;
    --bg: #101114;
    --surface: #181a1f;
    --surface-2: #202228;
    --line: #30333b;
    --text: #f0f0ed;
    --muted: #92959e;
    --accent: #d7b56d;
    --accent-soft: rgba(215,181,109,.12);
    --green: #78c69a;
    --red: #e17e78;
}
* { box-sizing: border-box; }
body {
    margin: 0;
    min-height: 100vh;
    background:
        radial-gradient(ellipse at 50% -20%, rgba(215,181,109,.08), transparent 48%),
        var(--bg);
    color: var(--text);
    font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    -webkit-font-smoothing: antialiased;
}
button { font: inherit; }
.shell {
    width: min(100% - 36px, 760px);
    margin: 0 auto;
    padding: 54px 0 32px;
}
.topbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
    padding-bottom: 27px;
    border-bottom: 1px solid var(--line);
}
.brand {
    display: flex;
    align-items: center;
    gap: 12px;
}
.brand-mark {
    width: 38px;
    height: 38px;
    display: grid;
    place-items: center;
    border: 1px solid #514832;
    border-radius: 11px;
    color: var(--accent);
    font-size: 18px;
}
.brand-name {
    font-size: 13px;
    font-weight: 700;
    letter-spacing: .13em;
}
.brand-caption {
    margin-top: 4px;
    color: var(--muted);
    font-size: 11px;
}
.connection {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    color: var(--muted);
    font-size: 12px;
    white-space: nowrap;
}
.dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--red);
    box-shadow: 0 0 0 4px rgba(225,126,120,.1);
}
.connection.online .dot {
    background: var(--green);
    box-shadow: 0 0 0 4px rgba(120,198,154,.1);
}
.intro { padding: 43px 0 29px; }
.eyebrow {
    color: var(--accent);
    font-size: 10px;
    font-weight: 700;
    letter-spacing: .2em;
    text-transform: uppercase;
}
h1 {
    margin: 12px 0 10px;
    font-size: clamp(30px, 6vw, 43px);
    line-height: 1.08;
    letter-spacing: -.045em;
    font-weight: 650;
}
.intro p {
    margin: 0;
    color: var(--muted);
    font-size: 14px;
    line-height: 1.65;
}
.section-head {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 12px;
    margin: 27px 0 13px;
}
.section-head h2 {
    margin: 0;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: .14em;
    color: #c3c4c8;
    text-transform: uppercase;
}
.section-head span {
    color: var(--muted);
    font-size: 11px;
}
.tracks {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
}
.track {
    position: relative;
    display: flex;
    align-items: center;
    gap: 13px;
    min-height: 82px;
    padding: 15px;
    text-align: left;
    color: var(--text);
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 12px;
    cursor: pointer;
    transition: border-color .18s ease, background .18s ease, transform .18s ease;
}
.track:hover:not(:disabled) {
    border-color: #66604f;
    background: #1d1f24;
    transform: translateY(-1px);
}
.track.selected {
    border-color: var(--accent);
    background: var(--accent-soft);
}
.track:disabled { cursor: not-allowed; opacity: .55; }
.track-icon {
    flex: 0 0 38px;
    width: 38px;
    height: 38px;
    display: grid;
    place-items: center;
    border-radius: 10px;
    background: var(--surface-2);
    color: var(--accent);
    font-size: 17px;
}
.track.selected .track-icon { background: rgba(215,181,109,.15); }
.track-copy strong {
    display: block;
    font-size: 13px;
    font-weight: 650;
}
.track-copy small {
    display: block;
    margin-top: 5px;
    color: var(--muted);
    font-size: 11px;
}
.check {
    margin-left: auto;
    color: var(--accent);
    opacity: 0;
    font-size: 14px;
}
.track.selected .check { opacity: 1; }
.actions {
    display: flex;
    gap: 10px;
    margin-top: 16px;
}
#send {
    flex: 1;
    min-height: 49px;
    padding: 0 20px;
    border: 1px solid var(--accent);
    border-radius: 9px;
    background: var(--accent);
    color: #171613;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: .09em;
    cursor: pointer;
    transition: filter .18s ease, transform .18s ease;
}
#send:hover:not(:disabled) { filter: brightness(1.08); transform: translateY(-1px); }
#send:disabled { opacity: .45; cursor: not-allowed; }
.status-card {
    margin-top: 28px;
    padding: 19px;
    border: 1px solid var(--line);
    border-radius: 12px;
    background: rgba(24,26,31,.78);
}
.status-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
}
.status-label {
    color: var(--muted);
    font-size: 10px;
    font-weight: 700;
    letter-spacing: .15em;
    text-transform: uppercase;
}
.status-tag {
    color: var(--muted);
    font-size: 10px;
    letter-spacing: .08em;
    text-transform: uppercase;
}
.status-main {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    margin-top: 16px;
}
.status-symbol {
    width: 30px;
    height: 30px;
    flex: 0 0 30px;
    display: grid;
    place-items: center;
    border-radius: 9px;
    background: var(--surface-2);
    color: var(--accent);
}
#status {
    padding-top: 2px;
    font-size: 14px;
    line-height: 1.55;
}
#details {
    margin: 14px 0 0 42px;
    color: var(--muted);
    font-size: 11px;
    line-height: 1.6;
}
.status-card[data-state="success"] .status-symbol { color: var(--green); }
.status-card[data-state="error"] .status-symbol,
.status-card[data-state="offline"] .status-symbol { color: var(--red); }
.status-card[data-state="playing"] .status-symbol { animation: pulse 1.4s infinite; }
@keyframes pulse {
    50% { box-shadow: 0 0 0 6px rgba(215,181,109,.08); }
}
.footer {
    display: flex;
    justify-content: space-between;
    gap: 12px;
    margin-top: 27px;
    padding-top: 17px;
    border-top: 1px solid var(--line);
    color: #6f727b;
    font-size: 10px;
}
@media (max-width: 520px) {
    .shell { width: min(100% - 28px, 760px); padding-top: 28px; }
    .intro { padding-top: 34px; }
    .tracks { grid-template-columns: 1fr; }
    .track { min-height: 72px; }
    .footer { flex-direction: column; }
}
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation-duration: .01ms !important; transition-duration: .01ms !important; }
}
</style>
</head>
<body>
<main class="shell">
    <header class="topbar">
        <div class="brand">
            <div class="brand-mark">♫</div>
            <div>
                <div class="brand-name">MUSIC CONTROLLER</div>
                <div class="brand-caption">Local audio interface</div>
            </div>
        </div>
        <div class="connection" id="connection">
            <span class="dot"></span>
            <span id="connectionText">Verificando dispositivo</span>
        </div>
    </header>

    <section class="intro">
        <div class="eyebrow">Audio lab / 001</div>
        <h1>Escolha o que<br>vamos ouvir.</h1>
        <p>Selecione uma faixa e envie o comando ao Arduino.<br>A reprodução começa pelo botão físico do dispositivo.</p>
    </section>

    <section aria-labelledby="libraryTitle">
        <div class="section-head">
            <h2 id="libraryTitle">Biblioteca</h2>
            <span>04 faixas disponíveis</span>
        </div>

        <div class="tracks">
            <button class="track selected" type="button" data-musica="imperial" aria-pressed="true">
                <span class="track-icon">♬</span>
                <span class="track-copy"><strong>Marcha Imperial</strong><small>Star Wars</small></span>
                <span class="check">✓</span>
            </button>
            <button class="track" type="button" data-musica="ode" aria-pressed="false">
                <span class="track-icon">♫</span>
                <span class="track-copy"><strong>Ode à Alegria</strong><small>Ludwig van Beethoven</small></span>
                <span class="check">✓</span>
            </button>
            <button class="track" type="button" data-musica="frere" aria-pressed="false">
                <span class="track-icon">♪</span>
                <span class="track-copy"><strong>Frère Jacques</strong><small>Canção tradicional</small></span>
                <span class="check">✓</span>
            </button>
            <button class="track" type="button" data-musica="estrela" aria-pressed="false">
                <span class="track-icon">✳</span>
                <span class="track-copy"><strong>Brilha, Brilha, Estrelinha</strong><small>Canção tradicional</small></span>
                <span class="check">✓</span>
            </button>
        </div>

        <div class="actions">
            <button id="send" type="button">ENVIAR PARA O DISPOSITIVO <span aria-hidden="true">↗</span></button>
        </div>
    </section>

    <section class="status-card" id="statusCard" data-state="offline" aria-live="polite">
        <div class="status-top">
            <span class="status-label">Atividade do sistema</span>
            <span class="status-tag" id="statusTag">Inicializando</span>
        </div>
        <div class="status-main">
            <span class="status-symbol" id="statusSymbol">•</span>
            <div id="status">Verificando comunicação com o Arduino...</div>
        </div>
        <div id="details">USB Serial · 9600 baud · API HTTP local</div>
    </section>

    <footer class="footer">
        <span>PYTHON API &nbsp;·&nbsp; HTTP / JSON</span>
        <span>ARDUINO UNO R3 &nbsp;·&nbsp; SERIAL</span>
    </footer>
</main>

<script>
let musicaSelecionada = "imperial";
let executando = false;
let ultimoEstado = null;

const tracks = [...document.querySelectorAll(".track")];
const sendButton = document.getElementById("send");
const statusCard = document.getElementById("statusCard");
const statusEl = document.getElementById("status");
const detailsEl = document.getElementById("details");
const statusTag = document.getElementById("statusTag");
const statusSymbol = document.getElementById("statusSymbol");
const connection = document.getElementById("connection");
const connectionText = document.getElementById("connectionText");

const nomesStatus = {
    ready: "Pronto",
    sending: "Enviando",
    waiting: "Aguardando botão",
    playing: "Reproduzindo",
    success: "Concluído",
    timeout: "Tempo esgotado",
    error: "Falha",
    offline: "Desconectado"
};

const simbolosStatus = {
    ready: "✓",
    sending: "↗",
    waiting: "Ⅱ",
    playing: "♫",
    success: "✓",
    timeout: "!",
    error: "×",
    offline: "!"
};

function renderEstado(dados) {
    if (!dados) return;
    ultimoEstado = dados;

    const status = dados.status || "offline";
    statusCard.dataset.state = status;
    statusEl.textContent = dados.mensagem || "Sem informações de estado.";
    statusTag.textContent = nomesStatus[status] || status;
    statusSymbol.textContent = simbolosStatus[status] || "•";

    const conectado = Boolean(dados.conectado);
    connection.classList.toggle("online", conectado);
    connectionText.textContent = conectado ? "Arduino conectado" : "Arduino desconectado";

    if (dados.musica) {
        detailsEl.textContent = "Faixa: " + dados.musica + " · USB Serial · 9600 baud";
    } else {
        detailsEl.textContent = "USB Serial · 9600 baud · API HTTP local";
    }

    if (!executando && status !== "sending" && status !== "waiting" && status !== "playing") {
        sendButton.disabled = !conectado;
    }
}

async function consultarEstado() {
    try {
        const resposta = await fetch("/api/status", { cache: "no-store" });
        if (!resposta.ok) throw new Error("Falha ao consultar estado");
        renderEstado(await resposta.json());
    } catch (erro) {
        statusCard.dataset.state = "offline";
        statusTag.textContent = "API indisponível";
        statusEl.textContent = "Não foi possível consultar a API local.";
        connection.classList.remove("online");
        connectionText.textContent = "Sem comunicação";
        sendButton.disabled = true;
    }
}

tracks.forEach(track => {
    track.addEventListener("click", () => {
        if (executando) return;

        tracks.forEach(item => {
            item.classList.remove("selected");
            item.setAttribute("aria-pressed", "false");
        });

        track.classList.add("selected");
        track.setAttribute("aria-pressed", "true");
        musicaSelecionada = track.dataset.musica;
    });
});

async function executarMusica() {
    if (executando) return;

    executando = true;
    sendButton.disabled = true;
    tracks.forEach(track => track.disabled = true);

    statusCard.dataset.state = "sending";
    statusTag.textContent = "Enviando";
    statusSymbol.textContent = "↗";
    statusEl.textContent = "Enviando solicitação à API local...";

    const monitoramento = setInterval(consultarEstado, 350);

    try {
        const resposta = await fetch("/api/musica", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ musica: musicaSelecionada })
        });

        const dados = await resposta.json();

        if (!resposta.ok) {
            statusCard.dataset.state = dados.status || "error";
            statusTag.textContent = nomesStatus[dados.status] || "Falha";
            statusEl.textContent = dados.mensagem || "A solicitação não foi concluída.";
        } else {
            statusCard.dataset.state = "success";
            statusTag.textContent = "Concluído";
            statusSymbol.textContent = "✓";
            statusEl.textContent = dados.mensagem + " — " + dados.musica;
        }
    } catch (erro) {
        statusCard.dataset.state = "error";
        statusTag.textContent = "Falha de comunicação";
        statusEl.textContent = "Não foi possível concluir a comunicação com a API.";
    } finally {
        clearInterval(monitoramento);
        executando = false;
        tracks.forEach(track => track.disabled = false);
        await consultarEstado();

        if (ultimoEstado && ultimoEstado.status === "success") {
            statusCard.dataset.state = "success";
            statusTag.textContent = "Concluído";
            statusSymbol.textContent = "✓";
            statusEl.textContent = ultimoEstado.mensagem;
        }
        sendButton.disabled = !(ultimoEstado && ultimoEstado.conectado);
    }
}

sendButton.addEventListener("click", executarMusica);
consultarEstado();
setInterval(consultarEstado, 1500);
</script>
</body>
</html>
"""


# ==========================================
# RESPOSTA JSON
# ==========================================

def responder_json(handler, status, dados):
    corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")

    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(corpo)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(corpo)


# ==========================================
# SERVIDOR E ENDPOINTS
# ==========================================

class APIHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path == "/":
            corpo = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(corpo)

        elif self.path == "/api/status":
            with estado_lock:
                dados = dict(estado)
            responder_json(self, 200, dados)

        else:
            responder_json(self, 404, {
                "status": "error",
                "mensagem": "Endpoint não encontrado"
            })

    def do_POST(self):
        if self.path != "/api/musica":
            responder_json(self, 404, {
                "status": "error",
                "mensagem": "Endpoint não encontrado"
            })
            return

        try:
            tamanho = int(self.headers.get("Content-Length", 0))
            if tamanho <= 0 or tamanho > 4096:
                raise ValueError("Tamanho inválido")

            dados = json.loads(self.rfile.read(tamanho))

            if not isinstance(dados, dict):
                raise ValueError("JSON deve ser um objeto")

        except (json.JSONDecodeError, UnicodeDecodeError, ValueError):
            responder_json(self, 400, {
                "status": "error",
                "mensagem": "JSON inválido"
            })
            return

        musica = dados.get("musica")

        if musica not in MUSICAS:
            responder_json(self, 400, {
                "status": "error",
                "mensagem": "Música não cadastrada"
            })
            return

        if arduino is None or not arduino.is_open:
            atualizar_estado(
                "offline",
                "Arduino desconectado. Verifique a porta USB.",
                MUSICAS[musica],
                conectado=False
            )
            responder_json(self, 503, {
                "status": "offline",
                "mensagem": "Arduino não está conectado."
            })
            return

        if not bloqueio.acquire(blocking=False):
            responder_json(self, 409, {
                "status": "error",
                "mensagem": "Já existe uma execução em andamento."
            })
            return

        nome = MUSICAS[musica]

        try:
            print("\nNova requisição:", nome)

            atualizar_estado(
                "sending",
                "Enviando comando ao Arduino...",
                nome,
                conectado=True
            )

            arduino.reset_input_buffer()
            comando = f"START:{musica}\n"
            arduino.write(comando.encode("utf-8"))
            arduino.flush()

            prazo = time.monotonic() + TEMPO_LIMITE

            while time.monotonic() < prazo:
                linha = arduino.readline().decode(
                    "utf-8", errors="ignore"
                ).strip()

                if not linha:
                    continue

                print("[ARDUINO]", linha)

                if linha == f"WAIT_BUTTON:{musica}":
                    atualizar_estado(
                        "waiting",
                        "Aguardando você apertar o botão físico...",
                        nome,
                        conectado=True
                    )

                elif linha == f"PLAYING:{musica}":
                    atualizar_estado(
                        "playing",
                        "Reproduzindo " + nome + "...",
                        nome,
                        conectado=True
                    )

                elif linha == f"DONE:{musica}":
                    atualizar_estado(
                        "success",
                        "Execução concluída com sucesso!",
                        nome,
                        conectado=True
                    )

                    responder_json(self, 200, {
                        "status": "success",
                        "musica": nome,
                        "dispositivo": "Arduino Uno R3",
                        "confirmacao": f"DONE:{musica}",
                        "mensagem": "Execução concluída com sucesso."
                    })
                    print("Execução confirmada!")
                    return

                elif linha == "ERROR:BUTTON_TIMEOUT":
                    atualizar_estado(
                        "timeout",
                        "Tempo de espera pelo botão esgotado.",
                        nome,
                        conectado=True
                    )
                    responder_json(self, 408, {
                        "status": "timeout",
                        "mensagem": "Você não apertou o botão a tempo."
                    })
                    return

                elif linha.startswith("ERROR:"):
                    atualizar_estado(
                        "error",
                        "O Arduino informou um erro: " + linha,
                        nome,
                        conectado=True
                    )
                    responder_json(self, 500, {
                        "status": "error",
                        "mensagem": linha
                    })
                    return

            atualizar_estado(
                "timeout",
                "Tempo limite da API excedido.",
                nome,
                conectado=True
            )
            responder_json(self, 504, {
                "status": "timeout",
                "mensagem": "Tempo limite excedido."
            })

        except serial.SerialException as erro:
            atualizar_estado(
                "offline",
                "Falha na comunicação serial.",
                nome,
                conectado=False
            )
            responder_json(self, 503, {
                "status": "error",
                "mensagem": "Falha na comunicação serial: " + str(erro)
            })

        except (BrokenPipeError, ConnectionResetError):
            print("O navegador encerrou a conexão.")

        finally:
            bloqueio.release()

    def log_message(self, formato, *args):
        print("[HTTP]", formato % args)


# ==========================================
# INICIALIZACAO
# ==========================================

if __name__ == "__main__":
    conectar_arduino()

    servidor = ThreadingHTTPServer((HOST, PORTA_API), APIHandler)

    print("\n===================================")
    print("       API MUSIC CONTROLLER")
    print("===================================")
    print("Arduino:", PORTA_SERIAL)
    print(f"Endereco: http://{HOST}:{PORTA_API}")
    print("\nMusicas cadastradas:")

    for identificador, nome in MUSICAS.items():
        print("-", identificador, ":", nome)

    print("\nAguardando requisicoes...")

    try:
        servidor.serve_forever()

    except KeyboardInterrupt:
        print("\nEncerrando servidor...")

    finally:
        servidor.server_close()
        if arduino is not None and arduino.is_open:
            arduino.close()
        print("Conexao encerrada.")
