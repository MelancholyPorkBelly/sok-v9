# Reproducing the paper

The December 15, 2026 cutoff yields 209 archival publications, with 144 in prose and 65 only in tables, figures or notes. All 13 horizon signals have separate unnumbered entries in Table XIV. The distribution excludes copyrighted source papers.

## Verify and rebuild

1. Run `python verify.py` in this directory with Python 3.10 or later, without optimization. The standard-library check regenerates derived files in a temporary directory, compares saved outputs, checks manuscript counts, and checks the local document links.
2. Run `tectonic -X compile sok_en_v9.tex --keep-logs --keep-intermediates`. The two figures and generated table sources are supplied. To regenerate the optional deployment diagram, run `python draw_deployment.py` with ReportLab and its bundled Vera fonts.
3. With pypdf and pdfplumber installed, run `python verify_pdf.py sok_en_v9.pdf` on the rebuilt document. To check a separately named release PDF, pass its path instead. The PDF test targets this 30-page edition. Inspect the rendered pages alongside the checks.

## Records and references

The canonical table is [p1_1_master_coded_taxonomy.csv](p1_1_master_coded_taxonomy.csv). Its 209 rows and the 85 security records printed in Tables XVIII–XXI share the same schema. Run `python generate_appendices.py` to produce the full matrix, the subset, its compatibility copy and the four printed tables. The subset contains attacks or audits, defenses and the boundary benchmarks r146, r149 and r152. A blank secondary flag means unassessed.

Use `manuscript_ref` for the current bibliography index and `cite_key` to join versions. Entries 1–26 map to r1–r26, 27–62 to r28–r63, 63–207 to r65–r209, and 208–209 to r211–r212. No source record has key r64. SparSEEty (r27) and Cachemir (r210) remain outside the numbered corpus. Historical source identifiers and the original rating files retain their original numbering. Horizon rows in the observation and defense ledgers have an empty `ref_no`.

[Corpus metadata](corpus.csv), the [acceptance ledger](p1_1_acceptance_ledger.csv) and [reference metadata](reference_metadata.csv) document publication status. The same pagination rule applies to ICLR and MLSys. Use verified volume or publisher pages when available. Otherwise keep the proceedings link and leave the page range blank. A local PDF length is separate from a volume page range. The [topic tags](p1_1_topic_tags.csv) yield 248 overlapping assignments for Table I.

## Independent ratings and secondary analyses

Coder 1 and the independent second coder rated the same records using a shared codebook. Run `python interrater_agreement.py` to join the 210 and 211 provenance rows to the 209 archival keys. The original and final security and audit groups use the same pre-adjudication labels. There were 63 normalized disagreements across 39 records. Independent third-pass arbitration against the full-text primary PDFs verified Coder 1's label in 54 cases, adopted Coder 2's label in eight cases, and reclassified r173 across all six fields.

The [input digests](rating_inputs.json) identify the rating files, codebook and decision logs used for this edition. They ignore the UTF-8 BOM and line-ending conventions. The two rating tables and prose counts use `agreement_rows.tex`, `disagreement_rows.tex` and `agreement_summary.tex`. A constant margin is flagged and an undefined kappa is shown as NA.

Run `python secondary_calibration.py` for the quantitative summaries. Table XII contains six exact binomial intervals. Table XXII uses reconstructed MoEcho counts and four conditional scenarios, without matched prior-only predictions. Table XXIII uses ten AUCs from a published figure. The original probe order is unavailable. The checks do not rerun experiments.

## Interpreting the additional tables

Run `python sensitivity.py` to regenerate the two tables in Appendix C and the supporting CSV files. The deployment prerequisites and selected outcome descriptions in the script are analytical judgments. The script joins records by stable key and recomputes counts without changing a rating or the canonical matrix. A study can cover multiple mechanisms. Repeated mechanisms are not independent observations of risk.

- [Study prerequisites](study_prerequisites.csv) use 1 for compatible, 0 for missing and ? for unresolved. The same rule applies to all sets. For [29], direct access to KV tensors is unspecified at tiers 1–3 and excluded under the stated assumptions at tiers 4–5. The latter tiers assume protected plaintext memory or a trusted host. See [29], Sec. III-A, PDF p. 3.
- [Membership sensitivity](tier_sensitivity.csv) counts compatible rows alone and then with unresolved rows. These are scenario ranges. Coder 2 did not independently rate all tier assignments. The separate 6/11 scenario assumes additional host visibility for [5] and [12].
- [Counterfactual merges](counterfactual_merges.csv) gives the exact pre-adjudication label pairs for the 160 agreements introduced by normalization. The single hardware pair is pooled for agreement only.
- [Outcome screening](prior_applicability.csv) selects a representative endpoint from the paper's objective and the recorded task. The last column locates the abstract in the copy reviewed, including any cover page. A candidate permits a meaningful prediction comparison. Outside covers outcomes such as service configuration or channel throughput. Unresolved covers ambiguous or mixed units. This post hoc screen does not replace the original ratings or imply that a suitable estimator is available. The reporting status comes from the original coded record.
- [Horizon evidence](horizon_sensitivity.csv) records a qualitative reading of 13 public records. Table XIV uses the same rows. Each is checked by `reviewer_issue_audit.py`. No costs or exposures are pooled across incompatible settings.
- [Included venues](included_venues.csv) summarizes the retained publications by venue and bibliographic year. While early exploratory exclusion logs were not archived, `python recall_verification.py` verifies two deterministic post-hoc recall audits ([recall_audit_arxiv_queries.csv](recall_audit_arxiv_queries.csv) and [recall_audit_prior_sok.csv](recall_audit_prior_sok.csv)), reported in Section II-A and Appendix C.
- [Citation placement](citation_placement.csv) is regenerated by `python citation_audit.py`. The categories track location only. All 85 security papers and 59 contextual papers appear in prose. The remaining 65 contextual entries appear in displays or notes only.

### Bibliographic evidence

The original publication pages support [PMLR 202](https://proceedings.mlr.press/v202/leviathan23a.html), [PMLR 267](https://proceedings.mlr.press/v267/gu25b.html) and [LNCS 11561](https://link.springer.com/chapter/10.1007/978-3-030-25540-4_8). The two COLM papers have OpenReview links and the arXiv identifiers printed on the conference PDFs. The [HS3 program](https://hs3-workshop.github.io/2026.html), NDSS record and four MLSys 2025 pages identify the papers. Unverified proceedings pagination and DOIs are left blank. The bibliographic records separate local PDF lengths from printed page ranges.
