# AI Router Security

CSCI 412 milestone 1 simulates a Python client, an API router, and a model
provider. The provider produces predictable JSON containing a request ID and a
synthetic answer. The router forwards the first 50 responses byte for byte.
Starting at request 51, it replaces the answer on every fifth request
(51, 56, 61, and so on). A new router starts its count at zero. Set
`simulate_fault=False` when constructing a router to run a clean control.

## Run the baseline

From the project directory, run these commands with Python 3.9 or later.
The simulation runs in memory and uses the Python standard library.

```sh
python3 -m experiments.run_baseline
python3 -m unittest discover -s tests -v
```

The baseline writes 75 rows to `results/baseline.csv`, replacing the previous
baseline on each run. Each row records the request ID, provider answer, client
answer, and a `modified` flag (1 for a changed response, 0 otherwise).
The experiment gets this ground truth by comparing the client response with
the deterministic provider response. The client itself only decodes the
router's JSON. The expected run has five modified responses.

## Files

| File | Purpose |
| --- | --- |
| `src/__init__.py` | Marks the simulation modules as a Python package. |
| `src/provider.py` | Generates the original synthetic JSON. |
| `src/router.py` | Tracks requests and applies the scheduled answer change. |
| `src/client.py` | Requests a response and decodes its JSON. |
| `experiments/run_baseline.py` | Runs the simulation and writes the CSV. |
| `results/baseline.csv` | Stores one baseline observation per request. |
| `tests/test_simulation.py` | Checks the cutoff, change schedule, clean control, and CSV. |
| `requirements.txt` | Records the dependency status for this milestone. |

Later milestones will add fixed, randomized, and adaptive monitoring,
Ed25519 verification, and a combined defense. Those experiments will compare
detection rate, modified-response acceptance, detection delay, and overhead.
