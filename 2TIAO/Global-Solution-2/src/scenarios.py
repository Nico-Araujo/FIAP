"""Entrada v1 para previsões de exemplo ou um lote de inferência em JSON."""

from datetime import date, time
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

from agent import REQUIRED_COUNTS, parse_timestamp, recommend


EXAMPLES = Path(__file__).resolve().parent.parent / "docs" / "contrato" / "exemplos"
LOCAL_ZONE = ZoneInfo("America/Sao_Paulo")
PRODUCTS = ("pao_frances", "pao_doce", "croissant")
WINDOWS = {"before_last_batch": time(15), "before_close": time(17)}
TIMESTAMP = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?[+-][0-9]{2}:[0-9]{2}")


def _fields(value, required, optional=()):
    if not isinstance(value, dict) or not set(required) <= value.keys() <= (set(required) | set(optional)):
        raise ValueError(f"Campos obrigatórios: {', '.join(required)}.")


def _local_timestamp(value, business_date):
    if not isinstance(value, str) or TIMESTAMP.fullmatch(value) is None:
        raise ValueError("Informe o horário em ISO 8601 com fuso.")
    moment = parse_timestamp(value)
    local = moment.astimezone(LOCAL_ZONE)
    if local.date() != business_date or local.utcoffset() != moment.utcoffset():
        raise ValueError("O horário precisa pertencer à data do cenário no fuso de São Paulo.")
    return local


def assemble_scenarios(scenarios):
    """Valida a entrada da POC e calcula as recomendações no mesmo caminho."""
    if not isinstance(scenarios, (list, tuple)) or not scenarios:
        raise ValueError("Informe uma lista de cenários v1.")
    result = []
    scenario_ids = set()
    for scenario in scenarios:
        _fields(scenario, ("schema_version", "scenario_id", "source", "business_date", "timezone", "records"))
        scenario_id = scenario["scenario_id"]
        if not isinstance(scenario_id, str) or not scenario_id.strip() or scenario_id in scenario_ids:
            raise ValueError("Cada cenário precisa ter um identificador único.")
        scenario_ids.add(scenario_id)
        if (scenario["schema_version"], scenario["source"], scenario["timezone"]) != ("1.0", "synthetic", LOCAL_ZONE.key):
            raise ValueError(f"{scenario_id}: são esperados dados sintéticos no contrato v1 e no fuso de São Paulo.")
        try:
            business_date = date.fromisoformat(scenario["business_date"])
        except (TypeError, ValueError):
            raise ValueError(f"{scenario_id}: data inválida.") from None
        if business_date.isoformat() != scenario["business_date"]:
            raise ValueError(f"{scenario_id}: informe a data no formato AAAA-MM-DD.")

        observations = scenario["records"]
        if not isinstance(observations, list) or not observations:
            raise ValueError(f"{scenario_id}: informe ao menos uma observação.")
        keys = set()
        assembled = []
        for record in observations:
            _fields(record, ("window", "cutoff_at", "product_id", "input", "context", "forecast"), ("recommendation",))
            product = record["product_id"]
            window = record["window"]
            if product not in PRODUCTS:
                raise ValueError(f"{scenario_id}: produto desconhecido.")
            if not isinstance(window, str) or window not in WINDOWS:
                raise ValueError(f"{scenario_id}: janela de decisão desconhecida.")
            if _local_timestamp(record["cutoff_at"], business_date).time() != WINDOWS[window]:
                raise ValueError(f"{scenario_id}: horário incompatível com a janela de decisão.")
            key = (product, window)
            if key in keys:
                raise ValueError(f"{scenario_id}: observação repetida para {product} em {window}.")
            keys.add(key)

            snapshot = record["input"]
            _fields(snapshot, REQUIRED_COUNTS)
            for value in snapshot.values():
                if value is not None and (type(value) is not int or value < 0):
                    raise ValueError(f"{scenario_id}: quantidades precisam ser inteiros não negativos.")
            if window == "before_close" and snapshot["planned_batch_units"] not in (0, None):
                raise ValueError(f"{scenario_id}: a produção precisa estar encerrada no segundo corte.")

            context = record["context"]
            _fields(context, ("redistribution",))
            pickup = context["redistribution"]
            if pickup is not None:
                if window != "before_close":
                    raise ValueError(f"{scenario_id}: retirada disponível apenas no segundo corte.")
                _fields(pickup, ("eligible_units", "capacity_units", "confirm_by_at"))
                _local_timestamp(pickup["confirm_by_at"], business_date)
                if any(type(pickup[key]) is not int or pickup[key] < 0 for key in ("eligible_units", "capacity_units")):
                    raise ValueError(f"{scenario_id}: elegibilidade e capacidade precisam ser inteiros não negativos.")

            forecast = record["forecast"]
            _fields(forecast, ("status", "expected_surplus_units"))
            if None in snapshot.values() and forecast != {"status": "insufficient_data", "expected_surplus_units": None}:
                raise ValueError(f"{scenario_id}: dado operacional incompleto exige previsão indisponível.")
            assembled.append({**record, "recommendation": recommend(record)})
        result.append({**scenario, "records": assembled})
    return result


def demo_scenarios():
    high = json.loads((EXAMPLES / "sobra-alta.json").read_text(encoding="utf-8"))
    incomplete = json.loads((EXAMPLES / "dados-incompletos.json").read_text(encoding="utf-8"))
    first, second = high["records"]
    samples = (
        (first, "pao_doce", 6.4, (12, 74, 62, 12)),
        (second, "pao_doce", 3.1, (7, 86, 79, 0)),
        (first, "croissant", 17, (12, 40, 28, 13)),
        (second, "croissant", 15, (20, 53, 33, 0)),
    )
    for record, product, forecast, counts in samples:
        stock, produced, sold, planned = counts
        high["records"].append({
            "window": record["window"],
            "cutoff_at": record["cutoff_at"],
            "product_id": product,
            "input": {
                "stock_units": stock, "produced_units": produced,
                "sold_units": sold, "planned_batch_units": planned,
            },
            "context": {"redistribution": None},
            "forecast": {"status": "ok", "expected_surplus_units": forecast},
        })
    return assemble_scenarios([high, incomplete])


def load_scenarios(path=None):
    if path is None:
        return demo_scenarios(), "examples"
    return assemble_scenarios(json.loads(Path(path).read_text(encoding="utf-8"))), "file"
