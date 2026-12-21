"""Write translations/matthew/passages.json: the units the pipeline drafts and discusses.

Boundaries were chosen from the SBLGNT Greek (changes of scene and speaker, markers
such as τότε, ἐν ἐκείνῳ τῷ καιρῷ, καὶ ἐγένετο ὅτε ἐτέλεσεν).
"""
import argparse
import re

from pipeline import config, store

SOURCE_TEXT = "sblgnt_Matt.txt"
MIN_VERSES, MAX_VERSES = 8, 20

# Per chapter, the last verse of each passage; each starts where the one before ends.
ENDS = {
    1: (17, 25),
    2: (12, 23),
    3: (17,),
    4: (11, 25),
    5: (16, 26, 37, 48),
    6: (18, 34),
    7: (12, 29),
    8: (17, 34),
    9: (13, 26, 38),
    10: (15, 33, 42),
    11: (19, 30),
    12: (8, 21, 37, 50),
    13: (9, 23, 35, 43, 58),
    14: (12, 21, 36),
    15: (20, 28, 39),
    16: (12, 28),
    17: (13, 27),
    18: (9, 20, 35),
    19: (12, 30),
    20: (16, 34),
    21: (11, 22, 32, 46),
    22: (14, 33, 46),
    23: (12, 28, 39),
    24: (14, 28, 41, 51),
    25: (13, 30, 46),
    26: (16, 30, 46, 56, 75),
    27: (10, 26, 44, 56, 66),
    28: (20,),
}


def build():
    """The passage list in book order."""
    passages = []
    for chapter, ends in ENDS.items():
        first = 1
        for number, last in enumerate(ends, 1):
            passages.append({"id": f"{store.chapter_name(chapter)}-{number:02d}",
                             "first": f"{chapter}:{first}", "last": f"{chapter}:{last}"})
            first = last + 1
    return passages


def book_refs():
    """Every verse reference of Matthew, including those the SBLGNT leaves out."""
    text = (config.SOURCE / SOURCE_TEXT).read_text(encoding="utf-8-sig")
    refs = set(re.findall(r"^Matt (\d+:\d+)\t", text, re.MULTILINE))
    return sorted(refs | set(store.ABSENT_REFS), key=store.ref_key)


def validate(passages):
    """Problems with a passage list, as messages; empty when it is sound."""
    problems = []
    covered = []
    numbers = {}
    for passage in passages:
        name = passage["id"]
        chapter, first = store.ref_key(passage["first"])
        last_chapter, last = store.ref_key(passage["last"])
        if last_chapter != chapter:
            problems.append(f"{name}: crosses a chapter")
            continue
        numbers[chapter] = numbers.get(chapter, 0) + 1
        expected = f"{store.chapter_name(chapter)}-{numbers[chapter]:02d}"
        if name != expected:
            problems.append(f"{name}: id should be {expected}")
        size = last - first + 1
        if not MIN_VERSES <= size <= MAX_VERSES:
            problems.append(f"{name}: {size} verses, not {MIN_VERSES} to {MAX_VERSES}")
        covered += store.passage_refs(passage)

    wanted = book_refs()
    known = set(wanted)
    seen = set()
    for ref in covered:
        if ref not in known:
            problems.append(f"{ref}: no such verse")
        elif ref in seen:
            problems.append(f"{ref}: covered more than once")
        seen.add(ref)
    problems += [f"{ref}: not covered" for ref in wanted if ref not in seen]
    if not problems and covered != wanted:
        problems.append("passages are not in book order")
    return problems


def main(argv=None):
    argparse.ArgumentParser(prog="pipeline passages",
                            description="Write passages.json").parse_args(argv)
    passages = build()
    problems = validate(passages)
    if problems:
        print("\n".join(problems))
        return 1
    path = config.TRANSLATION / "passages.json"
    store.write_json(path, {"passages": passages})
    print(f"{len(passages)} passages, {len(book_refs())} verses -> {path}")
    return 0
