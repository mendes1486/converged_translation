"""Shared loading of the SBLGNT text, apparatus, and MorphGNT tags for Matthew."""
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
TEXT = ROOT / "source" / "sblgnt_Matt.txt"
APPARATUS = ROOT / "source" / "sblgnt_Matt_apparatus.txt"
TAGS = ROOT / "source" / "tagging" / "61-Mt-morphgnt.txt"

# Verses with no text in SBLGNT. Each still needs a record with a note.
ABSENT = {(17, 21), (18, 11), (23, 14)}
MARKS = "⸀⸁⸂⸃⸄⸅⸆⸇"
PUNCT = ".,;:··;!?\"'’‘“”()[]{}—–-ʼ᾿"

sys.stdout.reconfigure(encoding="utf-8")

POS = {"A-": "adjective", "C-": "conjunction", "D-": "adverb", "I-": "interjection",
       "N-": "noun", "P-": "preposition", "RA": "article", "RD": "demonstrative",
       "RI": "interrogative/indefinite pronoun", "RP": "personal pronoun",
       "RR": "relative pronoun", "V-": "verb", "X-": "particle"}
# Positions in the 8-character MorphGNT parsing code.
FIELDS = [
    {"1": "1st", "2": "2nd", "3": "3rd"},
    {"P": "present", "I": "imperfect", "F": "future", "A": "aorist",
     "X": "perfect", "Y": "pluperfect"},
    {"A": "active", "M": "middle", "P": "passive"},
    {"I": "indicative", "D": "imperative", "S": "subjunctive", "O": "optative",
     "N": "infinitive", "P": "participle"},
    {"N": "nominative", "G": "genitive", "D": "dative", "A": "accusative", "V": "vocative"},
    {"S": "singular", "P": "plural"},
    {"M": "masculine", "F": "feminine", "N": "neuter"},
    {"C": "comparative", "S": "superlative"},
]


def parse_morph(pos, code):
    parts = [POS.get(pos, pos)]
    parts += [table.get(ch, ch) for table, ch in zip(FIELDS, code) if ch != "-"]
    return " ".join(parts)


def bare(word):
    """A word without apparatus markers or punctuation, for matching."""
    word = unicodedata.normalize("NFC", word)
    return "".join(c for c in word if c not in MARKS and c not in PUNCT).lower()


def key(ref):
    chapter, verse = ref.split(":")
    return int(chapter), int(verse)


def load_text():
    verses = {}
    for line in TEXT.read_text(encoding="utf-8-sig").splitlines():
        m = re.match(r"Matt (\d+):(\d+)\t(.*)", line)
        if m:
            verses[int(m[1]), int(m[2])] = m[3].strip()
    return verses


def load_tags():
    verses = {}
    for line in TAGS.read_text(encoding="utf-8-sig").splitlines():
        ref, pos, code, _text, word, _norm, lemma = line.split()
        verses.setdefault((int(ref[2:4]), int(ref[4:6])), []).append(
            {"surface": word, "lemma": lemma, "morph": parse_morph(pos, code)})
    return verses


def load_apparatus():
    verses, current = {}, None
    for line in APPARATUS.read_text(encoding="utf-8-sig").splitlines():
        m = re.match(r"Matthew (\d+):(\d+)\s*$", line.strip())
        if m:
            current = (int(m[1]), int(m[2]))
        elif current and line.strip():
            verses.setdefault(current, []).append(line.strip())
    return verses


def text_words(verse_text):
    return [w for w in (bare(w) for w in verse_text.split()) if w]


def verse_range(spec):
    """'5:1-12' or '4:23-5:2' or '6:11' -> list of (chapter, verse) keys."""
    start, _, end = spec.partition("-")
    first = key(start)
    last = first if not end else key(end) if ":" in end else (first[0], int(end))
    keys = sorted(set(load_text()) | ABSENT)
    selected = [k for k in keys if first <= k <= last]
    if not selected:
        sys.exit(f"No verses in range {spec}")
    return selected
