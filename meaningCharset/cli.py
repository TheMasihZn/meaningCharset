"""mc: meaningCharset command line (codec v1; v0 stays in core.py, untouched).

  python3 -m meaningCharset.cli encode IN.txt OUT.mc [--all-forms] [--offline]
  python3 -m meaningCharset.cli decode IN.mc OUT.txt
  python3 -m meaningCharset.cli test  FILE...      byte-identical round trip, both table modes
  python3 -m meaningCharset.cli bench FILE...      UTF-8 vs mc1
  python3 -m meaningCharset.cli sync               offline (temporary) ids -> permanent ids

Each FILE is split into turns at blank lines. The global dictionary is dictionary.jsonl
(or MC_DICT); append-only, never edit or delete its lines.
"""
import os, sys, json
from .codec import Registry, encode_turns, decode_turns


def reg(**kw):
    return Registry(dict_path=os.environ.get("MC_DICT", "dictionary.jsonl"), **kw)


def turns_of(path):
    text = open(path, encoding="utf-8", newline="").read()
    return [{"n": i, "t_ms": 0, "dur_ms": 0, "lang": 0, "text": t} for i, t in enumerate(text.split("\n\n"))]


def main(a):
    if not a:
        print(__doc__); return 1
    flags = {x for x in a if x.startswith("--")}
    a = [x for x in a if not x.startswith("--")]
    if a[0] == "encode":
        r = reg(online="--offline" not in flags)
        open(a[2], "wb").write(encode_turns(turns_of(a[1]), r, "all" if "--all-forms" in flags else "new"))
    elif a[0] == "decode":
        turns, _ = decode_turns(open(a[1], "rb").read())
        open(a[2], "w", encoding="utf-8", newline="").write("\n\n".join(t["text"] for t in turns))
    elif a[0] == "test":
        r, ok = reg(), True
        for f in a[1:]:
            T = turns_of(f)
            for mode in ("new", "all"):
                D, _ = decode_turns(encode_turns(T, r, mode))
                same = [d["text"] for d in D] == [t["text"] for t in T]
                ok &= same
                print(f"{'PASS' if same else 'FAIL'}  forms={mode:3} {f}")
        return 0 if ok else 1
    elif a[0] == "bench":
        r, rows = reg(), []
        for f in a[1:]:
            T = turns_of(f)
            u8 = sum(len(t["text"].encode("utf-8")) for t in T)
            new, full = len(encode_turns(T, r, "new")), len(encode_turns(T, r, "all"))
            rows.append({"file": f, "utf8": u8, "mc1": new, "mc1VsUtf8": round(new / u8, 3),
                         "mc1Standalone": full, "standaloneVsUtf8": round(full / u8, 3)})
        print(json.dumps(rows, indent=1))
    elif a[0] == "sync":
        print(reg().sync(), "temporary ids made permanent")
    else:
        print(__doc__); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
