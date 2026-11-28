# demo.record: one sample of everything (codec mc1)

## 1. Stored inside the .record (a ZIP in stored mode)

```
demo.record
├── header.yaml              2,683 bytes
├── _.transcript.mc            325 bytes
├── _.chat.srt                 787 bytes
├── _.turns.jsonl              574 bytes
├── _.name.tex                  29 bytes
├── raw/screen.mp4         118,502 bytes
├── raw/demo.transcript.srt     395 bytes
├── raw/demo.chat.srt          787 bytes
```

## 2. What you see when it is opened (views are compiled, not stored)

```
demo/
├── demo.chat.srt
├── demo.conversation.md   VIEW
├── demo.name.tex
├── demo.transcript.mc
├── demo.transcript.srt   VIEW
├── demo.turns.jsonl
├── header.yaml
├── raw
```

## 3. header.yaml

```yaml
format: record
version: 1
kind: conversation
name: demo
startedAt: null  # unknown: the real gaps between turns are not recorded
endedAt: 2026-11-28T10:30:00+01:00
timing: estimated
duration: 00:00:55.233  # how long this record plays
charset: {name: meaningCharset, codec: mc1, base: v3, baseUnits: 42118, forms: new}
speakers: {"●": masih, "■": claude}
counts: {turns: 9, speech: 4, replies: 4, tools: 1}
languages: [en, de, it, fa, ar, el, math, tr, und]  # fixed order; the player picks colours and on/off
views: [transcript.srt, conversation.md]  # compiled on unpack, not stored
parts:
  - file: _.transcript.mc
    version: 1
    description: "Masih's speech: meaningCharset mc1 (table of this file's units, then per turn: n, start, duration, language, ids)"
  - file: _.chat.srt
    version: 1
    description: "Claude's replies, plain text, shown as subtitles, speaker ■"
  - file: _.turns.jsonl
    version: 1
    description: "order of every turn (n); speech by index, no text"
  - file: _.name.tex
    version: 1
    description: "file name as a formula: turns n in [0, N)"
raw:  # originals under their real names: shareable and executable elsewhere
  - file: raw/screen.mp4
    bytes: 118502
media:  # the playable parts, as a player sees them
  - file: raw/screen.mp4
    container: mov,mp4,m4a,3gp,3g2,mj2
    duration: "00:00:12.000"
    bitrate_kbps: 79
    bytes: 118502
    video:
      codec: h264
      profile: Constrained Baseline
      size: 640x360
      pixelFormat: yuv420p
      fps: 25.0
      frames: 300
    audio:
      codec: aac
      sampleRate: 44100
      channels: 1
      layout: mono
software:  # what wrote this file, so it can be read and replayed later
  writer: screenCam record_text.py
  recordFormat: record 1 (ZIP, stored / no compression)
  python: 3.13.18
  platform: Linux 6.18.44-fc-v880 x86_64
  ffmpeg: 6.1.1-3ubuntu5 Copyright (c) 2000-2023 the FFmpeg developers
  ffprobe: 6.1.1-3ubuntu5 Copyright (c) 2007-2023 the FFmpeg developers
  writerRevision: 0ccf480
  charset: meaningCharset codec mc1, base v3, 42118 base units
  buildSeconds: 0.17
shares:  # playable files made from this record
  - file: demo.mkv
    madeAt: 2026-11-28T10:45:53+0100
    subtitleTracks: [speech (default+forced), chat]
    burnedIn: false
    sourceInRecord: raw/screen.mp4
    muxSeconds: 0.1
    container: matroska,webm
    duration: "00:00:54.656"
    bitrate_kbps: 17
    bytes: 117433
    video:
      codec: h264
      profile: Constrained Baseline
      size: 640x360
      pixelFormat: yuv420p
      fps: 25.0
    audio:
      codec: aac
      sampleRate: 44100
      channels: 1
      layout: mono
    subtitles: [subrip, subrip]
```

## 4. _.transcript.mc, part 1: this file's table (the translation layer)

46 cells, ranked by how often this file uses them (code 4 = most used). A cell holds the permanent id; only cells **not** in the base also carry their written form.

```
code  permanent id  in base?  form written in file?  unit
4     0             yes       no                     ␠
5     20            yes       no                     .
6     58            yes       no                     1
7     212           yes       no                     and
8     98            yes       no                     ?
9     404           yes       no                     like
10    1237          yes       no                     show
11    381           yes       no                     me
…
16    42118         no        yes                    stored
18    42119         no        yes                    meaningCharset
21    42120         no        yes                    فاصله‌ها
25    42121         no        yes                    capitals
```

Table size: 228 bytes. Cells in the base: 37. New words carried by this file: 9.

## 5. _.transcript.mc, part 2: the first two turns, byte by byte

```
bytes          meaning
01 00 00 a6 1d 00 TURN  n=0 start=0 ms  duration=3750 ms  language=0 (en)
0a             code 10    → id 1237    show
0b             code 11    → id 381     me
0c             code 12    → id 490     how
0d             code 13    → id 215     a
0e             code 14    → id 14991   sentence
0f             code 15    → id 240     is
10             code 16    → id 42118   stored
11             code 17    → id 221     in
12             code 18    → id 42119   meaningCharset
05             code 5     → id 20      .
01 02 e6 74 c4 13 03 TURN  n=2 start=14950 ms  duration=2500 ms  language=3 (fa)
13             code 19    → id 2217    بگو
14             code 20    → id 5725    ببینم
15             code 21    → id 42120   فاصله‌ها
16             code 22    → id 2577    چطور
17             code 23    → id 9479    ذخیره
18             code 24    → id 4420    می‌شوند
05             code 5     → id 20      .
```

No space is stored between the words: one space between two words is implicit. No capital is stored either: the renderer capitalises the first word of a sentence.

Decoded:

```
[turn 0] Show me how a sentence is stored in meaningCharset.
[turn 2] بگو ببینم فاصله‌ها چطور ذخیره می‌شوند.
```

## 6. dictionary.jsonl: the global extended dictionary (append-only)

```json
{"id": 42118, "form": "stored", "addedAt": "2026-11-28T10:45:53+0100", "device": "this"}
{"id": 42119, "form": "meaningCharset", "addedAt": "2026-11-28T10:45:53+0100", "device": "this"}
{"id": 42120, "form": "فاصله‌ها", "addedAt": "2026-11-28T10:45:53+0100", "device": "this"}
{"id": 42121, "form": "capitals", "addedAt": "2026-11-28T10:45:53+0100", "device": "this"}
```

Offline, a new word gets a temporary id counting down from 0xFFFFFFFF; on sync it gets the next permanent id and the dictionary keeps both lines:

```json
{"id": 4294967295, "form": "zxqword", "temp": true, "addedAt": "…", "device": "fold5.1"}
{"id": 37356, "form": "zxqword", "replaces": 4294967295, "addedAt": "…", "device": "fold5"}
```

## 7. base_v3.tsv: the frozen base (permanent ids; frequency first, then full script coverage)

```
# base_v3: the frozen base charset of meaningCharset. The id IS the storage code,
# so the smallest ids go to the most used units. Three tiers, in this order:
#   tier0 chars  spacing, fixed: space, tab, newline, carriage return (ids 0-3).
#                Space is id 0 and is also the implicit word delimiter.
#   tier1 chars  his other characters, by how often he uses them
#   tier2 words  80% of running text per language (wordfreq, CC BY-SA 4.0): en 2959, de 5623, it 3965, fa 3615, ar 14991, el 7286
#   tier3 chars  full coverage, supported by default: all Latin and its perturbations,
#                all Arabic/Farsi incl. presentation forms, Greek, and the maths scripts
# Turkish words not included until decided (task L2).
…
197	word	the	tier2 en,de,it,fa,ar,el
198	word	و	tier2 fa,ar
199	word	di	tier2 de,it,el
200	word	في	tier2 ar
201	word	και	tier2 el
202	word	من	tier2 fa,ar
…
```

```
#   tier3 chars  full coverage, supported by default: all Latin and its perturbations,
36562	char	U+0000	tier3 latin Basic Latin
36563	char	U+0001	tier3 latin Basic Latin
36564	char	U+0002	tier3 latin Basic Latin
…
```

42,118 units: tier 1 his own characters by use, tier 2 the words covering 80% of running text in en, de, it, fa, ar, el, tier 3 full script coverage (all Latin, all Arabic/Farsi incl. presentation forms, Greek and maths) placed last so it never takes the small ids.

## 8. _.chat.srt: my replies, plain text (■)

```srt
1
00:00:04,350 --> 00:00:14,350
■ Every unit, whether a character or a whole word, has one permanent number. A file stores the numbers and carries its own small table, so it opens on its own.

2
00:00:19,650 --> 00:00:25,650
■ یک فاصله بین دو واژه ذخیره نمی‌شود، چون قاعده‌ی پیش‌فرض است. هر فاصله‌ی دیگری یک واحد جداگانه است.
```

## 9. _.turns.jsonl: the order of everything

```json
{"n": 0, "speaker": "masih", "kind": "speech", "index": 0}
{"n": 1, "speaker": "claude", "kind": "reply", "index": 0}
{"n": 2, "speaker": "masih", "kind": "speech", "index": 1}
{"n": 3, "speaker": "claude", "kind": "tool", "index": 0, "text": "WebSearch: varint encoding sizes"}
{"n": 4, "speaker": "claude", "kind": "reply", "index": 1}
```

## 10. _.name.tex

```latex
\{\, n \mid 0 \le n < 9 \,\}
```

## 11. VIEW: transcript.srt (●)

```srt
1
00:00:00,000 --> 00:00:03,750
● Show me how a sentence is stored in meaningCharset.

2
00:00:14,950 --> 00:00:17,450
● بگو ببینم فاصله‌ها چطور ذخیره می‌شوند.
```

## 12. VIEW: conversation.md

```markdown
# demo

● **Masih:** Show me how a sentence is stored in meaningCharset.

■ **Claude:** Every unit, whether a character or a whole word, has one permanent number. A file stores the numbers and carries its own small table, so it opens on its own.

● **Masih:** بگو ببینم فاصله‌ها چطور ذخیره می‌شوند.
```

## 13. The text rules on one sentence

```
Hello world. this is Masih in Messina, KFC costs 29€ π

11143  hello
854    world
20     .
0      ␠
KEEP
284    this
240    is
42127  Masih   (own spelling)
221    in
42128  Messina   (own spelling)
91     ,
0      ␠
42129  KFC   (own spelling)
6537   costs
LIT 2
53     2
97     9
193    €
0      ␠
3051   π
```

`Hello` is stored as `hello` (sentence start). `this` after a period needs KEEP. `Masih`, `Messina` and `KFC` keep their own spelling. `29` is LIT, digit by digit. `€` is a base character and `π` is already a base word (Greek list), so nothing needed ESC here. Spaces between two words cost nothing; a space after punctuation (`. `, `, `, `€ `) is still stored as one unit.

## 14. raw/: the originals, shareable and executable elsewhere

```
raw/screen.mp4                       118,502 bytes
raw/demo.transcript.srt                  395 bytes
raw/demo.chat.srt                        787 bytes
```

On share, the subtitles are compiled from the ids, cached here under their real names, and the original recording is sent with them embedded, the speech track flagged so a player turns it on by itself:

```
$ python3 tools/record_share.py meaningCharset.record shared.mkv
cached in the .record: raw/meaningCharset.transcript.srt, raw/meaningCharset.chat.srt
shared.mkv: the original recording with subtitles embedded, speech track on by default
```

## 15. Sizes

| | bytes |
|---|---|
| your speech as text + timing (.srt view) | 395 |
| your speech in mc1 (table + timing + ids, new words included) | 325 |
| whole .record | 124,938 |

