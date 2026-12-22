"""An AI reviewer that drafted nothing checks every final verse (FR-011)."""
from pipeline import config, finalize, runner, store, workspace


def base_rendering(verse):
    """The text before any sign-off was applied, which is what the reviewer saw."""
    original = (verse.get("signoff") or {}).get("original")
    return original["rendering"] if original else verse["rendering"]


def current(entry, verse):
    """True when the review is of the text the verse has now, signed off or not."""
    return entry is not None and entry.get("rendering") == verse["rendering"]


def before_signoff(old, verse):
    """The review of the text before sign-off, kept when a signed text is reviewed."""
    if old and old.get("rendering") == base_rendering(verse):
        return {k: old[k] for k in ("result", "concern", "rendering")}
    return (old or {}).get("before_signoff", {})


def reopen_debate(ref, point, concern, pilot, ask):
    """False if the point cannot be reopened; debate.reopen updates discussion/chNN.json."""
    from pipeline import debate
    return debate.reopen(ref, point, concern, pilot=pilot, ask=ask)


def ask_reviewer(passage, verses, pilot, ask):
    """{ref: entry} for the given verse records."""
    refs = [v["ref"] for v in verses]
    folder = workspace.prepare("review", "reviewer", "reviewer", pilot)
    discussion = finalize.chapter_entries("discussion", store.chapter_of(passage), pilot)
    workspace.put_aids(folder, [passage])
    finalize.put_json(folder, "records.json", {"verses": verses})
    finalize.put_json(folder, "decisions.json", [e for e in discussion if e["ref"] in refs])

    def validate(data):
        answers = data["verses"]
        problems = []
        if sorted(a["ref"] for a in answers) != sorted(refs):
            problems.append(f"give exactly one result for each of: {', '.join(refs)}")
        for a in answers:
            if a["result"] not in ("ok", "flag"):
                problems.append(f"{a['ref']}: result must be ok or flag")
            elif a["result"] == "flag" and not str(a.get("concern", "")).strip():
                problems.append(f"{a['ref']}: a flag needs a concern")
            if not isinstance(a.get("new_argument"), bool):
                problems.append(f"{a['ref']}: new_argument must be true or false")
        return problems

    data = ask(folder, store.prompt("review", refs=", ".join(refs)), "review.json",
               label=f"review {passage['id']}", log_path=finalize.log_path(pilot),
               validate=validate,
               prefix=workspace.prefix(folder, [f"aids/{passage['id']}.md", "records.json",
                                                "decisions.json"]))
    by_ref = {v["ref"]: v for v in verses}
    return {a["ref"]: {"ref": a["ref"], "result": a["result"], "concern": a.get("concern", ""),
                       "new_argument": a["result"] == "flag" and a["new_argument"],
                       "point": a.get("point", ""), "reopened": False,
                       "reviewer": f"reviewer agent ({config.MODEL})",
                       "rendering": by_ref[a["ref"]]["rendering"]}
            for a in data["verses"]}


def save(chapter, entries, pilot):
    ordered = sorted(entries.values(), key=lambda e: store.ref_key(e["ref"]))
    store.write_json(finalize.chapter_file("review", chapter, pilot),
                     {"chapter": chapter, "entries": ordered})


def verses_of(passage, pilot):
    sheet = store.read_json(finalize.verse_path(passage, pilot))
    if sheet is None:
        raise ValueError("no verse record: run finalize first")
    return {v["ref"]: v for v in sheet["verses"]}


def reopen_point(entry, pilot):
    """The point the concern bears on, else the verse's first point; None if it has none."""
    chapter = store.ref_key(entry["ref"])[0]
    points = [e["point"] for e in finalize.chapter_entries("discussion", chapter, pilot)
              if e["ref"] == entry["ref"] and e["point"] != "consistency"]
    if entry["point"] in points:
        return entry["point"]
    return points[0] if points else None


def review_passage(passage, pilot=False, ask=runner.ask_json):
    chapter = store.chapter_of(passage)
    entries = {e["ref"]: e for e in finalize.chapter_entries("review", chapter, pilot)}
    verses = verses_of(passage, pilot)
    todo = [v for ref, v in verses.items() if not current(entries.get(ref), v)]
    if todo:
        fresh = ask_reviewer(passage, todo, pilot, ask)
        for ref, entry in fresh.items():
            # A verse goes back to debate only once, however often it is reviewed.
            entry["reopened"] = entries.get(ref, {}).get("reopened", False)
            if verses[ref]["rendering"] != base_rendering(verses[ref]):
                entry["before_signoff"] = before_signoff(entries.get(ref), verses[ref])
        entries.update(fresh)
        save(chapter, entries, pilot)
    for ref in verses:
        entry = entries[ref]
        # A signed verse is never debated again: its flags go back to the maintainer.
        if verses[ref].get("signoff") or not (
                entry["result"] == "flag" and entry["new_argument"] and not entry["reopened"]):
            continue
        point = reopen_point(entry, pilot)
        if point is None:
            continue
        if not entry.get("debated"):
            if reopen_debate(ref, point, entry["concern"], pilot, ask) is False:
                entry["reopened"] = True
                save(chapter, entries, pilot)
                continue
            entry["debated"] = True
            save(chapter, entries, pilot)
        finalize.finalize_passage(passage, pilot, ask, refs=[ref])
        verses = verses_of(passage, pilot)
        entries[ref] = dict(ask_reviewer(passage, [verses[ref]], pilot, ask)[ref],
                            reopened=True, first_concern=entry["concern"])
        save(chapter, entries, pilot)
    return [entries[ref] for ref in verses]


def main(argv=None, ask=None):
    args = store.parser(__doc__).parse_args(argv)
    status = 0
    for passage in store.select_passages(args.selectors):
        if args.pilot and not args.selectors and not finalize.verse_path(passage, True).exists():
            continue
        try:
            entries = review_passage(passage, args.pilot, ask or runner.ask_json)
        except (ValueError, FileNotFoundError, RuntimeError) as error:
            print(f"{passage['id']}: review not finished: {error}")
            status = 1
            continue
        flagged = [e["ref"] for e in entries if e["result"] == "flag"]
        print(f"{passage['id']}: reviewed; flagged: {', '.join(flagged) or 'none'}")
    return status
