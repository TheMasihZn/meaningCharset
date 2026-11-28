#!/usr/bin/env python3
"""Build meaningCharset/base_v3.tsv, the frozen base charset.

Order matters: the id IS the storage code, so the most used units get the
smallest ids (1 byte in varint).

  tier 0  the spacing characters, in this fixed order: space, tab, newline, carriage return.
          Space is id 0 because it is also the implicit delimiter: a single space between
          two words is never stored, so id 0 only appears for spacing that is not that.
  tier 1  the other characters Masih actually uses, ordered by how often he uses them
  tier 2  words covering 80% of running text per language (wordfreq), most used first
  tier 3  full script coverage, supported by default but never competing for small ids:
          every Latin letter and its perturbations, every Arabic/Farsi character and
          its presentation forms, and the mathematical scripts

Run: python3 tools/build_base.py [corpus files...]
"""
import collections
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORD = re.compile(r"[^\W_](?:[\w‌̀-ًͯ-ٟ]*[^\W_])?", re.UNICODE)
LANGS = ["en", "de", "it", "fa", "ar", "el"]          # fixed order; Turkish not decided (L2)

# tier 3: whole blocks, supported by default (UnicodeData decides what really exists)
BLOCKS = [
    ("latin", 0x0000, 0x007F, "Basic Latin"),
    ("latin", 0x0080, 0x00FF, "Latin-1 Supplement"),
    ("latin", 0x0100, 0x017F, "Latin Extended-A"),
    ("latin", 0x0180, 0x024F, "Latin Extended-B"),
    ("latin", 0x0250, 0x02AF, "IPA Extensions"),
    ("latin", 0x02B0, 0x02FF, "Spacing Modifier Letters"),
    ("latin", 0x0300, 0x036F, "Combining Diacritical Marks"),
    ("latin", 0x1E00, 0x1EFF, "Latin Extended Additional"),
    ("latin", 0x2C60, 0x2C7F, "Latin Extended-C"),
    ("latin", 0xA720, 0xA7FF, "Latin Extended-D"),
    ("greek", 0x0370, 0x03FF, "Greek and Coptic"),
    ("greek", 0x1F00, 0x1FFF, "Greek Extended"),
    ("arabic", 0x0600, 0x06FF, "Arabic"),
    ("arabic", 0x0750, 0x077F, "Arabic Supplement"),
    ("arabic", 0x0870, 0x089F, "Arabic Extended-B"),
    ("arabic", 0x08A0, 0x08FF, "Arabic Extended-A"),
    ("arabic", 0xFB50, 0xFDFF, "Arabic Presentation Forms-A"),
    ("arabic", 0xFE70, 0xFEFF, "Arabic Presentation Forms-B"),
    ("arabic", 0x10E60, 0x10E7F, "Rumi Numeral Symbols"),
    ("math", 0x2070, 0x209F, "Superscripts and Subscripts"),
    ("math", 0x2100, 0x214F, "Letterlike Symbols"),
    ("math", 0x2150, 0x218F, "Number Forms"),
    ("math", 0x2190, 0x21FF, "Arrows"),
    ("math", 0x2200, 0x22FF, "Mathematical Operators"),
    ("math", 0x2300, 0x23FF, "Miscellaneous Technical"),
    ("math", 0x25A0, 0x25FF, "Geometric Shapes"),
    ("math", 0x27C0, 0x27EF, "Misc Mathematical Symbols-A"),
    ("math", 0x27F0, 0x27FF, "Supplemental Arrows-A"),
    ("math", 0x2900, 0x297F, "Supplemental Arrows-B"),
    ("math", 0x2980, 0x29FF, "Misc Mathematical Symbols-B"),
    ("math", 0x2A00, 0x2AFF, "Supplemental Mathematical Operators"),
    ("math", 0x1D400, 0x1D7FF, "Mathematical Alphanumeric Symbols"),
    ("math", 0x1EE00, 0x1EEFF, "Arabic Mathematical Alphabetic Symbols"),
    ("math", 0x1D6A8, 0x1D7CB, "Greek mathematical letters"),
    ("punct", 0x2000, 0x206F, "General Punctuation"),
    ("punct", 0x20A0, 0x20BF, "Currency Symbols"),
    ("numbers", 0x1D2C0, 0x1D2DF, "Kaktovik Numerals"),
]


SPACING = [" ", "\t", "\n", "\r"]       # ids 0,1,2,3 — fixed, never reordered


def tier1(corpus_paths):
    """Spacing first (fixed), then the characters by how often they are used.

    With no corpus, the order already in base_v3.tsv is kept: it was measured on Masih's
    own text, which is private and not in this repo. Pass his transcripts to remeasure."""
    v1 = []
    for line in open(os.path.join(HERE, "meaningCharset", "base_v1.txt"), encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            v1.append(chr(int(line.split("\t")[1][2:], 16)))
    rest = [c for c in v1 if c not in SPACING]
    if corpus_paths:
        text = "".join(open(p, encoding="utf-8").read() for p in corpus_paths)
        count = collections.Counter(text)
        rest.sort(key=lambda c: (-count[c], v1.index(c)))
    else:
        old = os.path.join(HERE, "meaningCharset", "base_v3.tsv")
        if os.path.exists(old):
            order = []
            for line in open(old, encoding="utf-8"):
                if line.startswith("#") or "\tchar\t" not in line:
                    continue
                f = line.split("\t")
                if f[3].startswith(("tier0", "tier1")):
                    order.append(chr(int(f[2][2:], 16)))
            rank = {c: i for i, c in enumerate(order)}
            rest.sort(key=lambda c: rank.get(c, len(rank)))
    return SPACING + rest


def tier2():
    """Words covering 80% of running text, per language, most used first."""
    from wordfreq import top_n_list, word_frequency
    best, cover = {}, {}
    for lang in LANGS:
        total, seen = 0.0, 0
        for w in top_n_list(lang, 30000):
            f = word_frequency(w, lang)
            total += f
            seen += 1
            if WORD.fullmatch(w) and not any(c.isdigit() for c in w):
                if w not in best:
                    best[w] = [f, lang]
                else:
                    best[w][0] = max(best[w][0], f)
                    if lang not in best[w][1].split(","):
                        best[w][1] += "," + lang
            if total >= 0.8:
                break
        cover[lang] = seen
    return sorted(best, key=lambda w: -best[w][0]), best, cover


def tier3():
    """Full script coverage: every character these blocks really define."""
    out = []
    for script, lo, hi, block in BLOCKS:
        for cp in range(lo, hi + 1):
            ch = chr(cp)
            if unicodedata.category(ch) == "Cn":      # unassigned
                continue
            out.append((cp, script, block))
    seen, uniq = set(), []
    for cp, script, block in out:
        if cp not in seen:
            seen.add(cp)
            uniq.append((cp, script, block))
    return uniq


def main(corpus):
    chars = tier1(corpus)
    words, best, cover = tier2()
    full = tier3()
    have = set(chars)
    lines = [
        "# base_v3: the frozen base charset of meaningCharset. The id IS the storage code,",
        "# so the smallest ids go to the most used units. Three tiers, in this order:",
        "#   tier0 chars  spacing, fixed: space, tab, newline, carriage return (ids 0-3).",
        "#                Space is id 0 and is also the implicit word delimiter.",
        "#   tier1 chars  his other characters, by how often he uses them",
        "#   tier2 words  80% of running text per language (wordfreq, CC BY-SA 4.0): "
        + ", ".join(f"{l} {cover[l]}" for l in LANGS),
        "#   tier3 chars  full coverage, supported by default: all Latin and its perturbations,",
        "#                all Arabic/Farsi incl. presentation forms, Greek, and the maths scripts",
        "# Turkish words not included until decided (task L2).",
        "# id<TAB>kind<TAB>form<TAB>info     (char form = U+XXXX, word form = the word)",
    ]
    pid = 0
    for c in chars:
        tier = "tier0 spacing" if c in SPACING else "tier1"
        lines.append(f"{pid}\tchar\tU+{ord(c):04X}\t{tier} {unicodedata.name(c, 'CONTROL')}")
        pid += 1
    for w in words:
        lines.append(f"{pid}\tword\t{w}\ttier2 {best[w][1]}")
        pid += 1
    n3 = 0
    for cp, script, block in full:
        if chr(cp) in have:
            continue
        lines.append(f"{pid}\tchar\tU+{cp:04X}\ttier3 {script} {block}")
        pid += 1
        n3 += 1
    path = os.path.join(HERE, "meaningCharset", "base_v3.tsv")
    open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"{path}: {pid} units = {len(chars)} tier1 chars + {len(words)} tier2 words + {n3} tier3 chars")


if __name__ == "__main__":
    main(sys.argv[1:])   # no arguments: keep the character order already in base_v3.tsv
