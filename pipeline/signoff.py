"""The maintainer's sign-off files: generate, read and apply. Filled answers are never rewritten."""
import copy
import datetime
import hashlib
import re

from pipeline import config, finalize, review, runner, store

HEADER = """# Sign-off, chapter {chapter}

<!--
Fill `Choice:` and `Reason:` in every block, then put your name after `Signed by:` and run
`python -m pipeline signoff` again. Do not edit the headings or option lines.
- Disputed point: `Choice:` is an option letter. `Text:` may give the whole verse as you want it to
  read; without it the moderator recomposes the verse if your choice differs from the current text.
- Flagged verse: `Choice:` is `keep`, or `revise` with the new verse after `Text:`.
- A `recheck` block means the reviewer flagged the text written at sign-off. Answer it like a
  flagged verse; its `revise` text replaces any earlier `Text:`.
To overrule any other rendering add a block (a reason is required):
    ## Override C:V: the whole new verse
    Reason: why
-->

Signed by:
"""
FIELDS = ("Choice", "Text", "Reason")
POINT = re.compile(r"^##\s+(\d+:\d+)\s+point\s+(\S+)\s*$")
FLAG = re.compile(r"^##\s+(\d+:\d+)\s+flagged\s*$")
RECHECK = re.compile(r"^##\s+(\d+:\d+)\s+recheck\s+(\w+)\s*$")
OVERRIDE = re.compile(r"^(?:##\s*)?Override\s+(\d+:\d+):\s*(.*)$")


def path(chapter, pilot=False):
    return store.data_root(pilot) / "signoff" / f"{store.chapter_name(chapter)}.md"


def flat(text):
    return " ".join(str(text).split())


def recheck_key(rendering):
    """One block per flagged text, so earlier answers are never touched."""
    return "recheck " + hashlib.sha256(flat(rendering).encode("utf-8")).hexdigest()[:8]


def takes_keep(key):
    return key == "flagged" or key.startswith("recheck")


def parse(text):
    """{"signed_by", "blocks": {(ref, key): block}, "problems": [...]}; key is a point id,
    'flagged', 'override' or 'recheck <hash>'."""
    text = re.sub(r"<!--.*?-->", "", text.lstrip("\ufeff"), flags=re.S)
    signed, blocks, problems = "", {}, []
    block = field = None
    for line in text.splitlines():
        line = line.rstrip()
        point, flag, override = POINT.match(line), FLAG.match(line), OVERRIDE.match(line)
        recheck = RECHECK.match(line)
        name, colon, value = line.partition(":")
        option = re.match(r"^- ([A-Z]):\s*(.*)$", line)
        if point or flag or override or recheck:
            match = point or flag or override or recheck
            key = (point[2] if point else "flagged" if flag else
                   f"recheck {recheck[2]}" if recheck else "override")
            if (match[1], key) in blocks:
                problems.append(f"{match[1]} {key}: block appears twice")
            block = blocks[match[1], key] = {"options": {}, "Choice": "", "Text": "",
                                             "Reason": "", "current": ""}
            field = None
            if override:
                block["Text"], field = override[2].strip(), "Text"
        elif line.startswith("Signed by:"):
            signed, block, field = value.strip() or signed, None, None
        elif block is None:
            continue
        elif colon and name in FIELDS:
            block[name], field = value.strip(), name
        elif colon and name == "Current text":
            block["current"], field = value.strip(), None
        elif option:
            block["options"][option[1]], field = option[2].strip(), None
        elif line.startswith("#"):
            block = field = None
        elif field and line.strip():
            block[field] = f"{block[field]} {line.strip()}".strip()
        elif not line.strip():
            field = None
    return {"signed_by": signed, "blocks": blocks, "problems": problems}


def chapter_verses(chapter, passages, pilot):
    """{ref: (passage, verse)} from the chapter's verse records."""
    found = {}
    for passage in passages:
        if store.chapter_of(passage) != chapter:
            continue
        sheet = store.read_json(finalize.verse_path(passage, pilot))
        if sheet is None:
            raise ValueError(f"{passage['id']} has no verse record")
        found.update({v["ref"]: (passage, v) for v in sheet["verses"]})
    return found


def needed(chapter, verses, pilot):
    """{(ref, key): item} the person must answer."""
    discussion = finalize.chapter_entries("discussion", chapter, pilot)
    reviews = {e["ref"]: e for e in finalize.chapter_entries("review", chapter, pilot)}
    items = {}
    for ref, (_, verse) in verses.items():
        for entry in discussion:
            if entry["ref"] == ref and (entry.get("decision") or {}).get("status") == "disputed":
                items[ref, entry["point"]] = {"verse": verse, "entry": entry}
        concerns = [verse.get("flag", "")]
        result = reviews.get(ref, {})
        first = result.get("before_signoff", result)
        if first.get("result") == "flag":
            concerns.append(f"Reviewer: {first['concern']}")
        concerns = [c for c in concerns if c]
        if concerns:
            items[ref, "flagged"] = {"verse": verse, "concerns": concerns}
        if ("before_signoff" in result and result["result"] == "flag"
                and review.current(result, verse)):
            items[ref, recheck_key(verse["rendering"])] = {
                "verse": verse, "concerns": [f"Reviewer: {result['concern']}"]}
    return items


def options(entry):
    used = [finalize.provisional(entry)] + list(entry.get("choices") or [])
    rounds = entry.get("rounds") or []
    used += [p["choice"] for p in rounds[-1]["positions"]] if rounds else []
    return list(dict.fromkeys(flat(c) for c in used if c))


def block_text(ref, key, item):
    verse = item["verse"]
    heading = f"## {ref} {key}" if takes_keep(key) else f"## {ref} point {key}"
    shown = verse["rendering"] if key.startswith("recheck") else review.base_rendering(verse)
    lines = [heading, "", f"Greek: {verse['greek']}", f"Current text: {flat(shown)}"]
    if takes_keep(key):
        lines += [f"Concern: {flat(c)}" for c in item["concerns"]]
    else:
        entry = item["entry"]
        lines.append(f"Question: {flat(entry.get('question', ''))}")
        rounds = entry.get("rounds") or []
        for letter, choice in zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", options(entry)):
            backers = [p["agent"] for p in (rounds[-1]["positions"] if rounds else [])
                       if flat(p["choice"]) == choice]
            lines += [f"- {letter}: {choice}", f"  (supported by: {', '.join(backers) or 'none'})"]
    return "\n".join(lines + ["", "Choice:", "Reason:", ""])


def generate(chapter, passages, pilot=False):
    """Create the chapter's file, or append blocks that are not there yet."""
    target = path(chapter, pilot)
    items = needed(chapter, chapter_verses(chapter, passages, pilot), pilot)
    if target.exists():
        text = target.read_text(encoding="utf-8-sig")
        have = parse(text)["blocks"]
    else:
        text, have = HEADER.format(chapter=chapter), {}
    new = [block_text(ref, key, item) for (ref, key), item in items.items()
           if (ref, key) not in have]
    if new or not target.exists():
        store.write_text(target, "\n".join([text.rstrip("\n") + "\n"] + new))
    return target


def block_problems(ref, key, block, item):
    where = f"{ref} {key}"
    problems = [] if block["Reason"] else [f"{where}: Reason is empty"]
    if key == "override":
        if not block["Text"]:
            problems.append(f"{where}: the override gives no new text")
        return problems
    if takes_keep(key):
        if block["Choice"].lower() not in ("keep", "revise"):
            problems.append(f"{where}: Choice must be keep or revise")
        elif block["Choice"].lower() == "revise" and not block["Text"]:
            problems.append(f"{where}: revise needs a Text line")
    elif block["Choice"].upper() not in block["options"]:
        problems.append(f"{where}: Choice must be one of {', '.join(block['options'])}")
    # A recheck block is about one text, named by its key, so it cannot go stale.
    stale = not key.startswith("recheck") and block["current"] != flat(
        review.base_rendering(item["verse"])) or (
        not takes_keep(key) and set(block["options"].values()) != set(options(item["entry"])))
    if stale:
        problems.append(f"{where}: the verse changed after this block was written; "
                        "delete the block and run signoff again")
    return problems


def read(chapter, passages, pilot=False):
    """(parsed file, verses, needed items, problems) for a chapter."""
    target = path(chapter, pilot)
    verses = chapter_verses(chapter, passages, pilot)
    items = needed(chapter, verses, pilot)
    if not target.exists():
        return None, verses, items, [f"chapter {chapter}: no sign-off file"]
    parsed = parse(target.read_text(encoding="utf-8-sig"))
    problems = list(parsed["problems"])
    if not parsed["signed_by"]:
        problems.append(f"chapter {chapter}: `Signed by:` is empty")
    elif parsed["signed_by"].lower() in config.AGENTS:
        problems.append(f"chapter {chapter}: a drafting agent cannot sign off")
    problems += [f"{ref} {key}: no sign-off block" for ref, key in items
                 if (ref, key) not in parsed["blocks"]]
    for (ref, key), block in parsed["blocks"].items():
        if ref not in verses or verses[ref][1]["absent_from_base_text"]:
            problems.append(f"{ref} {key}: not a translated verse of this chapter")
        elif (key != "override" and (ref, key) not in items
              and key not in (verses[ref][1].get("signoff") or {}).get("answers", {})):
            problems.append(f"{ref} {key}: nothing to sign off here; use an Override block")
        else:
            problems += block_problems(ref, key, block, items.get((ref, key)))
    return parsed, verses, items, problems


def answers_for(ref, blocks):
    result = {}
    for (r, key), block in blocks.items():
        if r != ref:
            continue
        result[key] = {f: block[f] for f in FIELDS}
        if not takes_keep(key) and key != "override":
            result[key]["picked"] = block["options"].get(block["Choice"].upper(), "")
    return result


def unapplied(parsed, verses):
    """Verses whose sign-off answers are not (or no longer) in the verse record."""
    refs = dict.fromkeys(ref for ref, _ in parsed["blocks"])
    refs.update(dict.fromkeys(r for r, (_, v) in verses.items() if v.get("signoff")))
    return [ref for ref in refs
            if (verses[ref][1].get("signoff") or {}).get("answers", {})
            != answers_for(ref, parsed["blocks"])]


def apply_verse(passage, verse, answers, signed_by, pilot, ask):
    """The verse record with the person's answers applied to its pre-sign-off state."""
    original = (verse.get("signoff") or {}).get("original") or {
        k: copy.deepcopy(verse[k]) for k in (*finalize.EDITABLE, "trace", "points")}
    new = dict(verse, **copy.deepcopy(original))
    if not answers:  # an override block was withdrawn
        new.update(override=None, signoff=None)
        return new
    override = answers.get("override")
    if override:
        texts = {override["Text"]}
    else:
        texts = {a["Text"] for k, a in answers.items()
                 if a["Text"] and not k.startswith("recheck")
                and not (k == "flagged" and a["Choice"].lower() == "keep")}
    revised = [a["Text"] for k, a in answers.items()
               if k.startswith("recheck") and a["Choice"].lower() == "revise"]
    if revised:
        texts = {revised[-1]}
    if len(texts) > 1:
        raise ValueError(f"{verse['ref']}: the blocks give different Text lines")
    picked = {k: a["picked"] for k, a in answers.items() if "picked" in a}
    differs = {p["point"]: picked[p["point"]] for p in original["points"]
               if p["point"] in picked and flat(p["choice"]) != picked[p["point"]]}
    fixed = texts.pop() if texts else None
    if fixed is None and differs and all(k in finalize.VERSE_POINTS for k in picked):
        fixed = next(iter(differs.values()))
    composition = {"differs": differs, "fixed": fixed}
    changes = differs or (fixed is not None and fixed != original["rendering"])
    if changes and (verse.get("signoff") or {}).get("composition") == composition:
        # Nothing that shapes the text changed: keep it, so its review still holds.
        new.update({k: verse[k] for k in (*finalize.EDITABLE, "trace")})
    elif changes:
        ref = verse["ref"]
        instructions = ("The maintainer has decided at sign-off. Change only what this requires "
                        f"in this text: {original['rendering']}")
        if differs:
            instructions += "\nChoices picked: " + "; ".join(
                f"{k}: {c}" for k, c in differs.items())
        composed = finalize.compose(passage, [ref], pilot, ask,
                                    fixed={ref: fixed} if fixed else {},
                                    instructions=instructions, label="signoff")[ref]
        new.update({k: composed[k] for k in (*finalize.EDITABLE, "trace")})
    new["points"] = [dict(p, choice=picked.get(p["point"], p["choice"]))
                     for p in original["points"]]
    today = datetime.date.today().isoformat()
    new["override"] = None if not override else {
        "rendering": new["rendering"], "agreed_rendering": original["rendering"],
        "reason": override["Reason"], "by": signed_by, "date": today}
    new["signoff"] = {"by": signed_by, "date": today, "answers": answers, "original": original,
                      "composition": composition}
    return new


def apply(chapter, passages, pilot=False, ask=runner.ask_json):
    """Apply the answers if the whole file is valid. Returns the problems."""
    parsed, verses, _, problems = read(chapter, passages, pilot)
    if problems:
        return problems
    for ref in unapplied(parsed, verses):
        passage = verses[ref][0]
        sheet = store.read_json(finalize.verse_path(passage, pilot))
        verse = next(v for v in sheet["verses"] if v["ref"] == ref)
        new = apply_verse(passage, verse, answers_for(ref, parsed["blocks"]),
                          parsed["signed_by"], pilot, ask)
        sheet["verses"] = [new if v["ref"] == ref else v for v in sheet["verses"]]
        found = finalize.check(sheet)
        if found:
            return found
        store.write_json(finalize.verse_path(passage, pilot), sheet)
    return []


def unreviewed(chapter, passages, pilot=False):
    """Signed verses whose current text the reviewer has not seen."""
    reviews = {e["ref"]: e for e in finalize.chapter_entries("review", chapter, pilot)}
    return [ref for ref, (_, v) in chapter_verses(chapter, passages, pilot).items()
            if v.get("signoff") and not review.current(reviews.get(ref), v)]


def main(argv=None, ask=None):
    args = store.parser(__doc__).parse_args(argv)
    everything = store.load_passages()
    chosen = store.select_passages(args.selectors)
    if args.pilot:
        everything = [p for p in everything if finalize.verse_path(p, True).exists()]
        if not args.selectors:
            chosen = everything
    status = 0
    for chapter in dict.fromkeys(store.chapter_of(p) for p in chosen):
        try:
            generate(chapter, everything, args.pilot)
            problems = apply(chapter, everything, args.pilot, ask or runner.ask_json)
        except (ValueError, FileNotFoundError, RuntimeError) as error:
            problems = [str(error)]
        if not problems:
            stale = unreviewed(chapter, everything, args.pilot)
            if stale:
                print(f"  changed at sign-off, run `review` and then `signoff` again: "
                      f"{', '.join(stale)}")
        print(f"{path(chapter, args.pilot)}: " + ("applied" if not problems else "waiting"))
        for problem in problems:
            print(f"  {problem}")
            status = 1
    return status
