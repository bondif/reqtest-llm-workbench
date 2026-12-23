"""Classify archived generation outcomes and reconcile two Task Manager harnesses."""
import argparse
import ast
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import runpy

RESULTS = Path(__file__).resolve().parents[1]/"results"
OLD = RESULTS/"raitg-task-manager-comparison"
NEW = RESULTS/"raitg-four-service-120b"
FR = RESULTS/"fastapi-restful-confirmation"
REST = RESULTS/"raitg-remaining-apps"
TM = "fastapi-task-manager"


def load(p):
    return json.loads(p.read_text(encoding="utf8"))


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def normalized(code):
    return sha256(code.replace("\r\n", "\n").encode()).hexdigest()


def classify(detail):
    if isinstance(detail, str):
        return detail
    return {1:"pytest failure", 2:"collection or interruption", 5:"no tests collected"}.get(
        detail["returncode"], "other exit")


def failure_audit():
    output = []
    for version, folder in (("20B", RESULTS/"raitg-four-service-comparison"), ("120B", NEW)):
        with (folder/"per-requirement-metrics.csv").open(encoding="utf8", newline="") as f:
            rows = list(csv.DictReader(f))
        for row in rows:
            app, arm, cid = row["service"], row["arm"], row["requirement_id"]
            if not arm.startswith("raitg_gptoss"):
                continue
            base = NEW if version == "120B" else OLD if app == TM else FR if app == "fastapi-restful" else REST
            local = arm.replace("gptoss_", "") if base == OLD else arm
            src = base/"generated"/local
            if base in (NEW, REST):
                src = src/app
            log = load(src/(cid+".json"))
            code = src/(cid+".py")
            assert log["requirement_id"] == cid
            raw = code.read_text(encoding="utf8") if code.exists() else ""
            try:
                tree = ast.parse(raw)
                functions = sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test")
                                for n in ast.walk(tree))
            except SyntaxError:
                functions = None
            valid = row["valid_on_original"] == "1"
            if base == OLD:
                run = load(base/("scores-"+local+".json"))
                assert run["requirements"][cid]["valid_on_original"] == valid
                if valid:
                    status = "group unflagged"
                elif cid in run["summary"]["invalid_over_60s_or_empty"]:
                    status = "excluded before collection"
                else:
                    assert f"test_{cid.lower()}.py" in run["baseline_stdout"]
                    status = "group collection error"
            else:
                run = load(base/"summary.json")["arms"][local]
                if base != FR:
                    run = run[app]
                assert (cid in run["valid_requirement_ids"]) == valid
                status = "accepted" if valid else classify(run["invalid_details"][cid])
            output.append(dict(version=version, service=app, arm=arm, requirement_id=cid, status=status,
                               raw_test_defs=functions, source_sha256=digest(code) if code.exists() else None,
                               hash_matches_log=digest(code)==log["generated_sha256"] if code.exists() and log.get("generated_sha256") else None,
                               verifier_ok=log.get("verification_initial_ok"),
                               initial_zero_tests=any("got 0" in v and "tests" in v for v in log.get("verification_initial_violations", [])),
                               repair=bool(log.get("repair_attempted", log.get("repair_calls"))),
                               repair_accepted=log.get("repair_accepted"), tokens=log.get("max_completion_tokens",2500 if base==OLD else None)))
    assert len(output) == 688
    return output


def compare(upstream):
    a, b = load(OLD/"sample-manifest.json"), load(NEW/"sample-manifest.json")
    assert a["raitg_commit"] == b["raitg_commit"]
    assert sorted(a["requirements"]) == sorted(b["requirement_ids"][TM])
    assert sorted(a["mutant_ids"]) == sorted(b["mutant_ids"][TM])
    assert a["sut_source_sha256"] == b["mutated_source_sha256"][TM]["app/main.py"]
    assert digest(upstream/"datasets/fastapi_task_manager.json") == a["dataset_sha256"]
    assert digest(upstream/"datasets/combined.json") == b["dataset_sha256"]
    assert digest(upstream/"mutants_frozen/sut4_mutants.json") == a["mutants_sha256"]
    selected = [r for r in load(upstream/"datasets/combined.json") if r["target_app"] == TM]
    assert selected == load(upstream/"datasets/fastapi_task_manager.json")
    builder = upstream/"scoring_v2/extract_and_build.py"
    tools = runpy.run_path(str(builder))
    pairs = []
    for cond in ("full", "reqonly"):
        arm = "raitg_published_"+cond
        scores = load(OLD/("scores-"+arm+".json"))
        later = load(NEW/"summary.json")["arms"][arm][TM]
        assert scores["summary"]["baseline_returncode"] == 2
        with (NEW/f"mutants-{TM}-{arm}.csv").open(encoding="utf8", newline="") as f:
            mutants = list(csv.DictReader(f))
        assert sorted(r["mutant_id"] for r in mutants) == sorted(a["mutant_ids"])
        for cid, early in scores["requirements"].items():
            name = "test_"+cid.lower()+".py"
            doc = upstream/"results_v5/runs/seed1"/cond/(cond+"_"+cid+".json")
            code = "\n\n".join(t.get("executable","") for t in load(doc)["doc"]["tests"] if isinstance(t,dict))
            first = OLD/"suites"/arm/name
            second = NEW/"suites"/TM/arm/name
            prepared = tools["strip_toplevel_calls"](tools["unfence"](code))
            assert first.read_text(encoding="utf8") == code
            accepted = cid in later["valid_requirement_ids"]
            assert second.exists() == accepted
            if accepted:
                assert second.read_text(encoding="utf8") == prepared
            before = set(early["killed_mutants"])
            after = {m["mutant_id"] for m in mutants if m["killed"]=="1" and name in m["failing_tests"].lower()}
            pairs.append(dict(arm=arm, id=cid, input_sha256=digest(doc), early_sha256=normalized(code),
                              reconstructed_later_sha256=normalized(prepared), retained_later_file=accepted,
                              early_unflagged=early["valid_on_original"], later_accepted=accepted,
                              early_kills=sorted(before), later_kills=sorted(after),
                              added=sorted(after-before), removed=sorted(before-after)))
    harnesses = [OLD/"suites/raitg_published_full/conftest.py", NEW/"suites"/TM/"raitg_published_full/conftest.py"]
    return dict(commit=a["raitg_commit"], dataset_digests=[a["dataset_sha256"], b["dataset_sha256"]],
                equal_requirement_rows=len(selected), mutant_ids_checked=len(a["mutant_ids"]),
                mutant_file_sha256=a["mutants_sha256"], app_main_sha256=a["sut_source_sha256"],
                builder_sha256=digest(builder), harness_sha256=list(map(digest,harnesses)),
                earlier_runtime=a["runtime"], later_dependency_spec=digest(RESULTS.parent/"evaluation/requirements-raitg-four-apps.txt"),
                pairs=pairs)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--upstream", type=Path, required=True, help="Trusted RAITG v5 checkout at the recorded commit")
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    pairs = compare(args.upstream)
    audit = failure_audit()
    summary = {}
    for version in ("20B","120B"):
        rows = [r for r in audit if r["version"]==version]
        summary[version] = dict(status=dict(Counter(r["status"] for r in rows)),
                                repairs=sum(r["repair"] for r in rows),
                                accepted_repairs=sum(r["repair_accepted"] is True for r in rows),
                                repair_unknown=sum(r["repair"] and r["repair_accepted"] is None for r in rows),
                                zero_test_defs=sum(r["raw_test_defs"]==0 for r in rows),
                                hash_mismatch=sum(r["hash_matches_log"] is False for r in rows),
                                initial_zero_tests=sum(r["initial_zero_tests"] for r in rows))
    for cond in ("full", "reqonly"):
        rows = [r for r in pairs["pairs"] if r["arm"]=="raitg_published_"+cond]
        summary[cond] = dict(processing_changes=sum(r["early_sha256"]!=r["reconstructed_later_sha256"] for r in rows),
                             lost=[r["id"] for r in rows if r["early_unflagged"] and not r["later_accepted"]],
                             gained=[r["id"] for r in rows if not r["early_unflagged"] and r["later_accepted"]],
                             changed_attribution=sum(bool(r["added"] or r["removed"]) for r in rows))
    data = dict(summary=summary, fresh=audit, published=pairs)
    args.out.write_text(json.dumps(data,indent=2)+"\n", encoding="utf8", newline="\n")
    print(json.dumps(summary))


if __name__=="__main__":
    main()
