"""Checks for plans/rhyme-time.json. Run: python3 tests/test_plan.py"""
import json, re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from parse import load_source, parse

plan = json.loads((ROOT / "plans" / "rhyme-time.json").read_text())
std = json.loads((ROOT / "plans" / "standards.json").read_text())
failures, passed = [], 0

def check(name, cond, detail=""):
    global passed
    if cond:
        passed += 1
    else:
        failures.append(name + (": " + str(detail) if detail else ""))

body = load_source()
blocks = parse(body)
rh = plan["rhymes"]
ids = [r["id"] for r in rh]
check("source has 305 rhymes", len(blocks) == 305, len(blocks))
check("plan has 303 rhymes", len(rh) == 303, len(rh))
check("ids unique", len(set(ids)) == len(ids))
excl = {e["number"] for e in plan["meta"]["excluded"]}
check("excluded are 83 and 268", excl == {83, 268}, excl)
check("excluded carry their ids", [e.get("id") for e in plan["meta"]["excluded"]] == ["rmg-083", "rmg-268"], plan["meta"]["excluded"])
check("excluded ids never in an order", not any(e["id"] in o for e in plan["meta"]["excluded"] for o in plan["orders"].values()))
nums = {r["number"] for r in rh}
check("plan plus excluded covers the book", nums | excl == set(range(1, 306)) and not (nums & excl))

# word for word
bad = [r["id"] for r in rh if r["text"] != blocks[r["number"] - 1]["text"].replace("_", "")]
check("every rhyme is word for word from the 1916 book", not bad, bad[:5])
check("no italic marks left", all("_" not in r["text"] for r in rh))

KINDS = {"act", "bounce", "fingers", "clap", "count", "riddle", "lullaby", "sounds", "circle", "twister", "say"}
for r in rh:
    c = r["content"]
    check(r["id"] + " kind", r["kind"] in KINDS, r["kind"])
    check(r["id"] + " action", isinstance(r["action"], str) and 15 <= len(r["action"]) <= 220, r["action"])
    check(r["id"] + " minutes", r["minutes"] == 5)
    check(r["id"] + " severity", c["severity"] in ("none", "low", "medium", "high"))
    if c["severity"] in ("medium", "high"):
        check(r["id"] + " note", bool(c["note"]) and len(c["note"]) < 320)
    else:
        check(r["id"] + " no note", c["note"] is None)
    if c["severity"] == "high":
        check(r["id"] + " skip summary", bool(c.get("skip_summary")) and len(c["skip_summary"]) < 200)
    if r["kind"] == "riddle":
        check(r["id"] + " riddle answer", bool(r["answer"]))
    else:
        check(r["id"] + " no answer", r["answer"] is None)
    ends = set()
    for line in r["text"].split("\n"):
        m = re.findall(r"[A-Za-z']+", line)
        if m:
            ends.add(m[-1].strip("'").lower())
    check(r["id"] + " rhyme pairs are line endings", all(a in ends and b in ends and a != b for a, b in r["rhyme_pairs"]), r["rhyme_pairs"])
    codes = [s["code"] for s in r["standards"]]
    check(r["id"] + " IT-LC 9", "IT-LC 9" in codes)
    check(r["id"] + " P-LIT 1 only with pairs", ("P-LIT 1" in codes) == bool(r["rhyme_pairs"]))
    check(r["id"] + " P-MATH 1 only on counting", ("P-MATH 1" in codes) == (r["kind"] == "count"))
    for s in r["standards"]:
        check(r["id"] + " wording", s["wording"] == "supports practice toward")
        check(r["id"] + " code known", s["code"] in std["codes"])

sev = {}
for r in rh:
    sev[r["content"]["severity"]] = sev.get(r["content"]["severity"], 0) + 1
check("3 high rhymes", sev.get("high") == 3, sev)
check("severity counts match meta", sev == plan["meta"]["severity_counts"])

for name, seq in plan["orders"].items():
    check("order %s is a full permutation" % name, sorted(seq) == sorted(ids))
for name, picks in plan["learn_by_heart"].items():
    seq = plan["orders"][name]
    byid = {r["id"]: r for r in rh}
    check("learn picks %s: 2 per full week" % name, len(picks) >= 2 * (len(seq) // 7), len(picks))
    check("learn picks %s are gentle and not riddles" % name,
          all(byid[i]["content"]["severity"] in ("none", "low") and byid[i]["kind"] != "riddle" for i in picks))
fav = plan["orders"]["favorites_first"][:61]
check("favorites first carry no notes", all({r["id"]: r for r in rh}[i]["content"]["severity"] in ("none", "low") for i in fav))

# standards text is word for word from the official ELOF PDF
elof_path = ROOT / "standards-src" / "elof.txt"
if elof_path.exists():
    elof = re.sub(r"\s+", " ", elof_path.read_text())
    for code, s in std["codes"].items():
        check("ELOF text for " + code, ("Goal %s. %s" % (code, s["text"])) in elof, code)
else:
    print("note: standards-src/elof.txt not present; run scripts/check_standards.py for the live check")

# our own writing: no em or en dashes, no double hyphen dashes
own = []
for r in rh:
    own += [r["action"], r["content"]["note"] or "", r["content"].get("skip_summary") or "", r["answer"] or ""]
own.append(json.dumps(plan["meta"]))
check("no em or en dashes in Omega text", not any(("\u2014" in t or "\u2013" in t or "--" in t) for t in own))
for ns in plan["meta"]["next_shelf"]:
    check("next shelf link form " + ns["name"], ns["link"] is None or re.fullmatch(r"https://x\.ai/bot/[A-Za-z0-9_-]+", ns["link"]))

print("passed %d checks" % passed)
print("plan: %d rhymes, %s" % (len(rh), sev))
if failures:
    print("FAILED %d" % len(failures))
    for f in failures[:40]:
        print(" -", f)
    sys.exit(1)
print("ALL CHECKS PASSED")
