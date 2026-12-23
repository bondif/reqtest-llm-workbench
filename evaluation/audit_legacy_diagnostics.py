"""Reclassify saved RESTestBench evidence without execution or inference."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from reqtest.diagnostics import source_evidence, execution_evidence

RESULTS = ROOT / "results"
RUNS = {
    "fastapi-unscored-40": ("restestbench-fastapi-unscored-40", ["reqtest_traceable20", "reqtest_contract20", "golden_tests"]),
    "nestjs-holdout-18": ("restestbench-nestjs-holdout-18", ["reqtest_traceable20", "reqtest_contract20"]),
    "todoapp-14": ("restestbench-todoapp-comparison-14", ["reqtest_traceable20", "reqtest_contract20", "golden_tests"]),
    "fastapi-vague-22": ("restestbench-fastapi-vague-holdout-22", ["traceable", "contract", "apitestgenie-prompt", "golden", "selected-replay"]),
    **{f"fastapi-adapted-v{v}": (f"apitestgenie-prompt-fastapi-40-host-v{v}", [""]) for v in (4, 5, 6)},
}


def load(path, hashes):
    hashes[path.relative_to(ROOT).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return json.loads(path.read_text(encoding="utf-8"))


def audit(folder):
    hashes = {}
    data = load(folder / "evaluation_results.json", hashes)["requirements"]
    executions = load(folder / "execution_results.json", hashes)["results"]
    manifest = load(folder / "generation_manifest.json", hashes)["tests"]
    rows = []
    for record in data:
        rid = record["requirement_id"]
        candidates = [x for x in manifest if x["requirement_id"] == rid and x["mode"] == "valid"]
        logs = [x for x in executions if x["requirement_id"] == rid and x["generation_mode"] == "valid"]
        originals = [x for x in logs if x["execution_context"] == "valid"]
        if len(candidates) > 1 or len(originals) > 1:
            raise ValueError(f"Multiple valid candidates: {folder}, {rid}")
        source = ""
        path = folder / candidates[0]["test_file"] if candidates else None
        if path and path.is_file():
            hashes[path.relative_to(ROOT).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
            source = path.read_text(encoding="utf-8-sig")
        static = source_evidence(source, str(rid))
        ref = originals[0] if originals else {}
        gate = execution_evidence(static, ref.get("return_code"), ref.get("output", ""))
        official = record["valid_test"] or {}
        kills = official.get("mutants_killed", [])
        n = record["num_mutants"]
        mutants = []
        for log in logs:
            if log["execution_context"] == "valid":
                continue
            status = execution_evidence(static, log.get("return_code"), log.get("output", ""))
            mutants.append({"index": log["mutant_index_executed"], **status})
        assertion_kills = [m["index"] for m in mutants if m["assertion_failure"] and m["index"] in kills]
        rows.append({"id": rid, "source_present": bool(path and path.is_file()), "static": static,
                     "reference": gate, "official_pass": bool(official.get("passes_on_valid")),
                     "mutants": mutants, "listed_mutants": n, "official_kills": kills,
                     "assertion_kills": assertion_kills if gate["strict_pass"] else [],
                     "official_score": len(kills)/n if n else 0,
                     "strict_assertion_score": len(assertion_kills)/n if n and gate["strict_pass"] else 0})
    summary = {
        "n": len(rows), "syntax": sum(x["static"]["syntax_valid"] for x in rows),
        "test_functions": sum(x["static"]["test_functions"] > 0 for x in rows),
        "static_assertion": sum(bool(x["static"]["assertion_sites"]) for x in rows),
        "official_pass": sum(x["official_pass"] for x in rows),
        "strict_pass": sum(x["reference"]["strict_pass"] for x in rows),
        "positive_official": sum(x["official_score"] > 0 for x in rows),
        "positive_strict": sum(x["strict_assertion_score"] > 0 for x in rows),
        "mean_official": sum(x["official_score"] for x in rows)/len(rows),
        "mean_strict_assertion": sum(x["strict_assertion_score"] for x in rows)/len(rows),
        "status": dict(Counter(x["reference"]["status"] for x in rows)),
        "mutant_status": dict(Counter(m["status"] for x in rows for m in x["mutants"])),
        "official_kills": sum(len(x["official_kills"]) for x in rows),
        "assertion_kills": sum(len(x["assertion_kills"]) for x in rows),
    }
    return {"summary": summary, "rows": rows, "inputs_sha256": hashes}


def main():
    out = {}
    for study, (path, arms) in RUNS.items():
        out[study] = {}
        for arm in arms:
            candidates = list((RESULTS / path / arm).rglob("execution_results.json"))
            if len(candidates) != 1:
                raise ValueError(f"Expected exactly one run at {path}/{arm}")
            out[study][arm or "adapted_prompt"] = audit(candidates[0].parent)
    target = RESULTS / "legacy-diagnostic-audit.json"
    payload = json.dumps(out, indent=2, ensure_ascii=False) + "\n"
    if "--check" in sys.argv:
        assert target.read_text(encoding="utf-8") == payload
    else:
        target.write_text(payload, encoding="utf-8")
    for study, arms in out.items():
        for arm, result in arms.items():
            print(study, arm, result["summary"])


if __name__ == "__main__":
    main()
