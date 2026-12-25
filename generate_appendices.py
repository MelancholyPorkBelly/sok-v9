from __future__ import annotations
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
CANONICAL = BASE / 'p1_1_master_coded_taxonomy.csv'
BRIDGE_OUT = BASE / 'en_master_taxonomy.tex'
SUBSET_OUT = BASE / 'p1_1_security_evidence_subset.csv'
MATRIX_OUT = BASE / 'p1_1_209_coding_matrix.csv'
ARCHIVAL_N = 209

REQUIRED = ['manuscript_ref', 'cite_key', 'role_in_sok', 'variation_source',
            'observer_tier', 'counterfactual_verdict', 'attribution_status',
            'prior_baseline_status']
def tex(s: object) -> str:
    s = '' if s is None else str(s)
    if s == '--':
        return '---'
    for a, b in [('&', r'\&'), ('%', r'\%'), ('#', r'\#'), ('_', r'\_'),
                 ('{', r'\{'), ('}', r'\}'), ('^', r'\textasciicircum{}')]:
        s = s.replace(a, b)
    s = s.replace('; ', ';\\newline ')
    s = s.replace('/', r'/\allowbreak ')
    s = s.replace('-', r'-\allowbreak ')
    return s

SHORT_TITLES = {
    'r4': 'What Was Your Prompt?', 'r5': 'MoEcho',
    'r8': 'I Know What You Asked', 'r9': 'Auditing Prompt Caching',
    'r10': 'From Length to Content', 'r11': 'TDXRay',
    'r12': 'I Know What You Said', 'r13': 'Behind Bars',
    'r14': 'Cache Partitioning', 'r15': 'CacheSolidarity',
    'r16': 'NetShaper', 'r17': 'Pacer',
    'r30': 'Shadow in the Cache', 'r31': 'Prompt Inference Attack',
    'r32': 'Depth Gives a False Sense of Privacy', 'r33': 'Game of Arrows',
    'r34': 'Shuffling Defense', 'r35': 'Semantic Cache Poisoning',
    'r36': 'Key Collision Attack', 'r37': 'HijackKV',
    'r38': 'Architectural Backdoors', 'r39': 'Inference-System Fingerprinting',
    'r40': 'GPU Electromagnetic Snooping', 'r41': 'NVBleed',
    'r42': 'Network-Level Prompt and Trait Leakage', 'r63': 'Early Bird',
    'r65': 'InputSnatch', 'r79': 'Approximate Cache Attacks',
    'r80': 'MeanCache', 'r81': 'vCache', 'r82': 'Cache Me, Catch You',
    'r83': 'LaCache', 'r146': 'Timing Channels in Adaptive NNs',
    'r147': 'Distributed Multi-Exit Privacy', 'r148': 'Invalidate+Compare',
    'r149': 'GPU Cache Eviction Hints', 'r151': 'TEE Neural-Network Ciphertexts',
    'r152': 'Confidential LLM Inference', 'r153': 'Graviton',
    'r154': 'ACAI', 'r156': 'Confidential Cloud LLM Inference',
    'r163': 'TIMESLICE-SANDWICH', 'r164': 'Virtual-GPU TLB Attacks',
    'r165': 'Spy in the GPU-box', 'r166': 'Leaky Buddies',
    'r167': 'Encrypted VoIP Phrase Leakage', 'r168': 'Web-App Side Channels',
    'r169': 'Voice-Assistant Fingerprinting', 'r170': 'Athena',
    'r171': 'Traffic Fingerprinting', 'r172': 'Robust WF Representation',
    'r173': 'Critical Evaluation of WF', 'r174': 'Website-Fingerprinting Assumptions', 'r175': 'TCP Timestamp Timing',
    'r176': 'PlanetServe', 'r178': 'Time Protection', 'r179': 'Cloud CPU Isolation',
    'r180': 'TimeCache', 'r181': 'DAWG', 'r182': 'Chunked-Cache',
    'r183': 'HybCache', 'r184': 'Composable Cachelets',
    'r185': 'LLC Cache-Coloring Defense', 'r186': 'Düppel',
    'r187': 'DAGguise', 'r188': 'GPUGuard', 'r189': 'Embedding Side-Channel Protection',
    'r190': 'Traffic Morphing', 'r193': 'Efficient WF Defense',
    'r194': 'Walkie-Talkie', 'r195': 'Surakav', 'r196': 'RegulaTor',
    'r197': 'Zero-Delay WF Defense', 'r198': 'Application-Layer WF Defense',
    'r199': 'QCSD', 'r200': 'Constrained Object Padding',
    'r201': 'TEE Stream Side-Channel Mitigation', 'r202': 'Predictive Timing Mitigation',
    'r203': 'Quantitative Timing Mitigation', 'r204': 'FRUGAL',
    'r205': 'SMASH', 'r206': 'BumbleBee', 'r207': 'Nimbus',
    'r208': 'Hybrid CKKS/MPC Inference', 'r209': 'MPCache',
}

with CANONICAL.open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f))
if len(rows) != ARCHIVAL_N:
    raise SystemExit(f'canonical row count is {len(rows)}, expected {ARCHIVAL_N}')
if [int(r['manuscript_ref']) for r in rows] != list(range(1, ARCHIVAL_N + 1)):
    raise SystemExit('manuscript_ref must follow bibliography order')
missing = [f for f in REQUIRED if f not in rows[0]]
if missing:
    raise SystemExit(f'missing required fields: {missing}')
blank = [(r['manuscript_ref'], f) for r in rows for f in REQUIRED if not str(r.get(f, '')).strip()]
if blank:
    raise SystemExit(f'blank required values: {blank[:5]}')


boundary = {'r146','r149','r152'}
security = [r for r in rows if r['role_in_sok'] in ('attack/audit','defense') or r['cite_key'] in boundary]
assert len(security)==85 and {r['cite_key'] for r in security}==set(SHORT_TITLES)
for name, data in [(MATRIX_OUT.name,rows), (SUBSET_OUT.name,security),
                   ('p1_1_master_taxonomy_attack_defense.csv',security)]:
    with (BASE/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(data)
scopes={'Core LLM-Serving Indirect Side Channel':'Core',
        'Adjacent LLM Security Threat':'Adjacent','Transferred Non-LLM Primitive':'Transfer',
        'Defense / mitigation context':'Defense','Benchmark / evaluation context':'Benchmark'}
sources={'state reuse/cache':'C','scheduling/input-dependent execution':'E',
         'hardware/isolation':'H','network/delivery':'N','cryptographic/private inference':'P'}
verdict={'Requires Shared Host / Dedicated Accelerator':'Host',
         'Requires Cross-Tenant State or Batch Sharing':'State',
         'Survives Dedicated Physical Host':'Persists','Requires Shared Accelerator':'GPU',
         'Requires Shared Host or Accelerator':'Host/GPU','Deployment-Dependent':'Depends',
         'Not applicable (defense evaluation)':'--','Not assessed (benchmark/metric)':'--'}
attribution={'Content recovery reported; open-population user attribution untested':'Recovery',
    'Content recovery reported; user attribution requires separate evidence':'Recovery',
    'Illness-class inference from expert-load traces; no whole-response recovery or concurrent-user attribution established':'Class',
    'Cross-session trait inference requires supplied session linkage; shared-gateway attribution untested':'Link',
    'Not established in source record':'Unclear','Not applicable (defense study)':'--',
    'Not applicable (benchmark/metric)':'--'}
titles={'r32':'Depth and Privacy','r39':'Inference-System Fingerprinting',
        'r42':'Prompt and Trait Leakage','r146':'Timing in Adaptive NNs','r156':'Confidential Cloud Inference',
        'r174':'WF Assumptions Revisited','r189':'Embedding Protection','r198':'Application-Layer WF Defense',
        'r201':'TEE Stream Mitigation','r203':'Quantitative Timing Control'}
parts=[]
cuts=[0,21,42,63,len(security)]
for i,(a,b) in enumerate(zip(cuts,cuts[1:]),1):
    if i==3:
        parts.append(r'\clearpage')
    parts.append(r"""\begin{apptable}
\caption{Security evidence, rows %d--%d of %d. The index follows the bibliography.}
\label{tab:master-taxonomy-%d}
\fontsize{8}{9.25}\selectfont\setlength{\tabcolsep}{2.6pt}\renewcommand{\arraystretch}{1.12}
\begin{tabularx}{\linewidth}{@{}rYL{.100\linewidth}c@{\hspace{8pt}}L{.073\linewidth}L{.097\linewidth}L{.10\linewidth}L{.092\linewidth}L{.055\linewidth}@{}}
\toprule
\thdr{Index} & \thdr{Study} & \thdr{Scope} & \thdr{Tags} & \thdr{Source} & \thdr{Observer} & \thdr{Verdict} & \thdr{Attribution} & \thdr{Prior}\\
\midrule"""%(a+1,b,len(security),i))
    for j,r in enumerate(security[a:b]):
        if j and j%6==0: parts.append(r'\addlinespace[2pt]')
        k=r['cite_key']
        tags=''.join(tag for tag,col in [('A','includes_attack_audit'),('D','includes_defense')] if r[col]=='true') or '--'
        variation='+'.join(sources[v.strip()] for v in r['variation_source'].split(';'))
        prior='Uniform' if r['prior_baseline_status'].startswith('Uniform') else 'None' if r['prior_baseline_status'].startswith('No matched') else '--'
        vals=[r['manuscript_ref'], titles.get(k,SHORT_TITLES[k]),scopes[r['scope_class']],tags,variation,
              r['observer_tier'],verdict[r['counterfactual_verdict']],attribution[r['attribution_status']],prior]
        parts.append(' & '.join(tex(v) for v in vals)+r'\\')
    parts.append(r"""\bottomrule
\end{tabularx}
\end{apptable}""")
    if i%2==0:
        parts.append(r"""\par\smallskip\footnotesize\noindent
\textbf{Reading the bridge.} Core, adjacent, and transfer are primary attack/audit scopes. A and D flag documented audit and defense contributions. C, E, H, N, and P denote cache, execution, hardware, network, and private inference. State requires shared state or batching. Host and GPU denote required co-residency. Persists means the path can survive tenant removal. Recovery and Class indicate content or class inference without established user attribution. Link requires supplied linkage. Unclear means attribution is unestablished. None means no matched prior. Uniform denotes the $1/116$ reference. A dash marks an unassessed or inapplicable field.\par\normalsize""")
BRIDGE_OUT.write_text('\n'.join(parts)+'\n',encoding='utf-8')
print(f'Generated {len(rows)} records, {len(security)} security rows, 4 bridge tables')

