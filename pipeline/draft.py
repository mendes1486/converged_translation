"""Draft the translation: seven agents in parallel, each working through its passages in order.

Unfinished and passing drafts stay in the agent's workspace, outside the repository, until
`freeze` copies them in.
"""
import datetime
import hashlib
import importlib
import json
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from pipeline import config, runner, store, workspace

RETURNS = 3  # times a failing draft goes back to the same agent
PROTECTED_VERSE = ("ref", "greek", "apparatus", "absent_from_base_text")
TERM_LIST = """# Key-term list

| Lemma | Default English | Verses that differ | Reason |
|-------|-----------------|--------------------|--------|
"""


def draft_path(agent, passage, pilot=False):
    """Where the frozen draft of one passage lives."""
    chapter = store.chapter_name(store.chapter_of(passage))
    return store.data_root(pilot) / "drafts" / agent / chapter / f"{passage['id']}.json"


def workspace_path(agent, passage, pilot=False):
    """Where the draft of one passage lives before the freeze."""
    return workspace.folder("draft", agent, pilot) / "passages" / f"{passage['id']}.json"


def pristine(passage, agent):
    """The empty worksheet, as text, made by the skill's worksheet.py."""
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "worksheet.json"
        done = subprocess.run(
            [sys.executable, str(config.SKILL / "scripts" / "worksheet.py"),
             store.passage_spec(passage), agent, str(out)],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        if done.returncode or not out.exists():
            raise RuntimeError(f"worksheet.py failed for {passage['id']}: {done.stderr[-500:]}")
        return out.read_text(encoding="utf-8")


def _unglossed(trace):
    return [{k: v for k, v in token.items() if k != "gloss"} for token in trace]


def _spaces(value):
    """Models rewrite the apparatus's non-breaking spaces as plain ones; that is not an edit."""
    if isinstance(value, str):
        return value.replace("\u00a0", " ")
    return [_spaces(item) for item in value] if isinstance(value, list) else value


def _altered(sheet, original):
    """Problems for fields that come from the source files and must not change."""
    found = [f"`{f}` was altered" for f in ("passage", "profile")
             if sheet.get(f) != original[f]]
    verses = sheet["verses"]
    if [v.get("ref") for v in verses] != [v["ref"] for v in original["verses"]]:
        return found + ["`ref`: verses were added, removed, reordered or renamed"]
    for verse, source in zip(verses, original["verses"]):
        found += [f"{source['ref']}: `{f}` was altered" for f in PROTECTED_VERSE
                  if _spaces(verse.get(f)) != _spaces(source[f])]
        if _unglossed(verse["trace"]) != _unglossed(source["trace"]):
            found.append(f"{source['ref']}: `trace` was altered (only `gloss` may change)")
    return found


def problems(sheet, original):
    """Everything wrong with a filled worksheet; `original` is the empty one. [] means it passes."""
    store.skill()
    check_record = importlib.import_module("check_record")
    try:
        # check() trusts `passage`, so altered sheets are not handed to it.
        return _altered(sheet, original) or check_record.check(sheet)
    except (KeyError, TypeError, AttributeError, ValueError) as error:
        return [f"the worksheet has the wrong shape: {error!r}"]


def file_problems(path, original_text):
    """problems() for a worksheet file that may be missing or not JSON."""
    try:
        sheet = store.read_json(path)
    except (ValueError, OSError) as error:
        return [f"the worksheet is not valid JSON: {error}"]
    if not isinstance(sheet, dict):
        return ["the worksheet is missing or is not a JSON object"]
    return problems(sheet, json.loads(original_text))


def profile_hashes():
    return {agent: hashlib.sha256(store.profile_text(agent).encode("utf-8")).hexdigest()
            for agent in config.AGENTS}


def changed_since_start(meta):
    """Why drafting may not continue under `meta` (drafts-meta.json)."""
    found = [f"profile {agent} changed since drafting started"
             for agent, digest in profile_hashes().items()
             if meta["profiles"].get(agent) != digest]
    if meta["model"] != config.MODEL:
        found.append(f"model changed since drafting started: {meta['model']} -> {config.MODEL}")
    return found


def record_start(pilot):
    """Create or update drafts-meta.json; return the reasons to refuse, if any."""
    path = store.data_root(pilot) / "drafts-meta.json"
    today = datetime.date.today().isoformat()
    meta = store.read_json(path)
    if meta is None:
        meta = {"model": config.MODEL, "profiles": profile_hashes(), "date": today, "dates": []}
    elif found := changed_since_start(meta):
        return found
    if today not in meta["dates"]:
        meta["dates"].append(today)
    store.write_json(path, meta)
    return []


FILL_FIELDS = ("literal", "rendering", "supplied", "ambiguities", "variants", "notes", "aids",
               "self_check")


def fill_path(agent, passage, pilot=False):
    """What the translator writes: only the fields it fills."""
    sheet = workspace_path(agent, passage, pilot)
    return sheet.with_name(f"{passage['id']}.fill.json")


def merge_fill(original_text, fill):
    """(sheet, problems): the fill file merged into the empty worksheet. The translator cannot
    touch source fields, because it never writes them."""
    sheet = json.loads(original_text)
    if not isinstance(fill, dict) or not isinstance(fill.get("verses"), list):
        return None, ["the fill file needs a `verses` list"]
    found, by_ref = [], {}
    for item in fill["verses"]:
        if isinstance(item, dict) and isinstance(item.get("ref"), str):
            by_ref[item["ref"]] = item
    refs = [v["ref"] for v in sheet["verses"]]
    found += [f"{ref}: not a verse of this passage" for ref in by_ref if ref not in refs]
    for verse in sheet["verses"]:
        item = by_ref.get(verse["ref"])
        if item is None:
            found.append(f"{verse['ref']}: the verse is missing from the fill file")
            continue
        glosses = item.get("glosses")
        words = len(verse["trace"])
        if (not isinstance(glosses, list) or len(glosses) != words
                or not all(isinstance(g, str) for g in glosses)):
            found.append(f"{verse['ref']}: `glosses` must be a list of {words} strings, one per "
                         "word of the trace, in the trace's order")
        else:
            for token, gloss in zip(verse["trace"], glosses):
                token["gloss"] = gloss
        for key in FILL_FIELDS:
            if key in item:
                verse[key] = item[key]
    return sheet, found


def _accept(passage, agent, pilot, original, root):
    """Merge and check the fill file. On success the merged worksheet replaces the empty one
    and the term-list additions are appended. Returns the problems, [] when it passes."""
    try:
        fill = store.read_json(fill_path(agent, passage, pilot))
    except (ValueError, OSError) as error:
        return [f"the fill file is not valid JSON: {error}"]
    if fill is None:
        return ["the fill file was not written"]
    sheet, found = merge_fill(original, fill)
    if found:
        return found
    found = problems(sheet, json.loads(original))
    if found:
        return found
    store.write_json(workspace_path(agent, passage, pilot), sheet)
    addition = fill.get("term_list")
    if isinstance(addition, str) and addition.strip():
        term_list = root / "term-list.md"
        old = term_list.read_text(encoding="utf-8-sig") if term_list.exists() else TERM_LIST
        workspace.put(root, "term-list.md",
                      f"{old.rstrip()}\n\n## {passage['id']}\n\n{addition.strip()}\n")
    return []


def _prefix(root, passage, original):
    """Shared files first (the same for all seven translators), then this translator's own."""
    pid = passage["id"]
    empty = json.loads(original)
    empty.pop("profile", None)  # the one field that differs between translators
    references = sorted(p.name for p in (root / "references").glob("*.md"))
    return workspace.prefix(root, [
        "SKILL.md", *[f"references/{name}" for name in references], f"aids/{pid}.md",
        (f"passages/{pid}.json (the empty worksheet, as you will see it)",
         json.dumps(empty, ensure_ascii=False, separators=(",", ":"))),
        "profile.md", "term-list.md"])


def _draft_passage(agent, passage, pilot, root, aids, run):
    """Draft one passage. Return [] when it passes, else the remaining problems."""
    pid = passage["id"]
    if draft_path(agent, passage, pilot).exists():
        return []
    original = pristine(passage, agent)
    sheet, fill = workspace_path(agent, passage, pilot), fill_path(agent, passage, pilot)
    relative = f"passages/{pid}.json"
    if sheet.exists():
        try:
            store.read_json(sheet)
        except ValueError:
            sheet.unlink()  # an interrupted write; start this passage again
    if sheet.exists() and sheet.read_text(encoding="utf-8-sig") != original:
        if not file_problems(sheet, original):
            return []  # merged and checked in an earlier run
    workspace.put(root, relative, original)
    workspace.put(root, f"aids/{pid}.md", aids(passage))
    found = []
    if fill.exists():  # a run that stopped before the check
        found = _accept(passage, agent, pilot, original, root)
        if not found:
            return []
    task = store.prompt("draft", passage_id=pid, spec=store.passage_spec(passage))
    log = store.data_root(pilot) / "runs.jsonl"
    for _ in range(1 + RETURNS):
        note = ""
        if found:
            note = (f"\n\nThe fill file `passages/{pid}.fill.json` was rejected. Fix these "
                    "problems in that file (it is still there; rewrite it whole).\n- "
                    + "\n- ".join(found[:60]))
        before = fill.read_bytes() if fill.exists() else None
        try:
            run(root, task + note, label=f"draft {agent} {pid}", log_path=log,
                prefix=_prefix(root, passage, original))
        except BaseException:
            if before is None:  # a failed turn never counts as output
                fill.unlink(missing_ok=True)
            else:
                fill.write_bytes(before)
            raise
        found = _accept(passage, agent, pilot, original, root)
        if not found:
            return []
    return found


def _draft_agent(agent, passages, pilot, aids, run):
    """All passages for one agent, in order. Return None, or why the agent stopped."""
    pid = "setup"
    try:
        root = workspace.prepare("draft", agent, "translator", pilot)
        if not (root / "term-list.md").exists():
            workspace.put(root, "term-list.md", TERM_LIST)
        for passage in passages:
            pid = passage["id"]
            # Later passages depend on this one's term list, so a failure ends the agent's run.
            found = _draft_passage(agent, passage, pilot, root, aids, run)
            if found:
                return (f"{agent} stopped at {pid} after {RETURNS} returns:\n  - "
                        + "\n  - ".join(found[:20]))
            print(f"{agent} {pid}: passes", flush=True)
    except runner.UsageLimitReached:
        raise  # the whole command stops, not just this agent
    except Exception as error:  # one agent's failure must not stop the other six
        return f"{agent} stopped at {pid}: {error}"
    return None


def uncommitted_profiles():
    """Principle II: profiles are committed before drafting. Temp profile folders are not checked."""
    if not config.PROFILES.is_relative_to(config.REPO):
        return []
    done = subprocess.run(["git", "status", "--porcelain", "--", str(config.PROFILES)],
                          cwd=config.REPO, capture_output=True, text=True)
    if done.returncode:
        return ["could not check profiles with git"]
    return [line[3:] for line in done.stdout.splitlines()]


def main(argv=None, run=None):
    args = store.parser("Draft passages with all seven translators.").parse_args(argv)
    run = run or runner.run_turn
    if args.pilot and not args.selectors:
        print("Refusing to draft: --pilot needs a passage or chapter, or it would draft the book")
        return 1
    passages = store.select_passages(args.selectors)
    missing = [a for a in config.AGENTS if not (config.PROFILES / f"{a}.md").is_file()]
    if missing:
        print(f"Refusing to draft: missing profile files for {', '.join(missing)}")
        return 1
    if uncommitted_profiles():
        print("Refusing to draft: commit the approved profiles first:", uncommitted_profiles())
        return 1
    refused = record_start(args.pilot)
    if refused:
        print("Refusing to draft:\n- " + "\n- ".join(refused))
        return 1

    store.skill()  # set up the import path before any thread needs it
    lexicon = importlib.import_module("pipeline.lexicon")
    cache, lock = {}, threading.Lock()

    def aids(passage):
        with lock:
            if passage["id"] not in cache:
                cache[passage["id"]] = lexicon.passage_aids(store.passage_refs(passage))
            return cache[passage["id"]]

    stopped = threading.Event()

    def guarded(*a, **k):
        """After one turn hits the usage limit, no other turn starts."""
        if stopped.is_set():
            raise runner.UsageLimitReached("another turn hit the usage limit")
        try:
            return run(*a, **k)
        except runner.UsageLimitReached:
            stopped.set()
            raise

    with ThreadPoolExecutor(max_workers=config.MAX_PARALLEL) as pool:
        results = list(pool.map(
            lambda agent: _draft_agent(agent, passages, args.pilot, aids, guarded),
            config.AGENTS))
    failures = [r for r in results if r]
    for failure in failures:
        print(failure)
    print(f"{len(config.AGENTS) - len(failures)} of {len(config.AGENTS)} agents finished "
          f"{len(passages)} passage(s).")
    return 1 if failures else 0
