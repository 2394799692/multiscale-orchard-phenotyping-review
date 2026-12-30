"""Reproduce preliminary tags and reading priorities from reconstructed rules.

Run with no arguments for the published aggregate check. With --input, supply
a local UTF-8 CSV with title and abstract columns. No files are written.
"""
import argparse
import csv
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as src:
        yield from csv.DictReader(src)


def read_terms():
    terms = list(read_csv(HERE / "screening_keywords.csv"))
    groups = []
    for field in ("relevance_weight", "priority_weight"):
        for weight in ("1", "-2"):
            groups.append({row["term"] for row in terms if row[field] == weight})
    if [len(g) for g in groups] != [37, 12, 15, 8]:
        raise ValueError("Unexpected number of terms in the scoring lists.")
    return groups


def features(title, abstract, groups):
    text = " ".join((title or "", abstract or "")).lower()
    # Substrings include nested terms. Each term contributes at most once.
    counts = [sum(term in text for term in g) for g in groups]
    return (*counts, int("orchard" in text))


def classify(rel_pos, rel_neg, pri_pos, pri_neg, orchard):
    relevance = rel_pos - 2 * rel_neg
    priority = pri_pos - 2 * pri_neg
    if relevance <= 0 or rel_neg >= 2:
        tag = "Exclude"
    elif relevance >= 5 and orchard and rel_neg == 0:
        tag = "Include"
    else:
        tag = "Uncertain"
    level = "High" if priority >= 8 else "Medium" if priority >= 4 else "Low"
    return relevance, tag, priority, level


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Optional local title/abstract CSV")
    args = parser.parse_args()
    groups = read_terms()
    totals, core = Counter(), Counter()
    if args.input:
        for row in read_csv(args.input):
            _, tag, _, level = classify(*features(row["title"], row["abstract"], groups))
            totals[level, tag] += 1
    else:
        for row in read_csv(HERE / "screening_score_profiles.csv"):
            fields = ("relevance_positive", "relevance_negative", "priority_positive",
                      "priority_negative", "orchard_match")
            _, tag, _, level = classify(*(int(row[key]) for key in fields))
            totals[level, tag] += int(row["records"])
            core[level, tag] += int(row["core_studies"])
        for rule in read_csv(HERE / "screening_rules.csv"):
            idx = 1 if rule["stage"] == "Relevance" else 0
            for data, column in [(totals, "records"), (core, "core_studies")]:
                n = sum(v for k, v in data.items() if k[idx] == rule["label"])
                if n != int(rule[column]):
                    raise ValueError("Count mismatch for " + rule["label"])
        observed = Counter((r["Priority_level"], r["Initial_decision_tag"])
                           for r in read_csv(HERE / "core_study_provenance_88.csv"))
        if +core != observed:
            raise ValueError("Core counts disagree with the DOI-based provenance table.")
    print("Reading priority,Initial tag,Records" + ("" if args.input else ",Core studies"))
    for level in ("High", "Medium", "Low"):
        for tag in ("Include", "Uncertain", "Exclude"):
            line = [level, tag, totals[level, tag]]
            if not args.input:
                line.append(core[level, tag])
            print(*line, sep=",")
    print("Total records:", sum(totals.values()))


if __name__ == "__main__":
    main()
