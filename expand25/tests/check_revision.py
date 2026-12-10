#!/usr/bin/env python3
"""Regression checks for the manuscript; run from any working directory.
Run after compiling STmodel.tex with BibTeX and two LaTeX passes.
These checks protect known invariants, not scientific truth or prose quality.
"""
import re, json, hashlib, subprocess, sys, csv
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]

def digest(x): return hashlib.sha256(x if isinstance(x,bytes) else x.encode()).hexdigest()
def rows(s): return {l.split(' ')[0]:l.split(' & ') for l in s.splitlines() if re.match(r'^(E\d{2}|C\d)\s',l) and l.count(' & ')==9}
def table(s,tag):
    i=s.index(r'\label{'+tag+'}');return s[s.index(r'\begin{tabular',i):s.index(r'\end{tabular',i)]
def keys(s):return {k.strip() for c in re.findall(r'\\cite\{([^}]+)\}',s) for k in c.split(',')}
def labels(s):return set(re.findall(r'\\label\{([^}]+)\}',s))
def listings(s):return re.findall(r'\\begin\{lstlisting\}.*?\\end\{lstlisting\}',s,re.S)

def main():
    b=json.loads((ROOT/'tests/baseline.json').read_text());s=(ROOT/'STmodel.tex').read_text();r=rows(s);out=[]
    def ck(name,v):out.append((name,bool(v)));print(('PASS' if v else 'FAIL')+' | '+name)
    ck('All 114 original citation keys retained',set(b['citations'])<=keys(s))
    ck('All 69 original labels retained, no duplicate labels',set(b['labels'])<=labels(s) and len(labels(s))==len(re.findall(r'\\label\{',s)))
    ck('Five original database search strings unchanged',listings(s)==b['listings'])
    ck('Table I and II data unchanged except A03 lower-bound correction for E22',all(digest(table(s,k).replace(r'Over 3000 adults, over 15\,000 scans',r'Over 3000 adults, 15\,000 scans'))==v for k,v in b['tables'].items()) and r'Over 3000 adults, over 15\,000 scans' in s)
    ck('All 22 illustrative and 7 engineering evidence rows unchanged except validation display',set(r)==set(b['rows']) and all(digest(' & '.join(v[:6]+v[7:]))==b['rows'][k] for k,v in r.items()))
    ck('Validation wording retains original classifications; no question mark placeholders',all(r.get(k,['']*7)[6]==v for k,v in b['validation'].items()))
    ck('Original audit and extraction files unchanged',all((ROOT/k).is_file() and digest((ROOT/k).read_bytes())==v for k,v in b['protected_files'].items()))
    ck('Original bibliography entries unchanged',digest((ROOT/'newST.bib').read_bytes()[:b['bib_len']])==b['bib_hash'])
    ck('Three tables and no Table IV references',len(re.findall(r'\\begin\{table\*?\}',s))==3 and not re.search(r'Table\s+IV\b',s))
    ck('Nine figures retained',len(re.findall(r'\\begin\{figure\*?\}',s))==9)
    ck('No prose em dashes or TeX triple dashes',not re.search('—|---',s))
    disc=s.split(r'\section{Discussion and Conclusion}',1)[1].split(r'\section*{Acknowledgment}',1)[0]
    ck('Discussion has no internal figure/table/section references or G-number aliases',not re.search(r'\\(?:ref|autoref|pageref|eqref)\{|\bG[1-8]\b',disc))
    ck('Discussion contains no float environments',not re.search(r'\\begin\{(?:figure|table)',disc))
    lim=disc.split(r'\subsection{Limitations of This Review}',1)[1].split(r'\subsection{Future Research Directions}',1)[0]
    ck('Limitations remains concise (at most 230 words)',len(lim.split())<=230)
    future=disc.split(r'\subsection{Future Research Directions}',1)[1].split(r'\subsection{Conclusion}',1)[0]
    themes=['Data acquisition and spatial information.','Model selection and clinical validation.','Connected systems and digital twins.','World models and clinical decision support.']
    ck('Four future directions retained in order',all(t in future for t in themes) and [future.index(t) for t in themes]==sorted(future.index(t) for t in themes))
    con=disc.split(r'\subsection{Conclusion}',1)[1]
    ck('Four RQs in introduction; conclusion has five paragraphs and no RQ aliases',len(re.findall(r'\\emph\{RQ[1-4]\}',s))==4 and len([p for p in re.split(r'\n\s*\n',con) if p.strip()])==5 and not re.search(r'\bRQ[1-4]\b',con))
    core={k:v for k,v in r.items() if k.startswith('E') and k not in b['contextual']}
    counts=Counter('spatial' if v[2] in {'Adm','Anat','Rel','Geo'} else v[2] for v in core.values())
    ck('Eligibility sensitivity counts (13 core: 7 spatial, 5 multichannel, 1 temporal)',len(core)==13 and counts=={'spatial':7,'MC':5,'T':1})
    ck('No geographic-coordinate rows in either evidence set',all(v[2]!='Geo' for k,v in r.items() if k.startswith('E')))
    ck('Five targeted environmental references included separately',set(b['new_citations'])<=keys(s) and len(r)==29)
    log=(ROOT/'STmodel.log').read_text(errors='replace');aux=(ROOT/'STmodel.aux').read_text(errors='replace');pdf=ROOT/'STmodel.pdf'
    ck('Compiled PDF exists and log reports successful output',pdf.is_file() and 'Output written on STmodel.pdf' in log)
    ck('No undefined citations/references or oversized floats',not re.search(r'undefined references|undefined citations|Citation .* undefined|Reference .* undefined|Float too large|LaTeX Error',log,re.I))
    overs=[float(x) for x in re.findall(r'Overfull \\hbox \(([\d.]+)pt',log)]
    ck('No horizontal overflow above inherited 1.1 pt tolerance',all(x<=1.1 for x in overs))
    def pg(k):return int(re.search(r'\\newlabel\{'+re.escape(k)+r'\}\{\{[^}]*\}\{(\d+)\}',aux).group(1))
    ck('Final figure precedes Discussion in compiled layout',pg('fig:maturity')<pg('sec:synthesis'))
    t=subprocess.check_output(['pdftotext',str(pdf),'-'],text=True)
    ck('Rendered PDF contains no unresolved ?? or [?]',not re.search(r'\?\?|\[\?\]',t))
    # Every numbered section must introduce its scope before its first subsection.
    sections=re.split(r'(?m)^\\section\{[^\n]+\}\s*$',s)[1:]
    def has_intro(section):
        opening=re.split(r'(?m)^\\(?:subsection\*?|section\*?)\{',section,maxsplit=1)[0]
        opening=re.sub(r'\\begin\{(figure\*?|table\*?)\}.*?\\end\{\1\}','',opening,flags=re.S)
        opening=re.sub(r'\\label\{[^}]+\}|(?m:^[ \t]*%[^\n]*)','',opening).strip()
        return len(opening.split())>=15 and bool(re.match(r'[A-Z]',opening))
    ck('All eight numbered sections have introductory prose before their subsections',len(sections)==8 and all(has_intro(x) for x in sections))
    fig4_page=pg('fig:fivecat')
    fig4_text=subprocess.check_output(['pdftotext','-f',str(fig4_page),'-l',str(fig4_page),'-layout',str(pdf),'-'],text=True)
    ck('Figure 4 shares the page with its data-types subsection and first reference', 'Five Data Types and Where They Enter the Pipeline' in fig4_text and bool(re.search(r'\(Fig\.\s*4\)',fig4_text)) and pg('fig:taxonomy')<=fig4_page)
    scope=s.split(r'\subsection{What Counts as Spatial Modeling}',1)[1].split(r'\subsection{IoT Status, Irregularity and Missingness}',1)[0]
    ck('Spatial modeling scope bridges external environments and within-body structures before EEG example', all(x in scope for x in ('direct modeling of these environments is limited in the reviewed studies','spatial structures within the body','may inform future environmental health applications','Multiple measurements do not necessarily constitute spatial modeling')) and scope.index('spatial structures within the body')<scope.index('Multiple measurements do not necessarily constitute spatial modeling'))
    # Use the actual discussion rather than incidental cross-references in other sections.
    anchors = {
        'tab:related-surveys': 'Existing reviews address different parts',
        'fig:strings': 'preserves the exact search strings',
        'fig:prisma': 'the relationship between these two activities',
        'fig:taxonomy': 'These representations have different implications',
        'fig:fivecat': 'types (Fig. 4). An event records',
        'tab:datasets': 'Table II describes',
        'fig:foundation_arch': 'Figure 5 illustrates',
        'fig:heatmap': 'Fig. 6 separates them from what the twenty-two',
        'tab:evidence': 'We organize the implemented systems',
        'fig:quality': 'We distinguish five levels of validation',
        'fig:flcycle': 'In the usual cycle',
        'fig:maturity': 'orders five kinds of evidence',
    }
    pages = [' '.join(x.split()) for x in t.split('\f')]
    def nearby(k,anchor):
        return any(abs(i-pg(k))<=1 and anchor in text for i,text in enumerate(pages,1))
    ck('All 12 figure/table floats request top placement',len(re.findall(r'\\begin\{(?:figure|table)\*?\}\[!t\]',s))==12)
    ck('All 12 figures/tables are within one page of their primary discussion',all(nearby(k,a) for k,a in anchors.items()))
    # A18 is a distinct, provisional supplement; it must not change historical counts.
    with (ROOT/'audit/A18_targeted_environment_screening.csv').open(encoding='utf-8-sig', newline='') as af:
        ar=list(csv.DictReader(af))
    ck('A18 retains exactly 14 unique candidate IDs',len(ar)==14 and {x['id'] for x in ar}=={f'S{i:02}' for i in range(1,15)})
    ck('Exactly six preliminary passes; no independent review invented',{x['id'] for x in ar if x['decision_2026_12_09'].startswith('Provisionally eligible')}=={'S02','S03','S04','S07','S08','S11'} and all(x['second_reader_status'].startswith('Pending') for x in ar))
    ck('Coordinate-aware study discussed but not counted as strict eligible',next(x for x in ar if x['id']=='S05')['decision_2026_12_09'].startswith('Context') and 'multiscale Fourier features' in s and '0.8277' in s)
    ck('New references are cited and present in bibliography',all(k in keys(s) and '{'+k+',' in (ROOT/'newST.bib').read_text() for k in ['deznabi2024stress','wang2022firstgen','vazifehdan2026ms','zou2023mdd','lamichhane2023relapse','wang2026urbanstress']))
    ck('Historical database and illustrative denominators remain distinct from supplement','neither an exhaustive database search nor a verified extension of the 593 records' in s and 'six provisional records are reported separately from the original twenty-two' in s)
    eqs=['gnn','wm','selectionbudget','servicecoverage','rawrate','freshness']
    blocks=re.findall(r'\\begin\{minipage\}\{\\columnwidth\}(.*?)\\end\{minipage\}',s,re.S)
    eqblocks=[b for b in blocks if r'\begin{equation}' in b]
    ck('All six original numbered equations retained with stable labels and numbers',len(re.findall(r'\\begin\{equation\}',s))==6 and all(re.search(r'\\newlabel\{eq:'+k+r'\}\{\{'+str(i)+r'\}',aux) for i,k in enumerate(eqs,1)))
    ck('Every numbered equation is bound to a nonfloating local symbol legend',len(eqblocks)==6 and all(r'\textbf{Symbol} & \textbf{Meaning}' in b and r'\end{equation}' in b and b.index(r'\end{equation}')<b.index(r'\textbf{Symbol}') for b in eqblocks))
    eq_pages=Counter(pg('eq:'+k) for k in eqs)
    ck('All six symbol legends render on the same pages as their equations',all(len(re.findall(r'Symbol\s+Meaning',pages[i-1]))==n for i,n in eq_pages.items()))
    print(f'\n{sum(v for _,v in out)}/{len(out)} checks passed.');return 0 if all(v for _,v in out) else 1
if __name__=='__main__':sys.exit(main())
