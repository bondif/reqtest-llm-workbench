"""Offline candidate limits, grouped contrasts and assertion evidence for archived pairs."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
import json
from math import comb
from pathlib import Path
from statistics import stdev

from pair_audit import RESULTS, MODELS, RUBRIC, LABELS, evidence, failure, load, save, sha
from isolated_nodes import passed

ARCHIVE = RESULTS / "candidate-analysis"
PUBLISHED = "published_prompt"


def credit(n, d, k):
    """Probability of observing a hit in a uniform sample of at most k nodes."""
    if not (0 <= d <= n and k >= 0):
        raise ValueError((n, d, k))
    b = min(n, k)
    return 1 - Fraction(comb(n - d, b), comb(n, b))


def group(rows):
    rejected = [r for r in rows if not r["strict"]]
    strict = sum(r["kills"] for r in rows)
    matched = sum(r["matched"] for r in rows)
    curves = {key: {} for key in ("expected", "isolated", "isolated_direct")}
    inspections = {}
    for k in range(1 + max([4] + [r["n"] for r in rejected])):
        # Keep the original pool fixed. Eligibility cannot depend on the selected outcome.
        inspections[str(k)] = sum(min(k, r["n"]) for r in rejected)
        for i, curve in enumerate(curves.values()):
            estimate = strict + sum(credit(r["n"], counts[i], k)
                                    for r in rejected for counts in r["d"])
            curve[str(k)] = float(estimate)
    assert curves["expected"][str(k)] == matched
    return dict(planned=sum(r["listed"] for r in rows), strict=strict, matched=matched,
                functions=sum(r["functions"] for r in rows), multi=sum(r["functions"] > 1 for r in rows),
                passes=len(rows)-len(rejected), rejected=len(rejected),
                with_candidates=sum(r["n"] > 0 for r in rejected),
                candidates=sum(r["n"] for r in rejected), inspected=inspections, **curves,
                distinct=sorted(set().union(*(r["strict_ids"] for r in rows))))


def repeat_summary(rows):
    cells = {}
    for r in rows:
        key = tuple(r[k] for k in ("model", "case_id", "strategy", "wording"))
        source = load(RESULTS/"prospective-diagnostic/generations"/(r["id"]+".json"))["source"]
        digest = sha(source)
        assert digest == load(RESULTS/"prospective-diagnostic/executions"/(r["id"]+".json"))["source_sha256"]
        cells.setdefault(key, []).append((r["repeat"], digest, r["score"]))
    assert len(cells) == 128 and all(sorted(x[0] for x in cell) == [1, 2, 3] for cell in cells.values())
    counts = Counter(len({x[1] for x in cell}) for cell in cells.values())
    return dict(distinct_sources={str(k): counts[k] for k in sorted(counts)},
                varying_scores=sum(len({x[2] for x in cell}) > 1 for cell in cells.values()))


def model_mixture(summary):
    # Counts per 96 opportunities. The coefficient is the change from 120B to 20B.
    contrasts = {}
    for rule in ("strict", "matched"):
        gaps = []
        for model in ("120b", "20b"):
            arms = summary[model]
            assert arms[PUBLISHED]["planned"] == arms["basic"]["planned"] == 96
            gaps.append(arms[PUBLISHED][rule] - arms["basic"][rule])
        slope = gaps[1] - gaps[0]
        contrasts[rule] = dict(intercept=gaps[0], slope=slope,
                               tie_weight=str(Fraction(-gaps[0], slope)) if slope else None)
    return contrasts


def threshold_sensitivity(rows):
    """First strict advantage for basic. The Qwen design pairs one fault per intent."""
    services = sorted({r["service"] for r in rows})
    keys = sorted({(r["service"], r["case_id"]) for r in rows})
    arms = {(r["service"], r["case_id"], r["strategy"]): r for r in rows}
    if (not rows or len(arms) != len(rows) or len(rows) != 2 * len(keys)
            or len({case for _, case in keys}) != len(keys)
            or any(r["listed"] != 1 for r in rows)
            or any((s, c, a) not in arms for s, c in keys for a in ("basic", PUBLISHED))
            or any(sum(s == service for s, _ in keys) < 2 for service in services)):
        raise ValueError("Expected one paired observation per intent and multiple intents per service")
    limit = max((r["n"] for r in rows if not r["strict"]), default=0)

    def value(row, criterion, k):
        if row["strict"] or not row["n"]:
            return Fraction(row["kills"])
        return credit(row["n"], row["d"][0][criterion], k)

    results = {}
    for i, label in enumerate(("expected", "isolated", "isolated_direct")):
        curves = {
            (s, c): [value(arms[s, c, PUBLISHED], i, k) - value(arms[s, c, "basic"], i, k)
                     for k in range(limit + 1)]
            for s, c in keys
        }

        def compare(selected, omit=None):
            # Normalize within each service before averaging, including after omission.
            groups = [[v for (s, c), v in curves.items() if s == service and c != omit]
                      for service in selected]
            gaps = [sum(sum(v[k] for v in group) / len(group) for group in groups)
                    / len(groups) for k in range(limit + 1)]
            return {"first_lead": next((k for k, gap in enumerate(gaps) if gap < 0), None),
                    "exhaustive_gap": str(gaps[-1]),
                    "gap_by_limit": [float(g) for g in gaps]}

        omitted = {c: compare(services, c)["first_lead"] for _, c in keys}
        counts = Counter("none" if k is None else str(k) for k in omitted.values())
        results[label] = {
            "pooled": compare(services),
            "services": {s: compare([s]) for s in services},
            "omit_one": omitted,
            "omission_counts": dict(sorted(counts.items())),
        }
    return results


def analyze(data, study, evidence_index):
    original = study == "original"
    replay = RESULTS / ("supplementary-evidence/per-test-replay" if original else "extensions/business/replay")
    rows = []
    for item in data[study]["rows"]:
        r = item.copy()
        name = r["id"] + ".json"
        saved = load(replay / name)
        eligible = set(saved["eligible_nodes"])
        assert len(eligible) == len(saved["eligible_nodes"])
        r["n"] = len(eligible)
        r["d"] = []
        hits = set()
        for m in saved["mutants"]:
            nodes = set(m["detecting_nodes"])
            assert nodes <= eligible and len(nodes) == len(m["detecting_nodes"])
            solo = direct = 0
            if nodes and not r["strict"]:
                record = evidence_index[r["id"], m["mutant_id"]]
                assert set(record["tests"]) == nodes
                solo = sum(value == "reproduced" for value in record["tests"].values())
                direct = solo if record["screen"] == "direct" else 0
            r["d"].append((len(nodes), solo, direct))
            if nodes:
                hits.add(m["mutant_id"])
        assert len(hits) == r["matched"] and (not eligible or len(r["d"]) == r["listed"])
        r["strict_ids"] = set()
        if r["strict"]:
            execution = RESULTS / ("prospective-diagnostic" if original else "extensions/business") / "executions" / name
            run = load(execution)
            assert run["source_sha256"] == saved["source_sha256"]
            r["strict_ids"] = {m["mutant_id"] for m in run["mutants"] if m["assertion_failure"]}
            assert hits == r["strict_ids"]
        assert len(r["strict_ids"]) == r["kills"]
        rows.append(r)
    groups = {"pooled": rows}
    if original:
        groups.update({m.split("-")[-1]: [r for r in rows if r["model"] == m] for m in MODELS})
    summary = {key: {strategy: group([r for r in block if r["strategy"] == strategy])
                     for strategy in sorted({r["strategy"] for r in block})} for key, block in groups.items()}
    if not original:
        summary["threshold_sensitivity"] = threshold_sensitivity(rows)
        paired = {arm: {r["case_id"]: r["kills"] for r in rows if r["strategy"] == arm}
                  for arm in (PUBLISHED, "basic")}
        assert paired[PUBLISHED].keys() == paired["basic"].keys() and len(paired["basic"]) == 32
        pairs = [(p, paired["basic"][i]) for i, p in paired[PUBLISHED].items()]
        summary["paired_strict"] = dict(both=pairs.count((1, 1)), published_only=pairs.count((1, 0)),
                                        basic_only=pairs.count((0, 1)), neither=pairs.count((0, 0)),
                                        sample_sd=stdev(p-b for p, b in pairs))
    return summary


# Exploratory screen for the archived sources only. It concerns at least one property
# on the intended operation, not all steps or exact fixtures. Keep both model labels.
def screen(item):
    e = item["evidence"]
    src = e["source"]
    mid = item["mutant"]
    nodes = e["failures"]
    if mid == "T4-no-id":
        assert all(n["target"] == "identifier in whole response" for n in nodes)
        return "ambiguous", "Identifier anywhere in response, no message field constraint"
    if mid == "F2-ignore-tags":
        assert all("without_tags" in n["node"] for n in nodes)
        return "indirect", "Retention after omitting tags, not replacement with requested tags"
    if mid == "L05-fault":
        assert all("requests." + op in src for op in ("patch", "delete"))
        assert all("renew_before" in n["node"] or "return_before" in n["node"] for n in nodes)
        return "indirect", "PATCH and DELETE before checkout, not the requested GET"
    if mid == "L14-fault":
        assert all("amy" in src.splitlines()[n["line"]-2] for n in nodes)
        return "indirect", "Amy's initial checkout failed before Sam's checkout in the full run"
    # Positive checks are limited to the pictured status or response property.
    # Check the expected target explicitly, including for pairs with several failures.
    fields = {"F1-ignore-price": "price", "F1-reset-omitted": "name", "F4-tax": "tax",
              "F4-tags": "tags", "T2-no-store": "task", "T3-no-delete": "collection identifiers",
              "L16-fault": "fee"}
    status = {"T4": 404, "L01": 403, "L04": 401, "L06": 403, "L07": 404, "L08": 409,
              "L09": 409, "L11": 409, "L12": 409, "W01": 401, "W03": 404, "W04": 404,
              "W05": 409, "W12": 409}
    if mid in fields:
        assert any(n["target"] == fields[mid] for n in nodes)
    else:
        code = status[mid.split("-")[0]]
        assert any(n["target"] == "HTTP status" and str(code) in n["predicate"] for n in nodes)
    return "direct", "At least one status or field on the requested operation or follow-up read"


def audit(out):
    packet = load(ARCHIVE/"packet.json")
    assert packet == dict(rubric=RUBRIC, models=MODELS, pairs=evidence())
    rows = []
    index = {}
    for item in packet["pairs"]:
        e = item["evidence"]
        prompt = RUBRIC + "\n" + json.dumps(e, ensure_ascii=False)
        row = {k: v for k, v in item.items() if k != "evidence"}
        row["operation"] = e["operation"]
        row["screen"], row["basis"] = screen(item)
        for model in MODELS:
            arm = model.split("-")[-1]
            raw = load(ARCHIVE/"labels"/(item["id"]+"-"+arm+".json"))
            assert (raw["id"], raw["model"], raw["prompt_sha256"]) == (item["id"], model, sha(prompt))
            result = json.loads(raw["raw"])
            assert result["label"] in LABELS
            row[arm], row[arm+"_reason"] = result["label"], result["reason"]
        nodes = e["failures"]
        row["reproduced"] = any(n["isolation"] == "reproduced" for n in nodes)
        for key in ("node", "line", "predicate", "target", "isolation"):
            row[key] = " | ".join(str(n[key]) for n in nodes)
        solo_lines = []
        for n in nodes:
            if n["isolation"] != "reproduced":
                solo_lines.append("-")
                continue
            solo = load(RESULTS/"scoring-sensitivity/isolated"/(n["isolation_id"]+".json"))
            output = solo["variants"][item["mutant"]]["output"]
            solo_lines.append(str(failure(output, n["node"], e["source"])["line"]))
        row["isolated_lines"] = " | ".join(solo_lines)
        row["same_line"] = any(str(node["line"]) == line for node, line in zip(nodes, solo_lines))
        index[row["suite"], row["mutant"]] = dict(
            screen=row["screen"], tests={n["node"]: n["isolation"] for n in nodes})
        rows.append(row)
    with (out/"pairs.csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    summary = {}
    for study in ("original", "business"):
        block = [r for r in rows if r["study"] == study]
        summary[study] = {key: dict(Counter(r[key] for r in block)) for key in ("screen", "20b", "120b")}
        summary[study]["isolated"] = dict(Counter(r["strategy"] for r in block if r["reproduced"]))
        summary[study]["same_line_pairs"] = sum(r["same_line"] for r in block)
        outcomes = [value for r in block for value in index[r["suite"], r["mutant"]]["tests"].values()]
        summary[study]["test_mutant_outcomes"] = dict(Counter(outcomes))
        summary[study]["detecting_tests"] = len({(r["suite"], node) for r in block
                                               for node in index[r["suite"], r["mutant"]]["tests"]})
        summary[study]["lost"] = [r["id"] for r in block if not r["reproduced"]]
    probes = [load(f) for f in sorted((ARCHIVE/"recovered-message").glob("*.json"))]
    expected = {(r["suite"], r["node"]) for r in rows if r["mutant"] == "T4-no-id"}
    assert len(probes) == len(expected) == 3 and {(p["suite"], p["node"]) for p in probes} == expected
    for p in probes:
        assert passed(p["reference"]) and passed(p["mutant"]) and p["outcome"] == "survived"
        assert p["variant"] == load(RESULTS/"extensions/message-probe/calibration.json")["variant"]
    summary["probe"] = dict(Counter(p["outcome"] for p in probes))
    return summary, index


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    out = parser.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    data = load(RESULTS/"extensions/analysis.json")
    report, index = audit(out)
    summary = {s: analyze(data, s, index) for s in ("original", "business")}
    summary["audit"] = report
    summary["repeats"] = repeat_summary(data["original"]["rows"])
    summary["mixture"] = model_mixture(summary["original"])
    save(out/"summary.json", summary)
    print(summary["audit"], summary["business"]["paired_strict"])
