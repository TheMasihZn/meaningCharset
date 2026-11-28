# meaningCharset

Part of **my space**. One table that is the charset of his OS (in place of UTF-8/UTF-16), the way all text is stored (ids instead of characters), and later the embedding (a vector under every id).

- Plan, in the same format as the mySpace TODO: [PLAN.md](PLAN.md)
- Spec v0: [spec/meaningCharset.md](spec/meaningCharset.md)
- The conversation where this was designed, as a `.record` (your speech stored as ids): [records/meaningCharset.record](records/meaningCharset.record), with the dictionary it needs: [records/meaningCharset.dictionary.jsonl](records/meaningCharset.dictionary.jsonl)
- One sample of every stored part and every view: [SAMPLES.md](SAMPLES.md)

## Status

Working: codec mc1 (per-file table, implicit spaces, capitals by rule, timing inside), base_v2 by frequency (36,562 units), central registry with offline ids, byte-identical round trip on all test text. Everything else is in [PLAN.md](PLAN.md).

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
