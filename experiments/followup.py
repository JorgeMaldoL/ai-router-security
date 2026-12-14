"""Compare inspection schedules on pre-labelled response numbers, offline."""
import csv
import json
import random
from pathlib import Path
from statistics import mean

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from experiments.audit import valid
from src.provider import ModelProvider


METHODS = ('fixed', 'random', 'adaptive')
CASES = {'single': {51}, 'spaced': {51, 56, 61, 66, 71}, 'grouped': {51, 52, 53, 54, 55}}
SEEDS = range(1500, 3000)


def sample(length, budget, labels, seed, method):
    if method not in METHODS or not 0 < budget <= length or length % budget:
        raise ValueError('Use a listed method and a positive budget dividing the length')
    if method == 'fixed':
        step = length // budget
        return set(range(1 + seed % step, length + 1, step))

    plan = sorted(random.Random(seed).sample(range(1, length + 1), budget))
    checked = set()
    for position in plan:
        checked.add(position)
        # Only an observed mismatch changes the rest of the plan.
        if method == 'adaptive' and position in labels:
            remaining = budget - len(checked)
            checked.update(range(position + 1, position + 1 + remaining))
            break
    return checked


def compare(length, budget, case, seeds):
    labels = CASES[case]
    seeds = list(seeds)
    for method in METHODS:
        delays = []
        found = 0
        for seed in seeds:
            checked = sample(length, budget, labels, seed, method)
            if len(checked) != budget or min(checked) < 1 or max(checked) > length:
                raise ValueError('Invalid inspection plan')
            hits = checked & labels
            found += len(hits)
            if hits:
                delays.append(min(hits) - min(labels))
        yield dict(length=length, budget=budget, case=case, method=method,
                   sessions=len(seeds), sessions_found=len(delays),
                   changes=len(seeds) * len(labels), changes_found=found,
                   mean_delay=round(mean(delays), 2) if delays else None)


def formatting_control():
    provider = ModelProvider()
    key = Ed25519PrivateKey.generate()
    public = key.public_key()
    for i in range(1, 76):
        original = provider.respond(i).encode()
        signature = key.sign(original)
        compact = json.dumps(json.loads(original), separators=(',', ':')).encode()
        yield dict(request=i, same_fields=json.loads(original) == json.loads(compact),
                   original_valid=valid(public, signature, original),
                   compact_valid=valid(public, signature, compact))


if __name__ == '__main__':
    rows = []
    for n in (75, 150):
        for budget in (5, 15, 25):
            for case in CASES:
                rows.extend(compare(n, budget, case, SEEDS))
    folder = Path(__file__).resolve().parents[1] / 'results'
    folder.mkdir(exist_ok=True)
    for name, data in [('followup', rows), ('formatting', list(formatting_control()))]:
        with (folder / (name + '.csv')).open('w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(data[0]))
            writer.writeheader()
            writer.writerows(data)
        print(name, len(data), 'rows')
