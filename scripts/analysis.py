# Read the parsed records and the keyword coding; main analysis first, then sensitivity analyses
import json
import sys
import collections
import itertools
import random
import pandas as pd
from scipy.stats import chi2_contingency
recs = json.load(open(sys.argv[1]))
k = pd.read_excel(sys.argv[2], sheet_name='Keyword coding')
k['final'] = k['Dimension'].str.upper().str.strip()
FINAL = dict(zip(k['Keyword'], k['final']))
NOTED = set(k.loc[k['Ambiguous'].fillna('').eq('Yes'), 'Keyword'])
FREQ = dict(zip(k['Keyword'], k['Frequency']))

def stage(y):
    y = int(y)
    if y <= 2018:
        return '2015–2018'
    if y <= 2022:
        return '2019–2022'
    return '2023–2025'
STAGES = ['2015–2018', '2019–2022', '2023–2025']

def run(lab):
    lab2 = lab
    lab = {}
    for w, c in lab2.items():
        if c in ('P', 'S', 'G'):
            lab[w] = c
    out = {}
    cov = {}
    for s in STAGES + ['All']:
        cov[s] = collections.Counter()
    combo = {}
    for s in STAGES + ['All']:
        combo[s] = collections.Counter()
    for r in recs:
        dims = ''.join(sorted(set((lab[w] for w in r['kw'] if w in lab))))
        for s in (stage(r['PY']), 'All'):
            cov[s][len(dims)] += 1
            combo[s][dims or '0'] += 1
    out['coverage'] = {s: [cov[s][n] for n in range(4)] for s in cov}
    out['combo'] = {s: dict(combo[s]) for s in combo}
    t1 = []
    for s in STAGES:
        t1.append([cov[s][1], cov[s][2] + cov[s][3]])
    t2 = []
    for s in STAGES:
        t2.append([cov[s][3], cov[s][1] + cov[s][2]])
    out['chi_single_vs_multi'] = list(map(float, chi2_contingency(t1)[:3]))
    out['chi_three_vs_not'] = list(map(float, chi2_contingency(t2)[:3]))

    def links(sub, labmap):
        M = collections.Counter()
        for r in sub:
            ws = sorted((w for w in r['kw'] if w in labmap))
            for a, b in itertools.combinations(ws, 2):
                M[tuple(sorted((labmap[a], labmap[b])))] += 1
        return M

    def oe(M):
        s = collections.Counter()
        for (i, j), w in M.items():
            s[i] += w
            s[j] += w
        S = sum(s.values())
        res = {}
        for i, j in itertools.combinations_with_replacement('GPS', 2):
            if i != j:
                exp = s[i] * s[j] / S
            else:
                exp = s[i] ** 2 / (2 * S)
            res[i + j] = [M[i, j], round(M[i, j] / exp, 3) if exp else None]
        within = sum((M[c, c] for c in 'GPS'))
        tot = sum(M.values())
        res['EI'] = round((tot - 2 * within) / tot, 3)
        return res
    out['net'] = {s: oe(links([r for r in recs if stage(r['PY']) == s], lab)) for s in STAGES}
    Mall = links(recs, lab)
    out['net']['All'] = oe(Mall)
    words = list(lab)
    codes = []
    for w in words:
        codes.append(lab[w])
    obs = {}
    for p in [('P', 'S'), ('G', 'P'), ('G', 'S')]:
        obs[p] = Mall[p]
    rng = random.Random(42)
    le = {}
    for p in obs:
        le[p] = 0
    N = 1000
    for _ in range(N):
        rng.shuffle(codes)
        Mp = links(recs, dict(zip(words, codes)))
        for p in obs:
            if Mp[p] <= obs[p]:
                le[p] += 1
    out['perm_p_lower'] = {''.join(p): (le[p] + 1) / (N + 1) for p in obs}
    nb = collections.defaultdict(collections.Counter)
    for r in recs:
        ws = []
        for w in r['kw']:
            if FREQ.get(w, 0) >= 5:
                ws.append(w)
        for a, b in itertools.permutations(ws, 2):
            if b in lab:
                nb[a][lab[b]] += 1
    br = []
    for w, c in nb.items():
        if FREQ.get(w, 0) < 10:
            continue
        tot = sum(c.values())
        if tot < 30:
            continue
        pc = 1 - sum(((c[d] / tot) ** 2 for d in 'PSG'))
        br.append([w, FREQ[w], FINAL.get(w, 'X'), round(pc, 3), round(c['P'] / tot, 3), round(c['S'] / tot, 3), round(c['G'] / tot, 3), tot])
    br.sort(key=lambda x: -x[3])
    out['bridges'] = br
    return out
res = {'final': run(FINAL)}
cons = {}
for w, c in FINAL.items():
    cons[w] = 'X' if w in NOTED else c
res['sensitivity_noted_as_X'] = run(cons)
res['n_labelled'] = collections.Counter((c for c in FINAL.values()))
json.dump(res, open(sys.argv[3], 'w'), ensure_ascii=False, indent=1)
f = res['final']
print('labels', res['n_labelled'])
for s in STAGES + ['All']:
    c = f['coverage'][s]
    n = sum(c)
    m = n - c[0]
    print(s, c, 'three/all %.1f%%' % (100 * c[3] / n), 'single/all %.1f%%' % (100 * c[1] / n), 'three/labelled %.1f%%' % (100 * c[3] / m), 'single/labelled %.1f%%' % (100 * c[1] / m))
print('chi single', f['chi_single_vs_multi'], 'chi three', f['chi_three_vs_not'])
for s, v in f['net'].items():
    print(s, v)
print('perm', f['perm_p_lower'])
print('combo All', f['combo']['All'])
for b in f['bridges'][:15]:
    print(b)
sv = res['sensitivity_noted_as_X']
print('--- sensitivity')
for s in STAGES + ['All']:
    c = sv['coverage'][s]
    n = sum(c)
    print(s, c, '%.1f%% %.1f%%' % (100 * c[3] / n, 100 * c[1] / n))
print(sv['net']['All'], sv['perm_p_lower'], sv['chi_single_vs_multi'])
