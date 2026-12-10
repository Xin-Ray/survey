from pathlib import Path
import re,fitz,sys
P=Path('.')
def reading_order(path):
 d=fitz.open(path); seen=[]; where={};groups=[]
 for p in d:
  B=[b for b in p.get_text('blocks') if b[1]>=35 and b[4].strip()]
  stop=next((b for b in B if b[4].strip()=='REFERENCES'),None)
  if stop:
   # Retain both columns before heading, including entire left column if heading is in right.
   B=[b for b in B if (stop[0]>=300 and b[0]<300) or ((b[0]>=300)==(stop[0]>=300) and b[1]<stop[1]-1)]
  wide=sorted([b for b in B if b[0]<280 and b[2]>330],key=lambda b:b[1]); small=[b for b in B if b not in wide]; ordered=[]
  for w in wide:
   prior=[b for b in small if b[1]<w[1]-1]; small=[b for b in small if b not in prior]
   ordered+=sorted(prior,key=lambda b:(b[0]>=300,b[1],b[0]));ordered.append(w)
  ordered+=sorted(small,key=lambda b:(b[0]>=300,b[1],b[0]))
  for b in ordered:
   t=b[4].replace('\n',' ')
   for m in re.finditer(r'\[(\d+)\](?:\s*[–−-]\s*\[(\d+)\])?',t):
    a=int(m[1]);z=int(m[2] or a)
    if not 1<=a<=125 or not a<=z<=125:continue
    for n in range(a,z+1):
     if n not in seen:seen.append(n);where[n]=p.number+1
  if stop:break
 return seen,where
if __name__=='__main__':
 order,where=reading_order('STmodel.pdf');print('count',len(order),'sequence',order)
 assert sorted(order)==list(range(1,126)),('Missing',set(range(1,126))-set(order))
 if '--check' in sys.argv:assert order==list(range(1,126));sys.exit()
 b=(P/'STmodel.bbl').read_text(); chunks=re.split(r'(?=^\\bibitem\{)',b,flags=re.M); head=chunks[0];last=chunks[-1].index(r'\end{thebibliography}');end=chunks[-1][last:];chunks[-1]=chunks[-1][:last];items=chunks[1:];assert len(items)==125
 keys=[re.match(r'\\bibitem\{([^}]+)\}',x)[1] for x in items]
 if order==list(range(1,126)):sys.exit()
 newkeys=[keys[i-1] for i in order]; (P/'STmodel.bbl').write_text(head+''.join(items[i-1] for i in order)+end)
 p=P/'STmodel.tex';s=p.read_text();s=re.sub(r'(?m)^% Citation order follows final reading order\.\n\\nocite\{[^}]*\}\n','',s);s=s.replace(r'\begin{document}',r'\begin{document}'+'\n% Citation order follows final reading order.\n'+r'\nocite{'+','.join(newkeys)+'}',1);p.write_text(s)
 (P/'citation_order.txt').write_text('\n'.join(f'{i+1}\t{k}\tpage {where[order[i]]}' for i,k in enumerate(newkeys))+'\n')
