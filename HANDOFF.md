# Handoff prompt

Paste everything below the line into a fresh chat with any capable LLM that can run code and push to GitHub. It is written to be read cold, with no other context. It deliberately contains no personal information: this repo is public.

---

You are picking up a project in progress. Read this whole brief before doing anything.

## How to work on it

Development happens entirely on an Android phone, so every step must be doable from a phone, and anything to copy goes in its own code block. Say in one sentence what you are about to do, then do it, deliverable first, without narrating every step. When a decision belongs to the owner, ask it as one short question with your recommendation first. Say plainly when something cannot be done, and what the honest alternative is: no flattery, no empty reassurance.

## The repositories

| Repo | Visibility | What it is |
| --- | --- | --- |
| `TheMasihZn/meaningCharset` | public | The charset/embedding/encoding project. Code, plan, spec, neutral demo only. |
| `TheMasihZn/MasihZarafshan` | **private** | The owner's own records in chronological order: transcripts, `.record` files, his personal dictionary (private). |
| `TheMasihZn/screenCam` | private | The Android recorder and the `.record` tooling (`tools/record_text.py`, `record_share.py`, `record_samples.py`). |
| `TheMasihZn/mySpace` | not created yet | The OS itself. A full `TODO.md` plan for it was drafted earlier. |

**Never commit the owner's transcripts, `.record` files or personal dictionary to a public repo.** They go to `MasihZarafshan` only. This already happened once and had to be cleaned out of the history.

## What meaningCharset is

One table that is three things at once:

1. the **charset** of his OS, replacing UTF-8/UTF-16 internally,
2. the **storage encoding**: text everywhere (files, keyboard, transcripts, every app) is stored as ids, not characters,
3. the **embedding**: each id also carries a vector, so the OS can search and summarise by meaning.

It is a layer **on top of** Unicode, not a replacement: a character's written form is its Unicode code point; the id is a separate number assigned by frequency.

### Decisions already made (do not reopen without asking)

- **Ids follow frequency.** The most used unit gets the smallest id, because the id is also the storage code and small numbers take fewer bytes in varint.
- **Spacing first, fixed:** space `0`, tab `1`, newline `2`, carriage return `3`. Space is id 0 because it is also the implicit delimiter.
- **One space between two words is never stored.** Any other spacing is stored as a unit.
- **Capitals are not stored.** The renderer capitalises the first word of a sentence; a `KEEP` control marks a sentence-start word that must stay lowercase; words whose capitals cannot be predicted (names, `KFC`, `iPhone`) keep their own spelling as their own unit.
- **Numbers are stored digit by digit** (`LIT` control), never learned as words.
- **Persian and Arabic words are never split.** Those two languages come last in the work order.
- **One unit per spelling.** What a spelling means in each language lives in per-language graphs, not in the charset.
- **Every file carries its own table**: cell = permanent id + the written form when the base lacks it, ranked by how often that file uses the unit. So re-ranking the global charset can never break an old file.
- **Base tiers:** tier 0 spacing, tier 1 the owner's own characters by use, tier 2 the words covering 80% of running text in en, de, it, fa, ar, el (from `wordfreq`, CC BY-SA 4.0), tier 3 full script coverage (all Latin and its perturbations, all Arabic/Farsi including presentation forms, Greek, the maths scripts, Kaktovik base-20 numerals). Tier 3 is last so rare characters never take the one-byte ids. 42,118 units today. **The base is not frozen yet.**
- **Devices:** the first machine is primary and self-sufficient — its own server, its own connections, its own computations, its own permanent ids. A machine that has joined a primary and cannot reach it issues temporary ids counting down from `0xFFFFFFFF`, swapped on sync. When a second identical OS joins, the primary's numbering wins; `Registry.merge` appends what it lacks and writes a `their id -> our id` map, rewriting no file.
- **Nothing is ever deleted.** Old versions of anything (`base_v1`, `base_v2`, `core.py`) stay in the repo.

### Still open, for the owner to decide

`M5` files carry only new words (47% of UTF-8) or every word (63%, opens with nothing installed) · `L2` Turkish in the subtitle language order or not · `B2` when the base freezes · `S2` which Arabic/Farsi forms are canonical to store versus only rendering · `F3` the unified English/Arabic/Farsi script: sound-based or meaning-based · `H3` which device is primary, where the central id server runs, where the dictionary is backed up.

Do not guess these. Build around them and ask.

## The `.record` format (screenCam)

A `.record` is a ZIP in **stored** mode (no compression) whose parts are nameless, carrying only their extension, and are renamed to the container's name on the way out (`_.chat.srt` → `demo.chat.srt`).

```
header.yaml                 what the file is: duration, charset, languages, parts,
                            media details of every playable part, the software that
                            wrote it, and a `shares:` log of what was made from it
_.transcript.mc             his speech as meaningCharset ids (codec mc1), with each
                            turn's timing in its own header inside the stream
_.chat.srt                  the assistant's replies, plain text, speaker ■
_.turns.jsonl               the order of everything
_.name.tex                  the file's name as a LaTeX formula
raw/...                     originals under their real names: whatever is shareable
                            and executable by other computers
```

Views (`transcript.srt`, `conversation.md`) are **compiled on unpack, never stored**. Speakers are marked with symbols: ● him, ■ the assistant. Sharing compiles the subtitles from the ids, caches them in `raw/`, and muxes them into the original recording with `-c copy`, flagging the speech track `default+forced` so a player turns subtitles on by itself.

## Codec mc1

```
all values varint
magic 0x6D6331 ("mc1"), table length
table cell × N: permanent id, flags (bit0 word, bit1 form follows), [length, code points…]
body:
  0 ESC   next value is a raw Unicode code point
  1 TURN  n, start ms, duration ms, language index
  2 LIT   k: the next k units are one number, digit by digit
  3 KEEP  next word stays lowercase at a sentence start
  4+i     table cell i
```

Language order, fixed: `en, de, it, fa, ar, el, math, tr, und`. Maths counts as a language.

## Your first job: verify, do not trust

```bash
git clone https://github.com/TheMasihZn/meaningCharset && cd meaningCharset
python3 -m meaningCharset.cli test tests/corpus/*.txt tests/test_cases.txt   # must all PASS
python3 -m meaningCharset.cli bench tests/corpus/*.txt
python3 tools/build_base.py        # rebuilds base_v3.tsv, keeping the character order
```

The round trip must be **byte-identical**, including CRLF, tabs, double spaces, emoji and unknown characters. Every change keeps that true or it is wrong. CI runs the same two commands on every push.

## What to build next, in order

1. **M6, phrase cells.** A cell may be an older cell plus one more unit (LZ78-style), so a phrase he repeats often becomes one unit. This is also where keeping text in order starts paying off.
2. **K3, the context cache.** Every word keeps the paths around it, three units before and three after, newest first, no cap yet, an LRU cap later. This feeds both the keyboard predictor and, later, his own model.
3. **V1–V4, the vector layer.** A starting vector per unit from a multilingual model, stored **next to** the id and never inside it, so improving the vectors never touches a stored file. Then meanings per symbol (`π` in physics versus mathematics) and context picking the right one.
4. **A1–A3, concept algebra.** Add and subtract units, answer is the nearest unit, with an LLM naming the result when nothing is near enough.
5. **The Android build** (below). This is what he asked for most recently.

`PLAN.md` in the repo holds every task with an id, tags, an owner and a size, in the same format as the earlier mySpace `TODO.md`. Keep using it: update the owner to `done` when something lands, and add new tasks in that shape.

## The Android build he asked for

He wants one Android app that, on first run, sets itself up and then runs his Python program on the phone, with everything it needs.

Read `android/PLAN.android.md` in the repo first: it has the architecture, the library list, and the three Android limits that decide the whole design. The short version:

- **Chaquopy** is the Python runtime, with `pip` resolved at **build** time into the APK.
- A **first-run step** extracts the bundled wheels into a writable site-packages directory and records what it did; pure-Python packages can still be installed at runtime into that directory, but nothing with native code can, because there is no compiler on the device.
- **Any real executable must ship as `lib<name>.so` in `jniLibs`**, because since Android 10 an app that targets API 29+ cannot `execve` anything inside its own data directory.

Build it, run it on the phone, and iterate.

