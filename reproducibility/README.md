# Reproducibility Package — Multiscale Phenotyping for Precision Orchard Management

Run the analysis with the workbook in the parent directory. It reproduces descriptive statistics for 88 selected studies and 102 task records. The supplementary PDF describes how studies were selected and coded.

## Files

| File | Description |
|---|---|
| `../ESM_2.xlsx` | Evidence workbook with a data dictionary, 88 core studies, 102 task records, management evidence and summary statistics. |
| `core_study_provenance_88.csv` | DOI matches, record identifiers, reading priorities, initial relevance tags and evidence locations for the 88 studies. |
| `screening_keywords.csv` | Matched strings, weights for each stage and the number of candidate records containing each string. A weight of zero means the term does not contribute at that stage. |
| `screening_rules.csv` | Label definitions and counts for all candidates and the 88 selected studies. |
| `screening_score_profiles.csv` | Aggregated counts for each observed combination of positive and negative term counts at both stages and the presence of the substring `orchard` (1 = present, 0 = absent). |
| `reproduce_relevance_tags.py` | Python 3.8+ implementation of the reconstructed rules using the standard library. Reports the cross-tabulation of preliminary tags and reading priorities. |
| `boundary_case_review.csv` | Separate provenance notes on 17 additional records and one parameter source. These rows are outside the quantitative synthesis. |
| `task_unit_notes.csv` | Examples of task definitions, reference inputs and validation applicability. |
| `reproduce_synthesis.py` | Standalone Python 3 script (requires only `openpyxl` and the Python standard library; relative paths only). Reads `Harvest response` Study IDs dynamically from `ESM_2.xlsx` (`Summary statistics`) and cross-checks them against `Management evidence` `"Harvest."` records, with no hardcoded ID lists driving outputs. |
| `fig3_summary_reproduced.csv` | Reproduces study-level counts and denominators for Fig. 3 (reference types, validation status, six holdout designs, recalibration, management categories, and attribution checks). |
| `table1_stratified_synthesis.csv` | Reproduces Table 1 Panel A (primary observation platform/configuration) and Panel B (primary trait/study focus), each summing independently to 88 studies. |
| `task_level_and_paired_validation.csv` | Reproduces task-level validation counts (`n = 102`; 77 applicable tasks) and paired within-study status across all 14 dual-task studies (4 with 1 applicable task; 10 with 2 applicable tasks, of which `S011`, `S055`, `S068`, and `S088` confirmed a holdout for only one task). |
| `sensitivity_88_vs_69_include.csv` | Recalculates four indicators for the 69 studies initially tagged Include and compares them with the full set (Table S1, Panel C). |
| `management_11_intersection.csv` | Intersects the 11 treatment/equipment comparison studies with biological/production responses (`9/11`, including 4 harvest outcomes read dynamically from `Summary statistics` and cross-checked against `Management evidence`: `S009`, `S050`, `S061`, `S065`) and incremental-benefit attribution (`0` Confirmed, `3` Unclear [`S009`, `S050`, `S053`], `8` Not explicitly reported). |

## Dependencies and How to Run

- Python 3.8+
- `openpyxl` (no other third-party packages required)

From inside `reproducibility/`:

```bash
python reproduce_synthesis.py
```

The script checks consistency and writes five CSV files to this directory. Run it in a fresh copy to preserve any local edits to those outputs.

## Reproducing the preliminary tags and reading priorities

Run `python reproduce_relevance_tags.py` in this directory. The script uses the aggregate profiles to reproduce the counts and checks the 88-study cross-tabulation against the provenance file. The two profile columns `records` and `core_studies` count all records and the selected subset, respectively. Study selection comes from the review and is retained as observed in these profiles.

The rules were reconstructed from archived screening outputs. Applying them to the original titles and abstracts reproduced both scores and both classifications for all 7,044 records. The published profiles allow the counts to be checked without redistributing database text. The search and deduplication totals come from the original logs.

To apply the term lists to a local UTF-8 CSV with `title` and `abstract` columns, run `python reproduce_relevance_tags.py --input records.csv`. The script prints counts without writing files. Each term contributes once if it occurs anywhere in the lowercased title and abstract joined with one space. Overlapping terms count separately. Substrings may also match unrelated words, such as `pear` in `Pearson`. Each stage uses its own term weights. The reading priority score is calculated for every record regardless of its preliminary tag.

## Study selection and interpretation of the published counts

1. **Study selection.** Web of Science (3,543) and Scopus (6,862) provided 10,405 records. Deduplication reduced the set to 7,075 and then 7,044. Initial relevance tags comprised 906 Include, 5,079 Uncertain and 1,059 Exclude. The 18 high-priority and 1,250 medium-priority records comprised 714 Include, 549 Uncertain and 5 Exclude. Of the 88 studies selected for synthesis, 69 were tagged Include, 17 Uncertain and 2 Exclude (Method S1 and Table S1).
2. **Coding and aggregation**: Primary classifications in `ESM_2.xlsx` (reference types, holdout statuses, management evidence types, `Harvest response` assignments) and the qualitative assessments in `boundary_case_review.csv` and `task_unit_notes.csv` are evidence classifications used in the review. `reproduce_synthesis.py` computes deduplicated study-level counts, crop totals, task-level totals, paired dual-task groupings, Table 1 panels, sensitivity ratios, and the 11-comparison intersection directly from those workbook columns.
3. **Exact label matching and precedence**: Multi-label `Final reference type` and `Evidence types` cells are split on `/` and matched against exact tokens; `Crop or crop group` cells are split on `;`. When aggregating validation statuses across tasks within a study or across the six holdout columns, precedence follows Method S2: `Confirmed > Unclear > Not checked > Not explicitly reported > Not applicable`. Studies/tasks coded `Not applicable` on all six holdout columns are excluded from applicable denominators (`67` of `88` studies; `77` of `102` tasks).
4. **Units of analysis.** The 102 tasks come from 74 studies with one task and 14 with two. The sensitivity analysis compares the selected set with its 69 studies initially tagged Include. Both estimates concern this sample.
5. **Copyright and redistribution**: No database abstracts, proprietary citation exports, or copyrighted article PDFs are redistributed. Original publications can be accessed via their DOIs.
