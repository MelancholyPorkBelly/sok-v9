"""Data and citation consistency checks for the paper.

The historical variable ``second`` and the filename
``p1_1_second_coder_raw_211.csv`` refer to the independent second coder.
"""
from __future__ import annotations
from collections import Counter
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent

def read_csv(name: str) -> list[dict[str, str]]:
    with (ROOT / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

master = read_csv('p1_1_master_coded_taxonomy.csv')
matrix = read_csv('p1_1_209_coding_matrix.csv')
subset = read_csv('p1_1_security_evidence_subset.csv')
summary = read_csv('p1_2_calculation_summary.csv')
# Historical filename: raw ratings from the independent second coder.
second = read_csv('p1_1_second_coder_raw_211.csv')
agreement = read_csv('interrater_agreement_results.csv')
required = {'manuscript_ref','cite_key','variation_source','observer_tier',
            'counterfactual_verdict','attribution_status','prior_baseline_status','role_in_sok'}
assert len(master) == len(matrix) == 209
assert len(subset) == 85
assert set(master[0]) >= required
assert set(matrix[0]) == set(master[0])
assert set(subset[0]) == set(master[0])
assert len({r['manuscript_ref'] for r in master}) == 209
assert len({r['cite_key'] for r in master}) == 209
assert all(all(str(r.get(k,'')).strip() for k in required) for r in master)
assert [int(r['manuscript_ref']) for r in master] == list(range(1,210))
assert [int(r['manuscript_ref']) for r in matrix] == list(range(1,210))
assert len(set(r['manuscript_ref'] for r in subset)) == 85
by_key = {r['cite_key']:r for r in master}
assert 'r210' not in by_key and 'r27' not in by_key and 'r64' not in by_key
assert by_key['r8']['attribution_status'] == 'Content recovery reported; open-population user attribution untested'
assert by_key['r42']['attribution_status'] == 'Cross-session trait inference requires supplied session linkage; shared-gateway attribution untested'
assert by_key['r152']['role_in_sok'] == 'benchmark/evaluation'
assert by_key['r152']['attribution_status'] == 'Not applicable (benchmark/metric)'
assert by_key['r173']['role_in_sok'] == by_key['r174']['role_in_sok'] == 'attack/audit'
assert by_key['r173']['transferred_non_llm'] == 'yes'
assert r'\thdr{Attribution}' in (ROOT/'en_master_taxonomy.tex').read_text(encoding='utf-8')
roles = Counter(r['role_in_sok'] for r in subset)
assert roles == Counter({'attack/audit':39,'defense':43,'benchmark/evaluation':3}), roles
assert {'r146','r149','r152'} <= {r['cite_key'] for r in subset if r['role_in_sok']=='benchmark/evaluation'}
source_keys = [r['cite_key'] for r in master]
assert source_keys[:26] == [f'r{i}' for i in range(1,27)]
assert source_keys[26:62] == [f'r{i}' for i in range(28,64)]
assert source_keys[62:] == [f'r{i}' for i in list(range(65,210))+[211,212]]
assert len(second)==211 and len({r['source_key'] for r in second})==211
assert {'r27','r210'} <= {r['source_key'] for r in second}
assert len(agreement)==30
assert {r['field'] for r in agreement} == {'Role','Scope class','Counterfactual verdict','Attribution status','Prior-baseline status','Observer tier'}
assert len(summary)==4 and {'condition','n','correct','m1','raw_wilson_ci_m1','conditional_m0','delta_m','uniform_shifted_interval','status'} <= set(summary[0])
assert matrix == master
assert subset == [r for r in master if r['role_in_sok'] in {'attack/audit','defense'} or r['cite_key'] in {'r146','r149','r152'}]
assert subset == read_csv('p1_1_master_taxonomy_attack_defense.csv')
assert Counter(r['role_in_sok'] for r in master)=={'attack/audit':39,'defense':43,'mechanism/performance':110,'benchmark/evaluation':11,'survey/SoK':6}
for flag in ('includes_attack_audit','includes_defense'):
    assert all(r[flag] in {'true','false',''} for r in master)
assert {r['cite_key'] for r in master if r['includes_defense']==r['includes_attack_audit']=='true'} == {'r30','r82','r147'}
assert all(r['includes_attack_audit']=='true' for r in master if r['role_in_sok']=='attack/audit')
assert all(r['includes_defense']=='true' for r in master if r['role_in_sok']=='defense')
corpus=read_csv('corpus.csv'); meta=read_csv('reference_metadata.csv'); tags=read_csv('p1_1_topic_tags.csv'); ledger=read_csv('p1_1_acceptance_ledger.csv')
assert len(ledger)==len(corpus)==len(meta)==len(tags)==209
for a,t,c,m,entry in zip(master,tags,corpus,meta,ledger):
    assert all(a[f]==t[f] for f in ('evidence_role','includes_defense','includes_attack_audit','scope_class','cite_key','manuscript_ref'))
    assert a['title']==c['title']==t['title']==entry['title']
    assert entry['permanent_url'] in {c['record_url'],a['permanent_url']}, a['cite_key']
    assert entry['v6_original_ref']==a['cite_key'][1:]
    assert a['cite_key']=='r'+c['v6_original_ref']
    assert a['cite_key']==m['cite_key']==c['cite_key']
    assert a['manuscript_ref']==c['ref_no']==m['manuscript_ref']==entry['manuscript_ref']
    assert t['matrix_id']==a['library_id']==c['library_no']==entry['library_id']
    assert all(m[f]==c[f] for f in ('pages','doi','record_url'))
    assert int(t['topic_count'])==len(t['domain_topics'].split(';'))
assert Counter(v.strip() for t in tags for v in t['domain_topics'].split(';')) == {
    'Scheduling and input-dependent execution':86,'State reuse and caching':60,
    'Hardware and isolation boundaries':44,'Network and streaming delivery':33,
    'Methodology and cross-cutting scope':19,'Cryptographic and private inference':6}
assert Counter(r['community'] for r in corpus)=={'Systems & Architecture':76,'Security & Privacy':71,'ML & NLP':56,'Networking & Web':6}
assert Counter(max(2021,int(r['year'])) for r in corpus)=={2021:26,2022:10,2023:12,2024:54,2025:45,2026:61,2027:1}
assert Counter(r['status_en'] for r in corpus)=={'Published':206,'Accepted':2,'Workshop program and paper':1}
pending={r['cite_key'] for r in corpus if r['status_en']=='Accepted'}; assert pending=={'r39','r83'}
for keep,n,nb,na,nd,adj in [(True,209,85,39,43,11),(False,207,83,38,42,10)]:
    view=[r for r in master if keep or r['cite_key'] not in pending]
    evidence=[r for r in subset if keep or r['cite_key'] not in pending]
    assert (len(view),len(evidence))==(n,nb)
    assert Counter(r['role_in_sok'] for r in evidence)=={'attack/audit':na,'defense':nd,'benchmark/evaluation':3}
    assert [sum(r[f]=='yes' for r in view) for f in ['core_llm_indirect','adjacent_llm_threat','transferred_non_llm']]==[11,adj,17]
    core={r['cite_key'] for r in view if r['core_llm_indirect']=='yes'}
    assert core=={'r4','r5','r8','r9','r10','r11','r12','r13','r42','r63','r65'}
    cache={k for k in core if by_key[k]['counterfactual_verdict'].startswith('Requires Cross-Tenant')}
    assert cache=={'r8','r9','r63','r65'}
    tier2=core-cache; tier3=tier2-{'r13'}
    tier4={k for k in tier3 if by_key[k]['observer_tier'] in ('A3','A4')}; tier5={k for k in tier4 if by_key[k]['observer_tier']=='A4'}
    assert tier3-tier4=={'r5','r12'} and tier5=={'r4','r10','r42'}
    assert list(map(len,[core,tier2,tier3,tier4,tier5]))==[11,7,6,4,3]
for r in read_csv('observations.csv')+read_csv('defense_evidence.csv'):
    if r['cite_key'] in {'r27','r210'}:
        assert r['population']=='horizon' and not r['ref_no']
    else:
        assert r['population']=='archival' and by_key[r['cite_key']]['manuscript_ref']==r['ref_no']
assert second == read_csv('p1_1_second_coder_raw.csv')
first_all={r['cite_key']:r for r in read_csv('first_coder_ratings.csv')}
first={k:v for k,v in first_all.items() if k in by_key}
assert set(first)==set(by_key)
assert len(read_csv('interrater_codebook.csv'))==52
assert Counter(int(r['n']) for r in agreement)=={n:6 for n in [209,84,38,85,39]}
diff=read_csv('interrater_disagreements.csv'); log=read_csv('adjudication_log.csv')
assert len(diff)==len(log)==63 and len(set(r['source_key'] for r in diff))==39
log_by_key={(l['source_key'],l['field']):l for l in log}
c1_verified = c2_adopted = reclassified = 0
for d in diff:
    l=log_by_key[(d['source_key'],d['field'])]
    assert all(d[k]==l[k] for k in d if k!='field_key')
    assert 'pending' not in l['evidence_locator'].lower(), l
    assert l['final_adjudicated_label']==by_key[l['source_key']][d['field_key']], l
    if l['source_key']=='r173' and d['field']=='Attribution status':
        reclassified += 1
    elif l['final_adjudicated_label']==l['coder_2_label']:
        c2_adopted += 1
    else:
        assert l['final_adjudicated_label']==first[l['source_key']][d['field_key']], l
        c1_verified += 1
assert (c1_verified, c2_adopted, reclassified) == (54, 8, 1), (c1_verified, c2_adopted, reclassified)
changes={(r['source_key'],r['field']):(r['original'],r['revised']) for r in read_csv('post_adjudication_changes.csv')}
assert changes=={(k,f):(r[f],by_key[k][f]) for k,r in first.items() for f in r if r[f]!=by_key[k][f]}
assert {k for k,f in changes}=={'r52','r97','r102','r113','r120','r146','r162','r166','r173'} and len(changes)==14
print('Corpus 209, security 85, audits 39, defenses 43, core 11, adjacent 11, transferred 17')
print('Ratings 210 x 211, 209 paired. 63 arbitrated fields on 39 records (54 C1, 8 C2, 1 reclassified).')





