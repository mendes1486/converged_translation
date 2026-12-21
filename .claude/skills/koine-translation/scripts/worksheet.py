"""Build a pericope worksheet (JSON) from the source files.

Usage: python worksheet.py 5:1-12 PROFILE_ID OUTPUT.json
       python worksheet.py --verify          (check tags against text, whole book)
"""
import json
import sys
from collections import Counter

from common import (ABSENT, bare, load_apparatus, load_tags, load_text,
                    text_words, verse_range)


def mismatches(text, tags, keys):
    bad = []
    for k in keys:
        if k in ABSENT:
            continue
        if text_words(text[k]) != [bare(t["surface"]) for t in tags.get(k, [])]:
            bad.append(f"{k[0]}:{k[1]}")
    return bad


def main():
    text, tags, app = load_text(), load_tags(), load_apparatus()
    if sys.argv[1:] == ["--verify"]:
        bad = mismatches(text, tags, sorted(text))
        print(f"{len(text)} verses checked; {len(bad)} where tags and text differ: {bad}")
        return
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    spec, profile, out = sys.argv[1:]
    keys = verse_range(spec)
    counts = Counter(t["lemma"] for tokens in tags.values() for t in tokens)
    bad = mismatches(text, tags, keys)
    verses = []
    for k in keys:
        trace = [dict(t, n=i, matthew_count=counts[t["lemma"]], gloss="")
                 for i, t in enumerate(tags.get(k, []), 1)]
        verses.append({
            "ref": f"{k[0]}:{k[1]}",
            "greek": text.get(k, ""),
            "absent_from_base_text": k in ABSENT,
            "apparatus": app.get(k, []),
            "trace": trace,
            "literal": "",
            "rendering": "",
            "supplied": [],
            "ambiguities": [],
            "variants": [],
            "notes": [],
            "aids": [],
            "self_check": "",
        })
    sheet = {"passage": spec, "profile": profile, "tag_mismatches": bad, "verses": verses}
    with open(out, "x", encoding="utf-8") as handle:
        json.dump(sheet, handle, ensure_ascii=False, indent=1)
    print(f"Wrote {out}: {len(verses)} verses; tag mismatches: {bad or 'none'}")


if __name__ == "__main__":
    main()
