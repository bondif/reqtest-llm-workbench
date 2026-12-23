"""Illustrative sample-size planning using the completed study as a pilot."""
import argparse
import json
import math
from pathlib import Path
from statistics import NormalDist, variance

p=argparse.ArgumentParser()
p.add_argument("--out",type=Path,required=True)
args=p.parse_args()
s=json.loads((args.out/"summary.json").read_text(encoding="utf-8"))
cases=json.loads((Path(__file__).resolve().parent/"cases.json").read_text(encoding="utf-8"))["cases"]
services={case["id"]:case["service"] for case in cases}
strata=sorted(set(services.values()))
alpha=.05
power=.80
effect=.10
z=NormalDist().inv_cdf(1-alpha/2)+NormalDist().inv_cdf(power)
contrasts={}
for name in ("published_prompt_minus_basic","traceable_minus_basic","contract_minus_basic","contract_minus_traceable","120b_minus_20b"):
    d=s["contrasts"][name]["per_intent"]
    variances={service:variance([v for i,v in d.items() if services[i]==service]) for service in strata}
    per_service=math.ceil(z*z*sum(variances.values())/(len(strata)**2*effect**2))
    contrasts[name]={"within_service_paired_variance":variances,"intents_per_fixed_service":per_service,"total_intents":per_service*len(strata)}
out={"design":"Post-hoc plug-in normal approximation for future equal allocation to these two fixed services",
     "two_sided_alpha":alpha,"target_power":power,"practical_difference":effect,"calls_per_condition_per_intent_wording_model":3,
     "contrasts":contrasts,
     "limitations":"Four intents per service yield unstable pilot variance; no project-sampling variance, multiplicity correction, attrition adjustment, or repeat-count optimization. A multi-service pilot and more conservative design are needed before confirmatory testing."}
(args.out/"pilot-planning.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
print(json.dumps(out,indent=2))
