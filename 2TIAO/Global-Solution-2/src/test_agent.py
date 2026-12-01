import json
from copy import deepcopy
import unittest

from agent import decision_receipt, recommend
from scenarios import EXAMPLES, demo_scenarios


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.scenario, self.incomplete = demo_scenarios()
        self.first, self.closing, self.low, _, _, self.no_pickup = self.scenario["records"]

    def test_contract_examples(self):
        for filename in ("sobra-alta.json", "dados-incompletos.json"):
            original = json.loads((EXAMPLES / filename).read_text(encoding="utf-8"))
            for record in original["records"]:
                expected = record["recommendation"]
                actual = recommend(record)
                self.assertTrue(actual["reason"])
                self.assertEqual(
                    {key: value for key, value in actual.items() if key != "reason"},
                    {key: value for key, value in expected.items() if key != "reason"},
                )

    def test_low_surplus_and_missing_pickup(self):
        self.assertEqual(recommend(self.low)["reason_code"], "low_surplus")
        self.assertEqual(recommend(self.no_pickup)["reason_code"], "no_feasible_action")

    def test_capacity_and_eligibility_caps(self):
        record = deepcopy(self.closing)
        record["context"]["redistribution"]["eligible_units"] = 4
        self.assertEqual(recommend(record)["quantity_units"], 4)
        record["context"]["redistribution"]["capacity_units"] = 1
        self.assertEqual(recommend(record)["quantity_units"], 1)
        record["context"]["redistribution"]["capacity_units"] = 0
        self.assertEqual(recommend(record)["status"], "no_action")

    def test_deadlines_and_existing_batches(self):
        self.assertEqual(recommend(self.first, as_of="2026-11-07T15:30:00-03:00")["status"], "pending_approval")
        self.assertEqual(recommend(self.first, as_of="2026-11-07T16:00:00-03:00")["status"], "no_action")
        self.assertEqual(recommend(self.closing, as_of="2026-11-07T17:35:00-03:00")["status"], "no_action")
        record = deepcopy(self.first)
        record["input"].update(planned_batch_units=2, stock_units=50)
        self.assertEqual(recommend(record)["quantity_units"], 2)

    def test_missing_forecast_and_invalid_limit_remain_distinct(self):
        self.assertEqual(recommend(self.incomplete["records"][0])["action"], "review_data")
        record = deepcopy(self.closing)
        record["forecast"]["expected_surplus_units"] = 1000
        with self.assertRaises(ValueError):
            recommend(record)

    def test_decision_uses_current_recommendation_and_records_reason(self):
        request = {
            "product_id": self.closing["product_id"],
            "cutoff_at": self.closing["cutoff_at"],
            "decision": "approved",
            "expected": recommend(self.closing),
        }
        receipt = decision_receipt(self.scenario, request, as_of=self.closing["cutoff_at"])
        self.assertEqual(receipt["decision"], "approved")
        self.assertEqual(receipt["quantity_units"], 18)
        self.assertEqual(receipt["reason_code"], "high_surplus_with_pickup")
        self.assertTrue(receipt["reason"] and receipt["agent_version"] and receipt["schema_version"])
        request["expected"]["quantity_units"] = 20
        with self.assertRaises(ValueError):
            decision_receipt(self.scenario, request, as_of=self.closing["cutoff_at"])

if __name__ == "__main__":
    unittest.main()
