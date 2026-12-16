# Logistic regression: does stage still predict single-dimension coverage
# after controlling for the number of classified keywords per paper?
# usage: python logit.py recs.json keyword_coding.xlsx
import json, sys
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.stats import chi2_contingency

recs = json.load(open(sys.argv[1]))
k = pd.read_excel(sys.argv[2], sheet_name='Keyword coding')
lab = {w: c for w, c in zip(k['Keyword'], k['Dimension']) if c in ('P', 'S', 'G')}

def stage(y):
    y = int(y)
    if y <= 2018:
        return 'S1_2015_2018'
    if y <= 2022:
        return 'S2_2019_2022'
    return 'S3_2023_2025'

rows = []
for r in recs:
    kws = [w for w in r['kw'] if w in lab]
    dims = set(lab[w] for w in kws)
    if len(dims) == 0:
        continue                      # papers with no classified keyword are left out
    rows.append({'stage': stage(r['PY']),
                 'n_kw': len(kws),     # number of classified keywords in the paper
                 'single': int(len(dims) == 1)})
df = pd.DataFrame(rows)
print('papers analysed:', len(df))
print(df.groupby('stage')['n_kw'].describe()[['count', 'mean', '50%']], '\n')

# cell counts and expected counts for the chi-square test
tab = pd.crosstab(df['stage'], df['single']).rename(columns={0: 'multi', 1: 'single'})
chi2, p, dof, exp = chi2_contingency(tab)
print('Observed counts:\n', tab)
print('Expected counts:\n', pd.DataFrame(exp, index=tab.index, columns=tab.columns).round(1))
print(f'chi2 = {chi2:.2f}, df = {dof}, p = {p:.4f}\n')

def report(model, title):
    ci = model.conf_int()
    out = pd.DataFrame({'OR': np.exp(model.params),
                        'CI_low': np.exp(ci[0]),
                        'CI_high': np.exp(ci[1]),
                        'p': model.pvalues}).round(3)
    print(title)
    print(out.drop(index='Intercept'))
    print(f'AIC = {model.aic:.1f}\n')

m1 = smf.logit('single ~ C(stage)', data=df).fit(disp=0)
report(m1, 'Model 1: stage only')
m2 = smf.logit('single ~ C(stage) + n_kw', data=df).fit(disp=0)
report(m2, 'Model 2: stage + number of classified keywords')
