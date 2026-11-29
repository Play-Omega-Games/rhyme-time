"""Build plans/rhyme-time.json and plans/standards.json from The Real Mother Goose (1916).
Usage: python3 scripts/build.py [--fetch]
--fetch downloads the source text from the Project Gutenberg mirrors first.
"""
import json, re, sys, pathlib, urllib.request, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from parse import load_source, parse, titles_list
import curation as C

SRC = ROOT / "src" / "pg10607.txt"
MIRRORS = [
    "https://gutenberg.pglaf.org/cache/epub/10607/pg10607.txt",
    "https://aleph.gutenberg.org/cache/epub/10607/pg10607.txt",
    "https://www.gutenberg.org/cache/epub/10607/pg10607.txt",
]
BUILT = "2026-11-26"
ELOF = "https://headstart.gov/sites/default/files/pdf/elof-ohs-framework.pdf"

STANDARDS = {
    "IT-LC 9": {"framework": "Head Start ELOF", "domain": "Language and Communication (infant/toddler)",
                "text": "Child attends to, repeats, and uses some rhymes, phrases, or refrains from stories or songs.",
                "band": "birth to 36 months", "activity": "sayItTogether", "ages": ["0", "1"]},
    "P-LIT 1": {"framework": "Head Start ELOF", "domain": "Literacy (preschool)",
                "text": "Child demonstrates awareness that spoken language is composed of smaller segments of sound.",
                "band": "36 to 60 months", "activity": "fillInRhyme", "ages": ["3"]},
    "P-MATH 1": {"framework": "Head Start ELOF", "domain": "Mathematics Development (preschool)",
                 "text": "Child knows number names and the count sequence.",
                 "band": "36 to 60 months", "activity": "countAlong", "ages": ["3"]},
}
ACTIVITIES = {
    "sayItTogether": "Saying the rhyme together, with its actions, for babies and toddlers",
    "fillInRhyme": "The fill-in-the-rhyme game: the grown-up pauses and the child says the rhyming word",
    "countAlong": "Counting along on fingers in a counting rhyme",
}

def fetch():
    last = None
    for u in MIRRORS:
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "OmegaHomeLibrary/1.0"})
            data = urllib.request.urlopen(req, timeout=60).read()
            if b"THE REAL MOTHER GOOSE" in data:
                SRC.parent.mkdir(parents=True, exist_ok=True)
                SRC.write_bytes(data); return u
        except Exception as e:
            last = e
    raise SystemExit("could not download the source: %s" % last)

def display_titles(body):
    t = titles_list(body)
    out = []
    i = 0
    while i < len(t):
        if t[i] == "Where Are You Going, My Pretty" and t[i + 1] == "Maid?":
            out.append(t[i] + " " + t[i + 1]); i += 2; continue
        out.append(t[i]); i += 1
    return out

def norm(s):
    return re.sub(r"[^a-z]", "", s.lower())

def load_actions():
    acts = {}
    for f in sorted((ROOT / "curation").glob("actions-*.tsv")):
        for line in f.read_text().splitlines():
            if not line.strip():
                continue
            n, play, text = line.split("|", 2)
            acts[int(n)] = (play, text)
    return acts

def clean(text):
    return text.replace("_", "")

def line_end_words(text):
    words = []
    for line in text.split("\n"):
        m = re.findall(r"[A-Za-z']+", line)
        words.append(m[-1].strip("'").lower() if m else None)
    return words

def rhyme_pairs(text):
    stanzas = [s for s in text.split("\n\n")]
    pairs, seen = [], set()
    for st in stanzas:
        ends = [w for w in line_end_words(st) if w]
        for i, a in enumerate(ends):
            for j in (i + 1, i + 2, i + 3):
                if j >= len(ends):
                    break
                b = ends[j]
                if a == b:
                    continue
                k = 3 if min(len(a), len(b)) > 3 else 2
                if len(a) >= 2 and len(b) >= 2 and a[-k:] == b[-k:]:
                    key = tuple(sorted((a, b)))
                    if key not in seen:
                        seen.add(key); pairs.append([a, b])
                    break
    return pairs

def std_entry(code):
    s = STANDARDS[code]
    e = {"framework": s["framework"], "code": code, "band": s["band"], "activity": s["activity"],
         "wording": "supports practice toward", "source": ELOF, "verified": BUILT, "ages": s["ages"]}
    return e

def build():
    body = load_source(SRC)
    blocks = parse(body)
    titles = display_titles(body)
    assert len(titles) == len(blocks) == 305, (len(titles), len(blocks))
    for t, b in zip(titles, blocks):
        a, c = norm(t), norm(b["title_caps"])
        assert a == c or a in c or c in a or t.startswith("Forehead"), (t, b["title_caps"])
    acts = load_actions()
    rhymes, excluded = [], []
    for n, (t, b) in enumerate(zip(titles, blocks), start=1):
        if n in C.NO:
            excluded.append({"id": "rmg-%03d" % n, "number": n, "title": t, "reason": C.NO[n]}); continue
        play, action = acts[n]
        answer = None
        if play == "riddle":
            m = re.search(r"The answer(?: is|:) (.+?)\.?$", action)
            answer = m.group(1).rstrip(".")
            action = action[:m.start()].strip()
        text = clean(b["text"])
        sev = "high" if n in C.HIGH else "medium" if n in C.MEDIUM else "low" if n in C.LOW else "none"
        note = C.HIGH[n][0] if n in C.HIGH else C.MEDIUM.get(n)
        content = {"severity": sev, "note": note}
        if n in C.HIGH:
            content["skip_summary"] = C.HIGH[n][1]
        stds = [std_entry("IT-LC 9")]
        pairs = rhyme_pairs(text)
        if pairs:
            stds.append(std_entry("P-LIT 1"))
        if play == "count":
            stds.append(std_entry("P-MATH 1"))
        rhymes.append({
            "id": "rmg-%03d" % n, "number": n, "title": t, "kind": play,
            "words": len(text.split()), "minutes": 5,
            "text": text, "action": action, "answer": answer,
            "rhyme_pairs": pairs, "content": content, "standards": stds,
        })
    by_num = {r["number"]: r for r in rhymes}
    fav = [by_num[n]["id"] for n in C.FAVORITES_FIRST]
    rest = [r["id"] for r in rhymes if r["number"] not in set(C.FAVORITES_FIRST)]
    orders = {"favorites_first": fav + rest, "book": [r["id"] for r in rhymes]}
    learn = {}
    for name, seq in orders.items():
        picks = []
        for w in range(0, len(seq), 7):
            week = [by_num[int(i[4:])] for i in seq[w:w + 7]]
            cand = [r for r in week if r["kind"] != "riddle" and r["content"]["severity"] in ("none", "low")]
            cand.sort(key=lambda r: (r["words"], seq.index(r["id"])))
            picks += [r["id"] for r in cand[:2]]
        learn[name] = picks
    sev_counts = {}
    for r in rhymes:
        sev_counts[r["content"]["severity"]] = sev_counts.get(r["content"]["severity"], 0) + 1
    plan = {
        "meta": {
            "name": "Rhyme Time: Mother Goose a Day",
            "series": "Omega Home Library: Little Shelf",
            "version": 1, "built": BUILT,
            "book": {"title": "The Real Mother Goose", "illustrator": "Blanche Fisher Wright", "year": 1916,
                     "rhymes_in_book": 305, "rhymes_in_plan": len(rhymes)},
            "length": "about 5 minutes a rhyme",
            "ages": "0 to 4",
            "severity_levels": {
                "none": "nothing flagged",
                "low": "a passing old word, a bump or a scolding told as a joke",
                "medium": "a note for the grown-up first: hurt, death, or a child or animal treated harshly",
                "high": "a note first, then the rhyme waits for Read it; can be skipped with a one-line summary",
                "no": "never shown; left out of the plan",
            },
            "severity_counts": sev_counts,
            "excluded": excluded,
            "content_notes": "Omega Home Library skip-list pattern (approved by John Bianchi, Nov 26, 2026): a note before every medium and high rhyme; high rhymes wait for Read it; families may skip high rhymes with a one-line summary; rhymes marked no never appear.",
            "standards_note": "Each rhyme supports practice toward the listed Head Start ELOF goals through the named activity. Not accredited, and not a replacement for any state requirement. Goal text is in plans/standards.json.",
            "activities": ACTIVITIES,
            "learn_by_heart": "Two rhymes in every seven are marked to learn by heart: the two shortest that are not riddles and carry no note.",
            "next_shelf": [
                {"name": "Bedtime Story Night", "shelf": "Little Shelf", "link": "https://x.ai/bot/JjKgjNN2mXkU7gRDYBCiF",
                 "why": "A classic bedtime story each night, ready to read aloud, for ages 3 to 8.",
                 "when": "around age 3, or when your little one asks for a story"},
                {"name": "Story of America", "shelf": "Story Shelf", "link": "https://x.ai/bot/xkJs5oOBYvS1yMpIlFvwa",
                 "why": "America's story read aloud at bedtime, for ages 6 to 12.",
                 "when": "around age 6, when a 10-minute story is easy to sit through"},
                {"name": "Read-Aloud Chapter Book Night", "shelf": "Story Shelf", "link": None,
                 "why": "One chapter a night from a classic children's book.",
                 "when": "when your child sits through a 10-minute story"},
            ],
            "note": "Rhyme text is word for word from The Real Mother Goose (1916), public domain in the United States. Italic marks are dropped; spelling, punctuation and line breaks are the book's. Actions, games, notes and summaries are written by Omega Games.",
        },
        "orders": orders,
        "learn_by_heart": learn,
        "rhymes": rhymes,
    }
    std = {"meta": {"source": ELOF, "title": "Head Start Early Learning Outcomes Framework: Ages Birth to Five",
                    "verified": BUILT, "wording": "supports practice toward",
                    "note": "Goal text copied word for word from the official ELOF PDF. Not accredited, and not a replacement for any state requirement."},
           "activities": ACTIVITIES,
           "codes": {k: {kk: vv for kk, vv in v.items()} for k, v in STANDARDS.items()}}
    (ROOT / "plans").mkdir(exist_ok=True)
    (ROOT / "plans" / "rhyme-time.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False) + "\n")
    (ROOT / "plans" / "standards.json").write_text(json.dumps(std, indent=1, ensure_ascii=False) + "\n")
    return plan

if __name__ == "__main__":
    if "--fetch" in sys.argv:
        print("fetched", fetch())
    p = build()
    print(len(p["rhymes"]), "rhymes;", p["meta"]["severity_counts"], "; excluded", [e["number"] for e in p["meta"]["excluded"]])
