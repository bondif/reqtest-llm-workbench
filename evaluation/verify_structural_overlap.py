"""Report the cross-language identity and normalized text overlap from saved records."""
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/"results"
def load(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
def norm(text):
    return " ".join(text.casefold().split())
report={}
for model,suffix in (("120b",""),("20b","-20b")):
    files={lang:RESULTS/f"req2test-expanded-200-{lang}{suffix}"/"traceable.jsonl" for lang in ("java","php")}
    rows={lang:load(path) for lang,path in files.items()}
    ids={lang:{str(x["id"]) for x in records} for lang,records in rows.items()}
    texts={lang:{norm(x["requirement"]) for x in records} for lang,records in rows.items()}
    report[model]={"sample_counts":{lang:len(records) for lang,records in rows.items()},
                   "id_intersection":len(ids["java"]&ids["php"]),"normalized_text_intersection":len(texts["java"]&texts["php"]),
                   "input_sha256":{path.relative_to(ROOT).as_posix():hashlib.sha256(path.read_bytes()).hexdigest() for path in files.values()}}
target=RESULTS/"req2test-cross-language-overlap.json"
payload=json.dumps(report,indent=2)+"\n"
if "--check" in sys.argv:
    assert target.read_text(encoding="utf-8")==payload
else:
    target.write_text(payload,encoding="utf-8")
print(json.dumps(report,indent=2))
