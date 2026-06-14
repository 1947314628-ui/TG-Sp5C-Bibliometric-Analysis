"""OpenAlex v3: intersect by work ID, not DOI."""
import requests, time, csv, os, json

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = 'https://api.openalex.org/works'

def search_ids(concept_query, label):
    """Search OpenAlex, return set of work IDs."""
    ids = set()
    cursor = '*'; page = 0
    while cursor and page < 60:
        params = {
            'filter': f'title_and_abstract.search:{concept_query},'
                      'publication_year:2000-2026,language:en,type:article|review',
            'per_page': 200, 'cursor': cursor,
            'mailto': 'bibliometric@example.com'
        }
        try:
            r = requests.get(URL, params=params, timeout=30)
            if r.status_code != 200: break
            data = r.json()
            for w in data.get('results', []):
                oa_id = w.get('id', '')
                if oa_id: ids.add(oa_id)
            cursor = data.get('meta', {}).get('next_cursor')
            page += 1
            if page % 20 == 0: print(f'  {label}: {page}p, {len(ids)} IDs')
            time.sleep(0.3)
        except Exception as e:
            print(f'  {label} error: {e}'); break
    return ids

q1 = 'acupuncture OR electroacupuncture OR moxibustion OR acupoint'
q2 = 'brainstem OR trigeminal OR spinal cord OR reticular formation OR reticulospinal OR propriospinal OR corticospinal OR rubrospinal'
q3 = 'motor function OR motor recovery OR motor neuron OR locomotion OR forelimb OR EMG OR kinematics'

print('S1: acupuncture...')
s1 = search_ids(q1, 'S1')
print(f'S1: {len(s1)}')

print('S2: neuroanatomy...')
s2 = search_ids(q2, 'S2')
print(f'S2: {len(s2)}')

print('S3: motor...')
s3 = search_ids(q3, 'S3')
print(f'S3: {len(s3)}')

final = s1 & s2 & s3
print(f'\nIntersection: {len(final)} works')
print(f'S1&S2: {len(s1 & s2)}, S2&S3: {len(s2 & s3)}, S1&S3: {len(s1 & s3)}')

# Save IDs
with open(os.path.join(BASE, '03_Deduplication', 'openalex_ids.json'), 'w') as f:
    json.dump({'total': len(final), 'ids': list(final)}, f)

# Fetch details for intersected works
articles = []
id_list = list(final)
without_doi = 0
for i in range(0, len(id_list), 50):
    batch = id_list[i:i+50]
    # Use id filter with pipe-separated IDs
    id_filter = '|'.join(batch)
    try:
        r = requests.get(URL, params={
            'filter': f'openalex_id:{id_filter}',
            'per_page': 200,
            'mailto': 'bibliometric@example.com'
        }, timeout=30)
        if r.status_code == 200:
            for w in r.json().get('results', []):
                doi = (w.get('doi') or '').replace('https://doi.org/', '')
                if not doi: without_doi += 1
                articles.append({
                    'source': 'OpenAlex',
                    'oa_id': w.get('id', ''),
                    'doi': doi,
                    'title': w.get('title', ''),
                    'year': w.get('publication_year', ''),
                    'journal': (w.get('primary_location') or {}).get('source', {}).get('display_name', '') if w.get('primary_location') else '',
                    'is_preprint': 1 if 'preprint' in ((w.get('primary_location') or {}).get('source', {}).get('display_name', '') or '').lower() else 0,
                    'cited_by': w.get('cited_by_count', 0)
                })
        time.sleep(0.3)
    except Exception as e:
        print(f'  Fetch error at {i}: {e}')
    if (i+50) % 500 == 0: print(f'  Fetched {min(i+50, len(id_list))}/{len(id_list)}')

out = os.path.join(BASE, '02_RawData', 'openalex.csv')
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=articles[0].keys())
    w.writeheader(); w.writerows(articles)
print(f'\nOpenAlex: {len(articles)} works (without DOI: {without_doi})')
print(f'Saved to {out}')
print(f'third_n = {len(articles)}')
