# PLAN: meaningCharset (personal charset + embedding + encoding)

Working name `meaningCharset`. Rename freely; IDs stay.

Same rules as the mySpace `TODO.md`. Every task has an ID, tags and an owner, so it can be searched (`#charset`, `owner:volunteer`) and picked up on its own. Each task names its input and output.

Owners: `done` · `masih` (decisions and things only he can do) · `volunteer` (open to anyone) · `masih+claude` (design sessions).

Size: S = an evening · M = a week · L = a month or more.

## The idea in one paragraph

One entity is the charset, the embedding and the storage encoding at the same time, and it replaces UTF-8/UTF-16 inside his OS. It starts small, with only what is printed on his keyboard. Every new word he types or says is appended once and gets the next free number, which it keeps forever. After that, text everywhere (transcripts, keyboard input, files on disk, every app) stores only those numbers. Each number also has a vector. Symbols carry meaning, so π + physics → circle constant and π + mathematics → 3.14159…, and entities can be added together with an LLM giving the result.

## 0. Format and storage container

| ID | Task | Tags | Owner | Size |
| --- | --- | --- | --- | --- |
| C0 | `.record` text streams: conversation as `_.transcript.srt` + `_.chat.srt` + header (this file is the first one) | #record #format | done | S |
| C1 | Unit width: ids live in a 32-bit space; varint on disk and on the wire, fixed 32-bit in memory | #charset #decision | done | S |
| C2 | Ranges: base `0 … B-1` ordered by frequency, extended upward from `B`, temporary (offline) ids downward from `0xFFFFFFFF` | #charset #decision | done | S |
| C3 | Spec v0 for one unit: `id`, `form` (exact characters), `kind` (char / word / symbol / escape), `addedAt`, `count`, `vectorRef`, `meanings[]` | #charset #spec | done (draft) | S |
| C4 | Spec for the dictionary file: append-only, order of arrival preserved, nothing is ever removed | #charset #spec | done (draft) | S |
| C5 | Write both specs as [`spec/meaningCharset.md`](spec/meaningCharset.md) | #docs | done | S |

## 1. Base charset (kernel and OS)

| ID | Task | Tags | Owner | Size |
| --- | --- | --- | --- | --- |
| B1 | Base built in three tiers: his characters by use, the words covering 80% of en, de, it, fa, ar, el, then full script coverage ([base_v3.tsv](meaningCharset/base_v3.tsv), 42,118 units; [build_base.py](tools/build_base.py) rebuilds it). Check before freezing | #charset #base | **masih** (review) | S |
| B2 | Freeze the base: until then the ranking and embedding keep updating with use | #charset #base | **masih** (when) | S |
| B3 | Escape unit (id 0): "raw character follows". Any character not yet in the charset can still be stored, so nothing is ever lost | #charset #base | done | S |
| B4 | Load base at boot like a normal charset (lookup table), before anything else runs | #os #boot | volunteer | M |

## 2. Encoder / decoder (the first thing that must work)

| ID | Task | Tags | Owner | Size |
| --- | --- | --- | --- | --- |
| E1 | Prototype in Python: text → unit ids → text, **byte-identical** round trip ([core.py](meaningCharset/core.py)) | #encoder #prototype | done | S |
| E2 | Tokenize: whole word if known, else learn it, fall back to single characters, then escape (B3) | #encoder | done (v0) | M |
| E3 | Append rule: a word seen for the first time gets the next free id at that moment | #encoder #extended | done | S |
| E4 | Test corpus: all his transcripts and chats; check round trip on 100% of them (first corpus: 27 Nov chat, passes) | #encoder #test | volunteer | M |
| E5 | Measure the gain: bytes in UTF-8 vs bytes as ids ([results](spec/meaningCharset.md#first-measurements)) | #encoder #benchmark | done (v0) | S |
| E6 | Port to Lua for the mySpace core (and Kotlin for the keyboard) | #encoder #lua #kotlin | volunteer | M |

## 3. Extended charset (grows while the OS runs)

| ID | Task | Tags | Owner | Size |
| --- | --- | --- | --- | --- |
| X1 | One central id authority (he manages it); offline ids count down from all ones and are swapped on sync; primary device wins conflicts ([codec.py](meaningCharset/codec.py) `Registry`, local version done) | #extended #os | masih+claude | M |
| X2 | Quarantine for transcription errors: new words from speech wait until seen again or confirmed before they get a permanent id | #extended #asr | masih+claude | M |
| X3 | Cross-device sync of the dictionary (laptop ↔ Fold ↔ S23 FE) with the same ids everywhere | #extended #sync | volunteer | L |
| X4 | Backup: the dictionary is the most critical file in the system, because without it every stored file is unreadable | #extended #backup | **masih** | S |

## 4. Inputs

| ID | Task | Tags | Owner | Size |
| --- | --- | --- | --- | --- |
| I1 | Custom keyboard writes ids, with time and app name, into a `.record` stream | #keyboard #input | volunteer | M |
| I2 | Voice transcripts written as ids into `.record` | #voice #input | volunteer | M |
| I3 | Self-monitoring log: keyboard + voice in one timeline (the personal keylogger) | #monitor | masih+claude | M |
| I4 | Debug/demo build logs everything, passwords included (one central point) | #secrets #debug | masih+claude | S |
| I5 | Production: password fields go to a keyring or Google OAuth, never into the log | #secrets #production | volunteer | M |

## 5. Bridge to the outside world

| ID | Task | Tags | Owner | Size |
| --- | --- | --- | --- | --- |
| O1 | Export: ids → UTF-8 on copy, share, network, any app outside his OS | #io | volunteer | M |
| O2 | Import: UTF-8 → ids on paste, download, incoming messages | #io | volunteer | M |
| O3 | Files on disk store only ids. Every file records which dictionary version it was written with | #storage #fs | masih+claude | L |

## 6. Embedding layer

| ID | Task | Tags | Owner | Size |
| --- | --- | --- | --- | --- |
| V1 | Give every unit a starting vector from a multilingual model (e.g. LaBSE), so "salam" and "ciao" sit together | #embedding | volunteer | M |
| V2 | Vectors are stored **next to** the id, never inside it: improving the vectors never changes a stored file | #embedding #spec | masih+claude | S |
| V3 | Meanings per symbol: `π` keeps one id, with dimensions (physics, mathematics, plain Greek letter) | #embedding #meaning | masih+claude | M |
| V4 | Context picks the dimension when reading (`π` + physics vs `π` + mathematics) | #embedding #meaning | masih+claude | L |
| V5 | Train his own embedding on his own data later, replacing V1's vectors under the same ids | #embedding #training | masih | L |

## 7. Concept algebra

| ID | Task | Tags | Owner | Size |
| --- | --- | --- | --- | --- |
| A1 | `add(a, b)`, `sub(a, b)` on units, answer = nearest unit (e.g. Hitler − Germany + Italy ≈ Mussolini) | #algebra | volunteer | M |
| A2 | Symbol equations: `π + physics`, `π + mathematics = 3.14159…` as test cases | #algebra #test | masih+claude | S |
| A3 | LLM step: when the nearest unit isn't good enough, the LLM names the result, and the result becomes a new unit | #algebra #llm | masih+claude | M |
| A4 | Feed the ids as the input layer of his own LLM (same charset = same tokens), linked to Idea 2 concept-vector layer | #llm #tokens | masih+claude | L |

## 8. System-wide uses (one shot, several targets)

| ID | Task | Tags | Owner | Size |
| --- | --- | --- | --- | --- |
| S1 | Search by meaning across every app's text (the new accessibility layer) | #accessibility | volunteer | L |
| S2 | Summaries across apps from the shared ids | #accessibility #llm | volunteer | L |
| S3 | `.record` chat and transcript parts stored as ids instead of text | #record | volunteer | M |
| S4 | Order of ids = history: id number tells when a word first entered his life; graph it | #history #viz | volunteer | S |

## 9. Decided on 28 Nov (night): codec mc1 and what grows around it

| ID | Task | Tags | Owner | Size |
| --- | --- | --- | --- | --- |
| M1 | Codec mc1: per-file table (translation layer), cells ranked by use in that file, timing inside the transcript ([codec.py](meaningCharset/codec.py)) | #codec | done | M |
| M2 | Capitals not stored; renderer capitalises sentence starts; unpredictable capitals keep their own spelling | #codec | done | S |
| M3 | One space between two words is implicit | #codec | done | S |
| M4 | Numbers digit by digit (LIT); Persian/Arabic words never split; one cell per spelling | #codec | done | S |
| M5 | `forms=new` (only words the base lacks are written in the file) vs `forms=all` (opens with nothing installed): pick the default | #codec #decision | **masih** | S |
| M6 | Phrases as cells (LZ78 style: a cell = older cell + one more unit), so "you see what I mean" becomes one unit | #codec | masih+claude | M |
| M7 | Language graphs: meanings of one spelling per language ("come" en/it) | #meaning | masih+claude | L |
| L1 | Subtitles: all languages filled at once while recording; one line shown at a time; player picks colours and on/off. Order: en, de, it, fa, ar, el, math | #record #player | volunteer | M |
| L2 | Turkish: in the order or not, and where | #decision | **masih** | S |
| L3 | Timing points to a Framal Entropy frame number instead of milliseconds | #record #theory | masih+claude | M |
| K1 | Keyboard keys are whole words from the predictor; variable key sizes; scrolls when they don't fit | #keyboard | volunteer | L |
| K2 | Floating is a switch; when floating, the close button sits right under the keyboard | #keyboard | volunteer | S |
| K3 | Context cache: every word keeps the paths around it (3 before, 3 after), newest on top, save all for now, cap later (LRU) | #keyboard #data | masih+claude | M |
| N1 | His own LLM trained only on his cache and `.record` files, during sleep mode; weights move between devices; precautions from sensors, limits only when he says | #llm | masih+claude | L |
| F1 | One colour icon font (COLRv1) as the OS default for icons: emoji, SVG icons, app icons (app icons local only) | #font #icons | volunteer | M |
| F2 | Diffusion model drawing new glyphs (28×28, EMNIST-type data, traced to vectors) | #font #ml | masih+claude | L |
| F3 | One writing system for English, Arabic and Farsi, both directions (sound-based, Hangul-like): decide sound vs meaning | #script #decision | **masih** | L |
| F4 | Kaktovik base-20 numerals in the charset and the font pack | #font #numbers | volunteer | S |
| H1 | Benchmark against every other OS: space waste vs entropy, energy loss vs Landauer, in percentages ([formulas](spec/meaningCharset.md#physical-measurements)) | #benchmark | masih+claude | M |
| H2 | ATmega and other 8-bit chips: same 32-bit ids, only pass them along; base charset in flash if a chip must draw text | #hardware | volunteer | M |
| H3 | Primary device, where the central server runs, where the dictionary backup lives | #decision | **masih** | S |

## 10. Decided on 28 Nov (morning): sharing, raw, bilingual text, scripts, devices

| ID | Task | Tags | Owner | Size |
| --- | --- | --- | --- | --- |
| R1 | Share pipeline: on share, compile the cached SRT from the ids and send the original recording with it embedded, flagged so players turn subtitles on by themselves ([record_share.py](https://github.com/TheMasihZn/screenCam/blob/main/tools/record_share.py)) | #record #share | done | M |
| R2 | `--burn` also burns the speech into the picture, for players and sites that ignore subtitle tracks | #record #share | done | S |
| R3 | `raw/` inside every `.record`: originals under their real names, whatever is shareable and executable by other computers (the recording, the transcribed-and-cached SRT) | #record #format | done | S |
| R4 | Real-time storing: the stream writes into `raw/` as it goes, and the SRT is transcribed and cached there | #record #realtime | volunteer | M |
| R5 | Subtitles compiled for every language at once and switched per language in the player | #record #player | volunteer | M |
| T1 | Bilingual text anywhere in the OS: one `.md`, newlines literal, one logical line = consecutive lines, one per language, in the fixed order ([bilingual.py](meaningCharset/bilingual.py), with a linter) | #text #os | done | S |
| T2 | Every OS surface that writes two languages uses that file type | #text #os | volunteer | M |
| S1 | Full script coverage by default: all Latin and its perturbations, all Arabic/Farsi incl. presentation forms, Greek, the maths scripts (tier 3 of the base) | #charset #scripts | done | M |
| S2 | Which Arabic/Farsi forms are the canonical ones to store, and which are only rendering | #charset #decision | **masih** | M |
| D1 | First device is primary and does everything on itself: its own server, its own connections, its own computations, its own permanent ids | #devices | done (registry) | M |
| D2 | The same executable runs on any raw machine, self-sufficient from first boot | #devices | masih+claude | L |
| D3 | When an identical OS joins the network, the primary's numbering wins; the joiner's words are merged and a mapping is written, with no file rewritten ([`Registry.merge`](meaningCharset/codec.py)) | #devices #sync | done | M |
| D4 | Share computations across machines once a second identical OS is on the network | #devices #compute | masih+claude | L |

## 11. The Android build

Its own plan: [android/PLAN.android.md](android/PLAN.android.md). One app, Python inside it, set up on first run, built around the three Android limits (no exec from the data directory, no compiler on the device, external storage is `noexec`). Tasks P1–P12 there.

| ID | Task | Tags | Owner | Size |
| --- | --- | --- | --- | --- |
| P0 | Hand the project to another LLM and keep going: [HANDOFF.md](HANDOFF.md) | #handoff | done | S |

## Problems to solve (known risks)

| # | Problem | Where it is handled |
| --- | --- | --- |
| P1 | Unit width chosen too small means rewriting everything later | C1 |
| P2 | Two apps adding the same new word at the same time | X1 |
| P3 | Names, numbers, code and passwords must come back character for character, not as the nearest meaning | B3, E2 |
| P4 | Transcription errors filling the dictionary with junk words | X2 |
| P5 | A charset has to be exact, an embedding is approximate: the two must not mix | V2 |
| P6 | One symbol, several meanings: which one is stored? (store the id; the meaning is read from context) | V3, V4 |
| P7 | Lost dictionary = every file unreadable | X4, X3 |
| P8 | Every exchange with the outside world needs translation to UTF and back | O1, O2 |
| P9 | A log holding every password is the biggest weak point of the system | I4, I5 |

## Order of execution

1. C1, C2 (his decisions), then C3–C5 spec.
2. B1–B3, then E1–E3: a working round trip on real text. **Nothing else starts until E1 passes on all transcripts (E4).**
3. X1, X2, then the inputs I1–I2.
4. O1–O3 (files on disk as ids).
5. V1–V4, then A1–A4.
6. S1–S4.

## Decisions already made

- Ids follow frequency: the most used units get the smallest numbers.
- Characters keep their Unicode code point as their form; meaningCharset is a layer on top of Unicode, not a replacement.
- Each file carries its own table (cell = permanent id + form when new); repeats use the cell number. Re-ranking the global charset can never break an old file.
- Offline devices count down from all ones (two's complement, "positive-axis-only negative numbers"); the central authority swaps them; the primary device wins.
- Capitals are a rendering rule, not stored. One space between words is implicit, so the delimiter costs nothing.
- The charset starts with the spacing characters, in this fixed order: space `0`, tab `1`, newline `2`, carriage return `3`. Space is first because it is the default delimiter.
- Every `.record` has a `raw/` folder: originals under their real names, shareable and executable by other computers. Nothing there is renamed or deleted.
- Sharing sends the original recording with the compiled subtitles embedded, the speech track flagged so players turn it on by themselves.
- Bilingual text lives in `.md` with literal newlines, one logical line per group, languages in the fixed order.
- All Latin, Arabic/Farsi and mathematical scripts are supported by default, in tier 3 of the base, so they never take the small ids.
- The first machine is the primary and is self-sufficient; another identical OS joining it gets merged into its numbering.

- One entity, three roles: charset, embedding, storage encoding; it replaces UTF-8/UTF-16 inside his OS.
- Two charsets: **base** (kernel and OS, small and fixed) and **extended** (active after boot, grows).
- Base starts with only the characters printed on his keyboard.
- Append-only: a unit keeps its number forever, order of arrival is kept, nothing leaves the system.
- Numbers come from a large fixed space (16/32/64-bit range), leaving room for the embedding to be compiled onto the same ids.
- Words are stored once; everywhere else (transcripts, keyboard, files on disk, apps) stores pointers.
- Debug/demo logs everything for one central point; production moves passwords to a keyring or Google OAuth.
- The plan can change later. Design first, then build.
