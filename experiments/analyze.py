"""Read both rounds and check the counts used in the paper."""
import csv
from math import sqrt
from pathlib import Path
from statistics import mean, median


RESULTS = Path(__file__).resolve().parents[1] / 'results'


def interval(hits, n):
    # 95% Wilson interval, in percent, for independent randomized sessions.
    z = 1.96
    p = hits / n
    center = p + z*z / (2*n)
    width = z * sqrt(p*(1-p)/n + z*z/(4*n*n))
    scale = 100 / (1 + z*z/n)
    return round((center-width)*scale, 2), round((center+width)*scale, 2)


def analyze():
    data = {}
    for name in ('trials', 'summary', 'followup', 'formatting'):
        with (RESULTS / (name + '.csv')).open(encoding='utf-8', newline='') as f:
            data[name] = list(csv.DictReader(f))
    lines = []
    paired = {}
    for result in data['summary']:
        method = result['method']
        rows = [r for r in data['trials'] if r['method'] == method]
        cases = [r for r in rows if r['fault'] == '1']
        assert len(rows) == 1000 and len(cases) == 500
        assert all(int(r['fp']) == 0 for r in rows)
        assert all(int(r['hits']) + int(r['accepted']) == 5*int(r['fault']) for r in rows)
        delays = [int(r['delay']) for r in cases if r['delay'] != '']
        hits = sum(int(r['hits']) for r in cases)
        assert int(result['sessions']) == len(delays) and int(result['hits']) == hits
        assert float(result['mean_delay']) == round(mean(delays), 2)
        assert float(result['median_us']) == round(median(float(r['us']) for r in cases), 3)
        lines.append(f'{method}: {len(delays)}/500 sessions, {hits}/2500 responses')
        if method in ('random', 'adaptive'):
            paired[method] = {r['seed']: r for r in cases}
        if method == 'random':
            lines.append(f'95% Wilson interval for random session rate (%): {interval(len(delays), 500)}')
    differences = []
    for seed, first in paired['random'].items():
        second = paired['adaptive'][seed]
        assert first['delay'] == second['delay']
        differences.append(int(first['hits']) - int(second['hits']))
    wins = sum(n > 0 for n in differences)
    losses = sum(n < 0 for n in differences)
    lines.append(f'Random ahead: {wins}; tied: {differences.count(0)}; adaptive ahead: {losses}')
    total = sum(int(r['sessions']) for r in data['followup'])
    lines.append(f'Follow-up: {total} schedule evaluations')
    for r in data['followup']:
        if r['budget'] == '15':
            lines.append('{length} {case} {method}: {sessions_found}/{sessions} sessions, '
                         '{changes_found}/{changes} responses'.format(**r))
    records = data['formatting']
    assert len(records) == 75
    assert all(r['same_fields'] == r['original_valid'] == 'True' and
               r['compact_valid'] == 'False' for r in records)
    lines.append('Formatting: 75 identical field pairs; 75 original and 0 compact copies verified.')
    return '\n'.join(lines)


if __name__ == '__main__':
    report = analyze()
    (RESULTS / 'analysis.txt').write_text(report + '\n', encoding='utf-8')
    print(report)
