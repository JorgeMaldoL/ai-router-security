import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from experiments.run_baseline import run_baseline
from src.client import Client
from src.provider import ModelProvider
from src.router import Router


class SimulationTests(unittest.TestCase):
    def setUp(self):
        self.provider = ModelProvider()

    def test_first_fifty_responses_are_forwarded_verbatim(self):
        router = Router(self.provider)
        for request_id in range(1, 51):
            with self.subTest(request_id=request_id):
                self.assertEqual(router.forward(), self.provider.respond(request_id))

    def test_fault_changes_only_the_answer_on_selected_requests(self):
        client = Client(Router(self.provider))
        selected_requests = {51, 56, 61, 66, 71}
        for request_id in range(1, 76):
            with self.subTest(request_id=request_id):
                expected_answer = f"Sample answer for request {request_id}"
                if request_id in selected_requests:
                    expected_answer = "Modified sample answer"
                self.assertEqual(client.request(), {
                    "request_id": request_id,
                    "answer": expected_answer,
                })

    def test_control_router_forwards_all_responses_verbatim(self):
        router = Router(self.provider, simulate_fault=False)
        for request_id in range(1, 76):
            with self.subTest(request_id=request_id):
                self.assertEqual(router.forward(), self.provider.respond(request_id))

    def test_baseline_csv_records_ground_truth(self):
        with TemporaryDirectory() as directory:
            output_path = Path(directory) / "baseline.csv"
            self.assertEqual(run_baseline(output_path), 5)
            with output_path.open(encoding="utf-8", newline="") as output:
                rows = list(csv.DictReader(output))

        self.assertEqual(len(rows), 75)
        self.assertEqual(
            [int(row["request_id"]) for row in rows if row["modified"] == "1"],
            [51, 56, 61, 66, 71],
        )
        for row in rows:
            self.assertEqual(
                row["modified"] == "1", row["provider_answer"] != row["client_answer"]
            )
