"""Post-hoc two-way sample/requirement cluster bootstrap for Q-REST studies.

This sensitivity analysis was added after discovering that official sample
folders repeat requirement IDs. It does not replace the originally frozen
sample-only analysis; it quantifies dependence the initial interval missed.
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path
import random
import statistics

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data/cache/qrest-trace-link"
OUT = ROOT / "results/qrest-trace-link"
BASELINE_ROOT_MOZILLA = "out/RQ1_RQ2_full_PT6/out/MIS_NONE_MOZILLA/2025-05-24/15_37_15"
BASELINE_ROOT_BTHS = "out/RQ1_RQ2_full_PT6/out/MIS_NONE_BTHS/2025-05-24/00_12_25"
ARMS = {
    "Mozilla": {"DEFAULT": "generations-default.jsonl", "PT6_run1": "generations.jsonl",
                "PT6_run2": "generations-run2.jsonl"},
    "BTHS": {"DEFAULT": "generations-BTHS-default.jsonl", "PT6": "generations-BTHS.jsonl"},
    "HealthWatcher": {"DEFAULT": "generations-HealthWatcher-default.jsonl",
                       "PT6": "generations-HealthWatcher.jsonl"},
}
BASELINES = {
    "Mozilla": ("MISTRAL_PT6", BASELINE_ROOT_MOZILLA),
    "BTHS": ("MISTRAL_PT6", BASELINE_ROOT_BTHS),
    "HealthWatcher": ("MISTRAL_PT6", "out/RQ1_RQ2_full_PT6/out/MIS_NONE_HW/2025-05-24/00_18_27"),
}
CONTRASTS = {
    "Mozilla": [("DEFAULT", "PT6_run1"), ("DEFAULT", "PT6_run2"),
                ("PT6_run1", "MISTRAL_PT6"), ("PT6_run2", "MISTRAL_PT6"),
                ("DEFAULT", "MISTRAL_PT6")],
    "BTHS": [("DEFAULT", "PT6"), ("DEFAULT", "MISTRAL_PT6"),
             ("PT6", "MISTRAL_PT6")],
    "HealthWatcher": [("DEFAULT", "PT6"), ("DEFAULT", "MISTRAL_PT6"),
                      ("PT6", "MISTRAL_PT6")],
}


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def generations(filename):
    data = {}
    for line in (OUT / filename).read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            data[(row["sample_id"], row["requirement_id"])] = row
    return data


def link_f1(counts):
    tp, fp, fn = counts
    p = tp/(tp+fp) if tp+fp else 0.0
    r = tp/(tp+fn) if tp+fn else 0.0
    return 2*p*r/(p+r) if p+r else 0.0


def prepare(dataset):
    manifest_name = {"Mozilla": "manifest.json", "BTHS": "bths-manifest.json",
                     "HealthWatcher": "healthwatcher-manifest.json"}[dataset]
    manifest = json.loads((CACHE / manifest_name).read_text(encoding="utf-8-sig"))
    arm_rows = {name: generations(path) for name, path in ARMS[dataset].items()}
    baseline_name, baseline_root = BASELINES[dataset]
    sample_counts = {}
    requirement_ids = set()
    req_occurrences = 0
    for sample in sorted(manifest["samples"]):
        base = CACHE / f"data/{dataset}/{sample}"
        req_rows = csv_rows(base / "RE.csv")
        testids = {r["ID"].strip() for r in csv_rows(base / "ST.csv")}
        mapping_rows = csv_rows(base / "mapping.csv")
        req_field = "Req ID" if mapping_rows and "Req ID" in mapping_rows[0] else "Req IDs"
        gold_all = set()
        for row in mapping_rows:
            req = row.get(req_field, "").strip()
            gold_all.update((req, t.strip()) for t in row.get("Test ID", "").split(",") if req and t.strip())
        rel = f"{baseline_root}/{sample}/res.json"
        published = json.loads((CACHE / rel).read_text(encoding="utf-8"))["data"]["links"]
        by_req = {}
        for reqrow in req_rows:
            req = reqrow["ID"].strip()
            requirement_ids.add(req)
            req_occurrences += 1
            gold = {t for r, t in gold_all if r == req}
            if not gold <= testids:
                raise SystemExit(f"{dataset}/{sample}/{req}: gold contains an unknown test")
            by_arm = {}
            for arm, data in arm_rows.items():
                item = data.get((sample, req))
                ids = item.get("parsed_ids") if item else None
                pred = {t for t in ids if t in testids} if isinstance(ids, list) else set()
                by_arm[arm] = (len(gold & pred), len(pred - gold), len(gold - pred))
            base_pred = set(published.get(req, []))
            by_arm[baseline_name] = (len(gold & base_pred), len(base_pred - gold), len(gold - base_pred))
            by_req[req] = by_arm
        sample_counts[sample] = by_req
    overlap = {"sample_requirement_occurrences": req_occurrences,
               "unique_requirement_ids": len(requirement_ids),
               "reused_requirement_ids": req_occurrences - len(requirement_ids),
               "sample_count": len(sample_counts)}
    return sample_counts, sorted(requirement_ids), overlap


def analyze(dataset, counts, reqids, overlap):
    sample_ids = sorted(counts)
    contrasts = CONTRASTS[dataset]
    point = {}
    observed_by_sample = {}
    for left, right in contrasts:
        diffs = {}
        for sample in sample_ids:
            lc = tuple(sum(v[left][i] for v in counts[sample].values()) for i in range(3))
            rc = tuple(sum(v[right][i] for v in counts[sample].values()) for i in range(3))
            diffs[sample] = link_f1(lc) - link_f1(rc)
        observed_by_sample[f"{left}-{right}"] = diffs
        point[f"{left}-{right}"] = statistics.mean(diffs.values())

    seed = {"Mozilla": 20261016, "BTHS": 20261017, "HealthWatcher": 20261018}[dataset]
    rng = random.Random(seed)
    draws = {name: [] for name in point}
    for _ in range(10000):
        selected_samples = rng.choices(sample_ids, k=len(sample_ids))
        req_weights = Counter(rng.choices(reqids, k=len(reqids)))
        for left, right in contrasts:
            name = f"{left}-{right}"
            sample_diffs = []
            for sample in selected_samples:
                arms = counts[sample]
                lc = [0, 0, 0]
                rc = [0, 0, 0]
                for req, multiplicity in req_weights.items():
                    if multiplicity == 0 or req not in arms:
                        continue
                    for i in range(3):
                        lc[i] += multiplicity * arms[req][left][i]
                        rc[i] += multiplicity * arms[req][right][i]
                sample_diffs.append(link_f1(lc) - link_f1(rc))
            draws[name].append(statistics.mean(sample_diffs))
    ci = {}
    for name, vals in draws.items():
        vals.sort()
        ci[name] = [vals[249], vals[9749]]
    return {"dependence_audit": overlap,
            "bootstrap_design": "Two-way cluster bootstrap resamples official sample folders and unique requirement IDs independently; multiplicities are applied to requirement-level TP/FP/FN contributions within each sampled folder.",
            "bootstrap_replicates": 10000, "seed": seed,
            "mean_sample_f1_differences": point,
            "two_way_cluster_bootstrap_95pct_ci": ci,
            "sample_specific_differences": observed_by_sample}


def main():
    results = {}
    for dataset in ("Mozilla", "BTHS", "HealthWatcher"):
        counts, reqids, overlap = prepare(dataset)
        results[dataset] = analyze(dataset, counts, reqids, overlap)
    (OUT / "cluster-sensitivity.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    lines = ["# Q-REST requirement-cluster sensitivity analysis", "",
             "Post-hoc dependence audit: ten official sample folders reuse requirement IDs, so sample-only bootstrap intervals can understate uncertainty. This two-way bootstrap resamples both sample folders and unique requirement IDs; it supplements rather than replaces the frozen original analyses.", ""]
    for dataset, result in results.items():
        ov = result["dependence_audit"]
        lines.extend([f"## {dataset}", "",
                      f"Sample requirement occurrences: {ov['sample_requirement_occurrences']}; unique requirement IDs: {ov['unique_requirement_ids']}; repeated occurrences: {ov['reused_requirement_ids']}.", "",
                      "| Contrast | Mean sample F1 difference | Two-way 95% cluster bootstrap CI |",
                      "|---|---:|---:|"])
        for contrast, estimate in result["mean_sample_f1_differences"].items():
            lo, hi = result["two_way_cluster_bootstrap_95pct_ci"][contrast]
            lines.append(f"| {contrast} | {estimate:+.3f} | [{lo:+.3f}, {hi:+.3f}] |")
        lines.append("")
    lines.append("Intervals are sensitivity estimates from three corpora with ten sample folders each; BTHS and HealthWatcher contain only eight and nine unique requirement IDs, so their cluster-level uncertainty remains poorly resolved. These results are not confirmatory evidence of general superiority or originality.")
    (OUT / "CLUSTER_SENSITIVITY_REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
