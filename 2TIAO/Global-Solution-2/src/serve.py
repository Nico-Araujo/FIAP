"""Servidor local da demonstração. Execute depois de compilar o painel."""

import argparse
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from urllib.parse import urlsplit

from agent import AGENT_VERSION, decision_receipt
from scenarios import load_scenarios
from simulation import DEMO_DEMAND, compare_scenarios


ROOT = Path(__file__).resolve().parent
MAX_REQUEST_BYTES = 4096


class PanelHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT / "dist"), **kwargs)

    def _json(self, payload, status=HTTPStatus.OK):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/api/scenarios":
            self._json({
                "agent_version": AGENT_VERSION,
                "forecast_origin": self.server.forecast_origin,
                "scenarios": self.server.scenarios,
                "comparisons": self.server.comparisons,
            })
        elif path.startswith("/api/"):
            self._json({"error": "Rota não encontrada."}, HTTPStatus.NOT_FOUND)
        else:
            super().do_GET()

    def do_POST(self):
        if urlsplit(self.path).path != "/api/decisions":
            self._json({"error": "Rota não encontrada."}, HTTPStatus.NOT_FOUND)
            return
        if self.headers.get_content_type() != "application/json":
            self._json({"error": "Envie uma decisão em JSON."}, HTTPStatus.UNSUPPORTED_MEDIA_TYPE)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= MAX_REQUEST_BYTES:
                raise ValueError("Tamanho da decisão inválido.")
            request = json.loads(self.rfile.read(size))
            if not isinstance(request, dict):
                raise ValueError("Formato de decisão inválido.")
            scenario = next(
                (scenario for scenario in self.server.scenarios if scenario["scenario_id"] == request.get("scenario_id")),
                None,
            )
            if scenario is None:
                raise ValueError("Cenário não encontrado.")
            cutoff = request.get("cutoff_at")
            if not isinstance(cutoff, str):
                raise ValueError("O horário de corte é obrigatório.")
            # A demonstração avalia cada fotografia no próprio horário simulado.
            payload = decision_receipt(scenario, request, as_of=cutoff)
        except (ValueError, UnicodeError) as exc:
            self._json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
            return
        self._json({**payload, "forecast_origin": self.server.forecast_origin})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--scenario-file", type=Path, help="Lote JSON de cenários v1 com as previsões.")
    source.add_argument("--model-run-dir", type=Path, help="Pasta gerada pelo integrador do modelo treinado.")
    parser.add_argument("--demand-file", type=Path, help="Trajetórias de demanda para a comparação diária.")
    args = parser.parse_args()
    if not (ROOT / "dist" / "index.html").is_file():
        parser.error("Compile o painel em src com npm run build antes de iniciar.")
    if args.model_run_dir and args.demand_file:
        parser.error("Use a trajetória exportada junto ao modelo ao informar --model-run-dir.")
    try:
        if args.model_run_dir:
            scenarios, _ = load_scenarios(args.model_run_dir / "cenarios.json")
            origin, demand = "model", args.model_run_dir / "demanda.json"
        else:
            scenarios, origin = load_scenarios(args.scenario_file)
            demand = args.demand_file or (DEMO_DEMAND if args.scenario_file is None else None)
        comparisons = compare_scenarios(scenarios, demand)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    with ThreadingHTTPServer(("127.0.0.1", args.port), PanelHandler) as server:
        server.scenarios = scenarios
        server.forecast_origin = origin
        server.comparisons = comparisons
        print(f"Painel disponível em http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
