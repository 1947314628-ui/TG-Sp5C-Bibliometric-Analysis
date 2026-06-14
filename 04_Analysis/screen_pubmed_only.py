"""Screen 54 PubMed-only articles: classify + fuzzy WoS check."""
import os, re, csv, json
from difflib import SequenceMatcher

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, '03_Deduplication')

# Load PubMed-only list
pm_only = []
with open(os.path.join(OUT, 'pubmed_only.csv'), 'r', encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        pm_only.append(row)

# Load full PubMed data (has abstracts)
pm_full = {}
with open(os.path.join(BASE, '02_RawData', 'pubmed.csv'), 'r', encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        pm_full[row['pmid']] = row

# Load WoSCC titles for fuzzy matching
wos_titles = []
with open(os.path.join(BASE, '02_RawData', 'savedrecs_229.txt'), 'r', encoding='utf-8') as f:
    content = f.read().replace('﻿','')
for raw in content.split('\n\n'):
    if 'PT ' not in raw[:5]: continue
    lines = raw.strip().split('\n')
    ti = ''
    for line in lines:
        if line.startswith('TI '): ti = line[3:]; cur = 'TI'
        elif line[:2] == '  ' and cur == 'TI': ti += ' ' + line[3:]
        else: cur = None
    if ti: wos_titles.append(ti.strip())

def norm(t):
    return re.sub(r'[^a-z0-9]', '', (t or '').lower())

# Keyword lists
acup_kw = re.compile(r'acupuncture|electroacupuncture|electro-acupuncture|moxibustion|acupoint|acupressure', re.IGNORECASE)
neuro_kw = re.compile(r'brainstem|brain.stem|trigeminal|spinal.cord|reticular.formation|reticulospinal|propriospinal|corticospinal|rubrospinal|intraspinal|trigeminothalamic|medulla|pons|cervical.spine|motor.neuron|motoneuron|anterior.horn|ventral.horn|locomotor|locomotion', re.IGNORECASE)
motor_kw = re.compile(r'motor.function|motor.recovery|motor.control|motor.improvement|locomotion|locomotor|gait|forelimb|EMG|electromyogr|kinematic|spasticity|grasping|reaching|movement|rehabilitation|walking|ambulation', re.IGNORECASE)

results = []
counts = {'relevant':0, 'partial':0, 'off_topic':0, 'need_fulltext':0, 'false_miss':0}

for pm in pm_only:
    pid = pm['pmid']
    full = pm_full.get(pid, {})
    title = full.get('title', '') or pm.get('title', '')
    abstract = full.get('abstract', '') or ''
    text = f'{title} {abstract}'

    # Check segments
    has_acup = bool(acup_kw.search(text))
    has_neuro = bool(neuro_kw.search(text))
    has_motor = bool(motor_kw.search(text))

    score = sum([has_acup, has_neuro, has_motor])

    # Fuzzy WoS check
    false_miss = False
    title_norm = norm(title)
    for wt in wos_titles:
        wt_norm = norm(wt)
        if SequenceMatcher(None, title_norm, wt_norm).ratio() > 0.85:
            false_miss = True
            break

    # Classify
    if score == 3:
        verdict = 'relevant'
    elif score == 2:
        verdict = 'partial'
    elif not has_acup:
        verdict = 'off_topic'
    elif not abstract:
        verdict = 'need_fulltext'
    else:
        verdict = 'off_topic'

    if false_miss: verdict = 'false_miss'

    counts[verdict] = counts.get(verdict, 0) + 1
    results.append({
        'pmid': pid, 'title': title[:120], 'year': full.get('year','') or pm.get('year',''),
        'journal': (full.get('journal','') or pm.get('journal',''))[:60],
        'doi': pm.get('doi',''),
        'has_acup': has_acup, 'has_neuro': has_neuro, 'has_motor': has_motor,
        'verdict': verdict
    })

# Export
with open(os.path.join(OUT, 'pubmed_only_screened.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=results[0].keys())
    w.writeheader(); w.writerows(results)

print(f'Total screened: {len(results)}')
for v in ['relevant','partial','off_topic','false_miss','need_fulltext']:
    print(f'  {v}: {counts.get(v,0)}')
print(f'\nSaved: {OUT}/pubmed_only_screened.csv')
