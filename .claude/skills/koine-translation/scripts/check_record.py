"""Check that a filled worksheet is complete and consistent with the sources.

Usage: python check_record.py FILLED.json
Exit status 0 means the mechanical checks pass. It says nothing about accuracy.
"""
import json
import re
import sys

from common import ABSENT, MARKS, load_tags, load_text, verse_range


def check(sheet):
    text, tags = load_text(), load_tags()
    problems = []
    records = {v["ref"]: v for v in sheet["verses"]}
    for k in verse_range(sheet["passage"]):
        ref = f"{k[0]}:{k[1]}"
        v = records.get(ref)
        if v is None:
            problems.append(f"{ref}: verse missing")
            continue
        add = lambda message: problems.append(f"{ref}: {message}")
        if k in ABSENT:
            if not v["notes"]:
                add("absent from base text and has no note")
            if v["rendering"].strip():
                add("absent from base text but has a rendering")
            continue
        if v["greek"] != text[k]:
            add("Greek differs from the source file")
        expected = [(t["surface"], t["lemma"], t["morph"]) for t in tags[k]]
        if [(t["surface"], t["lemma"], t["morph"]) for t in v["trace"]] != expected:
            add("trace rows differ from the tagged data (raise a doubt in notes, do not edit tags)")
        empty = [str(t["n"]) for t in v["trace"] if not t["gloss"].strip()]
        if empty:
            add(f"tokens without a gloss: {', '.join(empty)}")
        for field in ("literal", "rendering", "self_check"):
            if not v[field].strip():
                add(f"empty {field}")
        marked = sorted(re.findall(r"\[([^\]]+)\]", v["rendering"]))
        listed = sorted(s.get("text", "") for s in v["supplied"])
        if marked != listed:
            add(f"bracketed words {marked} do not match the supplied list {listed}")
        if any(not s.get("reason", "").strip() for s in v["supplied"]):
            add("supplied word without a reason")
        for a in v["ambiguities"]:
            if len(a.get("options", [])) < 2 or not all(a.get(f) for f in ("words", "choice", "reason")):
                add("ambiguity needs words, two or more options, a choice, and a reason")
        if any(c in MARKS for c in v["greek"]) and not v["variants"]:
            add("text has an apparatus marker but no variant is recorded")
        if any(c in MARKS for c in v["rendering"]):
            add("apparatus marker left in the rendering")
    return problems


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as handle:
        found = check(json.load(handle))
    print("\n".join(found) if found else "All mechanical checks pass.")
    sys.exit(1 if found else 0)
