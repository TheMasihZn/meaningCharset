# meaningCharset

Part of **my space**. One table that is the charset of his OS (in place of UTF-8/UTF-16), the way all text is stored (ids instead of characters), and later the embedding (a vector under every id).

- Plan, in the same format as the mySpace TODO: [PLAN.md](PLAN.md)
- Spec v0: [spec/meaningCharset.md](spec/meaningCharset.md)
- One sample of every stored part and every view, byte by byte: [SAMPLES.md](SAMPLES.md), generated from [tests/demo/demo.record](tests/demo/demo.record)

## Status

Working: codec mc1 (per-file table, implicit spaces, capitals by rule, timing inside), base_v3 (42,118 units: frequency first, then full Latin, Arabic/Farsi and maths coverage), bilingual .md text, a registry where every machine is self-sufficient and a joining machine is merged, byte-identical round trip on all test text. Everything else is in [PLAN.md](PLAN.md).

## Privacy

This repo is public and holds only code, the plan, the spec and a small demo. Masih's own transcripts, `.record` files and personal dictionary live in a private repo and are never committed here.

## Try it

```bash
python3 -m meaningCharset.cli test tests/corpus/*.txt
python3 -m meaningCharset.cli bench tests/corpus/*.txt
python3 -m meaningCharset.cli encode note.txt note.mc --varint
python3 -m meaningCharset.cli decode note.mc back.txt --varint
```

The dictionary is written to `dictionary.jsonl` in the current folder (or `MC_DICT`). It is append-only: never edit or delete its lines, or files stored as ids stop being readable.

Every push runs the round-trip test and the benchmark in GitHub Actions (Actions tab).

## Data licence

The word lists in `base_v2.tsv` come from [wordfreq](https://github.com/rspeer/wordfreq) data, licensed CC BY-SA 4.0. Code in this repo: licence not chosen yet.

## Layout

- `meaningCharset/codec.py` — codec mc1 and the registry (identities, offline ids, merge)
- `meaningCharset/bilingual.py` — bilingual `.md` text for the OS, with a linter
- `meaningCharset/base_v3.tsv` — the frozen base; `tools/build_base.py` rebuilds it
- `meaningCharset/core.py`, `base_v1.txt`, `base_v2.tsv` — v0, kept, never deleted
