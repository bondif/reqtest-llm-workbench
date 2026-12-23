"""Reproduce the paper Mermaid figures as PNG using pinned Mermaid JS and Chromium."""
import argparse
import hashlib
from html import escape
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageChops

p=argparse.ArgumentParser()
p.add_argument("--mermaid-js",type=Path,required=True)
p.add_argument("--browser",type=Path,required=True)
p.add_argument("sources",nargs="+",type=Path)
args=p.parse_args()
script=args.mermaid_js.resolve()
expected="d0830a6c05546e9edb8fe20a8f545f3e0dc7c4c3134d584bad9c13a99d7a71e0"
assert hashlib.sha256(script.read_bytes()).hexdigest()==expected, "Mermaid JS must be the archived 11.12.2 build"
for source in args.sources:
    source=source.resolve()
    code=source.read_text(encoding="utf-8-sig")
    output=source.with_suffix(".png")
    html=f"""<!doctype html><meta charset="utf-8"><style>
    body {{margin:0;background:white;width:1600px;height:1800px;display:grid;place-items:center}}
    .mermaid {{width:1500px;text-align:center}} .mermaid svg {{max-width:1460px!important;max-height:1700px!important}}
    .edgeLabel,.edgeLabel span {{background:#fff!important}}
    </style><script src="{script.as_uri()}"></script>
    <script>mermaid.initialize({{startOnLoad:true,securityLevel:'loose',theme:'base',
      themeVariables:{{fontFamily:'Arial',fontSize:'24px',lineColor:'#45556A'}},
      flowchart:{{htmlLabels:true,curve:'linear',nodeSpacing:25,rankSpacing:38}}}});</script>
    <pre class="mermaid">{escape(code)}</pre>"""
    with tempfile.TemporaryDirectory(prefix="reqtest-mermaid-") as tmp:
        temp=Path(tmp)
        page=temp/"diagram.html"
        page.write_text(html,encoding="utf-8")
        subprocess.run([str(args.browser),"--headless=new","--disable-gpu","--hide-scrollbars","--no-first-run",
                        f"--user-data-dir={temp/'profile'}","--virtual-time-budget=5000","--force-device-scale-factor=2",
                        "--window-size=1600,1800",f"--screenshot={output}",page.as_uri()],
                       check=True,capture_output=True,timeout=60)
    with Image.open(output) as raw:
        rgb=raw.convert("RGB")
        bounds=ImageChops.difference(rgb,Image.new("RGB",rgb.size,"white")).getbbox()
        if not bounds or bounds[2]-bounds[0]<200 or bounds[3]-bounds[1]<200:
            raise RuntimeError("Blank or incomplete diagram")
        x1,y1,x2,y2=bounds
        pad=35
        rgb.crop((max(0,x1-pad),max(0,y1-pad),min(rgb.width,x2+pad),min(rgb.height,y2+pad))).save(output,dpi=(300,300))
    print(output)
