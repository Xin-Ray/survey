from pathlib import Path
import csv,re,json,collections,subprocess,hashlib,sys
P=Path(__file__).resolve().parents[1]; s=(P/'STmodel.tex').read_text(); old=(P/'STmodel_pre_unification.tex').read_text(); log=(P/'STmodel.log').read_text(errors='replace'); aux=(P/'STmodel.aux').read_text(); pdf=P/'STmodel.pdf'; text=subprocess.check_output(['pdftotext','-layout',str(pdf),'-'],text=True); pages=text.split('\f')
r=list(csv.DictReader((P/'audit/unified_29.csv').open(encoding='utf-8-sig'))); q=list(csv.DictReader((P/'audit/unified_quality_states.csv').open(encoding='utf-8-sig'))); stats=json.loads((P/'audit/unified_counts.json').read_text()); c=collections.Counter(x['space'] for x in r); ids={x['id'] for x in r}; tests=[]
def ck(n,b):tests.append(bool(b));print(('PASS' if b else 'FAIL')+' | '+n)
def pg(k):return int(re.search(r'\\newlabel\{'+re.escape(k)+r'\}\{\{[^}]*\}\{(\d+)\}',aux).group(1))
oldrows=lambda t:{l.split(' ')[0]:l for l in t.splitlines() if re.match(r'^(E\d{2}|C\d)\s',l) and l.count(' & ')==9}
ck('29 unique representative study IDs',len(r)==len(ids)==29)
ck('Spatial categories total 29; Geo=1, explicit=10, MC=12, T=7',c=={'T':7,'MC':12,'Rel':2,'Anat':5,'Adm':2,'Geo':1})
ck('IoT classes total 29 (15/4/10)',collections.Counter(x['iot'] for x in r)=={'N':15,'A':4,'R':10})
ck('Eligibility categories total 29 (13/6/10)',collections.Counter(x['eligibility'] for x in r)=={'Agreed eligible':13,'Provisional':6,'Contextual':10})
# 2026-12-09: rows no longer print internal codes, so they are identified by their \cite key.
def _region(lbl):
    i=s.index(r'\label{'+lbl+'}'); a=s.rindex(r'\begin{table*}',0,i); b=s.index(r'\end{table*}',i)
    b2=s.find(r'\end{table*}',b+1); nxt=s.find(r'\begin{table*}',b)
    # include a continued panel when the next table* is the continuation
    if nxt!=-1 and r'\ref{'+lbl+'} (continued)' in s[nxt:b2]: b=b2
    return s[a:b]
_keys={x['id']:x['bibtex'] for x in r}
_ckeys=[x['bibtex_key'] for x in csv.DictReader((P/'audit/A08_study_id_crosswalk.csv').open(encoding='utf-8-sig')) if x['id'].startswith('C')]
_ev=_region('tab:evidence'); _ds=_region('tab:datasets')
_evrows=lambda k:re.findall(r'(?m)^[^&\n]*\\cite\{'+re.escape(k)+r'\} & ',_ev)
ck('All 29 evidence rows and seven separate engineering rows present',all(len(_evrows(k))==1 for k in list(_keys.values())+_ckeys) and len(_ckeys)==7)
ck('30 dataset description rows (E20 appears twice)',sum(len(re.findall(r'(?m)^[^&\n]*\\cite\{'+re.escape(k)+r'\} & ',_ds)) for k in _keys.values())==30 and len(re.findall(r'(?m)^[^&\n]*\\cite\{'+re.escape(_keys['E20'])+r'\} & ',_ds))==2)
ck('All original evidence table data rows retained exactly',oldrows(old)==oldrows(s))
ck('All 29 studies represented in quality figure: 348 unique cells',len(q)==29*12 and len({(x['id'],x['field']) for x in q})==29*12 and {x['id'] for x in q}==ids)
ck('New unverified fields are not labeled not reported',all(x['state']!='not_reported' for x in q if x['id'].startswith('S')))
ck('Geographic model retained as contextual and counted once',[(x['id'],x['eligibility']) for x in r if x['space']=='Geo']==[('S05','Contextual')])
ck('No stale zero-coordinate sentence',not re.search(r'none (?:directly )?uses geographic coordinates|no geographic.coordinate rows',s,re.I))
ck('Updated spatial distribution present in Data and Discussion',s.count('Of the 29 illustrative studies, ten explicitly model spatial structure: one uses geographic coordinates')==2)
ck('Original historical search denominator explicitly retained', '593 historical passes' in s and 'not a complete database re-run' in s)
ck('Historical independent verification is not silently expanded', 'independently coded the initial 22 illustrative studies' in s and 'without a second independent review' in s)
ck('Evidence maturity numbers match ledger',stats['offline_prediction']==28 and stats['confirmed_individual_updates']==7 and '28 records$^{*}$' in s and 'At least 7 records$^{*}$' in s)
ck('No manuscript supplementary materials references',not re.search(r'supplementary (?:material|methodology)|supplied separately',s,re.I))
ck('Screening figure remains deleted',r'\label{fig:prisma}' not in s and r'\ref{fig:prisma}' not in s)
ck('Three numbered tables, two continued panels, seven figures',len(re.findall(r'\\caption\{',s))>=10 and len(re.findall(r'\\begin\{table\*?\}',s))==5 and len(re.findall(r'\\begin\{figure\*?\}',s))==7 and 'Table~\\ref{tab:datasets} (continued)' in s and 'Table~\\ref{tab:evidence} (continued)' in s)
ck('All figure/table floats request top placement',all(x=='!t' for x in re.findall(r'\\begin\{(?:figure|table)\*?\}\[([^]]+)\]',s)))
ck('No unparsed PDF references or citation placeholders',not re.search(r'\?\?|\[\?\]',text) and not re.search(r'undefined references|undefined citations|Reference .* undefined|Citation .* undefined|LaTeX Error|Float too large',log,re.I))
ck('No vertical overflow; horizontal overflow within inherited 1.1pt',not re.search(r'Overfull \\vbox',log) and all(float(x)<=1.1 for x in re.findall(r'Overfull \\hbox \(([\d.]+)pt',log)))
ck('Six numbered equation labels retained',all(re.search(r'\\newlabel\{eq:'+k+r'\}\{\{'+str(i)+r'\}',aux) for i,k in enumerate(['gnn','wm','selectionbudget','servicecoverage','rawrate','freshness'],1)))
ck('Equation legends share page with each formula',all(len(re.findall(r'Symbol\s+Meaning',pages[i-1]))==n for i,n in collections.Counter(pg('eq:'+k) for k in ['gnn','wm','selectionbudget','servicecoverage','rawrate','freshness']).items()))
ck('Four research questions retained',len(re.findall(r'\\emph\{RQ[1-4]\}',s))==4)
disc=s.split(r'\section{Discussion and Conclusion}')[1].split(r'\section*{Acknowledgment}')[0]
ck('Discussion has no internal figure/table/section references and no float',not re.search(r'\\(?:ref|autoref|pageref|eqref)\{|\\begin\{(?:figure|table)|\bG[1-8]\b',disc))
ck('Final figure precedes Discussion',pg('fig:maturity')<pg('sec:synthesis'))
ck('All original audit files remain unchanged',all((P/k).is_file() and hashlib.sha256((P/k).read_bytes()).hexdigest()==v for k,v in json.loads((P/'tests/baseline.json').read_text())['protected_files'].items()))
ck('Data-type diagram and discussion share page', 'Five Data Types and Where They Enter the Pipeline' in pages[pg('fig:fivecat')-1])
print(f'\n{sum(tests)}/{len(tests)} checks passed. Checks address internal consistency, not independent scientific verification.')
sys.exit(0 if all(tests) else 1)
