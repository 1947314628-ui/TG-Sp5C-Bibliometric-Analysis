"""Step 2: OpenAlex API search"""
import requests, time, csv, os, json

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = 'https://api.openalex.org/works'

filter_str = (
    '(acupuncture OR electroacupuncture OR electro-acupuncture OR acupoint OR moxibustion)'
    ' AND (brainstem OR brain stem OR trigeminal OR reticular formation'
    ' OR reticulospinal OR propriospinal OR spinal cord OR corticospinal OR rubrospinal)'
    ' AND (motor function OR motor recovery OR motor neuron OR motoneuron'
    ' OR anterior horn OR ventral horn OR locomotion OR locomotor'
    ' OR forelimb OR sensorimotor OR EMG OR kinematics)'
)

params = {
    'search': filter_str,
    'filter': 'publication_year:2000-2026,language:en,type:article|review',
    'per_page': 200,
    'cursor': '*',
    'mailto': 'bibliometric_analysis@example.com'
}

all_works = []
cursor = '*'
page = 0
while cursor and page < 25:
    params['cursor'] = cursor
    r = requests.get(URL, params=params, timeout=30)
    if r.status_code != 200:
        print(f'Error {r.status_code}: {r.text[:200]}')
        break
    data = r.json()
    works = data.get('results', [])
    all_works.extend(works)
    meta = data.get('meta', {})
    total = meta.get('count', 0)
    cursor = meta.get('next_cursor')
    page += 1
    print(f'  Page {page}: {len(works)} works (total available: {total})')
    if not cursor: break
    time.sleep(0.3)

print(f'Total retrieved: {len(all_works)}')

# Parse to CSV
articles = []
for w in all_works:
    doi = (w.get('doi') or '').replace('https://doi.org/', '')
    title = w.get('title', '')
    year = w.get('publication_year', '')
    journal = ''
    if w.get('primary_location') and w['primary_location'].get('source'):
        journal = w['primary_location']['source'].get('display_name', '')
    # Check if preprint
    is_preprint = 0
    if w.get('type') == 'preprint': is_preprint = 1
    if w.get('primary_location') and w['primary_location'].get('source'):
        if 'preprint' in (w['primary_location']['source'].get('display_name','') or '').lower():
            is_preprint = 1

    articles.append({
        'source': 'OpenAlex', 'doi': doi, 'title': title, 'year': year,
        'journal': journal, 'oa_id': w.get('id',''), 'is_preprint': is_preprint,
        'cited_by': w.get('cited_by_count', 0)
    })

out = os.path.join(BASE, '02_RawData', 'openalex.csv')
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=articles[0].keys())
    w.writeheader(); w.writerows(articles)
print(f'Saved {len(articles)} articles to {out}')
print(f'third_n = {len(articles)}')
