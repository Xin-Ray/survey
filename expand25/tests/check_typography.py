from pathlib import Path
import fitz, statistics, subprocess
P=Path(__file__).resolve().parents[1]
s=(P/'STmodel.tex').read_text(); old=(P/'STmodel_before_typography.tex').read_text()
d=fitz.open(P/'STmodel.pdf'); spans=[s for b in d[0].get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans']]
checks={
'Body source unchanged apart from drop-cap formatting':s.split(r'\begin{document}',1)[1].replace(r'\IEEEPARstart{H}{uman}', 'Human',1)==old.split(r'\begin{document}',1)[1],
'First-page drop capital and small capitals rendered':any(x['text'].strip()=='H' and 25<x['size']<32 for x in spans) and any(x['text'].strip()=='UMAN' and 7.5<x['size']<8.5 for x in spans),
'Body remains nominal 10 pt in Tinos':9.8<statistics.median(x['size'] for x in spans if x['font']=='Tinos' and 9.5<x['size']<10.5 and len(x['text'])>20)<10.2,
'All PDF fonts embedded':all(line[-27:-24].strip()=='yes' or line.split()[-5]=='yes' for line in subprocess.check_output(['pdffonts',str(P/'STmodel.pdf')],text=True).splitlines()[2:]),
'No font shape warnings': 'LaTeX Font Warning' not in (P/'STmodel.log').read_text(errors='replace'),
'26 US Letter pages':len(d)==26 and all(p.rect.width==612 and p.rect.height==792 for p in d),
}
for k,v in checks.items(): print(('PASS' if v else 'FAIL')+' | '+k)
print(f'{sum(checks.values())}/{len(checks)} typography checks passed.')
assert all(checks.values())
