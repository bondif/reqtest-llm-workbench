#!/usr/bin/env python3
"""Post-hoc static-linter replay on frozen RestTSLLM sample artifacts."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from reqtest.api_contract import lint_generated_test
from run_resttsllm_category_repeats import REQUIREMENT as CATEGORY_REQ, SPEC as CATEGORY_SPEC
from run_resttsllm_product_repeats import REQUIREMENT as PRODUCT_REQ, SPEC as PRODUCT_SPEC

ROOT = Path(__file__).resolve().parents[1]
BASE = "http://127.0.0.1:5277"
OUT = ROOT / "results/reqtest-resttsllm-product-slice-20261012/linter-cross-slice-replay.json"

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    groups = [
        ("category", CATEGORY_REQ, CATEGORY_SPEC, "test_reqtest_contract_categories.py", 5, True),
        ("product", PRODUCT_REQ, PRODUCT_SPEC, "test_reqtest_contract_products.py", 5, False),
    ]
    rows=[]
    for service, requirement, spec_path, filename, n, all_reference_valid in groups:
        spec=json.loads(spec_path.read_text(encoding="utf-8"))
        prompt_req=requirement+"\n\nAPI specification supplied by APITestGenie example (Swagger/OpenAPI):\n"+json.dumps(spec)
        for i in range(1,n+1):
            path=ROOT/"results"/f"reqtest-resttsllm-{service}-slice-20261012"/"replicates/temperature-0.2"/f"run-{i:02d}"/filename
            source=path.read_text(encoding="utf-8")
            findings=lint_generated_test(prompt_req,source,expected_api_base_url=BASE)
            maxlen=[x for x in findings if "maxLength" in x]
            rows.append({"service":service,"run":i,"sha256":sha(path),"findings":findings,
                         "maxlength_findings":maxlen,
                         "reference_valid": True if all_reference_valid else i != 4})
    flagged=[r for r in rows if r["maxlength_findings"]]
    known_invalid=[r for r in rows if not r["reference_valid"]]
    # The only known reference-invalid ProductService run is run 4; all five category samples passed.
    summary={"samples":len(rows),"static_findings_total":sum(len(r["findings"]) for r in rows),
             "maxLength_flagged_samples":len(flagged),"known_reference_invalid_samples":len(known_invalid),
             "flags_on_reference_invalid":sum(not r["reference_valid"] for r in flagged),
             "flags_on_reference_valid":sum(r["reference_valid"] for r in flagged),
             "service_counts":{s:{"n":sum(r["service"]==s for r in rows),
                 "maxLength_flags":sum(r["service"]==s and bool(r["maxlength_findings"]) for r in rows),
                 "reference_invalid":sum(r["service"]==s and not r["reference_valid"] for r in rows)}
                 for s in ("category","product")}}
    result={"analysis":"post-hoc deterministic replay; no inference or re-execution",
            "category_requirement_sha256":hashlib.sha256(CATEGORY_REQ.encode()).hexdigest(),
            "product_requirement_sha256":hashlib.sha256(PRODUCT_REQ.encode()).hexdigest(),
            "category_openapi_sha256":sha(CATEGORY_SPEC),"product_openapi_sha256":sha(PRODUCT_SPEC),
            "primary_slice":"Static maxLength warnings compared against already-recorded unchanged-reference gate outcomes.",
            "summary":summary,"runs":rows,
            "interpretation":"Exploratory same-artifact diagnostic check, not prospective linter accuracy, not an independent sample, and not proof of semantic correctness. A warning can identify a statically provable overflow; absence of a warning does not imply a valid test."}
    OUT.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"output":str(OUT.relative_to(ROOT)),"summary":summary,"flagged":[{k:r[k] for k in ("service","run","maxlength_findings")} for r in flagged]},indent=2))
if __name__=="__main__": main()
