"""Fix PRISMA: 438-156=282-44=238. Remove phantom 240."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt; import matplotlib.patches as mpatches; import os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '07_Figures')
os.makedirs(OUT, exist_ok=True)

fig, ax = plt.subplots(1,1,figsize=(14,17))
ax.set_xlim(0,14); ax.set_ylim(0,17); ax.axis('off')
C={'id':'#1a5276','sc':'#2471a3','el':'#e67e22','in':'#27ae60','ex':'#c0392b','gr':'#7f8c8d','pp':'#8e44ad'}

def bx(x,y,w,h,text,color,fs=9,bold=False):
    r=mpatches.FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.15',facecolor=color,edgecolor='white',alpha=0.92)
    ax.add_patch(r)
    ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=fs,fontweight='bold' if bold else 'normal',color='white',linespacing=1.1)
def ar(x1,y1,x2,y2):
    ax.annotate('',xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle='->',color='#555',lw=1.5))

# IDENTIFICATION
ax.text(7,16.5,'IDENTIFICATION',ha='center',fontsize=14,fontweight='bold',color=C['id'])
bx(1,15.0,5.5,1.0,'WoSCC (n = 229)',C['id'],10)
bx(7.5,15.0,5.5,1.0,'PubMed/MEDLINE (n = 209)',C['id'],10)
bx(3,13.5,8,0.9,f'Total: n = 438\nOpenAlex excluded (search semantics incomparable)',C['ex'],10,True)
ar(3.75,15.0,3.75,14.4); ar(10.25,15.0,10.25,14.4)

# DEDUP
bx(3,12.0,8,1.0,f'After Deduplication (DOI + Title/Year)\nDuplicates removed: n = 156\nRecords: n = 282',C['pp'],10,True)
ar(7,13.5,7,13.0)

# SCREENING
ax.text(7,11.5,'SCREENING',ha='center',fontsize=14,fontweight='bold',color=C['sc'])
bx(3,10.3,8,0.8,'Title/Abstract Screening\nn = 282',C['sc'],10)
ar(7,12.0,7,11.1)

# FULL-TEXT EXCLUSIONS (the 44)
bx(12,10.4,1.5,0.7,'Excluded\nn = 44',C['ex'],8)
ax.annotate('',xy=(12,10.7),xytext=(11,10.7),arrowprops=dict(arrowstyle='->',color='#888',lw=1,ls='dashed'))

# Breakdown inside the exclusion box area
ax.text(12.1,9.6,'Retracted: 2',fontsize=7,color='#555')
ax.text(12.1,9.2,'Off-topic: 17',fontsize=7,color='#555')
ax.text(12.1,8.8,'Partial: 24',fontsize=7,color='#555')
ax.text(12.1,8.4,'No abstract: 1',fontsize=7,color='#555')
ax.text(12.1,8.0,f'= 44 total',fontsize=7,fontweight='bold',color='#333')

# ELIGIBILITY
ax.text(7,9.7,'ELIGIBILITY',ha='center',fontsize=14,fontweight='bold',color=C['el'])
bx(3,8.2,8,1.0,'Full-Text Eligibility\nn = 282',C['el'],10)
ar(7,10.3,7,9.2)

# INCLUDED (one step: 282-44=238)
bx(3,6.5,8,1.2,f'Studies Included in Analysis\nDescriptive: n = 238\n(WoSCC 227 + PubMed-relevant 11)\n282 - 44 = 238',C['in'],11,True)
ar(7,8.2,7,7.7)

# Split
bx(2,4.5,5,1.2,'Structural Analysis\n(WoSCC only, n = 227)\nCiteSpace + VOSviewer',C['in'],9)
bx(7.5,4.5,5,1.2,'Descriptive Validation\nN = 238\nWoSCC + PubMed-relevant',C['gr'],9)
ar(4.5,6.3,4.5,5.7); ar(10,6.3,10,5.7)

ax.text(7,3.2,'PRISMA 2020 Flowchart',ha='center',fontsize=12,fontweight='bold',color='#333')
ax.text(7,2.8,'438 identified -> 156 duplicates removed -> 282 -> 44 excluded (retracted+off-topic+partial+no_abstract) -> 238 included',ha='center',fontsize=9,color='#666')
ax.text(7,2.4,'Structural: WoSCC 227. Descriptive: 238.',ha='center',fontsize=9,color='#666')

plt.tight_layout(pad=0.5)
plt.savefig(os.path.join(OUT,'Fig1_PRISMA.png'),dpi=300,bbox_inches='tight',facecolor='white')
plt.close()
print('PRISMA fixed: 438-156=282-44=238. No phantom 240.')
