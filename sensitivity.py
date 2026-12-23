"""Study-level evidence, membership sensitivity and endpoint screening.
The undisturbed input ratings select sets of records. Tier assignments below
are analytical judgments held fixed across sets, not additional coder ratings.
"""
import csv
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent
def read(stem):
    with (ROOT/(stem+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def save(stem, columns, data):
    with (ROOT/(stem+'.csv')).open('w', encoding='utf-8', newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(columns)
        w.writerows(data)

m={r['cite_key']:r for r in read('p1_1_master_coded_taxonomy')}
a={r['cite_key']:r for r in read('first_coder_ratings') if r['cite_key'] in m}
b={r['source_key']:r for r in read('p1_1_second_coder_raw_211') if r['source_key'] in m}
assert len(m)==209 and m.keys()==a.keys()==b.keys()
ref=lambda k: int(m[k]['manuscript_ref'])
core=lambda group: {k for k,r in group.items() if r['scope_class'].startswith('Core LLM')}
final,first,second=map(core,(m,a,b))
both=final & second
assert final==first=={k for k,r in m.items() if r['core_llm_indirect']=='yes'}
assert final-second=={'r13'} and second-final=={'r30'} and len(both)==10
assert not [r for r in read('interrater_disagreements') if r['source_key'] in final and r['field_key']=='observer_tier']
# Labels describe the evidence synthesized here. They are not mutually exclusive.
# A "1" requires an original observation compatible with the tier. A "0"
# indicates a missing prerequisite. Direct access in [29] is unresolved at
# tiers 1-3 and is excluded by the confidentiality/trust model at tiers 4-5.
evidence={
 'r4': ('Response lengths','Observable encrypted stream','11111'),
 'r5': ('Expert activity','Co-residency on CPU or GPU','11100'),
 'r8': ('Prefix reuse','Cross-user prefix state','10000'),
 'r9': ('Prefix reuse (audit)','Cross-user prefix state','10000'),
 'r10':('Response lengths','Observable encrypted stream','11111'),
 'r11':('CPU tokenization','Untrusted host with the reported visibility','11110'),
 'r12':('Embedding access','Shared read-only CPU pages','11100'),
 'r13':('Accelerator sharing','Two MIG instances on the same GPU','11000'),
 'r30':('Direct KV access','Readable KV tensors beyond timing alone','???00'),
 'r42':('Agent egress','Observable outbound traffic','11111'),
 'r63':('Prefix and semantic reuse','Cross-user cache state','10000'),
 'r65':('Prefix and semantic reuse','Cross-user cache state','10000')}
assert set(evidence)==final|second
tiers=['Tier '+str(i) for i in range(1,6)]
study_rows=[]
tex=[]
for k in sorted(evidence,key=ref):
    topic,need,mask=evidence[k]
    assert m[k]['observer_tier']==b[k]['observer_tier']
    member='Both' if k in both else 'Final only' if k in final else 'Coder 2 only'
    study_rows.append([ref(k),k,member,topic,m[k]['observer_tier'],need,*mask])
    tex.append(' & '.join([str(ref(k)),member,topic,m[k]['observer_tier'],need,*mask])+r'\\')
save('study_prerequisites',['manuscript_ref','cite_key','core_membership','mechanism','observer','required_condition',*tiers],study_rows)
(ROOT/'study_rows.tex').write_text('\n'.join(tex)+'\n',encoding='utf8')
summary=[]
tex=[]
for name,group in [('Final',final),('Coder 2',second),('Intersection',both)]:
    cells=[]
    for j in range(5):
        mask=Counter(evidence[k][2][j] for k in group)
        lo=mask['1']
        hi=lo+mask['?']
        summary.append([name, len(group),j+1,lo,hi,mask['?']])
        cells.append(str(lo) if lo==hi else f'{lo}--{hi}')
    tex.append(' & '.join([name,str(len(group)),*cells])+r'\\')
assert [r[3] for r in summary[:5]]==[11,7,6,4,3]
assert [r[3] for r in summary[5:10]]==[10,6,6,4,3]
assert [r[4] for r in summary[5:10]]==[11,7,7,4,3]
save('tier_sensitivity',['membership','n','tier','compatible','including_unresolved','unresolved'],summary)
(ROOT/'tier_rows.tex').write_text('\n'.join(tex)+'\n',encoding='utf8')
# Count dictionaries on pairs, retaining the original hardware distinction.
d={x['raw_label']:x['normalized_label'] for x in read('interrater_codebook') if x['field']=='counterfactual_verdict'}
pairs=Counter((a[k]['counterfactual_verdict'],b[k]['counterfactual_verdict']) for k in m)
merged=[(x,y,d[x],n) for (x,y),n in pairs.items() if x!=y and d[x]==d[y]]
assert sorted(v[-1] for v in merged)==[1,7,43,109]
save('counterfactual_merges',['coder_1','coder_2','normalized','n'],sorted(merged))
venues=Counter((r['venue_std'],r['year']) for r in read('corpus'))
save('included_venues',['venue','bibliographic_year','included_count'],[(v.replace(r'\&','&'),y,n) for (v,y),n in sorted(venues.items())])
assert sum(venues.values())==209
print('Core membership and five tiers reproduced. Counterfactual label pairs merged:',sum(r[-1] for r in merged))


# Post hoc check of a selected outcome per study. The category does not
# replace any source label or establish eligibility for all tasks in a paper.
endpoints={
 'candidate':{
  4:'Response reconstruction',5:'Illness classification',8:'Prompt recovery',
  10:'Response reconstruction',11:'Question recovery',12:'Text reconstruction',
  13:'Output length',29:'Prompt reconstruction from exposed state',
  30:'Prompt inference',31:'State inversion to input text',38:'System identification',
  39:'Architecture reconstruction',40:'Application identification',
  41:'Prompt or trait prediction',62:'Prefix recovery',63:'Input recovery',
  77:'Cached prompt recovery',146:'Page identification',161:'Network architecture recovery',
  162:'Website identification',163:'Application identification',165:'Phrase identification',
  167:'Voice activity classification',169:'Traffic classification',
  170:'Website classification',171:'Website classification',172:'Website classification'},
 'outside':{
  9:'Service-level exposure audit',34:'Poisoning success',35:'Integrity violation',
  36:'Behavior manipulation',164:'Channel throughput and error rate',
  173:'Time discrimination precision'},
 'unresolved':{
  32:'Model protection and utility',33:'Model parameter recovery',37:'Mixed extraction and manipulation',
  80:'Multiple cache threats',166:'Multiple web application outcomes',168:'Transport leakage quantification'}}
screen=[]
for group,items in endpoints.items():
    for i,endpoint in items.items():
        k=next(x for x in m if ref(x)==i)
        status=m[k]['prior_baseline_status']
        assert status.startswith(('No matched','Uniform random prior'))
        abstract_page = 2 if i in {4,10,12,13,31,32,36,41,77,146,161,167,168,169,170} else 1
        screen.append([i,k,endpoint,group,status,abstract_page])
assert len(screen)==39 and {r[1] for r in screen}=={k for k,r in m.items() if r['role_in_sok']=='attack/audit'}
assert [len(x) for x in endpoints.values()]==[27,6,6]
assert {r[1] for r in screen if r[1] in final and r[3]=='outside'}=={'r9'}
save('prior_applicability',['manuscript_ref','cite_key','selected_outcome','screen','original_prior_status','abstract_pdf_page'],sorted(screen))
print('Selected outcomes: candidate 27, outside 6, unresolved 6.')
