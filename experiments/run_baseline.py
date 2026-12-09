"""Run a baseline simulation and record the provider and client answers."""

import csv
import json
from pathlib import Path

from src.client import Client
from src.provider import ModelProvider
from src.router import Router


def run_baseline(output_path: Path, request_total: int = 75) -> int:
    provider = ModelProvider()
    client = Client(Router(provider))
    modified_count = 0

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["request_id", "provider_answer", "client_answer", "modified"])

        for request_id in range(1, request_total + 1):
            expected = json.loads(provider.respond(request_id))
            received = client.request()
            modified = received != expected
            modified_count += int(modified)
            writer.writerow([
                request_id, expected["answer"], received["answer"], int(modified)
            ])

    return modified_count


if __name__ == "__main__":
    results_path = Path(__file__).resolve().parents[1] / "results" / "baseline.csv"
    total = 75
    modified = run_baseline(results_path, total)
    print(f"{modified} of {total} responses modified. Results written to {results_path}")
