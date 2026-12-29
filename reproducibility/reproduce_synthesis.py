"""Reproduce Fig. 3, Table 2, dynamic crop counts, task-level/dual-task validation,
69-study Include-tag sensitivity check, and 11-comparison management intersection.

Usage (from inside reproducibility/):
    python reproduce_synthesis.py

Inputs (relative paths only):
    ../ESM_2.xlsx
    core_study_provenance_88.csv

Note: Full-pool historical counts (7,044 candidates; 1,268 focused-reading records)
cannot be reconstructed from these 88-row files alone. Regression assertions verify
consistency against manual coding in ESM_2.xlsx but never generate output labels.
"""
from collections import Counter
import csv
import os
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
ESM2_PATH = os.path.join(HERE, "..", "ESM_2.xlsx")
PROV_PATH = os.path.join(HERE, "core_study_provenance_88.csv")

VAL_COLS = [
    "Unseen organ",
    "Unseen tree",
    "Spatial holdout",
    "New year",
    "New orchard",
    "New sensor",
]
STATUS_ORDER = [
    "Confirmed",
    "Unclear",
    "Not checked",
    "Not explicitly reported",
    "Not applicable",
]
REF_LABELS = [
    ("Direct", "Direct measurement"),
    ("Instrument", "Instrument reading"),
    ("Proxy", "Proxy"),
    ("Derived", "Derived reference"),
    ("Annotation", "Annotation"),
    ("Other", "Other sources or records"),
]
PLATFORM_ORDER = [
    "Ground-based",
    "UAV",
    "Satellite",
    "Crewed airborne",
    "Multi-source / Fusion",
    "Multi-platform (non-fused)",
    "Platform-independent camera",
]
FOCUS_ORDER = [
    "Structural and canopy traits",
    "Flowering, fruit load and yield",
    "Nutrition and biochemical traits",
    "Physiological and water-status traits",
    "Fruit quality and maturity",
    "Multi-trait",
    "Other study focus",
]


def load_sheet(wb, name, header_key="Study ID"):
    ws = wb[name]
    hdr_row = next(
        r for r in range(1, 10)
        if any(c.value and header_key in str(c.value) for c in ws[r])
    )
    hdrs = [c.value for c in ws[hdr_row]]
    rows = []
    for r in ws.iter_rows(min_row=hdr_row + 1, values_only=True):
        if any(x is not None and str(x).strip() for x in r):
            d = {h: v for h, v in zip(hdrs, r) if h is not None}
            if d.get(header_key) or d.get("Study ID") or d.get("Task ID"):
                rows.append(d)
    return rows


def merge_status(statuses):
    cleaned = [str(s).strip() for s in statuses if s is not None and str(s).strip()]
    for label in STATUS_ORDER:
        if label in cleaned:
            return label
    raise ValueError(f"Unexpected status values: {cleaned}")


def parse_tokens(val, sep="/"):
    return [tok.strip() for tok in str(val or "").split(sep) if tok.strip()]


def write_csv(filename, fieldnames, rows):
    path = os.path.join(HERE, filename)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    return path


def main():
    wb = openpyxl.load_workbook(ESM2_PATH, data_only=True)
    core = load_sheet(wb, "Core studies", "Study ID")
    tasks = load_sheet(wb, "Task-level evidence", "Study ID")
    mgmt = load_sheet(wb, "Management evidence", "Study ID")
    summary_rows = load_sheet(wb, "Summary statistics", "Criterion")
    assert len(core) == 88 and len(tasks) == 102 and len(mgmt) == 88

    tasks_by_sid = {}
    for t in tasks:
        tasks_by_sid.setdefault(str(t["Study ID"]).strip(), []).append(t)
    mgmt_by_sid = {str(m["Study ID"]).strip(): m for m in mgmt}
    core_by_sid = {str(c["Study ID"]).strip(): c for c in core}
    all_sids = [str(c["Study ID"]).strip() for c in core]

    with open(PROV_PATH, encoding="utf-8", newline="") as f:
        prov_rows = list(csv.DictReader(f))
    assert len(prov_rows) == 88
    inc_sids = {
        r["Study_ID"].strip()
        for r in prov_rows
        if r["Initial_decision_tag"].strip() == "Include"
    }
    assert len(inc_sids) == 69

    # Confirm Year consistency between ESM_2.xlsx and core_study_provenance_88.csv
    prov_year = {r["Study_ID"].strip(): r["Year"].strip() for r in prov_rows}
    for s in all_sids:
        cy = str(core_by_sid[s]["Year"]).strip()
        assert cy == prov_year[s], f"Year mismatch for {s}: ESM_2={cy!r} vs CSV={prov_year[s]!r}"

    # Dynamic crop counts (non-exclusive, deduplicated by Study ID)
    crop_counts = Counter()
    for c in core:
        seen_crops = set(parse_tokens(c.get("Crop or crop group"), sep=";"))
        for crop in seen_crops:
            crop_counts[crop] += 1
    assert crop_counts["Apple"] == 36 and crop_counts["Pear"] == 5
    assert crop_counts["Citrus"] == 18 and crop_counts["Olive"] == 10
    assert crop_counts["Almond"] == 10 and crop_counts["Grape/vineyard"] == 5

    def study_has_ref(sid, short_lbl):
        return any(short_lbl in parse_tokens(t.get("Final reference type")) for t in tasks_by_sid[sid])

    def task_overall_val(t):
        return merge_status([t.get(c) for c in VAL_COLS])

    def study_val_col(sid, col):
        return merge_status([t.get(col) for t in tasks_by_sid[sid]])

    def study_overall_val(sid):
        return merge_status([task_overall_val(t) for t in tasks_by_sid[sid]])

    def study_has_mgmt(sid, exact_lbl):
        return exact_lbl in parse_tokens(mgmt_by_sid[sid].get("Evidence types"))

    # 1. Fig. 3 summary reproduction
    fig3_rows = []
    for short_lbl, full_lbl in REF_LABELS:
        ids = [s for s in all_sids if study_has_ref(s, short_lbl)]
        fig3_rows.append({
            "Group": "A_Reference",
            "Criterion": full_lbl,
            "Confirmed": len(ids),
            "Denominator": 88,
            "Not_explicitly_reported": "",
            "Unclear": "",
            "Not_checked": "",
            "Not_applicable": "",
            "Study_IDs": ", ".join(ids),
        })
    unresolved_ref_ids = [s for s in all_sids if study_has_ref(s, "Unclear")]
    fig3_rows.append({
        "Group": "A_Reference_detail",
        "Criterion": "Partly unresolved reference",
        "Confirmed": len(unresolved_ref_ids),
        "Denominator": 88,
        "Not_explicitly_reported": "",
        "Unclear": "",
        "Not_checked": "",
        "Not_applicable": "",
        "Study_IDs": ", ".join(unresolved_ref_ids),
    })

    for col in VAL_COLS:
        st_map = {s: study_val_col(s, col) for s in all_sids}
        cnt = Counter(st_map.values())
        app_den = 88 - cnt["Not applicable"]
        conf_ids = [s for s in all_sids if st_map[s] == "Confirmed"]
        fig3_rows.append({
            "Group": "B_Validation",
            "Criterion": col,
            "Confirmed": cnt["Confirmed"],
            "Denominator": app_den,
            "Not_explicitly_reported": cnt["Not explicitly reported"],
            "Unclear": cnt["Unclear"],
            "Not_checked": cnt["Not checked"],
            "Not_applicable": cnt["Not applicable"],
            "Study_IDs": ", ".join(conf_ids) if conf_ids else "None confirmed",
        })

    overall_map = {s: study_overall_val(s) for s in all_sids}
    ocnt = Counter(overall_map.values())
    assert ocnt["Confirmed"] == 21 and ocnt["Unclear"] == 26 and ocnt["Not explicitly reported"] == 20 and ocnt["Not applicable"] == 21
    fig3_rows.append({
        "Group": "B_Validation_detail",
        "Criterion": "Any of the six holdout types",
        "Confirmed": ocnt["Confirmed"],
        "Denominator": 88 - ocnt["Not applicable"],
        "Not_explicitly_reported": ocnt["Not explicitly reported"],
        "Unclear": ocnt["Unclear"],
        "Not_checked": ocnt["Not checked"],
        "Not_applicable": ocnt["Not applicable"],
        "Study_IDs": ", ".join(s for s in all_sids if overall_map[s] == "Confirmed"),
    })

    recal_map = {s: study_val_col(s, "Target recalibration") for s in all_sids}
    rcnt = Counter(recal_map.values())
    assert rcnt["Confirmed"] == 0 and rcnt["Unclear"] == 13 and rcnt["Not explicitly reported"] == 54 and rcnt["Not applicable"] == 21
    fig3_rows.append({
        "Group": "B_Validation_detail",
        "Criterion": "Target recalibration",
        "Confirmed": rcnt["Confirmed"],
        "Denominator": 88 - rcnt["Not applicable"],
        "Not_explicitly_reported": rcnt["Not explicitly reported"],
        "Unclear": rcnt["Unclear"],
        "Not_checked": rcnt["Not checked"],
        "Not_applicable": rcnt["Not applicable"],
        "Study_IDs": "None confirmed",
    })

    mgmt_exact_specs = [
        ("Estimation or recognition", "Estimation or recognition"),
        ("Association", "Association with management or production"),
        ("Decision or prescription", "Decision or prescription generated"),
        ("Operations or mapping", "Operations or field mapping"),
        ("Biological or production response", "Biological or production response"),
        ("Measured economic outcome", "Measured economic outcome"),
    ]
    for tok, full_lbl in mgmt_exact_specs:
        ids = [s for s in all_sids if study_has_mgmt(s, tok)]
        fig3_rows.append({
            "Group": "C_Management",
            "Criterion": full_lbl,
            "Confirmed": len(ids),
            "Denominator": 88,
            "Not_explicitly_reported": "",
            "Unclear": "",
            "Not_checked": "",
            "Not_applicable": "",
            "Study_IDs": ", ".join(ids) if ids else "None confirmed",
        })

    for col_name in ["Treatment or equipment comparison", "Incremental benefit of sensor guidance"]:
        st_map = {s: str(mgmt_by_sid[s].get(col_name)).strip() for s in all_sids}
        cnt = Counter(st_map.values())
        conf_ids = [s for s in all_sids if st_map[s] == "Confirmed"]
        fig3_rows.append({
            "Group": "C_Management_attribution",
            "Criterion": col_name,
            "Confirmed": cnt["Confirmed"],
            "Denominator": 88,
            "Not_explicitly_reported": cnt["Not explicitly reported"],
            "Unclear": cnt["Unclear"],
            "Not_checked": cnt["Not checked"],
            "Not_applicable": cnt["Not applicable"],
            "Study_IDs": ", ".join(conf_ids) if conf_ids else "None confirmed",
        })

    # Regression checks against Summary statistics sheet
    ref_lookup = {r["Criterion"]: r["Confirmed"] for r in fig3_rows}
    for key, exp in [
        ("Direct measurement", 38),
        ("Instrument reading", 27),
        ("Proxy", 8),
        ("Derived reference", 31),
        ("Annotation", 26),
        ("Other sources or records", 6),
        ("Partly unresolved reference", 2),
        ("Unseen organ", 1),
        ("Unseen tree", 9),
        ("Spatial holdout", 4),
        ("New year", 4),
        ("New orchard", 3),
        ("New sensor", 0),
        ("Estimation or recognition", 86),
        ("Association with management or production", 19),
        ("Operations or field mapping", 3),
        ("Biological or production response", 9),
        ("Treatment or equipment comparison", 11),
        ("Incremental benefit of sensor guidance", 0),
    ]:
        assert ref_lookup[key] == exp, f"Fig. 3 regression mismatch for {key}: {ref_lookup[key]} vs {exp}"

    write_csv(
        "fig3_summary_reproduced.csv",
        ["Group", "Criterion", "Confirmed", "Denominator", "Not_explicitly_reported", "Unclear", "Not_checked", "Not_applicable", "Study_IDs"],
        fig3_rows,
    )

    # 2. Table 2 stratified synthesis (Panels A and B)
    t2_rows = []
    expected_A = {
        "Ground-based": (33, 8, 22, 6, 0, 5),
        "UAV": (33, 12, 28, 9, 1, 4),
        "Satellite": (10, 3, 8, 5, 2, 0),
        "Crewed airborne": (2, 1, 1, 0, 0, 0),
        "Multi-source / Fusion": (6, 4, 6, 1, 0, 0),
        "Multi-platform (non-fused)": (3, 3, 1, 0, 0, 2),
        "Platform-independent camera": (1, 0, 1, 0, 0, 0),
    }
    for plat in PLATFORM_ORDER:
        sids = [s for s in all_sids if str(core_by_sid[s]["Observation platform or configuration"]).strip() == plat]
        der = sum(1 for s in sids if study_has_ref(s, "Derived"))
        app = [s for s in sids if overall_map[s] != "Not applicable"]
        conf = sum(1 for s in app if overall_map[s] == "Confirmed")
        orch = sum(1 for s in app if study_val_col(s, "New orchard") == "Confirmed")
        tr = sum(1 for s in sids if str(mgmt_by_sid[s]["Treatment or equipment comparison"]).strip() == "Confirmed")
        tup = (len(sids), der, len(app), conf, orch, tr)
        assert tup == expected_A[plat], f"Panel A mismatch for {plat}: {tup} vs {expected_A[plat]}"
        t2_rows.append({
            "Panel": "A_Platform",
            "Category": plat,
            "Studies_N": tup[0],
            "Derived_ref_n": tup[1],
            "Derived_ref_frac": f"{tup[1]}/{tup[0]}",
            "Val_applicable_n": tup[2],
            "Confirmed_holdout_n": tup[3],
            "Confirmed_holdout_frac": f"{tup[3]}/{tup[2]}",
            "Cross_orchard_n": tup[4],
            "Cross_orchard_frac": f"{tup[4]}/{tup[2]}",
            "Treatment_equip_comp_n": tup[5],
            "Treatment_equip_comp_frac": f"{tup[5]}/{tup[0]}",
        })

    expected_B = {
        "Structural and canopy traits": (21, 10, 9, 1, 0, 3),
        "Flowering, fruit load and yield": (22, 5, 20, 8, 1, 0),
        "Nutrition and biochemical traits": (13, 5, 13, 3, 0, 0),
        "Physiological and water-status traits": (11, 5, 9, 2, 1, 4),
        "Fruit quality and maturity": (4, 2, 3, 2, 1, 1),
        "Multi-trait": (10, 4, 9, 3, 0, 2),
        "Other study focus": (7, 0, 4, 2, 0, 1),
    }
    for foc in FOCUS_ORDER:
        sids = [s for s in all_sids if str(core_by_sid[s]["Primary trait or study focus"]).strip() == foc]
        der = sum(1 for s in sids if study_has_ref(s, "Derived"))
        app = [s for s in sids if overall_map[s] != "Not applicable"]
        conf = sum(1 for s in app if overall_map[s] == "Confirmed")
        orch = sum(1 for s in app if study_val_col(s, "New orchard") == "Confirmed")
        tr = sum(1 for s in sids if str(mgmt_by_sid[s]["Treatment or equipment comparison"]).strip() == "Confirmed")
        tup = (len(sids), der, len(app), conf, orch, tr)
        assert tup == expected_B[foc], f"Panel B mismatch for {foc}: {tup} vs {expected_B[foc]}"
        t2_rows.append({
            "Panel": "B_Focus",
            "Category": foc,
            "Studies_N": tup[0],
            "Derived_ref_n": tup[1],
            "Derived_ref_frac": f"{tup[1]}/{tup[0]}",
            "Val_applicable_n": tup[2],
            "Confirmed_holdout_n": tup[3],
            "Confirmed_holdout_frac": f"{tup[3]}/{tup[2]}",
            "Cross_orchard_n": tup[4],
            "Cross_orchard_frac": f"{tup[4]}/{tup[2]}",
            "Treatment_equip_comp_n": tup[5],
            "Treatment_equip_comp_frac": f"{tup[5]}/{tup[0]}",
        })

    write_csv(
        "table2_stratified_synthesis.csv",
        ["Panel", "Category", "Studies_N", "Derived_ref_n", "Derived_ref_frac", "Val_applicable_n", "Confirmed_holdout_n", "Confirmed_holdout_frac", "Cross_orchard_n", "Cross_orchard_frac", "Treatment_equip_comp_n", "Treatment_equip_comp_frac"],
        t2_rows,
    )

    # 3. Task-level validation (n=102) & paired dual-task within-study comparison (14 studies)
    t_over = Counter(task_overall_val(t) for t in tasks)
    assert t_over["Confirmed"] == 23 and t_over["Unclear"] == 30 and t_over["Not explicitly reported"] == 24 and t_over["Not applicable"] == 25
    tp_rows = []
    for col in VAL_COLS:
        cc = Counter(str(t[col]).strip() for t in tasks)
        tp_rows.append({
            "Record_type": "Task_level_summary",
            "ID": col,
            "Study_ID": "n=102",
            "Pair_group": "6_holdout_categories",
            "Overall_status": f"Confirmed={cc['Confirmed']}; Unclear={cc['Unclear']}; NotExp={cc['Not explicitly reported']}; NA={cc['Not applicable']}",
            "Confirmed_holdouts": cc["Confirmed"],
            "Target_or_note": "Denominator of applicable tasks = 77",
        })
    tp_rows.append({
        "Record_type": "Task_level_summary",
        "ID": "Any_of_six_holdouts",
        "Study_ID": "n=102",
        "Pair_group": "overall",
        "Overall_status": f"Confirmed={t_over['Confirmed']}; Unclear={t_over['Unclear']}; NotExp={t_over['Not explicitly reported']}; NA={t_over['Not applicable']}",
        "Confirmed_holdouts": t_over["Confirmed"],
        "Target_or_note": "Applicable tasks = 77 (25 Not applicable)",
    })

    dual_sids = sorted(s for s in all_sids if len(tasks_by_sid[s]) == 2)
    single_sids = [s for s in all_sids if len(tasks_by_sid[s]) == 1]
    assert len(single_sids) == 74 and len(dual_sids) == 14

    both_conf, one_conf, none_conf, one_app = 0, 0, 0, 0
    one_conf_ids = []
    for sid in dual_sids:
        ts = tasks_by_sid[sid]
        sts = [task_overall_val(t) for t in ts]
        n_app = sum(1 for x in sts if x != "Not applicable")
        n_conf = sum(1 for x in sts if x == "Confirmed")
        if n_app == 1:
            grp = "One_applicable_task"
            one_app += 1
        elif n_conf == 2:
            grp = "Two_applicable_both_Confirmed"
            both_conf += 1
        elif n_conf == 1:
            grp = "Two_applicable_one_Confirmed"
            one_conf += 1
            one_conf_ids.append(sid)
        else:
            grp = "Two_applicable_neither_Confirmed"
            none_conf += 1
        for t, st in zip(ts, sts):
            ccols = [c for c in VAL_COLS if str(t[c]).strip() == "Confirmed"]
            tp_rows.append({
                "Record_type": "Dual_task_pair",
                "ID": str(t["Task ID"]).strip(),
                "Study_ID": sid,
                "Pair_group": grp,
                "Overall_status": st,
                "Confirmed_holdouts": "; ".join(ccols) if ccols else "None",
                "Target_or_note": f"{core_by_sid[sid]['First author']} ({core_by_sid[sid]['Year']}): {str(t['Target and unit where specified']).strip()}",
            })
    assert one_app == 4 and both_conf == 2 and one_conf == 4 and none_conf == 4
    assert one_conf_ids == ["S011", "S055", "S068", "S088"]

    write_csv(
        "task_level_and_paired_validation.csv",
        ["Record_type", "ID", "Study_ID", "Pair_group", "Overall_status", "Confirmed_holdouts", "Target_or_note"],
        tp_rows,
    )

    # 4. Post-hoc descriptive sensitivity: All 88 vs Include-tagged 69
    def summarize_subset(sids):
        app = [s for s in sids if overall_map[s] != "Not applicable"]
        conf_any = sum(1 for s in app if overall_map[s] == "Confirmed")
        conf_orch = sum(1 for s in app if study_val_col(s, "New orchard") == "Confirmed")
        der = sum(1 for s in sids if study_has_ref(s, "Derived"))
        tr = sum(1 for s in sids if str(mgmt_by_sid[s]["Treatment or equipment comparison"]).strip() == "Confirmed")
        return {
            "Any_specified_holdout": (conf_any, len(app)),
            "Cross_orchard_holdout": (conf_orch, len(app)),
            "Derived_reference": (der, len(sids)),
            "Treatment_or_equipment_comparison": (tr, len(sids)),
        }

    s_all = summarize_subset(all_sids)
    s_inc = summarize_subset(sorted(inc_sids))
    assert s_all["Any_specified_holdout"] == (21, 67) and s_inc["Any_specified_holdout"] == (19, 53)
    assert s_all["Cross_orchard_holdout"] == (3, 67) and s_inc["Cross_orchard_holdout"] == (3, 53)
    assert s_all["Derived_reference"] == (31, 88) and s_inc["Derived_reference"] == (27, 69)
    assert s_all["Treatment_or_equipment_comparison"] == (11, 88) and s_inc["Treatment_or_equipment_comparison"] == (8, 69)

    sens_rows = []
    for k in s_all:
        an, ad = s_all[k]
        in_, id_ = s_inc[k]
        sens_rows.append({
            "Indicator": k,
            "All_88_count": an,
            "All_88_denominator": ad,
            "All_88_frac": f"{an}/{ad}",
            "All_88_pct": f"{an / ad * 100:.1f}%",
            "Include_69_count": in_,
            "Include_69_denominator": id_,
            "Include_69_frac": f"{in_}/{id_}",
            "Include_69_pct": f"{in_ / id_ * 100:.1f}%",
        })
    write_csv(
        "sensitivity_88_vs_69_include.csv",
        ["Indicator", "All_88_count", "All_88_denominator", "All_88_frac", "All_88_pct", "Include_69_count", "Include_69_denominator", "Include_69_frac", "Include_69_pct"],
        sens_rows,
    )

    # 5. 11 treatment/equipment comparison studies intersection
    #    Read Harvest response Study IDs dynamically from Summary statistics sheet
    #    and cross-check independently against Management evidence "Harvest." records.
    harv_row = next(
        r for r in summary_rows
        if str(r.get("Criterion", "")).strip() == "Harvest response"
    )
    summary_harvest_ids = set(parse_tokens(harv_row.get("Contributing study IDs"), sep=","))
    tr11 = sorted(
        s for s in all_sids
        if str(mgmt_by_sid[s]["Treatment or equipment comparison"]).strip() == "Confirmed"
    )
    assert len(tr11) == 11

    bio_ids = {s for s in tr11 if study_has_mgmt(s, "Biological or production response")}
    mgmt_harvest_prefix_ids = {
        s for s in bio_ids
        if str(mgmt_by_sid[s].get("Measured target or key observation") or "").strip().lower().startswith("harvest.")
    }
    harvest_intersection = summary_harvest_ids & bio_ids
    assert harvest_intersection == mgmt_harvest_prefix_ids, (
        f"Harvest source mismatch: Summary stats={sorted(harvest_intersection)} vs "
        f"Management evidence 'Harvest.'={sorted(mgmt_harvest_prefix_ids)}"
    )

    m11_rows = []
    for s in tr11:
        m = mgmt_by_sid[s]
        obs = str(m.get("Measured target or key observation") or "").strip()
        is_bio = s in bio_ids
        is_harv = s in harvest_intersection
        m11_rows.append({
            "Study_ID": s,
            "First_author": core_by_sid[s]["First author"],
            "Year": core_by_sid[s]["Year"],
            "Platform": core_by_sid[s]["Observation platform or configuration"],
            "Focus": core_by_sid[s]["Primary trait or study focus"],
            "Evidence_types": m.get("Evidence types"),
            "Bio_or_prod_response": "Yes" if is_bio else "No",
            "Harvest_outcome_note": "Harvest outcome" if is_harv else "",
            "Harvest_source_check": "Matched Summary statistics & Management evidence" if is_harv else "",
            "Incremental_benefit_of_sensor_guidance": m.get("Incremental benefit of sensor guidance"),
            "Measured_target_or_key_observation": obs,
        })
    assert len(bio_ids) == 9
    assert len(harvest_intersection) == 4
    inc_cnt = Counter(r["Incremental_benefit_of_sensor_guidance"] for r in m11_rows)
    assert inc_cnt["Confirmed"] == 0 and inc_cnt["Unclear"] == 3 and inc_cnt["Not explicitly reported"] == 8
    write_csv(
        "management_11_intersection.csv",
        [
            "Study_ID",
            "First_author",
            "Year",
            "Platform",
            "Focus",
            "Evidence_types",
            "Bio_or_prod_response",
            "Harvest_outcome_note",
            "Harvest_source_check",
            "Incremental_benefit_of_sensor_guidance",
            "Measured_target_or_key_observation",
        ],
        m11_rows,
    )

    print("ALL ASSERTIONS PASSED!")
    print("Generated 5 verified CSV files in:", HERE)
    print(
        f"  - Crop counts (non-exclusive, n=88): Apple={crop_counts['Apple']}, "
        f"Citrus={crop_counts['Citrus']}, Olive={crop_counts['Olive']}, "
        f"Almond={crop_counts['Almond']}, Peach={crop_counts['Peach']}, "
        f"Grape/vineyard={crop_counts['Grape/vineyard']}, Pear={crop_counts['Pear']}"
    )
    print(
        f"  - Study-level (n=88): 67 applicable -> {ocnt['Confirmed']} Confirmed, "
        f"{ocnt['Unclear']} Unclear, {ocnt['Not explicitly reported']} Not explicitly reported"
    )
    print(
        f"  - Task-level (n=102): 77 applicable -> {t_over['Confirmed']} Confirmed, "
        f"{t_over['Unclear']} Unclear, {t_over['Not explicitly reported']} Not explicitly reported"
    )
    print(
        f"  - Dual-task (n=14): {one_app} one-applicable, {both_conf + one_conf + none_conf} two-applicable -> "
        f"{both_conf} both Confirmed, {one_conf} one Confirmed ({one_conf_ids}), {none_conf} neither Confirmed"
    )
    print(
        f"  - Sensitivity (88 vs 69 Include): holdout {s_all['Any_specified_holdout'][0]}/{s_all['Any_specified_holdout'][1]} "
        f"vs {s_inc['Any_specified_holdout'][0]}/{s_inc['Any_specified_holdout'][1]}; "
        f"cross-orchard {s_all['Cross_orchard_holdout'][0]}/{s_all['Cross_orchard_holdout'][1]} "
        f"vs {s_inc['Cross_orchard_holdout'][0]}/{s_inc['Cross_orchard_holdout'][1]}; "
        f"derived {s_all['Derived_reference'][0]}/{s_all['Derived_reference'][1]} "
        f"vs {s_inc['Derived_reference'][0]}/{s_inc['Derived_reference'][1]}; "
        f"treat_cmp {s_all['Treatment_or_equipment_comparison'][0]}/{s_all['Treatment_or_equipment_comparison'][1]} "
        f"vs {s_inc['Treatment_or_equipment_comparison'][0]}/{s_inc['Treatment_or_equipment_comparison'][1]}"
    )
    print(
        f"  - 11 comparisons: {len(bio_ids)} bio/prod response "
        f"({len(harvest_intersection)} harvest, dynamically read: {sorted(harvest_intersection)}); "
        f"incremental benefit {inc_cnt['Confirmed']} Confirmed, {inc_cnt['Unclear']} Unclear, "
        f"{inc_cnt['Not explicitly reported']} Not explicitly reported"
    )


if __name__ == "__main__":
    main()
