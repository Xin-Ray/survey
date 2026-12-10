from pathlib import Path
import re, csv, collections, hashlib, json, subprocess, sys
P=Path(__file__).resolve().parents[1]
s=(P/'STmodel.tex').read_text(); old=(P/'STmodel_before_layout_review.tex').read_text(); log=(P/'STmodel.log').read_text(errors='replace'); aux=(P/'STmodel.aux').read_text(); pdf=P/'STmodel.pdf'; pages=subprocess.check_output(['pdftotext','-layout',str(pdf),'-'],text=True).split('\f'); pages=[p for p in pages if p.strip()]; text='\n'.join(pages)
checks=[]
def ck(n,b):
 checks.append(bool(b)); print(('PASS' if b else 'FAIL')+' | '+n)
def pg(label):return int(re.search(r'\\newlabel\{'+re.escape(label)+r'\}\{\{[^}]*\}\{(\d+)\}',aux).group(1))
def table(txt,label):
 m=re.search(r'\\label\{'+re.escape(label)+r'\}(.*?)\\end\{table\*\}',txt,re.S); return m.group(1)
def rows(txt, n):return [l.rstrip()[:-2].strip().split(' & ') for l in txt.splitlines() if l.count(' & ')==n and l.rstrip().endswith(r'\\')]
def old_data(txt): return [r for r in rows(txt,7) if re.search(r'\([ES]\d{2}(?: |\))',r[0])]
def new_data(txt): return [r for r in rows(txt,5) if re.search(r'\([ES]\d{2}(?: |\))',r[0])]
def ev(txt,n):return {r[0].split()[0]:r for r in rows(txt,n) if re.match(r'^[ESC]\d',r[0])}
def numbers(x):return re.findall(r'\d+(?:\.\d+)?',x)
ledger=list(csv.DictReader((P/'audit/unified_29.csv').open(encoding='utf-8-sig'))); ids={r['id'] for r in ledger}; stats=collections.Counter(r['space'] for r in ledger)
ck('29 unique studies and same spatial distribution',len(ids)==len(ledger)==29 and stats=={'T':7,'MC':12,'Rel':2,'Anat':5,'Adm':2,'Geo':1})
ck('All 30 dataset rows present',len(new_data(s))==30)
ck('Dataset population, signals, sampling, spatial class, access and reference unchanged', sorted(tuple([r[0]+' '+r[7],r[1],r[2],r[3],r[4],r[6]]) for r in old_data(old))==sorted(tuple(r) for r in new_data(s)))
orig=ev(old,9); new=ev(s,7)
ck('All 29 illustrative and seven engineering evidence rows retained',set(new)==set(orig) and len(new)==36 and ids<=set(new))
ck('Evidence outcome and comparator numeric tokens unchanged in every study',all(numbers(orig[k][4]+' '+orig[k][5])==numbers(new[k][3]+' '+new[k][4]) for k in orig))
ck('Evidence IoT/spatial classes unchanged',all(new[k][1]==orig[k][1]+'/'+orig[k][2] for k in orig))
ck('All references in study evidence rows retained',all(orig[k][-1] in new[k][0] for k in orig))
ck('No lost citation keys',set(re.findall(r'\\cite\{([^}]+)\}',old))==set(re.findall(r'\\cite\{([^}]+)\}',s)))
ck('Exactly three numbered main tables; no continued panels',len(re.findall(r'\\begin\{table\*\}',s))==3 and '(continued)' not in s and 'Table II (continued)' not in text and 'Table III (continued)' not in text)
ck('Table II and III each occupy one PDF page with all rows',all(all(re.search(r'\b'+k+r'\b',pages[pg('tab:evidence')-1]) for k in new) for _ in [0]) and all(re.search(r'\b'+k+r'\b',pages[pg('tab:datasets')-1]) for k in ids))
ck('Seven figures retained; Figure 4 uniform-negative columns removed',len(re.findall(r'\\begin\{figure\*?\}',s))==7 and '6.4/External test' not in s and '8.4/Service' not in s and 'an independent external site without adaptation' in s)
ck('All six equation expressions identical',re.findall(r'\\begin\{equation\}(.*?)\\end\{equation\}',old,re.S)==re.findall(r'\\begin\{equation\}(.*?)\\end\{equation\}',s,re.S) and len(re.findall(r'\\begin\{equation\}',s))==6)
ck('Three combined notation tables; each equation on same or next page',all(any(f'Notation for ({i}) and ({i+1})' in p for p in pages) for i in [1,3,5]) and all(abs(pg('eq:'+a)-pg('eq:'+b))<=1 for a,b in [('gnn','wm'),('selectionbudget','servicecoverage'),('rawrate','freshness')]))
ck('Data section not forcibly split; start page includes first subsection','\\newpage' not in s and any('III. S' in p and 'Five Data Types and Where They Enter the Pipeline' in p for p in pages))
ck('Private GitHub address absent from current manuscript and PDF','github.com/Xin-Ray/survey' not in s and 'github.com/Xin-Ray/survey' not in text)
ck('iPAT grant reference retained and role qualified','\\cite{Fang2021iPAT}' in s and 'not a separate record in the 29-study synthesis' in s)
ck('No supplementary materials or restored screening figure',not re.search(r'supplementary (?:material|methodology)|supplied separately',s,re.I) and r'\label{fig:prisma}' not in s)
ck('Original audit files unchanged',all((P/k).is_file() and hashlib.sha256((P/k).read_bytes()).hexdigest()==v for k,v in json.loads((P/'tests/baseline.json').read_text())['protected_files'].items()))
ck('Abstract 150–250 words; IEEEtran journal class retained',150<=len(s.split(r'\begin{abstract}')[1].split(r'\end{abstract}')[0].split())<=250 and r'\documentclass[journal]{IEEEtran}' in s)
ck('26 pages and no undefined references, oversize floats, or vertical overflow',len(pages)==26 and not re.search(r'undefined references|undefined citations|Reference .* undefined|Citation .* undefined|LaTeX Error|Float too large|Overfull \\vbox',log,re.I) and not re.search(r'\?\?|\[\?\]',text))
ck('Horizontal warnings at most 1.1 pt',all(float(x)<=1.1 for x in re.findall(r'Overfull \\hbox \(([\d.]+)pt',log)))
ck('Final figure precedes discussion and conclusion',pg('fig:maturity')<pg('sec:synthesis'))
print(f'\n{sum(checks)}/{len(checks)} passed. Layout and internal consistency checks only; not independent source validation.')
sys.exit(0 if all(checks) else 1)
