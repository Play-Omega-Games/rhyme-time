"""Download the official Head Start ELOF PDF and check every goal's text word for word (needs pdftotext).
Run: python3 scripts/check_standards.py"""
import json, re, subprocess, sys, pathlib, urllib.request
ROOT = pathlib.Path(__file__).resolve().parent.parent
std = json.loads((ROOT / "plans" / "standards.json").read_text())
d = ROOT / "standards-src"; d.mkdir(exist_ok=True)
pdf = d / "elof-ohs-framework.pdf"
req = urllib.request.Request(std["meta"]["source"], headers={"User-Agent": "Mozilla/5.0"})
pdf.write_bytes(urllib.request.urlopen(req, timeout=60).read())
subprocess.run(["pdftotext", "-layout", str(pdf), str(d / "elof.txt")], check=True)
text = re.sub(r"\s+", " ", (d / "elof.txt").read_text())
bad = [c for c, s in std["codes"].items() if ("Goal %s. %s" % (c, s["text"])) not in text]
for c, s in std["codes"].items():
    print("OK  " if c not in bad else "FAIL", c, s["text"])
sys.exit(1 if bad else 0)
