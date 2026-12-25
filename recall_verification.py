"""Deterministic verification of post-hoc corpus recall audits (Appendix C)."""
from __future__ import annotations
import csv
import json
import math
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def cp95(k: int, n: int) -> list[float]:
    def quantile(a: int, target: float) -> float:
        logs = [math.log(math.comb(n, j)) for j in range(a + 1)]
        lo, hi = 0.0, 1.0
        for _ in range(58):
            p = (lo + hi) / 2.0
            lp, lq = math.log(p), math.log1p(-p)
            cdf = math.fsum(math.exp(c + j * lp + (n - j) * lq) for j, c in enumerate(logs))
            if cdf > target:
                lo = p
            else:
                hi = p
        return (lo + hi) / 2.0

    return [quantile(k - 1, 0.975) if k else 0.0, quantile(k, 0.025) if k < n else 1.0]


def read_csv(name: str) -> list[dict[str, str]]:
    with (ROOT / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def main() -> None:
    corpus = {r['cite_key']: r for r in read_csv('corpus.csv')}
    horizon_tex = (ROOT / 'horizon_signals.tex').read_text(encoding='utf-8')
    horizon_ids = set(re.findall(r'(?:arXiv:\d{4}\.\d+|IACR ePrint \d+/\d+)', horizon_tex))

    arxiv_rows = read_csv('recall_audit_arxiv_queries.csv')
    assert len(arxiv_rows) == 57 and len({r['arxiv_id'] for r in arxiv_rows}) == 57
    ac = Counter(r['disposition'] for r in arxiv_rows)
    assert ac == {
        'included_archival': 7,
        'tracked_horizon': 6,
        'excluded_non_archival': 17,
        'excluded_out_of_scope': 27,
    }, ac
    arxiv_keys = set()
    for r in arxiv_rows:
        if r['disposition'] == 'included_archival':
            m = re.search(r'\b(r\d+)\b', r['detail'])
            assert m and m.group(1) in corpus
            arxiv_keys.add(m.group(1))
        elif r['disposition'] == 'tracked_horizon':
            assert ('arXiv:' + r['arxiv_id']) in horizon_ids

    sok_rows = read_csv('recall_audit_prior_sok.csv')
    assert len(sok_rows) == 43
    assert {r['prior_ref_id'] for r in sok_rows} == {f'S{i:02d}' for i in range(1, 44)}
    sc = Counter(r['disposition'] for r in sok_rows)
    assert sc == {
        'included_archival': 18,
        'excluded_missing_fulltext': 1,
        'tracked_horizon': 8,
        'excluded_non_archival': 5,
        'excluded_out_of_scope': 11,
    }, sc
    sok_keys = set()
    sok_sc_keys = set()
    for r in sok_rows:
        if r['disposition'] == 'included_archival':
            assert r['matched_key'] in corpus, r
            sok_keys.add(r['matched_key'])
            if r['stratum'] == 'peer_reviewed_llm_sc':
                sok_sc_keys.add(r['matched_key'])
        elif r['disposition'] == 'tracked_horizon':
            assert r['matched_key'] in horizon_ids, r

    assert len(sok_sc_keys) == 12
    assert arxiv_keys <= sok_keys
    pooled_retained = len(sok_keys | arxiv_keys)
    pooled_eligible = pooled_retained + 1  # +1 for GhostWriter (missing verifiable PDF)
    assert (pooled_retained, pooled_eligible) == (18, 19)

    summary = {
        'arxiv_boolean_audit': {
            'queries': 4,
            'window': '2022-01-01 to 2026-12-15',
            'in_window_hits': 79,
            'deduplicated_candidates': 57,
            'eligible_main_track_archival': 7,
            'retained_in_corpus': 7,
            'recall_rate': 1.0,
            'cp95': [round(x, 4) for x in cp95(7, 7)],
            'tracked_in_horizon': 6,
            'excluded_non_archival': 17,
            'excluded_out_of_scope': 27,
        },
        'prior_sok_capture_recapture': {
            'source': 'Smahi and Muhlberg (HS3 2026) [20]',
            'total_references': 43,
            'eligible_archival_in_scope': 19,
            'retained_in_corpus': 18,
            'recall_all_in_scope': round(18 / 19, 4),
            'cp95_all_in_scope': [round(x, 4) for x in cp95(18, 19)],
            'peer_reviewed_llm_sc_retained': 12,
            'peer_reviewed_llm_sc_with_pdf': 12,
            'cp95_with_pdf': [round(x, 4) for x in cp95(12, 12)],
            'excluded_missing_fulltext': 1,
            'tracked_in_horizon': 8,
            'excluded_non_archival': 5,
            'excluded_out_of_scope': 11,
        },
        'pooled_eligible_archival': {
            'retained': pooled_retained,
            'eligible_total': pooled_eligible,
            'recall': round(pooled_retained / pooled_eligible, 4),
            'cp95': [round(x, 4) for x in cp95(pooled_retained, pooled_eligible)],
        },
    }
    (ROOT / 'recall_verification_summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print('Recall audit verified: arXiv 7/7 (100.0%), prior-SoK 18/19 (94.7%, 12/12 with verifiable PDF).')


if __name__ == '__main__':
    main()
