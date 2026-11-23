"""Score ReqTest and pinned Q-REST-at predictions on identical binary link pairs."""
from __future__ import annotations

import csv
import json
from pathlib import Path
import random
import statistics

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data/cache/qrest-trace-link"
OUT = ROOT / "results/qrest-trace-link"


def rows_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def metrics(gold, pred, universe):
    tp = len(gold & pred)
    fp = len(pred - gold)
    fn = len(gold - pred)
    tn = len(universe) - tp - fp - fn
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    specificity = tn / (tn + fp) if tn + fp else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": precision,
            "recall": recall, "f1": f1, "balanced_accuracy": (recall + specificity) / 2}


def main():
    checkpoint = OUT / "generations.jsonl"
    if not checkpoint.exists():
        raise SystemExit("No generations.jsonl found")
    generations = {}
    for line in checkpoint.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            generations[(row["sample_id"], row["requirement_id"])] = row
    manifest = json.loads((CACHE / "manifest.json").read_text(encoding="utf-8"))
    sample_results = {}
    total_valid = total_outputs = total_unknown_ids = 0
    for sample in sorted(manifest["samples"]):
        base = CACHE / f"data/Mozilla/{sample}"
        reqs = {r["ID"] for r in rows_csv(base / "RE.csv")}
        tests = {r["ID"] for r in rows_csv(base / "ST.csv")}
        gold = {(r["Req ID"].strip(), r["Test ID"].strip()) for r in rows_csv(base / "mapping.csv") if r["Test ID"].strip()}
        universe = {(r, t) for r in reqs for t in tests}
        qrest = json.loads((CACHE / manifest["baseline_paths"][sample]).read_text(encoding="utf-8")) if "baseline_paths" in manifest else None
        if qrest is None:
            # Pinned path is recorded in the preparation script and stable at the pinned commit.
            qrest_path = CACHE / f"out/RQ1_RQ2_full_PT6/out/MIS_NONE_MOZILLA/2025-05-24/15_37_15/{sample}/res.json"
            qrest = json.loads(qrest_path.read_text(encoding="utf-8"))
        base_pred = {(r, t) for r, links in qrest["data"]["links"].items() for t in links}
        pred = set()
        invalid_lists = 0
        unknown = 0
        exact = 0
        for req in reqs:
            row = generations.get((sample, req))
            links = row.get("parsed_ids") if row else None
            if not isinstance(links, list):
                invalid_lists += 1
                links = []
            unknown += sum(t not in tests for t in links)
            links = {t for t in links if t in tests}
            pred.update((req, t) for t in links)
            exact += links == {t for r, t in gold if r == req}
        total_outputs += len(reqs)
        total_valid += len(reqs) - invalid_lists
        total_unknown_ids += unknown
        sample_results[sample] = {
            "qrest_at": metrics(gold, base_pred, universe),
            "reqtest": metrics(gold, pred, universe),
            "reqtest_exact_mapping_rate": exact / len(reqs),
            "reqtest_invalid_output_count": invalid_lists,
            "reqtest_unknown_id_count": unknown,
            "cases": len(reqs), "candidate_tests": len(tests), "gold_links": len(gold),
        }
    qf1 = [v["qrest_at"]["f1"] for v in sample_results.values()]
    rf1 = [v["reqtest"]["f1"] for v in sample_results.values()]
    diffs = [b - a for a, b in zip(qf1, rf1)]
    rng = random.Random(20261012)
    boots = []
    for _ in range(10000):
        ix = [rng.randrange(len(diffs)) for _ in diffs]
        boots.append(statistics.mean(diffs[i] for i in ix))
    boots.sort()
    def quantile(p): return boots[min(len(boots)-1, int(p * len(boots)))]
    combined = {}
    for arm in ("qrest_at", "reqtest"):
        vals = [v[arm] for v in sample_results.values()]
        summed = {k: sum(x[k] for x in vals) for k in ("tp", "fp", "fn", "tn")}
        tp, fp, fn, tn = (summed[k] for k in ("tp", "fp", "fn", "tn"))
        p = tp/(tp+fp) if tp+fp else 0
        r = tp/(tp+fn) if tp+fn else 0
        summed.update(precision=p, recall=r, f1=2*p*r/(p+r) if p+r else 0,
                      balanced_accuracy=((r + tn/(tn+fp) if tn+fp else r)/2))
        summed["equal_sample_mean_f1"] = statistics.mean(x["f1"] for x in vals)
        combined[arm] = summed
    result = {"benchmark": "Q-REST-at Mozilla ten official samples; binary requirement-test links",
              "sample_count": len(sample_results), "complete_generations": len(generations),
              "expected_generations": 250, "complete": len(generations) == 250,
              "protocol_deviation": "Invalid output rows are scored as empty predictions; unknown IDs are discarded and reported.",
              "samples": sample_results, "aggregate": combined,
              "paired_sample_mean_f1_difference_reqtest_minus_qrest_at": statistics.mean(diffs),
              "paired_sample_cluster_bootstrap_95pct_percentile_ci": [quantile(.025), quantile(.975)],
              "bootstrap_replicates": 10000, "bootstrap_seed": 20261012,
              "valid_output_rate": total_valid / total_outputs if total_outputs else None,
              "unknown_predicted_ids": total_unknown_ids}
    (OUT / "analysis.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    lines = ["# Q-REST-at trace-link evaluation", "",
             f"Complete: **{result['complete']}** ({len(generations)}/250 cases)", "",
             "Primary endpoint is equal-sample mean link-level F1; all sample-specific candidate pairs are scored.", "",
             "| Arm | Pooled precision | Pooled recall | Pooled F1 | Equal-sample mean F1 |",
             "|---|---:|---:|---:|---:|"]
    for arm, label in (("qrest_at", "Published Q-REST-at Mistral"), ("reqtest", "ReqTest Groq GPT-OSS 20B")):
        x = combined[arm]
        lines.append(f"| {label} | {x['precision']:.3f} | {x['recall']:.3f} | {x['f1']:.3f} | {x['equal_sample_mean_f1']:.3f} |")
    lines.extend(["", f"Paired equal-sample F1 difference (ReqTest − Q-REST-at): {statistics.mean(diffs):.3f}; 95% sample-cluster bootstrap percentile CI [{quantile(.025):.3f}, {quantile(.975):.3f}].",
                  f"Valid list output rate: {result['valid_output_rate']:.3f}; unknown predicted IDs: {total_unknown_ids}.",
                  "", "This is a cross-model, dataset-specific comparison. It cannot establish general superiority or method novelty. Invalid lists score as empty predictions; this rule should be treated as an analysis limitation.", ""])
    (OUT / "REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines).replace("−", "-"))


if __name__ == "__main__":
    main()
