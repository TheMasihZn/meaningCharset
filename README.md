# meaningCharset

Part of **my space**. One table that is the charset of his OS (in place of UTF-8/UTF-16), the way all text is stored (ids instead of characters), and later the embedding (a vector under every id).

- Plan, in the same format as the mySpace TODO: [PLAN.md](PLAN.md)
- Spec v0: [spec/meaningCharset.md](spec/meaningCharset.md)
- The conversation where this was designed, as a `.record` (your speech stored as ids): [records/meaningCharset.record](records/meaningCharset.record), with the dictionary it needs: [records/meaningCharset.dictionary.jsonl](records/meaningCharset.dictionary.jsonl)
- One sample of every stored part and every view: [SAMPLES.md](SAMPLES.md)

## Status

Working: encoder/decoder with a byte-identical round trip, provisional base charset, append-only dictionary, size benchmark. Everything else is in [PLAN.md](PLAN.md).

## Try it

```bash
python3 -m meaningCharset.cli test tests/corpus/*.txt
python3 -m meaningCharset.cli bench tests/corpus/*.txt
python3 -m meaningCharset.cli encode note.txt note.mc --varint
python3 -m meaningCharset.cli decode note.mc back.txt --varint
```

The dictionary is written to `dictionary.jsonl` in the current folder (or `MC_DICT`). It is append-only: never edit or delete its lines, or files stored as ids stop being readable.

Every push runs the round-trip test and the benchmark in GitHub Actions (Actions tab).
