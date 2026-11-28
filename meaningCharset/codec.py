"""meaningCharset codec v1: the decisions of 28 Nov 2026, in code.

Identity (global, permanent, 32-bit):
  base_v3.tsv      ids 0 .. B-1, frozen, ordered by frequency, then full script coverage
                   (all Latin and its perturbations, all Arabic/Farsi incl. presentation
                   forms, Greek, the maths scripts): supported by default, never competing
                   for the small ids. base_v2.tsv and base_v1.txt are kept, never deleted.
  dictionary.jsonl extended words, ids B, B+1, ... issued by this machine when it is the
                   primary, otherwise by the primary it joined
  temporary ids     a non-primary machine that cannot reach the primary counts down from
                   0xFFFFFFFF (all ones); swapped for permanent ids on sync

Devices: the first machine is the primary and does everything on itself: its own server,
its own connections, its own computations, its own permanent ids. The same executable runs
on any other raw machine, which is self-sufficient in the same way until it joins a network
where an identical OS is already primary; then the primary's numbering wins (see merge).

Storage (per file, the translation layer):
  every file carries its own table. Each cell = permanent id + the written form, so a
  file opens with nothing installed. Cells are ranked by how often THIS file uses them,
  so the most used units get the smallest codes (1 byte in varint).

Text rules:
  - capitals are not stored: words are stored lowercase and the renderer capitalises
    the first word of a sentence. Words whose capitals can't be predicted (Masih
    mid-sentence, KFC, iPhone) keep their own spelling as their own cell.
  - one space between two words is implicit and costs nothing; any other spacing is stored.
  - numbers stay digit by digit (LIT), never learned as words.
  - Persian/Arabic words are not split.
  - one cell per spelling; meanings per language live in separate graphs (later).

File layout (.mc v1), all varint:
  "mc1" version, table length, table cells (pid, form length, code points...),
  then the body: codes. Codes below NCTRL are controls, code NCTRL+i is table cell i.
"""
import json, os, re, time, collections

HERE = os.path.dirname(__file__)
U32 = 0xFFFFFFFF
WORD = re.compile(r"[^\W_](?:[\w‌̀-ًͯ-ٟ]*[^\W_])?", re.UNICODE)
SENTENCE_END = set(".!?؟…")

# controls
ESC, TURN, LIT, KEEP = 0, 1, 2, 3
NCTRL = 4
MAGIC = 0x6D6331  # "mc1"


# ---------- varint ------------------------------------------------------------------
def put(out, i):
    while True:
        b = i & 0x7F
        i >>= 7
        out.append(b | (0x80 if i else 0))
        if not i:
            return


class Reader:
    def __init__(self, b):
        self.b, self.p = b, 0

    def get(self):
        cur = shift = 0
        while True:
            byte = self.b[self.p]; self.p += 1
            cur |= (byte & 0x7F) << shift
            if not byte & 0x80:
                return cur
            shift += 7

    def done(self):
        return self.p >= len(self.b)


# ---------- registry: permanent identities ------------------------------------------
class Registry:
    def __init__(self, base=os.path.join(HERE, "base_v3.tsv"), dict_path="dictionary.jsonl",
                 device="this", primary=True, online=True):
        self.form = {}      # pid -> form
        self.kind = {}      # pid -> char/word
        self.char = {}      # char -> pid
        self.word = {}      # word form -> pid
        for line in open(base, encoding="utf-8"):
            if line.startswith("#") or not line.strip():
                continue
            pid, kind, form = line.rstrip("\n").split("\t")[:3]
            pid = int(pid)
            if kind == "char":
                form = chr(int(form[2:], 16))
                self.char[form] = pid
            else:
                self.word[form] = pid
            self.form[pid], self.kind[pid] = form, kind
        self.base_count = len(self.form)
        self.next_pid = self.base_count
        self.next_temp = U32
        self.dict_path, self.device, self.primary, self.online = dict_path, device, primary, online
        if os.path.exists(dict_path):
            for line in open(dict_path, encoding="utf-8"):
                if line.strip():
                    self._load(json.loads(line))

    def _load(self, u):
        pid = u["id"]
        if "replaces" in u:                      # a temporary id swapped for a permanent one
            self.word.pop(self.form.get(u["replaces"]), None)
        self.form[pid], self.kind[pid] = u["form"], "word"
        self.word[u["form"]] = pid
        if pid >= 0x80000000:
            self.next_temp = min(self.next_temp, pid - 1)
        else:
            self.next_pid = max(self.next_pid, pid + 1)

    def _append(self, rec):
        rec["addedAt"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        rec["device"] = self.device
        with open(self.dict_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        self._load(rec)

    def word_id(self, form):
        if form in self.word:
            return self.word[form]
        # the primary machine issues permanent ids on its own; so does any machine that has
        # not joined a primary yet. Only a joined machine that is cut off waits with a temp id.
        if self.primary or self.online:
            rec = {"id": self.next_pid, "form": form}
        else:
            rec = {"id": self.next_temp, "form": form, "temp": True}
        self._append(rec)
        return rec["id"]

    def merge(self, other_path, map_path=None):
        """Another identical OS joined this one. This registry is the primary: every word the
        other machine has and this one lacks is appended here with the next permanent id.
        Nothing is rewritten on either side; the mapping (their id -> this id) is written out,
        and files still open because every file carries the written form of its own words."""
        mapping = {}
        for line in open(other_path, encoding="utf-8"):
            if not line.strip():
                continue
            u = json.loads(line)
            if u.get("temp"):
                continue
            form = u["form"]
            if form not in self.word:
                self._append({"id": self.next_pid, "form": form, "from": u.get("device", "peer")})
            if self.word[form] != u["id"]:
                mapping[u["id"]] = self.word[form]
        if map_path:
            with open(map_path, "w", encoding="utf-8") as f:
                for k in sorted(mapping):
                    f.write(json.dumps({"their": k, "ours": mapping[k]}) + "\n")
        return mapping

    def sync(self):
        """Reached the primary: every temporary id gets the next permanent id. Files are never
        rewritten: they carry their own forms, and the dictionary keeps both lines."""
        self.online = True
        temps = sorted((p for p in self.form if p >= 0x80000000), reverse=True)
        for t in temps:
            form = self.form[t]
            self._append({"id": self.next_pid, "form": form, "replaces": t})
        return len(temps)


# ---------- tokenizer ----------------------------------------------------------------
def tokens(text):
    """yields ("gap", s) | ("word", s) | ("lit", s)"""
    pos = 0
    for m in WORD.finditer(text):
        if m.start() > pos:
            yield "gap", text[pos:m.start()]
        w = m.group()
        yield ("lit" if any(c.isdigit() for c in w) else "word"), w
        pos = m.end()
    if pos < len(text):
        yield "gap", text[pos:]


def has_case(s):
    return s.lower() != s.upper()


# ---------- encoder ------------------------------------------------------------------
def encode_turns(turns, reg, forms="new"):
    """turns: list of dicts {n, t_ms, dur_ms, lang, text}; returns .mc bytes.
    forms="new": a cell carries its written form only if it is not in the frozen base
                 (the base ships with every install), i.e. only what this file adds.
    forms="all": every cell carries its form: the file opens with nothing installed."""
    seq = []           # symbolic stream: ("ctrl", c, *args) | ("unit", key)
    cells = {}         # key -> (pid, form)
    use = collections.Counter()

    def unit(key, pid, form):
        cells.setdefault(key, (pid, form))
        use[key] += 1
        seq.append(("unit", key))

    def char(c):
        if c in reg.char:
            unit(("c", c), reg.char[c], c)
        else:
            seq.append(("ctrl", ESC, ord(c)))

    for t in turns:
        seq.append(("ctrl", TURN, t["n"], t["t_ms"], t["dur_ms"], t["lang"]))
        start, prev_word, pending_gap = True, False, None
        for kind, s in tokens(t["text"]):
            if kind == "gap":
                pending_gap = s
                continue
            gap = pending_gap; pending_gap = None
            if gap is not None and not (prev_word and gap == " "):
                for c in gap:
                    char(c)
                nonspace = gap.strip()
                if nonspace:
                    start = nonspace[-1] in SENTENCE_END
            if kind == "lit":
                seq.append(("ctrl", LIT, len(s)))
                for c in s:
                    char(c)
            else:
                low = s.lower()
                if start and s == low and has_case(s[0]):
                    seq.append(("ctrl", KEEP))           # sentence start but written lowercase
                    form = low
                elif s == low or (start and s == low[0].upper() + low[1:] and s[0] != low[0]):
                    form = low
                else:
                    form = s                             # own spelling: Masih, KFC, iPhone
                unit(("w", form), reg.word_id(form), form)
            prev_word, start = True, False
        if pending_gap is not None:
            for c in pending_gap:
                char(c)
    # rank cells by use in this file: most used -> smallest code
    order = sorted(cells, key=lambda k: -use[k])
    code = {k: NCTRL + i for i, k in enumerate(order)}
    out = bytearray()
    put(out, MAGIC); put(out, len(order))
    for k in order:
        pid, form = cells[k]
        with_form = forms == "all" or pid >= reg.base_count
        put(out, pid); put(out, (1 if k[0] == "w" else 0) | (2 if with_form else 0))
        if with_form:
            put(out, len(form))
            for c in form:
                put(out, ord(c))
    for item in seq:
        if item[0] == "unit":
            put(out, code[item[1]])
        else:
            for v in item[1:]:
                put(out, v)
    return bytes(out)


# ---------- decoder (the renderer) ---------------------------------------------------
_BASE = None


def base_forms():
    """pid -> (is_word, form) for the frozen base, loaded once."""
    global _BASE
    if _BASE is None:
        _BASE = {}
        for line in open(os.path.join(HERE, "base_v3.tsv"), encoding="utf-8"):
            if line.startswith("#") or not line.strip():
                continue
            pid, kind, form = line.rstrip("\n").split("\t")[:3]
            _BASE[int(pid)] = (kind == "word", chr(int(form[2:], 16)) if kind == "char" else form)
    return _BASE


def decode_turns(b):
    r = Reader(b)
    if r.get() != MAGIC:
        raise ValueError("not an mc1 stream")
    table = []
    for _ in range(r.get()):
        pid, flags = r.get(), r.get()
        if flags & 2:
            form = "".join(chr(r.get()) for _ in range(r.get()))
        else:
            form = base_forms()[pid][1]
        table.append((pid, bool(flags & 1), form))
    turns, cur = [], None
    start = prev_word = keep = False
    lit = 0
    while not r.done():
        c = r.get()
        if c == TURN:
            cur = {"n": r.get(), "t_ms": r.get(), "dur_ms": r.get(), "lang": r.get(), "text": []}
            turns.append(cur)
            start, prev_word, keep, lit = True, False, False, 0
            continue
        if c == KEEP:
            keep = True; continue
        if c == LIT:
            if prev_word:
                cur["text"].append(" ")
            lit = r.get(); prev_word = False; continue
        if c == ESC:
            s, is_word = chr(r.get()), False
        else:
            pid, is_word, s = table[c - NCTRL]
        if lit:
            cur["text"].append(s); lit -= 1
            if lit == 0:
                prev_word, start = True, False
            continue
        if is_word:
            if prev_word:
                cur["text"].append(" ")
            if start and not keep and s == s.lower() and has_case(s[0]):
                s = s[0].upper() + s[1:]
            cur["text"].append(s)
            prev_word, start, keep = True, False, False
        else:
            cur["text"].append(s)
            prev_word = False
            if not s.isspace():
                start = s in SENTENCE_END
    for t in turns:
        t["text"] = "".join(t["text"])
    return turns, table
