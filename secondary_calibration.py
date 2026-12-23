from __future__ import annotations
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def wilson_ci(successes: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    p = successes / n
    d = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / d
    half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / d
    return center - half, center + half


def hanley_mcneil_se(auc: float, n1: int, n2: int) -> float:
    q1 = auc / (2.0 - auc)
    q2 = (2.0 * auc * auc) / (1.0 + auc)
    return math.sqrt((auc * (1.0 - auc) + (n1 - 1) * (q1 - auc * auc)
                     + (n2 - 1) * (q2 - auc * auc)) / (n1 * n2))


def pang_rows() -> list[dict[str, object]]:
    values = [
        ('Llama-2-70B', 1, 0.488), ('Llama-2-70B', 2, 0.464),
        ('Llama-2-70B', 4, 0.365), ('Llama-2-70B', 8, 0.499),
        ('Llama-2-70B', 16, 0.432), ('Llama-2-13B', 1, 0.391),
        ('Llama-2-13B', 2, 0.504), ('Llama-2-13B', 4, 0.455),
        ('Llama-2-13B', 8, 0.546), ('Llama-2-13B', 16, 0.491),
    ]
    null_se = math.sqrt(2001 / 12000000)
    out = []
    for model, tokens, raw_auc in values:
        auc_sym = max(raw_auc, 1.0 - raw_auc)
        # The confidence interval is for the raw signed AUC.  The folded
        # AUC_sym is retained for the magnitude/null test only, so its CI is
        # not reported and cannot cross the raw-AUC parameterization.
        se = hanley_mcneil_se(raw_auc, 1000, 1000)
        z = abs(auc_sym - 0.5) / null_se
        adjusted = min(1.0,10*math.erfc(z/math.sqrt(2)))
        se_ci = 1.959963984540054 * se
        out.append({
            'model': model,
            'shared_tokens': tokens,
            'raw_auc': raw_auc,
            'symmetric_auc': round(auc_sym, 3),
            'hanley_mcneil_ci95_raw_auc': [round(max(0.0, raw_auc - se_ci), 3),
                                           round(min(1.0, raw_auc + se_ci), 3)],
            'null_se': null_se,
            'adjusted_p': adjusted,
            'abs_z_null': round(z, 2),
            'bonferroni_significant': adjusted < 0.05,
        })
    return out


def moecho_rows() -> list[dict[str, object]]:
    rows = []
    for condition, rate in [('Unstructured', 0.565), ('Templated', 0.999)]:
        n = 2000
        correct = round(rate*n)
        m1 = correct / n
        lo, hi = wilson_ci(correct, n)
        shifted = (lo - 1 / 116, hi - 1 / 116)
        for m0 in (0.25, 0.50):
            rows.append({
                'condition': condition,
                'n': n,
                'correct': correct,
                'count_basis': 'reconstructed from rounded rate',
                'm1': m1,
                'raw_wilson_ci_m1': [lo, hi],
                'conditional_m0': m0,
                'delta_m': m1 - m0,
                'uniform_shifted_interval': shifted,
                'matched_prior_only_available': False,
            })
    return rows


def write_summary(rows: list[dict[str, object]]) -> None:
    fields = ['condition', 'n', 'correct', 'm1', 'raw_wilson_ci_m1',
              'conditional_m0', 'delta_m', 'uniform_shifted_interval',
              'status']
    with (ROOT / 'p1_2_calculation_summary.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for row in rows:
            w.writerow({
                'condition': row['condition'], 'n': row['n'], 'correct': row['correct'],
                'm1': f"{100*row['m1']:.1f}%",
                'raw_wilson_ci_m1': f"[{100*row['raw_wilson_ci_m1'][0]:.2f}%, {100*row['raw_wilson_ci_m1'][1]:.2f}%]",
                'conditional_m0': f"{100*row['conditional_m0']:.1f}%",
                'delta_m': f"{100*row['delta_m']:.1f} pp",
                'uniform_shifted_interval': f"[{100*row['uniform_shifted_interval'][0]:.2f}%, {100*row['uniform_shifted_interval'][1]:.2f}%]",
                'status': 'Reconstructed count; conditional bound; no matched prior-only prediction',
            })



def cp95(k, n):
    """Invert binomial tails by bisection. The finite sum uses log probabilities."""
    def quantile(a, target):
        logs = [math.log(math.comb(n,j)) for j in range(a+1)]
        lo, hi = 0., 1.
        for _ in range(58):
            p = (lo+hi)/2
            lp, lq = math.log(p), math.log1p(-p)
            cdf = math.fsum(math.exp(c+j*lp+(n-j)*lq) for j,c in enumerate(logs))
            if cdf > target:
                lo = p
            else:
                hi = p
        return (lo+hi)/2
    return [quantile(k-1,.975) if k else 0., quantile(k,.025) if k<n else 1.]

def cp_rows():
    return [dict(source_key=key, successes=k, n=n, rate=k/n, cp95=cp95(k,n))
            for key,k,n in [('r9',7,17),('r8',56,180),('r11',287,500),('r11',316,500),
                            ('r38',269,663),('r38',269,630)]]

if __name__ == '__main__':
    moecho = moecho_rows()
    pang = pang_rows()
    write_summary(moecho)
    payload = {
        'Clopper_Pearson': cp_rows(),
        'MoEcho': moecho,
        'Pang_Figure3_isolated_curves': pang,
        'Pang_bonferroni_significant_count': sum(r['bonferroni_significant'] for r in pang),
        'assumptions': {
            'MoEcho': 'm1 is reported to one decimal percent; counts reconstructed as round(n*m1), m0 is conditional sensitivity input, and no matched prior-only predictions are available for the same 2,000 traces.',
            'Pang': 'AUC values are transcribed from Figure 3(b),(d), n1=n2=1000, null SE 0.012913, Hanley-McNeil intervals for raw signed AUC, folded AUC_sym used only for magnitude/null testing, Bonferroni critical |z|=2.807.',
        },
    }
    (ROOT / 'secondary_calibration_results.json').write_text(json.dumps(payload, indent=2), encoding='utf-8')
    print('wrote p1_2_calculation_summary.csv and secondary_calibration_results.json')
