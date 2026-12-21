"""Whole-book consistency of repeated words, names and formulas, changed only by vote (FR-018)."""
import copy
import unicodedata

from pipeline import config, finalize, render_discussion, runner, store, workspace

CONTENT = ("noun", "adjective", "verb", "adverb")
FORMULA_LENGTH = 4
BATCH = 30


def log_file(pilot=False):
    return store.data_root(pilot) / "consistency.json"


def normal(gloss):
    return " ".join(unicodedata.normalize("NFC", gloss).lower().split()).strip(".,;:!?\"' ")


def candidates(verses):
    """Lemmas, names and repeated formulas whose tokens are glossed differently."""
    lemmas, grams = {}, {}
    for verse in verses:
        tokens = verse["trace"]
        for token in tokens:
            if token["morph"].split()[0] in CONTENT:
                lemmas.setdefault(token["lemma"], {}).setdefault(
                    normal(token["gloss"]), []).append(verse["ref"])
        for i in range(len(tokens) - FORMULA_LENGTH + 1):
            window = tokens[i:i + FORMULA_LENGTH]
            grams.setdefault(" ".join(t["lemma"] for t in window), []).append(
                (verse["ref"], " / ".join(normal(t["gloss"]) for t in window)))
    found = [{"id": f"lemma:{lemma}", "glosses": glosses}
             for lemma, glosses in lemmas.items() if len(glosses) > 1]
    seen = set()
    for formula, uses in grams.items():
        refs = tuple(dict.fromkeys(ref for ref, _ in uses))
        glosses = {}
        for ref, gloss in uses:
            glosses.setdefault(gloss, []).append(ref)
        if len(refs) > 1 and len(glosses) > 1 and refs not in seen:
            seen.add(refs)
            found.append({"id": f"formula:{formula}", "glosses": glosses})
    return found


def load_records(passages, pilot):
    sheets = {}
    for passage in passages:
        sheet = store.read_json(finalize.verse_path(passage, pilot))
        if sheet is None:
            raise ValueError(f"{passage['id']} has no verse record: run finalize first")
        sheets[passage["id"]] = sheet
    return sheets


def index(sheets):
    """{ref: (passage id, verse)} for every translated verse."""
    return {v["ref"]: (pid, v) for pid, s in sheets.items() for v in s["verses"]
            if not v["absent_from_base_text"]}


def changed(verse, change):
    new = copy.deepcopy(verse)
    new["rendering"] = change["rendering"]
    new["supplied"] = change.get("supplied", [])
    glosses = change.get("glosses") or {}
    for token in new["trace"]:
        token["gloss"] = glosses.get(str(token["n"]), token["gloss"])
    return new


def aid_passages(refs):
    """The passages holding any of the references."""
    wanted = set(refs)
    return [p for p in store.load_passages() if wanted & set(store.passage_refs(p))]


def propose(batch, records, pilot, ask, number):
    folder = workspace.prepare("consistency", "moderator", "moderator", pilot)
    finalize.put_json(folder, "candidates.json", batch)
    workspace.put(folder, "book.txt",
                  "".join(f"{ref}\t{v['rendering']}\n" for ref, (_, v) in records.items()))
    workspace.put_aids(folder, aid_passages(
        ref for c in batch for uses in c["glosses"].values() for ref in uses))
    by_passage = {}
    for pid, verse in records.values():
        by_passage.setdefault(pid, []).append(verse)
    for pid, verses in by_passage.items():
        finalize.put_json(folder, f"records/{pid}.json", {"verses": verses})

    def validate(data):
        ids = {c["id"] for c in batch}
        problems, used = [], set()
        for p in data["proposals"]:
            if p["candidate"] not in ids:
                problems.append(f"unknown candidate {p['candidate']}")
            if not p.get("subject", "").strip() or not p.get("reason", "").strip():
                problems.append(f"{p['candidate']}: subject and reason are required")
            if not p["verses"]:
                problems.append(f"{p['candidate']}: no verses")
            for change in p["verses"]:
                ref = change["ref"]
                if ref not in records:
                    problems.append(f"{ref}: not a translated verse in scope")
                elif records[ref][1].get("signoff"):
                    problems.append(f"{ref}: signed off by the maintainer; leave it")
                elif ref in used:
                    problems.append(f"{ref}: appears in more than one proposal")
                else:
                    used.add(ref)
                    problems += finalize.check_verse(changed(records[ref][1], change))
        return problems

    data = ask(folder, finalize.section("consistency", "propose"), "proposals.json",
               label=f"consistency proposals {number}", log_path=finalize.log_path(pilot),
               validate=validate)
    return data["proposals"]


def vote(proposals, records, pilot, ask, number):
    """{proposal id: {agent: (approve, reason)}}."""
    shown = [dict(p, verses=[dict(c, current=records[c["ref"]][1]["rendering"])
                             for c in p["verses"]]) for p in proposals]
    ids = [p["id"] for p in proposals]

    def turn(agent):
        folder = workspace.prepare("consistency", agent, "translator", pilot)
        finalize.put_json(folder, "proposals.json", shown)
        workspace.put_aids(folder, aid_passages(c["ref"] for p in proposals for c in p["verses"]))
        return ask(folder, finalize.section("consistency", "vote"), "votes.json",
                   label=f"consistency vote {number} {agent}", log_path=finalize.log_path(pilot),
                   validate=finalize.votes_validator("id", ids, "approve", "reason"))

    result = {i: {} for i in ids}
    for agent, data in finalize.poll(turn).items():
        for v in data["votes"]:
            result[v["id"]][agent] = (v["approve"], v.get("reason", ""))
    return result


def record_discussion(ref, proposal, old, new, pilot):
    chapter = store.ref_key(ref)[0]
    path = finalize.chapter_file("discussion", chapter, pilot)
    data = store.read_json(path) or {"chapter": chapter, "entries": []}
    data["entries"].append({
        "ref": ref, "point": "consistency", "question": proposal["subject"],
        "choices": [old, new], "rounds": [], "stopped": False,
        "decision": {"status": "agreed", "method": "consistency vote", "choice": new,
                     "supporters": proposal["supporters"], "dissenters": proposal["dissenters"],
                     "rationale": proposal["reason"]}})
    store.write_json(path, data)


def apply(proposal, sheets, records, passages, pilot):
    for change in proposal["verses"]:
        ref = change["ref"]
        pid, verse = records[ref]
        new = changed(verse, change)
        new["consistency_changes"] = verse.get("consistency_changes", []) + [{
            "subject": proposal["subject"], "reason": proposal["reason"],
            "from": verse["rendering"], "to": new["rendering"],
            "supporters": proposal["supporters"], "dissenters": proposal["dissenters"]}]
        sheet = sheets[pid]
        sheet["verses"] = [new if v["ref"] == ref else v for v in sheet["verses"]]
        problems = finalize.check(sheet)
        if problems:
            raise ValueError("; ".join(problems[:10]))
        records[ref] = (pid, new)
        store.write_json(finalize.verse_path(passages[pid], pilot), sheet)
        record_discussion(ref, proposal, verse["rendering"], new["rendering"], pilot)


def run(passages, pilot=False, ask=runner.ask_json):
    """Propose, vote and apply in batches; resumes from consistency.json."""
    sheets = load_records(passages, pilot)
    by_id = {p["id"]: p for p in passages}
    log = store.read_json(log_file(pilot)) or {"scope": [], "done": [], "proposals": []}
    if not set(by_id) <= set(log["scope"]):
        # New passages can introduce new differences, so every candidate is looked at again.
        log.update(scope=sorted(by_id), done=[])
    elif log.get("complete"):
        return log
    log["complete"] = False
    records = index(sheets)
    while True:
        pending = [c for c in candidates([v for _, v in records.values()])
                   if c["id"] not in log["done"]]
        if not pending:
            break
        batch = pending[:BATCH]
        number = len(log["done"]) // BATCH + 1
        proposals = propose(batch, records, pilot, ask, number)
        for i, p in enumerate(proposals, 1):
            p["id"] = f"b{number}-{i}"
        if proposals:
            votes = vote(proposals, records, pilot, ask, number)
            for p in proposals:
                cast = votes[p["id"]]
                p["supporters"] = [a for a, (yes, _) in cast.items() if yes]
                p["dissenters"] = [a for a, (yes, _) in cast.items() if not yes]
                p["votes"] = {a: {"approve": y, "reason": r} for a, (y, r) in cast.items()}
                p["adopted"] = len(p["supporters"]) >= config.MAJORITY
                if p["adopted"]:
                    apply(p, sheets, records, by_id, pilot)
        log["proposals"] += proposals
        log["done"] += [c["id"] for c in batch]
        store.write_json(log_file(pilot), log)
    log["complete"] = True
    store.write_json(log_file(pilot), log)
    return log


def main(argv=None, ask=None):
    args = store.parser(__doc__).parse_args(argv)
    passages = store.select_passages(args.selectors)
    if args.pilot and not args.selectors:
        passages = [p for p in passages if finalize.verse_path(p, True).exists()]
    try:
        if not passages:
            raise ValueError("no verse records: run finalize first")
        log = run(passages, args.pilot, ask or runner.ask_json)
    except (ValueError, RuntimeError) as error:
        print(f"consistency not finished: {error}")
        return 1
    render_discussion.render(args.pilot)
    adopted = sum(p["adopted"] for p in log["proposals"])
    print(f"consistency: {len(log['proposals'])} changes proposed, {adopted} adopted")
    return 0
