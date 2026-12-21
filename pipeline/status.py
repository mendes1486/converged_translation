"""Where every verse stands, chapter by chapter."""
from collections import Counter

from pipeline import config, consistency, finalize, review, signoff, store

STATES = ("not started", "drafted", "frozen", "compared", "discussed", "finalized",
          "consistency checked", "reviewed", "signed off", "published")


def chapter_states(chapter, passages, pilot=False):
    """{ref: (state, disputed, flagged)} for the chapter's references."""
    root = store.data_root(pilot)
    name = store.chapter_name(chapter)
    manifest = (root / "drafts" / "manifest.json").exists()
    compared = {e["ref"] for e in finalize.chapter_entries("comparison", chapter, pilot)}
    discussion = finalize.chapter_entries("discussion", chapter, pilot)
    reviews = {e["ref"]: e for e in finalize.chapter_entries("review", chapter, pilot)}
    log = store.read_json(consistency.log_file(pilot)) or {}
    traces = store.read_json(root / "final" / "traces" / f"{name}.json") or {}
    published = {v["ref"] for v in traces.get("verses", [])}
    signed = signoff.path(chapter, pilot)
    parsed = signoff.parse(signed.read_text(encoding="utf-8-sig")) if signed.exists() else None
    result = {}
    for passage in passages:
        sheet = store.read_json(finalize.verse_path(passage, pilot)) or {"verses": []}
        verses = {v["ref"]: v for v in sheet["verses"]}
        drafts = sum((root / "drafts" / a / name / f"{passage['id']}.json").exists()
                     for a in config.AGENTS)
        for ref in store.passage_refs(passage):
            entries = [e for e in discussion if e["ref"] == ref]
            verse = verses.get(ref)
            state = "not started"
            if drafts:
                state = "frozen" if drafts == len(config.AGENTS) and manifest else "drafted"
            if ref in compared:
                state = "compared"
            if entries and all(map(finalize.decided, entries)):
                state = "discussed"
            is_disputed = any((e.get("decision") or {}).get("status") == "disputed"
                              for e in entries)
            flagged = bool(verse and (verse.get("flag")
                                      or reviews.get(ref, {}).get("result") == "flag"))
            if verse:
                state = "finalized"
                if log.get("complete") and passage["id"] in log.get("scope", []):
                    state = "consistency checked"
                if review.current(reviews.get(ref), verse):
                    state = "reviewed"
                    keys = {k for r, k in parsed["blocks"] if r == ref} if parsed else set()
                    if (keys and parsed["signed_by"]
                            and set((verse.get("signoff") or {}).get("answers", {})) == keys):
                        state = "signed off"
                    if ref in published:
                        state = "published"
            result[ref] = (state, is_disputed, flagged)
    return result


def main(argv=None):
    args = store.parser(__doc__).parse_args(argv)
    passages = store.select_passages(args.selectors)
    total, disputed, flagged = Counter(), 0, 0
    for chapter in dict.fromkeys(store.chapter_of(p) for p in passages):
        states = chapter_states(
            chapter, [p for p in passages if store.chapter_of(p) == chapter], args.pilot)
        counts = Counter(s for s, _, _ in states.values())
        total += counts
        d = sum(x for _, x, _ in states.values())
        f = sum(x for _, _, x in states.values())
        disputed, flagged = disputed + d, flagged + f
        summary = ", ".join(f"{s} {counts[s]}" for s in STATES if counts[s])
        print(f"chapter {chapter:2d}: {summary}; disputed {d}, flagged {f}")
    summary = ", ".join(f"{s} {total[s]}" for s in STATES if total[s])
    print(f"total {sum(total.values())} verses: {summary}; disputed {disputed}, flagged {flagged}")
    return 0
