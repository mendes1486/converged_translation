"""Debate rounds on disputed points, and the record and turn helpers that discuss.py shares.

Stop rule: no round limit; at least two rounds; stop when a full round brings no change of position
and no new argument. A turn that fails never counts: nothing from its round enters the record.
"""
import hashlib
import json
import threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from pipeline import compare, config, render_discussion, runner, store, workspace
from pipeline.compare import norm

MODERATOR = "moderator"


# ---- the record ----

def root(pilot):
    return store.data_root(pilot) / "discussion"


def load(chapter, pilot):
    path = root(pilot) / f"{store.chapter_name(chapter)}.json"
    record = store.read_json(path, {"chapter": chapter, "entries": []})
    record.setdefault("raised", [])  # passages whose challenge step is done
    return record


def entry_order(entry):
    point = entry["point"]
    return (*store.ref_key(entry["ref"]), int(point[1:]) if point[1:].isdigit() else 0)


def save(record, pilot):
    record["entries"].sort(key=entry_order)
    store.write_json(root(pilot) / f"{store.chapter_name(record['chapter'])}.json", record)


def new_entry(ref, point, question, choices):
    return {"ref": ref, "point": point, "question": question, "choices": list(choices),
            "rounds": [], "stopped": False, "decision": None}


def key_of(entry):
    return f"{entry['ref']}:{entry['point']}"


def stops(pilot):
    """Points the maintainer stopped. Kept apart so a running debate cannot overwrite them."""
    return store.read_json(root(pilot) / "stops.json", [])


def decide(entry, status, method, choice, rationale):
    last = entry["rounds"][-1]["positions"] if entry["rounds"] else []
    entry["decision"] = {
        "status": status, "method": method, "choice": choice,
        "supporters": [p["agent"] for p in last if p["choice"] == choice],
        "dissenters": [p["agent"] for p in last if p["choice"] != choice],
        "rationale": rationale}


def tally(entry):
    """(leading choices in the order of entry['choices'], their vote count) for the last round."""
    if not entry["rounds"]:
        return [], 0
    counts = Counter(p["choice"] for p in entry["rounds"][-1]["positions"])
    top = max(counts.values())
    return [c for c in entry["choices"] if counts[c] == top], top


def stop_entry(entry):
    """Close a point as disputed on the maintainer's instruction."""
    leaders, _ = tally(entry)
    summary = entry["rounds"][-1].get("summary", "") if entry["rounds"] else ""
    entry["stopped"] = True
    decide(entry, "disputed", "plurality", leaders[0] if leaders else "",
           f"Stopped by the maintainer after {len(entry['rounds'])} round(s). {summary}".strip())


# ---- turns ----

def sections(name, **values):
    """Parts of a prompt file marked with '=== step ===' lines."""
    parts, current = {}, None
    for line in store.prompt(name, **values).splitlines():
        if line.startswith("=== ") and line.endswith(" ==="):
            current = line[4:-4]
            parts[current] = []
        elif current:
            parts[current].append(line)
    return {k: "\n".join(v).strip() for k, v in parts.items()}


class Turns:
    """Turns for one passage. Answers are cached until the record that uses them is saved,
    so an interrupted step does not repeat the turns that succeeded."""

    def __init__(self, passage, drafts, pilot, ask):
        self.passage, self.drafts, self.pilot = passage, drafts, pilot
        self.ask = ask or runner.ask_json
        self.used = []
        self.stop = threading.Event()  # set by the first turn that hits the usage limit

    def _one(self, step, name, task, asked, record, validate):
        path = root(self.pilot) / "pending" / f"{self.passage['id']}-{step}-{name}.json"
        key = hashlib.sha256(json.dumps([task, asked, record], sort_keys=True,
                                        ensure_ascii=False).encode()).hexdigest()
        cache = store.read_json(path, {})
        if cache.get("key") != key:
            if self.stop.is_set():
                raise runner.UsageLimitReached("another turn hit the usage limit")
            role = MODERATOR if name == MODERATOR else "translator"
            folder = workspace.prepare("discuss", name, role, self.pilot)
            compare.passage_files(folder, self.drafts, asked, record)
            workspace.put_aids(folder, [self.passage])
            pid = self.passage["id"]
            # The drafts, aids and record are the same for every turn of a step; the step's
            # question follows; the translator's own profile comes last.
            prefix = workspace.prefix(folder, [
                *[f"passage/drafts/{agent}.json" for agent in config.AGENTS],
                f"aids/{pid}.md", "passage/record.json", "passage/ask.json", "profile.md"])
            try:
                data = self.ask(folder, task, "answer.json",
                                label=f"discuss {pid} {step} {name}",
                                log_path=store.data_root(self.pilot) / "runs.jsonl",
                                validate=validate, prefix=prefix)
            except runner.UsageLimitReached:
                self.stop.set()
                raise
            cache = {"key": key, "answer": data}
            store.write_json(path, cache)
        return path, cache["answer"]

    def run(self, step, names, task, asked, record, validator_for):
        """{name: answer}, one turn per name in parallel. Raises TurnFailed after all finish."""
        # Create the shared directory before the threads start.
        (root(self.pilot) / "pending").mkdir(parents=True, exist_ok=True)
        with ThreadPoolExecutor(min(len(names), config.MAX_PARALLEL)) as pool:
            futures = {n: pool.submit(self._one, step, n, task, asked, record, validator_for(n))
                       for n in names}
        answers = {}
        for name, future in futures.items():
            path, answers[name] = future.result()
            self.used.append(path)
        return answers

    def moderator(self, step, task, asked, record, validate):
        return self.run(step, [MODERATOR], task, asked, record, lambda _: validate)[MODERATOR]

    def done(self):
        """Call after saving the record."""
        for path in self.used:
            path.unlink(missing_ok=True)
        self.used = []


def passage_record(passage, record, pilot):
    refs = set(store.passage_refs(passage))
    comparison = store.read_json(compare.paths(record["chapter"], pilot)[0], {"entries": []})
    return {"comparison": [e for e in comparison["entries"] if e["ref"] in refs],
            "discussion": [e for e in record["entries"] if e["ref"] in refs]}


def one_each(items, wanted, id_of):
    """Problem list unless `items` answer exactly the wanted ids."""
    if sorted(id_of(i) for i in items) != sorted(wanted):
        return [f"answer exactly these once each: {', '.join(wanted)}"]
    return []


def filled(item, fields):
    return [f"{item.get('ref')}: empty {f}" for f in fields if not str(item.get(f, "")).strip()]


# ---- debate ----

def choice_ids(entry):
    return {f"c{i}": c for i, c in enumerate(entry["choices"], 1)}


def chosen(entry, item):
    """The choice text an answer stands for; a new_choice matching a listed one is that one."""
    ids = choice_ids(entry)
    if item.get("choice") in ids:
        return ids[item["choice"]]
    new = norm(item["new_choice"])
    return next((c for c in entry["choices"] if c.casefold() == new.casefold()), new)


def check_positions(entries, agent):
    """Validator for one translator: complete positions, and a reason for any change."""
    by_key = {key_of(e): e for e in entries}

    def validate(data):
        items = data["positions"]
        problems = one_each(items, by_key, key_of)
        if problems:
            return problems
        for item in items:
            entry = by_key[key_of(item)]
            problems += filled(item, ("argument", "evidence", "assumption"))
            if (item.get("choice") not in choice_ids(entry)
                    and not norm(item.get("new_choice") or "")):
                problems.append(f"{key_of(item)}: give a listed choice id or new_choice")
                continue
            previous = ({p["agent"]: p["choice"] for p in entry["rounds"][-1]["positions"]}
                        if entry["rounds"] else {})
            if (agent in previous and chosen(entry, item) != previous[agent]
                    and not str(item.get("change_reason", "")).strip()):
                problems.append(f"{key_of(item)}: you changed your choice without change_reason")
        return problems
    return validate


def check_judgement(keys):
    def validate(data):
        items = data["points"]
        problems = one_each(items, keys, key_of)
        for item in items:
            problems += filled(item, ("note", "rationale"))
            if not isinstance(item.get("new_argument"), bool):
                problems.append(f"{key_of(item)}: new_argument must be true or false")
        return problems
    return validate


def run_round(turns, record, entries):
    """Add one round to every entry, with one turn per agent covering them all."""
    passage = turns.passage
    prompts = sections("debate", passage=passage["id"])
    asked = {"points": [{"ref": e["ref"], "point": e["point"], "question": e["question"],
                         "round": len(e["rounds"]) + 1, "choices": choice_ids(e),
                         "new_argument_from_review": e.get("reopened", {}).get("argument", "")}
                        for e in entries]}
    # Every position in this round is written from this snapshot, which ends at round n-1.
    before = passage_record(passage, record, turns.pilot)
    answers = turns.run("position", config.AGENTS, prompts["position"], asked, before,
                        lambda agent: check_positions(entries, agent))

    rounds = {}
    for entry in entries:
        previous = ({p["agent"]: p["choice"] for p in entry["rounds"][-1]["positions"]}
                    if entry["rounds"] else {})
        positions = []
        for agent in config.AGENTS:
            item = next(i for i in answers[agent]["positions"] if key_of(i) == key_of(entry))
            choice = chosen(entry, item)
            changed = agent in previous and previous[agent] != choice
            positions.append({"agent": agent, "choice": choice, "argument": item["argument"],
                              "evidence": item["evidence"], "assumption": item["assumption"],
                              "changed": changed,
                              "change_reason": item.get("change_reason", "") if changed else ""})
        rounds[key_of(entry)] = {"n": len(entry["rounds"]) + 1, "positions": positions,
                                 "new_argument": True, "moderator_note": "Opening positions."}
    # New choices join the list only now, so the ids above mean what was asked.
    for entry in entries:
        for p in rounds[key_of(entry)]["positions"]:
            same = next((c for c in entry["choices"]
                         if c.casefold() == p["choice"].casefold()), None)
            if same is None:
                entry["choices"].append(p["choice"])
            else:
                p["choice"] = same

    judged = [e for e in entries if e["rounds"]]
    if judged:
        shown = passage_record(passage, record, turns.pilot)
        shown["latest_rounds"] = [
            {"ref": e["ref"], "point": e["point"], "n": rounds[key_of(e)]["n"],
             "positions": rounds[key_of(e)]["positions"]} for e in judged]
        answer = turns.moderator(
            "judge", prompts["judge"],
            {"points": [{"ref": e["ref"], "point": e["point"], "question": e["question"]}
                        for e in judged]},
            shown, check_judgement([key_of(e) for e in judged]))
        for item in answer["points"]:
            rounds[key_of(item)].update(new_argument=item["new_argument"],
                                        moderator_note=item["note"], summary=item["rationale"])
    for entry in entries:
        entry["rounds"].append(rounds[key_of(entry)])


def close_if_finished(entry):
    if len(entry["rounds"]) < entry.get("reopened", {}).get("at_round", 0) + 2:
        return
    last = entry["rounds"][-1]
    if last["new_argument"] or any(p["changed"] for p in last["positions"]):
        return
    leaders, votes = tally(entry)
    if votes >= config.MAJORITY:
        status, method = "agreed", "majority"
        note = f"{votes} of {len(config.AGENTS)} support this choice."
    else:
        status, method = "disputed", "plurality"
        note = (f"No majority: the leading choice has {votes} of {len(config.AGENTS)}"
                + (f" (tied among {len(leaders)})." if len(leaders) > 1 else "."))
    decide(entry, status, method, leaders[0], f"{note} {last.get('summary', '')}".strip())


def needs_debate(entry):
    return entry["decision"] is None and (entry["point"] not in ("wording", "confirm")
                                          or "reopened" in entry)


def debate(turns, only=None):
    """Debate the passage's open points until each is closed. `only` limits it to one key."""
    passage, pilot = turns.passage, turns.pilot
    refs = set(store.passage_refs(passage))
    while True:
        record = load(store.chapter_of(passage), pilot)
        entries = [e for e in record["entries"]
                   if e["ref"] in refs and needs_debate(e) and only in (None, key_of(e))]
        stopped = [e for e in entries if key_of(e) in stops(pilot)]
        if stopped:
            for entry in stopped:
                stop_entry(entry)
            save(record, pilot)
            continue
        if not entries:
            return
        run_round(turns, record, entries)
        for entry in entries:
            if key_of(entry) in stops(pilot):
                stop_entry(entry)
            else:
                close_if_finished(entry)
            count = len(entry["rounds"])
            if entry["decision"] is None and count % 10 == 0:
                print(f"WARNING: {key_of(entry)} is still open after {count} rounds; stop it with "
                      f"`python -m pipeline discuss --stop {key_of(entry)}`", flush=True)
        save(record, pilot)
        turns.done()


def debate_point(ref, point, argument, *, pilot=False, ask=None, question=None, choices=None):
    """Reopen one point once with a new argument, debate it to a decision and return its entry.

    For the finalize and review stages. `question` and `choices` (two or more) are needed only to
    open a point the record does not have. Calling again after an interruption resumes; calling
    again after it closed returns the entry unchanged. Raises ValueError for an unknown or
    maintainer-stopped point, or a second argument; RuntimeError (runner.TurnFailed) if a turn
    fails or the drafts are not frozen.
    """
    chapter = store.ref_key(ref)[0]
    passage = next(p for p in store.load_passages() if ref in store.passage_refs(p))
    drafts = compare.load_frozen(passage, pilot)
    record = load(chapter, pilot)
    entry = next((e for e in record["entries"] if (e["ref"], e["point"]) == (ref, point)), None)
    if entry is None:
        if not question or len(set(choices or ())) < 2:
            raise ValueError(f"no point {ref}:{point}; give question and two or more choices")
        entry = new_entry(ref, point, question, choices)
        record["entries"].append(entry)
    if "reopened" in entry:
        if entry["reopened"]["argument"] != argument:
            raise ValueError(f"{ref}:{point} has already been reopened once")
        if entry["decision"] is not None:
            return entry
    else:
        if entry["stopped"]:
            raise ValueError(f"{ref}:{point} was stopped by the maintainer")
        entry["reopened"] = {"argument": argument, "at_round": len(entry["rounds"]),
                             "previous_decision": entry["decision"]}
        entry["decision"] = None
        save(record, pilot)
    try:
        debate(Turns(passage, drafts, pilot, ask), only=f"{ref}:{point}")
    finally:
        render_discussion.render(pilot)
    return next(e for e in load(chapter, pilot)["entries"]
                if (e["ref"], e["point"]) == (ref, point))


def reopen(ref, point, argument, *, pilot=False, ask=None):
    """debate_point for the review stage: False if the point cannot be reopened."""
    try:
        return debate_point(ref, point, argument, pilot=pilot, ask=ask)
    except ValueError:
        return False
