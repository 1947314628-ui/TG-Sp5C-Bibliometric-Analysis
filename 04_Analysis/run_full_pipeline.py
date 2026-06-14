"""
Full bibliometric analysis pipeline (Tier A+B) — pure Python.
Replaces bibliometrix R package + supplementary Python analysis.
Input: ../02_RawData/savedrecs_229.txt
Output: ../07_Figures/, ../08_Tables/
"""
import os, re, csv, json
from collections import Counter, defaultdict
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt; import matplotlib.patches as mpatches
import numpy as np; import networkx as nx

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, '02_RawData', 'savedrecs_229.txt')
FIG = os.path.join(BASE, '07_Figures')
TBL = os.path.join(BASE, '08_Tables')
os.makedirs(FIG, exist_ok=True); os.makedirs(TBL, exist_ok=True)

# ========== PARSE ==========
with open(DATA, 'r', encoding='utf-8-sig') as f:
    content = f.read()
records_raw = [r for r in re.split(r'\n(?=PT )', content) if r.strip().startswith('PT ')]

articles = []
for raw in records_raw:
    lines = raw.strip().split('\n')
    art = {'AU':[], 'TI':'', 'SO':'', 'PY':'', 'AB':'', 'C1':[], 'DE':[], 'ID':[],
           'CR':[], 'DI':'', 'TC':0, 'NR':0, 'DT':''}
    cur = None
    for line in lines:
        code = line[:2].strip()
        if code == 'PT': art['PT'] = line[3:]
        elif code == 'AU': art['AU'].append(line[3:].strip())
        elif code == 'TI':
            if cur == 'TI': art['TI'] += ' ' + line[3:].strip()
            else: art['TI'] = line[3:].strip(); cur = 'TI'
        elif code == 'SO':
            if cur == 'SO': art['SO'] += ' ' + line[3:].strip()
            else: art['SO'] = line[3:].strip(); cur = 'SO'
        elif code == 'PY': art['PY'] = line[3:].strip(); cur = None
        elif code == 'AB':
            if cur == 'AB': art['AB'] += ' ' + line[3:].strip()
            else: art['AB'] = line[3:].strip(); cur = 'AB'
        elif code == 'C1': art['C1'].append(line[3:].strip()); cur = 'C1'
        elif code == 'DE': art['DE'].extend([x.strip() for x in line[3:].split(';') if x.strip()])
        elif code == 'ID': art['ID'].extend([x.strip() for x in line[3:].split(';') if x.strip()])
        elif code == 'DI': art['DI'] = line[3:].strip()
        elif code == 'DT': art['DT'] = line[3:].strip()
        elif code == 'Z9':
            try: art['TC'] = int(line[3:])
            except: pass
        elif code == 'NR':
            try: art['NR'] = int(line[3:])
            except: pass
        elif line[:2] == '  ' and cur == 'AU': art['AU'].append(line[3:].strip())
        elif line[:2] == '  ' and cur == 'C1': art['C1'].append(line[3:].strip())
        elif line[:2] == '  ' and cur == 'TI': art['TI'] += ' ' + line[3:].strip()
        elif line[:2] == '  ' and cur == 'AB': art['AB'] += ' ' + line[3:].strip()
    if art['TI']: articles.append(art)

# Remove retracted
articles = [a for a in articles if 'Retracted' not in a.get('DT','')]
n = len(articles)
print(f"Parsed {n} articles (retracted removed)")

# ========== TIER A: DESCRIPTIVE STATS ==========

# A1: Annual trend
years = Counter()
for a in articles:
    y = a['PY']
    if y.isdigit(): years[int(y)] += 1
yr_sorted = sorted(years.items())

fig, (ax1, ax2) = plt.subplots(1,2,figsize=(16,6))
yrs, cnts = zip(*yr_sorted)
ax1.bar(yrs, cnts, color='#2C3E50', alpha=0.85, edgecolor='white', linewidth=0.3)
ax1.set_xlabel('Year'); ax1.set_ylabel('Publications')
ax1.set_title(f'Annual Production (N={n})', fontweight='bold')
ax1.grid(axis='y', alpha=0.3)
cum = np.cumsum(cnts)
ax2.fill_between(yrs, cum, alpha=0.3, color='#2C3E50')
ax2.plot(yrs, cum, 'o-', color='#2C3E50', linewidth=2, markersize=3)
ax2.set_xlabel('Year'); ax2.set_ylabel('Cumulative')
ax2.set_title('Cumulative Growth', fontweight='bold'); ax2.grid(alpha=0.3)
fig.suptitle('Figure 2. Publication Output (WoSCC)', fontsize=14, fontweight='bold')
plt.tight_layout(); plt.savefig(os.path.join(FIG,'Fig2_Publication_Trend.png'),dpi=300,bbox_inches='tight',facecolor='white'); plt.close()

with open(os.path.join(TBL,'A1_Annual_Trend.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(['Year','Publications','Cumulative'])
    for i,(yr,c) in enumerate(yr_sorted): w.writerow([yr,c,cum[i]])

# A2: Country collaboration
country_map = {'peoples r china':'China','south korea':'South Korea','usa':'USA',
    'united states':'USA','england':'UK','japan':'Japan','taiwan':'Taiwan',
    'india':'India','brazil':'Brazil','iran':'Iran','turkey':'Turkey',
    'canada':'Canada','australia':'Australia','germany':'Germany',
    'france':'France','italy':'Italy','spain':'Spain','sweden':'Sweden','mexico':'Mexico'}

country_pub = Counter(); collab_pairs = Counter()
for a in articles:
    c_set = set()
    for c1 in a.get('C1',[]):
        t = c1.lower()
        for k,v in country_map.items():
            if k in t: c_set.add(v); break
    for c in c_set: country_pub[c] += 1
    c_list = list(c_set)
    for i in range(len(c_list)):
        for j in range(i+1,len(c_list)):
            collab_pairs[tuple(sorted([c_list[i],c_list[j]]))] += 1

top_ct = country_pub.most_common(12)
fig,ax=plt.subplots(figsize=(12,8))
names=[c for c,_ in reversed(top_ct)]; vals=[v for _,v in reversed(top_ct)]
colors=plt.cm.Reds(np.linspace(0.3,0.9,len(top_ct)))
bars=ax.barh(names,vals,color=colors,edgecolor='white',linewidth=0.5)
ax.set_xlabel('Publications'); ax.set_title(f'Figure 3. Country Distribution (N={n})',fontweight='bold')
for b,v in zip(bars,vals): ax.text(b.get_width()+1,b.get_y()+b.get_height()/2,str(v),va='center',fontweight='bold')
ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
plt.tight_layout(); plt.savefig(os.path.join(FIG,'Fig3_Country_Network.png'),dpi=300,bbox_inches='tight',facecolor='white'); plt.close()

with open(os.path.join(TBL,'A2_Country_Production.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(['Country','Publications','Percentage'])
    for c,v in top_ct: w.writerow([c,v,f'{v/n*100:.1f}%'])
with open(os.path.join(TBL,'A2_Collaboration_Pairs.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(['Country_A','Country_B','CoAuthorships'])
    for (a,b),v in collab_pairs.most_common(20): w.writerow([a,b,v])

# A3: Keyword co-occurrence network
all_kw = Counter()
for a in articles:
    for kw in a.get('DE',[]):
        kw = kw.strip().lower()
        if 3 < len(kw) < 50: all_kw[kw] += 1

top_kw = dict(all_kw.most_common(30))
fig,ax=plt.subplots(figsize=(10,8))
names=[k for k in reversed(list(top_kw.keys()))]; vals=[top_kw[k] for k in names]
colors=plt.cm.Blues(np.linspace(0.3,0.9,len(names)))
bars=ax.barh(names,vals,color=colors,edgecolor='white',linewidth=0.5)
ax.set_xlabel('Frequency'); ax.set_title(f'Figure 6 (inset). Top 30 Author Keywords (N={n})',fontweight='bold')
for b,v in zip(bars,vals): ax.text(b.get_width()+0.3,b.get_y()+b.get_height()/2,str(v),va='center',fontsize=8)
ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
plt.tight_layout(); plt.savefig(os.path.join(FIG,'A3_Keyword_Barchart.png'),dpi=300,bbox_inches='tight',facecolor='white'); plt.close()

with open(os.path.join(TBL,'A3_Author_Keywords.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(['Keyword','Frequency'])
    for k,v in all_kw.most_common(100): w.writerow([k,v])

# A4: Journal distribution
journals_all = Counter()
for a in articles:
    j = a.get('SO','').strip()
    if j and len(j)>3: journals_all[j] += 1

top_j = journals_all.most_common(15)
fig,ax=plt.subplots(figsize=(12,8))
names=[j[:50] for j,_ in reversed(top_j)]; vals=[v for _,v in reversed(top_j)]
colors=plt.cm.Blues(np.linspace(0.3,0.9,len(top_j)))
bars=ax.barh(names,vals,color=colors,edgecolor='white',linewidth=0.5)
ax.set_xlabel('Publications'); ax.set_title(f'Figure 4. Top 15 Journals (N={n})',fontweight='bold')
for b,v in zip(bars,vals): ax.text(b.get_width()+0.2,b.get_y()+b.get_height()/2,str(v),va='center',fontweight='bold')
ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
ax.text(0.98,0.02,f'{len(journals_all)} unique journals',transform=ax.transAxes,ha='right',fontsize=9,color='grey')
plt.tight_layout(); plt.savefig(os.path.join(FIG,'Fig4_Journal_Distribution.png'),dpi=300,bbox_inches='tight',facecolor='white'); plt.close()

with open(os.path.join(TBL,'A4_Journal_Distribution.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(['Journal','Publications']); [w.writerow([j,v]) for j,v in journals_all.most_common()]

# A5: Citation metrics
tcs = sorted([a.get('TC',0) or 0 for a in articles], reverse=True)
h = next((i for i,c in enumerate(tcs) if c < i+1), len(tcs))
with open(os.path.join(TBL,'A5_Citation_Metrics.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(['Metric','Value'])
    w.writerow(['Total_Citations',sum(tcs)])
    w.writerow(['Mean_Citations',f'{sum(tcs)/n:.1f}'])
    w.writerow(['Median_Citations',tcs[len(tcs)//2]])
    w.writerow(['H_index',h]); w.writerow(['Max_Citations',max(tcs)])

# ========== TIER B: GAP & REFLEXIVE ==========

# B1: Structural vs functional term frequency
struct_terms = ['reticulospinal','propriospinal','anterior horn','ventral horn',
    'motor neuron','corticospinal','rubrospinal','intraspinal','trigeminothalamic',
    'locomotor','sensorimotor','reticular formation','cervical','motoneuron']
func_terms = ['motor recovery','motor function','gait','forelimb','locomotion',
    'spasticity','rehabilitation','EMG','kinematics','walking','reaching','grasping',
    'functional recovery','motor dysfunction']

st_count = {}; ft_count = {}
for term in struct_terms + func_terms:
    cnt = sum(1 for a in articles if re.search(re.escape(term), a.get('TI','')+' '+a.get('AB','')+' '+' '.join(a.get('DE',[]))+' '+' '.join(a.get('ID',[])), re.IGNORECASE))
    if term in struct_terms: st_count[term] = cnt
    else: ft_count[term] = cnt

with open(os.path.join(TBL,'B1_Structural_Functional_Terms.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(['Term','Type','Articles','Percentage'])
    for t,c in sorted(st_count.items(),key=lambda x:-x[1]): w.writerow([t,'Structural',c,f'{c/n*100:.1f}%'])
    for t,c in sorted(ft_count.items(),key=lambda x:-x[1]): w.writerow([t,'Functional',c,f'{c/n*100:.1f}%'])

st_tot = sum(st_count.values()); ft_tot = sum(ft_count.values())

fig,ax=plt.subplots(figsize=(14,8))
all_terms = [(t,c,'structural') for t,c in st_count.items()] + [(t,c,'functional') for t,c in ft_count.items()]
all_terms.sort(key=lambda x:-x[1]); top_all = all_terms[:25]
names=[t for t,c,_ in reversed(top_all)]; vals=[c for _,c,_ in reversed(top_all)]
colors=['#E74C3C' if tp=='structural' else '#3498DB' for _,_,tp in reversed(top_all)]
bars=ax.barh(names,vals,color=colors,edgecolor='white',linewidth=0.5)
ax.set_xlabel('Articles'); ax.set_title(f'Figure 7 (supp). Structural vs Functional Terms (N={n})',fontweight='bold')
legend_elements = [mpatches.Patch(facecolor='#E74C3C',label=f'Structural ({st_tot})'),
                   mpatches.Patch(facecolor='#3498DB',label=f'Functional ({ft_tot})')]
ax.legend(handles=legend_elements, loc='lower right')
for b,v in zip(bars,vals):
    ax.text(b.get_width()+0.3,b.get_y()+b.get_height()/2,str(v),va='center',fontsize=8)
ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
plt.tight_layout(); plt.savefig(os.path.join(FIG,'B1_Term_Frequency_Comparison.png'),dpi=300,bbox_inches='tight',facecolor='white'); plt.close()

# B2: Motor vs Pain gap
motor_kw = ['motor','locomotion','movement','gait','spinal cord injury','stroke','rehabilitation',
    'recovery','spasticity','anterior horn','ventral horn','reticulospinal','propriospinal',
    'motor neuron','forelimb','EMG','kinematic','locomotor','sensorimotor','corticospinal']
pain_kw = ['pain','analgesia','antinociception','nociceptive','headache','migraine','neuralgia',
    'hyperalgesia','allodynia']
mo=0; po=0; bo=0; ne=0
for a in articles:
    t=(a.get('TI','')+' '+a.get('AB','')+' '+' '.join(a.get('DE',[]))+' '+' '.join(a.get('ID',[]))).lower()
    hm=any(k in t for k in motor_kw); hp=any(k in t for k in pain_kw)
    if hm and hp: bo+=1
    elif hm: mo+=1
    elif hp: po+=1
    else: ne+=1

fig,ax=plt.subplots(figsize=(8,8))
labels=[f'Motor Only\n({mo},{mo/n*100:.0f}%)',f'Pain Only\n({po},{po/n*100:.0f}%)',
        f'Both\n({bo},{bo/n*100:.0f}%)',f'Neither\n({ne},{ne/n*100:.0f}%)']
sizes=[mo,po,bo,ne]; colors_p=['#2ECC71','#E74C3C','#3498DB','#95A5A6']
wedges,texts,autotexts=ax.pie(sizes,explode=(0.05,0,0,0),labels=labels,colors=colors_p,
    autopct='%1.1f%%',startangle=90,textprops={'fontsize':11})
for at in autotexts: at.set_fontweight('bold')
ax.set_title(f'Figure 8. Motor vs Pain Classification (WoSCC, N={n})',fontsize=14,fontweight='bold')
plt.tight_layout(); plt.savefig(os.path.join(FIG,'Fig8_Gap_Cartography.png'),dpi=300,bbox_inches='tight',facecolor='white'); plt.close()

with open(os.path.join(TBL,'B2_Motor_Pain_Classification.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(['Category','Count','Percentage'])
    w.writerow(['Motor Only',mo,f'{mo/n*100:.1f}%'])
    w.writerow(['Pain Only',po,f'{po/n*100:.1f}%'])
    w.writerow(['Both',bo,f'{bo/n*100:.1f}%'])
    w.writerow(['Neither',ne,f'{ne/n*100:.1f}%'])

# ========== SUMMARY ==========
print(f"\n{'='*60}")
print(f"PIPELINE COMPLETE — {n} articles analyzed")
print(f"{'='*60}")
print(f"Tier A: annual trend, country collaboration, keywords, journals, citations")
print(f"Tier B: structural/functional terms, motor/pain gap")
print(f"Figures: {len(os.listdir(FIG))} saved to {FIG}")
print(f"Tables:  {len(os.listdir(TBL))} saved to {TBL}")
print(f"\nDual-map overlay: retained as CiteSpace-only (Fig4 = journal distribution)")
print(f"Next: VOSviewer for Fig3 network + Fig6 density with 229 data")
