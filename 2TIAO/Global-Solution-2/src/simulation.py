"""Compara três alternativas sob a mesma demanda sintética."""

import argparse
import json
from pathlib import Path

from scenarios import load_scenarios


DEMO_DEMAND = Path(__file__).resolve().with_name("demanda-demonstracao.json")
FIELDS = {"scenario_id", "product_id", "demand_15_to_17_units", "demand_17_to_close_units"}
BEFORE_BATCH = "demand_15_to_16_units"


def simulate_day(stock, batch, early_demand, late_demand, *, before_batch=0, reduce=0, offer=0):
    quantities = (stock, batch, early_demand, late_demand, before_batch, reduce, offer)
    if any(type(value) is not int or value < 0 for value in quantities) or reduce > batch or before_batch > early_demand:
        raise ValueError("Quantidades inválidas ou ajuste maior que o lote planejado.")

    def outcomes(reduction, offered):
        supply = stock + batch - reduction
        sales_before_batch = min(stock, before_batch)
        supply_at_batch = supply - sales_before_batch
        sales_at_batch = min(supply_at_batch, early_demand - before_batch)
        early_sales = sales_before_batch + sales_at_batch
        at_17 = supply - early_sales
        redistributed = min(at_17, offered)
        late_sales = min(at_17 - redistributed, late_demand)
        return {
            "supply_units": supply,
            "stock_at_17_units": at_17,
            "sold_units": early_sales + late_sales,
            "discarded_units": at_17 - redistributed - late_sales,
            "redistributed_units": redistributed,
            "unmet_demand_units": early_demand + late_demand - early_sales - late_sales,
        }

    baseline = outcomes(0, 0)
    adjusted = outcomes(reduce, 0)
    redistributed = outcomes(0, offer)
    for alternative in (adjusted, redistributed):
        reference = baseline["discarded_units"]
        avoided = reference - alternative["discarded_units"]
        alternative["avoided_units"] = avoided
        alternative["avoided_percent"] = round(100 * avoided / reference, 1) if reference else None
    return {"source": "synthetic_demand", "baseline": baseline, "adjusted": adjusted, "redistributed": redistributed}


def compare_scenarios(scenarios, demand_path):
    if demand_path is None:
        return []
    demand = json.loads(Path(demand_path).read_text(encoding="utf-8"))
    if not isinstance(demand, list):
        raise ValueError("Informe uma lista de trajetórias de demanda.")
    observations = {
        (scenario["scenario_id"], record["product_id"], record["window"]): record
        for scenario in scenarios
        for record in scenario["records"]
    }
    comparisons = []
    keys = set()
    for row in demand:
        if not isinstance(row, dict) or not FIELDS <= row.keys() <= FIELDS | {BEFORE_BATCH}:
            raise ValueError("Trajetória de demanda incompatível com o formato esperado.")
        key = (row["scenario_id"], row["product_id"])
        if any(not isinstance(value, str) for value in key) or key in keys:
            raise ValueError("Cada trajetória precisa identificar um cenário e produto únicos.")
        keys.add(key)
        early = observations.get((*key, "before_last_batch"))
        late = observations.get((*key, "before_close"))
        if not early or not late or any(record["forecast"]["status"] != "ok" for record in (early, late)):
            raise ValueError(f"{key}: são necessárias observações completas nos dois horários.")
        stock = early["input"]["stock_units"]
        batch = early["input"]["planned_batch_units"]
        early_demand = row["demand_15_to_17_units"]
        late_demand = row["demand_17_to_close_units"]
        reduce = early["recommendation"]["quantity_units"]
        offer = late["recommendation"]["quantity_units"]
        before_batch = row.get(BEFORE_BATCH, 0)
        metrics = simulate_day(stock, batch, early_demand, late_demand, before_batch=before_batch, reduce=reduce, offer=offer)
        if metrics["baseline"]["stock_at_17_units"] != late["input"]["stock_units"]:
            raise ValueError(f"{key}: a trajetória não reproduz o estoque habitual no segundo corte.")
        comparisons.append({**row, "metrics": metrics})
    return comparisons


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario-file", type=Path)
    parser.add_argument("--demand-file", type=Path)
    args = parser.parse_args()
    if args.scenario_file and not args.demand_file:
        parser.error("Informe --demand-file ao usar previsões de um arquivo.")
    try:
        scenarios, origin = load_scenarios(args.scenario_file)
        comparisons = compare_scenarios(scenarios, args.demand_file or DEMO_DEMAND)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(json.dumps({"forecast_origin": origin, "comparisons": comparisons}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
