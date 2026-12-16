# Count records about urban forests or trees (title, abstract, author keywords, Keywords Plus)
# usage: python count_uf.py savedrecs1-500.txt savedrecs501-879.txt
import re, sys, collections
def parse(paths):
    recs = []
    for p in paths:
        cur, tag = {}, None
        with open(p, encoding='utf-8-sig') as f:
            for line in f:
                line = line.rstrip('\n')
                if line.startswith('ER'):
                    recs.append(cur); cur, tag = {}, None; continue
                if line[:2].strip():
                    tag = line[:2]; cur[tag] = cur.get(tag, '') + (' ' if tag in cur else '') + line[3:]
                elif line.startswith('   ') and tag:
                    cur[tag] += ' ' + line.strip()
    return recs
recs = parse(sys.argv[1:])
STRICT = r'urban forest|urban forestry|urban tree|street tree|city tree|tree canopy|canopy cover|urban woodland|peri-urban forest|periurban forest'
BROAD = STRICT + r'|\btrees?\b|\bcanopy\b|woodland|(?<!random )\bforests?\b'
def hit(r, pat, fields):
    return bool(re.search(pat, ' '.join(r.get(f, '') for f in fields).lower()))
def stage(y):
    y = int(y); return '2015-2018' if y <= 2018 else ('2019-2022' if y <= 2022 else '2023-2025')
for name, pat in [('strict', STRICT), ('broad', BROAD)]:
    for fields, lab in [(('TI', 'DE', 'ID'), 'title+keywords'), (('TI', 'AB', 'DE', 'ID'), 'title+abstract+keywords')]:
        h = [r for r in recs if hit(r, pat, fields)]
        c = collections.Counter(stage(r['PY']) for r in h)
        print(f'{name:6s} {lab:24s} {len(h):4d} / {len(recs)} ({100*len(h)/len(recs):.1f}%)', dict(sorted(c.items())))
