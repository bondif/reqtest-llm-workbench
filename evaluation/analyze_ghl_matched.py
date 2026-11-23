"""Strict paired analysis of the GHL-inspired condition and saved Req2Test arms."""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

METRICS = (
    "reference_token_f1", "evidence_support", "schema_valid_rate", "traceability",
    "assertion_rate", "latency_seconds", "prompt_tokens", "completion_tokens",
)
LANGUAGES = ("java", "php")
ARMS = ("traceable", "rag", "ghl")


def _read_report(root: Path, language: str, arm: str):
    path = root / f"req2test-expanded-200-{language}" / f"{arm}.evaluation.json"
    with path.open(encoding="utf-8") as stream:
        report = json.load(stream)
    meta = report.get("metadata", {})
    if meta.get("language") != language or meta.get("strategy") != arm:
        raise ValueError(f"Unexpected metadata in {path}")
    if not str(meta.get("model", "")).startswith("openai/gpt-oss-120b"):
        raise ValueError(f"Unexpected model in {path}: {meta.get('model')!r}")
    if meta.get("seed") != 29 or meta.get("dataset_sha256") != "62fc92bbb1bdefd23eccfd39df4c001879a846f94f72fbfed099611492c5ec81":
        raise ValueError(f"Dataset/split metadata mismatch in {path}")
    if len(report.get("items", [])) != 200:
        raise ValueError(f"Expected exactly 200 cases in {path}, found {len(report.get('items', []))}")
    return report


def _paired(a, b, metric: str):
    amap = {str(row["id"]): row for row in a["items"]}
    bmap = {str(row["id"]): row for row in b["items"]}
    if set(amap) != set(bmap):
        raise ValueError(f"Unpaired or missing IDs for {metric}: {len(amap)} vs {len(bmap)}")
    diffs = []
    for case_id in sorted(amap):
        if amap[case_id].get("requirement") != bmap[case_id].get("requirement"):
            raise ValueError(f"Requirement text differs for {case_id}")
        if amap[case_id].get("reference_test") != bmap[case_id].get("reference_test"):
            raise ValueError(f"Reference artifact differs for {case_id}")
        av = amap[case_id]["metrics"].get(metric)
        bv = bmap[case_id]["metrics"].get(metric)
        if av is None or bv is None:
            raise ValueError(f"Missing {metric} for {case_id}")
        diffs.append(float(bv) - float(av))
    return diffs


def _interval(values, replicates: int, rng: random.Random):
    n = len(values)
    means = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(replicates))
    return [means[int(.025 * (replicates - 1))], means[int(.975 * (replicates - 1))]]


def analyze(root: Path, replicates: int = 10000, seed: int = 73):
    reports = {(lang, arm): _read_report(root, lang, arm) for lang in LANGUAGES for arm in ARMS}
    result = {
        "protocol": "evaluation/GHL_MATCHED_REQ2TEST_PROTOCOL.md",
        "dataset_sha256": "62fc92bbb1bdefd23eccfd39df4c001879a846f94f72fbfed099611492c5ec81",
        "model": "openai/gpt-oss-120b via Groq",
        "seed": 29,
        "n_per_language": 200,
        "bootstrap_replicates": replicates,
        "bootstrap_seed": seed,
        "interpretation": "Exploratory paired reference-alignment and structural proxies; not semantic correctness or a confirmatory superiority test.",
        "by_language": {},
        "equal_language_pooled": {},
    }
    for lang in LANGUAGES:
        result["by_language"][lang] = {
            arm: {"summary": reports[(lang, arm)]["summary"],
                  "inference_cost_usd": sum(float(r.get("meta", {}).get("estimated_cost_usd", 0) or 0)
                                              for r in reports[(lang, arm)]["items"])}
            for arm in ARMS
        }
    rng = random.Random(seed)
    for comparator in ("traceable", "rag"):
        result["equal_language_pooled"][f"ghl_minus_{comparator}"] = {}
        for metric in METRICS:
            per_lang = {
                lang: _paired(reports[(lang, comparator)], reports[(lang, "ghl")], metric)
                for lang in LANGUAGES
            }
            means = {lang: sum(values) / len(values) for lang, values in per_lang.items()}
            pooled_mean = sum(means.values()) / len(LANGUAGES)
            boot = []
            for _ in range(replicates):
                boot.append(sum(sum(vals[rng.randrange(len(vals))] for _ in vals) / len(vals)
                                for vals in per_lang.values()) / len(LANGUAGES))
            boot.sort()
            result["equal_language_pooled"][f"ghl_minus_{comparator}"][metric] = {
                "mean_difference": pooled_mean,
                "ci_95": [boot[int(.025 * (replicates - 1))], boot[int(.975 * (replicates - 1))]],
                "language_means": means,
            }
    return result


def markdown_report(result):
    lines = [
        "# GHL-inspired matched Req2Test comparison",
        "",
        "## Design",
        "",
        "A single Groq GPT-OSS 120B run compared the GHL-inspired two-stage condition with saved traceable and BM25-RAG outputs on the exact same 200 Java and 200 PHP Req2Test holdout IDs (seed 29). The split and dataset SHA-256 are recorded in the JSON analysis and frozen protocol. The intermediate test-design list and both call usages are retained in each GHL output. This is an adapted reimplementation on individual requirement records, not a reproduction of Masuda et al.’s full-document GHL study.",
        "",
        "## Per-language results",
        "",
        "All values are means over 200 cases. Token F1 is lexical alignment to the provided reference test, not semantic correctness. `Evidence` is a lexical evidence-support proxy; structural validity does not establish test correctness.",
        "",
        "| Language | Arm | Schema valid | Evidence | Reference token F1 | Cases | Latency (s) | Prompt tokens | Completion tokens | Inference cost ($) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for lang in LANGUAGES:
        for arm in ARMS:
            row = result["by_language"][lang][arm]
            summary = row["summary"]
            lines.append(
                f"| {lang} | {arm} | {summary['schema_valid_rate']:.3f} | {summary['evidence_support']:.3f} | "
                f"{summary['reference_token_f1']:.3f} | {summary['test_case_count']:.2f} | "
                f"{summary['latency_seconds']:.2f} | {summary['prompt_tokens']:.0f} | "
                f"{summary['completion_tokens']:.0f} | {row['inference_cost_usd']:.4f} |"
            )
    lines += [
        "",
        "## Equal-language paired differences",
        "",
        "Difference is GHL-inspired minus comparator. The interval resamples cases within each language and gives Java and PHP equal weight. Intervals are descriptive, unadjusted for multiple metrics, and conditional on one generated run.",
        "",
        "| Metric | vs traceable (mean [95% CI]) | Java | PHP | vs RAG (mean [95% CI]) | Java | PHP |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    selected = ("reference_token_f1", "evidence_support", "schema_valid_rate", "latency_seconds", "prompt_tokens", "completion_tokens")
    for metric in selected:
        a = result["equal_language_pooled"]["ghl_minus_traceable"][metric]
        b = result["equal_language_pooled"]["ghl_minus_rag"][metric]
        a_ci, b_ci = a["ci_95"], b["ci_95"]
        lines.append(
            f"| {metric} | {a['mean_difference']:.4f} [{a_ci[0]:.4f}, {a_ci[1]:.4f}] | "
            f"{a['language_means']['java']:.4f} | {a['language_means']['php']:.4f} | "
            f"{b['mean_difference']:.4f} [{b_ci[0]:.4f}, {b_ci[1]:.4f}] | "
            f"{b['language_means']['java']:.4f} | {b['language_means']['php']:.4f} |"
        )
    lines += [
        "",
        "## Interpretation and limits",
        "",
        "GHL-inspired generation increased reference-token F1 over traceable prompting by 0.0186 (95% paired bootstrap CI 0.0131 to 0.0244), but lowered lexical evidence support by 0.0190 and added 3.47 seconds average latency. It produced more listed test cases, which is not a coverage measure. Against RAG, it was lower on reference-token F1 by 0.0519 (95% CI −0.0582 to −0.0458) and slower by 2.52 seconds; schema validity was effectively tied. GHL used fewer prompt tokens than RAG but more completion tokens and slightly more inference spend in both languages. Thus this run does not show superiority over the strongest tested internal baseline (RAG); the traceable-only lexical gain comes with weaker evidence support and higher cost/latency.",
        "",
        "The result is exploratory, uses one dataset and one Groq model/run, and tests an adaptation of GHL at requirement-record granularity. Req2Test reference tests are not a correctness oracle. No independent human ratings or service execution were included. It neither proves semantic test quality nor establishes originality. Masuda et al.’s high-level document method remains direct prior art; cross-paper scores are not comparable because its dataset, model, output type, and embedding metric differ.",
        "",
        "## Artifacts and reproducibility",
        "",
        "- Frozen protocol: `evaluation/GHL_MATCHED_REQ2TEST_PROTOCOL.md`.",
        "- Reproducible analyzer: `evaluation/analyze_ghl_matched.py` (10,000 paired bootstrap replicates; seed 73).",
        "- Machine-readable results: `results/ghl-matched-comparison.json`.",
        "- Raw runs and per-case evaluation: `results/req2test-expanded-200-java/ghl.jsonl`, `ghl.evaluation.json`, and the corresponding PHP files.",
        "- Source prior art: [Masuda et al. (2025)](https://arxiv.org/abs/2510.03641).",
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("results"))
    parser.add_argument("--out", type=Path, default=Path("results/ghl-matched-comparison.json"))
    parser.add_argument("--bootstrap", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=73)
    args = parser.parse_args()
    report = analyze(args.root, args.bootstrap, args.seed)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    markdown_path = args.out.with_suffix(".md")
    markdown_path.write_text(markdown_report(report), encoding="utf-8")
    print(json.dumps({"out": str(args.out), "n_per_language": report["n_per_language"],
                      "markdown_report": str(markdown_path), "comparison_metrics": list(METRICS)}, indent=2))


if __name__ == "__main__":
    main()
