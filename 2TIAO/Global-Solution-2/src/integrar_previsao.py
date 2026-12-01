"""Executa o modelo versionado nas datas de teste e exporta a entrada do painel."""

import argparse
from collections import defaultdict
import csv
from datetime import date
import json
from math import isfinite
from pathlib import Path
from statistics import mean
import subprocess
import sys
from tempfile import TemporaryDirectory

from agent import AGENT_VERSION, CLOSING_HOUR, LAST_BATCH_HOUR
from scenarios import LOCAL_ZONE, PRODUCTS, assemble_scenarios
from simulation import compare_scenarios


MODEL_DIR = Path(__file__).resolve().parent.parent / "previsao"
COUNT_FIELDS = {
    "stock_units": "estoque_no_corte",
    "produced_units": "produzido_ate_corte",
    "sold_units": "vendas_ate_corte",
    "planned_batch_units": "producao_planejada_restante",
}
INT_FEATURES = (
    "horario_corte", "feriado", "dia_pagamento", *COUNT_FIELDS.values(),
    "nao_atendida_ate_corte", "vendas_ultima_hora", "vendas_penultima_hora",
)
SCORE_FIELDS = ("sold_units", "discarded_units", "redistributed_units", "unmet_demand_units")
ALTERNATIVES = ("baseline", "adjusted", "redistributed")


def _csv(path):
    with path.open(encoding="utf-8", newline="") as archive:
        return list(csv.DictReader(archive))


def _key(row):
    return row["data"], row["produto"], int(row["horario_corte"])


def _timestamp(day, hour, minute=0):
    return date.fromisoformat(day).isoformat() + f"T{hour:02d}:{minute:02d}:00-03:00"


def _write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def infer(model_dir, rows):
    # O alvo e as colunas de referência ficam fora de cada chamada de inferência.
    inputs = [
        {
            "data": row["data"],
            "produto": row["produto"],
            **{field: int(row[field]) for field in INT_FEATURES},
            **{field: float(row[field]) for field in ("temp_max", "chuva_mm")},
        }
        for row in rows
    ]
    with TemporaryDirectory() as temp:
        source = Path(temp) / "entrada.json"
        _write(source, inputs)
        result = subprocess.run(
            [sys.executable, str(model_dir / "src modelo" / "prever.py"), str(source)],
            cwd=model_dir, capture_output=True, text=True, check=True,
        )
    output = json.loads(result.stdout)
    if not isinstance(output, list) or [_key(row) for row in output] != [_key(row) for row in rows]:
        raise ValueError("A inferência precisa devolver exatamente as observações do teste, na ordem recebida.")
    return output


def _scenarios(rows, predictions, capacity):
    cases = {}
    scores = []
    for row, output in zip(rows, predictions, strict=True):
        day, product, cut = _key(row)
        scenario = cases.setdefault(day, {
            "schema_version": "1.0", "scenario_id": f"teste-{day}",
            "source": "synthetic", "business_date": day, "timezone": LOCAL_ZONE.key,
            "records": [],
        })
        counts = {key: int(row[field]) for key, field in COUNT_FIELDS.items()}
        prediction = output["sobra_prevista"]
        reference = output["sobra_historica_referencia"]
        if not all(type(value) in (int, float) and isfinite(value) and value >= 0 for value in (prediction, reference)):
            raise ValueError(f"Previsão inválida para {day}, {product}, {cut}h.")
        bounded = min(prediction, counts["stock_units"] + counts["planned_batch_units"])
        scenario["records"].append({
            "window": "before_last_batch" if cut == 15 else "before_close",
            "cutoff_at": _timestamp(day, cut),
            "product_id": product,
            "input": counts,
            "context": {"redistribution": (
                {"eligible_units": counts["stock_units"], "capacity_units": capacity,
                 "confirm_by_at": _timestamp(day, 17, 35)} if cut == 17 else None
            )},
            "forecast": {"status": "ok", "expected_surplus_units": bounded},
        })
        target = int(row["sobra_final"])
        scores.append((abs(prediction - target), abs(bounded - target), abs(reference - target), bounded != prediction))
    return assemble_scenarios(list(cases.values())), scores


def _trajectories(rows, hourly):
    expected = {_key(row): row for row in rows}
    hours_by_product = defaultdict(dict)
    for row in hourly:
        day, product, hour = row["data"], row["produto"], int(row["hora"])
        if (day, product, 15) in expected and 15 <= hour < CLOSING_HOUR:
            if hour in hours_by_product[day, product]:
                raise ValueError(f"Hora repetida em {day}, {product}, {hour}h.")
            hours_by_product[day, product][hour] = row
    demand = []
    observed = {}
    for day, product, cut in expected:
        if cut != 15:
            continue
        hours = hours_by_product[day, product]
        if set(hours) != set(range(15, CLOSING_HOUR)):
            raise ValueError(f"Trajetória de demanda incompleta em {day}, {product}.")
        planned = int(expected[day, product, 15]["producao_planejada_restante"])
        if any(int(row["produzido_hora"]) != (planned if hour == LAST_BATCH_HOUR else 0) for hour, row in hours.items()):
            raise ValueError(f"A produção por hora diverge do lote previsto em {day}, {product}.")
        demand.append({
            "scenario_id": f"teste-{day}",
            "product_id": product,
            "demand_15_to_16_units": int(hours[15]["demanda_hora"]),
            "demand_15_to_17_units": sum(int(hours[hour]["demanda_hora"]) for hour in (15, 16)),
            "demand_17_to_close_units": sum(int(hours[hour]["demanda_hora"]) for hour in range(17, CLOSING_HOUR)),
        })
        observed[f"teste-{day}", product] = (
            sum(int(row["vendas_hora"]) for row in hours.values()),
            int(hours[CLOSING_HOUR - 1]["estoque_fim_hora"]),
            sum(int(row["demanda_nao_atendida_hora"]) for row in hours.values()),
        )
    return demand, observed


def _aggregate(comparisons):
    totals = {
        name: {field: sum(row["metrics"][name][field] for row in comparisons) for field in SCORE_FIELDS}
        for name in ALTERNATIVES
    }
    baseline = totals["baseline"]
    for name in ("adjusted", "redistributed"):
        row = totals[name]
        row["avoided_units"] = baseline["discarded_units"] - row["discarded_units"]
        row["avoided_percent"] = (
            round(100 * row["avoided_units"] / baseline["discarded_units"], 1) if baseline["discarded_units"] else None
        )
        row["additional_unmet_demand_units"] = row["unmet_demand_units"] - baseline["unmet_demand_units"]
    return totals


def export_run(model_dir, destination, capacity):
    rows = _csv(model_dir / "modelo" / "teste.csv")
    partition = json.loads((model_dir / "modelo" / "particoes.json").read_text(encoding="utf-8"))["teste"]
    dates = sorted({row["data"] for row in rows})
    keys = {_key(row) for row in rows}
    expected = {(day, product, cut) for day in dates for product in PRODUCTS for cut in (15, 17)}
    if (
        not dates or len(rows) != partition["registros"] or len(dates) != partition["dias"]
        or dates[0] != partition["inicio"] or dates[-1] != partition["fim"]
        or len(keys) != len(rows) or keys != expected
    ):
        raise ValueError("O arquivo de teste não corresponde à partição temporal registrada.")

    predictions = infer(model_dir, rows)
    scenarios, scores = _scenarios(rows, predictions, capacity)
    demand, observed = _trajectories(rows, _csv(model_dir / "data" / "base_horaria.csv"))
    with TemporaryDirectory() as temp:
        demand_path = Path(temp) / "demanda.json"
        _write(demand_path, demand)
        comparisons = compare_scenarios(scenarios, demand_path)

    for row in comparisons:
        baseline = row["metrics"]["baseline"]
        key = (row["scenario_id"], row["product_id"])
        if (baseline["sold_units"], baseline["discarded_units"], baseline["unmet_demand_units"]) != observed[key]:
            raise ValueError(f"A operação habitual simulada diverge do registro horário em {key}.")

    summary = {
        "source": "synthetic",
        "forecast_origin": "model",
        "agent_version": AGENT_VERSION,
        "model": json.loads((model_dir / "modelo" / "modelo_info.json").read_text(encoding="utf-8"))["modelo_escolhido"],
        "test_period": partition,
        "product_days": len(comparisons),
        "last_batch_hour": LAST_BATCH_HOUR,
        "closing_hour": CLOSING_HOUR,
        "pickup_capacity_units_per_product": capacity,
        "pickup_confirmation_deadline": "17:35",
        "metrics_scope": "Da decisão das 15h ao fechamento.",
        "mae_historical_units": round(mean(score[2] for score in scores), 4),
        "mae_model_raw_units": round(mean(score[0] for score in scores), 4),
        "mae_bounded_units": round(mean(score[1] for score in scores), 4),
        "clipped_forecasts": sum(score[3] for score in scores),
        "totals": _aggregate(comparisons),
        "by_product": {
            product: _aggregate([row for row in comparisons if row["product_id"] == product]) for product in PRODUCTS
        },
    }
    destination.mkdir(parents=True, exist_ok=True)
    for name, data in (("cenarios.json", scenarios), ("demanda.json", demand), ("resumo.json", summary)):
        _write(destination / name, data)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=Path(__file__).resolve().with_name("gerados"), type=Path)
    parser.add_argument("--pickup-capacity", default=18, type=int, help="Capacidade simulada por produto e dia.")
    args = parser.parse_args()
    if args.pickup_capacity < 0:
        parser.error("A capacidade de retirada precisa ser não negativa.")
    try:
        summary = export_run(MODEL_DIR, args.output, args.pickup_capacity)
    except subprocess.CalledProcessError as error:
        parser.error(error.stderr.strip() or str(error))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"{summary['test_period']['registros']} previsões e {summary['product_days']} comparações exportadas para {args.output}.")


if __name__ == "__main__":
    main()
