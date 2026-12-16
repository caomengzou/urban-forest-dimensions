# (1) Where do method/technology keywords link to? (2) Make a coding file with these terms set to Physical
# usage: python tech_terms.py recs.json keyword_coding.xlsx keyword_coding_techP.xlsx
import json, sys, collections, itertools
import pandas as pd
TECH = ['models', 'gis', 'remote sensing', 'ndvi', 'simulation', 'spatial analysis', 'classification',
        'artificial intelligence', 'optimization', 'scenarios', 'machine learning', 'resolution', 'swmm']
recs = json.load(open(sys.argv[1]))
k = pd.read_excel(sys.argv[2], sheet_name='Keyword coding')
lab = {w: c for w, c in zip(k['Keyword'], k['Dimension']) if c in ('P', 'S', 'G')}
missing = [t for t in TECH if t not in set(k['Keyword'])]
print('terms not in coding table:', missing)
c = collections.Counter(); papers = 0
for r in recs:
    kws = set(r['kw'])
    tech = kws & set(TECH)
    if not tech:
        continue
    papers += 1
    for t in tech:
        for w in kws:
            if w in lab:
                c[lab[w]] += 1
tot = sum(c.values())
print('papers with a method/technology keyword:', papers)
print('links to classified keywords:', tot)
for d in 'PSG':
    print(d, c[d], f'{100 * c[d] / tot:.1f}%')
k2 = k.copy()
k2.loc[k2['Keyword'].isin(TECH), 'Dimension'] = 'P'
k2.to_excel(sys.argv[3], sheet_name='Keyword coding', index=False)
print('saved', sys.argv[3], dict(k2['Dimension'].value_counts()))
