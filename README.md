# Multiscale phenotyping for precision orchard management

This repository accompanies the review manuscript:

> **Multiscale phenotyping for precision orchard management: A review of trait measurement, model validation, and field outcomes**  
> Wenjie Li, Wenhuan Liu, Huibin Li, Qian Chen, Jiali Li, Pengnan Xiao, Yanyan Ma, Yongqiang Zheng, Hongen Liu, Jianping Qian*  
> Submitted to *International Journal of Applied Earth Observation and Geoinformation*

## Repository contents

| Path | Description |
| --- | --- |
| [`ESM_2.xlsx`](ESM_2.xlsx) | Evidence workbook covering **88 empirical orchard studies** and **102 task-level evidence records** across five worksheets (`README`, `Core studies`, `Task-level evidence`, `Management evidence`, and `Summary statistics`). |
| [`ESM_1.pdf`](ESM_1.pdf) | Searchable Supplementary Material containing full database search strings (`Method S1`), evidence extraction and classification rules (`Method S2`), supplementary figures (`Figs. S1–S3`), and supplementary tables (`Tables S1–S4`). |
| [`reproducibility/`](reproducibility/) | Self-contained reproducibility package (`reproduce_synthesis.py`, provenance/boundary-case/task-unit CSVs, five reproduced output CSVs, and detailed [`reproducibility/README.md`](reproducibility/README.md)). |

## Quick reproduction

Requirements: Python 3.8+ and `openpyxl` (`pip install openpyxl`).

```bash
cd reproducibility
python reproduce_synthesis.py
```

The script reads `../ESM_2.xlsx` and `core_study_provenance_88.csv` using relative paths only, verifies all internal consistency assertions, and reproduces:
- `fig3_summary_reproduced.csv` — study-level reference, validation, and management counts (`Fig. 3`);
- `table2_stratified_synthesis.csv` — stratified synthesis by primary platform (`Panel A`) and primary focus (`Panel B`) (`Table 2`);
- `task_level_and_paired_validation.csv` — task-level validation (`n = 102`; `77` applicable) and within-study dual-task comparisons (`14` dual-task studies; `10` with two applicable tasks);
- `sensitivity_88_vs_69_include.csv` — post-hoc descriptive sensitivity comparison (`All 88` vs. `69 Include`-tagged studies, `Table S1`);
- `management_11_intersection.csv` — intersection of the `11` treatment/equipment comparisons with biological/production responses (`9/11`, `4` harvest outcomes dynamically read from `Summary statistics` and cross-checked against `Management evidence`) and incremental-benefit attribution (`0` Confirmed, `3` Unclear, `8` Not explicitly reported).

Additional provenance and audit tables included in [`reproducibility/`](reproducibility/):
- `core_study_provenance_88.csv` — retrospective 1-to-1 normalized-DOI mapping of the 88 core studies to the historical 1,268-record focused-reading pool;
- `boundary_case_review.csv` — targeted boundary-case check covering 17 unique records inside the 1,268-record pool (13 unincluded high-priority records + 4 supporting empirical citations) plus one separate parameter-provenance note (`Pica et al., 2022`, outside both 7,044 and 1,268 pools);
- `task_unit_notes.csv` — post-hoc operational rules for task-level records and validation applicability, plus notes for 10 audited boundary cases.

## Workbook worksheets (`ESM_2.xlsx`)

| Worksheet | Contents |
| --- | --- |
| `README` | Scope, status precedence rules, and reading guidance |
| `Core studies` | Study metadata, crops (non-exclusive: e.g., Apple = 36, Citrus = 18, Olive = 10, Almond = 10, Peach = 7, Grape/vineyard = 5, Pear = 5), primary observation configuration, and main focus (`n = 88`) |
| `Task-level evidence` | Target traits, final reference types, observation/reference units, evaluation designs, source PDF locations, and six holdout categories plus target recalibration (`n = 102`) |
| `Management evidence` | Management context, overlapping evidence types, treatment/equipment comparison status, and isolated incremental benefit of sensor guidance (`n = 88`) |
| `Summary statistics` | Deduplicated study counts, denominators (`n = 88`, or `n = 67` for validation-applicable studies), and contributing study IDs |

## Notes on scope and copyright

- Full-pool historical screening counts (`10,405` retrieved → `7,044` deduplicated candidates; automated initial keyword tags across all `7,044` records: `906 Include`, `5,079 Uncertain`, `1,059 Exclude`; reading priority across all `7,044`: `18 High`, `1,250 Medium`, `5,776 Low`, giving `1,268` focused-reading records) derive from the original screening logs and cannot be reconstructed from the 88-row files alone.
- No proprietary database abstracts, citation exports, or copyrighted article PDFs are redistributed; original publications can be accessed via their DOIs.
