from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlparse
from . import __version__
from .data import LANGUAGES, load_records, partition_for_benchmark, reference_test, stream_split
from .evaluation import compare_reports, score_outputs, write_report
from .generate import run_generation, save_outputs
from .llm import ChatCompletions
from .metrics import evaluate_one
from .human import analyze_annotations, export_blinded
from .api_contract import lint_generated_test
from .alloy import generate_alloy_tests
from .budget import budget_status, reconcile_reservation
from .fallback import select_fallback, select_portfolio
from .diagnostics import source_evidence, execution_evidence


def _effective_cost_cap(model, base_url, requested):
    if requested is not None:
        return requested
    endpoint = base_url or os.getenv("REQTEST_BASE_URL") or ("https://api.groq.com/openai/v1" if os.getenv("GROQ_API_KEY") else "http://localhost:11434/v1")
    if urlparse(endpoint).hostname == "api.groq.com" and model in (
            "openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"):
        return float(os.getenv("REQTEST_MAX_COST_USD", "20"))
    return None


def _save_partial_benchmark(raw_path, outdir, strategy, metadata, expected_items, error, secrets=()):
    """Score streamed outputs after a benchmark arm aborts, labeling them incomplete."""
    raw_path = Path(raw_path)
    rows = []
    with raw_path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid checkpoint JSON at {raw_path}:{line_number}") from exc
    ids = [str(row.get("id", "")) for row in rows]
    if len(set(ids)) != len(ids):
        raise ValueError(f"Duplicate IDs in incomplete benchmark checkpoint {raw_path}")
    scored, summary = score_outputs(rows)
    safe_message = str(error)[:500]
    for secret in secrets:
        if secret:
            safe_message = safe_message.replace(str(secret), "[REDACTED]")
    incomplete_meta = metadata | {
        "run_status": "incomplete",
        "expected_items": expected_items,
        "completed_items": len(rows),
        "failure_type": type(error).__name__,
        "failure_message": safe_message,
    }
    outdir = Path(outdir)
    report_path = outdir / f"{strategy}.partial.evaluation.json"
    write_report(scored, summary, report_path, incomplete_meta)
    manifest = {
        "run_status": "incomplete",
        "strategy": strategy,
        "expected_items": expected_items,
        "completed_items": len(rows),
        "raw_outputs": str(raw_path),
        "partial_evaluation": str(report_path),
        "failure_type": type(error).__name__,
        "failure_message": safe_message,
        "metadata": incomplete_meta,
    }
    manifest_path = outdir / f"{strategy}.incomplete.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return manifest


_RESUME_FIELDS = ("model", "language", "strategy", "seed", "dataset_sha256", "implementation_sha256", "temperature",
                  "max_completion_tokens", "retrieval_corpus_size", "holdout_records_sampled", "endpoint_host",
                  "reqtest_version")


def _implementation_sha256(package_dir: str | Path | None = None) -> str:
    """Fingerprint package source so checkpoints cannot cross code revisions silently."""
    source_dir = Path(package_dir) if package_dir is not None else Path(__file__).resolve().parent
    digest = hashlib.sha256()
    source_files = sorted(source_dir.rglob("*.py"), key=lambda path: path.relative_to(source_dir).as_posix())
    for source in source_files:
        digest.update(source.relative_to(source_dir).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(source.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def _validate_resume_metadata(saved, expected):
    for key in _RESUME_FIELDS:
        if key not in saved or saved[key] != expected.get(key):
            raise ValueError(f"Cannot resume: checkpoint setting {key!r} is missing or differs")


def _read_checkpoint_outputs(raw_path, expected_rows, language, strategy):
    expected = {str(row["id"]): row for row in expected_rows}
    outputs = {}
    with Path(raw_path).open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid checkpoint JSON at {raw_path}:{line_number}") from exc
            row_id = str(row.get("id", ""))
            if row_id not in expected:
                raise ValueError(f"Checkpoint contains unexpected case ID {row_id!r}")
            if row_id in outputs:
                raise ValueError(f"Checkpoint contains duplicate case ID {row_id!r}")
            source = expected[row_id]
            if (row.get("requirement") != source["requirement"]
                    or row.get("reference_test") != reference_test(source, language)
                    or row.get("language") != language or row.get("strategy") != strategy):
                raise ValueError(f"Checkpoint content does not match current benchmark case {row_id}")
            outputs[row_id] = row
    return outputs


def _validate_completed_report(report_path, raw_path, metadata, expected_rows, language, strategy):
    if not Path(raw_path).is_file():
        raise ValueError(f"Cannot resume completed arm without its raw output file: {raw_path}")
    report = json.loads(Path(report_path).read_text(encoding="utf-8"))
    saved_meta = report.get("metadata", {})
    _validate_resume_metadata(saved_meta, metadata)
    if saved_meta.get("run_status", "complete") != "complete":
        raise ValueError(f"Evaluation report is not marked complete: {report_path}")
    outputs = _read_checkpoint_outputs(raw_path, expected_rows, language, strategy)
    expected_ids = {str(row["id"]) for row in expected_rows}
    if set(outputs) != expected_ids:
        raise ValueError(f"Completed output count does not match current holdout: {len(outputs)} of {len(expected_ids)}")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(prog="reqtest", description="Inference-only traceable requirement-to-test generation and evaluation")
    parser.add_argument("--version", action="version", version=f"reqtest {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)
    budget = commands.add_parser("budget", help="inspect or reconcile Groq project-budget reservations")
    budget_actions = budget.add_subparsers(dest="budget_action", required=True)
    budget_status_parser = budget_actions.add_parser("status", help="show committed spend, pending reservations, and headroom")
    budget_status_parser.add_argument("--ledger", help="project budget ledger path (defaults to REQTEST_TOTAL_BUDGET_LEDGER)")
    budget_reconcile = budget_actions.add_parser("reconcile", help="resolve one pending reservation after checking provider usage")
    budget_reconcile.add_argument("reservation_id")
    budget_reconcile.add_argument("--actual-cost-usd", type=float, required=True,
                                  help="actual provider cost to record; use 0 only when verified no charge occurred")
    budget_reconcile.add_argument("--note", required=True, help="audit note describing the provider-side verification")
    budget_reconcile.add_argument("--ledger", help="project budget ledger path (defaults to REQTEST_TOTAL_BUDGET_LEDGER)")
    inspect = commands.add_parser("inspect", help="inspect a JSONL, CSV, JSON, or Parquet dataset")
    inspect.add_argument("dataset")
    inspect.add_argument("--limit", type=int, default=0)
    split = commands.add_parser("split", help="create duplicate-resistant train and evaluation partitions")
    split.add_argument("dataset"); split.add_argument("--test-fraction", type=float, default=.2); split.add_argument("--seed", type=int, default=42); split.add_argument("--out", default="data/split")
    gen = commands.add_parser("generate", help="generate test specifications using an OpenAI-compatible inference endpoint")
    gen.add_argument("dataset"); gen.add_argument("--language", choices=LANGUAGES, default="java"); gen.add_argument("--strategy", choices=("basic", "traceable", "cot", "rag", "contract", "ghl"), default="traceable")
    gen.add_argument("--model", required=True); gen.add_argument("--base-url"); gen.add_argument("--api-key"); gen.add_argument("--limit", type=int, default=20)
    gen.add_argument("--corpus"); gen.add_argument("--seed", type=int, default=42); gen.add_argument("--temperature", type=float, default=0); gen.add_argument("--max-cost-usd", type=float, help="hard cap for supported Groq models; refuses calls that could exceed it")
    gen.add_argument("--max-completion-tokens", type=int, default=8192, help="maximum completion tokens reserved per inference call")
    gen.add_argument("--out", default="results/runs/latest.jsonl")
    alloy = commands.add_parser("alloy-generate", help="generate requirement-linked Alloy instance tests")
    alloy.add_argument("dataset", help="JSON prepared Alloy dataset containing models and requirements")
    alloy.add_argument("--model", required=True); alloy.add_argument("--base-url"); alloy.add_argument("--api-key")
    alloy.add_argument("--strategy", choices=("basic", "traceable"), default="traceable")
    alloy.add_argument("--primer", help="optional Alloy syntax/examples text used as prompt context")
    alloy.add_argument("--limit", type=int, default=0, help="requirements to generate; 0 uses all")
    alloy.add_argument("--temperature", type=float, default=0)
    alloy.add_argument("--max-cost-usd", type=float, help="cumulative hard cap for supported Groq models")
    alloy.add_argument("--max-completion-tokens", type=int, default=4000)
    alloy.add_argument("--out", default="results/alloy-generated.jsonl")
    ev = commands.add_parser("evaluate", help="score saved inference outputs")
    ev.add_argument("outputs"); ev.add_argument("--out", default="results/evaluation.json")
    bench = commands.add_parser("benchmark", help="paired prompt ablation on a duplicate-resistant holdout")
    bench.add_argument("dataset"); bench.add_argument("--language", choices=LANGUAGES, default="java")
    bench.add_argument("--strategies", nargs="+", choices=("basic", "traceable", "rag", "cot", "contract", "ghl"), default=("basic", "traceable", "rag", "cot"))
    bench.add_argument("--model", required=True); bench.add_argument("--base-url"); bench.add_argument("--api-key")
    bench.add_argument("--limit", type=int, default=40, help="number of held-out requirements; use 0 for all")
    bench.add_argument("--seed", type=int, default=42); bench.add_argument("--temperature", type=float, default=0)
    bench.add_argument("--max-cost-usd", type=float, help="hard cap for supported Groq models; refuses calls that could exceed it")
    bench.add_argument("--max-completion-tokens", type=int, default=8192, help="maximum completion tokens reserved per inference call")
    bench.add_argument("--retrieval-corpus-size", type=int, default=2000, help="training examples sampled as the RAG search corpus; 0 uses all eligible training records")
    bench.add_argument("--out", default="results/benchmark")
    bench.add_argument("--resume", action="store_true", help="resume incomplete arms and reuse compatible completed arms in the output directory")
    cmp = commands.add_parser("compare", help="paired bootstrap comparison of two evaluation reports")
    cmp.add_argument("report_a"); cmp.add_argument("report_b"); cmp.add_argument("--out", default="results/comparison.json"); cmp.add_argument("--bootstrap", type=int, default=5000)
    ann = commands.add_parser("annotation-template", help="combine and blind one or more condition outputs for human review")
    ann.add_argument("outputs", nargs="+"); ann.add_argument("--out", default="results/annotations.csv"); ann.add_argument("--key-out", default="results/unblinding-key.csv"); ann.add_argument("--seed", type=int, default=619)
    review = commands.add_parser("analyze-reviews", help="summarize human ratings and inter-rater agreement")
    review.add_argument("ratings"); review.add_argument("--out", default="results/review-analysis.json")
    lint = commands.add_parser("lint-contract", help="check generated source for obvious embedded OpenAPI contract mismatches")
    lint.add_argument("requirement", help="text file containing requirement and embedded OpenAPI specification")
    lint.add_argument("source", help="generated test source file")
    lint.add_argument("--api-base-url", help="expected API base URL supplied by the runner")
    lint.add_argument("--credential", action="append", default=[], help="credential environment variable explicitly supplied to the runner (repeatable)")
    diagnostic = commands.add_parser("diagnose", help="inspect Python test structure and saved pytest evidence")
    diagnostic.add_argument("source", help="generated Python file")
    diagnostic.add_argument("--requirement-id")
    diagnostic.add_argument("--pytest-output", help="saved pytest terminal output")
    diagnostic.add_argument("--returncode", type=int, help="recorded pytest process exit code")
    fallback = commands.add_parser("select-fallback", help="select saved API test suites using valid-reference execution only")
    fallback.add_argument("--traceable-run", required=True, help="RESTestBench output root for the traceable arm")
    fallback.add_argument("--contract-run", required=True, help="RESTestBench output root for the contract arm")
    fallback.add_argument("--service", required=True, help="RESTestBench service name, such as fastapi")
    fallback.add_argument("--out", required=True, help="new output directory for selected test files and provenance")
    portfolio = commands.add_parser("select-portfolio", help="select the first reference-valid suite across ordered RESTestBench runs")
    portfolio.add_argument("--run", dest="runs", action="append", required=True,
                           help="candidate run root, repeated in selection priority order; supply at least two")
    portfolio.add_argument("--service", required=True, help="RESTestBench service name, such as fastapi")
    portfolio.add_argument("--out", required=True, help="new output directory for selected test files and provenance")
    fallback.add_argument("--strict", action="store_true", help="require a recorded executed passing test and valid source")
    portfolio.add_argument("--strict", action="store_true", help="require a recorded executed passing test and valid source")
    args = parser.parse_args(argv)
    try:
        if args.command == "budget":
            if args.budget_action == "status":
                print(json.dumps(budget_status(args.ledger), indent=2))
            else:
                print(json.dumps(reconcile_reservation(
                    args.reservation_id, args.actual_cost_usd, args.note, args.ledger
                ), indent=2))
        elif args.command == "select-fallback":
            print(json.dumps(select_fallback(
                args.traceable_run, args.contract_run, args.service, args.out, strict=args.strict
            ), indent=2))
        elif args.command == "select-portfolio":
            print(json.dumps(select_portfolio(args.runs, args.service, args.out, strict=args.strict), indent=2))
        elif args.command == "inspect":
            rows = load_records(args.dataset, args.limit or None)
            print(json.dumps({"records": len(rows), "fields": sorted(set().union(*(r.keys() for r in rows)) if rows else set()), "languages": LANGUAGES,
                              "with_requirement": sum(bool(r["requirement"]) for r in rows)}, indent=2))
        elif args.command == "split":
            counts = stream_split(args.dataset, args.out, args.seed, args.test_fraction)
            print(json.dumps(counts | {"train_path": str(Path(args.out) / "train.jsonl"), "test_path": str(Path(args.out) / "test.jsonl"), "seed": args.seed}, indent=2))
        elif args.command == "generate":
            rows = load_records(args.dataset, args.limit)
            corpus = load_records(args.corpus) if args.corpus else None
            cost_cap = _effective_cost_cap(args.model, args.base_url, args.max_cost_usd)
            client = ChatCompletions(args.model, args.base_url, args.api_key, max_cost_usd=cost_cap,
                                     max_completion_tokens=args.max_completion_tokens)
            output_path = Path(args.out); output_path.parent.mkdir(parents=True, exist_ok=True)
            with output_path.open("w", encoding="utf-8") as stream:
                def checkpoint(row):
                    stream.write(json.dumps(row, ensure_ascii=False) + "\n"); stream.flush()
                outputs = run_generation(rows, client, args.language, args.strategy, corpus, args.temperature, on_output=checkpoint)
            print(json.dumps({"generated": len(outputs), "output": args.out, "model": args.model, "strategy": args.strategy,
                              "estimated_cost_usd": client.spent_usd if args.max_cost_usd is not None else None,
                              "cost_cap_usd": cost_cap}, indent=2))
        elif args.command == "alloy-generate":
            source = Path(args.dataset)
            dataset = json.loads(source.read_text(encoding="utf-8"))
            if not isinstance(dataset, list):
                raise ValueError("Alloy dataset must be a JSON array of models")
            total = sum(len(item.get("requirements", [])) for item in dataset)
            if args.limit < 0 or (args.limit and args.limit > total):
                raise ValueError(f"limit must be 0 or between 1 and {total}")
            primer = Path(args.primer).read_text(encoding="utf-8") if args.primer else ""
            cost_cap = _effective_cost_cap(args.model, args.base_url, args.max_cost_usd)
            client = ChatCompletions(args.model, args.base_url, args.api_key,
                                     max_cost_usd=cost_cap, max_completion_tokens=args.max_completion_tokens)
            output_path = Path(args.out)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            completed = errors = 0
            remaining = args.limit or total
            with output_path.open("w", encoding="utf-8") as stream:
                for example in dataset:
                    previous = []
                    for requirement in example.get("requirements", []):
                        if remaining <= 0:
                            break
                        requirement_id = f"{example.get('id', example.get('example', 'model'))}/{requirement['pred']}"
                        record = {"requirement_id": requirement_id, "model_id": example.get("id"),
                                  "example": example.get("example"), "model": example["model"],
                                  "requirement": requirement["description"], "strategy": args.strategy,
                                  "model_name": args.model, "temperature": args.temperature}
                        try:
                            generated, metadata = generate_alloy_tests(
                                client, requirement["description"], requirement_id, example["model"],
                                previous_requirements=previous, primer=primer, strategy=args.strategy,
                                temperature=args.temperature,
                            )
                            record.update(generated)
                            record.update({"status": "complete", "usage": metadata.get("usage"),
                                           "estimated_cost_usd": metadata.get("estimated_cost_usd"),
                                           "latency_seconds": metadata.get("latency_seconds")})
                            completed += 1
                        except Exception as exc:
                            record.update({"status": "error", "error_type": type(exc).__name__,
                                           "error": str(exc)[:1000]})
                            if hasattr(exc, "metadata"):
                                record["usage"] = exc.metadata.get("usage")
                                record["response_diagnostics"] = exc.diagnostics
                            errors += 1
                        stream.write(json.dumps(record, ensure_ascii=False) + "\n")
                        stream.flush()
                        print(f"{requirement_id} {record['status']}", flush=True)
                        previous.append(requirement["description"])
                        remaining -= 1
                    if remaining <= 0:
                        break
            print(json.dumps({"completed": completed, "errors": errors, "output": str(output_path),
                              "cumulative_model_spend_usd": client.spent_usd if cost_cap is not None else None,
                              "cumulative_project_spend_usd": client.project_spent_usd if cost_cap is not None else None,
                              "cost_cap_usd": cost_cap}, indent=2))
        elif args.command == "evaluate":
            rows = load_records(args.outputs)
            scored, summary = score_outputs(rows)
            report = write_report(scored, summary, args.out)
            print(json.dumps({"summary": report["summary"], "report": args.out}, indent=2))
        elif args.command == "benchmark":
            digest = hashlib.sha256()
            with open(args.dataset, "rb") as dataset_stream:
                for chunk in iter(lambda: dataset_stream.read(1024 * 1024), b""):
                    digest.update(chunk)
            dataset_sha256 = digest.hexdigest()
            implementation_sha256 = _implementation_sha256()
            holdout, corpus, partition = partition_for_benchmark(args.dataset, args.seed, .2, args.limit, args.language, args.retrieval_corpus_size)
            if not holdout:
                raise ValueError("No holdout records; provide at least two unique requirements")
            cost_cap = _effective_cost_cap(args.model, args.base_url, args.max_cost_usd)
            client = ChatCompletions(args.model, args.base_url, args.api_key, max_cost_usd=cost_cap,
                                     max_completion_tokens=args.max_completion_tokens)
            outdir = Path(args.out); outdir.mkdir(parents=True, exist_ok=True)
            summaries = {}
            for strategy in args.strategies:
                raw_path = outdir / f"{strategy}.jsonl"
                report_path = outdir / f"{strategy}.evaluation.json"
                incomplete_path = outdir / f"{strategy}.incomplete.json"
                endpoint = args.base_url or os.getenv("REQTEST_BASE_URL") or "https://api.groq.com/openai/v1"
                metadata = {"model": args.model, "language": args.language, "strategy": strategy, "seed": args.seed,
                            **partition, "holdout_records_sampled": len(holdout), "retrieval_corpus_size": len(corpus),
                            "split": "seeded SHA-256 assignment on normalized requirement text; exact duplicates grouped",
                            "temperature": args.temperature, "dataset": str(args.dataset), "dataset_sha256": dataset_sha256,
                            "implementation_sha256": implementation_sha256,
                            "max_completion_tokens": args.max_completion_tokens, "endpoint_host": urlparse(endpoint).hostname,
                            "reqtest_version": __version__, "cost_cap_usd": cost_cap,
                            "estimated_cost_usd_so_far": client.spent_usd if cost_cap is not None else None}
                if args.resume and report_path.exists():
                    completed = _validate_completed_report(report_path, raw_path, metadata, holdout, args.language, strategy)
                    summaries[strategy] = {"summary": completed["summary"], "report": str(report_path), "outputs": str(raw_path), "reused": True}
                    continue
                if incomplete_path.exists() and not args.resume:
                    raise ValueError(f"Incomplete checkpoint exists for {strategy}; pass --resume or choose a new output directory")
                saved = {}
                if args.resume and incomplete_path.exists():
                    manifest = json.loads(incomplete_path.read_text(encoding="utf-8"))
                    if manifest.get("run_status") != "incomplete":
                        raise ValueError(f"Checkpoint is not resumable: {incomplete_path}")
                    _validate_resume_metadata(manifest.get("metadata", {}), metadata)
                    if not raw_path.exists():
                        raise ValueError(f"Checkpoint raw output file is missing: {raw_path}")
                    saved = _read_checkpoint_outputs(raw_path, holdout, args.language, strategy)
                    if len(saved) != manifest.get("completed_items"):
                        raise ValueError("Checkpoint manifest count differs from its raw outputs")
                elif args.resume and raw_path.exists() and raw_path.stat().st_size:
                    raise ValueError(f"Raw output exists without an incomplete manifest: {raw_path}")
                missing = [row for row in holdout if str(row["id"]) not in saved]
                metadata["resumed_items"] = len(saved)
                try:
                    with raw_path.open("a" if saved else "w", encoding="utf-8") as stream:
                        def checkpoint(row):
                            stream.write(json.dumps(row, ensure_ascii=False) + "\n"); stream.flush()
                        generated = run_generation(missing, client, args.language, strategy,
                                                   corpus if strategy == "rag" else None, args.temperature,
                                                   on_output=checkpoint) if missing else []
                    outputs_by_id = saved | {str(row["id"]): row for row in generated}
                    records = [outputs_by_id[str(row["id"])] for row in holdout]
                except Exception as exc:
                    try:
                        failed_metadata = metadata | {
                            "estimated_cost_usd_so_far": client.spent_usd if cost_cap is not None else None,
                            "project_spend_usd_so_far": client.project_spent_usd if cost_cap is not None else None,
                        }
                        manifest = _save_partial_benchmark(
                            raw_path, outdir, strategy, failed_metadata, len(holdout), exc,
                            secrets=(args.api_key, os.getenv("GROQ_API_KEY"), os.getenv("REQTEST_API_KEY")),
                        )
                        print(json.dumps({"benchmark_status": "incomplete", **manifest}, ensure_ascii=False), file=sys.stderr)
                    except Exception as save_exc:
                        print(f"reqtest: could not score partial benchmark output: {save_exc}", file=sys.stderr)
                    raise
                scored, summary = score_outputs(records)
                complete_metadata = metadata | {"run_status": "complete",
                                                "estimated_cost_usd_so_far": client.spent_usd if cost_cap is not None else None,
                                                "project_spend_usd_so_far": client.project_spent_usd if cost_cap is not None else None}
                write_report(scored, summary, report_path, complete_metadata)
                if saved and incomplete_path.exists():
                    manifest["run_status"] = "recovered_completed"
                    manifest["completed_report"] = str(report_path)
                    manifest["final_completed_items"] = len(records)
                    incomplete_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
                summaries[strategy] = {"summary": summary, "report": str(report_path), "outputs": str(raw_path)}
            print(json.dumps({"model": args.model, "paired_n": len(holdout), "partition": partition, "results": summaries,
                              "estimated_cost_usd": client.spent_usd if cost_cap is not None else None,
                              "cost_cap_usd": cost_cap}, indent=2))
        elif args.command == "compare":
            result = compare_reports(args.report_a, args.report_b, args.bootstrap)
            Path(args.out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.out).write_text(json.dumps(result, indent=2), encoding="utf-8")
            print(json.dumps({"paired_n": result["paired_n"], "comparison": args.out}, indent=2))
        elif args.command == "annotation-template":
            payloads = [(Path(name).stem, load_records(name)) for name in args.outputs]
            count = export_blinded(payloads, args.out, args.key_out, args.seed)
            print(json.dumps({"items": count, "annotation_template": args.out, "unblinding_key": args.key_out}, indent=2))
        elif args.command == "analyze-reviews":
            result = analyze_annotations(args.ratings)
            Path(args.out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.out).write_text(json.dumps(result, indent=2), encoding="utf-8")
            print(json.dumps({"rated_rows": result["rated_rows"], "reviewers": result["reviewers"], "report": args.out}, indent=2))
        elif args.command == "diagnose":
            static = source_evidence(Path(args.source).read_text(encoding="utf-8-sig"), args.requirement_id)
            result = {"static": static}
            if args.pytest_output is not None or args.returncode is not None:
                if args.pytest_output is None or args.returncode is None:
                    raise ValueError("--pytest-output and --returncode must be supplied together")
                output = Path(args.pytest_output).read_text(encoding="utf-8-sig")
                result["execution"] = execution_evidence(static, args.returncode, output)
            print(json.dumps(result, indent=2))
        elif args.command == "lint-contract":
            requirement = Path(args.requirement).read_text(encoding="utf-8")
            source = Path(args.source).read_text(encoding="utf-8")
            issues = lint_generated_test(requirement, source, tuple(args.credential), args.api_base_url)
            print(json.dumps({"passed_static_triage": not issues, "issues": issues,
                              "note": "Static triage only; this does not establish correctness or runtime behavior."}, indent=2))
            return 1 if issues else 0
    except (ValueError, RuntimeError, OSError) as exc:
        print(f"reqtest: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
