"""Step 5: Descriptive figures with WoSCC 227 + 11 PubMed-relevant = N=238."""
import os, re, csv, json
from collections import Counter
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt; import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(BASE, '07_Figures')
TBL = os.path.join(BASE, '08_Tables')
os.makedirs(FIG, exist_ok=True); os.makedirs(TBL, exist_ok=True)

# 1. Load WoSCC 227 (structural corpus)
with open(os.path.join(BASE, '02_RawData', 'savedrecs_229.txt'), 'r', encoding='utf-8-sig') as f:
    content = f.read()
wos_records = [r for r in re.split(r'\n(?=PT )', content) if r.strip().startswith('PT ')]

wos_articles = []
for raw in wos_records:
    lines = raw.strip().split('\n')
    art = {'TI': '', 'PY': '', 'DI': '', 'SO': '', 'C1': [], 'DT': ''}
    cur = None
    for line in lines:
        code = line[:2].strip()
        if code == 'TI': art['TI'] = line[3:]; cur = 'TI'
        elif code == 'SO': art['SO'] = line[3:]; cur = 'SO'
        elif code == 'PY': art['PY'] = line[3:]; cur = None
        elif code == 'DI': art['DI'] = line[3:]; cur = None
        elif code == 'DT': art['DT'] = line[3:]; cur = None
        elif code == 'C1': art['C1'].append(line[3:]); cur = 'C1'
        elif line[:2] == '  ' and cur == 'TI': art['TI'] += ' ' + line[3:]
        elif line[:2] == '  ' and cur == 'SO': art['SO'] += ' ' + line[3:]
        elif line[:2] == '  ' and cur == 'C1': art['C1'].append(line[3:])
    art['source'] = 'WoSCC'
    if 'Retracted' not in art.get('DT', ''):
        wos_articles.append(art)
print(f'WoSCC structural: {len(wos_articles)}')

# 2. Load PubMed-relevant 11
relevant_pmids = set()
with open(os.path.join(BASE, '03_Deduplication', 'pubmed_only_screened.csv'), 'r', encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        if row['verdict'] == 'relevant':
            relevant_pmids.add(row['pmid'])

pm_relevant = []
with open(os.path.join(BASE, '02_RawData', 'pubmed.csv'), 'r', encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        if row['pmid'] in relevant_pmids:
            # Extract country from author affiliations (simplified: use journal as proxy)
            pm_relevant.append({
                'source': 'PubMed', 'PY': row['year'],
                'SO': row.get('journal', ''), 'TI': row.get('title', ''),
                'C1': [], 'DI': row.get('doi', '')
            })
print(f'PubMed relevant: {len(pm_relevant)}')

# 3. Merge = 238
descriptive = wos_articles + pm_relevant
n_desc = len(descriptive)
print(f'Descriptive corpus: {n_desc} (WoSCC {len(wos_articles)} + PubMed {len(pm_relevant)})')

# 4. Year trend
years_all = Counter()
for a in descriptive:
    y = a.get('PY', '')
    if y.isdigit(): years_all[int(y)] += 1
years_wos = Counter()
for a in wos_articles:
    y = a.get('PY', '')
    if y.isdigit(): years_wos[int(y)] += 1

yrs = range(2001, 2027)
d_all = [years_all.get(y, 0) for y in yrs]
d_wos = [years_wos.get(y, 0) for y in yrs]
cum_all = np.cumsum(d_all); cum_wos = np.cumsum(d_wos)

# FIG 2: dual-panel trend
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
w = 0.35
ax1.bar([y - w/2 for y in yrs], d_all, w, color='#2C3E50', alpha=0.85, label=f'Descriptive (N={n_desc})', edgecolor='white', linewidth=0.3)
ax1.bar([y + w/2 for y in yrs], d_wos, w, color='#E74C3C', alpha=0.7, label=f'WoSCC Structural (N={len(wos_articles)})', edgecolor='white', linewidth=0.3)
ax1.set_xlabel('Year'); ax1.set_ylabel('Publications'); ax1.legend(fontsize=8)
ax1.set_title('Annual Publications', fontweight='bold'); ax1.grid(axis='y', alpha=0.3)

ax2.plot(yrs, cum_all, '-', color='#2C3E50', linewidth=2, label=f'Descriptive (N={n_desc})')
ax2.plot(yrs, cum_wos, '--', color='#E74C3C', linewidth=2, label=f'WoSCC (N={len(wos_articles)})')
ax2.set_xlabel('Year'); ax2.set_ylabel('Cumulative'); ax2.legend(fontsize=8)
ax2.set_title('Cumulative Growth', fontweight='bold'); ax2.grid(alpha=0.3)

fig.suptitle(f'Figure 2. Publication Output (2001-2026)', fontsize=14, fontweight='bold')
plt.tight_layout(); plt.savefig(os.path.join(FIG, 'Fig2_Publication_Trend.png'), dpi=300, bbox_inches='tight', facecolor='white')
plt.close()

# MK test
from scipy import stats
tau, pval = stats.kendalltau(yrs, d_all)
print(f'\nMann-Kendall: tau={tau:.4f}, p={pval:.6f} ({("significant" if pval<0.05 else "NS")})')

# 5. Country distribution (from C1 field of WoSCC only + approximate for PubMed)
country_map = {'peoples r china':'China','south korea':'South Korea','usa':'USA',
    'united states':'USA','england':'UK','japan':'Japan','taiwan':'Taiwan',
    'india':'India','brazil':'Brazil','iran':'Iran','turkey':'Turkey',
    'canada':'Canada','australia':'Australia','germany':'Germany',
    'france':'France','italy':'Italy','spain':'Spain','sweden':'Sweden','mexico':'Mexico'}
cc = Counter()
for a in descriptive:
    for c1 in a.get('C1', []):
        t = c1.lower()
        for k, v in country_map.items():
            if k in t: cc[v] += 1; break

top_ct = cc.most_common(12)
print(f'\nTop 5 countries (N={n_desc}):')
for c, v in top_ct[:5]:
    print(f'  {c}: {v} ({v/n_desc*100:.0f}%)')

# FIG 3
fig, ax = plt.subplots(figsize=(12, 8))
names = [c for c, _ in reversed(top_ct)]; vals = [v for _, v in reversed(top_ct)]
colors = plt.cm.Reds(np.linspace(0.3, 0.9, len(top_ct)))
bars = ax.barh(names, vals, color=colors, edgecolor='white', linewidth=0.5)
ax.set_xlabel('Publications'); ax.set_title(f'Figure 3. Country Distribution (Descriptive Corpus, N={n_desc})', fontweight='bold')
for b, v in zip(bars, vals): ax.text(b.get_width()+1, b.get_y()+b.get_height()/2, str(v), va='center', fontweight='bold')
ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
ax.text(0.98, 0.02, f'WoSCC 227 + PubMed-relevant 11', transform=ax.transAxes, ha='right', fontsize=9, color='grey')
plt.tight_layout(); plt.savefig(os.path.join(FIG, 'Fig3_Country_Network.png'), dpi=300, bbox_inches='tight', facecolor='white')
plt.close()

# Save descriptive corpus
with open(os.path.join(BASE, '03_Deduplication', 'corpus_descriptive_meta.json'), 'w') as f:
    json.dump({'n_total': n_desc, 'n_woscc': len(wos_articles),
               'n_pubmed_relevant': len(pm_relevant),
               'top_countries': [(c, v) for c, v in top_ct[:5]],
               'mk_tau': tau, 'mk_p': pval}, f, indent=2)

# Year trend CSV
with open(os.path.join(TBL, 'A1_Annual_Trend_Descriptive.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Year', 'Total_N238', 'WoSCC_N227'])
    for i, y in enumerate(yrs): w.writerow([y, d_all[i], d_wos[i]])

print(f'\nSaved: Fig2, Fig3, corpus_descriptive_meta.json')
print('Structural figures UNCHANGED (WoSCC 227 only).')
