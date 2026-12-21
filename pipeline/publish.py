"""Write the published files, or refuse and say what is missing (FR-012, FR-013, FR-019)."""
import hashlib
import re

from pipeline import config, consistency, finalize, review, signoff, store
from pipeline.signoff import flat

SBLGNT = ("Greek text: The Greek New Testament: SBL Edition, ed. Michael W. Holmes. Copyright 2010 "
          "Society of Biblical Literature and Logos Bible Software. Licensed CC BY 4.0 "
          "(https://creativecommons.org/licenses/by/4.0/).")
MORPHGNT = ("Lemmas and morphology: MorphGNT SBLGNT (https://github.com/morphgnt/sblgnt), licensed "
            "CC BY-SA 3.0 (https://creativecommons.org/licenses/by-sa/3.0/). Token traces derived "
            "from these tags are shared under CC BY-SA 3.0.")
STAMP = "<!-- notices -->"
END = "<!-- /notices -->"
PILOT = "PILOT REHEARSAL: not for publication."


def licence_line(pilot):
    """The maintainer chooses the licence later. The repository's LICENSE is not it."""
    if pilot:
        return f"{PILOT} No licence applies to it."
    return "Licence of this translation: not yet chosen."


def notices(pilot):
    return [SBLGNT, MORPHGNT, licence_line(pilot)]


def footer(pilot):
    return "\n".join([STAMP, "---", ""] + [f"{n}\n" for n in notices(pilot)] + [END]) + "\n"


def stamp(path, pilot):
    """Add or refresh the notices on a generated report that lives outside final/."""
    text = path.read_text(encoding="utf-8-sig")
    text = re.sub(re.escape(STAMP) + ".*?" + re.escape(END) + "\n?", "", text, flags=re.S)
    store.write_text(path, text.rstrip("\n") + "\n\n" + footer(pilot))


def scope_passages(pilot, selectors):
    passages = store.load_passages()
    if not pilot:
        return passages
    if selectors:
        return store.select_passages(selectors)
    return [p for p in passages if finalize.verse_path(p, True).exists()]


def profile_record(meta, problems):
    """Profiles with versions and checksums, from the drafting metadata and profiles/."""
    hashes = meta.get("profiles") or {}
    found = {}
    for agent in config.AGENTS:
        recorded = hashes.get(agent)
        file = config.PROFILES / f"{agent}.md"
        if not recorded:
            problems.append(f"drafts-meta.json: no profile checksum for {agent}")
        elif not file.exists():
            problems.append(f"profiles/{agent}.md is missing")
        else:
            text = store.profile_text(agent)
            if recorded != hashlib.sha256(text.encode("utf-8")).hexdigest():
                problems.append(f"profiles/{agent}.md changed since drafting")
            version = re.search(r"(?im)^\W*version\W+([\w.\-]+)", text)
            if not version:
                problems.append(f"profiles/{agent}.md has no version")
            found[agent] = {"version": version[1] if version else "", "sha256": recorded}
    return found


def drafting(meta):
    return meta.get("model"), meta.get("dates") or meta.get("date")


def verse_problems(verse, discussion):
    """The record must match the decisions (data-model: Final verse)."""
    ref = verse["ref"]
    used = {p["point"]: p for p in verse.get("points", [])}
    signed = (verse.get("signoff") or {}).get("answers", {})
    problems = []
    for entry in discussion:
        if entry["ref"] != ref or entry["point"] == "consistency" or not finalize.decided(entry):
            continue
        point = used.get(entry["point"])
        if (not point or point["status"] != entry["decision"]["status"] or (
                entry["point"] not in signed and point["choice"] != finalize.provisional(entry))):
            problems.append(f"{ref} {entry['point']}: record does not match the decision")
        if not str(entry["decision"].get("rationale", "")).strip():
            problems.append(f"{ref} {entry['point']}: decision has no rationale")
    return problems


def collect(passages, pilot):
    """Everything publish needs, plus the list of what is missing."""
    problems, chapters = [], {}
    if not pilot:
        covered = {r for p in passages for r in store.passage_refs(p)}
        lost = [r for r in finalize.book_refs() if r not in covered]
        if lost:
            problems.append(f"passages.json does not cover {len(lost)} verses, e.g. {lost[0]}")
    if not passages:
        problems.append("nothing to publish: no verse records")
    root = store.data_root(pilot)
    meta = store.read_json(root / "drafts-meta.json") or {}
    model, date = drafting(meta)
    if not model:
        problems.append("drafts-meta.json: no model id")
    if not date:
        problems.append("drafts-meta.json: no drafting date")
    profiles = profile_record(meta, problems)
    log = store.read_json(consistency.log_file(pilot)) or {}
    if not log.get("complete") or not {p["id"] for p in passages} <= set(log.get("scope", [])):
        problems.append("the consistency pass is not complete")

    for chapter in dict.fromkeys(store.chapter_of(p) for p in passages):
        data = {kind: finalize.chapter_entries(kind, chapter, pilot)
                for kind in ("comparison", "discussion", "review")}
        data["verses"], data["draft_verses"] = [], []
        chapters[chapter] = data
        problems += [f"chapter {chapter}: no {kind}"
                     for kind in ("comparison", "discussion", "review") if not data[kind]]
        complete = True
        for passage in (p for p in passages if store.chapter_of(p) == chapter):
            sheet = store.read_json(finalize.verse_path(passage, pilot))
            if sheet is None:
                problems.append(f"{passage['id']}: no verse record")
                complete = False
                continue
            problems += finalize.check(sheet)
            problems += finalize.missing_decisions(passage, pilot)
            data["verses"] += sheet["verses"]
            try:
                from pipeline import freeze
                drafts = freeze.load_frozen(passage, pilot)
            except RuntimeError as error:
                problems.append(str(error))
            else:
                data["draft_verses"] += [v for d in drafts.values() for v in d["verses"]]
        reviews = {e["ref"]: e for e in data["review"]}
        for verse in data["verses"]:
            if not review.current(reviews.get(verse["ref"]), verse):
                problems.append(f"{verse['ref']}: no review of the current text")
            if not verse["absent_from_base_text"]:
                problems += verse_problems(verse, data["discussion"])
        if complete:
            parsed, verses, _, found = signoff.read(chapter, passages, pilot)
            problems += found
            if not found:
                problems += [f"{ref}: sign-off not applied: run `signoff`"
                             for ref in signoff.unapplied(parsed, verses)]
                data["signed_by"] = parsed["signed_by"]
    return chapters, meta, profiles, problems


def anchor(ref):
    return "m" + ref.replace(":", "-")


def cell(text):
    return flat(text).replace("|", "\\|")


def disputed(verse):
    return any(p["status"] == "disputed" for p in verse.get("points", []))


def footnotes(verse, entries):
    notes = []
    answers = (verse.get("signoff") or {}).get("answers", {})
    for entry in entries:
        if entry["decision"]["status"] != "disputed":
            continue
        chosen = next((p["choice"] for p in verse["points"] if p["point"] == entry["point"]), "")
        others = [c for c in signoff.options(entry) if c != flat(chosen)]
        notes.append(f"Disputed (no majority). {entry.get('question', '')} Read here: {chosen}. "
                     f"Other renderings: {'; '.join(others) or 'none'}. Reason for the choice at "
                     f"sign-off: {answers.get(entry['point'], {}).get('Reason', '')}")
    if verse.get("override"):
        notes.append("Overruled at sign-off. The agreed rendering was: "
                     f"{verse['override']['agreed_rendering']} "
                     f"Reason: {verse['override']['reason']}")
    for variant in verse["variants"]:
        notes.append(f"Variant, {variant.get('unit', '')}: {variant.get('note', '')}")
    for a in verse["ambiguities"]:
        notes.append(f"Ambiguity, {a['words']}: {' / '.join(map(str, a['options']))}. "
                     f"Chosen: {a['choice']}. {a['reason']}")
    for note in verse["notes"]:
        notes.append(note if isinstance(note, str) else " ".join(map(str, note.values())))
    notes += [f"Supplied [{s['text']}]: {s['reason']}" for s in verse["supplied"]]
    return [flat(n) for n in notes]


def differs(ref, chapter):
    return any(e["ref"] == ref and e["label"] in ("wording", "meaning")
               for e in chapter["comparison"])


def heading(title, pilot):
    return [f"# {title}", ""] + ([f"**{PILOT}**", ""] if pilot else [])


def aids_consulted(chapters):
    """Constitution I: every aid consulted is named in the translation notes."""
    named = [flat(aid) for chapter in chapters.values()
             for verse in chapter["verses"] + chapter["draft_verses"] for aid in verse.get("aids", [])]
    return ["## Aids consulted", "",
            "Supplied to the agents: the SBLGNT apparatus, MorphGNT tags, Dodson's Greek lexicon "
            "(CC0), a New Testament concordance, and the New Testament and Swete Septuagint Greek "
            "texts.", "", *(f"- {aid}" for aid in sorted(set(named))), ""]


def reading_text(chapters, pilot):
    lines = heading("The Gospel According to Matthew", pilot)
    lines += ["Words in [brackets] are supplied for English and are not in the Greek.", ""]
    notes = []
    for number, chapter in chapters.items():
        lines += [f"## Chapter {number}", ""]
        for verse in chapter["verses"]:
            ref = verse["ref"]
            entries = [e for e in chapter["discussion"]
                       if e["ref"] == ref and e["point"] != "consistency"]
            text = verse["rendering"].strip() or "*(not in the base text)*"
            if disputed(verse):
                text += " **(disputed)**"
            for i, note in enumerate(footnotes(verse, entries), 1):
                mark = f"[^{anchor(ref)}-{i}]"
                text += mark
                notes.append(f"{mark}: {ref}. {note}")
            if differs(ref, chapter) or disputed(verse) or verse.get("override"):
                link = f"discussion/{store.chapter_name(number)}.md#{anchor(ref)}"
                text += f" ([discussion]({link}))"
            lines += [f"**{ref}** {text}", ""]
    return "\n".join(lines + aids_consulted(chapters) + notes + ["", footer(pilot)])


def comparison_report(chapters, pilot):
    lines = heading("Comparison report: Matthew", pilot)
    lines += ["Every verse where the translators' drafts differ, side by side.", ""]
    for chapter in chapters.values():
        for entry in chapter["comparison"]:
            if entry["label"] not in ("wording", "meaning"):
                continue
            lines += [f"## {entry['ref']} ({entry['label']})", "",
                      flat(entry.get("difference", "")), "",
                      "| Translator | Rendering |", "|---|---|"]
            lines += [f"| {a} | {cell(t)} |" for a, t in entry["renderings"].items()]
            lines.append("")
    return "\n".join(lines + [footer(pilot)])


def entry_lines(entry):
    decision = entry["decision"]
    lines = [f"### {entry['point']}: {flat(entry.get('question', ''))}", ""]
    for turn in entry.get("rounds") or []:
        lines += [f"Round {turn['n']}", ""]
        for p in turn["positions"]:
            change = f" Changed: {p.get('change_reason', '')}" if p.get("changed") else ""
            lines.append(flat(f"- {p['agent']}: {p['choice']}. {p.get('argument', '')} "
                              f"Greek evidence: {p.get('evidence', '')} "
                              f"Profile assumption: {p.get('assumption', '')}{change}"))
        if turn.get("moderator_note"):
            lines.append(f"- Moderator: {flat(turn['moderator_note'])}")
        lines.append("")
    return lines + [
        f"Decision ({decision['status']}): {flat(finalize.provisional(entry))}", "",
        f"Rationale: {flat(decision.get('rationale', ''))}", "",
        f"Supporters: {', '.join(decision.get('supporters') or []) or 'none'}. "
        f"Dissenters: {', '.join(decision.get('dissenters') or []) or 'none'}.", ""]


def discussion_record(number, chapter, pilot):
    lines = heading(f"Discussion Record: Matthew {number}", pilot)
    reviews = {e["ref"]: e for e in chapter["review"]}
    compared = {e["ref"]: e for e in chapter["comparison"]}
    for verse in chapter["verses"]:
        ref = verse["ref"]
        lines += [f'<a id="{anchor(ref)}"></a>', "", f"## {ref}", ""]
        if verse["absent_from_base_text"]:
            lines += [finalize.ABSENT_NOTE, ""]
            continue
        lines += [f"Final text: {verse['rendering']}", ""]
        renderings = compared.get(ref, {}).get("renderings", {})
        lines += [f"- {a}: {flat(t)}" for a, t in renderings.items()] + [""]
        for entry in chapter["discussion"]:
            if entry["ref"] == ref:
                lines += entry_lines(entry)
        for key, answer in (verse.get("signoff") or {}).get("answers", {}).items():
            chosen = answer.get("picked") or answer.get("Text") or answer.get("Choice")
            lines += [flat(f"Sign-off ({key}) by {verse['signoff']['by']}: {chosen}. "
                           f"Reason: {answer['Reason']}"), ""]
        for seen in (reviews[ref].get("before_signoff"), reviews[ref]):
            if seen and seen.get("result") == "flag":
                lines += [f"Reviewer's concern: {flat(seen['concern'])}", ""]
    return "\n".join(lines + [footer(pilot)])


def publish(passages, pilot=False):
    """Returns the problems; writes nothing unless there are none."""
    try:
        chapters, meta, profiles, problems = collect(passages, pilot)
    except (ValueError, KeyError, TypeError) as error:
        return [f"incomplete or malformed data: {error!r}"]
    if problems:
        return problems
    root = store.data_root(pilot)
    final = root / "final"
    store.write_text(final / "matthew.md", reading_text(chapters, pilot))
    store.write_text(final / "comparison-report.md", comparison_report(chapters, pilot))
    for number, chapter in chapters.items():
        name = store.chapter_name(number)
        store.write_text(final / "discussion" / f"{name}.md",
                         discussion_record(number, chapter, pilot))
        store.write_json(final / "traces" / f"{name}.json", {
            "notices": notices(pilot), "chapter": number,
            "verses": [{k: v[k] for k in ("ref", "greek", "rendering", "literal", "trace")}
                       for v in chapter["verses"]]})
    for folder in ("comparison", "discussion"):
        for report in (root / folder).glob("*.md"):
            stamp(report, pilot)
    model, date = drafting(meta)
    source = config.SOURCE / "sblgnt_Matt.txt"
    store.write_json(root / "provenance.json", {
        "book": "Matthew", "pilot": pilot, "notices": notices(pilot),
        "profiles": profiles, "model": model,
        "model_note": "Translators, moderator and reviewer all run on the same model.",
        "base_text": {"edition": "SBLGNT", "file": "source/sblgnt_Matt.txt",
                      "sha256": hashlib.sha256(source.read_bytes()).hexdigest()},
        "drafting_date": date,
        "reviewers": {
            "ai": sorted({e.get("reviewer") or f"reviewer agent ({config.MODEL})"
                          for c in chapters.values() for e in c["review"]}),
            "human": sorted({c["signed_by"] for c in chapters.values()})}})
    return []


def main(argv=None):
    args = store.parser(__doc__).parse_args(argv)
    if args.selectors and not args.pilot:
        print("publish: only the whole book can be published; selectors need --pilot")
        return 2
    problems = publish(scope_passages(args.pilot, args.selectors), args.pilot)
    if problems:
        print(f"publish refused: {len(problems)} problems")
        for problem in problems[:60]:
            print(f"  {problem}")
        return 1
    print(f"published to {store.data_root(args.pilot) / 'final'}")
    return 0
