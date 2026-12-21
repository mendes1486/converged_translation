"""Write a Markdown view, <passage>.md, beside each frozen draft."""
from pipeline import config, freeze, store
from pipeline.draft import draft_path


def _line(text):
    return " ".join(str(text).split())


def _section(title, items):
    return [f"**{title}**", "", *(f"- {item}" for item in items), ""] if items else []


def _variant(variant):
    if isinstance(variant, dict):
        return f"{_line(variant.get('unit', ''))}: {_line(variant.get('note', ''))}"
    return _line(variant)


def markdown(sheet, agent, passage):
    lines = [f"# Matthew {sheet['passage']}: draft by {agent}", "",
             f"Generated from `{passage['id']}.json`. Words in [brackets] are supplied.", ""]
    for verse in sheet["verses"]:
        lines += [f"## {verse['ref']}", ""]
        if verse.get("absent_from_base_text"):
            lines += ["*Absent from the base text.*", ""]
        else:
            lines += [_line(verse["rendering"]), "",
                      f"- Greek: {_line(verse['greek'])}",
                      f"- Literal: {_line(verse['literal'])}", ""]
        lines += _section("Supplied words", [
            f"[{_line(s['text'])}]: {_line(s['reason'])}" for s in verse["supplied"]])
        lines += _section("Ambiguities", [
            f"{_line(a['words'])}: {' / '.join(_line(o) for o in a['options'])}. "
            f"Chosen: {_line(a['choice'])}. {_line(a['reason'])}" for a in verse["ambiguities"]])
        lines += _section("Variants", [_variant(v) for v in verse["variants"]])
        lines += _section("Notes", [_line(n) for n in verse["notes"]])
        lines += _section("Aids", [_line(a) for a in verse["aids"]])
        if verse.get("self_check"):
            lines += [f"**Self check**: {_line(verse['self_check'])}", ""]
    return "\n".join(lines).rstrip() + "\n"


def main(argv=None):
    args = store.parser("Render frozen drafts as Markdown.").parse_args(argv)
    passages = store.select_passages(args.selectors)
    count, failed = 0, []
    for passage in passages:
        try:
            sheets = freeze.load_frozen(passage, args.pilot)
        except RuntimeError as error:
            failed.append(str(error))
            continue
        for agent in config.AGENTS:
            path = draft_path(agent, passage, args.pilot).with_suffix(".md")
            store.write_text(path, markdown(sheets[agent], agent, passage))
            count += 1
    print(f"Rendered {count} draft(s).")
    for error in failed:
        print(error)
    return 1 if failed else 0
