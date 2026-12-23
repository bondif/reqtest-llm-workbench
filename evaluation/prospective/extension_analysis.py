"""Offline paired comparisons. No inference or execution of generated code."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
from random import Random
from statistics import mean, median
from extension import ROOT, plan, digest

RESULTS = ROOT/"results"
ORIGINAL = RESULTS/"prospective-diagnostic"
ARMS = ["published_prompt", "basic", "traceable", "contract"]


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def select(rows, **filters):
    return [r for r in rows if all(r[k] == v for k, v in filters.items())]


def describe(rows):
    functions = [r["functions"] for r in rows if r["syntax"]]
    return dict(passing_nodes=sum(r["passing_nodes"] for r in rows),
                observed_nodes=sum(r["observed_nodes"] for r in rows),
                hits_without_trace=sum(r["hits_without_trace"] for r in rows),
                n=len(rows), functions=sum(functions), median=median(functions) if functions else None,
                multi=sum(n > 1 for n in functions), syntax=len(functions),
                passes=sum(r["strict"] for r in rows), eligible=sum(r["eligible"] for r in rows),
                kills=sum(r["kills"] for r in rows), matched=sum(r["matched"] for r in rows),
                changed=sum(r["matched"] != r["kills"] for r in rows),
                pairs=sum(r["listed"] for r in rows), score=mean(r["score"] for r in rows),
                matched_score=mean(r["matched_score"] for r in rows))


def paired(rows, fn):
    # Equal weights per fixed service, paired resampling of complete intents.
    groups = defaultdict(dict)
    for r in rows:
        groups[r["service"]].setdefault(r["case_id"], []).append(r)
    values = {s: {i: fn(group) for i, group in sorted(g.items())} for s, g in sorted(groups.items())}
    strata = [list(g.values()) for g in values.values()]
    rng = Random(34673)
    draws = sorted(sum(sum(rng.choices(a, k=len(a)))/len(a) for a in strata)/len(strata) for _ in range(10000))
    return dict(difference=mean(mean(g) for g in strata), interval=[draws[249], draws[9749]], intents=values)


def contrasts(rows, arms):
    output = {}
    for a, b in combinations(arms, 2):
        def effect(group, key):
            return (mean(r[key] for r in select(group, strategy=a)) -
                    mean(r[key] for r in select(group, strategy=b)))
        output[a+"_minus_"+b] = {key: paired(rows, lambda g: effect(g, key)) for key in ("score", "matched_score")}
        output[a+"_minus_"+b]["change"] = paired(rows, lambda g: effect(g, "matched_score")-effect(g, "score"))
    return output


def read_rows(root, study):
    original = study == "original"
    parent = ORIGINAL if original else root/study
    frozen = load(parent/("frozen-plan.json" if original else "plan.json"))
    if not original:
        assert plan(study, parent) == frozen
    rows = []
    for item in frozen["schedule"]:
        filename = item["id"]+".json"
        gen = load(parent/"generations"/filename)
        x = load(parent/"executions"/filename)
        assert all(gen[k] == v for k, v in item.items())
        assert gen["prompt_sha256"] == x["prompt_sha256"] == digest(item["prompt"].encode())
        assert x["source_sha256"] == digest(gen["source"].encode()) and x["id"] == item["id"]
        assert all(x[k] == item[k] for k in ("case_id", "model", "wording", "strategy", "repeat"))
        ref, st, n = x["reference"], x["static"], x["listed_mutants"]
        gate = ref["strict_pass"]
        assert len(x["mutants"]) == (n if gate else 0)
        kills = sum(m["assertion_failure"] for m in x["mutants"]) if gate and ref["assertion_observed"] else 0
        process = sum(m.get("returncode") not in (None, 0) for m in x["mutants"])
        row = {k: v for k, v in item.items() if k not in ("prompt", "prompt_sha256")}
        row.update(service=x["service"], syntax=st["syntax_valid"], functions=st["test_functions"],
                   static=bool(st["assertion_sites"]), strict=gate, status=ref["status"],
                   zero=ref.get("returncode")==0, observed=bool(ref["assertion_observed"]),
                   listed=n, kills=kills, process=process, score=kills/n)
        if study != "factorial":
            replay = RESULTS/"supplementary-evidence/per-test-replay" if original else parent/"replay"
            y = load(replay/filename)
            assert x["source_sha256"] == y["source_sha256"] and x["id"] == y["id"]
            assert len(y["mutants"]) == (n if y["eligible_nodes"] else 0)
            hits = sum(bool(m["detecting_nodes"]) for m in y["mutants"])
            passed = {name for name, node in y["reference"]["nodes"].items()
                      if all(node.get(k, {}).get("outcome") == "passed" and not node[k]["wasxfail"]
                             for k in ("setup", "call", "teardown"))}
            traced = {name for name in passed if y["reference"]["nodes"][name]["assertion_lines"]}
            assert traced == set(y["eligible_nodes"])
            # Comparisons without line tracing are identified only when
            # every suite with passing nodes also had mutant replay.
            assert bool(passed) == bool(traced)
            unfiltered = sum(any(node in passed and phases.get("call", {}).get("assertion_exception")
                                 and phases["call"]["outcome"] == "failed" and not phases["call"]["wasxfail"]
                                 for node, phases in m["evidence"]["nodes"].items()) for m in y["mutants"])
            row.update(eligible=bool(traced), matched=hits, matched_score=hits/n,
                       passing_nodes=len(passed), observed_nodes=len(traced), hits_without_trace=unfiltered)
        rows.append(row)
    assert len(set(r["id"] for r in rows)) == len(rows) == dict(original=384, factorial=96, business=64)[study]
    return rows


def original(rows):
    def groups(key):
        return {k: describe(select(rows, **{key:k})) for k in sorted(set(r[key] for r in rows))}
    for r in rows:
        r["size"] = "invalid" if not r["syntax"] else "multiple" if r["functions"]>1 else "one"
        r["cell"] = "-".join([r["model"].split("-")[-1], r["wording"], r["strategy"]])
        r["service_wording"] = r["service"]+"-"+r["wording"]
    stages = {}
    active = rows
    for name, test in [("syntax", lambda r:r["syntax"]), ("test_function", lambda r:r["functions"]),
                       ("static_assertion", lambda r:r["static"]), ("pytest_exit_zero", lambda r:r["zero"]),
                       ("strict", lambda r:r["strict"]), ("traced", lambda r:r["observed"])]:
        keep = [r for r in active if test(r)]
        stages[name] = dict(retained=len(keep), excluded=len(active)-len(keep))
        active = keep
    stages["mutation"] = dict(executed=sum(r["listed"] for r in active), process=sum(r["process"] for r in active),
                              attributable=sum(r["kills"] for r in active), changed_suites=sum(r["process"]!=r["kills"] for r in active))
    assert not any(r["zero"] != r["strict"] for r in rows)
    return dict(stages=stages, strategy=groups("strategy"), cells=groups("cell"), size=groups("size"),
                service_wording=groups("service_wording"), contrasts=contrasts(rows, ARMS), rows=rows)


def factorial(rows):
    def cell(g, w, f):
        return mean(r["score"] for r in select(g, wording=w, fixture=f))
    def delta(g, f):
        return cell(g, "high", f) - cell(g, "low", f)
    def summary(g):
        return dict(n=len(g), passes=sum(r["strict"] for r in g), kills=sum(r["kills"] for r in g),
                    score=mean(r["score"] for r in g), status=dict(Counter(r["status"] for r in g)))
    def cells(g):
        return {f"{w}-{f}": summary(select(g, wording=w, fixture=f)) for w in ["low", "high"] for f in [0,1]}
    return dict(cells=cells(rows), models={m:cells(select(rows,model=m)) for m in sorted(set(r["model"] for r in rows))},
                detail=paired(rows, lambda g:(delta(g,0)+delta(g,1))/2),
                fixture=paired(rows, lambda g:mean(cell(g,w,1)-cell(g,w,0) for w in ("high","low"))),
                interaction=paired(rows, lambda g: delta(g,1)-delta(g,0)), rows=rows)


def probe(root, rows):
    results = []
    for r in select(rows, case_id="T4"):
        name = r["id"]+".json"
        p = load(root/"message-probe"/name)
        assert p["source_sha256"] == load(ORIGINAL/"executions"/name)["source_sha256"]
        ref = p["reference"]
        hit = bool(ref["strict_pass"] and ref["assertion_observed"] and p["mutants"][0]["assertion_failure"])
        results.append(dict(id=r["id"], original=r["kills"], passed=ref["strict_pass"], detected=hit,
                            status=p["mutants"][0]["status"] if p["mutants"] else "ineligible"))
    full = select(results, original=2)
    return dict(n=len(results), full=len(full), passed=sum(r["passed"] for r in full),
                detected=sum(r["detected"] for r in full), statuses=dict(Counter(r["status"] for r in full)), rows=results)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=RESULTS/"extensions")
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    rows = read_rows(args.root, "original")
    new = read_rows(args.root, "business")
    business = dict(strategy={s: describe(select(new, strategy=s)) for s in ARMS[:2]},
                    cells={f"{app}-{s}": describe(select(new, strategy=s, service=app))
                           for app in ["warehouse","library"] for s in ARMS[:2]},
                    contrasts=contrasts(new, ARMS[:2]), rows=new)
    data = dict(original=original(rows), factorial=factorial(read_rows(args.root, "factorial")),
                business=business, probe=probe(args.root, rows))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, indent=2)+"\n", encoding="utf8", newline="\n")


if __name__ == "__main__":
    main()
