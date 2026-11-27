# Rhyme Time: sources and licenses (INTERNAL ONLY, never shown to owners)

Checked Fri Nov 26, 2026 (ET).

| Item | Source | License or status | Credit needed |
|---|---|---|---|
| Rhyme text, 303 rhymes | The Real Mother Goose, illustrated by Blanche Fisher Wright, 1916 (the title page in the file reads "1916"). Transcription: Project Gutenberg #10607, downloaded from the official mirror https://gutenberg.pglaf.org/cache/epub/10607/pg10607.txt (www.gutenberg.org returned 503 to scripts). Catalog record: https://gutenberg.pglaf.org/cache/epub/10607/pg10607.rdf | Published 1916, before 1931, so public domain in the United States. Catalog rights field: "Public domain in the USA." The rhymes themselves are traditional. Only the text is used; none of the 1916 illustrations. | None. We do not use the Project Gutenberg name or trademark license text in the plan. |
| Actions, games, grown-up notes, skip summaries, favorites order | Written by Omega Games (curation/actions-*.tsv, scripts/curation.py) | Ours; released CC0 in the repo | None |
| Standards goal text | Head Start Early Learning Outcomes Framework: Ages Birth to Five, Office of Head Start, https://headstart.gov/sites/default/files/pdf/elof-ohs-framework.pdf | US federal government work, public domain in the US (17 U.S.C. 105) | None; cited as the framework source |
| Fonts on the thumbnail | Lora and Plus Jakarta Sans | SIL Open Font License 1.1 | None |
| Icon on the thumbnail | Phosphor Icons, "bird" duotone | MIT License | None in the image; license kept in thumbnail/LICENSES.md |

## What the build does to the text
- Splits the book into its 305 rhymes at the book's own titles; drops only italic underscores (in "If All the Seas Were One Sea" and the finger directions in "Dance, Thumbkin Dance"). The finger directions are the book's own and are kept as text.
- Keeps the book's spellings, double-hyphen dashes, indents and line breaks.
- tests/test_plan.py proves every rhyme equals its block in the source and that the plan plus the two left-out rhymes cover all 305.

## Content review
Every one of the 305 rhymes was read in full on Nov 26, 2026. Results: 263 none, 16 low, 21 medium (grown-up note first), 3 high (note, then Read it; skippable with a one-line summary), 2 left out (shown in meta.excluded):
- 83 Master I Have: a nonsense line in it sounds like a racial slur when read aloud.
- 268 Taffy: built on an old insult about Welsh people, and ends with violence.
