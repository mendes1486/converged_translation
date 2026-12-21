"""Lexicon entries and a New Testament concordance for Matthew passages, plus reference texts.

`python -m pipeline.lexicon` regenerates source/nt/text/ and source/lxx/text/.
The Septuagint data has no lemmas, so it gets searchable text only.
"""
import functools
import re
import sys
import unicodedata

from pipeline import config, store

FREQUENT = 60          # above this many NT occurrences, list Matthew only
MATTHEW_CAP = 30       # most Matthew references listed for a frequent lemma
APPARATUS_MARKS = "⸀⸁⸂⸃⸄⸅⸆⸇"
NT_FILE = re.compile(r"\d\d-(\w+)-morphgnt\.txt")

BETA_LETTERS = dict(zip("abgdezhqiklmncoprstufxyw", "αβγδεζηθικλμνξοπρστυφχψω"))
BETA_MARKS = {")": "\u0313", "(": "\u0314", "/": "\u0301", "\\": "\u0300",
              "=": "\u0342", "+": "\u0308", "|": "\u0345"}
# Latin letters that the Septuagint source has in place of identical-looking Greek ones.
HOMOGLYPHS = str.maketrans("ABEZHIKMNOPTYXo", "ΑΒΕΖΗΙΚΜΝΟΡΤΥΧο")

# Matthew lemmas that Dodson spells differently. The output shows Dodson's headword.
SPELLINGS = {"Μωϋσῆς": "Μωσῆς", "Καφαρναούμ": "Καπερναούμ", "Ναζαρέθ": "Ναζαρέτ",
             "τεσσεράκοντα": "τεσσαράκοντα", "Μαθθαῖος": "Ματθαῖος",
             "ἑκατόνταρχος": "ἑκατοντάρχης"}
# Aramaic "my God" (27:46) is not the personal name Ἠλί that differs only in case.
NOT_IN_DODSON = {"ἠλί"}


def nfc(text):
    return unicodedata.normalize("NFC", text)


def from_beta(word):
    """Beta code ('*)abba=') to NFC Unicode Greek."""
    out, pending, capital = [], "", False
    for c in word.lower():
        if c == "*":
            capital = True
        elif c in BETA_MARKS:
            if capital:
                pending += BETA_MARKS[c]
            else:
                out.append(BETA_MARKS[c])
        elif c in BETA_LETTERS:
            letter = BETA_LETTERS[c]
            out.append((letter.upper() if capital else letter) + pending)
            pending, capital = "", False
        else:
            out.append(c)
    return nfc(re.sub(r"σ(?![\w\u0300-\u036f])", "ς", "".join(out)))


def fold(word, keep=""):
    """Lower-case word without diacritics, except the combining characters in `keep`."""
    decomposed = unicodedata.normalize("NFD", word.casefold())
    return nfc("".join(c for c in decomposed
                       if not unicodedata.combining(c) or c in keep))


# Matching levels, strictest first: exact; breathings and iota subscript kept; letters only.
LEVELS = (nfc, lambda w: fold(w, "\u0313\u0314\u0345"), fold)


@functools.lru_cache(maxsize=None)
def _dodson(path):
    entries = []
    lines = path.read_text(encoding="utf-8-sig").splitlines()[1:]
    for line in lines:
        fields = [f[1:-1].replace('""', '"') if f.startswith('"') else f
                  for f in line.split("\t")]
        strong, _gk, greek, brief, longer = fields
        headword = from_beta(greek.split(",")[0].strip())
        entries.append({"strong": strong, "headword": headword, "full": from_beta(greek),
                        "brief": brief, "longer": longer})
    indexes = []
    for level in LEVELS:
        index = {}
        for entry in entries:
            index.setdefault(level(entry["headword"]), []).append(entry)
        indexes.append(index)
    return indexes


def dodson_entries(lemma):
    """Dodson entries for a lemma; [] if none or if a looser match would be ambiguous."""
    lemma = nfc(lemma)
    if lemma in NOT_IN_DODSON:
        return []
    lemma = SPELLINGS.get(lemma, lemma)
    # A movable letter, as in 'οὕτω(ς)': try the long form, then the short one.
    forms = dict.fromkeys((re.sub(r"[()]", "", lemma), re.sub(r"\(.\)", "", lemma)))
    indexes = _dodson(config.SOURCE / "lexicon" / "dodson.csv")
    for number, (level, index) in enumerate(zip(LEVELS, indexes)):
        for form in forms:
            found = index.get(level(form), [])
            if found:
                if number and len({e["headword"] for e in found}) > 1:
                    return []
                return found
    return []


@functools.lru_cache(maxsize=None)
def _concordance(folder):
    """({lemma: [(book, c, v), ...] per token}, {Matthew (c, v): [lemma, ...]})."""
    occurrences, matthew = {}, {}
    files = sorted(folder.glob("*-morphgnt.txt"))
    if not files:
        raise FileNotFoundError(f"No MorphGNT files in {folder}")
    for path in files:
        book = NT_FILE.fullmatch(path.name)[1]
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            fields = line.split()
            ref, lemma = fields[0], nfc(fields[-1])
            chapter, verse = int(ref[2:4]), int(ref[4:6])
            occurrences.setdefault(lemma, []).append((book, chapter, verse))
            if book == "Mt":
                matthew.setdefault((chapter, verse), []).append(lemma)
    return occurrences, matthew


def concordance():
    return _concordance(config.SOURCE / "nt")


def missing_lemmas():
    """(Matthew lemmas with no Dodson entry, number of Matthew lemmas)."""
    _, matthew = concordance()
    lemmas = dict.fromkeys(l for verse in matthew.values() for l in verse)
    return [l for l in lemmas if not dodson_entries(l)], len(lemmas)


def _listed(refs):
    """Unique references with a multiplier, e.g. 'Mt 5:3, 5:10 (×2); Mk 1:15'."""
    counts, books = {}, {}
    for ref in refs:
        counts[ref] = counts.get(ref, 0) + 1
    for (book, chapter, verse), n in counts.items():
        times = f" (×{n})" if n > 1 else ""
        books.setdefault(book, []).append(f"{chapter}:{verse}{times}")
    return "; ".join(f"{book} {', '.join(items)}" for book, items in books.items())


def _concordance_lines(refs, selected):
    total = len(refs)
    if total == 1:
        return [f"New Testament: occurs once in the NT ({_listed(refs)})."]
    if total <= FREQUENT:
        return [f"New Testament ({total} occurrences): {_listed(refs)}"]
    verses = list(dict.fromkeys(r for r in refs if r[0] == "Mt"))
    shown = verses
    note = "all Matthew verses"
    if len(verses) > MATTHEW_CAP:
        # Keep the references nearest the passage, then restore book order.
        positions = [i for i, r in enumerate(verses) if r[1:] in selected]
        near = sorted(range(len(verses)),
                      key=lambda i: min(abs(i - p) for p in positions))[:MATTHEW_CAP]
        shown = [verses[i] for i in sorted(near)]
        note = (f"capped at {MATTHEW_CAP} of {len(verses)} Matthew verses, "
                "those nearest this passage")
    return [f"New Testament: {total} occurrences, too many to list; "
            f"{sum(r[0] == 'Mt' for r in refs)} in Matthew.",
            f"Matthew references ({note}): {_listed(shown)}"]


def passage_aids(refs: list[str]) -> str:
    """Markdown with the Dodson entry and NT concordance of every lemma in the verses."""
    occurrences, matthew = concordance()
    selected = [store.ref_key(ref) for ref in refs]
    lemmas, absent = {}, []
    for ref, key in zip(refs, selected):
        if key in matthew:
            lemmas.update(dict.fromkeys(matthew[key]))
        elif ref in store.ABSENT_REFS:
            absent.append(ref)
        else:
            raise ValueError(f"Matthew has no verse {ref!r}")
    out = ["# Lexicon and concordance", "",
           "Dodson's lexicon (CC0) gives brief glosses, not a full account of usage. "
           "Lemmas and references are from MorphGNT SBLGNT (CC BY-SA 3.0).", ""]
    if absent:
        out += [f"Not in the SBLGNT text (no words): Matthew {', '.join(absent)}.", ""]
    for lemma in lemmas:
        out += [f"## {lemma}", ""]
        entries = dodson_entries(lemma)
        for entry in entries:
            out.append(f"Dodson {entry['strong']}, {entry['full']}: {entry['brief']}. "
                       f"{entry['longer']}")
        if not entries:
            out.append("Dodson: no entry for this lemma.")
        out.append("")
        out += _concordance_lines(occurrences[lemma], set(selected))
        out.append("")
    return "\n".join(out)


def _nt_text(path):
    book = NT_FILE.fullmatch(path.name)[1]
    verses = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        fields = line.split()
        word = "".join(c for c in fields[3] if c not in APPARATUS_MARKS)
        verses.setdefault(f"{int(fields[0][2:4])}:{int(fields[0][4:6])}", []).append(nfc(word))
    return book, verses


def _greek_letters(word):
    """Replace Latin look-alikes if that leaves no Latin letter in the word."""
    mapped = word.translate(HOMOGLYPHS)
    return word if re.search("[A-Za-z]", mapped) else mapped


def _lxx_text(path):
    book = re.sub(r"^\d+\.", "", path.stem)
    verses = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        ref, word = line.split(" ", 1)
        _, chapter, verse = ref.split(".")
        # A separate breathing mark before a capital becomes a combining one.
        word = re.sub("\u1fbf([Α-Ω])", "\\1\u0313", _greek_letters(word))
        verses.setdefault(f"{chapter}:{verse}", []).append(nfc(word))
    return book, verses


def build_reference_texts():
    """Write one verse per line, 'Book ch:v<TAB>words', for each NT and LXX book."""
    written = []
    for folder, pattern, read in (
            (config.SOURCE / "nt", "*-morphgnt.txt", _nt_text),
            (config.SOURCE / "lxx" / "data", "*.txt", _lxx_text)):
        for path in sorted(folder.glob(pattern)):
            book, verses = read(path)
            target = folder.parent if folder.name == "data" else folder
            target = target / "text" / f"{book}.txt"
            store.write_text(target, "".join(
                f"{book} {ref}\t{' '.join(words)}\n" for ref, words in verses.items()))
            written.append(target)
    return written


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Wrote {len(build_reference_texts())} text files")
    missing, total = missing_lemmas()
    print(f"Matthew lemmas with no Dodson entry: {len(missing)} of {total}")


if __name__ == "__main__":
    main()
