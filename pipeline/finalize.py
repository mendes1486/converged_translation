"""Compose and record every final verse; the seven confirm it matches the votes (FR-015, FR-017)."""
import copy
import json
import subprocess
import sys
from collections import Counter
import threading
from concurrent.futures import ThreadPoolExecutor

from pipeline import compare, config, runner, store, workspace

# Decisions about a whole verse (the choice is English text), not a point of meaning.
VERSE_POINTS = ("wording", "confirm")
EDITABLE = ("literal", "rendering", "supplied", "ambiguities", "variants", "notes", "aids",
            "self_check")
ABSENT_NOTE = "Not in the SBLGNT base text, so it is not translated."


# --- shared helpers for the later stages -------------------------------------

def book_refs():
    """Every verse reference of Matthew, including the absent ones."""
    common = store.skill()
    return [f"{c}:{v}" for c, v in sorted(set(common.load_text()) | common.ABSENT)]


def check(sheet):
    store.skill()
    import check_record
    return check_record.check(sheet)


def check_verse(verse):
    return check({"passage": verse["ref"], "verses": [verse]})


def verse_path(passage, pilot=False):
    chapter = store.chapter_name(store.chapter_of(passage))
    return store.data_root(pilot) / "verses" / chapter / f"{passage['id']}.json"


def chapter_file(folder, chapter, pilot=False):
    return store.data_root(pilot) / folder / f"{store.chapter_name(chapter)}.json"


def chapter_entries(folder, chapter, pilot=False):
    return (store.read_json(chapter_file(folder, chapter, pilot)) or {}).get("entries", [])


def log_path(pilot):
    return store.data_root(pilot) / "runs.jsonl"


def decided(entry):
    return bool((entry.get("decision") or {}).get("status"))


def is_meaning_point(entry):
    return entry["point"] not in VERSE_POINTS + ("consistency",)


def provisional(entry):
    """The decided choice; for a disputed point without one, the most supported choice."""
    choice = (entry.get("decision") or {}).get("choice")
    if choice:
        return choice
    order = entry.get("choices") or []
    rounds = entry.get("rounds") or []
    votes = Counter(p["choice"] for p in rounds[-1]["positions"]) if rounds else Counter()
    if not votes:
        return order[0] if order else ""
    return max(votes, key=lambda c: (votes[c], -order.index(c) if c in order else -len(order)))


def fixed_rendering(entries):
    """The verse text voted on, or None when the moderator composes it from meaning points."""
    if any(is_meaning_point(e) for e in entries):
        return None
    for point in VERSE_POINTS:
        for entry in entries:
            if entry["point"] == point:
                return provisional(entry) or None
    return None


def points_used(entries):
    return [{"point": e["point"], "choice": provisional(e), "status": e["decision"]["status"]}
            for e in entries if e["point"] != "consistency"]


def missing_decisions(passage, pilot=False):
    """Why the passage cannot be finalized: no comparison, entry or decision."""
    chapter = store.chapter_of(passage)
    compared = {e["ref"]: e for e in chapter_entries("comparison", chapter, pilot)}
    discussion = chapter_entries("discussion", chapter, pilot)
    problems = []
    for ref in store.passage_refs(passage):
        if ref in store.ABSENT_REFS:
            continue
        entries = [e for e in discussion if e["ref"] == ref]
        if ref not in compared:
            problems.append(f"{ref}: no comparison entry")
        if not entries:
            problems.append(f"{ref}: no discussion entry")
        problems += [f"{ref} {e['point']}: no decision" for e in entries if not decided(e)]
        have = {e["point"] for e in entries}
        problems += [f"{ref} {p['id']}: point was not discussed"
                     for p in compared.get(ref, {}).get("points", []) if p["id"] not in have]
    return problems


# --- composing ---------------------------------------------------------------

def skeleton(passage, folder):
    """A fresh worksheet for the passage, built by the skill's worksheet.py."""
    out = folder / "skeleton.json"
    out.unlink(missing_ok=True)
    subprocess.run([sys.executable, str(config.SKILL / "scripts" / "worksheet.py"),
                    store.passage_spec(passage), "moderator", str(out)],
                   check=True, capture_output=True)
    sheet = store.read_json(out)
    out.unlink()
    for verse in sheet["verses"]:
        verse.update(points=[], consistency_changes=[], override=None, flag="")
        if verse["absent_from_base_text"]:
            verse["notes"] = [ABSENT_NOTE]
    return sheet


def merge(blank, answer):
    """Copy only the moderator's fields onto the skeleton verse; the sources stay untouched."""
    verse = copy.deepcopy(blank)
    for field in EDITABLE:
        if field in answer:
            verse[field] = answer[field]
    glosses = {t["n"]: t.get("gloss", "") for t in answer.get("trace", [])}
    for token in verse["trace"]:
        token["gloss"] = glosses.get(token["n"], token["gloss"])
    return verse


def section(name, part, **values):
    text = store.prompt(name, **values)
    return text.split(f"=== {part} ===\n", 1)[1].split("\n=== ", 1)[0]


def put_json(folder, name, data):
    workspace.put(folder, name, json.dumps(data, ensure_ascii=False, indent=1))


def put_drafts(folder, passage, pilot):
    from pipeline import freeze
    for agent, sheet in freeze.load_frozen(passage, pilot).items():
        put_json(folder, f"drafts/{agent}.json", compare.slim(sheet))


def compose(passage, refs, pilot, ask, *, fixed=None, instructions="", label="compose"):
    """One moderator turn writing the records of `refs`. Returns {ref: verse}."""
    fixed = fixed or {}
    folder = workspace.prepare("finalize", "moderator", "moderator", pilot)
    put_drafts(folder, passage, pilot)
    workspace.put_aids(folder, [passage])
    blank = {v["ref"]: v for v in skeleton(passage, folder)["verses"] if v["ref"] in refs}
    discussion = chapter_entries("discussion", store.chapter_of(passage), pilot)
    by_ref = {ref: [e for e in discussion if e["ref"] == ref] for ref in blank}
    decisions = []
    for ref, entries in by_ref.items():
        item = {"ref": ref, "entries": entries,
                "points": [dict(p, use=p["choice"]) for p in points_used(entries)]}
        if ref in fixed:
            item["fixed_rendering"] = fixed[ref]
        decisions.append(item)
    put_json(folder, "worksheet.json", {"passage": store.passage_spec(passage),
                                        "profile": "moderator", "verses": list(blank.values())})
    put_json(folder, "decisions.json", decisions)

    def validate(data):
        answers = {v["ref"]: v for v in data["verses"]}
        problems = []
        for ref, verse in blank.items():
            if ref not in answers:
                problems.append(f"{ref}: verse missing")
                continue
            merged = merge(verse, answers[ref])
            problems += check_verse(merged)
            if ref in fixed and merged["rendering"].strip() != fixed[ref].strip():
                problems.append(f"{ref}: rendering must be exactly the voted text: {fixed[ref]}")
        return problems

    task = section("finalize", "compose", passage=store.passage_spec(passage),
                   refs=", ".join(blank), instructions=instructions)
    prefix = workspace.prefix(folder, [
        *[f"drafts/{agent}.json" for agent in config.AGENTS],
        f"aids/{passage['id']}.md", "worksheet.json", "decisions.json"])
    data = ask(folder, task, "record.json", label=f"{label} {passage['id']}",
               log_path=log_path(pilot), validate=validate, prefix=prefix)
    answers = {v["ref"]: v for v in data["verses"]}
    return {ref: dict(merge(verse, answers[ref]), points=points_used(by_ref[ref]))
            for ref, verse in blank.items()}


def votes_validator(key, wanted, flag, reason):
    """Every wanted item voted on exactly once; a no needs `reason`."""
    def validate(data):
        votes = data["votes"]
        problems = []
        if sorted(v[key] for v in votes) != sorted(wanted):
            problems.append(f"give exactly one vote for each of: {', '.join(wanted)}")
        for vote in votes:
            if not isinstance(vote[flag], bool):
                problems.append(f"{vote[key]}: `{flag}` must be true or false")
            elif not vote[flag] and not str(vote.get(reason, "")).strip():
                problems.append(f"{vote[key]}: a no needs a `{reason}`")
        return problems
    return validate


def poll(turn):
    """Run `turn(agent)` for all seven in parallel. A failed turn raises; it is never a vote."""
    stopped = threading.Event()

    def guarded(agent):
        if stopped.is_set():  # after a usage-limit stop no other turn starts
            raise runner.UsageLimitReached("another turn hit the usage limit")
        try:
            return turn(agent)
        except runner.UsageLimitReached:
            stopped.set()
            raise

    with ThreadPoolExecutor(config.MAX_PARALLEL) as pool:
        return dict(zip(config.AGENTS, pool.map(guarded, config.AGENTS)))


def confirm(passage, verses, pilot, ask):
    """{ref: {agent: problem-or-None}} from the seven translators."""
    refs = list(verses)
    discussion = chapter_entries("discussion", store.chapter_of(passage), pilot)

    def turn(agent):
        folder = workspace.prepare("finalize", agent, "translator", pilot)
        put_drafts(folder, passage, pilot)
        workspace.put_aids(folder, [passage])
        put_json(folder, "record.json", {"verses": list(verses.values())})
        put_json(folder, "decisions.json", [e for e in discussion if e["ref"] in refs])
        prefix = workspace.prefix(folder, [
            *[f"drafts/{a}.json" for a in config.AGENTS],
            f"aids/{passage['id']}.md", "record.json", "decisions.json", "profile.md"])
        return ask(folder, section("finalize", "confirm", refs=", ".join(refs)), "votes.json",
                   label=f"confirm {passage['id']} {agent}", log_path=log_path(pilot),
                   validate=votes_validator("ref", refs, "confirms", "problem"), prefix=prefix)

    result = {ref: {} for ref in refs}
    for agent, data in poll(turn).items():
        for vote in data["votes"]:
            result[vote["ref"]][agent] = None if vote["confirms"] else vote["problem"]
    return result


def finalize_passage(passage, pilot=False, ask=runner.ask_json, refs=None):
    """Write the passage's verse records; `refs` recomposes only those in an existing file."""
    problems = missing_decisions(passage, pilot)
    if problems:
        raise ValueError("; ".join(problems[:10]))
    path = verse_path(passage, pilot)
    sheet = store.read_json(path)
    if sheet is None:
        folder = workspace.prepare("finalize", "moderator", "moderator", pilot)
        sheet, refs = skeleton(passage, folder), None
    records = {v["ref"]: v for v in sheet["verses"]}
    todo = [r for r, v in records.items()
            if not v["absent_from_base_text"] and (refs is None or r in refs)]
    if todo:
        discussion = chapter_entries("discussion", store.chapter_of(passage), pilot)
        fixed = {}
        for ref in todo:
            entries = [e for e in discussion if e["ref"] == ref]
            text = fixed_rendering(entries)
            # A later consistency vote supersedes the wording vote, unless the debate was reopened.
            changes = records[ref].get("consistency_changes")
            if text and changes and not any("reopened" in e for e in entries):
                text = changes[-1]["to"]
            if text:
                fixed[ref] = text
        kept = {r: records[r]["consistency_changes"] for r in todo
                if records[r].get("consistency_changes")}
        instructions = ("Keep these voted consistency changes:\n"
                        + json.dumps(kept, ensure_ascii=False)) if kept else ""
        verses = compose(passage, todo, pilot, ask, fixed=fixed, instructions=instructions)
        votes = confirm(passage, verses, pilot, ask)

        def confirmed(ref):
            return sum(p is None for p in votes[ref].values()) >= config.MAJORITY

        attempts = dict.fromkeys(todo, 1)
        failed = [r for r in todo if not confirmed(r)]
        if failed:
            found = {r: [p for p in votes[r].values() if p] for r in failed}
            note = ("The translators did not confirm these verses. Problems they found: "
                    + json.dumps(found, ensure_ascii=False))
            again = compose(passage, failed, pilot, ask, fixed=fixed, label="recompose",
                            instructions=f"{instructions}\n{note}".strip())
            verses.update(again)
            votes.update(confirm(passage, again, pilot, ask))
            attempts.update(dict.fromkeys(failed, 2))
        for ref, verse in verses.items():
            verse["consistency_changes"] = records[ref].get("consistency_changes", [])
            verse["confirmation"] = {
                "supporters": [a for a, p in votes[ref].items() if p is None],
                "dissenters": {a: p for a, p in votes[ref].items() if p is not None},
                "compositions": attempts[ref]}
            if not confirmed(ref):
                verse["flag"] = (f"Not confirmed by {config.MAJORITY} of {len(config.AGENTS)} "
                                 "after a second composition.")
            records[ref] = verse
    sheet["verses"] = list(records.values())
    problems = check(sheet)
    if problems:
        raise ValueError("; ".join(problems[:10]))
    store.write_json(path, sheet)
    return sheet


def main(argv=None, ask=None):
    args = store.parser(__doc__).parse_args(argv)
    status = 0
    for passage in store.select_passages(args.selectors):
        if verse_path(passage, args.pilot).exists():
            continue
        try:
            sheet = finalize_passage(passage, args.pilot, ask or runner.ask_json)
        except (ValueError, FileNotFoundError, RuntimeError) as error:
            print(f"{passage['id']}: not finalized: {error}")
            status = 1
            continue
        flagged = [v["ref"] for v in sheet["verses"] if v["flag"]]
        print(f"{passage['id']}: finalized; flagged for sign-off: {', '.join(flagged) or 'none'}")
    return status
