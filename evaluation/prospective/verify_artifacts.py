"""Verify or write a byte-level manifest for the released prospective experiment."""
import argparse
import hashlib
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument("--out",type=Path,required=True)
p.add_argument("--check",action="store_true")
args=p.parse_args()
out=args.out
target=out/"SHA256SUMS"
excluded={target.name,"progress.json","generation-finished"}
paths=[f for f in out.rglob("*") if f.is_file() and f.name not in excluded and f.suffix not in {".lock",".tmp"}]
lines=[f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(out).as_posix()}" for f in sorted(paths,key=lambda path:path.relative_to(out).as_posix())]
text="\n".join(lines)+"\n"
if args.check:
    if target.read_text(encoding="utf-8")!=text:raise SystemExit("Artifact data differ from manifest")
else:
    target.write_text(text,encoding="utf-8")
print(f"Verified {len(lines)} artifact files" if args.check else f"Recorded {len(lines)} artifact files")
