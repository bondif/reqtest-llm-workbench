from __future__ import annotations

import json
import math
import random
from datetime import datetime, timezone
from pathlib import Path
from .metrics import aggregate, evaluate_one


def score_outputs(outputs):
    scored = []
    for row in outputs:
        result = evaluate_one(row.get("raw_output", ""), row["id"], row.get("reference_test", ""), row.get("requirement", ""))
        meta = row.get("meta", {})
        usage = meta.get("usage", {}) if isinstance(meta, dict) else {}
        result["latency_seconds"] = float(meta.get("latency_seconds", 0)) if isinstance(meta, dict) else 0.0
        result["prompt_tokens"] = int(usage.get("prompt_tokens", 0)) if isinstance(usage, dict) else 0
        result["completion_tokens"] = int(usage.get("completion_tokens", 0)) if isinstance(usage, dict) else 0
        scored.append(row | {"metrics": result})
    return scored, aggregate([row["metrics"] for row in scored])


def write_report(scored, summary, path, metadata=None):
    report = {"schema_version": "1.0", "created_utc": datetime.now(timezone.utc).isoformat(),
              "metadata": metadata or {}, "summary": summary, "items": scored,
              "metric_notes": {
                  "traceability": "structural compliance: emitted requirement IDs match input ID; does not prove semantic coverage",
                  "reference_token_f1": "lexical overlap with a dataset-provided test implementation; not a correctness measure",
                  "assertion_rate": "fraction of generated specifications with a non-empty assertion field; not executable validation",
              }}
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def compare_reports(path_a, path_b, n_bootstrap=5000, seed=73):
    """Paired percentile-bootstrap intervals for metric differences (B minus A)."""
    a = json.loads(Path(path_a).read_text(encoding="utf-8"))
    b = json.loads(Path(path_b).read_text(encoding="utf-8"))
    amap = {str(row["id"]): row["metrics"] for row in a.get("items", [])}
    bmap = {str(row["id"]): row["metrics"] for row in b.get("items", [])}
    ids = sorted(amap.keys() & bmap.keys())
    if not ids:
        raise ValueError("Reports contain no shared item IDs for paired comparison")
    keys = sorted(set.intersection(*(set(amap[i]) & set(bmap[i]) for i in ids)) - {"warnings"})
    rng = random.Random(seed)
    comparisons = {}
    for key in keys:
        paired = [float(bmap[i].get(key, 0)) - float(amap[i].get(key, 0)) for i in ids]
        samples = []
        for _ in range(max(100, n_bootstrap)):
            samples.append(sum(paired[rng.randrange(len(paired))] for _ in paired) / len(paired))
        samples.sort()
        low = samples[int(.025 * (len(samples) - 1))]
        high = samples[int(.975 * (len(samples) - 1))]
        comparisons[key] = {"mean_difference_b_minus_a": sum(paired) / len(paired), "bootstrap_95_ci": [low, high]}
    return {"paired_n": len(ids), "report_a": str(path_a), "report_b": str(path_b), "bootstrap_replicates": max(100, n_bootstrap),
            "bootstrap_seed": seed, "interpretation": "descriptive paired percentile-bootstrap intervals; not a substitute for preregistration or multiplicity control",
            "metrics": comparisons}
