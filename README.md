# TG-Sp5C Acupuncture-Brainstem-Spinal Motor Pathway Bibliometric Analysis

## Overview
Dual-database (WoSCC + PubMed) bibliometric analysis of acupuncture research on the trigeminal-brainstem-spinal motor pathway. Structural N=227 (WoSCC), Descriptive N=238.

## Key Results
- Co-citation network: Q=0.50 (Leiden), S=0.25, 113 nodes
- MK trend: tau=0.655, p<10e-5 (descriptive N=238)
- Structural gap: propriospinal=0, rubrospinal=0 (true zero in full-text)
- Top country: China 155, USA 20, South Korea 17
- Top author: Ding Y (12), Zeng YS (8), Yang EJ (8)

## Repository Structure
```
├── 04_Analysis/           # All analysis scripts
│   ├── run_full_pipeline.py    # Tier A+B (Python, one-command)
│   ├── bibliometrix_task.R     # R supplement (MCA, histCite, thematic)
│   ├── pubmed_search.py        # PubMed E-utilities retrieval
│   ├── pubmed_fetch.py         # PubMed record parsing
│   ├── merge_dedup.py          # WoS+PubMed merge & dedup
│   ├── descriptive_update.py   # N=238 descriptive figures
│   ├── prisma_fix.py           # PRISMA 2020 flowchart
│   ├── screen_pubmed_only.py   # PubMed-only screening
│   └── openalex_v4.py          # OpenAlex attempt (excluded)
├── 07_Figures/            # All figures (PNG+SVG)
├── 08_Tables/             # All tables (CSV)
├── 09_Manuscript/         # Manuscript draft
└── 03_Deduplication/      # PRISMA counts, merge records
```

## Reproducibility
```bash
# Python pipeline
python 04_Analysis/run_full_pipeline.py

# R bibliometrix supplement
"C:/Program Files/R/R-4.6.0/bin/Rscript.exe" 04_Analysis/bibliometrix_task.R
```

## Data Availability
- WoSCC: 229 records (227 after retraction removal), exported 2026-06-13
- PubMed: 209 records, retrieved 2026-06-14
- OpenAlex: excluded (search semantics incomparable with boolean logic)

## License
MIT
