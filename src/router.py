"""Route synthetic responses and simulate a delayed integrity fault."""

import json

from .provider import ModelProvider


class Router:
    def __init__(self, provider: ModelProvider, simulate_fault: bool = True):
        self.provider = provider
        self.simulate_fault = simulate_fault
        self.request_count = 0

    def forward(self) -> str:
        self.request_count += 1
        response = self.provider.respond(self.request_count)

        # Forward the first 50 responses as-is. Starting at 51, change every fifth.
        requests_since_first_fault = self.request_count - 51
        if (
            self.simulate_fault
            and requests_since_first_fault >= 0
            and requests_since_first_fault % 5 == 0
        ):
            payload = json.loads(response)
            payload["answer"] = "Modified sample answer"
            return json.dumps(payload)

        return response
