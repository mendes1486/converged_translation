"""Markdown views of the Discussion Record: discussion/chNN.md and discussion/index.md."""
from pipeline import store

HEADINGS = ("Disputed", "Open", "Debated and agreed", "Wording only", "Confirmed")


def anchor(entry):
    return f"v{entry['ref'].replace(':', '-')}-{entry['point']}"


def decision_lines(entry):
    d = entry["decision"]
    if d is None:
        return ["**Open**: not yet decided.", ""]
    mark = "**DISPUTED**" if d["status"] == "disputed" else "**Agreed**"
    stopped = ", stopped by the maintainer" if entry["stopped"] else ""
    lines = [f"{mark} ({d['method']}{stopped}): {d['choice'] or '(no position was taken)'}", "",
             f"Reason: {d['rationale']}", "",
             f"Supporters: {', '.join(d['supporters']) or 'none'}. "
             f"Dissenters: {', '.join(d['dissenters']) or 'none'}.", ""]
    last = entry["rounds"][-1]["positions"] if entry["rounds"] else []
    dissent = [p for p in last if p["agent"] in d["dissenters"]]
    if dissent:
        lines += ["Retained dissent:", ""]
        lines += [f"- {p['agent']}: {p['choice']}. {p['argument']}" for p in dissent] + [""]
    return lines


def entry_lines(entry):
    lines = [f'<a id="{anchor(entry)}"></a>', "",
             f"### {entry['point']}: {entry['question']}", ""]
    if "reopened" in entry:
        lines += [f"Reopened after review: {entry['reopened']['argument']}", ""]
    if entry["point"] == "confirm" and len(entry["rounds"]) == 1:
        return lines + decision_lines(entry)
    for r in entry["rounds"]:
        lines += ["#### Opening positions" if r["n"] == 1 else f"#### Round {r['n']}", ""]
        for p in r["positions"]:
            lines.append(f"- **{p['agent']}**: {p['choice']}")
            lines.append(f"  - Argument: {p['argument']}")
            if p["evidence"]:
                lines.append(f"  - Evidence: {p['evidence']}")
            if p["assumption"]:
                lines.append(f"  - Assumption: {p['assumption']}")
            if p["changed"]:
                lines.append(f"  - Changed: {p['change_reason']}")
        new = "new argument" if r["new_argument"] else "no new argument"
        lines += ["", f"Moderator ({new}): {r['moderator_note']}", ""]
    return lines + decision_lines(entry)


def chapter_lines(record, comparison):
    compared = {e["ref"]: e for e in comparison}
    refs = sorted({e["ref"] for e in record["entries"]}
                  | {r for r, e in compared.items() if e["label"] == "absent"}, key=store.ref_key)
    lines = [f"# Discussion Record: Matthew {record['chapter']}", ""]
    for ref in refs:
        lines += [f"## Matthew {ref}", ""]
        verse = compared.get(ref)
        if verse and verse["label"] == "absent":
            lines += ["Not in the SBLGNT text: not compared or debated.", ""]
            continue
        if verse:
            lines += [f"- {agent}: {text}" for agent, text in verse["renderings"].items()] + [""]
        for entry in record["entries"]:
            if entry["ref"] == ref:
                lines += entry_lines(entry)
    return lines


def group(entry):
    """Position of an entry in HEADINGS."""
    d = entry["decision"]
    if d is None:
        return 1
    if d["status"] == "disputed":
        return 0
    return {"wording": 3, "confirm": 4}.get(entry["point"], 2)


def render(pilot=False):
    root = store.data_root(pilot)
    listed = []
    for path in sorted((root / "discussion").glob("ch*.json")):
        record = store.read_json(path)
        comparison = store.read_json(root / "comparison" / path.name, {"entries": []})["entries"]
        store.write_text(path.with_suffix(".md"), "\n".join(chapter_lines(record, comparison)))
        listed += [(group(e), path.stem, e) for e in record["entries"]]
    if not listed:
        return
    lines = ["# Discussion Record: index", "", "Disagreements are listed first.", ""]
    for number, heading in enumerate(HEADINGS):
        items = [(chapter, e) for g, chapter, e in listed if g == number]
        if items:
            lines += [f"## {heading}", ""]
            lines += [f"- [{e['ref']} {e['point']}]({chapter}.md#{anchor(e)}): {e['question']}"
                      for chapter, e in items] + [""]
    store.write_text(root / "discussion" / "index.md", "\n".join(lines))
