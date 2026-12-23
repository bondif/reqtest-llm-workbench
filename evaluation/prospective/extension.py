"""Freeze and run the fixture factorial or stateful API study with Groq."""
import argparse
import itertools
import json
import os
import random
from datetime import datetime, timezone
from pathlib import Path

from generate import HERE, ROOT, MODELS, ChatCompletions, digest, extract, prompt, save

# Neither wording gives a concrete item key. Both levels use identical fixture lines.
TEXTS = {
    "F1": ("Changing an existing item's price should persist and preserve other information.",
           "PATCH an existing item with price 12.75. A later GET must return 200, price 12.75 and the same name and tax as before."),
    "F2": ("Updating an existing item's tags should persist without losing its description.",
           "PATCH an existing item with tags ['sale', 'new']. A later GET must return 200, exactly those tags in order and the original nonempty description."),
    "F3": ("Clearing an existing item's description should persist while keeping its name.",
           "PATCH an item with a nonempty description using JSON null for description. A later GET must return 200 with description null and the original name."),
    "F4": ("Reading an item with omitted tax and tags should return their defaults.",
           "GET an item created without tax or tags. The response must be HTTP 200 with tax 10.5 and tags equal to the empty list.")
}


def plan(study, out):
    factorial = study == "factorial"
    cal = ROOT/"results/prospective-diagnostic/calibration.json" if factorial else out/"calibration.json"
    schemas = json.loads(cal.read_text(encoding="utf8"))["schemas"]
    cases = json.loads((HERE/"cases.json" if factorial else out/"business.json").read_text(encoding="utf8"))
    rows = []
    if factorial:
        for cid, high, fixture, model, rep in itertools.product(TEXTS, (0, 1), (0, 1), MODELS, range(1, 4)):
            level = "high" if high else "low"
            text = TEXTS[cid][high]
            if fixture:
                key = "foo" if cid == "F4" else "bar"
                text += f"\nFixture: use existing item identifier '{key}'."
            rows.append((cid, "fastapi_items", text, level, "basic", model, rep, fixture))
    else:
        for c, arm in itertools.product(cases["cases"], ("published_prompt", "basic")):
            rows.append((c["id"], c["service"], c["precise"], "precise", arm, "qwen/qwen3.8-27b", 1, 1))
    schedule = []
    for cid, service, text, level, arm, model, rep, fixture in rows:
        query = prompt({"id": cid, level: text}, level, arm, schemas[service], cases["base_url"])
        schedule.append(dict(id=f"{cid}-{level}-{fixture}-{arm}-{model.split('-')[-1]}-{rep}",
                             case_id=cid, service=service, wording=level, fixture=fixture, strategy=arm,
                             model=model, repeat=rep, prompt=query, prompt_sha256=digest(query.encode())))
    random.Random(78456).shuffle(schedule)
    files = ["extension.py", "generate.py", "runner.py", "capture_plugin.py", "baseline_prompt.txt",
             "cases.json", "extension.md", "node_capture.py", "per_test_sensitivity.py"]
    if not factorial:
        files += ["business_cases.py", "business_runner.py", "warehouse.py", "library.py"]
    return dict(seed=78456, study=study, temperature=0, max_completion_tokens=3072,
                reasoning_effort="low" if factorial else "none", calibration_sha256=digest(cal.read_bytes()),
                files={n: digest((HERE/n).read_bytes()) for n in files}, schedule=schedule)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("study", choices=["factorial", "business"])
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--freeze", action="store_true")
    args = p.parse_args()
    out = args.root / args.study
    manifest = out/"plan.json"
    frozen = plan(args.study, out)
    if args.freeze:
        if manifest.exists():
            raise SystemExit("Existing study plan")
        save(manifest, frozen)
        print("Planned calls", len(frozen["schedule"]))
        return
    if json.loads(manifest.read_text(encoding="utf8")) != frozen:
        raise SystemExit("Plan changed")
    budget = args.root.resolve()/"budget"
    os.environ.update(REQTEST_TOTAL_BUDGET_LEDGER=str(budget/"project.json"), REQTEST_PROJECT_COST_LIMIT_USD="3")
    for i, row in enumerate(frozen["schedule"], 1):
        target = out/"generations"/(row["id"]+".json")
        if target.exists():
            previous = json.loads(target.read_text(encoding="utf8"))
            assert all(previous[k] == v for k, v in row.items())
            continue
        model = row["model"]
        os.environ["REQTEST_BUDGET_LEDGER"] = str(budget/(model.split("/")[-1]+".json"))
        client = ChatCompletions(model, base_url="https://api.groq.com/openai/v1", api_key=os.environ["GROQ_API_KEY"],
                                 max_cost_usd=3, max_completion_tokens=frozen["max_completion_tokens"])
        start = datetime.now(timezone.utc).isoformat()
        raw, meta = client.generate(row["prompt"], temperature=0, reasoning_effort=frozen["reasoning_effort"])
        save(target, dict(**row, raw=raw, metadata=meta, source=extract(raw or ""),
                          timestamp_utc=start, generation_status="returned"))
        print(i, row["id"], flush=True)


if __name__ == "__main__":
    main()
