"""Offline joint prompt contrasts and validation of isolated replay evidence."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import json
from pathlib import Path
from random import Random
from statistics import mean

from isolated_nodes import selected, detected, passed, load

RESULTS = Path(__file__).resolve().parents[2]/"results"
ARMS = ("published_prompt", "basic")
METRICS = ("kills", "matched")


def service_counts(rows):
    groups = [[r for r in rows if r["strategy"] == arm] for arm in ARMS]
    n = sum(r["listed"] for r in groups[0])
    assert n and n == sum(r["listed"] for r in groups[1])
    counts = {arm:[sum(r[k] for r in group) for k in METRICS] for arm, group in zip(ARMS, groups)}
    gaps = [a-b for a,b in zip(counts[ARMS[0]], counts[ARMS[1]])]
    return dict(pairs_per_arm=n, **counts, gap_counts=gaps, gap_points=[100*x/n for x in gaps])


def joint(rows):
    services, intents = defaultdict(list), defaultdict(list)
    for r in rows:
        if r["strategy"] in ARMS:
            services[r["service"]].append(r)
            intents[r["service"],r["case_id"]].append(r)
    cells = {key:service_counts(group) for key,group in sorted(intents.items())}
    # Balanced within each experiment. Compare integer totals to avoid treating
    # floating point cancellation as a reversal when one contrast is tied.
    assert len({c["pairs_per_arm"] for c in cells.values()}) == 1
    strata = [[i for (s,i) in cells if s == service] for service in sorted(services)]
    assert len(set(map(len, strata))) == 1
    assert len({i for s,i in cells}) == len(cells)
    gaps = {i:c["gap_counts"] for (s,i),c in cells.items()}
    rng = Random(34673)
    tally = Counter()
    for _ in range(10000):
        draw = [gaps[i] for group in strata for i in rng.choices(group,k=len(group))]
        x,y = map(sum, zip(*draw))
        tally[f"{(x>0)-(x<0)},{(y>0)-(y<0)}"] += 1
    def omitted(cid):
        return [float(100*mean(mean(Fraction(cells[s,i]["gap_counts"][j], cells[s,i]["pairs_per_arm"])
                                    for t,i in cells if t==s and i!=cid) for s in services)) for j in range(2)]
    return dict(services={s:service_counts(g) for s,g in sorted(services.items())},
                seed=34673, draws=10000, signs=dict(sorted(tally.items())), reversals=tally["1,-1"],
                omitted_gap_points={cid:omitted(cid) for cid in gaps})


def check_pairs(study, rows):
    original = study == "original"
    base = RESULTS/("prospective-diagnostic" if original else "extensions/business")
    replay = RESULTS/("supplementary-evidence/per-test-replay" if original else "extensions/business/replay")
    common, gained = set(), set()
    for r in rows:
        name = r["id"]+".json"
        a,b = load(base/"executions"/name), load(replay/name)
        assert a["source_sha256"] == b["source_sha256"]
        strict = {m["mutant_id"] for m in a["mutants"] if a["reference"]["strict_pass"]
                  and a["reference"]["assertion_observed"] and m["assertion_failure"]}
        matched = {m["mutant_id"] for m in b["mutants"] if m["detecting_nodes"]}
        assert len(strict) == r["kills"] and len(matched) == r["matched"]
        if r["strict"]:
            assert strict == matched
            common.update((r["id"],m) for m in strict)
        else:
            gained.update((r["id"],m) for m in matched)
    return len(common), gained


def calculate(folder):
    data = load(RESULTS/"extensions/analysis.json")
    out = {}
    cases = list(selected(RESULTS))
    assert len(cases) == len(list(folder.glob("*.json")))
    for study in ("original","business"):
        rows = data[study]["rows"]
        retained, gained = check_pairs(study, rows)
        reproduced, attempted, eligible = set(), set(), set()
        count = 0
        for i, (item, _) in enumerate(cases):
            if item["study"] != study:
                continue
            count += 1
            result = load(folder/f"{i:03}.json")
            assert all(result[k]==v for k,v in item.items())
            ref = result["reference"]
            valid = passed(ref)
            if valid:
                eligible.add((item["suite"],item["node"]))
            assert set(result["variants"]) == (set(item["mutants"]) if valid else set())
            for mid in item["mutants"]:
                key = (item["suite"],mid)
                attempted.add(key)
                if valid and detected(result["variants"][mid]):
                    reproduced.add(key)
        assert gained == attempted
        out[study] = dict(**joint(rows), retained=retained, extra=len(gained), nodes=count,
                          isolated_passes=len(eligible), isolated_detections=len(reproduced),
                          lost_pairs=sorted(gained-reproduced))
    wording = {r["id"]:r["wording"] for r in data["original"]["rows"]}
    full = [r for r in data["probe"]["rows"] if r["original"]==2]
    assert all(r["passed"] for r in full)
    out["message_probe"] = {}
    for w in ("precise","vague"):
        subset = [r for r in full if wording[r["id"]] == w]
        out["message_probe"][w] = dict(total=len(subset), detected=sum(r["detected"] for r in subset))
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--isolated", type=Path, default=RESULTS/"scoring-sensitivity/isolated")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.write_text(json.dumps(calculate(args.isolated), indent=2)+"\n",encoding="utf8",newline="\n")
