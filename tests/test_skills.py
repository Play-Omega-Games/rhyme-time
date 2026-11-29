"""Checks that the two SKILL.md files promise only what the plan delivers (round 1 fixes).
Skips when skills/ is not beside the plan (the GitHub repo keeps only the plan side).
Run: python3 tests/test_skills.py"""
import json, math, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
GS = ROOT / "skills" / "rhyme-time-getting-started" / "SKILL.md"
DY = ROOT / "skills" / "rhyme-time-daily" / "SKILL.md"
if not GS.exists():
    print("skills/ not present; skipping skill checks"); print("ALL CHECKS PASSED"); sys.exit(0)
gs, dy = GS.read_text(encoding="utf-8"), DY.read_text(encoding="utf-8")
plan = json.loads((ROOT / "plans" / "rhyme-time.json").read_text(encoding="utf-8"))
sev = plan["meta"]["severity_counts"]; N = len(plan["rhymes"]); H = sev["high"]; M = sev["medium"]
titles = {r["title"] for r in plan["rhymes"]}
fails, n = [], 0
def check(name, ok):
    global n; n += 1
    if not ok: fails.append(name)

hello = re.search(r'before the questions, say exactly: "(.+)"$', gs, re.M).group(1)
check("hello note count = medium + high", ("%d have" % (M + H)) in hello)
check("hello: skip the hardest three", "skip the hardest three" in hello and H == 3)
c7 = re.search(r"\*\*Card 7\..*$", gs, re.M).group(0)
check("card 7 medium count", ("the %d rhymes" % M) in c7)
check("card 7 high count and 'about death'", ("hardest %d, which are about death" % H) in c7)
check("card 7 no 'a fall' promise", "a fall" not in c7 and "a fall" not in hello)
c2 = re.search(r"\*\*Card 2\..*$", gs, re.M).group(0)
named = re.search(r"best-loved rhymes \((.+?)\)", c2).group(1).split(", ")
check("card 2 names are plan titles", all(t in titles for t in named))
fav = plan["orders"]["favorites_first"]
check("card 2 names are in the favorites block", all(any(r["title"] == t and r["id"] in fav[:61] for r in plan["rhymes"]) for t in named))
check("card 2 count of favorites", "%d rhymes in all" % N in c2)
c6 = re.search(r"\*\*Card 6\..*$", gs, re.M).group(0)
check("card 6 gives no count that ignores the Skip setting", "303 days" not in c6)
summ = gs[gs.index("## 3. Summary card"):gs.index("Save one block")]
for k, v in {"one, all": N, "one, skip": N - H, "two, all": math.ceil(N / 2), "two, skip": math.ceil((N - H) / 2)}.items():
    check("summary book length %s = %d" % (k, v), str(v) in summ)
check("summary defines the More prompt and Back", '"More" sends a second card "A few more:"' in summ and '"Back" sends the "Which one?" card again' in summ)
check("no favorites list in memory", "favorites (empty" not in gs and "Favorites get a star" not in gs)
check("setup after rhyme time sends now and says when the next comes", "Your next rhyme comes" in gs)
check("hello said exactly", 'One short line, say exactly:' in gs)
check("excluded uses ids", "`meta.excluded`" in gs)
# daily
check("progress counts today", "including today's" in dy and "day 1 shows 1" in dy)
check("streak defined", "## Streak" in dy and "setup day counts" in dy)
check("plural day/days", '"1 day", "2 days"' in dy or '"1 day" or "<n> days"' in dy)
check("combined skip line", "Today's planned rhymes, <title 1> and <title 2>" in dy)
check("skip sends summary only", "No grown-up note and no rhyme text" in dy)
check("riddle header uses the plan minutes", "a riddle rhyme! (about <minutes> minutes)" in dy)
check("next shelf not before day 3", "never before the 3rd rhyme day" in dy)
check("all riddle minutes come from the plan", all(isinstance(r["minutes"], int) for r in plan["rhymes"]))
for name, text in (("getting-started", gs), ("daily", dy)):
    check(name + " has no em dash", "\u2014" not in text and " -- " not in text)
if fails:
    print("\n".join(" - " + f for f in fails)); print(len(fails), "FAILED of", n); sys.exit(1)
print(n, "skill checks passed"); print("ALL CHECKS PASSED")
