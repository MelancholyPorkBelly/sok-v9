"""Pre-adjudication agreement between Coder 1 and the independent second coder.

The historical filenames first_coder_ratings.csv and
p1_1_second_coder_raw_211.csv and the CSV columns coder_1_label/coder_2_label
are retained for reproducibility. They refer to Coder 1 and the independent
second coder, respectively.
"""
from __future__ import annotations
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIRST_PATH = ROOT / 'first_coder_ratings.csv'
# Historical filename for raw ratings from the independent second coder.
SECOND_PATH = ROOT / 'p1_1_second_coder_raw_211.csv'
CODEBOOK_PATH = ROOT / 'interrater_codebook.csv'
RESULTS_CSV = ROOT / 'interrater_agreement_results.csv'
RESULTS_JSON = ROOT / 'interrater_agreement_results.json'
DIFF_CSV = ROOT / 'interrater_disagreements.csv'

FIELDS = {
    'Role': 'role_in_sok',
    'Scope class': 'scope_class',
    'Counterfactual verdict': 'counterfactual_verdict',
    'Attribution status': 'attribution_status',
    'Prior-baseline status': 'prior_baseline_status',
    'Observer tier': 'observer_tier',
}
EXCLUDED_FROM_ARCHIVAL = {'r27', 'r210'}

def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def load_codebook(path: Path) -> dict[tuple[str, str], str]:
    with path.open(encoding='utf-8-sig', newline='') as f:
        return {(r['field'], r['raw_label']): r['normalized_label'] for r in csv.DictReader(f)}

def metrics(a, b):
    n = len(a)
    assert n == len(b) and n > 0
    ca, cb = Counter(a), Counter(b)
    eq = sum(x == y for x, y in zip(a, b))
    po = eq / n
    expected = sum(v * cb[k] for k, v in ca.items())
    pe = expected / (n*n)
    denominator = n*n - expected
    kappa = (n*eq-expected)/denominator if denominator else None
    pooled = Counter(a+b)
    probs = {k:v/(2*n) for k,v in pooled.items()}
    # Gwet's AC1 nominal expected agreement, robust to prevalence imbalance.
    ac1_pe = sum(p*(1-p) for p in probs.values()) / max(1, len(probs)-1)
    ac1 = (po-ac1_pe)/(1-ac1_pe) if ac1_pe < 1 else None
    # PABAK is included in machine-readable outputs as a second prevalence-robust check.
    pabak = 2*po-1
    return dict(matches=eq, agreement=po, expected=pe, kappa=kappa,
                ac1_expected=ac1_pe, ac1=ac1, pabak=pabak,
                categories_a=len(ca), categories_b=len(cb),
                constant_margin=min(len(ca), len(cb)) == 1,
                margins_a=ca, margins_b=cb)

def indexed(path: Path, key: str) -> dict[str, dict[str, str]]:
    records = read_csv(path)
    by_key = {r[key]: r for r in records}
    assert len(records) == len(by_key)
    return by_key

def export(path, data):
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=data[0].keys())
        w.writeheader(); w.writerows(data)

first_all = indexed(FIRST_PATH, 'cite_key')
second_all = indexed(SECOND_PATH, 'source_key')
final = indexed(ROOT/'p1_1_master_coded_taxonomy.csv', 'cite_key')
archival_keys = sorted(final)
archival_set = set(archival_keys)
assert len(archival_keys) == 209
assert set(first_all) - archival_set == {'r210'}
assert set(second_all) - archival_set == {'r27','r210'}
first = {k:first_all[k] for k in archival_keys}
second = {k:second_all[k] for k in archival_keys}
assert set(first) == set(final) == set(second)
codebook = load_codebook(CODEBOOK_PATH)
assert all((f, r[k][f]) in codebook for f in FIELDS.values() for k in archival_keys for r in (first, second))

def subsets(data):
    attacks = [k for k in data if data[k]['role_in_sok']=='attack/audit']
    security = [k for k in data if k in attacks or data[k]['role_in_sok']=='defense'
                or k in {'r146','r149','r152'}]
    return security, attacks
before, attacks = subsets(first)
after, revised = subsets(final)
assert set(after)-set(before)==set(revised)-set(attacks)=={'r173'}
groups = {'All': list(first), 'Original security': before, 'Original audits': attacks,
          'Final security': after, 'Final audits': revised}
assert list(map(len,groups.values())) == [209,84,38,85,39]
results, differences, flat = [], [], []
for name, keys in groups.items():
    for display, f in FIELDS.items():
        a, b = [[r[k][f] for k in keys] for r in (first,second)]
        na, nb = [[codebook[f,x] for x in col] for col in (a,b)]
        raw, norm = metrics(a,b), metrics(na,nb)
        item = dict(stratum=name, field=display, field_key=f, n=len(keys))
        results.append(dict(**item, raw=raw, normalized=norm))
        flat.append(dict(**item, **{p+'_'+k:v for p,out in [('raw',raw),('normalized',norm)]
                                    for k,v in out.items() if not k.startswith('margins')}))
        if name=='All':
            for k,x,y,nx,ny in zip(keys,a,b,na,nb):
                if nx!=ny:
                    differences.append(dict(source_key=k,field=display,field_key=f,
                        coder_1_label=x,coder_2_label=y,normalized_coder_1_label=nx,
                        normalized_coder_2_label=ny))
export(RESULTS_CSV, flat)
export(DIFF_CSV, differences)
summary=dict(archival=209, excluded=['r27','r210'], normalized_disagreements=len(differences),
             records_with_disagreements=len({d['source_key'] for d in differences}),
             results=results)
RESULTS_JSON.write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')

# Both agreement tables and their prose share the same pre-adjudication results.
def fmt(m):
    k = 'NA' if m['kappa'] is None else f"{m['kappa']:.3f}"
    a = 'NA' if m['ac1'] is None else f"{m['ac1']:.3f}"
    if m['constant_margin'] and k!='NA': k += r'^{*}'
    return [f"{100*m['agreement']:.1f}", '$'+k+'$', '$'+a+'$']

lines, counts = [], []
totals = [0, 0, 0]
for i, display in enumerate(FIELDS):
    vals = [r for r in results if r['field'] == display]
    if i: lines.append(r'\addlinespace[2pt]')
    for mode in ('raw', 'normalized'):
        cells = [display if mode == 'raw' else '', 'Raw' if mode == 'raw' else 'Mapped']
        for v in vals:
            cells.extend(fmt(v[mode]))
        lines.append(' & '.join(cells)+r'\\')
    v = vals[0]
    assert v['stratum'] == 'All'
    raw_diff = v['n'] - v['raw']['matches']
    remaining = v['n'] - v['normalized']['matches']
    row = [raw_diff, raw_diff-remaining, remaining]
    totals = [x+y for x,y in zip(totals, row)]
    counts.append(' & '.join([display, *map(str,row)])+r'\\')
    if v['field_key'] == 'counterfactual_verdict':
        counter = v

assert totals[2] == len(differences)
counts.extend([r'\midrule', 'Total & '+' & '.join(map(str,totals))+r'\\'])
macros = []
for key, mode in [('raw','raw'), ('mapped','normalized')]:
    m = counter[mode]
    macros.append(r'\newcommand{\cf'+key+'rate}{'+f"{100*m['agreement']:.1f}"+r'\%}')
    macros.append(r'\newcommand{\cf'+key+'matches}{'+str(m['matches'])+'}')
for name, rows in [('agreement_rows.tex',lines), ('disagreement_rows.tex',counts),
                   ('agreement_summary.tex',macros)]:
    (ROOT/name).write_text('\n'.join(rows)+'\n',encoding='utf-8')
print('Pre-adjudication comparison (raw, removed, remaining):', totals,
      'across',summary['records_with_disagreements'],'records with mapped differences.')
