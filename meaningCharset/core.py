"""meaningCharset core: one table that is charset, storage encoding and (later) embedding.

Ids (provisional until Masih decides C1/C2):
  0                 ESC: the next unit holds a raw Unicode code point (nothing is ever lost)
  1 .. 0xFFFF       base charset: frozen, loaded at boot (base_v1.txt)
  0x10000 ..        extended charset: grows append-only, one id per new word, forever

The dictionary is an append-only JSON Lines file. A unit never changes id and is never
removed. Vectors (later) live in a separate file keyed by id, never inside the id.
"""
import json, os, re, time

ESC = 0
EXT_START = 0x10000

# a word: letters/digits/marks, ZWNJ (Persian half-space) allowed inside
WORD = re.compile(r"[^\W_](?:[\w‌̀-ًͯ-ٟ]*[^\W_])?", re.UNICODE)


def load_base(path):
    """base_v1.txt: one unit per line as 'id<TAB>U+XXXX<TAB>char'. Ids never change."""
    form2id, id2form = {}, {}
    for line in open(path, encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        i, cp = line.split("\t")[:2]
        ch = chr(int(cp[2:], 16))
        form2id[ch] = int(i)
        id2form[int(i)] = ch
    return form2id, id2form


class Charset:
    def __init__(self, base_path, dict_path):
        self.base_form2id, self.id2form = load_base(base_path)
        self.form2id = dict(self.base_form2id)
        self.kind = {i: "char" for i in self.id2form}
        self.dict_path = dict_path
        self.next_id = EXT_START
        if os.path.exists(dict_path):
            for line in open(dict_path, encoding="utf-8"):
                if line.strip():
                    u = json.loads(line)
                    self._add(u["id"], u["form"], u["kind"])

    def _add(self, i, form, kind):
        self.form2id[form] = i
        self.id2form[i] = form
        self.kind[i] = kind
        self.next_id = max(self.next_id, i + 1)

    def append(self, form, kind="word", source=None):
        """E3: a form seen for the first time gets the next free id, forever."""
        i = self.next_id
        self._add(i, form, kind)
        rec = {"id": i, "form": form, "kind": kind,
               "addedAt": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
        if source:
            rec["source"] = source
        with open(self.dict_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return i

    # --- E2: tokenize ------------------------------------------------------------
    def _chars(self, s, out):
        for ch in s:
            i = self.form2id.get(ch)
            if i is not None and self.kind[i] == "char":
                out.append(i)
            else:
                out += [ESC, ord(ch)]  # B3: unknown character, stored raw

    def encode(self, text, learn=True, source=None):
        out, pos = [], 0
        for m in WORD.finditer(text):
            self._chars(text[pos:m.start()], out)
            w = m.group()
            if len(w) == 1 or any(ch.isdigit() for ch in w):
                # numbers (and words mixing digits) stay character by character:
                # they must come back exactly and would flood the dictionary (P3)
                self._chars(w, out)
            else:
                i = self.form2id.get(w)
                if i is None and learn:
                    i = self.append(w, "word", source)
                if i is None:
                    self._chars(w, out)
                else:
                    out.append(i)
            pos = m.end()
        self._chars(text[pos:], out)
        return out

    def decode(self, ids):
        out, it = [], iter(ids)
        for i in it:
            out.append(chr(next(it)) if i == ESC else self.id2form[i])
        return "".join(out)


# --- byte forms of an id stream (C1 is Masih's decision; both are measured) -------
def to_fixed32(ids):
    return b"".join(i.to_bytes(4, "little") for i in ids)


def from_fixed32(b):
    return [int.from_bytes(b[k:k + 4], "little") for k in range(0, len(b), 4)]


def to_varint(ids):
    out = bytearray()
    for i in ids:
        while True:
            byte = i & 0x7F
            i >>= 7
            out.append(byte | (0x80 if i else 0))
            if not i:
                break
    return bytes(out)


def from_varint(b):
    ids, cur, shift = [], 0, 0
    for byte in b:
        cur |= (byte & 0x7F) << shift
        if byte & 0x80:
            shift += 7
        else:
            ids.append(cur)
            cur, shift = 0, 0
    return ids
