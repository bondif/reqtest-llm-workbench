"""Score the AMINA evidence gate against its pinned mappings and Q-REST baseline."""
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
BASELINE_ROOT = "out/RQ1_RQ2_full_PT6/out/MIS_NONE_AMINA/2025-05-24/00_14_26"
ARMS = ("QREST_MISTRAL", "GROQ_PT6", "GROQ_PRE_GATE", "GROQ_EVIDENCE_GATE")


def csv_rows(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def metric(counts):
    tp, fp, fn = counts
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": p, "recall": r,
            "f1": 2*p*r/(p+r) if p+r else 0.0}


def main():
    manifest = json.loads((CACHE / "amina-manifest.json").read_text(encoding="utf-8"))
    generated = {}
    checkpoint = OUT / "generations-AMINA-evidence.jsonl"
    if checkpoint.exists():
        for line in checkpoint.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                generated[(row["sample_id"], row["requirement_id"])] = row
    pt6 = {}
    pt6_checkpoint = OUT / "generations-AMINA.jsonl"
    if pt6_checkpoint.exists():
        for line in pt6_checkpoint.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                pt6[(row["sample_id"], row["requirement_id"])] = row
    expected = sum(s["requirements"] for s in manifest["samples"].values())
    complete = len(generated) == expected and all(x.get("error") is None for x in generated.values())
    pt6_complete = len(pt6) == expected and all(x.get("error") is None for x in pt6.values())
    by_sample = {}
    keys_by_sample = {}
    gate_summary = Counter()
    valid = 0
    spend = 0.0
    pt6_spend = sum(float(row.get("cost_usd") or 0.0) for row in pt6.values())
    accepted_quote_n = 0
    input_quote_n = 0
    for sid in sorted(manifest["samples"]):
        base = CACHE / f"data/AMINA/{sid}"
        req_rows = csv_rows(base / "RE.csv")
        tests = {x["ID"].strip() for x in csv_rows(base / "ST.csv")}
        mapping_rows = csv_rows(base / "mapping.csv")
        req_field = "Req ID" if mapping_rows and "Req ID" in mapping_rows[0] else "Req IDs"
        gold_all = set()
        for row in mapping_rows:
            req = row.get(req_field, "").strip()
            gold_all.update((req, x.strip()) for x in row.get("Test ID", "").split(",") if req and x.strip())
        baseline_rel = f"{BASELINE_ROOT}/{sid}/res.json"
        published = json.loads((CACHE / baseline_rel).read_text(encoding="utf-8"))["data"]["links"]
        sample = {}
        for req in req_rows:
            rid = req["ID"].strip()
            text_key = (req.get("Feature", "").strip(), req.get("Description", "").strip())
            gold = {t for r, t in gold_all if r == rid}
            baseline = set(published.get(rid, [])) & tests
            pt6_item = pt6.get((sid, rid))
            pt6_ids = pt6_item.get("parsed_ids") if pt6_item else None
            pt6_pred = {t for t in pt6_ids if t in tests} if isinstance(pt6_ids, list) else set()
            item = generated.get((sid, rid))
            if item:
                valid += int(bool(item.get("valid_schema")))
                spend += float(item.get("cost_usd") or 0.0)
                for name, count in (item.get("gate") or {}).items():
                    if isinstance(count, int):
                        gate_summary[name] += count
                accepted_quote_n += int((item.get("gate") or {}).get("accepted", 0))
                input_quote_n += int((item.get("gate") or {}).get("input_links", 0))
            pre = set(item.get("pre_gate_ids", [])) & tests if item else set()
            gate = set(item.get("accepted_ids", [])) & tests if item else set()
            def counts(pred):
                return (len(gold & pred), len(pred - gold), len(gold - pred))
            sample[rid] = {"text_key": text_key,
                           "counts": {"QREST_MISTRAL": counts(baseline),
                                      "GROQ_PT6": counts(pt6_pred),
                                      "GROQ_PRE_GATE": counts(pre),
                                      "GROQ_EVIDENCE_GATE": counts(gate)}}
        by_sample[sid] = sample
        keys_by_sample[sid] = sorted({v["text_key"] for v in sample.values()})

    totals = {arm: [0, 0, 0] for arm in ARMS}
    per_sample = {}
    for sid, sample in by_sample.items():
        per_sample[sid] = {}
        for arm in ARMS:
            c = tuple(sum(item["counts"][arm][i] for item in sample.values()) for i in range(3))
            per_sample[sid][arm] = metric(c)
            totals[arm] = [totals[arm][i] + c[i] for i in range(3)]
    pooled = {arm: metric(counts) for arm, counts in totals.items()}

    # Two-way cluster bootstrap over official sample folders and unique requirement texts.
    sample_ids = sorted(by_sample)
    text_keys = sorted({item["text_key"] for sample in by_sample.values() for item in sample.values()})
    rng = random.Random(20261019)
    contrasts = (("GROQ_EVIDENCE_GATE", "QREST_MISTRAL"),
                 ("GROQ_EVIDENCE_GATE", "GROQ_PT6"),
                 ("GROQ_EVIDENCE_GATE", "GROQ_PRE_GATE"))
    draw_names = tuple(f"{left}-{right}_{outcome}" for left, right in contrasts
                       for outcome in ("precision", "recall", "f1"))
    draws = {name: [] for name in draw_names}
    for _ in range(10000):
        selected_samples = rng.choices(sample_ids, k=len(sample_ids))
        text_weights = Counter(rng.choices(text_keys, k=len(text_keys)))
        sums = {arm: [0, 0, 0] for arm in ARMS}
        for sid in selected_samples:
            sample = by_sample[sid]
            for item in sample.values():
                mult = text_weights[item["text_key"]]
                for arm in ARMS:
                    for i in range(3):
                        sums[arm][i] += mult * item["counts"][arm][i]
        m = {arm: metric(vals) for arm, vals in sums.items()}
        for left, right in contrasts:
            for outcome in ("precision", "recall", "f1"):
                draws[f"{left}-{right}_{outcome}"].append(m[left][outcome] - m[right][outcome])
    ci = {}
    for name, vals in draws.items():
        vals.sort()
        ci[name] = [vals[249], vals[9749]]
    result = {"complete": complete and pt6_complete,
              "evidence_arm_complete": complete, "pt6_control_complete": pt6_complete,
              "dataset": "Q-REST-at AMINA, ten official sample folders",
              "expected_cases": expected, "observed_rows": len(generated),
              "unique_requirement_texts": len(text_keys),
              "repeated_requirement_text_occurrences": expected - len(text_keys),
              "pooled": pooled, "per_sample": per_sample,
              "primary_contrast": {"difference": pooled["GROQ_EVIDENCE_GATE"]["precision"] - pooled["QREST_MISTRAL"]["precision"],
                                   "two_way_cluster_bootstrap_95pct_ci": ci["GROQ_EVIDENCE_GATE-QREST_MISTRAL_precision"]},
              "two_way_cluster_bootstrap_95pct_ci": ci,
              "evidence_gate": {"summary_counts": dict(gate_summary),
                                "accepted_link_fraction_of_parsed_links": accepted_quote_n / input_quote_n if input_quote_n else 0.0,
                                "schema_valid_rate": valid / expected if expected else 0.0,
                                "cost_usd": spend},
              "pt6_control": {"model": "openai/gpt-oss-20b via Groq", "prompt": "pinned Q-REST-at PT6",
                              "completion_token_cap": 512, "cost_usd": pt6_spend,
                              "system_prompt_sha256": __import__("hashlib").sha256((CACHE / "prompts/system/list/PT6.txt").read_bytes()).hexdigest(),
                              "user_prompt_sha256": __import__("hashlib").sha256((CACHE / "prompts/user/list/PT6.txt").read_bytes()).hexdigest()},
              "evidence_arm_config": {"model": "openai/gpt-oss-20b via Groq", "completion_token_cap": 2048,
                                      "temperature": 0.1, "reasoning_effort": "low", "rag": False,
                                      "chain_of_thought_requested": False},
              "bootstrap": {"replicates": 10000, "seed": 20261019,
                            "design": "Resample the ten official folders and unique Feature/Description texts independently; aggregate TP/FP/FN before computing pooled metric contrasts. This sensitivity interval reflects repeated sample/text clusters, not independent projects."},
              "interpretation": "Exploratory single-corpus evaluation. Same-model GPT-OSS PT6 had the highest F1 (0.940); the evidence-output arm had higher precision but substantially lower recall, while its deterministic gate did not improve F1 over its own pre-gate links. Model, prompt, response format, and completion cap differ, so between-arm contrasts are not causal estimates and do not establish superiority or originality."}
    (OUT / "amina-evidence-analysis.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    lines = ["# AMINA evidence-gate evaluation", "",
             f"Evidence arm complete: **{complete}** ({len(generated)}/{expected} rows); same-model PT6 control complete: **{pt6_complete}** ({len(pt6)}/{expected} rows). There are {len(text_keys)} unique requirement texts across ten sample folders.", "",
             "| Arm | Precision | Recall | F1 | TP | FP | FN |", "|---|---:|---:|---:|---:|---:|---:|"]
    for arm in ARMS:
        x = pooled[arm]
        lines.append(f"| {arm} | {x['precision']:.3f} | {x['recall']:.3f} | {x['f1']:.3f} | {x['tp']} | {x['fp']} | {x['fn']} |")
    lo, hi = ci["GROQ_EVIDENCE_GATE-QREST_MISTRAL_precision"]
    pt6_effect = pooled["GROQ_EVIDENCE_GATE"]["precision"] - pooled["GROQ_PT6"]["precision"]
    pt6_lo, pt6_hi = ci["GROQ_EVIDENCE_GATE-GROQ_PT6_precision"]
    pt6_f1_effect = pooled["GROQ_EVIDENCE_GATE"]["f1"] - pooled["GROQ_PT6"]["f1"]
    pt6_f1_lo, pt6_f1_hi = ci["GROQ_EVIDENCE_GATE-GROQ_PT6_f1"]
    pre_f1 = pooled["GROQ_EVIDENCE_GATE"]["f1"] - pooled["GROQ_PRE_GATE"]["f1"]
    pre_lo, pre_hi = ci["GROQ_EVIDENCE_GATE-GROQ_PRE_GATE_f1"]
    lines += ["", f"Primary pooled precision difference (evidence gate minus published baseline): {result['primary_contrast']['difference']:+.3f}; two-way cluster bootstrap 95% CI [{lo:+.3f}, {hi:+.3f}].",
              f"Same-model secondary contrast (evidence gate minus GPT-OSS 20B with published PT6 prompt): {pt6_effect:+.3f}; two-way cluster bootstrap 95% CI [{pt6_lo:+.3f}, {pt6_hi:+.3f}].",
              f"Same-model F1 difference for that contrast: {pt6_f1_effect:+.3f}; two-way cluster bootstrap 95% CI [{pt6_f1_lo:+.3f}, {pt6_f1_hi:+.3f}].",
              f"Evidence gate minus its own pre-gate link set: pooled F1 {pre_f1:+.3f}; two-way cluster bootstrap 95% CI [{pre_lo:+.3f}, {pre_hi:+.3f}].",
              f"Evidence gate accepted {accepted_quote_n}/{input_quote_n} parsed link rows; valid JSON schema rate {valid}/{expected}. Groq spend: evidence arm ${spend:.6f}, PT6 control ${pt6_spend:.6f}.", "",
              result["interpretation"], ""]
    (OUT / "AMINA_EVIDENCE_REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
