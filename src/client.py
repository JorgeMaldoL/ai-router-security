"""Read and decode the JSON received from the simulated router."""

import json

from .router import Router


class Client:
    def __init__(self, router: Router):
        self.router = router

    def request(self) -> dict:
        return json.loads(self.router.forward())
