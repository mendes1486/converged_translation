"""Freeze the drafts: copy them into the repository and record their checksums.

All or nothing: every passage in scope needs a passing draft from all seven translators. A frozen
file is never replaced with different content. The checksums are of the bytes on disk; the
repository's .gitattributes keeps git from converting line endings under translations/.
"""
import hashlib
import json
import os

from pipeline import config, draft, store


def drafts_dir(pilot=False):
    return store.data_root(pilot) / "drafts"


def _manifest(pilot):
    return store.read_json(drafts_dir(pilot) / "manifest.json", {"files": {}})["files"]


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _name(path, pilot):
    return path.relative_to(drafts_dir(pilot)).as_posix()


def load_frozen(passage, pilot=False):
    """{agent: sheet} for one passage; RuntimeError unless all seven are frozen and unchanged."""
    files = _manifest(pilot)
    sheets, bad = {}, []
    for agent in config.AGENTS:
        path = draft.draft_path(agent, passage, pilot)
        name = _name(path, pilot)
        if name not in files or not path.is_file():
            bad.append(f"{name}: not frozen or missing")
            continue
        data = path.read_bytes()
        if _digest(data) != files[name]:
            bad.append(f"{name}: checksum differs")
            continue
        sheets[agent] = json.loads(data.decode("utf-8-sig"))
    if bad:
        raise RuntimeError(f"{passage['id']}: " + "; ".join(bad))
    return sheets


def verify(pilot=False):
    """Problems with the frozen drafts: missing, changed or unlisted files."""
    root, files = drafts_dir(pilot), _manifest(pilot)
    found = []
    for name, digest in sorted(files.items()):
        path = root / name
        if not path.is_file():
            found.append(f"{name}: missing")
        elif _digest(path.read_bytes()) != digest:
            found.append(f"{name}: checksum differs")
    for path in sorted(root.glob("*/*/*.json")):
        if _name(path, pilot) not in files:
            found.append(f"{_name(path, pilot)}: not in the manifest")
    return found


def _collect(passage, agent, pilot, files):
    """(bytes to freeze, or None if nothing to copy; problems) for one draft."""
    target = draft.draft_path(agent, passage, pilot)
    source = draft.workspace_path(agent, passage, pilot)
    name = _name(target, pilot)
    working = source.read_bytes() if source.is_file() else None
    if name in files:
        if not target.is_file() or _digest(target.read_bytes()) != files[name]:
            return None, [f"{name}: the frozen file is missing or its checksum differs"]
        if working is not None and _digest(working) != files[name]:
            return None, [f"{name}: the workspace draft differs from the frozen file; "
                          "frozen files are never replaced"]
        return None, []
    if working is None:
        return None, [f"{name}: no draft"]
    # A file not in the manifest may be left over from an interrupted freeze.
    if target.is_file() and target.read_bytes() != working:
        return None, [f"{name}: a different file, not in the manifest, is already there"]
    found = draft.file_problems(source, draft.pristine(passage, agent))
    return working, [f"{name}: {problem}" for problem in found]


def main(argv=None):
    args = store.parser("Freeze the drafts of all seven translators.").parse_args(argv)
    passages = store.select_passages(args.selectors)
    root = drafts_dir(args.pilot)
    files = dict(_manifest(args.pilot))
    meta = store.read_json(store.data_root(args.pilot) / "drafts-meta.json")
    found = draft.changed_since_start(meta) if meta else []
    new = {}
    for passage in passages:
        for agent in config.AGENTS:
            data, bad = _collect(passage, agent, args.pilot, files)
            found += bad
            if data is not None:
                new[draft.draft_path(agent, passage, args.pilot)] = data
    if found:
        print(f"Nothing frozen; {len(found)} problem(s):\n- " + "\n- ".join(found[:60]))
        return 1

    for path, data in new.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_bytes(data)
        os.replace(tmp, path)
        files[_name(path, args.pilot)] = _digest(data)
    store.write_json(root / "manifest.json", {"files": dict(sorted(files.items()))})
    print(f"Froze {len(new)} draft(s); {len(files)} in the manifest.")
    return 0
