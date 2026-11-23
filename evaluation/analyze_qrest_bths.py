"""Score same-model DEFAULT/PT6 prompt conditions against BTHS gold links."""
from __future__ import annotations

import csv
import argparse
import json
from pathlib import Path
import random
import statistics

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data/cache/qrest-trace-link"
OUT = ROOT / "results/qrest-trace-link"
BASELINE_ROOTS = {
    "BTHS": "out/RQ1_RQ2_full_PT6/out/MIS_NONE_BTHS/2025-05-24/00_12_25",
    "HealthWatcher": "out/RQ1_RQ2_full_PT6/out/MIS_NONE_HW/2025-05-24/00_18_27",
}


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load(path):
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            rows[(row["sample_id"], row["requirement_id"])] = row
    return rows


def score(gold, pred, universe):
    tp, fp, fn = len(gold & pred), len(pred - gold), len(gold - pred)
    tn = len(universe) - tp - fp - fn
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2*p*r/(p+r) if p+r else 0.0
    sp = tn/(tn+fp) if tn+fp else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": p,
            "recall": r, "f1": f1, "balanced_accuracy": (r+sp)/2}


def bootstrap(vals):
    rng = random.Random(20261015)
    draws = sorted(statistics.mean(vals[rng.randrange(len(vals))] for _ in vals) for _ in range(10000))
    return [draws[249], draws[9749]]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", choices=("BTHS", "HealthWatcher"), default="BTHS")
    dataset = parser.parse_args().dataset
    manifest_name = "bths-manifest.json" if dataset == "BTHS" else "healthwatcher-manifest.json"
    manifest = json.loads((CACHE / manifest_name).read_text(encoding="utf-8-sig"))
    runs = {"DEFAULT": load(OUT / f"generations-{dataset}-default.jsonl"),
            "PT6": load(OUT / f"generations-{dataset}.jsonl")}
    expected = sum(info["requirements"] for info in manifest["samples"].values())
    if any(len(x) != expected for x in runs.values()):
        raise SystemExit(f"Both {dataset} arms require {expected} completed cases; observed { {k: len(v) for k,v in runs.items()} }")
    sample_data, pred_sets = {}, {k: {} for k in runs}
    aggregate_cost = {k: 0.0 for k in runs}
    latency = {k: [] for k in runs}
    valid_count = {k: 0 for k in runs}
    unknown = {k: 0 for k in runs}
    outputs = {k: 0 for k in runs}
    for sample in sorted(manifest["samples"]):
        base = CACHE / f"data/{dataset}/{sample}"
        reqids = {r["ID"].strip() for r in csv_rows(base / "RE.csv")}
        testids = {r["ID"].strip() for r in csv_rows(base / "ST.csv")}
        rows = csv_rows(base / "mapping.csv")
        req_field = "Req ID" if rows and "Req ID" in rows[0] else "Req IDs"
        gold = set()
        for row in rows:
            req = row.get(req_field, "").strip()
            gold.update((req, t.strip()) for t in row.get("Test ID", "").split(",") if req and t.strip())
        universe = {(r, t) for r in reqids for t in testids}
        baseline_rel = f"{BASELINE_ROOTS[dataset]}/{sample}/res.json"
        baseline_data = json.loads((CACHE / baseline_rel).read_text(encoding="utf-8"))["data"]["links"]
        baseline_pred = {(r, t) for r, links in baseline_data.items() for t in links}
        per_arm = {}
        for arm, armrows in runs.items():
            pred, sets, invalid = set(), {}, 0
            for req in reqids:
                item = armrows.get((sample, req))
                ids = item.get("parsed_ids") if item else None
                if not isinstance(ids, list):
                    invalid += 1
                    ids = []
                else:
                    valid_count[arm] += 1
                unknown[arm] += sum(t not in testids for t in ids)
                links = {t for t in ids if t in testids}
                sets[req] = links
                pred.update((req, t) for t in links)
                if item:
                    aggregate_cost[arm] += float(item.get("cost_usd") or 0)
                    if item.get("latency_seconds") is not None:
                        latency[arm].append(float(item["latency_seconds"]))
            outputs[arm] += len(reqids)
            pred_sets[arm][sample] = sets
            per_arm[arm] = score(gold, pred, universe) | {"invalid_outputs": invalid}
        per_arm["QREST_MISTRAL_PT6"] = score(gold, baseline_pred, universe)
        sample_data[sample] = per_arm

    differences = [sample_data[s]["DEFAULT"]["f1"] - sample_data[s]["PT6"]["f1"] for s in sorted(sample_data)]
    summaries = {}
    for arm in (*runs, "QREST_MISTRAL_PT6"):
        vals = [sample_data[s][arm] for s in sorted(sample_data)]
        sums = {k: sum(row[k] for row in vals) for k in ("tp", "fp", "fn", "tn")}
        tp, fp, fn, tn = (sums[k] for k in ("tp", "fp", "fn", "tn"))
        p, r = (tp/(tp+fp) if tp+fp else 0.0), (tp/(tp+fn) if tp+fn else 0.0)
        sums.update(precision=p, recall=r, pooled_f1=2*p*r/(p+r) if p+r else 0,
                    mean_sample_f1=statistics.mean(row["f1"] for row in vals))
        if arm != "QREST_MISTRAL_PT6":
            d = [sample_data[s][arm]["f1"] - sample_data[s]["QREST_MISTRAL_PT6"]["f1"] for s in sorted(sample_data)]
            sums.update(valid_output_rate=valid_count[arm]/outputs[arm], unknown_ids=unknown[arm],
                        cost_usd=aggregate_cost[arm], mean_latency_seconds=statistics.mean(latency[arm]) if latency[arm] else None,
                        f1_difference_vs_qrest_mistral=statistics.mean(d),
                        difference_vs_qrest_mistral_95pct_ci=bootstrap(d))
        summaries[arm] = sums
    agreement = {"requirements": 0, "exact_set_agreement": 0, "jaccard_sum": 0.0}
    for sample in sorted(sample_data):
        for req in pred_sets["DEFAULT"][sample]:
            a, b = pred_sets["DEFAULT"][sample][req], pred_sets["PT6"][sample][req]
            union = a | b
            agreement["requirements"] += 1
            agreement["exact_set_agreement"] += a == b
            agreement["jaccard_sum"] += len(a & b)/len(union) if union else 1.0
    agreement["exact_set_agreement_rate"] = agreement["exact_set_agreement"]/agreement["requirements"]
    agreement["mean_jaccard"] = agreement["jaccard_sum"]/agreement["requirements"]
    result = {"complete": True, "dataset": f"Q-REST-at {dataset}, ten official samples",
              "cases_per_arm": {k: len(v) for k, v in runs.items()}, "sample_count": len(sample_data),
              "total_candidate_pairs": sum(manifest["samples"][s]["pair_count"] for s in sample_data),
              "aggregate": summaries, "default_minus_pt6_mean_sample_f1": statistics.mean(differences),
              "paired_95pct_sample_cluster_bootstrap_ci": bootstrap(differences),
              "per_sample_differences": dict(zip(sorted(sample_data), differences)),
              "prediction_agreement": agreement, "sample_metrics": sample_data,
              "interpretation": "Same-model prompt-package difference on a second corpus. The prompts are Q-REST-at prior art; this does not establish a novel ReqTest method or general superiority."}
    output_stem = "bths" if dataset == "BTHS" else "healthwatcher"
    report_name = "BTHS_REPORT.md" if dataset == "BTHS" else "HEALTHWATCHER_REPORT.md"
    (OUT / f"{output_stem}-analysis.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    lines = [f"# Q-REST-at {dataset} prompt comparison", "", f"Complete: **True** ({expected} cases/arm; 10 samples)", "",
             "| Arm | Mean sample F1 | Pooled F1 | Precision | Recall | Valid outputs | Cost USD | Difference vs published Mistral |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for arm in (*runs, "QREST_MISTRAL_PT6"):
        x = summaries[arm]
        lines.append(f"| {arm} | {x['mean_sample_f1']:.3f} | {x['pooled_f1']:.3f} | {x['precision']:.3f} | {x['recall']:.3f} | {x.get('valid_output_rate',1):.3f} | {x.get('cost_usd',0):.4f} | {x.get('f1_difference_vs_qrest_mistral',0):+.3f} |")
    lo, hi = result["paired_95pct_sample_cluster_bootstrap_ci"]
    lines += ["", f"DEFAULT minus PT6 mean sample F1: {statistics.mean(differences):+.3f}; paired 95% sample-cluster bootstrap CI [{lo:+.3f}, {hi:+.3f}].",
              f"Exact per-requirement set agreement: {agreement['exact_set_agreement_rate']:.3f}; mean Jaccard {agreement['mean_jaccard']:.3f}.",
              "", result["interpretation"], ""]
    (OUT / report_name).write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
