"""Offline defensive comparison on the unchanged milestone 1 simulation."""
import csv
import random
from pathlib import Path
from statistics import mean, median
from time import perf_counter_ns
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from src.provider import ModelProvider
from src.router import Router


def valid(public, signature, data):
    try:
        public.verify(signature, data)
        return True
    except InvalidSignature:
        return False


METHODS = ('fixed', 'random', 'adaptive', 'full', 'combined')


def trial(seed, fault):
    provider = ModelProvider()
    router = Router(provider, simulate_fault=fault)
    key = Ed25519PrivateKey.generate()
    public = key.public_key()
    plan = set(random.Random(seed).sample(range(1, 76), 15))
    trace = []
    for i in range(1, 76):
        original = provider.respond(i).encode()
        signature = key.sign(original)
        trace.append((i, original, router.forward().encode(), signature))
    changed = {i for i, source, seen, _ in trace if source != seen}
    results = []
    for method in METHODS:
        checks = 0
        escalate = False
        alerts = set()
        start = perf_counter_ns()
        for i, source, seen, signature in trace:
            inspect = i in plan
            if method == 'fixed':
                inspect = (i - 1) % 5 == seed % 5
            elif method in ('adaptive', 'combined'):
                inspect = checks < 15 and (inspect or escalate)
            elif method == 'full':
                inspect = False
            if inspect:
                checks += 1
                if seen != source:
                    escalate = True
                    alerts.add(i)
            if method in ('full', 'combined') and not valid(public, signature, seen):
                alerts.add(i)
        elapsed = perf_counter_ns() - start
        hits = alerts & changed
        results.append(dict(seed=seed, fault=int(fault), method=method, checks=checks,
            verifications=75 if method in ('full', 'combined') else 0,
            hits=len(hits), accepted=len(changed - alerts), fp=len(alerts - changed),
            delay=min(hits)-min(changed) if hits else None, us=elapsed/75000,
            alerts=' '.join(map(str, sorted(alerts)))))
    return results


def summary(rows):
    output = []
    for method in METHODS:
        group = [r for r in rows if r['method'] == method]
        cases = [r for r in group if r['fault']]
        delays = [r['delay'] for r in cases if r['delay'] is not None]
        total = lambda field: sum(r[field] for r in cases)
        output.append(dict(method=method, sessions=len(delays), hits=total('hits'),
            accepted=total('accepted'), fp_clean=sum(r['fp'] for r in group if not r['fault']),
            mean_delay=round(mean(delays), 2) if delays else None,
            median_us=round(median(r['us'] for r in cases), 3)))
    return output


if __name__ == '__main__':
    rows = [r for seed in range(500) for fault in (False, True) for r in trial(seed, fault)]
    totals = summary(rows)
    for name, data in [('trials', rows), ('summary', totals)]:
        path = Path(__file__).resolve().parents[1] / 'results' / (name + '.csv')
        path.parent.mkdir(exist_ok=True)
        with path.open('w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=list(data[0]))
            writer.writeheader()
            writer.writerows(data)
    for row in totals:
        print(row)
