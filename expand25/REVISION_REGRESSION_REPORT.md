# Editorial revision and regression report

## Scope
Baseline: expand25_questionmarks_fixed (the previous revised project). This revision introduces the human-environment motivation in the abstract, introduction, spatial-data discussion, application examples, future research and conclusion, without repeating it as a slogan. It distinguishes 13 studies meeting all criteria on both existing readings from 9 contextual studies; the original 22-study denominator and seven engineering complement records remain unchanged. The core-only sensitivity analysis finds 7 explicit spatial models, 5 multichannel models and 1 temporal model, with no geographic-coordinate model. Five targeted environmental and respiratory-health references were added outside the original evidence set. The original search and all audit files remain in place. No supplementary-material section was introduced.

The methodology now has five main subsections. The model discussion explains when architectural assumptions match the data. Clinical applications use task-oriented synthesis and an additional environmental-context example. Fig. 5 adds sketches of the principal predictive mechanisms; Fig. 6 uses direct textual categories; Fig. 7 adds key summary findings to its caption and retains its original audit-derived glyphs; Table III replaces abbreviated validation categories with words without changing numerical data. Tables I and II are retained unchanged in their data cells. The final chapter preserves the four future directions and answers the four research questions without RQ aliases or internal cross-references.

## Reproducible tests
Run `python tests/check_revision.py` from the project directory after compiling the manuscript. The script requires Python 3 and `pdftotext`; it checks the current source, original baseline hashes, compilation log and PDF. `tests/baseline.json` holds the protected invariants. If a future scientifically justified revision changes a protected item, review and update the baseline explicitly rather than bypassing the test.

## Results
PASS | All 114 original citation keys retained
PASS | All 69 original labels retained, no duplicate labels
PASS | Five original database search strings unchanged
PASS | Table I and II data unchanged
PASS | All 22 illustrative and 7 engineering evidence rows unchanged except validation display
PASS | Validation wording retains original classifications; no question mark placeholders
PASS | Original audit and extraction files unchanged
PASS | Original bibliography entries unchanged
PASS | Three tables and no Table IV references
PASS | Nine figures retained
PASS | No prose em dashes or TeX triple dashes
PASS | Discussion has no internal figure/table/section references or G-number aliases
PASS | Discussion contains no float environments
PASS | Limitations remains concise (at most 230 words)
PASS | Four future directions retained in order
PASS | Four RQs in introduction; conclusion has five paragraphs and no RQ aliases
PASS | Eligibility sensitivity counts (13 core: 7 spatial, 5 multichannel, 1 temporal)
PASS | No geographic-coordinate rows in either evidence set
PASS | Five targeted environmental references included separately
PASS | Compiled PDF exists and log reports successful output
PASS | No undefined citations/references or oversized floats
PASS | No horizontal overflow above inherited 1.1 pt tolerance
PASS | Final figure precedes Discussion in compiled layout
PASS | Rendered PDF contains no unresolved ?? or [?]

24/24 checks passed.

## Manual review and limitations
The revised PDF has 27 pages. The architecture illustration, evidence matrix, evidence table, and final discussion layout were inspected. The final figure is on page 22, before Discussion begins on page 23. BibTeX and LaTeX compilation succeeded; one inherited bibliography line exceeds the column width by approximately 1.02 pt. There are no unresolved references or oversized floats. The automated checks protect structural and numerical invariants; they cannot establish the accuracy of source papers, the adequacy of the literature coverage, or scientific validity of the underlying judgments. The 13-study analysis uses existing independent coding rather than a newly conducted independent review. The targeted literature expansion is not a new systematic search; new sources are contextual rather than added to the comparative denominator. Fig. 7's underlying glyph matrix is retained, rather than fully redesigned. No remote repository was modified.
