"""Per-role agent folders holding only what contracts/agent-roles.md allows."""
import shutil
from pathlib import Path

from pipeline import config, store

ROLES = ("translator", "moderator", "reviewer")


def folder(stage, name, pilot=False):
    """WORKSPACE_ROOT/<main|pilot>/<stage>/<name>. Stages never share a folder."""
    return config.WORKSPACE_ROOT / ("pilot" if pilot else "main") / stage / name


def put(root, relpath, content):
    """Place a file in a workspace. `content` is text, or a Path to copy."""
    target = Path(root) / relpath
    target.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, Path):
        shutil.copyfile(content, target)
    else:
        target.write_text(content, encoding="utf-8", newline="\n")
    return target


def put_aids(root, passages):
    """aids/<passage>.md, the lexicon entries and concordance, for each passage given."""
    from pipeline import lexicon
    for passage in passages:
        put(root, f"aids/{passage['id']}.md",
            lexicon.passage_aids(store.passage_refs(passage)))


def prepare(stage, name, role, pilot=False):
    """Create or refresh a workspace with the role's standing files and return its path.

    translator: own profile.md, the skill, Greek text, apparatus, reference texts.
    moderator, reviewer: the skill's references, Greek text, apparatus, tags, reference texts.
    Passage files (worksheet, lexicon, drafts, record) are added by the caller with put().
    Files already in the folder, such as a translator's term list, are kept.
    """
    if role not in ROLES:
        raise ValueError(role)
    root = folder(stage, name, pilot)
    root.mkdir(parents=True, exist_ok=True)
    put(root, "source/sblgnt_Matt.txt", config.SOURCE / "sblgnt_Matt.txt")
    put(root, "source/sblgnt_Matt_apparatus.txt", config.SOURCE / "sblgnt_Matt_apparatus.txt")
    if role == "translator":
        put(root, "profile.md", store.profile_text(name))
        put(root, "SKILL.md", config.SKILL / "SKILL.md")
    else:
        put(root, "source/61-Mt-morphgnt.txt", config.SOURCE / "tagging" / "61-Mt-morphgnt.txt")
    for reference in (config.SKILL / "references").glob("*.md"):
        put(root, f"references/{reference.name}", reference)
    for destination, source in config.REFERENCE_DIRS.items():
        if source.is_dir() and not (root / destination).is_dir():
            shutil.copytree(source, root / destination)
    return root


HEADER = ("The main files of your folder follow, so you need not open them. Use Read, Grep or "
          "Glob only for something not shown here, such as a lookup in `source/` or `reference/`.\n\n")


def prefix(root, items):
    """Text to send ahead of a task. `items` are paths in the folder or (name, text) pairs.

    Put what several turns share first and what belongs to one role last: turns that begin with
    the same text can share the prompt cache. A path that is not there is skipped."""
    parts = [HEADER]
    for item in items:
        if isinstance(item, tuple):
            name, text = item
        else:
            path = Path(root) / item
            if not path.is_file():
                continue
            name, text = item, path.read_text(encoding="utf-8-sig")
        parts.append(f'<file path="{name}">\n{text.rstrip()}\n</file>\n\n')
    return "".join(parts)
