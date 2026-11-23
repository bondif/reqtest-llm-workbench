"""Analyze same-model Q-REST-at DEFAULT vs repeated PT6 prompt packages."""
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


def load_rows(filename):
    path = OUT / filename
    data = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            data[(row["sample_id"], row["requirement_id"])] = row
    return data


def metrics(gold, pred, universe):
    tp, fp, fn = len(gold & pred), len(pred - gold), len(gold - pred)
    tn = len(universe) - tp - fp - fn
    precision = tp/(tp+fp) if tp+fp else 0.0
    recall = tp/(tp+fn) if tp+fn else 0.0
    f1 = 2*precision*recall/(precision+recall) if precision+recall else 0.0
    specificity = tn/(tn+fp) if tn+fp else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": precision,
            "recall": recall, "f1": f1, "balanced_accuracy": (recall+specificity)/2}


def ci(values, seed):
    rng = random.Random(seed)
    draws = sorted(statistics.mean(values[rng.randrange(len(values))] for _ in values) for _ in range(10000))
    return [draws[249], draws[9749]]


def main():
    runs = {"default": load_rows("generations-default.jsonl"),
            "PT6_run1": load_rows("generations.jsonl"),
            "PT6_run2": load_rows("generations-run2.jsonl")}
    manifest = json.loads((CACHE / "manifest.json").read_text(encoding="utf-8-sig"))
    sample_data = {}
    valid = {run: 0 for run in runs}
    unknown = {run: 0 for run in runs}
    request_cost = {run: 0.0 for run in runs}
    request_latency = {run: [] for run in runs}
    output_count = {run: 0 for run in runs}
    agreement = {"cases": 0, "pt6_run1": 0, "pt6_run2": 0, "jaccard1": 0.0, "jaccard2": 0.0}
    for sample in sorted(manifest["samples"]):
        base = CACHE / f"data/Mozilla/{sample}"
        reqids = {r["ID"] for r in csv_rows(base / "RE.csv")}
        testids = {r["ID"] for r in csv_rows(base / "ST.csv")}
        gold = {(r["Req ID"].strip(), r["Test ID"].strip()) for r in csv_rows(base / "mapping.csv") if r["Test ID"].strip()}
        universe = {(r, t) for r in reqids for t in testids}
        per_run = {}
        per_req_sets = {run: {} for run in runs}
        for run, rows in runs.items():
            pred = set()
            invalid = 0
            for req in reqids:
                row = rows.get((sample, req))
                ids = row.get("parsed_ids") if row else None
                if not isinstance(ids, list):
                    ids = []
                    invalid += 1
                else:
                    valid[run] += 1
                unknown[run] += sum(t not in testids for t in ids)
                links = {t for t in ids if t in testids}
                per_req_sets[run][req] = links
                pred.update((req, t) for t in links)
                if row:
                    request_cost[run] += float(row.get("cost_usd") or 0)
                    if row.get("latency_seconds") is not None:
                        request_latency[run].append(float(row["latency_seconds"]))
            output_count[run] += len(reqids)
            per_run[run] = {**metrics(gold, pred, universe), "invalid_output_count": invalid}
        sample_data[sample] = {run: per_run[run] for run in runs}
        for req in reqids:
            base_set = per_req_sets["default"][req]
            agreement["cases"] += 1
            for key, run in (("pt6_run1", "PT6_run1"), ("pt6_run2", "PT6_run2")):
                arm_set = per_req_sets[run][req]
                agreement[key] += base_set == arm_set
                union = base_set | arm_set
                agreement["jaccard1" if run == "PT6_run1" else "jaccard2"] += len(base_set & arm_set)/len(union) if union else 1.0

    comparisons = {}
    for i, pt6 in enumerate(("PT6_run1", "PT6_run2"), start=1):
        differences = [sample_data[s]["default"]["f1"] - sample_data[s][pt6]["f1"] for s in sorted(sample_data)]
        comparisons[pt6] = {"default_minus_pt6_mean_sample_f1": statistics.mean(differences),
                            "paired_95pct_sample_cluster_bootstrap_ci": ci(differences, 20261014+i),
                            "per_sample_differences": dict(zip(sorted(sample_data), differences))}
    summaries = {}
    for run in runs:
        stats = [sample_data[s][run] for s in sorted(sample_data)]
        total = {k: sum(x[k] for x in stats) for k in ("tp", "fp", "fn", "tn")}
        tp, fp, fn, tn = (total[k] for k in ("tp", "fp", "fn", "tn"))
        p, r = (tp/(tp+fp) if tp+fp else 0), (tp/(tp+fn) if tp+fn else 0)
        total.update(precision=p, recall=r, f1=2*p*r/(p+r) if p+r else 0,
                     mean_sample_f1=statistics.mean(x["f1"] for x in stats),
                     valid_output_rate=valid[run]/output_count[run] if output_count[run] else None,
                     unknown_ids=unknown[run], cost_usd=request_cost[run],
                     mean_latency_seconds=statistics.mean(request_latency[run]) if request_latency[run] else None)
        summaries[run] = total
    agreement_summary = {"cases": agreement["cases"],
                         "exact_agreement_with_pt6_run1": agreement["pt6_run1"]/agreement["cases"],
                         "exact_agreement_with_pt6_run2": agreement["pt6_run2"]/agreement["cases"],
                         "mean_jaccard_with_pt6_run1": agreement["jaccard1"]/agreement["cases"],
                         "mean_jaccard_with_pt6_run2": agreement["jaccard2"]/agreement["cases"]}
    result = {"complete": all(len(run) == 250 for run in runs.values()),
              "cases_per_arm": {k: len(v) for k, v in runs.items()}, "aggregate": summaries,
              "primary_paired_comparisons": comparisons, "prediction_agreement": agreement_summary,
              "sample_metrics": sample_data,
              "interpretation": "Same-model prompt-package ablation on this data. Not evidence of method originality; no replication of the DEFAULT arm."}
    (OUT / "prompt-ablation-analysis.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    lines = ["# Q-REST-at same-model prompt-package ablation", "", f"Complete: **{result['complete']}** ({result['cases_per_arm']})", "",
             "| Arm | Mean sample F1 | Pooled F1 | Precision | Recall | Valid list rate | Unknown IDs | Cost USD |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for run in runs:
        x = summaries[run]
        lines.append(f"| {run} | {x['mean_sample_f1']:.3f} | {x['f1']:.3f} | {x['precision']:.3f} | {x['recall']:.3f} | {x['valid_output_rate']:.3f} | {x['unknown_ids']} | {x['cost_usd']:.4f} |")
    lines += ["", "| Paired comparison | DEFAULT - PT6 mean sample F1 | 95% sample-cluster bootstrap CI |",
              "|---|---:|---:|"]
    for arm, comp in comparisons.items():
        low, high = comp["paired_95pct_sample_cluster_bootstrap_ci"]
        lines.append(f"| DEFAULT vs {arm} | {comp['default_minus_pt6_mean_sample_f1']:+.3f} | [{low:+.3f}, {high:+.3f}] |")
    lines += ["", f"Exact per-requirement link-set agreement: {agreement_summary['exact_agreement_with_pt6_run1']:.3f} vs PT6 run 1 and {agreement_summary['exact_agreement_with_pt6_run2']:.3f} vs PT6 run 2.",
              f"Mean link-set Jaccard: {agreement_summary['mean_jaccard_with_pt6_run1']:.3f} and {agreement_summary['mean_jaccard_with_pt6_run2']:.3f}.", "", result["interpretation"], ""]
    (OUT / "PROMPT_ABLATION_REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines).replace("−", "-"))


if __name__ == "__main__":
    main()
