"""Bilingual text in the OS: one `.md` file, newlines kept literally.

Wherever the OS has to write the same thing in more than one language, it writes a `.md`
whose newlines are NOT reflowed into paragraphs. Every line stays a line, so the parts of
one logical line sit together and in order:

    one logical line = one group of consecutive lines, one per language, in LANG_ORDER
    groups are separated by a blank line

Keeping the order means even rough, unedited text stays organised, and organised text
compresses: repeats land next to each other, so [codec.py](codec.py) finds them.

A reader that reflows markdown would glue the languages of one group into one paragraph.
So the file says the rule in its own first lines, and `read()` never reflows.
"""
import re

LANG_ORDER = ["en", "de", "it", "fa", "ar", "el", "math", "tr", "und"]
HEADER = ("<!-- meaningCharset bilingual.md: newlines are literal, never reflowed.\n"
          "     One logical line = consecutive lines, one per language, order: %s -->\n"
          % ", ".join(LANG_ORDER))

_RANGES = {
    "fa": r"؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿",
    "el": r"Ͱ-Ͽἀ-῿",
}
_MATH = re.compile(r"[∀-⋿⨀-⫿\U0001D400-\U0001D7FF]")
_FA_ONLY = re.compile(r"[پچژکگی‌]")   # پ چ ژ ک گ ی ZWNJ
_TR_ONLY = re.compile(r"[ğışĞİŞ]")
_IT_HINT = re.compile(r"\b(di|che|non|per|sono|come|anni)\b", re.I)
_DE_HINT = re.compile(r"\b(und|nicht|ist|das|ich|mit)\b", re.I)


def guess_lang(line):
    """Only a hint for writing a new file; a real file states the language per line."""
    if _MATH.search(line):
        return "math"
    if re.search("[" + _RANGES["fa"] + "]", line):
        return "fa" if _FA_ONLY.search(line) else "ar"
    if re.search("[" + _RANGES["el"] + "]", line):
        return "el"
    if _TR_ONLY.search(line):
        return "tr"
    if _IT_HINT.search(line):
        return "it"
    if _DE_HINT.search(line):
        return "de"
    return "en" if re.search(r"[A-Za-z]", line) else "und"


def write(groups):
    """groups: [[(lang, text), ...], ...] -> the .md text."""
    out = [HEADER]
    for group in groups:
        for lang, text in sorted(group, key=lambda p: LANG_ORDER.index(p[0])
                                 if p[0] in LANG_ORDER else len(LANG_ORDER)):
            out.append(f"`{lang}` {text}\n")
        out.append("\n")
    return "".join(out).rstrip("\n") + "\n"


def read(md):
    """the .md text -> [[(lang, text), ...], ...]. Never reflows."""
    groups, group = [], []
    for line in md.split("\n"):
        if line.startswith("<!--") or line.endswith("-->"):
            continue
        if not line.strip():
            if group:
                groups.append(group)
                group = []
            continue
        m = re.match(r"^`([a-z]+)`\s?(.*)$", line)
        group.append((m.group(1), m.group(2)) if m else (guess_lang(line), line))
    if group:
        groups.append(group)
    return groups


def lint(md):
    """Problems that would make the file disorganised. Returns a list of messages."""
    bad = []
    for i, group in enumerate(read(md), 1):
        langs = [l for l, _ in group]
        rank = [LANG_ORDER.index(l) if l in LANG_ORDER else len(LANG_ORDER) for l in langs]
        if rank != sorted(rank):
            bad.append(f"group {i}: languages out of order: {' '.join(langs)}")
        if len(set(langs)) != len(langs):
            bad.append(f"group {i}: the same language twice: {' '.join(langs)}")
    return bad
