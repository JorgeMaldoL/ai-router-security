"""Return a synthetic JSON response for each request."""

import json


class ModelProvider:
    def respond(self, request_id: int) -> str:
        return json.dumps({
            "request_id": request_id,
            "answer": f"Sample answer for request {request_id}",
        })
