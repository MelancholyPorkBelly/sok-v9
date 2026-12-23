from __future__ import annotations
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
BODY_FILES = ['en123.tex', 'en45.tex', 'en67.tex', 'en810.tex', 'en_evidence.tex', 'en_defenses.tex', 'appendix_sensitivity.tex']
HORIZON_IDENTIFIERS = [
    'arXiv:2411.01076',
    'arXiv:2410.17175',
    'arXiv:2410.22884',
    'arXiv:2412.15431',
    'arXiv:2511.03675',
    'IACR ePrint 2025/167',
    'arXiv:2608.02995',
    'arXiv:2508.08438',
    'arXiv:2608.20732',
    'arXiv:2602.11470',
    'arXiv:2605.23640', 'arXiv:2611.27596', 'arXiv:2611.20291',
]


def display_intervals(text: str):
    """Return all table/figure environments, including captions and notes."""
    intervals = []
    for env in ('table', 'figure', 'apptable'):
        for match in re.finditer(r'\\begin\{' + env + r'\*?\}', text):
            end = text.find(r'\end{' + env, match.end())
            if end >= 0:
                intervals.append((match.start(), end + len(r'\end{' + env)))
    return intervals


def citation_spans(text: str):
    for match in re.finditer(r'\\cite\{([^}]+)\}', text):
        yield match.start(), [x.strip() for x in match.group(1).split(',')]


all_keys = set()
substantive_keys = set()
for name in BODY_FILES:
    text = (ROOT / name).read_text(encoding='utf-8')
    intervals = display_intervals(text)
    for start, keys in citation_spans(text):
        in_display = any(a <= start <= b for a, b in intervals)
        for key in keys:
            all_keys.add(key)
            if not in_display:
                substantive_keys.add(key)

horizon_text = (ROOT / 'horizon_signals.tex').read_text(encoding='utf-8')
missing_horizon = [identifier for identifier in HORIZON_IDENTIFIERS if identifier not in horizon_text]
assert not missing_horizon, f'missing horizon identifiers: {missing_horizon}'
assert '\\cite{r27}' not in ''.join((ROOT / name).read_text(encoding='utf-8') for name in BODY_FILES)
assert '\\bibitem{r27}' not in (ROOT / 'references.tex').read_text(encoding='utf-8')

refs=(ROOT / 'references.tex').read_text(encoding='utf-8')
ordered=re.findall(r'\\bibitem\{(r\d+)\}',refs)
assert ordered==[f'r{i}' for i in range(1,213) if i not in (27,64,210)]
assert re.findall(r'@\w+\{(r\d+),',(ROOT/'references.bib').read_text(encoding='utf-8'))==ordered
assert not re.search(r'https://[^}]*?\s',refs)
assert set(ordered)==all_keys, set(ordered)^all_keys
assert all('https://' in line for line in refs.split(r'\bibitem')[1:])
display_only = all_keys - substantive_keys
print('counts:',len(all_keys),len(substantive_keys),len(display_only))
assert len(all_keys) == 209, len(all_keys)
assert len(substantive_keys) == 144, len(substantive_keys)
assert len(display_only) == 65, len(display_only)
print(f'all cited bibliography keys = {len(all_keys)}')
print(f'horizon signals tracked separately = {len(HORIZON_IDENTIFIERS)}')
print(f'substantive-prose archival keys = {len(substantive_keys)}')
print(f'display-only archival keys = {len(display_only)}')
print('r27 and r210 have no numbered citation.')
print('counting rule = citations inside tables/figures/notes are display-only; all others are substantive prose')


import csv
with (ROOT/'corpus.csv').open(encoding='utf-8-sig', newline='') as f:
    corpus = list(csv.DictReader(f))
assert ordered == [r['cite_key'] for r in corpus]
assert not {'r27','r210'} & all_keys
assert 'Cachemir' not in refs + (ROOT/'references.bib').read_text(encoding='utf-8')
assert 'Cachemir' not in (ROOT/'en_defenses.tex').read_text(encoding='utf-8')
assert len(set(HORIZON_IDENTIFIERS)) == 13
assert all(horizon_text.count(s)==1 for s in HORIZON_IDENTIFIERS)
assert {s for s in re.findall(r'(?:arXiv:\d{4}\.\d+|IACR ePrint \d+/\d+)',horizon_text)}==set(HORIZON_IDENTIFIERS)
for s in HORIZON_IDENTIFIERS:
    url = ('https://arxiv.org/abs/' if s.startswith('arXiv:') else 'https://eprint.iacr.org/')+s.split(':')[-1].split()[-1]
    assert r'\href{'+url+'}{'+s+'}' in horizon_text
intro=(ROOT/'en123.tex').read_text(encoding='utf-8')
appendix=(ROOT/'en810.tex').read_text(encoding='utf-8')
assert f'we cite {len(substantive_keys)} in substantive prose and {len(display_only)} only in tables, figures, or notes.' in intro.lower()
assert f'{len(corpus)} archival records and {len(all_keys)} numbered references. Of these, {len(substantive_keys)} appear in prose and {len(display_only)} only in displays or notes.' in appendix
assert 'We track 13 horizon signals' in intro and 'All 13 horizon signals' in appendix

with (ROOT/'p1_1_security_evidence_subset.csv').open(encoding='utf-8-sig',newline='') as f:
    security={r['cite_key'] for r in csv.DictReader(f)}
assert len(security)==85 and security<=substantive_keys,security-substantive_keys
assert len(substantive_keys-security)==59
assert re.search(r'All 85\b[^.]*\bappear in prose\b', intro)

# Membership in prose is a placement measure. It does not grade depth.
with (ROOT/'citation_placement.csv').open('w',encoding='utf-8',newline='') as stream:
    w=csv.writer(stream,lineterminator='\n')
    w.writerow(['manuscript_ref','cite_key','security_subset','placement'])
    for i,k in enumerate(ordered,1):
        w.writerow([i,k,'yes' if k in security else 'no','prose' if k in substantive_keys else 'display or note only'])
