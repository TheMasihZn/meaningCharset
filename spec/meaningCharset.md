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
