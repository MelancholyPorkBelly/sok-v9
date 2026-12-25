# SoK on side channels in multi-tenant LLM serving

[Paper](sok_en_v9.pdf) · [Reproduction guide](README_SOURCE.md) · [Checks](final_consistency_check.md) · [Revision notes](modification_comparison.md)

The numbered bibliography contains 209 archival publications through December 15, 2026. The paper cites 144 in prose and 65 only in tables, figures or notes. Table XIV lists 13 horizon signals separately. None enters the corpus, core studies or agreement analysis.

## Reading the data

| File | Contents |
|---|---|
| [Complete coding matrix](p1_1_209_coding_matrix.csv) | 209 records with continuous bibliography numbers and stable source keys. |
| [Security evidence](p1_1_security_evidence_subset.csv) | 85 security records, comprising 39 attacks or audits, 43 defenses and three boundary benchmarks. |
| [Bibliographic metadata](reference_metadata.csv) | Verified page ranges, publication links and source PDF lengths. |
| [Label dictionary](interrater_codebook.csv) | Original labels and their mappings for six fields. |
| [Rating comparison](interrater_agreement_results.csv) | Five strata, with raw and mapped pre-adjudication statistics. |
| [Decisions](adjudication_log.csv) | 63 normalized disagreements across 39 records resolved via third-pass primary-PDF arbitration (54 Coder 1 verified, 8 Coder 2 adopted, 1 reclassified). |
| [Source review](post_adjudication_changes.csv) | All 14 post-initial-coding updates across 9 records (r173 reclassification plus 8 Coder 2 adoptions). |
| [Recall audits](recall_verification_summary.json) | Deterministic arXiv Boolean screening ([ledger](recall_audit_arxiv_queries.csv)) and 43-reference capture-recapture audit ([ledger](recall_audit_prior_sok.csv)). |
| [Secondary analyses](secondary_calibration_results.json) | Binomial intervals, conditional scenarios and nominal ROC diagnostics. |

Excluding the two NeurIPS papers pending proceedings leaves 207 publications, 83 security records and the same 11 core studies. Matched prior-only predictions were unavailable for the 2,000 MoEcho examples.

Run `python verify.py` with Python 3.10 or later. The script works on temporary copies and does not run the original experiments.

## Deployment evidence

Read [study prerequisites](study_prerequisites.csv) alongside Tables XXIV and XXV. The final set and Coder 2 each include eleven publications, with ten in common. The [sensitivity table](tier_sensitivity.csv) varies membership under one set of assumptions. [Horizon evidence](horizon_sensitivity.csv) remains outside all counts. [Outcome screening](prior_applicability.csv) concerns selected outcomes, independently of core membership. [Citation placement](citation_placement.csv) separates use in prose from display-only citations.

Supplementary materials for review: https://anonymous.4open.science/r/sok-v9-3B2A/
