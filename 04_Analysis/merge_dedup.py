"""Merge WoSCC + PubMed, output PRISMA counts."""
import os, re, csv, json
from datetime import date

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, '02_RawData')
OUT = os.path.join(BASE, '03_Deduplication')
os.makedirs(OUT, exist_ok=True)

def norm_title(t):
    """Normalize: strip non-alnum, lowercase, first 60 chars."""
    return re.sub(r'[^a-z0-9]', '', (t or '').lower())[:60]

# ---- Parse WoSCC ----
with open(os.path.join(DATA, 'savedrecs_229.txt'), 'r', encoding='utf-8') as f:
    content = f.read().replace('﻿','')
wos_records = [r for r in content.split('\n\n') if 'PT ' in r[:5]]

wos_articles = []
for raw in wos_records:
    lines = raw.strip().split('\n')
    art = {'TI': '', 'PY': '', 'DI': '', 'SO': '', 'DT': ''}
    cur = None
    for line in lines:
        code = line[:2].strip()
        if code == 'TI': art['TI'] = line[3:]; cur = 'TI'
        elif code == 'SO': art['SO'] = line[3:]; cur = 'SO'
        elif code == 'PY': art['PY'] = line[3:]; cur = None
        elif code == 'DI': art['DI'] = line[3:]; cur = None
        elif code == 'DT': art['DT'] = line[3:]; cur = None
        elif line[:2] == '  ' and cur == 'TI': art['TI'] += ' ' + line[3:]
        elif line[:2] == '  ' and cur == 'SO': art['SO'] += ' ' + line[3:]
    art['doi_norm'] = art['DI'].lower().strip()
    art['title_norm'] = norm_title(art['TI'])
    art['is_retracted'] = 'Retracted' in art.get('DT', '')
    wos_articles.append(art)

print(f'WoSCC: {len(wos_articles)} ({sum(1 for a in wos_articles if a["is_retracted"])} retracted)')

# ---- Parse PubMed ----
pm_articles = []
with open(os.path.join(DATA, 'pubmed.csv'), 'r', encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        row['doi_norm'] = (row.get('doi', '') or '').lower().strip()
        row['title_norm'] = norm_title(row.get('title', ''))
        row['is_retracted'] = False
        pm_articles.append(row)
print(f'PubMed: {len(pm_articles)}')

# ---- Merge ----
# Build WoSCC lookup by DOI
wos_by_doi = {}
wos_by_title = {}
for a in wos_articles:
    if a['doi_norm']: wos_by_doi[a['doi_norm']] = a
    if a['title_norm']: wos_by_title[a['title_norm']] = a

both_count = 0
pubmed_only = []

for pm in pm_articles:
    matched = False
    # DOI match
    if pm['doi_norm'] and pm['doi_norm'] in wos_by_doi:
        matched = True
    # Title+Year match
    elif pm['title_norm'] and pm['title_norm'] in wos_by_title:
        wos_match = wos_by_title[pm['title_norm']]
        if wos_match['PY'] == pm['year']:
            matched = True
    if matched:
        both_count += 1
    else:
        pubmed_only.append(pm)

wos_only = len(wos_articles) - both_count
after_dedup = len(wos_articles) + len(pubmed_only)
wos_structural = sum(1 for a in wos_articles if not a['is_retracted'])

print(f'\nBoth (DOI/title+year match): {both_count}')
print(f'WoS-only: {wos_only}')
print(f'PubMed-only: {len(pubmed_only)}')
print(f'After dedup (union): {after_dedup}')
print(f'WoSCC structural N (retracted removed): {wos_structural}')

# ---- Export ----
# pubmed_only.csv for manual review
with open(os.path.join(OUT, 'pubmed_only.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['title','year','journal','doi','pmid'])
    w.writeheader()
    for pm in pubmed_only:
        w.writerow({'title': pm.get('title',''), 'year': pm.get('year',''),
                    'journal': pm.get('journal',''), 'doi': pm.get('doi',''),
                    'pmid': pm.get('pmid','')})

# prisma_counts.json
today = date.today().isoformat()
prisma = {
    'retrieval_dates': {
        'woscc': '2026-06-13',
        'pubmed': today,
        'openalex': 'not_included (检索语义不可比)'
    },
    'identification': {
        'woscc': 229,
        'pubmed': 209,
        'openalex': 0,
        'total': 438
    },
    'deduplication': {
        'both_matched': both_count,
        'wos_only': wos_only,
        'pubmed_only': len(pubmed_only),
        'after_dedup': after_dedup
    },
    'screening': {
        'retracted_removed': 2,
        'wos_structural_n': wos_structural
    }
}
with open(os.path.join(OUT, 'prisma_counts.json'), 'w', encoding='utf-8') as f:
    json.dump(prisma, f, ensure_ascii=False, indent=2)

print(f'\nSaved: {OUT}/pubmed_only.csv')
print(f'Saved: {OUT}/prisma_counts.json')
print('\n=== RETURN VALUES ===')
print(f'pubmed_n = 209')
print(f'third_n = 0 (OpenAlex dropped)')
print(f'both = {both_count}')
print(f'wos_only = {wos_only}')
print(f'pubmed_only = {len(pubmed_only)}')
print(f'after_dedup = {after_dedup}')
print(f'retracted = 2')
print(f'wos_structural_n = {wos_structural}')
