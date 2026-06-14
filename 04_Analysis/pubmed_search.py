"""Step 1: PubMed E-utilities search + fetch all PMIDs"""
import requests, time, json, os, re
from xml.etree import ElementTree as ET

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESEARCH = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi'
EFETCH = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi'

query = (
    '("Acupuncture Therapy"[Mesh] OR "Moxibustion"[Mesh]'
    ' OR acupuncture[tiab] OR electroacupuncture[tiab] OR "electro-acupuncture"[tiab]'
    ' OR "manual acupuncture"[tiab] OR acupoint*[tiab] OR moxibustion[tiab])'
    ' AND ("Brain Stem"[Mesh] OR "Spinal Cord"[Mesh] OR "Pyramidal Tracts"[Mesh]'
    ' OR brainstem[tiab] OR "brain stem"[tiab] OR trigeminal[tiab] OR "reticular formation"[tiab]'
    ' OR reticulospinal[tiab] OR propriospinal[tiab] OR "spinal cord"[tiab]'
    ' OR corticospinal[tiab] OR rubrospinal[tiab])'
    ' AND ("Motor Neurons"[Mesh] OR "Anterior Horn Cells"[Mesh] OR "Locomotion"[Mesh]'
    ' OR "Electromyography"[Mesh]'
    ' OR "motor function"[tiab] OR "motor control"[tiab] OR "motor recovery"[tiab]'
    ' OR "motor neuron"[tiab] OR "motor neurons"[tiab] OR motoneuron*[tiab]'
    ' OR "anterior horn"[tiab] OR "ventral horn"[tiab] OR locomotion[tiab] OR locomotor[tiab]'
    ' OR forelimb[tiab] OR sensorimotor[tiab] OR premotor[tiab]'
    ' OR "central pattern generator"[tiab] OR EMG[tiab] OR electromyograph*[tiab]'
    ' OR kinematic*[tiab] OR grasping[tiab] OR reaching[tiab])'
    ' AND English[lang] AND ("2000/01/01"[dp] : "2026/05/31"[dp])'
)

# Get total count
r = requests.get(ESEARCH, params={'db': 'pubmed', 'term': query, 'retmax': 0, 'retmode': 'xml'})
root = ET.fromstring(r.content)
total = int(root.find('.//Count').text)
print(f'PubMed total: {total}')

# Fetch all PMIDs
all_ids = []
for retstart in range(0, total, 500):
    r = requests.get(ESEARCH, params={'db': 'pubmed', 'term': query,
        'retmax': 500, 'retstart': retstart, 'retmode': 'xml'})
    root = ET.fromstring(r.content)
    ids = [e.text for e in root.findall('.//Id')]
    all_ids.extend(ids)
    print(f'  {retstart+len(ids)}/{total}')
    time.sleep(0.35)

# Save PMIDs
out = os.path.join(BASE, '03_Deduplication', 'pubmed_pmids.json')
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, 'w') as f:
    json.dump({'total': total, 'pmids': all_ids}, f)
print(f'Saved {len(all_ids)} PMIDs to {out}')
print(f'pubmed_n = {total}')
