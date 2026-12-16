# Make a subset of recs.json: records about urban forests or trees
# (title, abstract, author keywords or Keywords Plus mention trees, forests, canopy or woodland)
# usage: python make_tree_subset.py savedrecs1-500.txt savedrecs501-879.txt recs.json recs_tree.json
import re, sys, json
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
PAT = (r'urban forest|urban forestry|urban tree|street tree|city tree|tree canopy|canopy cover|urban woodland|'
       r'\btrees?\b|\bcanopy\b|woodland|(?<!random )\bforests?\b')
raw = parse(sys.argv[1:3])
uts = {r['UT'] for r in raw if re.search(PAT, ' '.join(r.get(f, '') for f in ('TI', 'AB', 'DE', 'ID')).lower())}
recs = json.load(open(sys.argv[3]))
sub = [r for r in recs if r['UT'] in uts]
json.dump(sub, open(sys.argv[4], 'w'), ensure_ascii=False)
print(len(sub), 'tree-related records out of', len(recs))
