"""mc: meaningCharset command line.

  python3 -m meaningCharset.cli encode IN.txt OUT.mc [--varint]   text -> ids (learns new words)
  python3 -m meaningCharset.cli decode IN.mc OUT.txt [--varint]   ids -> text
  python3 -m meaningCharset.cli test  FILE...                    E4: byte-identical round trip
  python3 -m meaningCharset.cli bench FILE...                    E5: UTF-8 vs fixed32 vs varint

The dictionary lives in dictionary.jsonl next to the current directory unless
MC_DICT is set. It is append-only: never edit or delete lines.
"""
import os, sys, json
from .core import Charset, to_fixed32, from_fixed32, to_varint, from_varint, EXT_START

HERE = os.path.dirname(__file__)
BASE = os.path.join(HERE, "base_v1.txt")


def cs():
    return Charset(BASE, os.environ.get("MC_DICT", "dictionary.jsonl"))


def main(a):
    if not a:
        print(__doc__); return 1
    var = "--varint" in a
    a = [x for x in a if x != "--varint"]
    pack, unpack = (to_varint, from_varint) if var else (to_fixed32, from_fixed32)
    c = cs()
    if a[0] == "encode":
        text = open(a[1], encoding="utf-8", newline="").read()
        open(a[2], "wb").write(pack(c.encode(text, source=os.path.basename(a[1]))))
    elif a[0] == "decode":
        ids = unpack(open(a[1], "rb").read())
        open(a[2], "w", encoding="utf-8", newline="").write(c.decode(ids))
    elif a[0] == "test":
        ok = True
        for f in a[1:]:
            t = open(f, encoding="utf-8", newline="").read()
            ids = c.encode(t, source=os.path.basename(f))
            for name, p, u in (("fixed32", to_fixed32, from_fixed32), ("varint", to_varint, from_varint)):
                back = c.decode(u(p(ids)))
                same = back.encode("utf-8") == t.encode("utf-8")
                ok &= same
                print(f"{'PASS' if same else 'FAIL'}  {name:8} {f}")
        return 0 if ok else 1
    elif a[0] == "bench":
        rows = []
        for f in a[1:]:
            t = open(f, encoding="utf-8", newline="").read()
            ids = c.encode(t, source=os.path.basename(f))
            u8 = len(t.encode("utf-8"))
            rows.append({"file": f, "chars": len(t), "units": len(ids), "utf8": u8,
                         "fixed32": len(to_fixed32(ids)), "varint": len(to_varint(ids)),
                         "varintVsUtf8": round(len(to_varint(ids)) / u8, 3),
                         "fixed32VsUtf8": round(len(to_fixed32(ids)) / u8, 3)})
        rows.append({"dictionaryWords": c.next_id - EXT_START})
        print(json.dumps(rows, ensure_ascii=False, indent=1))
    else:
        print(__doc__); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
