"""OpenAlex v4: pairwise intersection S2&S3, then post-filter for acupuncture terms."""
import requests, time, csv, os, json, re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = 'https://api.openalex.org/works'

def search_ids(query, label):
    ids = set(); cursor = '*'; page = 0
    while cursor and page < 60:
        params = {'filter': f'title_and_abstract.search:{query},publication_year:2000-2026,language:en,type:article|review',
                  'per_page': 200, 'cursor': cursor, 'mailto': 'bibliometric@example.com'}
        try:
            r = requests.get(URL, params=params, timeout=30)
            if r.status_code != 200: break
            data = r.json()
            for w in data.get('results', []):
                if w.get('id'): ids.add(w['id'])
            cursor = data.get('meta', {}).get('next_cursor'); page += 1
            time.sleep(0.3)
        except: break
    return ids

q2 = 'brainstem OR trigeminal OR spinal cord OR reticular formation OR reticulospinal OR propriospinal OR corticospinal OR rubrospinal'
q3 = 'motor function OR motor recovery OR motor neuron OR locomotion OR forelimb OR EMG OR kinematics'
acup_re = re.compile(r'acupuncture|electroacupuncture|electro-acupuncture|moxibustion|acupoint', re.IGNORECASE)

print('S2: neuroanatomy...')
s2 = search_ids(q2, 'S2')
print(f'S2: {len(s2)}')

print('S3: motor...')
s3 = search_ids(q3, 'S3')
print(f'S3: {len(s3)}')

candidates = s2 & s3
print(f'S2&S3: {len(candidates)} works')

# Fetch details + filter for acupuncture terms
articles = []; no_doi = 0; no_acup = 0
cand_list = list(candidates)
for i in range(0, len(cand_list), 50):
    batch = cand_list[i:i+50]
    id_filter = '|'.join(batch)
    try:
        r = requests.get(URL, params={'filter': f'openalex_id:{id_filter}', 'per_page': 200,
            'mailto': 'bibliometric@example.com'}, timeout=30)
        if r.status_code == 200:
            for w in r.json().get('results', []):
                title = w.get('title', '') or ''
                # Post-filter: must contain acupuncture term in title
                if acup_re.search(title):
                    doi = (w.get('doi') or '').replace('https://doi.org/', '')
                    if not doi: no_doi += 1
                    articles.append({
                        'source': 'OpenAlex', 'oa_id': w.get('id', ''),
                        'doi': doi, 'title': title,
                        'year': w.get('publication_year', ''),
                        'journal': (w.get('primary_location') or {}).get('source', {}).get('display_name', '') if w.get('primary_location') else '',
                        'is_preprint': 1 if 'preprint' in ((w.get('primary_location') or {}).get('source', {}).get('display_name', '') or '').lower() else 0,
                        'cited_by': w.get('cited_by_count', 0)
                    })
                else:
                    no_acup += 1
        time.sleep(0.3)
    except Exception as e:
        print(f'  Fetch error at {i}: {e}')
    if (i+50) % 200 == 0: print(f'  Fetched {min(i+50, len(cand_list))}/{len(cand_list)} — acup:{len(articles)} no_acup:{no_acup}')

out = os.path.join(BASE, '02_RawData', 'openalex.csv')
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=articles[0].keys())
    w.writeheader(); w.writerows(articles)
print(f'\nS2&S3 total: {len(candidates)}')
print(f'After acup filter (title): {len(articles)} articles (no DOI: {no_doi}, excluded no_acup: {no_acup})')
print(f'Saved to {out}')
print(f'third_n = {len(articles)}')
