"""Servidor local de demonstração do app.

Serve a pasta app/ e uma rota /ultimo.json que devolve, no formato que o ESP32 manda por MQTT,
a última amostra do ano simulado (avança a cada chamada). Assim a fonte "Ao vivo (HTTP)" do app
pode ser testada sem hardware.

Uso: python app/servidor_demo.py   (abre em http://localhost:8000/)
"""
import json
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PASTA = Path(__file__).resolve().parent
ARQ = PASTA / "dados" / "ano_simulado.json"
NOMES_FILTRO = ("ok", "aviso", "troca")
NOMES_CMD = ("normal", "minimo", "espera")


class Manipulador(SimpleHTTPRequestHandler):
    pacote = None
    contador = 0

    def do_GET(self):
        if self.path.split("?")[0] == "/ultimo.json":
            a = self.pacote["anos"]["troca"]["amostras"]
            i = Manipulador.contador % len(a["dia"])
            Manipulador.contador += 7
            corpo = json.dumps({
                "t": a["dia"][i] * 86400 + a["min"][i] * 60, "p": a["p"][i], "antes_pp": a["antes"][i],
                "depois_pp": a["depois"][i], "c_est": a["c_est"][i], "filtro": NOMES_FILTRO[a["filtro"][i]],
                "cmd": NOMES_CMD[a["cmd"][i]], "h2": a["h2"][i],
            }).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)
            return
        super().do_GET()


def main(porta: int = 8000):
    if not ARQ.exists():
        sys.exit("Faltam os dados. Rode antes: python -m simulacao.ano_simulado")
    Manipulador.pacote = json.loads(ARQ.read_text(encoding="utf-8"))
    srv = ThreadingHTTPServer(("127.0.0.1", porta), partial(Manipulador, directory=str(PASTA)))
    print(f"App em http://localhost:{porta}/  (Ctrl+C para parar)")
    srv.serve_forever()


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8000)
