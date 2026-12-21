"""Shared helpers: data locations, JSON files, passages and verse references."""
import argparse
import json
import os
import sys
from pathlib import Path

from pipeline import config

ABSENT_REFS = ("17:21", "18:11", "23:14")


def skill():
    """The skill's `common` module (load_text, load_tags, load_apparatus, ABSENT, ...)."""
    scripts = str(config.SKILL / "scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    import common
    return common


def data_root(pilot=False):
    """translations/matthew, or its pilot/ subfolder for rehearsal output."""
    return config.TRANSLATION / "pilot" if pilot else config.TRANSLATION


def read_json(path, default=None):
    path = Path(path)
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_text(path, text):
    """Atomic UTF-8 write, so an interrupted run never leaves half a file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def write_json(path, data):
    write_text(path, json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def ref_key(ref):
    chapter, verse = ref.split(":")
    return int(chapter), int(verse)


def load_passages():
    """[{"id": "ch05-01", "first": "5:1", "last": "5:12"}, ...] in book order."""
    data = read_json(config.TRANSLATION / "passages.json")
    if data is None:
        sys.exit("passages.json is missing: run `python -m pipeline passages`")
    return data["passages"]


def chapter_of(passage):
    return ref_key(passage["first"])[0]


def chapter_name(chapter):
    return f"ch{chapter:02d}"


def passage_refs(passage):
    """Every verse reference in a passage, including absent verses."""
    chapter, first = ref_key(passage["first"])
    _, last = ref_key(passage["last"])
    return [f"{chapter}:{v}" for v in range(first, last + 1)]


def passage_spec(passage):
    """The range string worksheet.py accepts, e.g. '5:1-12'."""
    return f"{passage['first']}-{ref_key(passage['last'])[1]}"


def select_passages(selectors):
    """No selector: all. Otherwise chapter numbers ('5') and/or passage ids ('ch05-01')."""
    passages = load_passages()
    if not selectors:
        return passages
    chosen = [p for p in passages
              if p["id"] in selectors or str(chapter_of(p)) in selectors]
    if not chosen:
        sys.exit(f"No passages match {selectors}")
    return chosen


def parser(description):
    """Common arguments of pipeline commands."""
    p = argparse.ArgumentParser(description=description)
    p.add_argument("selectors", nargs="*", help="chapter numbers or passage ids; default all")
    p.add_argument("--pilot", action="store_true", help="work under translations/matthew/pilot/")
    return p


def profile_text(agent):
    return (config.PROFILES / f"{agent}.md").read_text(encoding="utf-8-sig")


def prompt(name, **values):
    """A prompt template from pipeline/prompts/<name>.md; {{key}} is replaced."""
    text = (config.PROMPTS / f"{name}.md").read_text(encoding="utf-8-sig")
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", str(value))
    return text
