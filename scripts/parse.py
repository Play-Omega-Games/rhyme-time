"""Parse The Real Mother Goose (1916), Gutenberg #10607, into rhymes, word for word."""
import re, json, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
def load_source(path=ROOT/"src"/"pg10607.txt"):
    raw = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    start = raw.index("*** START OF THE PROJECT GUTENBERG EBOOK")
    end = raw.index("*** END OF THE PROJECT GUTENBERG EBOOK")
    return raw[start:end]
def titles_list(body):
    a = body.index("A LIST OF THE RHYMES") + len("A LIST OF THE RHYMES")
    b = body.index("AN ALPHABETICAL LIST OF")
    return [t.strip() for t in body[a:b].split("\n") if t.strip()]
def parse(body):
    marker = "  THE REAL\nMOTHER GOOSE\n"
    i = body.rindex(marker) + len(marker)
    main = body[i:]
    blocks = [b for b in re.split(r"\n\s*\n\s*\n", main) if b.strip()]
    rhymes = []
    for b in blocks:
        lines = b.strip("\n").split("\n")
        title = lines[0].strip()
        rest = "\n".join(lines[1:]).strip("\n")
        if not rest.strip():
            raise ValueError("empty rhyme block: %r" % title)
        rhymes.append({"title_caps": title, "text": rest})
    return rhymes
if __name__ == "__main__":
    body = load_source()
    t = titles_list(body); r = parse(body)
    print(len(t), "titles in list;", len(r), "blocks")
    for x, y in zip(t, r):
        if x.upper().replace("’","'") != y["title_caps"].upper():
            print("MISMATCH", repr(x), repr(y["title_caps"]))
