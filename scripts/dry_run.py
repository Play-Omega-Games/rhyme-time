"""Reference dry run of the rhyme-time skills: setup from a fresh folder, then N rhyme days.
It follows the rules in skills/rhyme-time-daily/SKILL.md deterministically so the output can be checked.
Usage: python3 scripts/dry_run.py <plan_dir> <out_dir> <scenario>"""
import json, sys, pathlib, datetime
plan_dir, out_dir, scen = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
plan = json.loads((plan_dir / "rhyme-time.json").read_text())
std = json.loads((plan_dir / "standards.json").read_text())
R = {r["id"]: r for r in plan["rhymes"]}
SCEN = {
    "usual": dict(band="1", order="favorites_first", per_day=1, hardest="read_after_note", start="2026-11-30", days=3, time="8:00 AM"),
    "notes-riddle": dict(band="0", order="book", per_day=2, hardest="read_after_note", start="2026-11-30", days=3, time="7:00 PM", position=52),
    "high-read": dict(band="3", order="book", per_day=1, hardest="read_after_note", start="2026-11-30", days=1, time="3:30 PM", position=8),
    "older-skip": dict(band="3", order="book", per_day=2, hardest="skip", start="2026-11-30", days=3, time="10:00 AM", position=6),
    # setup finished Sat Nov 28 at 11:40 PM ET, after the 8:00 AM rhyme time: the first rhyme goes now, the next tomorrow
    "setup-late": dict(band="1", order="favorites_first", per_day=1, hardest="skip", start="2026-11-28", days=3, time="8:00 AM", setup_late="11:40 PM"),
}[scen]
prof = dict(age_band=SCEN["band"], order=SCEN["order"], per_day=SCEN["per_day"], hardest=SCEN["hardest"],
            time=SCEN["time"], tz="America/New_York", start=SCEN["start"], days="every",
            position=SCEN.get("position", 0), heard=[], skipped=[], by_heart=[], standards={},
            streak=0, best_streak=0, last_delivered=None, paused=False)
seq = plan["orders"][prof["order"]]
learn = set(plan["learn_by_heart"][prof["order"]])
out = []
def say(s=""): out.append(s)

def skip_line(rs):
    """One line for one skipped rhyme; one combined message for two or more in a row (daily skill, Skipping)."""
    if len(rs) == 1:
        return "Today's planned rhyme, %s, is one your settings skip. Here's what it's about: %s" % (rs[0]["title"], rs[0]["content"]["skip_summary"])
    names = ", ".join(r["title"] for r in rs[:-1]) + " and " + rs[-1]["title"]
    return "Today's planned rhymes, %s, are ones your settings skip. Here's what they're about: %s" % (
        names, " ".join("%s: %s" % (r["title"], r["content"]["skip_summary"]) for r in rs))

def next_fit(day_msgs):
    while prof["position"] < len(seq):
        rid = seq[prof["position"]]; r = R[rid]
        done = {h["id"] for h in prof["heard"]} | {s["id"] for s in prof["skipped"]}
        if rid in done:
            prof["position"] += 1; continue
        if prof["hardest"] == "skip" and r["content"]["severity"] == "high":
            prof["skipped"].append({"id": rid, "date": today}); prof["position"] += 1
            day_msgs.append(r)
            continue
        prof["position"] += 1
        return r
    return None

for d in range(SCEN["days"]):
    today = (datetime.date.fromisoformat(SCEN["start"]) + datetime.timedelta(days=d)).isoformat()
    msgs = []
    picks = []
    for _ in range(prof["per_day"]):
        r = next_fit(msgs)
        if r: picks.append(r)
    n = d + 1
    say("=" * 70)
    if d == 0 and SCEN.get("setup_late"):
        say("SETUP FINISHED %s %s ET, after rhyme time (%s): the first rhyme is sent now (day 1)" % (today, SCEN["setup_late"], prof["time"]))
    else:
        say("ROUTINE FIRES %s %s ET (day %d)" % (today, prof["time"], n))
    say("=" * 70)
    if msgs: say("[msg] " + skip_line(msgs)); say()
    if len(picks) == 1:
        r = picks[0]
        title = "a riddle rhyme!" if r["kind"] == "riddle" else r["title"]
        say("[msg] 🐥 Rhyme Time, day %d: %s (about %d minutes)" % (n, title, r["minutes"]))
    else:
        names = ["a riddle rhyme" if r["kind"] == "riddle" else r["title"] for r in picks]
        say("[msg] 🐥 Rhyme Time, day %d: %s (about %d minutes)" % (n, " and ".join(names), sum(r["minutes"] for r in picks)))
    say()
    for r in picks:
        if r["content"]["severity"] in ("medium", "high"):
            say("[msg] For the grown-up, before you read: " + r["content"]["note"])
            if r["content"]["severity"] == "high":
                say("[buttons] Read it | Skip today"); say("[owner taps] Read it")
            say()
        if len(picks) > 1 and r["kind"] != "riddle":
            say("[msg] **%s**" % r["title"])
        say("[msg]\n" + r["text"]); say()
        say("[msg] Do it together: " + r["action"])
        if r["kind"] == "riddle":
            say("Can you guess what it is?"); say("[buttons] Tell us the answer"); say("[owner taps] Tell us the answer"); say("[msg] It's %s!" % r["answer"])
        say()
    withpairs = [p for p in picks if p["rhyme_pairs"]]
    r = withpairs[0] if withpairs else picks[-1]
    band = prof["age_band"]
    if band == "0":
        game = "Say it again: once more, slowly and face to face, doing the action with your baby."
    elif band == "1":
        line = [l.strip() for l in r["text"].split("\n") if l.strip()][0]
        game = "Say it again: this time stop just before the last word of \"%s\" and wait a moment for any sound or word, then say it together." % line.rstrip(",;:.!?")
    else:
        if r["rhyme_pairs"]:
            a, b = r["rhyme_pairs"][0]
            game = "Say it again and stop before '%s'. Can they find the word that rhymes with '%s'? What else rhymes with '%s'? Silly words count!" % (b, a, a)
        else:
            game = "Say it again and clap the beat together."
        if r["kind"] == "count":
            game += " Count along on your fingers."
    say("[msg] " + game)
    if any(p["id"] in learn for p in picks):
        say("[msg] ⭐ One to learn by heart. Say it in the bath, in the car or at bedtime this week.")
    prof["last_delivered"] = today
    # owner taps We did it
    for p in picks:
        prof["heard"].append({"id": p["id"], "date": today, "minutes": 5})
        for s in p["standards"]:
            if band in s["ages"]:
                prof["standards"][s["code"]] = prof["standards"].get(s["code"], 0) + 1
    prof["streak"] += 1; prof["best_streak"] = max(prof["best_streak"], prof["streak"])
    say("[msg] Rhymes so far: %d of 303 · Streak: %d %s" % (len(prof["heard"]), prof["streak"], "day" if prof["streak"] == 1 else "days"))  # counts today's rhyme(s)
    say("[buttons] We did it | We know it by heart | Skip today")
    say("[owner taps] We did it" + (" ; then We know it by heart" if n == 3 else ""))
    if n == 3:
        prof["by_heart"].append({"id": picks[0]["id"], "date": today})
    nxt = None
    for rid in seq[prof["position"]:]:
        if prof["hardest"] == "skip" and R[rid]["content"]["severity"] == "high":
            continue
        nxt = R[rid]; break
    if nxt:
        say("[msg] Lovely! Next time: %s." % ("a riddle" if nxt["kind"] == "riddle" else nxt["title"]))
    if d == 0 and SCEN.get("setup_late"):
        say("[msg] Your next rhyme comes tomorrow at %s." % prof["time"])
    say("[check] Next shelf: %s" % ("not mentioned (never before the 3rd rhyme day)" if n < 3 else "not mentioned (no milestone reached)"))
    say()
out_dir.mkdir(parents=True, exist_ok=True)
(out_dir / ("routine-3-days-%s.txt" % scen)).write_text("\n".join(out) + "\n")
card = dict(profile=prof, heard_titles=[(h["date"], R[h["id"]]["title"] if R[h["id"]]["kind"] != "riddle" else "A riddle rhyme") for h in prof["heard"]],
            skipped_titles=[(s["date"], R[s["id"]]["title"]) for s in prof["skipped"]],
            by_heart_titles=[(b["date"], R[b["id"]]["title"]) for b in prof["by_heart"]],
            standards={k: dict(count=v, text=std["codes"][k]["text"], activity=std["activities"][std["codes"][k]["activity"]]) for k, v in prof["standards"].items()})
(out_dir / ("library-card-state-%s.json" % scen)).write_text(json.dumps(card, indent=1, ensure_ascii=False) + "\n")
print("\n".join(out))
