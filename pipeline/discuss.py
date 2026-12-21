"""python -m pipeline discuss: every verse goes to all seven, then disputed points are debated."""
import re

from pipeline import compare, config, debate, render_discussion, runner, store
from pipeline.compare import norm
from pipeline.debate import filled, one_each


# ---- challenges and confirmations ----

def check_raise(entries):
    refs = {e["ref"] for e in entries}
    identical = [e["ref"] for e in entries if e["label"] == "identical"]

    def validate(data):
        problems = []
        challenged = {c["ref"] for c in data["challenges"]}
        for c in data["challenges"]:
            problems += filled(c, ("question", "reason"))
            if c["ref"] not in refs:
                problems.append(f"{c['ref']}: not a verse of this passage")
            if len({norm(x) for x in c["choices"] if norm(x)}) < 2:
                problems.append(f"{c['ref']}: a challenge needs two or more choices")
        for ref in identical:
            if (ref in data["confirmed"]) == (ref in challenged):
                problems.append(f"{ref}: either confirm it or challenge it")
        return problems
    return validate


def check_merge(challenges, existing):
    by_id = {c["id"]: c for c in challenges}

    def validate(data):
        problems, used = [], []
        for p in data["points"]:
            used += p["from"]
            problems += filled(p, ("question",))
            sources = [by_id[k] for k in p["from"] if k in by_id]
            if not sources or any(s["ref"] != p["ref"] for s in sources):
                problems.append(f"{p['ref']}: `from` must name challenges of that verse")
            offered = {norm(x) for s in sources for x in s["choices"]}
            chosen = {norm(x) for x in p["choices"]}
            if len(chosen) < 2 or not chosen <= offered:
                problems.append(f"{p['ref']}: copy two or more choices from the challenges")
        for d in data["duplicates"]:
            used.append(d["id"])
            if d["id"] in by_id and d["of"] not in existing.get(by_id[d["id"]]["ref"], ()):
                problems.append(f"{d['id']}: `of` must be an existing point of its verse")
        if sorted(used) != sorted(by_id):
            problems.append(f"use each challenge id exactly once: {', '.join(by_id)}")
        return problems
    return validate


def raise_points(turns):
    """One turn each: confirm identical verses, challenge labels, add points. Opens the entries."""
    passage, pilot = turns.passage, turns.pilot
    chapter = store.chapter_of(passage)
    record = debate.load(chapter, pilot)
    if passage["id"] in record["raised"]:
        return
    path = compare.paths(chapter, pilot)[0]
    comparison = store.read_json(path, {"entries": []})["entries"]
    refs = store.passage_refs(passage)
    if not set(refs) <= {e["ref"] for e in comparison}:
        raise RuntimeError(f"{passage['id']} is not compared: run `python -m pipeline compare`")
    entries = [e for e in comparison if e["ref"] in refs and e["label"] != "absent"]
    for e in entries:  # undo points added by an interrupted run of this step
        e["points"] = [p for p in e["points"] if "raised_by" not in p]
        e["label"] = e.pop("label_before", e["label"])

    prompts = debate.sections("discuss", passage=passage["id"])
    challenges, confirmed = [], {}
    if entries:
        asked = {"verses": [{"ref": e["ref"], "label": e["label"], "points": e["points"],
                             "renderings": e["renderings"]} for e in entries]}
        answers = turns.run("raise", config.AGENTS,
                            prompts["translator"] + "\n\n" + prompts["raise"],
                            asked, None, lambda _: check_raise(entries))
        for agent in config.AGENTS:
            confirmed[agent] = set(answers[agent]["confirmed"])
            for c in answers[agent]["challenges"]:
                challenges.append({"id": f"k{len(challenges) + 1}", "agent": agent, **{
                    f: c[f] for f in ("ref", "question", "choices", "reason")}})
    if challenges:
        existing = {e["ref"]: [p["id"] for p in e["points"]] for e in entries}
        merged = turns.moderator(
            "merge", prompts["moderator"] + "\n\n" + prompts["merge"],
            {"challenges": challenges, "existing": {e["ref"]: e["points"] for e in entries}},
            None, check_merge(challenges, existing))
        by_id = {c["id"]: c for c in challenges}
        by_ref = {e["ref"]: e for e in entries}
        for p in merged["points"]:
            e = by_ref[p["ref"]]
            if e["label"] != "meaning":
                e["label_before"], e["label"] = e["label"], "meaning"
            e["points"].append({
                "id": f"p{len(e['points']) + 1}", "question": p["question"],
                "choices": list(dict.fromkeys(norm(x) for x in p["choices"])),
                "raised_by": sorted({by_id[k]["agent"] for k in p["from"]}),
                "reasons": [f"{by_id[k]['agent']}: {by_id[k]['reason']}" for k in p["from"]]})
    compare.save(chapter, comparison, pilot)

    record["entries"] = [e for e in record["entries"] if e["ref"] not in refs]
    for e in entries:
        if e["points"]:
            record["entries"] += [debate.new_entry(e["ref"], p["id"], p["question"], p["choices"])
                                  for p in e["points"]]
        elif e["label"] == "wording":
            record["entries"].append(debate.new_entry(
                e["ref"], "wording", "Which wording should the verse have?",
                dict.fromkeys(e["renderings"].values())))
        else:
            rendering = next(iter(e["renderings"].values()))
            entry = debate.new_entry(e["ref"], "confirm", "Is this rendering confirmed?",
                                     [rendering])
            # Unchallenged identical verses were confirmed by all seven (check_raise).
            entry["rounds"] = [{
                "n": 1, "new_argument": False,
                "moderator_note": "Identical drafts; no point raised.",
                "positions": [{"agent": a, "choice": rendering, "argument": "Confirmed.",
                               "evidence": "", "assumption": "", "changed": False,
                               "change_reason": ""}
                              for a in config.AGENTS if e["ref"] in confirmed[a]]}]
            debate.decide(entry, "agreed", "unanimous", rendering,
                          "All seven drafts give this rendering and all seven confirmed it.")
            record["entries"].append(entry)
    record["raised"].append(passage["id"])
    debate.save(record, pilot)
    turns.done()


# ---- wording votes ----

def option_ids(entry):
    return {f"o{i}": c for i, c in enumerate(entry["choices"], 1)}


def check_proposals(refs):
    def validate(data):
        problems = one_each(data["proposals"], refs, lambda p: p["ref"])
        for p in data["proposals"]:
            problems += filled(p, ("rendering", "reason"))
        return problems
    return validate


def check_votes(entries, agent):
    by_ref = {e["ref"]: e for e in entries}

    def validate(data):
        problems = one_each(data["votes"], by_ref, lambda v: v["ref"])
        if problems:
            return problems
        for v in data["votes"]:
            entry, ids = by_ref[v["ref"]], option_ids(by_ref[v["ref"]])
            problems += filled(v, ("reason",))
            if v["option"] not in ids:
                problems.append(f"{v['ref']}: option must be one of {', '.join(ids)}")
            elif entry["rounds"]:
                previous = {p["agent"]: p["choice"] for p in entry["rounds"][-1]["positions"]}
                if (ids[v["option"]] != previous[agent]
                        and not str(v.get("change_reason", "")).strip()):
                    problems.append(f"{v['ref']}: you changed your vote without change_reason")
        return problems
    return validate


def check_ties(ties):
    def validate(data):
        problems = one_each(data["ties"], ties, lambda t: t["ref"])
        for t in data["ties"]:
            problems += filled(t, ("reason",))
            if t["option"] not in ties.get(t["ref"], {}):
                problems.append(f"{t['ref']}: pick one of the tied options")
        return problems
    return validate


def wording_round(turns, record, entries, prompts):
    """One proposal for all the verses, then one vote per translator."""
    passage, pilot = turns.passage, turns.pilot
    proposals = turns.moderator(
        "propose", prompts["moderator"] + "\n\n" + prompts["propose"],
        {"verses": [{"ref": e["ref"], "drafts": e["choices"]} for e in entries]},
        debate.passage_record(passage, record, pilot),
        check_proposals([e["ref"] for e in entries]))
    proposals = {p["ref"]: p for p in proposals["proposals"]}
    shown = debate.passage_record(passage, record, pilot)
    offered = []
    for e in entries:
        text = norm(proposals[e["ref"]]["rendering"])
        if text not in e["choices"]:
            e["choices"].append(text)
        offered.append({"ref": e["ref"], "options": option_ids(e), "proposal": text,
                        "proposal_reason": proposals[e["ref"]]["reason"]})
    answers = turns.run("vote", config.AGENTS,
                        prompts["translator"] + "\n\n" + prompts["vote"],
                        {"verses": offered}, shown, lambda agent: check_votes(entries, agent))
    for e in entries:
        previous = ({p["agent"]: p["choice"] for p in e["rounds"][-1]["positions"]}
                    if e["rounds"] else {})
        positions = []
        for agent in config.AGENTS:
            v = next(v for v in answers[agent]["votes"] if v["ref"] == e["ref"])
            choice = option_ids(e)[v["option"]]
            changed = agent in previous and previous[agent] != choice
            positions.append({"agent": agent, "choice": choice, "argument": v["reason"],
                              "evidence": v.get("evidence", ""),
                              "assumption": v.get("assumption", ""), "changed": changed,
                              "change_reason": v.get("change_reason", "") if changed else ""})
        p = proposals[e["ref"]]
        e["rounds"].append({"n": len(e["rounds"]) + 1, "positions": positions,
                            "new_argument": True, "proposal": norm(p["rendering"]),
                            "moderator_note": f"Proposal: {norm(p['rendering'])} ({p['reason']})"})

        leaders, votes = debate.tally(e)
        if votes >= config.MAJORITY:
            debate.decide(e, "agreed", "majority", leaders[0],
                          f"{votes} of 7 voted for this wording. {p['reason']}")
        elif len(e["rounds"]) >= 2 and len(leaders) == 1:
            # Wording is not a disputed point, so this is used, not disputed (FR-015).
            debate.decide(e, "agreed", "plurality", leaders[0],
                          f"No majority after two proposals; the most-voted wording ({votes} of "
                          f"7) is used. {p['reason']}")


def vote_wording(turns):
    """Proposal and vote, one retry, then the most-voted option; the moderator breaks a tie."""
    passage, pilot = turns.passage, turns.pilot
    refs = set(store.passage_refs(passage))
    prompts = debate.sections("discuss", passage=passage["id"])
    while True:
        record = debate.load(store.chapter_of(passage), pilot)
        entries = [e for e in record["entries"]
                   if e["ref"] in refs and e["point"] == "wording" and e["decision"] is None
                   and "reopened" not in e]
        if not entries:
            return
        unvoted = [e for e in entries if len(e["rounds"]) < 2]
        if unvoted:
            fewest = min(len(e["rounds"]) for e in unvoted)
            wording_round(turns, record,
                          [e for e in unvoted if len(e["rounds"]) == fewest], prompts)
        else:
            ties = {e["ref"]: {k: v for k, v in option_ids(e).items()
                               if v in debate.tally(e)[0]} for e in entries}
            answer = turns.moderator(
                "tiebreak", prompts["moderator"] + "\n\n" + prompts["tiebreak"],
                {"verses": [{"ref": r, "tied": o} for r, o in ties.items()]},
                debate.passage_record(passage, record, pilot), check_ties(ties))
            picks = {t["ref"]: t for t in answer["ties"]}
            for e in entries:
                pick = picks[e["ref"]]
                debate.decide(e, "agreed", "tiebreak", ties[e["ref"]][pick["option"]],
                              f"No majority after two proposals; the moderator broke a tie among "
                              f"the leading wordings. {pick['reason']}")
        debate.save(record, pilot)
        turns.done()


# ---- command ----

def stop(target, pilot):
    match = re.fullmatch(r"(\d+:\d+):(p\d+)", target)
    if not match:
        print("--stop takes a point such as 5:3:p1")
        return 2
    ref, point = match.groups()
    record = debate.load(store.ref_key(ref)[0], pilot)
    entry = next((e for e in record["entries"] if (e["ref"], e["point"]) == (ref, point)), None)
    if entry is None or entry["decision"] is not None:
        print(f"{target}: no open point to stop")
        return 1
    stopped = debate.stops(pilot)
    if target not in stopped:
        store.write_json(debate.root(pilot) / "stops.json", [*stopped, target])
    debate.stop_entry(entry)
    debate.save(record, pilot)
    render_discussion.render(pilot)
    print(f"{target}: stopped and marked disputed")
    return 0


def main(argv, ask=None):
    parser = store.parser(__doc__)
    parser.add_argument("--stop", metavar="C:V:pN", help="close a point as disputed")
    args = parser.parse_args(argv)
    if args.stop:
        return stop(args.stop, args.pilot)
    passages = store.select_passages(args.selectors)
    try:
        frozen = {p["id"]: compare.load_frozen(p, args.pilot) for p in passages}
        for passage in passages:
            turns = debate.Turns(passage, frozen[passage["id"]], args.pilot,
                                 ask or runner.ask_json)
            raise_points(turns)
            vote_wording(turns)
            debate.debate(turns)
            print(f"{passage['id']}: discussed", flush=True)
    except RuntimeError as error:  # not frozen, not compared, or a failed turn
        print(f"discuss stopped (rerun to resume): {error}")
        return 1
    finally:
        render_discussion.render(args.pilot)
    return 0
