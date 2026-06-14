"""OpenAlex search v2 — use title_and_abstract.search with simpler queries,
then post-filter for precision. Three separate queries for the 3 concept groups,
then intersect by DOI."""
import requests, time, csv, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = 'https://api.openalex.org/works'

def search_oa(concept_query):
    """Search OpenAlex for one concept group. Returns set of DOIs (lowercase)."""
    dois = set()
    cursor = '*'
    page = 0
    params = {
        'filter': f'title_and_abstract.search:{concept_query},'
                  'publication_year:2000-2026,language:en,type:article|review',
        'per_page': 200, 'cursor': cursor,
        'mailto': 'bibliometric@example.com'
    }
    while cursor and page < 50:
        params['cursor'] = cursor
        try:
            r = requests.get(URL, params=params, timeout=30)
            if r.status_code != 200: break
            data = r.json()
            for w in data.get('results', []):
                doi = (w.get('doi') or '').replace('https://doi.org/', '').lower()
                if doi: dois.add(doi)
            cursor = data.get('meta', {}).get('next_cursor')
            page += 1
            if page % 10 == 0: print(f'  {page} pages, {len(dois)} DOIs')
            time.sleep(0.3)
        except Exception as e:
            print(f'Error: {e}'); break
    return dois

# Three concept queries (simpler, single-concept each)
q_acup = 'acupuncture OR electroacupuncture OR moxibustion OR acupoint'
q_neuro = 'brainstem OR trigeminal OR spinal cord OR reticular formation OR reticulospinal OR propriospinal OR corticospinal OR rubrospinal'
q_motor = 'motor function OR motor recovery OR motor neuron OR locomotion OR forelimb OR EMG OR kinematics'

print('Searching acupuncture terms...')
doi_acup = search_oa(q_acup)
print(f'  Acupuncture: {len(doi_acup)} DOIs')

print('Searching neuroanatomy terms...')
doi_neuro = search_oa(q_neuro)
print(f'  Neuroanatomy: {len(doi_neuro)} DOIs')

print('Searching motor terms...')
doi_motor = search_oa(q_motor)
print(f'  Motor: {len(doi_motor)} DOIs')

# Intersection = all three concepts present
intersection = doi_acup & doi_neuro & doi_motor
print(f'\nIntersection (all 3 concepts): {len(intersection)} DOIs')

# Now fetch full records for intersection DOIs
# But first save the intersection
with open(os.path.join(BASE, '03_Deduplication', 'openalex_dois.json'), 'w') as f:
    import json
    json.dump({'total': len(intersection), 'dois': list(intersection)}, f)

# Build CSV for intersection records (need to re-fetch by DOI)
articles = []
doi_list = list(intersection)
for i in range(0, len(doi_list), 50):
    batch = doi_list[i:i+50]
    doi_filter = '|'.join(f'https://doi.org/{d}' for d in batch)
    r = requests.get(URL, params={
        'filter': f'doi:{doi_filter}',
        'per_page': 200,
        'mailto': 'bibliometric@example.com'
    }, timeout=30)
    if r.status_code == 200:
        for w in r.json().get('results', []):
            doi = (w.get('doi') or '').replace('https://doi.org/', '').lower()
            articles.append({
                'source': 'OpenAlex',
                'doi': doi,
                'title': w.get('title', ''),
                'year': w.get('publication_year', ''),
                'journal': (w.get('primary_location') or {}).get('source', {}).get('display_name', '') if w.get('primary_location') else '',
                'oa_id': w.get('id', ''),
                'is_preprint': 1 if w.get('type') == 'preprint' else 0,
                'cited_by': w.get('cited_by_count', 0)
            })
    time.sleep(0.3)
    if (i+50) % 200 == 0: print(f'  Fetched {min(i+50, len(doi_list))}/{len(doi_list)}')

out = os.path.join(BASE, '02_RawData', 'openalex.csv')
import csv as csv_module
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv_module.DictWriter(f, fieldnames=articles[0].keys())
    w.writeheader(); w.writerows(articles)
print(f'OpenAlex V2: {len(articles)} articles saved to {out}')
