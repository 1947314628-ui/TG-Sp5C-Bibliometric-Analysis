"""Fetch PubMed records + parse to CSV"""
import json, requests, time, csv, os
from xml.etree import ElementTree as ET

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EFETCH = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi'

with open(os.path.join(BASE, '03_Deduplication', 'pubmed_pmids.json')) as f:
    data = json.load(f)
pmids = data['pmids']

articles = []
for i in range(0, len(pmids), 100):
    batch = pmids[i:i+100]
    r = requests.get(EFETCH, params={'db': 'pubmed', 'id': ','.join(batch),
        'rettype': 'medline', 'retmode': 'xml'})
    root = ET.fromstring(r.content)
    for art in root.findall('.//PubmedArticle'):
        med = art.find('.//MedlineCitation')
        art_data = art.find('.//Article')
        pmid = med.findtext('PMID', '')
        title = art_data.findtext('ArticleTitle', '')
        jrn = art_data.findtext('.//Journal/Title', '')
        year = art_data.findtext('.//Journal/JournalIssue/PubDate/Year', '')
        if not year:
            md = art_data.findtext('.//Journal/JournalIssue/PubDate/MedlineDate', '')
            year = md[:4] if md else ''
        doi = ''
        for eid in art.findall('.//ELocationID'):
            if eid.get('EIdType') == 'doi': doi = eid.text; break
        # MeSH
        mesh = '; '.join([m.findtext('DescriptorName','') for m in med.findall('.//MeshHeading') if m.findtext('DescriptorName','')])
        # Authors
        authors = []
        for au in art_data.findall('.//Author'):
            ln = au.findtext('LastName',''); ini = au.findtext('Initials','')
            if ln: authors.append(f'{ln} {ini}' if ini else ln)
        # Abstract
        abs_parts = []
        for at in art_data.findall('.//Abstract/AbstractText'):
            l = at.get('Label',''); t = at.text or ''
            abs_parts.append(f'{l}: {t}' if l else t)
        abstract = ' '.join(abs_parts)[:500]
        # Publication type
        pub_types = '; '.join([pt.text for pt in med.findall('.//PublicationType') if pt.text])

        articles.append({
            'source': 'PubMed', 'pmid': pmid, 'doi': doi, 'title': title,
            'year': year, 'journal': jrn, 'authors': '; '.join(authors[:10]),
            'mesh_terms': mesh, 'abstract': abstract, 'pub_type': pub_types
        })
    print(f'  {min(i+100, len(pmids))}/{len(pmids)}')
    time.sleep(0.35)

out = os.path.join(BASE, '02_RawData', 'pubmed.csv')
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=articles[0].keys())
    w.writeheader(); w.writerows(articles)
print(f'Saved {len(articles)} articles to {out}')
