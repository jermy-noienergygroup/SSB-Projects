"""Split data.json into lookup/0.json ... lookup/499.json for the NOI job form.
Each row is filed under every number in its street address (number % 500), so the form can check an
address by loading one small file. build_data.py runs this automatically."""
import json, os, re

SHARDS = 500

def numbers(address):
    """Every number the address could be known by; ranges like 283-299 are filled in."""
    # "12 Route 1 Unit 5" is only about 12; keep the rest only when there is nothing else
    trimmed = re.sub(r'(?i)\b(route|routes|rt|rte|highway|hwy|suite|ste|unit|apt|bldg|building|floor)\b\.?\s*#?\s*\d+', ' ', address)
    if re.search(r'\d', trimmed): address = trimmed
    out = {int(n) for n in re.findall(r'\d{1,6}', address)}
    for a, b in re.findall(r'(\d{1,6})\s*-\s*(\d{1,6})', address):
        if 0 < int(b) - int(a) <= 200: out.update(range(int(a), int(b) + 1))
    return out

def build(folder):
    with open(os.path.join(folder, 'data.json')) as f: d = json.load(f)
    as_of = max((r[9] for r in d['rows'] if r[9]), default='')
    shards = [[] for _ in range(SHARDS)]
    for src, tech, co, a1, a2, city, zip_, util, amt, date in d['rows']:
        row = [co, a1, a2, city, zip_, d['techs'][tech], amt, date]
        for s in {n % SHARDS for n in numbers(a1)}: shards[s].append(row)
    out = os.path.join(folder, 'lookup')
    os.makedirs(out, exist_ok=True)
    for i, rows in enumerate(shards):
        with open(os.path.join(out, f'{i}.json'), 'w') as f:
            json.dump({'asOf': as_of, 'rows': rows}, f, separators=(',', ':'))
    print(SHARDS, 'lookup files, list runs to', as_of)

if __name__ == '__main__':
    build(os.path.dirname(os.path.abspath(__file__)))
