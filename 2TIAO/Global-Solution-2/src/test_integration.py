from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scenarios import EXAMPLES, assemble_scenarios, demo_scenarios, load_scenarios
from simulation import DEMO_DEMAND, compare_scenarios, simulate_day


class ScenarioIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.sample = json.loads((EXAMPLES / "sobra-alta.json").read_text(encoding="utf-8"))

    def test_external_prediction_is_used_and_prefilled_action_is_recalculated(self):
        self.sample["scenario_id"] = "teste-arquivo"
        first = self.sample["records"][0]
        first["forecast"]["expected_surplus_units"] = 7
        with TemporaryDirectory() as folder:
            path = Path(folder) / "cenarios.json"
            path.write_text(json.dumps([self.sample]), encoding="utf-8")
            scenarios, origin = load_scenarios(path)
        self.assertEqual(origin, "file")
        self.assertEqual(scenarios[0]["scenario_id"], "teste-arquivo")
        self.assertEqual(scenarios[0]["records"][0]["recommendation"]["reason_code"], "low_surplus")
        self.assertEqual(first["recommendation"]["action"], "reduce_next_batch")

    def test_invalid_product_day_hour_and_duplicate_are_rejected(self):
        for field, value in (
            ("product_id", "bolo"),
            ("cutoff_at", "2026-11-08T15:00:00-03:00"),
            ("cutoff_at", "2026-11-07T16:00:00-03:00"),
            ("cutoff_at", "2026-11-07T15:00:00-02:00"),
            ("cutoff_at", "2026-11-07 15:00:00-03:00"),
        ):
            with self.subTest(field=field, value=value):
                invalid = deepcopy(self.sample)
                invalid["records"][0][field] = value
                with self.assertRaises(ValueError):
                    assemble_scenarios([invalid])
        self.sample["records"].append(self.sample["records"][0])
        with self.assertRaisesRegex(ValueError, "observação repetida"):
            assemble_scenarios([self.sample])

    def test_incomplete_snapshot_cannot_carry_a_numeric_prediction(self):
        self.sample["records"][0]["input"]["stock_units"] = None
        with self.assertRaisesRegex(ValueError, "previsão indisponível"):
            assemble_scenarios([self.sample])
        self.sample["records"][0]["forecast"] = {"status": "insufficient_data", "expected_surplus_units": None}
        record = assemble_scenarios([self.sample])[0]["records"][0]
        self.assertEqual(record["recommendation"]["action"], "review_data")


class SimulationTests(unittest.TestCase):
    def test_same_demand_and_mass_balance_across_all_alternatives(self):
        result = simulate_day(25, 40, 30, 12, reduce=22, offer=18)
        for key in ("baseline", "adjusted", "redistributed"):
            row = result[key]
            self.assertEqual(row["supply_units"], row["sold_units"] + row["discarded_units"] + row["redistributed_units"])
            self.assertEqual(42, row["sold_units"] + row["unmet_demand_units"])
        self.assertEqual(result["baseline"]["discarded_units"], 23)
        self.assertEqual(result["adjusted"]["discarded_units"], 1)
        self.assertEqual(result["adjusted"]["avoided_percent"], 95.7)
        self.assertEqual(result["redistributed"]["discarded_units"], 5)
        self.assertEqual(result["redistributed"]["redistributed_units"], 18)

    def test_supply_shortage_offer_cap_and_zero_baseline(self):
        result = simulate_day(12, 12, 17, 9, reduce=4, offer=40)
        self.assertEqual(result["baseline"]["discarded_units"], 0)
        self.assertEqual(result["baseline"]["unmet_demand_units"], 2)
        self.assertEqual(result["adjusted"]["unmet_demand_units"], 6)
        self.assertIsNone(result["adjusted"]["avoided_percent"])
        self.assertEqual(result["redistributed"]["redistributed_units"], 7)
        self.assertEqual(result["redistributed"]["unmet_demand_units"], 9)

    def test_demo_has_zero_baseline_and_no_pickup_case(self):
        result = {row["product_id"]: row["metrics"] for row in compare_scenarios(demo_scenarios(), DEMO_DEMAND)}
        self.assertIsNone(result["pao_doce"]["adjusted"]["avoided_percent"])
        self.assertEqual(result["croissant"]["redistributed"]["redistributed_units"], 0)

    def test_demand_before_batch_cannot_use_stock_from_the_batch(self):
        result = simulate_day(3, 10, 10, 2, before_batch=6, reduce=2, offer=2)
        self.assertEqual(result["baseline"]["unmet_demand_units"], 3)
        self.assertEqual(result["baseline"]["stock_at_17_units"], 6)
        self.assertEqual(result["baseline"]["discarded_units"], 4)
        self.assertEqual(result["adjusted"]["discarded_units"], 2)
        self.assertEqual(result["redistributed"]["redistributed_units"], 2)

    def test_mismatched_demand_is_rejected(self):
        demand = json.loads(DEMO_DEMAND.read_text(encoding="utf-8"))
        demand[0]["demand_15_to_17_units"] += 1
        with TemporaryDirectory() as folder:
            path = Path(folder) / "demanda.json"
            path.write_text(json.dumps(demand), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "estoque habitual"):
                compare_scenarios(demo_scenarios(), path)


if __name__ == "__main__":
    unittest.main()
