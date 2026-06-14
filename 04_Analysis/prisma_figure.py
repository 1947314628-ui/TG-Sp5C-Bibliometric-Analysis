"""Generate final PRISMA 2020 flowchart with real counts."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt; import matplotlib.patches as mpatches; import os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '07_Figures')
os.makedirs(OUT, exist_ok=True)

fig, ax = plt.subplots(1, 1, figsize=(14, 18))
ax.set_xlim(0, 14); ax.set_ylim(0, 18); ax.axis('off')
C = {'id':'#1a5276','sc':'#2471a3','el':'#e67e22','in':'#27ae60','ex':'#c0392b','gr':'#7f8c8d'}

def bx(x, y, w, h, text, color, fs=9, bold=False):
    r = mpatches.FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.15',facecolor=color,edgecolor='white',alpha=0.92)
    ax.add_patch(r)
    ax.text(x+w/2, y+h/2, text, ha='center', va='center', fontsize=fs,
            fontweight='bold' if bold else 'normal', color='white', linespacing=1.1)
def ar(x1,y1,x2,y2):
    ax.annotate('', xy=(x2,y2), xytext=(x1,y1), arrowprops=dict(arrowstyle='->', color='#555', lw=1.5))

# IDENTIFICATION
ax.text(7, 17.5, 'IDENTIFICATION', ha='center', fontsize=14, fontweight='bold', color=C['id'])
bx(1, 16.0, 5.5, 1.0, 'WoSCC\n(n = 229)', C['id'], 10)
bx(7.5, 16.0, 5.5, 1.0, 'PubMed/MEDLINE\n(n = 209)', C['id'], 10)
bx(3, 14.5, 8, 0.9, 'Total Records Identified\nn = 438', C['ex'], 10, True)
ar(3.75, 16.0, 3.75, 15.4); ar(10.25, 16.0, 10.25, 15.4)

# DEDUP
bx(3, 13.0, 8, 1.0, 'After Deduplication (DOI + Title/Year)\nDuplicates Removed: n = 156\nRecords After Dedup: n = 282', '#8e44ad', 10, True)
ar(7, 14.5, 7, 14.0)

# SCREENING
ax.text(7, 12.5, 'SCREENING', ha='center', fontsize=14, fontweight='bold', color=C['sc'])
bx(3, 11.2, 8, 1.0, 'Title / Abstract Screening\nn = 282', C['sc'], 10)
ar(7, 13.0, 7, 12.2)

# Excluded
bx(12, 11.3, 1.5, 0.8, 'Excluded\nOff-topic: 17\nPartial: 24\nNo abstract: 1\nTotal: 42', C['ex'], 7)
ax.annotate('', xy=(12, 11.7), xytext=(11, 11.7), arrowprops=dict(arrowstyle='->', color='#888', lw=1, ls='dashed'))

# ELIGIBILITY
ax.text(7, 10.7, 'ELIGIBILITY', ha='center', fontsize=14, fontweight='bold', color=C['el'])
bx(3, 9.5, 8, 0.9, 'Full-Text Eligibility\nn = 240', C['el'], 10)
ar(7, 11.2, 7, 10.4)

# Retracted
bx(12, 9.6, 1.5, 0.7, 'Retracted\nn = 2', C['ex'], 7)
ax.annotate('', xy=(12, 9.9), xytext=(11, 9.9), arrowprops=dict(arrowstyle='->', color='#888', lw=1, ls='dashed'))

# INCLUDED
ax.text(7, 9.0, 'INCLUDED', ha='center', fontsize=14, fontweight='bold', color=C['in'])
bx(3, 7.5, 8, 1.1, 'Studies Included\nDescriptive Total: n = 238\n(WoSCC 227 + PubMed-relevant 11)', C['in'], 11, True)
ar(7, 9.5, 7, 8.6)

# Structural
bx(2, 5.5, 5, 1.3, 'Structural Analysis\n(WoSCC only)\nCiteSpace + VOSviewer\nn = 227', C['in'], 9)
bx(7.5, 5.5, 5, 1.3, 'Descriptive Validation\n(PubMed-relevant)\nCountry + Trend comparison\nn = 11 added', C['gr'], 9)
ar(4.5, 7.3, 4.5, 6.8); ar(7, 7.3, 10, 6.8)

ax.text(7, 4.0, 'PRISMA 2020 Flowchart — Acupuncture-Brainstem-Spinal Motor Pathway Bibliometrics', ha='center', fontsize=11, fontweight='bold', color='#333')
ax.text(7, 3.5, 'WoSCC (229) + PubMed (209). OpenAlex excluded (search semantics incomparable).', ha='center', fontsize=9, color='#666')

plt.tight_layout(pad=0.5)
plt.savefig(os.path.join(OUT, 'Fig1_PRISMA.png'), dpi=300, bbox_inches='tight', facecolor='white')
plt.close()
print(f'Saved: {os.path.join(OUT, "Fig1_PRISMA.png")}')
