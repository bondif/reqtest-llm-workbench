"""Analyze the two frozen Q-REST-at GPT-OSS trace-link repetitions."""
from __future__ import annotations

import csv
import json
from pathlib import Path
import random
import statistics

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data/cache/qrest-trace-link"
OUT = ROOT / "results/qrest-trace-link"


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def link_metrics(gold, pred, universe):
    tp, fp, fn = len(gold & pred), len(pred - gold), len(gold - pred)
    tn = len(universe) - tp - fp - fn
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    specificity = tn / (tn + fp) if tn + fp else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": precision,
            "recall": recall, "f1": f1, "balanced_accuracy": (recall + specificity) / 2}


def bootstrap(values, seed):
    rng = random.Random(seed)
    draws = sorted(statistics.mean(values[rng.randrange(len(values))] for _ in values) for _ in range(10000))
    return [draws[249], draws[9749]]


def main():
    run_data = {}
    for run in ("run1", "run2"):
        path = OUT / ("generations.jsonl" if run == "run1" else "generations-run2.jsonl")
        if not path.exists():
            raise SystemExit(f"Missing {run} checkpoint: {path}")
        run_data[run] = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                run_data[run][(row["sample_id"], row["requirement_id"])] = row
    manifest = json.loads((CACHE / "manifest.json").read_text(encoding="utf-8-sig"))
    per_run = {run: {} for run in run_data}
    per_run["qrest_at"] = {}
    agreement = {"cases": 0, "exact_set_matches": 0, "jaccard_sum": 0.0}
    sample_run2 = {}
    all_outputs = {run: 0 for run in run_data}
    all_valid = {run: 0 for run in run_data}
    for sample in sorted(manifest["samples"]):
        base = CACHE / f"data/Mozilla/{sample}"
        requirements = {r["ID"] for r in csv_rows(base / "RE.csv")}
        tests = {r["ID"] for r in csv_rows(base / "ST.csv")}
        gold = {(r["Req ID"].strip(), r["Test ID"].strip()) for r in csv_rows(base / "mapping.csv") if r["Test ID"].strip()}
        universe = {(r, t) for r in requirements for t in tests}
        upstream_path = CACHE / f"out/RQ1_RQ2_full_PT6/out/MIS_NONE_MOZILLA/2025-05-24/15_37_15/{sample}/res.json"
        upstream = json.loads(upstream_path.read_text(encoding="utf-8"))["data"]["links"]
        baseline = {(r, t) for r, links in upstream.items() for t in links}
        per_run["qrest_at"][sample] = link_metrics(gold, baseline, universe)
        predictions = {}
        for run, rows in run_data.items():
            pred = set()
            invalid = unknown = 0
            for req in requirements:
                row = rows.get((sample, req))
                ids = row.get("parsed_ids") if row else None
                if not isinstance(ids, list):
                    ids = []
                    invalid += 1
                else:
                    all_valid[run] += 1
                unknown += sum(t not in tests for t in ids)
                pred.update((req, t) for t in ids if t in tests)
            all_outputs[run] += len(requirements)
            per_run[run][sample] = {**link_metrics(gold, pred, universe),
                                    "invalid_output_count": invalid,
                                    "unknown_id_count": unknown,
                                    "case_count": len(requirements),
                                    "candidate_test_count": len(tests)}
            predictions[run] = pred
        for req in requirements:
            sets = {}
            for run, rows in run_data.items():
                row = rows.get((sample, req))
                ids = row.get("parsed_ids") if row else None
                sets[run] = {t for t in ids if t in tests} if isinstance(ids, list) else set()
            inter, union = sets["run1"] & sets["run2"], sets["run1"] | sets["run2"]
            agreement["cases"] += 1
            agreement["exact_set_matches"] += sets["run1"] == sets["run2"]
            agreement["jaccard_sum"] += len(inter) / len(union) if union else 1.0
        sample_run2[sample] = per_run["run2"][sample]["f1"] - per_run["run1"][sample]["f1"]

    summaries = {}
    for run, samples in per_run.items():
        if run == "qrest_at":
            continue
        stats = list(samples.values())
        totals = {k: sum(x[k] for x in stats) for k in ("tp", "fp", "fn", "tn")}
        tp, fp, fn, tn = (totals[k] for k in ("tp", "fp", "fn", "tn"))
        p, r = (tp / (tp + fp) if tp + fp else 0), (tp / (tp + fn) if tp + fn else 0)
        totals.update(precision=p, recall=r, f1=2*p*r/(p+r) if p+r else 0,
                      mean_sample_f1=statistics.mean(x["f1"] for x in stats))
        diffs = [samples[s]["f1"] - per_run["qrest_at"][s]["f1"] for s in sorted(samples)]
        totals["paired_mean_sample_f1_difference_vs_qrest_at"] = statistics.mean(diffs)
        totals["paired_difference_95pct_sample_bootstrap_ci"] = bootstrap(diffs, 20261012 if run == "run1" else 20261013)
        totals["valid_output_rate"] = all_valid[run] / all_outputs[run] if all_outputs[run] else None
        summaries[run] = totals

    f1_changes = list(sample_run2.values())
    agreement["exact_set_agreement_rate"] = agreement["exact_set_matches"] / agreement["cases"]
    agreement["mean_requirement_link_set_jaccard"] = agreement["jaccard_sum"] / agreement["cases"]
    agreement["mean_sample_f1_change_run2_minus_run1"] = statistics.mean(f1_changes)
    agreement["sample_f1_change_range"] = [min(f1_changes), max(f1_changes)]
    result = {"complete": all(len(run_data[r]) == 250 for r in ("run1", "run2")),
              "cases_per_run": {r: len(run_data[r]) for r in run_data},
              "baseline_qrest_at": {"mean_sample_f1": statistics.mean(x["f1"] for x in per_run["qrest_at"].values()),
                                    "samples": per_run["qrest_at"]},
              "runs": summaries, "between_run_agreement": agreement,
              "interpretation": "Two generations provide a limited repeatability check only. Q-REST-at comparison is cross-model and does not isolate a ReqTest method effect or establish originality."}
    (OUT / "repeat-analysis.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    lines = ["# Q-REST-at trace-link repeatability check", "", f"Complete: **{result['complete']}** ({result['cases_per_run']})", "",
             "| Run | Mean sample F1 | Pooled F1 | Precision | Recall | Difference vs Q-REST-at | 95% sample-bootstrap CI | Valid output rate |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for run, x in summaries.items():
        ci = x["paired_difference_95pct_sample_bootstrap_ci"]
        lines.append(f"| {run} | {x['mean_sample_f1']:.3f} | {x['f1']:.3f} | {x['precision']:.3f} | {x['recall']:.3f} | {x['paired_mean_sample_f1_difference_vs_qrest_at']:+.3f} | [{ci[0]:+.3f}, {ci[1]:+.3f}] | {x['valid_output_rate']:.3f} |")
    lines.extend(["", f"Exact per-requirement link-set agreement between ReqTest runs: {agreement['exact_set_agreement_rate']:.3f}; mean Jaccard: {agreement['mean_requirement_link_set_jaccard']:.3f}.",
                  f"Mean sample F1 change (run 2 - run 1): {agreement['mean_sample_f1_change_run2_minus_run1']:+.3f}; range [{agreement['sample_f1_change_range'][0]:+.3f}, {agreement['sample_f1_change_range'][1]:+.3f}].",
                  "", result["interpretation"], ""])
    (OUT / "REPEAT_REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines).replace("−", "-"))


if __name__ == "__main__":
    main()
