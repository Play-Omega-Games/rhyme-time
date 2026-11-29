# Rhyme Time: Mother Goose a Day

Rhyme plan for the 🐥 Rhyme Time Grok Bot template by Omega Games, part of the Omega Home Library (Little Shelf, ages 0 to 4). A grown-up and a little one share one nursery rhyme a day, about five minutes, word for word from The Real Mother Goose (1916), with an action to do together and a say-it-again game. The 1916 text is in the public domain in the United States.

## Quick start

```
curl -sO https://raw.githubusercontent.com/Play-Omega-Games/rhyme-time/main/plans/rhyme-time.json
python3 scripts/build.py --fetch
python3 tests/test_plan.py
python3 tests/test_skills.py   # needs the skills/ folder beside the plan; skips without it
python3 scripts/check_links.py
python3 scripts/check_standards.py
```

A bot loads `plans/rhyme-time.json` and `plans/standards.json` from `https://raw.githubusercontent.com/Play-Omega-Games/rhyme-time/main/plans/`. If that fails, it downloads `scripts/parse.py`, `scripts/curation.py`, `scripts/build.py` and the three `curation/actions-*.tsv` files and rebuilds both from the public source.

## Plan format

`meta`, `orders`, `learn_by_heart` and `rhymes`.

- `rhymes` (303): `id`, `number` (position in the 1916 book), `title`, `kind` (act, bounce, fingers, clap, count, riddle, lullaby, sounds, circle, twister, say), `words`, `minutes`, `text`, `action` (what to do together, written by Omega Games), `answer` (riddles only; the title gives the answer away, so the bot never shows a riddle's title first), `rhyme_pairs` (pairs of line-ending words that rhyme, used for the fill-in-the-rhyme game), `content` and `standards`.
- `content`: `severity` (none, low, medium, high), `note` (a short note for grown-ups, shown before medium and high rhymes) and, for high rhymes, `skip_summary`. Two rhymes of the book's 305 are left out entirely and listed in `meta.excluded` with their id, number, title and the reason.
- `orders`: `favorites_first` (61 best-loved rhymes, then the book's order) and `book`.
- `learn_by_heart`: for each order, two rhymes in every seven to learn by heart (the two shortest that are not riddles and carry no note).
- `standards`: the activity that supports practice toward each Head Start Early Learning Outcomes Framework goal (`framework`, `code`, `band`, `activity`, `wording`, `source`, `verified`, `ages`). Goal text is in `plans/standards.json`. Not accredited, and not a replacement for any state requirement.
- `meta.next_shelf`: bots suggested for later. A `link` of null means that bot isn't published yet, and the bot leaves it off the card.

Rhyme text is copied word for word. The build drops only the italic underscores; spelling, punctuation, indents and line breaks are the book's.

## Files

- `plans/`: the plan and `standards.json`.
- `curation/actions-*.tsv`: the action for each rhyme, by book number.
- `scripts/parse.py` splits the 1916 book into its 305 rhymes. `scripts/curation.py` holds the content review: notes, skip summaries, the two rhymes left out and the favorites order. `scripts/build.py --fetch` downloads the source into `./src` and rebuilds `plans/` (standard library only).
- `scripts/check_links.py` checks every link in the plan, skills and README. `scripts/check_standards.py` downloads the official ELOF PDF and checks every goal's text word for word (needs `pdftotext`).
- `scripts/dry_run.py` prints three rhyme days for a sample setup, following the daily skill's rules.
- `tests/test_plan.py`: offline checks: word for word against the source, nothing added or dropped, notes, summaries, actions, rhyme pairs and tags.
- `MANIFEST.txt`: every file with its size and SHA-256.

## License

The plan and the curation text are CC0 1.0. Code is MIT. See `LICENSE`.

Questions or ideas? Contact Omega Games at john@playomega.games.
