# meaningCharset spec v0 (draft)

One table is three things at once: the **charset** (replaces UTF-8/UTF-16 inside his OS), the **storage encoding** (text everywhere is stored as ids), and later the **embedding** (every id has vectors).

## Id space

Provisional until Masih decides tasks C1 (width) and C2 (ranges).

| Range | Name | Rule |
| --- | --- | --- |
| `0` | ESC | the next unit is a raw Unicode code point. Nothing is ever lost |
| `1 … 0xFFFF` | base | loaded at boot like a normal charset; frozen once approved |
| `0x10000 …` | extended | grows while the OS runs; append-only |

## Unit (C3)

One line per unit in `dictionary.jsonl`:

```json
{"id": 65536, "form": "دقیقا", "kind": "word", "addedAt": "2026-11-28T04:32:31+0100", "source": "masih_2026-11-27.txt"}
```

| Field | Meaning |
| --- | --- |
| `id` | permanent number; never reused, never renumbered |
| `form` | the exact characters; decoding must give these back byte for byte |
| `kind` | `char`, `word`, `symbol` (planned), `escape` |
| `addedAt` | the moment the unit entered his system (the id order is a history) |
| `source` | where it was first seen (file, app, keyboard, voice) |

Planned, kept in **separate** files keyed by id, never in the dictionary line and never in the id:

| File | Holds |
| --- | --- |
| `counts.json` | how often each unit was used (changes all the time, so not append-only) |
| `vectors.<model>.bin` | one vector per id; replaceable without touching any stored text (task V2) |
| `meanings.jsonl` | dimensions of a symbol: `π` in physics, in mathematics (`3.14159…`), as a Greek letter (task V3) |

## Dictionary file (C4)

- Append-only JSON Lines. Lines are never edited or deleted.
- Order of lines = order of arrival.
- A file stored as ids is only readable with a dictionary at least as new as the one that wrote it. Every stored file will record the dictionary length it was written with (task O3).

## Encoding (E2)

1. Split text into words (letters, digits, marks; the Persian half-space ZWNJ allowed inside a word) and everything else.
2. A word with 2+ characters: known → its id; unknown → appended, gets the next id (E3).
3. Everything else, character by character: base id if present, else `ESC` + code point.

Decoding is the reverse. The round trip must be byte-identical (CRLF, tabs, double spaces, emoji included).

## Byte forms (input for decision C1)

| Form | How |
| --- | --- |
| `fixed32` | every id is 4 bytes, little-endian |
| `varint` | 7 bits per byte, high bit = "more follows" (small ids take 1–3 bytes) |

## First measurements

Corpus: the 27–28 Nov 2026 conversation (his speech and Claude's replies), fresh dictionary. Round trip passes for both forms. Sizes **do not count the dictionary itself**, which is shared by all files.

| File | UTF-8 bytes | fixed32 | varint | Words learned |
| --- | --- | --- | --- | --- |
| Masih's speech (Persian, mixed) | 40,939 | 41,496 (101%) | 20,249 (49%) | |
| Claude's replies | 15,061 | 14,868 (99%) | 7,010 (47%) | |
| Edge cases | 184 | 312 (170%) | 121 (66%) | |
| total | | | | 1,676 |

What this says for C1: a fixed 32-bit width saves nothing on its own for Persian text, because spaces and punctuation also cost 4 bytes each. The variable width halves the size. A fixed width is still simpler to seek in. The decision is Masih's.

## Not solved yet

See the problem table in [PLAN.md](../PLAN.md#problems-to-solve-known-risks): transcription errors entering the dictionary (X2), one id issuer for all apps (X1), backup (X4), conversion at the edges of the OS (O1, O2).

## Codec mc1 (28 Nov 2026)

Replaces the v0 byte forms for stored files. Code: [codec.py](../meaningCharset/codec.py). v0 ([core.py](../meaningCharset/core.py)) is kept, never deleted.

```
mc1 file (all varint):
  magic 0x6D6331 ("mc1"), table length
  table cell × N:  permanent id, flags (bit0 word, bit1 form follows), [length, code points…]
  body: codes
    0 ESC   next value is a raw Unicode code point
    1 TURN  n, start ms, duration ms, language index
    2 LIT   k: the next k units are one number, digit by digit
    3 KEEP  next word stays lowercase at a sentence start
    4+i     table cell i (cells ranked by use in this file)
```

Space is id 0 because it is also the implicit delimiter: a single space between two words is never stored, so id 0 is only written for spacing that is something else (a second space, a space after punctuation, a line break).

Rules: one space between two words is implicit; capitals are added by the renderer at sentence starts; words whose capitals can't be predicted keep their own spelling.

Measured on a private corpus (Masih's own transcripts, kept out of this repo):

| Speech file | UTF-8 | mc1 `forms=new` | mc1 `forms=all` |
| --- | --- | --- | --- |
| his speech, one day | 40,661 | 19,136 (47%) | 25,786 (63%) |
| Claude's replies, same day | 14,829 | 9,876 (67%) | 13,191 (89%) |

Unlike the v0 numbers, these **include** the file's own table, so the file needs nothing but the base (`forms=new`) or nothing at all (`forms=all`).

## Physical measurements

```
Entropy = −Σ_symbol( Probability(symbol) · log₂(Probability(symbol)) )
MinimumSize = Entropy · SymbolCount
SpaceWaste% = (ActualSize − MinimumSize) · 1/ActualSize · 100
SpaceSaved% = (OldSize − NewSize) · 1/OldSize · 100

MinimumEnergy = BitsErased · k_B · Temperature · ln(2)
MeasuredEnergy = Σ_t( Voltage(t) · Current(t) · ∂_t )
EnergyEfficiency% = MinimumEnergy · 1/MeasuredEnergy · 100
EnergyLoss% = 100 − EnergyEfficiency%
```

## Base v3 (28 Nov 2026)

[base_v3.tsv](../meaningCharset/base_v3.tsv), 42,118 units, built by [build_base.py](../tools/build_base.py). v1 and v2 are kept, never deleted.

| Tier | Units | What |
| --- | --- | --- |
| 0 | 4 | the spacing characters, fixed and never reordered: space `0`, tab `1`, newline `2`, carriage return `3` |
| 1 | 193 | the other characters he uses, ordered by how often he uses them |
| 2 | 36,365 | the words covering 80% of running text in en, de, it, fa, ar, el |
| 3 | 5,556 | full coverage, supported by default: 1,230 Latin (every perturbation), 1,188 Arabic/Farsi (incl. presentation forms), 2,617 maths and Greek, plus punctuation, currency and the Kaktovik base-20 numerals |

Tier 3 sits after the frequency tiers on purpose: everything is writable from the first boot, and nothing rare competes for the one-byte ids.

## Bilingual text in the OS

[bilingual.py](../meaningCharset/bilingual.py). Wherever the OS writes the same thing in more than one language, it writes a `.md` whose newlines are never reflowed: one logical line is a group of consecutive lines, one per language, in the fixed order, groups separated by a blank line. `lint()` reports a group whose languages are out of order or repeated.

Measured on that same private corpus, keeping the order compresses a little, not a lot: gzip 11,884 vs 11,959 bytes shuffled (0.6%), xz 10,832 vs 10,876 (0.4%). mc1 itself is unchanged by order, because its table counts units and does not slide a window. Ordering will start to pay once phrase cells land (task M6).

## Devices

- The first machine is primary: its own server, its own connections, its own computations, and it issues its own permanent ids. A machine that has not joined a primary behaves the same way, so the same executable is self-sufficient on any raw machine.
- A machine that has joined a primary but cannot reach it counts temporary ids down from `0xFFFFFFFF`, and `sync()` swaps them for permanent ids.
- When an identical OS joins, `Registry.merge(other_dictionary)` appends the words the primary lacks and writes a mapping `their id -> our id`. No file on either side is rewritten, because every file carries the written form of the words it introduced.
