"""Check displayed numbers against freshly calculated tables."""
import csv, json, re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def text(f):
    return (ROOT/f).read_text(encoding='utf-8-sig')
def load(f):
    with (ROOT/f).open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))
body=text('en810.tex')
intro=text('en123.tex')
refs=text('references.tex').split(r'\bibitem')
refs_text=text('references.tex')
ref_by_key={k:entry for k,entry in re.findall(r'\\bibitem\{(r\d+)\}(.*?)(?=\\bibitem\{|\\end\{thebibliography\})',refs_text,re.S)}
bridge=text('en_master_taxonomy.tex')
assert 'en_full_corpus' not in body and bridge.count(r'\label{tab:master-taxonomy-')==4
assert r'\thdr{Key}' not in bridge and not re.search(r'\br\d+\b',bridge)
assert re.findall(r'^(\d+) & ',bridge,re.M)==[r['manuscript_ref'] for r in load('p1_1_security_evidence_subset.csv')]
assert 'r64' not in body.split(r'\onecolumn')[0]
assert 'single author without independent' not in intro+body
assert r'Guardian~\cite{r161}' in body and 'Guardian: Safe GPU Sharing' in text('references.tex')
assert '4/11' in body and '6/11' in body and '3/11' in body and 'Evidence status' in body
assert 'prior-only' in body and 'block bootstrap' in body and 'variance-inflation sensitivity assumption' not in body
assert 'Supplementary Verification Summary' in body and 'Scope / Domain' in text('en_defenses.tex')
assert '1-d' in text('en67.tex') and 'MCP' in text('en67.tex') and 'Pang' not in intro.split(r'\end{abstract}')[0]
assert 'hs3-workshop.github.io/2026-papers/hs3-2026-smahi-llm-sc.pdf' in refs[20]
assert 'arXiv:2412.15431' in text('en45.tex') and 'acceptance status was not publicly verifiable' in intro
assert 'fig2_deployment_architecture.pdf' in body and (ROOT/'fig2_deployment_architecture.pdf').is_file()
for r in load('reference_metadata.csv'):
    i=int(r['manuscript_ref'])
    ref=ref_by_key[r['cite_key']]
    if r['pages']:
        assert r['pages'].replace('–','--') in ref, (i,r['pages'])
    else:
        assert 'https://' in ref or 'arXiv:' in ref
        if r['page_basis'].startswith('Accepted'):
            assert 'accepted for' in ref and 'arXiv:' in ref
    if r['doi']:
        assert r['doi'] in ref, (i,r['doi'])
data=json.loads(text('secondary_calibration_results.json'))
main=body.split(r'\label{tab:calibration}')[1].split(r'\end{table*}')[0]
def compact(s):
    return s.replace(' ','').replace(r'\%', '%').replace('{,}',',')
cp=[l for l in main.splitlines() if l.startswith('Exact Clopper')]
assert len(cp)==4 and len(data['Clopper_Pearson'])==6
for d in data['Clopper_Pearson']:
    line=next(l for l in cp if d['source_key']+'}' in l)
    lo,hi=d['cp95']
    assert f"{d['successes']}/{d['n']}" in line
    assert f"{100*d['rate']:.1f}%" in compact(line)
    assert f'[{100*lo:.1f}%,{100*hi:.1f}%]' in compact(line)
mo=[l for l in body.splitlines() if l.startswith(('Unstructured &','Templated &'))]
assert len(mo)==len(data['MoEcho'])==4
for line,d in zip(mo,data['MoEcho']):
    assert not d['matched_prior_only_available']
    lo,hi=d['raw_wilson_ci_m1']
    low,high=d['uniform_shifted_interval']
    for token in [d['condition'], f"{d['correct']:,}/{d['n']:,}",f"{100*d['m1']:.1f}%",
                  f'[{100*lo:.2f}%,{100*hi:.2f}%]', f'[{100*low:.2f},{100*high:.2f}]',
                  f"{100*d['conditional_m0']:.0f}%",f"{100*d['delta_m']:.1f}"]:
        assert token in compact(line),token
    example=next(l for l in main.splitlines() if d['condition'].lower()+' (' in l)
    for token in [f"{100*d['delta_m']:.1f}",f'[{100*low:.2f},{100*high:.2f}]',f"{100*(d['m1']-1/116):.2f}"]:
        assert token in compact(example),token
roc=[l for l in body.splitlines() if l.startswith('Llama-2-')]
assert len(roc)==len(data['Pang_Figure3_isolated_curves'])==10
assert data['Pang_bonferroni_significant_count']==5
for line,d in zip(roc,data['Pang_Figure3_isolated_curves']):
    cells=line.split(' & ')
    lo,hi=d['hanley_mcneil_ci95_raw_auc']
    assert cells[:6]==[d['model'],str(d['shared_tokens']),f"{d['raw_auc']:.3f}",
            f"{d['symmetric_auc']:.3f}",f'[{lo:.3f},{hi:.3f}]',f"{d['abs_z_null']:.2f}"]
    p=d['adjusted_p']
    assert (p<.05)==('not significant' not in cells[-1])
    if p<1e-15:
        coefficient, exponent = f'{p:.2e}'.split('e')
        assert coefficient+r'\times10^{'+str(int(exponent))+'}' in cells[-1]
    elif p<1e-5:
        assert 1.35e-6<=p<1.45e-6 and r'1.4\times10^{-6}' in cells[-1]
    else:
        assert (f'{p:.4f}' if p<.01 else f'{p:.3f}') in cells[-1]
    if d['abs_z_null'] in (10.45,8.44):
        assert f'[{lo:.3f},{hi:.3f}]' in main and cells[5] in main
print('Matched bibliography links and pagination, 85 bridge IDs, 6 binomial intervals, 4 sensitivity scenarios and 10 ROC diagnostics.')


# Bind the release to the original ratings, allowing Git's newline conversions.
import hashlib
from collections import Counter
for name,digest in json.loads(text('rating_inputs.json')).items():
    assert hashlib.sha256(text(name).encode('utf-8')).hexdigest()==digest, 'Changed rating input: '+name
data=json.loads(text('interrater_agreement_results.json'))
assert (data['archival'],data['normalized_disagreements'],data['records_with_disagreements'])==(209,63,39)
assert '63 field-level disagreements remained across 39 records' in intro
assert '54 cases' in intro and 'eight cases' in intro and '54 cases' in body
assert '7/7 (100.0\\%' in body and '18/19 (94.7\\%' in body
assert '63 mapped disagreements' in body and '125 normalized disagreements' not in body
assert r'\disagreementrows' in body and r'\agreementrows' in body
assert r'\input{agreement_summary}' in text('style_en.tex')
assert r'from \cfrawrate{} (\cfrawmatches{}/209) to \cfmappedrate{} (\cfmappedmatches{}/209)' in body
pairs=[r for r in data['results'] if r['stratum']=='All']
assert len(pairs)==6
rows=[]
for r in pairs:
    raw=r['n']-r['raw']['matches']
    mapped=r['n']-r['normalized']['matches']
    rows.append([r['field'],raw,raw-mapped,mapped])
rows.append(['Total',*[sum(x[i] for x in rows) for i in (1,2,3)]])
actual=[line[:-2].split(' & ') for line in text('disagreement_rows.tex').splitlines() if line.endswith(r'\\')]
assert actual==[list(map(str,x)) for x in rows]
assert rows[2]==['Counterfactual verdict',165,160,5] and rows[-1]==['Total',268,205,63]
assert pairs[2]['raw']['matches']==44 and pairs[2]['normalized']['matches']==204
assert '21.0\\%' not in body and '21.1\\%' in text('agreement_summary.tex')
assert all(x in text('agreement_summary.tex') for x in ['{44}', '{204}', '97.6\\%'])
assert '21.1 & $0.202$ & $0.152$' in text('agreement_rows.tex')
assert '97.6 & $0.962$ & $0.974$' in text('agreement_rows.tex')
# Check the materialized counts in Table I, including the year footnote.
papers=load('corpus.csv')
years=Counter(max(2021,int(r['year'])) for r in papers)
table=intro.split(r'\label{tab:corpus}')[1].split(r'\end{table}')[0]
assert '2027 (APPT 2026, LNCS vol.~16693)' in table
yearrows=dict(re.findall(r'&(\d{4}(?:--\d{4})?)&(\d+)\\\\',table.replace("2027 (APPT 2026, LNCS vol.~16693)", "2027")))
assert yearrows=={('2008--2021' if year==2021 else str(year)):str(n) for year,n in years.items()}
assert [r['cite_key'] for r in papers if r['year']=='2027']==['r65']
assert r'The sole 2027 entry is the LNCS volume for the 2026 APPT symposium~\cite{r65}.' in table
assert 'one accepted paper' not in table
kinds=Counter((p['type_en'],p['status_en']) for p in papers)
groups=[kinds['Conference paper','Published'],kinds['Journal article','Published'],
        kinds['Conference paper','Accepted'],kinds['Workshop paper','Workshop program and paper']]
blocks=table.split(r'\midrule')
assert list(map(int,re.findall(r'&(\d+)\\\\',blocks[2])))==groups
community=Counter(p['community'] for p in papers)
assert list(map(int,re.findall(r'&(\d+)\\\\',blocks[3])))==[community[k] for k in ('Systems & Architecture','Security & Privacy','ML & NLP','Networking & Web')]
topics=Counter(s.strip() for p in load('p1_1_topic_tags.csv') for s in p['domain_topics'].split(';'))
for category,count in topics.items():
    assert '&'+category+'&'+str(count)+r'\\' in table
assert sum(topics.values())==248 and '248 assignments' in table and '248 domain labels' in intro
for i,poster in [(38,'153664'),(81,'152812')]:
    assert ('poster~'+poster) in intro and ('neurips.cc/virtual/2026/poster/'+poster) in refs[i]
for i,r in enumerate(papers,1):
    assert refs[i].startswith('{'+r['cite_key']+'}')
assert 'Cuadron~Lafuente' in refs[79] and 'Cuadron Lafuente, Alejandro' in text('references.bib')
assert '1085--1104' in refs[131] and '1085--1104' in text('references.bib')
assert '10.18653/2026.emnlp-main.585' in refs[139] and '25540-4_8' in refs[201]
assert 'S-LoRA' in refs[102] and 'dLoRA' in refs[103] and 'Official program' in refs[20]
assert 'CacheQL' in refs[208] and 'Cherubin' in refs[209] and len(refs)==210
assert 'December 15, 2026' in intro.split(r'\end{abstract}')[0]
assert 'December 15, 2026' in body.split(r'\label{tab:deployment-matrix}')[1].split(r'\end{table*}')[0]
assert r'$56.5\%-25.0\%=31.5$' in body and r'$m_0\ge q$, then $\Delta m\le m_1-q$.' in body
for file in ('README_SOURCE.md','README.md','final_consistency_check.md','modification_comparison.md'):
    doc=text(file)
    for phrase in ('209 archival','85 security','13 horizon','144 in prose','65 only','63 normalized disagreements','39 records') if file.startswith('README') else ():
        assert phrase in doc,(file,phrase)
    for obsolete in ('210_coding_matrix','nine horizon','210 archival','44 defenses','86 security','three pending','250 assignments','125 normalized','219 normalized'):
        assert obsolete not in doc, (file,obsolete)
    for link in re.findall(r'\]\(([^)]+)\)',doc):
        if not link.startswith(('https:', 'http:', '#')) and not link.endswith(('.pdf','.zip')):
            assert (ROOT/link).is_file(),(file,link)
print('Verified Table I, both agreement tables and prose, citation membership, the original rating inputs and release documents.')

extra=text('appendix_sensitivity.tex')
assert not re.search(r'11 (?:core )?(?:serving )?paths|11 paths|core paths',intro+body+extra+text('horizon_signals.tex'),re.I)
assert '11 core studies' in intro and 'Horizon sensitivity' in body
assert '0 of 39' in body and '27 candidate' in body and 'six unresolved' in body
assert '21 observer disagreements' in extra and 'membership only' in extra
assert '109 concerned' in body and '43 concerned' in body and 'seven concerned' in body
for i,series,volume in ((6,'PMLR','202'),(9,'PMLR','267'),(201,'LNCS','11561')):
    assert f'{series}, vol.~{volume}' in refs[i]
    assert load('reference_metadata.csv')[i-1]['volume']==load('corpus.csv')[i-1]['volume']==volume
    entry=text('references.bib').split('{'+papers[i-1]['cite_key']+',')[1].split('\n}')[0]
    assert 'volume = {'+volume+'}' in entry and 'series = {'+series+'}' in entry
for f in ['en810.tex','en_defenses.tex']:
    assert '128-token prompt, varies with batch size' in text(f)
assert r'Table~\ref{tab:field-definitions}, Panel B' in body and r'Table~\ref{tab:disagreement-distribution}, Panel B' in body
assert 'Physical EM' in intro and 'EM is a physical reference' in body
assert len(load('horizon_sensitivity.csv'))==13
for r in load('horizon_sensitivity.csv'):
    for v in r.values():
        assert v.replace('–','--') in text('horizon_signals.tex'),v
assert '4/11' in body and '3/11' in body
for n,cell in enumerate(['11/11','7/11','6/11','4/11','3/11'],1):
    tier=next(l for l in body.splitlines() if l.startswith(str(n)+'. ') and ' & ' in l)
    assert tier.split(' & ')[2]==cell
print('Verified five deployment counts, sensitivity disclosures, bibliographic series and all 13 horizon rows.')
