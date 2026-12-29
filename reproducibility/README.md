# Reproducibility Package — Multiscale Phenotyping for Precision Orchard Management

Run the analysis with the workbook in the parent directory. It reproduces descriptive statistics for 88 selected studies and 102 task records. The supplementary PDF describes how studies were selected and coded.

## Files

| File | Description |
|---|---|
| `../ESM_2.xlsx` | Source workbook containing `README`, `Core studies` (`n = 88`), `Task-level evidence` (`n = 102`), `Management evidence` (`n = 88`), and `Summary statistics`. Updated in R2 with seven targeted factual corrections in `Core studies` only: `G61` (`S056`: `Grape/vineyard` → `Apple; Pear; Grape/vineyard`, updating non-exclusive crop totals to Apple = 36 and Pear = 5) and six author–year suffixes synced to the final 108-reference list (`D39` `S034`: `2026a`; `D76` `S071`: `2025`; `D84` `S079`: `2025a`; `D86` `S081`: `2023b`; `D87` `S082`: `2023a`; `D89` `S084`: `2025b`). No coding classifications or task splits were altered. |
| `core_study_provenance_88.csv` | Minimal retrospective DOI-based provenance mapping linking the 88 core studies to their historical record identifiers (`Original_record_id`), reading priority (`Priority_level`), automated initial relevance tag (`Initial_decision_tag`), keyword hits (`Exclude_keyword_hits`), substantive link to the review questions, and `ESM_2.xlsx` evidence locations. Six `Year` suffixes match the updated `ESM_2.xlsx`. Contains no database abstracts, full texts, or personal file paths. |
| `boundary_case_review.csv` | Targeted R2 boundary-case check covering 17 unique records inside the historical 1,268-record pool (13 additional High-priority records + 4 supporting empirical studies cited outside the core 88) plus one separate provenance-only row (`Pica et al., 2022`, outside both 7,044 and 1,268 pools). All 10 substantively relevant field studies were verified in full text (PDF page locations recorded; 0 cross-orchard holdouts, 0 cross-year holdouts, 0 isolated sensor-guidance benefit); the remaining out-of-scope or adjacent records were assessed from metadata/abstracts (or historical full-text audit for Escolà et al., 2023). |
| `task_unit_notes.csv` | Operational definitions of a task-level evidence record and validation applicability (post-hoc documentation of existing coding), plus notes for 10 audited boundary cases (`S073`, `S080`, `S026`, `S076`, `S088`, `S018`, `S016`, `S043`, `S056`, `S003`). |
| `reproduce_synthesis.py` | Standalone Python 3 script (requires only `openpyxl` and the Python standard library; relative paths only). Reads `Harvest response` Study IDs dynamically from `ESM_2.xlsx` (`Summary statistics`) and cross-checks them against `Management evidence` `"Harvest."` records, with no hardcoded ID lists driving outputs. |
| `fig3_summary_reproduced.csv` | Reproduces study-level counts and denominators for Fig. 3 (reference types, validation status, six holdout designs, recalibration, management categories, and attribution checks). |
| `table1_stratified_synthesis.csv` | Reproduces Table 1 Panel A (primary observation platform/configuration) and Panel B (primary trait/study focus), each summing independently to 88 studies. |
| `task_level_and_paired_validation.csv` | Reproduces task-level validation counts (`n = 102`; 77 applicable tasks) and paired within-study status across all 14 dual-task studies (4 with 1 applicable task; 10 with 2 applicable tasks, of which `S011`, `S055`, `S068`, and `S088` confirmed a holdout for only one task). |
| `sensitivity_88_vs_69_include.csv` | Post-hoc descriptive sensitivity comparison between all 88 core studies and the 69 studies tagged `Include` in the initial automated screening (`19/53` vs `21/67` holdouts; `3/53` vs `3/67` cross-orchard; `27/69` vs `31/88` derived references; `8/69` vs `11/88` treatment/equipment comparisons). |
| `management_11_intersection.csv` | Intersects the 11 treatment/equipment comparison studies with biological/production responses (`9/11`, including 4 harvest outcomes read dynamically from `Summary statistics` and cross-checked against `Management evidence`: `S009`, `S050`, `S061`, `S065`) and incremental-benefit attribution (`0` Confirmed, `3` Unclear [`S009`, `S050`, `S053`], `8` Not explicitly reported). |

## Dependencies and How to Run

- Python 3.8+
- `openpyxl` (no other third-party packages required)

From inside `reproducibility/`:

```bash
python reproduce_synthesis.py
```

The script checks consistency and writes five CSV files to this directory. Run it in a fresh copy to preserve any local edits to those outputs.

## Study selection and interpretation of the published counts

1. **Historical screening sequence**: In the original screening logs, database retrieval (`WoS 3,543 + Scopus 6,862 = 10,405`) and deduplication (`7,075` → `7,044` candidates, no language restriction) came first. Automated initial keyword relevance tagging was applied to **all 7,044 candidates** (`Include = 906`, `Uncertain = 5,079`, `Exclude = 1,059`). Reading priority was then assigned across all 7,044 records (`High = 18`, `Medium = 1,250`, `Low = 5,776`). Inside the resulting `1,268`-record focused-reading pool (`18 High + 1,250 Medium`), initial tags comprised `714 Include` (`17 High`, `697 Medium`), `549 Uncertain` (`1 High`, `548 Medium`), and `5 Exclude` (`5 Medium`). Those full-pool counts come from historical screening outputs and **cannot** be independently reconstructed from the 88-row files in this folder alone.
2. **Coding and aggregation**: Primary classifications in `ESM_2.xlsx` (reference types, holdout statuses, management evidence types, `Harvest response` assignments) and the qualitative assessments in `boundary_case_review.csv` and `task_unit_notes.csv` are evidence classifications used in the review. `reproduce_synthesis.py` computes deduplicated study-level counts, crop totals, task-level totals, paired dual-task groupings, Table 1 panels, sensitivity ratios, and the 11-comparison intersection directly from those workbook columns.
3. **Exact label matching and precedence**: Multi-label `Final reference type` and `Evidence types` cells are split on `/` and matched against exact tokens; `Crop or crop group` cells are split on `;`. When aggregating validation statuses across tasks within a study or across the six holdout columns, precedence follows Method S2: `Confirmed > Unclear > Not checked > Not explicitly reported > Not applicable`. Studies/tasks coded `Not applicable` on all six holdout columns are excluded from applicable denominators (`67` of `88` studies; `77` of `102` tasks).
4. **Non-independence and provenance limits**: The 102 task-level evidence records derive from 88 studies (`74` single-record, `14` dual-record) and are not independent publications. `core_study_provenance_88.csv` represents retrospective 1-to-1 normalized-DOI matching; it does not reconstruct item-by-item historical override or exclusion rationales. The `69`-study `Include`-tag subset tests internal descriptive sensitivity only and cannot establish representativeness for the `714`, `1,268`, or `7,044` pools.
5. **Copyright and redistribution**: No database abstracts, proprietary citation exports, or copyrighted article PDFs are redistributed. Original publications can be accessed via their DOIs.
