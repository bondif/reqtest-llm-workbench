"""Regenerate the paper's table rows and Mermaid diagram sources from archived data."""
from __future__ import annotations
import argparse
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/"results"
DIAGRAMS=ROOT/"evaluation/prospective/diagrams"

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def line(values):
    return " & ".join(map(str,values))+r" \\"

def save(path, rows):
    path.write_text("\n".join(rows)+"\n",encoding="utf-8",newline="\n")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    out=args.out
    out.mkdir(parents=True,exist_ok=True)
    legacy=load(RESULTS/"legacy-diagnostic-audit.json")
    configs=[
        ("fastapi-unscored-40","reqtest_traceable20","FastAPI precise","Traceable"),
        ("fastapi-unscored-40","reqtest_contract20","","Contract"),
        ("fastapi-unscored-40","golden_tests","","Ref."),
        *[(f"fastapi-adapted-v{v}","adapted_prompt","",f"Adapted prompt {v-3}") for v in (4,5,6)],
        ("nestjs-holdout-18","reqtest_traceable20","NestJS","Traceable"),
        ("nestjs-holdout-18","reqtest_contract20","","Contract"),
        ("todoapp-14","reqtest_traceable20","TodoApp","Traceable"),
        ("todoapp-14","reqtest_contract20","","Contract"),
        ("todoapp-14","golden_tests","","Ref."),
        ("fastapi-vague-22","traceable","FastAPI less explicit","Traceable"),
        ("fastapi-vague-22","contract","","Contract"),
        ("fastapi-vague-22","apitestgenie-prompt","","Adapted prompt"),
        ("fastapi-vague-22","golden","","Ref."),
    ]
    table1=[]
    for study,arm,name,condition in configs:
        s=legacy[study][arm]["summary"]
        table1.append(line([name,condition,s["n"],s["syntax"],f'{s["official_pass"]} / {s["strict_pass"]}',
                            f'{s["official_kills"]} / {s["assertion_kills"]}',f'{s["mean_official"]*100:.2f}'+r"\%"]))
    save(out/"table3-legacy-rows.tex",table1)
    structural=load(RESULTS/"req2test-expanded-summary.json")
    table2=[]
    for model, comparisons in (("120B",structural["languages"]),
                               ("20B",structural["additional_model_replication"]["languages"])):
        for language in ("java","php"):
            comparison=comparisons[language]
            entries=[]
            for metric in ("reference_token_f1","evidence_support"):
                a,b=[comparison["methods"][condition]["summary"][metric]*100
                     for condition in ("traceable","rag")]
                contrast=comparison["paired_differences"][metric]
                difference=contrast["mean_difference_b_minus_a"]*100
                lo,hi=[v*100 for v in contrast["bootstrap_95_ci"]]
                entries.extend([f"{a:.2f} / {b:.2f}",f"${difference:+.2f}\\ [{lo:.2f},{hi:.2f}]$"])
            table2.append(line([model,language.upper() if language=="php" else "Java",*entries]))
    save(out/"supplement3-structural-rows.tex",table2)
    table3=[]
    table4=[]
    for folder,model,score_key in (("raitg-four-service-comparison","20B","equal_service_mean_requirement_mutant_score"),
                                   ("raitg-four-service-120b","120B","equal_service_requirement_mutant_score")):
        data=load(RESULTS/folder/"analysis.json")["arm_summaries"]
        for n,(key,label) in enumerate((("reqtest_traceable","ReqTest traceable"),("raitg_gptoss_reqonly","RAITG requirement"),
                              ("raitg_gptoss_full","RAITG source"),("raitg_published_reqonly","Published requirement"),
                              ("raitg_published_full","Published source"))):
            row=data[key]
            table3.append(line([model if n==0 else "",label,f'{row["equal_service_valid_rate"]*100:.2f}',f'{row[score_key]*100:.2f}']))
        for service,label in (("fastapi-task-manager","Task Manager"),
                              ("fastapi-restful","FastAPI-restful"),("httpbin","httpbin"),("flaskr","Flaskr")):
            entries=[]
            for key in ("reqtest_traceable","raitg_gptoss_reqonly","raitg_gptoss_full",
                        "raitg_published_reqonly","raitg_published_full"):
                row=data[key][service]
                entries.append(f'{row["valid"]}/{row["requirements"]}; {row["mean_requirement_mutant_score"]*100:.2f}')
            table4.append(line([model,label,*entries]))
    save(out/"supplement1-raitg-rows.tex",table3)
    save(out/"supplement2-raitg-services-rows.tex",table4)
    primary=load(RESULTS/"prospective-diagnostic/summary.json")
    cells={(c["model"],c["wording"],c["strategy"]):c for c in primary["cells"]}
    more=load(RESULTS/"extensions/analysis.json")
    original=more["original"]
    stages=original["stages"]
    ablation=[]
    for name,label in (("syntax","Compiles"),("test_function","Test function"),
                       ("static_assertion","Static assertion"),("pytest_exit_zero","Exit zero"),
                       ("strict","Strict gate"),("traced","Observed assertion")):
        row=stages[name]
        ablation.append(line([label,"Suites",row["retained"],row["excluded"]]))
    mut=stages["mutation"]
    ablation.extend([line(["Nonzero exit","Pairs",mut["process"],mut["executed"]-mut["process"]]),
                     line(["Call assertion","Pairs",mut["attributable"],mut["process"]-mut["attributable"]])])
    save(out/"table4-stages-rows.tex",ablation)
    table5=[]
    for model in ("20b","120b"):
        for wording,label in (("precise","Precise"),("vague","Less explicit")):
            entries=[]
            for condition in ("published_prompt","basic","traceable","contract"):
                c=cells[f"openai/gpt-oss-{model}",wording,condition]
                detail=original["cells"][f"{model}-{wording}-{condition}"]
                assert c["strict"]==detail["passes"] and abs(c["score"]-detail["score"])<1e-9
                entries.append(f'{c["strict"]} / {c["score"]*100:.2f} / {detail["matched_score"]*100:.2f}')
            table5.append(line([model.upper(),label,*entries]))
    save(out/"supplement4-prospective-rows.tex",table5)
    candidates=load(RESULTS/"candidate-analysis/summary.json")
    by_model=[]
    for study,model,label in (("original","20b","GPT-OSS 20B"),("original","120b","GPT-OSS 120B"),
                              ("original","pooled","GPT-OSS pooled"),("business","pooled","Qwen")):
        arms=candidates[study][model]
        p,b=arms["published_prompt"],arms["basic"]
        assert p["planned"]==b["planned"] and p["candidates"]==0 and p["strict"]==p["matched"]
        by_model.append(line([label,b["planned"],p["strict"],b["strict"],
                              f'{b["with_candidates"]}/{b["rejected"]}',b["candidates"],
                              *[f'{b["expected"][str(k)]:.2f}' for k in (1,2,3)],b["matched"]]))
    save(out/"table5-candidates-rows.tex",by_model)
    qwen=candidates["business"]["pooled"]
    basic=qwen["basic"]
    limits=[]
    for key,label in (("expected","Recorded order"),("isolated","Also reproduced alone"),
                      ("isolated_direct","Also reproduced alone and screened direct"),
                      ("inspected","Tests inspected across rejected files")):
        curve=basic[key]
        values=[curve[str(k)] for k in (0,1,2,3,4,max(map(int,curve)))]
        limits.append(line([label,*[str(int(v)) if key=="inspected" or i in (0,5) else f"{v:.2f}"
                                   for i,v in enumerate(values)]]))
    save(out/"table5-limits-rows.tex",limits)
    threshold_rows=[]
    for key,label in (("expected","Recorded order"),("isolated","Also reproduced alone"),
                      ("isolated_direct","Also reproduced alone and screened direct")):
        result=candidates["business"]["threshold_sensitivity"][key]
        cells=[result["pooled"],result["services"]["warehouse"],result["services"]["library"]]
        leads=[r["first_lead"] if r["first_lead"] is not None else "None" for r in cells]
        counts=result["omission_counts"]
        bins=[counts.get(str(k),0) for k in range(2,6)]
        assert sum(bins)==len(result["omit_one"])==32
        threshold_rows.append(line([label,*leads,*bins]))
    save(out/"table5-thresholds-rows.tex",threshold_rows)
    outputs=[]
    for key,label in (("published_prompt","Published"),("basic","Basic")):
        arm=qwen[key]
        outputs.append(line([label,arm["functions"],arm["multi"],arm["passes"],arm["strict"],
                             arm["candidates"],arm["matched"]-arm["strict"]]))
    save(out/"table6-qwen-rows.tex",outputs)
    prompt_rows=[]
    for key,label in (("published_prompt","Published"),("basic","Basic"),("traceable","Traceable"),("contract","Contract")):
        row=original["strategy"][key]
        def interval(metric):
            if key=="basic":
                return "Baseline"
            sign=-1 if key!="published_prompt" else 1
            contrast=original["contrasts"][key+"_minus_basic" if sign==1 else "basic_minus_"+key][metric]
            a,b=sorted(round(x*sign*100,10) for x in contrast["interval"])
            return "$"+f'{sign*contrast["difference"]*100:+.2f}\\ [{a:.2f},{b:.2f}]$'
        prompt_rows.append(line([label,row["functions"],row["multi"],f'{row["score"]*100:.2f}',
                                 f'{row["matched_score"]*100:.2f}',row["matched"]-row["kills"],
                                 interval("score"),interval("matched_score")]))
    save(out/"table6-rules-rows.tex",prompt_rows)
    sensitivity=load(RESULTS/"scoring-sensitivity/summary.json")
    service_rows=[]
    for study,service,label in (("original","fastapi_items","FastAPI"),
                                ("original","flaskrestx_todos","Flask-RESTX"),
                                ("business","warehouse","Warehouse"),
                                ("business","library","Library")):
        cell=sensitivity[study]["services"][service]
        counts=[" / ".join(map(str,cell[k])) for k in ("published_prompt","basic")]
        gaps=[]
        for delta in cell["gap_counts"]:
            gap=(Decimal(100*delta)/cell["pairs_per_arm"]).quantize(Decimal("0.01"),rounding=ROUND_HALF_UP)
            gaps.append(f"{gap:+.2f}" if gap else "0.00")
        service_rows.append(line([label,cell["pairs_per_arm"],*counts,*gaps]))
    save(out/"table6-services-rows.tex",service_rows)
    factorial=[]
    for key in ("low-0","low-1","high-0","high-1"):
        row=more["factorial"]["cells"][key]
        factorial.append(line([key.split("-")[0].title(),"Given" if key.endswith("1") else "Absent",
                               f'{row["passes"]}/{row["n"]}', f'{row["kills"]}/{2*row["n"]}', f'{100*row["score"]:.2f}']))
    save(out/"table7-factorial-rows.tex",factorial)
    effects=[]
    for key,label in (("fixture","Identifier"),("detail","Detail")):
        values=more["factorial"][key]["intents"]["fastapi_items"]
        effects.append(line([label,*[f'{100*values[i]:+.2f}' for i in ("F1","F2","F3","F4")]]))
    save(out/"table7-intents-rows.tex",effects)
    cluster=load(RESULTS/"supplementary-evidence/cluster-sensitivity.json")
    table6=[]
    for key,label in (
        ("published_prompt_minus_basic","Published prompt minus basic"),
        ("traceable_minus_basic","Traceable minus basic"),
        ("contract_minus_basic","Contract minus basic"),
        ("traceable_minus_published_prompt","Traceable minus published prompt"),
        ("contract_minus_published_prompt","Contract minus published prompt"),
        ("contract_minus_traceable","Contract minus traceable"),
        ("precise_minus_vague","Precise minus less explicit"),
        ("120b_minus_20b","120B minus 20B")):
        row=cluster["contrasts"][key]
        lo,hi=[v*100 for v in row["leave_one_out_range"]]
        table6.append(line([label,f'{row["difference"]*100:.2f}',f'{row["p_exact"]:.5f}',
                            f'{row["p_holm"]:.3f}',f"$[{lo:.2f},{hi:.2f}]$"]))
    save(out/"table8-sensitivity-rows.tex",table6)
    # Fig. 1 is the protocol schema. Fig. 2 derives all counts from the archive.
    save(out/"reqtest-diagnostic-workflow.mmd",(DIAGRAMS/"reqtest-diagnostic-workflow.mmd").read_text(encoding="utf-8-sig").splitlines())
    s=primary["total"]
    statuses=s["status"]
    assert sum(statuses.values())==s["planned"]
    assert s["syntax"]==s["structure_and_test"]
    assert statuses["syntax_error"]==s["planned"]-s["syntax"]
    assert statuses["reference_pass"]==s["strict"]
    assert sum(n for name,n in statuses.items() if name not in {"reference_pass","syntax_error"})==s["syntax"]-s["strict"]
    values=[s["planned"],s["syntax"],s["planned"]-s["syntax"],s["strict"],s["syntax"]-s["strict"],s["full"],s["positive"]-s["full"]]
    n,valid,syntax,passed,failed,both,one=values
    assert s["observed"]==passed==both+one
    planned=sum(r["listed"] for r in original["rows"])
    detected=both*2+one
    assert mut["attributable"]==detected and mut["executed"]==passed*2
    figure2=f'''flowchart LR
    A["{n} suites returned<br/>100% of plan"] --> B["{valid} valid · {100*valid/n:.1f}%<br/>Static sites found"]
    A --> X["{syntax} syntax error<br/>{100*syntax/n:.1f}%"]
    B --> C["{passed} pass · {100*passed/valid:.1f}%<br/>{s['observed']} traced · 100%"]
    B --> Y["{failed} fail · {100*failed/valid:.1f}%<br/>Reference check"]
    C --> D["{both} suites · {100*both/passed:.1f}%<br/>Detected both<br/>mutants"]
    C --> E["{one} suites · {100*one/passed:.1f}%<br/>Detected one<br/>mutant"]
    D --> F["{detected} detections<br/>{mut['executed']} executed pairs<br/>{planned} planned pairs"]
    E --> F
    F --> G["Strict score<br/>{detected}/{planned} = {100*detected/planned:.2f}%"]
    classDef neutral fill:#E8EEF6,stroke:#52677E,color:#1B3248;
    classDef pass fill:#E4F0E8,stroke:#588265,color:#173D28;
    classDef fail fill:#FAECE8,stroke:#A85B49,color:#722F1F;
    class A,B,F neutral;
    class C,D,E,G pass;
    class X,Y fail;'''
    save(out/"reqtest-diagnostic-results.mmd",figure2.splitlines())
    assert figure2.strip()==(DIAGRAMS/"reqtest-diagnostic-results.mmd").read_text(encoding="utf-8-sig").strip()
    paths=sorted(out.glob("*.tex"))+sorted(out.glob("*.mmd"))
    save(out/"source-SHA256SUMS",[f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}" for f in paths])
    print("Generated table rows and diagram source in",out)

if __name__=="__main__":main()
