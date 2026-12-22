"""python -m pipeline compare: put the seven frozen drafts side by side and label each verse."""
import importlib
import json
import shutil

from pipeline import config, runner, store, workspace


def load_frozen(passage, pilot=False):
    """{agent: worksheet sheet}; raises RuntimeError unless all seven are frozen and intact."""
    return importlib.import_module("pipeline.freeze").load_frozen(passage, pilot=pilot)


def norm(text):
    return " ".join(str(text).split())


SLIM = ("ref", "absent_from_base_text", "literal", "rendering", "supplied", "ambiguities",
        "variants", "notes")


def slim(sheet):
    """A draft without its word-by-word trace, for discussion: the debaters keep each other's
    renderings, literal lines and recorded doubts; the Greek and the aids are in their folder."""
    return {"profile": sheet.get("profile"),
            "verses": [{k: v[k] for k in SLIM if k in v} for v in sheet["verses"]]}


def passage_files(folder, drafts, ask, record=None):
    """Replace the workspace's passage/ folder, so nothing stale remains."""
    shutil.rmtree(folder / "passage", ignore_errors=True)
    (folder / "answer.json").unlink(missing_ok=True)
    files = {f"drafts/{agent}": slim(sheet) for agent, sheet in drafts.items()}
    files["ask"] = ask
    if record is not None:
        files["record"] = record
    for name, data in files.items():
        workspace.put(folder, f"passage/{name}.json",
                      json.dumps(data, ensure_ascii=False, indent=1))


def script_entries(refs, drafts):
    """Entries with renderings; label is set for identical and absent verses, else None."""
    verses = {agent: {v["ref"]: v for v in drafts[agent]["verses"]} for agent in config.AGENTS}
    entries = []
    for ref in refs:
        records = {agent: verses[agent][ref] for agent in config.AGENTS}
        renderings = {agent: norm(v["rendering"]) for agent, v in records.items()}
        label, difference = None, ""
        if ref in store.ABSENT_REFS or any(v.get("absent_from_base_text")
                                           for v in records.values()):
            label, difference = "absent", "Not in the SBLGNT text."
        elif len(set(renderings.values())) == 1:
            label = "identical"
        entries.append({"ref": ref, "label": label, "renderings": renderings,
                        "difference": difference, "points": []})
    return entries


def check_labels(refs):
    def validate(data):
        problems = []
        if sorted(e["ref"] for e in data["entries"]) != sorted(refs):
            problems.append(f"label exactly these verses once each: {', '.join(refs)}")
        for e in data["entries"]:
            ref, points = e["ref"], e.get("points", [])
            if e["label"] not in ("wording", "meaning"):
                problems.append(f"{ref}: label must be wording or meaning")
            if not str(e.get("difference", "")).strip():
                problems.append(f"{ref}: empty difference")
            if e["label"] == "wording" and points:
                problems.append(f"{ref}: a wording verse has no points")
            if e["label"] == "meaning":
                if not points:
                    problems.append(f"{ref}: a meaning verse needs at least one point")
                for point in points:
                    if (not str(point["question"]).strip()
                            or len({norm(c) for c in point["choices"] if norm(c)}) < 2):
                        problems.append(f"{ref}: a point needs a question and two choices")
        return problems
    return validate


def compare_passage(passage, drafts, pilot, ask):
    entries = script_entries(store.passage_refs(passage), drafts)
    unlabelled = [e for e in entries if e["label"] is None]
    if unlabelled:
        refs = [e["ref"] for e in unlabelled]
        folder = workspace.prepare("compare", "moderator", "moderator", pilot)
        passage_files(folder, drafts, {"verses": [
            {"ref": e["ref"], "renderings": e["renderings"]} for e in unlabelled]})
        data = ask(folder, store.prompt("compare", passage=passage["id"]), "answer.json",
                   label=f"compare {passage['id']} moderator",
                   log_path=store.data_root(pilot) / "runs.jsonl", validate=check_labels(refs))
        answers = {a["ref"]: a for a in data["entries"]}
        for e in unlabelled:
            answer = answers[e["ref"]]
            e["label"], e["difference"] = answer["label"], answer["difference"]
            e["points"] = [{"id": f"p{i}", "question": p["question"],
                            "choices": list(dict.fromkeys(norm(c) for c in p["choices"]))}
                           for i, p in enumerate(answer.get("points", []), 1)]
    return entries


def paths(chapter, pilot):
    base = store.data_root(pilot) / "comparison" / store.chapter_name(chapter)
    return base.with_suffix(".json"), base.with_suffix(".md")


def save(chapter, entries, pilot):
    json_path, md_path = paths(chapter, pilot)
    entries = sorted(entries, key=lambda e: store.ref_key(e["ref"]))
    store.write_json(json_path, {"chapter": chapter, "entries": entries})
    lines = [f"# Comparison: Matthew {chapter}", ""]
    for e in entries:
        lines += [f"## {e['ref']} ({e['label']})", ""]
        if e["label"] == "absent":
            lines += [e["difference"], ""]
            continue
        lines += ["| Translator | Rendering |", "|---|---|"]
        for agent, rendering in e["renderings"].items():
            escaped = rendering.replace("|", "\\|")
            lines.append(f"| {agent} | {escaped} |")
        lines.append("")
        if e["difference"]:
            lines += [e["difference"], ""]
        for p in e["points"]:
            lines.append(f"- **{p['id']}** {p['question']} Choices: {'; '.join(p['choices'])}")
        if e["points"]:
            lines.append("")
    store.write_text(md_path, "\n".join(lines))


def main(argv, ask=None):
    args = store.parser(__doc__).parse_args(argv)
    ask = ask or runner.ask_json
    passages = store.select_passages(args.selectors)
    try:
        # Refuse before any turn if something in scope is not frozen.
        frozen = {p["id"]: load_frozen(p, args.pilot) for p in passages}
        for passage in passages:
            chapter = store.chapter_of(passage)
            existing = store.read_json(paths(chapter, args.pilot)[0], {"entries": []})["entries"]
            refs = set(store.passage_refs(passage))
            if refs <= {e["ref"] for e in existing}:
                continue
            entries = compare_passage(passage, frozen[passage["id"]], args.pilot, ask)
            save(chapter, [e for e in existing if e["ref"] not in refs] + entries, args.pilot)
            print(f"{passage['id']}: compared", flush=True)
    except RuntimeError as error:  # not frozen, or a failed turn (TurnFailed)
        print(f"compare stopped: {error}")
        return 1
    return 0
