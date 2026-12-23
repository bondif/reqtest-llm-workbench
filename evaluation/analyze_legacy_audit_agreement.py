"""Compare blind automated classifications against the classifier and one another."""
from collections import Counter
import argparse
import json
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument("--out",type=Path,required=True)
args=p.parse_args()
root=args.out
packet={r["id"]:r for r in json.loads((root/"packet.json").read_text(encoding="utf-8"))}
classifier={r["id"]:r for r in json.loads((root/"classifier-key.json").read_text(encoding="utf-8"))}
models={}
for path in (root/"automated/responses").glob("*.json"):
    r=json.loads(path.read_text(encoding="utf-8"))
    models.setdefault(r["model"],{})[r["id"]]=r["label"]
assert set(models)=={"openai/gpt-oss-20b","openai/gpt-oss-120b"}
assert all(set(items)==set(packet) for items in models.values())
labels={"classifier":classifier,**models}
groups={"reference_status":("reference","reference_status"),"strict_pass":("reference","strict_pass"),
        "mutant_status":("credited_mutant","mutant_status"),"credit":("credited_mutant","credit")}
def score(a,b,kind,key):
    pairs=[]
    changed=[]
    for ident,item in packet.items():
        if item["kind"]!=kind:continue
        x,y=labels[a][ident],labels[b][ident]
        if x is None or y is None:continue
        v,w=x[key],y[key]
        pairs.append((v,w))
        if v!=w:changed.append({"id":ident,"left":v,"right":w})
    n=len(pairs)
    count=sum(x==y for x,y in pairs)
    m1=Counter(x for x,_ in pairs);m2=Counter(y for _,y in pairs)
    pe=sum(m1[x]*m2[x] for x in set(m1)|set(m2))/(n*n)
    po=count/n
    return {"n":n,"agree":count,"agreement":po,"cohen_kappa":(po-pe)/(1-pe) if pe<1 else None,
            "disagreements":changed,"confusion":[{"left":x,"right":y,"n":n} for (x,y),n in Counter(pairs).items()]}
summary={"method":"Automated model labels, no human ground truth. Fixed random sample of 40 references and 40 credited mutants; independent passes per model.",
         "models":list(sorted(models)),"invalid_labels":{k:sum(x is None for x in m.values()) for k,m in models.items()},
         "comparisons":{}}
for a,b in [("classifier","openai/gpt-oss-20b"),("classifier","openai/gpt-oss-120b"),("openai/gpt-oss-20b","openai/gpt-oss-120b")]:
    name=a+" vs "+b
    summary["comparisons"][name]={k:score(a,b,*v) for k,v in groups.items()}
(root/"automated-agreement.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
for a,comparisons in summary["comparisons"].items():
    print(a)
    for k,v in comparisons.items():
        print(k,v["agree"],"/",v["n"],"kappa",round(v["cohen_kappa"],3) if v["cohen_kappa"] is not None else None)
