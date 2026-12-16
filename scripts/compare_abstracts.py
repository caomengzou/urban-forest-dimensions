# Step 1: agreement between the two coders      python compare_abstracts.py coders Abstract_coding_Coder1.xlsx Abstract_coding_Coder2.xlsx
# Step 2: agreed abstract coding vs keywords    python compare_abstracts.py keywords Abstract_coding_Final.xlsx recs.json keyword_coding.xlsx
import sys, json
import pandas as pd
DIMS = ['Physical', 'Social', 'Governance']

def read(path):
    d = pd.read_excel(path, sheet_name='Coding')
    for c in DIMS:
        d[c] = d[c].astype(str).str.strip().str.capitalize()
        bad = d.loc[~d[c].isin(['Yes', 'No']), 'No.'].tolist()
        if bad:
            sys.exit(f'{path}: column {c} is empty or not Yes/No in rows {bad}')
        d[c] = d[c].eq('Yes').astype(int)
    return d.set_index('UT')

def kappa(a, b):
    a, b = pd.Series(a).reset_index(drop=True), pd.Series(b).reset_index(drop=True)
    po = (a == b).mean()
    pe = sum((a == v).mean() * (b == v).mean() for v in (0, 1))
    return (po - pe) / (1 - pe) if pe < 1 else float('nan'), po

mode = sys.argv[1]
if mode == 'coders':
    c1, c2 = read(sys.argv[2]), read(sys.argv[3])
    c2 = c2.loc[c1.index]
    print(f'{len(c1)} abstracts')
    for d in DIMS:
        k, po = kappa(c1[d], c2[d])
        print(f'{d:11s} agreement {100 * po:5.1f}%   kappa {k:.2f}')
    dis = c1.index[(c1[DIMS] != c2[DIMS]).any(axis=1)]
    out = c1.loc[dis, ['No.', 'Title'] + DIMS].join(c2.loc[dis, DIMS], rsuffix=' (coder 2)')
    out.to_excel('Abstract_disagreements.xlsx')
    print(len(dis), 'abstracts with at least one disagreement -> Abstract_disagreements.xlsx')
elif mode == 'keywords':
    fin = read(sys.argv[2])
    recs = {r['UT']: r for r in json.load(open(sys.argv[3]))}
    k = pd.read_excel(sys.argv[4], sheet_name='Keyword coding')
    lab = {w: c for w, c in zip(k['Keyword'], k['Dimension']) if c in ('P', 'S', 'G')}
    kw = pd.DataFrame({d: [int(any(lab.get(w) == d[0] for w in recs[ut]['kw'])) for ut in fin.index] for d in DIMS}, index=fin.index)
    has = kw.sum(axis=1) > 0
    print(f'{len(fin)} abstracts; {has.sum()} with at least one classified keyword, {(~has).sum()} without')
    print('\nPublications with classified keywords: abstract coding vs keyword coding')
    for d in DIMS:
        k_, po = kappa(fin.loc[has, d], kw.loc[has, d])
        miss = ((fin.loc[has, d] == 1) & (kw.loc[has, d] == 0)).sum()
        extra = ((fin.loc[has, d] == 0) & (kw.loc[has, d] == 1)).sum()
        print(f'{d:11s} agreement {100 * po:5.1f}%  kappa {k_:.2f}  in abstract but not in keywords: {miss}  in keywords but not in abstract: {extra}')
    n1a = (fin.loc[has, DIMS].sum(axis=1) == 1).sum(); n1k = (kw.loc[has, DIMS].sum(axis=1) == 1).sum()
    print(f'single-dimension publications: {n1a} by abstract, {n1k} by keywords (of {has.sum()})')
    if (~has).sum():
        sub = fin.loc[~has, DIMS]
        print('\nPublications without a classified keyword: dimensions found in the abstract')
        print({d: int(sub[d].sum()) for d in DIMS}, '| none:', int((sub.sum(axis=1) == 0).sum()))
