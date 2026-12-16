# 用结果画三张图
import json
import sys
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
res = json.load(open(sys.argv[1]))['final']
outdir = sys.argv[2]
fams = set()
for f in font_manager.fontManager.ttflist:
    fams.add(f.name)
plt.rcParams['font.family'] = 'Arial' if 'Arial' in fams else 'Liberation Sans' if 'Liberation Sans' in fams else 'DejaVu Sans'
plt.rcParams['font.size'] = 9
INK, INK2, MUTED, GRID, AXIS = ('#0b0b0b', '#52514e', '#898781', '#e1e0d9', '#c3c2b7')
DIMC = {'P': '#2a78d6', 'S': '#eb6834', 'G': '#1baf7a'}
STAGES = ['2015–2018', '2019–2022', '2023–2025']

def save(fig, name):
    for ext in ('tif', 'png'):
        if ext == 'tif':
            kw = {'pil_kwargs': {'compression': 'tiff_lzw'}}
        else:
            kw = {}
        fig.savefig(os.path.join(outdir, f'{name}.{ext}'), dpi=300, bbox_inches='tight', facecolor='white', **kw)
    plt.close(fig)

def clean(ax):
    for s in ('top', 'right', 'left'):
        ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color(AXIS)
    ax.tick_params(colors=INK2, length=0)
seq = ['#86b6ef', '#2a78d6', '#104281']
txt = [INK, 'white', 'white']
fig, ax = plt.subplots(figsize=(6.3, 2.4))
for i, s in enumerate(STAGES):
    c = res['coverage'][s]
    m = sum(c[1:])
    left = 0
    for n in (1, 2, 3):
        w = c[n] / m
        ax.barh(i, w, left=left, height=0.62, color=seq[n - 1], edgecolor='white', linewidth=1.5)
        if w > 0.06:
            ax.text(left + w / 2, i, f'{w:.0%}', ha='center', va='center', color=txt[n - 1], fontsize=8.5)
        left += w
    ax.text(1.02, i, f'n = {m}', va='center', color=INK2, fontsize=8.5)
ax.set_yticks(range(3))
ax.set_yticklabels(STAGES, color=INK)
ax.invert_yaxis()
ax.set_xlim(0, 1)
ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
ax.set_xticklabels(['0%', '25%', '50%', '75%', '100%'])
clean(ax)
h = []
for c in seq:
    h.append(plt.Rectangle((0, 0), 1, 1, color=c))
ax.legend(h, ['One dimension', 'Two dimensions', 'All three dimensions'], ncol=3, frameon=False, loc='lower left', bbox_to_anchor=(0, 1.02), fontsize=8.5, handlelength=1, labelcolor=INK)
chi = res['chi_single_vs_multi']
ax.set_xlabel('Share of publications with at least one classified keyword', color=INK2, fontsize=8)
save(fig, 'Fig_A_dimension_coverage')
pairs = [('PS', 'Physical – Social'), ('GP', 'Physical – Governance'), ('GS', 'Social – Governance')]
rows = STAGES + ['All']
fig, axes = plt.subplots(1, 3, figsize=(6.6, 2.5), sharey=True)
pp = res['perm_p_lower']
for n, (ax, (k, lab)) in enumerate(zip(axes, pairs)):
    vals = []
    for r in rows:
        vals.append(res['net'][r][k][1])
    ax.axvline(1, color=AXIS, lw=1, zorder=0)
    for y, v in enumerate(vals):
        ax.plot([1, v], [y, y], color=GRID, lw=2, zorder=1)
        ax.scatter(v, y, s=42 if rows[y] == 'All' else 30, color=INK if rows[y] == 'All' else INK2, zorder=2, edgecolor='white', linewidth=1)
        ax.text(v + (0.04 if v >= 1 else -0.04), y, f'{v:.2f}', va='center', ha='left' if v >= 1 else 'right', fontsize=8, color=INK2)
    ax.set_xlim(0.45, 1.6)
    ax.set_title(f'({"abc"[n]}) {lab}\npermutation p = {pp[k]:.2f}', fontsize=9, color=INK, loc='left')
    clean(ax)
    ax.set_xticks([0.5, 1, 1.5])
axes[0].set_yticks(range(4))
axes[0].set_yticklabels(['2015–2018', '2019–2022', '2023–2025', 'All years'], color=INK)
axes[0].set_ylim(3.5, -0.5)
fig.supxlabel('Co-occurrence links between dimensions, observed / expected (1 = random mixing)', fontsize=8, color=INK2, y=-0.04)
save(fig, 'Fig_B_cross_dimension_links')
sel = ['carbon sequestration', 'land surface temperature', 'urban heat island', 'trees', 'low impact development', 'stormwater management', 'flood', 'urban forest', 'nature-based solutions', 'biodiversity', 'green infrastructure', 'management', 'governance', 'policy', 'health', 'ecosystem services', 'urban green space', 'equity', 'environmental justice']
B = {}
for b in res['bridges']:
    B[b[0]] = b
sel2 = sel
sel = []
for w in sel2:
    if w in B:
        sel.append(w)
sel.sort(key=lambda w: B[w][3])
fig, ax = plt.subplots(figsize=(6.3, 5.4))
for i, w in enumerate(sel):
    _, f, dim, pc, p, s, g, tot = B[w]
    left = 0
    for d, v in (('P', p), ('S', s), ('G', g)):
        ax.barh(i, v, left=left, height=0.66, color=DIMC[d], edgecolor='white', linewidth=1.5)
        if v > 0.09:
            ax.text(left + v / 2, i, f'{v:.0%}', ha='center', va='center', color='white', fontsize=7.5)
        left += v
    ax.text(1.02, i, f'{pc:.2f}', va='center', color=INK2, fontsize=8)
    tag = {'P': ' (P)', 'S': ' (S)', 'G': ' (G)'}.get(dim, '')
    sel[i] = w + tag
ax.set_yticks(range(len(sel)))
ax.set_yticklabels(sel, color=INK, fontsize=8.5)
ax.text(1.02, -1, 'PC', color=INK2, fontsize=8, fontweight='bold')
ax.set_xlim(0, 1)
ax.set_xticks([0, 0.5, 1])
ax.set_xticklabels(['0%', '50%', '100%'])
ax.set_ylim(len(sel) - 0.4, -1.6)
clean(ax)
h = []
for d in 'PSG':
    h.append(plt.Rectangle((0, 0), 1, 1, color=DIMC[d]))
ax.legend(h, ['Physical', 'Social', 'Governance'], ncol=3, frameon=False, loc='lower left', bbox_to_anchor=(0, 1.0), fontsize=8.5, handlelength=1, labelcolor=INK)
ax.set_xlabel('Share of co-occurrence links to classified keywords, by dimension   (PC = participation coefficient)', fontsize=8, color=INK2)
save(fig, 'Fig_C_keyword_bridging')
print('done')
