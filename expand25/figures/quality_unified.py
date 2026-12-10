import csv,sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Patch
sys.path.insert(0,str(Path(__file__).parent))
from make_fig_quality import classify,FIELDS,FILES
P=Path(__file__).resolve().parent.parent
rows=list(csv.DictReader((P/'audit/unified_29.csv').open(encoding='utf-8-sig')))
import re
_bib=(P/'newST.bib').read_text(encoding='utf-8')
def label_of(r):
 """Reader-facing column label: first author's surname and year, no internal study code."""
 m=re.search(r'@\w+\{'+re.escape(r['bibtex'])+r',(.*?)(?=\n\s*@|\Z)',_bib,re.S)
 year=re.search(r'year\s*=\s*[{"]?(\d{4})',m.group(1)).group(1)
 first=re.search(r'author\s*=\s*[{"](.*?)(?: and |[}"],?\s*\n)',m.group(1),re.S).group(1).strip()
 sur=first.split(',')[0].strip() if ',' in first else first.split()[-1]
 return re.sub(r'[{}\\]','',sur)+' '+year
_labels=[label_of(r) for r in rows]
assert len(set(_labels))==len(_labels),_labels
print(_labels)
plt.rcParams.update({'font.family':['Tinos','Times New Roman'],'pdf.fonttype':42})
fig,ax=plt.subplots(figsize=(9.4,2.75)); ax.set_xlim(-6,len(rows)+.2);ax.set_ylim(-1.8,13.6);ax.axis('off')
state_rows=[]
for j,r in enumerate(rows):
 ax.text(j+.5,12.15,_labels[j],rotation=90,ha='center',va='bottom',fontsize=8.6)
 for i,(label,tag,col,part) in enumerate(FIELDS):
  val=r.get(col,''); y=11-i
  if j==0:ax.text(-.25,y+.5,label,ha='right',va='center',fontsize=9.5)
  if r['id']=='E21':st='abstract'
  elif r['id'].startswith('S'):
   if part=='calibration':val=val.split(';')[0]
   elif part=='interval':val=val.split(';')[-1]
   elif part=='data':val=val.split(';')[0]
   elif part=='code':val=val.split(';')[-1]
   if not val or val.strip().lower()=='unverified':st='unverified'
   elif 'unverified' in val.lower() or 'not reverified' in val.lower() or 'unclear' in val.lower():st='unclear'
   else:st='reported'
  else:st=classify(val,part)
  state_rows.append((r['id'],label,st,val))
  fc={'reported':'#2f5d8a','not_reported':'white','unclear':'white','abstract':'white','unverified':'#d3d6d9'}[st]
  ax.add_patch(Rectangle((j+.16,y+.16),.68,.68,facecolor=fc,edgecolor='#9aa6b2' if st!='abstract' else '#2f5d8a',lw=.7,linestyle='--' if st=='abstract' else '-'))
  if st=='unclear':ax.plot([j+.17,j+.83],[y+.17,y+.83],color='#2f5d8a',lw=1)
ax.plot([22,22],[0,13.3],color='#9aa6b2',lw=.8)
items=[('Reported','#2f5d8a'),('Not reported','white'),('Unclear','white'),('Abstract only','white'),('Unverified','#d3d6d9')]
for i,(label,color) in enumerate(items):
 x=-4.8+i*6.6;y=-1.15
 ax.add_patch(Rectangle((x,y),.65,.65,facecolor=color,edgecolor='#9aa6b2',lw=.7,linestyle='--' if i==3 else '-'))
 if i==2:ax.plot([x,x+.65],[y,y+.65],color='#2f5d8a',lw=1)
 ax.text(x+.9,y+.32,label,ha='left',va='center',fontsize=9.5)
fig.savefig(P/'figures/fig_quality.pdf',bbox_inches='tight',pad_inches=.05)
plt.close(fig)
with (P/'audit/unified_quality_states.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['id','field','state','source_detail']);w.writerows(state_rows)
assert len(state_rows)==29*12
print('29 x 12 = 348 quality cells')
