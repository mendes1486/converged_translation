"""The whole pipeline on one short passage, in pilot mode, through the real command line.

Only the model turn is faked (runner.run_turn); worksheet.py, check_record.py, the lexicon, the
freeze and every stage are the real ones. `claude` can never be started from here.
"""
import contextlib
import io
import json
import re
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

from pipeline import __main__ as cli
from pipeline import config, finalize, runner, store

PID = "ch05-01"
PASSAGE = {"id": PID, "first": "5:1", "last": "5:4"}
AGENTS = config.AGENTS


def per_agent(agent, choices, counts):
    spread = [choice for choice, count in zip(choices, counts) for _ in range(count)]
    return spread[AGENTS.index(agent)]


def drafted(agent, ref):
    """5:1 identical, 5:2 wording only, 5:3 and 5:4 differ in meaning."""
    return {"5:1": "He went up the mountain.",
            "5:2": per_agent(agent, ["He taught them, saying:", "He began to teach them:"], (4, 3)),
            "5:3": per_agent(agent, ["Blessed are the poor in spirit.",
                                     "Happy are the poor in spirit."], (4, 3)),
            "5:4": per_agent(agent, ["Blessed are the mourners.", "Happy are the grieving.",
                                     "Fortunate are those who mourn."], (3, 2, 2))}[ref]


POINTS = {"5:3": ("Whose spirit?", ["their own spirit", "the Holy Spirit"]),
          "5:4": ("What mourning?", ["grief for loss", "grief for sin", "grief for Israel"])}


class Model:
    """Writes the files a turn must write, from what is in its workspace."""

    def __init__(self):
        self.labels = []
        self.lock = threading.Lock()
        self.flags = {"5:2": ["The vote missed the participle.", True]}

    def __call__(self, folder, task, *, label, log_path=None, **_):
        folder = Path(folder)
        with self.lock:
            self.labels.append(label)
        words = label.split()
        if words[0] == "draft":
            self.draft(words[1], folder / "passages" / f"{words[2]}.json")
            return {}
        out = re.search(r"Write your answer as JSON to `([^`]+)`", task)[1]
        stage = words[0] if words[0] != "recompose" else "compose"
        data = getattr(self, stage)(folder, words)
        (folder / out).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return {}

    @staticmethod
    def read(folder, name):
        return json.loads((folder / name).read_text(encoding="utf-8"))

    def draft(self, agent, path):
        sheet = json.loads(path.read_text(encoding="utf-8"))
        path.with_name(path.stem + ".fill.json").write_text(json.dumps({"verses": [
            {"ref": verse["ref"], "glosses": ["gloss"] * len(verse["trace"]),
             "literal": "literal", "rendering": drafted(agent, verse["ref"]),
             "self_check": "checked", "aids": ["Dodson"],
             "variants": [{"unit": "u", "note": "editions differ"}]}
            for verse in sheet["verses"]]}, ensure_ascii=False), encoding="utf-8")

    def compare(self, folder, words):
        entries = []
        for verse in self.read(folder, "passage/ask.json")["verses"]:
            point = POINTS.get(verse["ref"])
            entries.append({
                "ref": verse["ref"], "label": "meaning" if point else "wording",
                "difference": "They differ.",
                "points": [{"question": point[0], "choices": point[1]}] if point else []})
        return {"entries": entries}

    def discuss(self, folder, words):
        step, name = words[2], words[3]
        asked = self.read(folder, "passage/ask.json")
        assert (folder / "aids" / f"{PID}.md").is_file(), f"no lexicon aids: {words}"
        if step == "raise":
            return {"challenges": [], "confirmed": [
                v["ref"] for v in asked["verses"] if v["label"] == "identical"]}
        if step == "propose":
            return {"proposals": [{"ref": v["ref"], "rendering": v["drafts"][0], "reason": "Greek"}
                                  for v in asked["verses"]]}
        if step == "vote":
            return {"votes": [{"ref": v["ref"], "option": "o1", "reason": "r"}
                              for v in asked["verses"]]}
        if step == "judge":
            return {"points": [{"ref": p["ref"], "point": p["point"], "new_argument": False,
                                "note": "nothing new", "rationale": "Greek evidence."}
                               for p in asked["points"]]}
        positions = []
        for point in asked["points"]:
            choice = "c1"
            if point["ref"] == "5:3" and point["round"] == 1:
                choice = per_agent(name, ["c1", "c2"], (4, 3))
            if point["ref"] == "5:4":
                choice = per_agent(name, ["c1", "c2", "c3"], (3, 2, 2))
            positions.append({"ref": point["ref"], "point": point["point"], "choice": choice,
                              "argument": "a", "evidence": "e", "assumption": "1",
                              "change_reason": "the dative" if point["round"] > 1 else ""})
        return {"positions": positions}

    def compose(self, folder, words):
        assert (folder / "aids" / f"{PID}.md").is_file()
        sheet = self.read(folder, "worksheet.json")
        fixed = {d["ref"]: d.get("fixed_rendering")
                 for d in self.read(folder, "decisions.json")}
        for verse in sheet["verses"]:
            for token in verse["trace"]:
                token["gloss"] = f"gloss {verse['ref']}"
            ending = " (as signed)" if words[0] == "signoff" else ""
            verse.update(literal="literal", self_check="checked",
                         rendering=fixed[verse["ref"]] or f"Composed {verse['ref']}{ending}.",
                         variants=[{"unit": "u", "note": "editions differ"}],
                         ambiguities=[{"words": "w", "options": ["x", "y"], "choice": "x",
                                       "reason": "context"}], aids=["Dodson"])
        return sheet

    signoff = compose

    def confirm(self, folder, words):
        return {"votes": [{"ref": v["ref"], "confirms": True, "problem": ""}
                          for v in self.read(folder, "record.json")["verses"]]}

    def consistency(self, folder, words):
        assert (folder / "aids" / f"{PID}.md").is_file()
        if words[1] == "vote":
            return {"votes": [{"id": p["id"], "approve": True, "reason": "same Greek"}
                              for p in self.read(folder, "proposals.json")]}
        candidates = self.read(folder, "candidates.json")
        if words[2] != "1":
            return {"proposals": []}
        return {"proposals": [{
            "candidate": candidates[0]["id"], "subject": "a repeated word", "reason": "one sense",
            "verses": [{"ref": "5:3", "rendering": "Consistent 5:3.", "supplied": []}]}]}

    def review(self, folder, words):
        assert (folder / "aids" / f"{PID}.md").is_file()
        answers = []
        for verse in self.read(folder, "records.json")["verses"]:
            flag = self.flags.pop(verse["ref"], None)
            answers.append({"ref": verse["ref"], "result": "flag" if flag else "ok",
                            "concern": flag[0] if flag else "",
                            "new_argument": bool(flag and flag[1]),
                            "point": "wording" if flag else ""})
        return {"verses": answers}


class EndToEndTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)
        self.model = Model()
        store.skill()  # before stdout is redirected: the skill module reconfigures it
        for target, name, value in (
                (config, "TRANSLATION", self.tmp / "matthew"),
                (config, "WORKSPACE_ROOT", self.tmp / "work"),
                (config, "PROFILES", self.tmp / "profiles"),
                (config, "REFERENCE_DIRS", {}),
                (runner, "run_turn", self.model),
                (runner, "command", mock.Mock(side_effect=AssertionError("a real turn")))):
            patcher = mock.patch.object(target, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        for agent in AGENTS:
            store.write_text(config.PROFILES / f"{agent}.md", f"version: 1\n{agent}\n")
        self.root = config.TRANSLATION / "pilot"

    def command(self, *argv, expect=0):
        stream = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        with contextlib.redirect_stdout(stream), mock.patch("sys.argv", ["pipeline"]):
            status = cli.main(list(argv))
        stream.flush()
        output = stream.buffer.getvalue().decode("utf-8")
        self.assertEqual(status, expect, f"{argv}: {output}")
        return output

    def pilot(self, name, **kwargs):
        return self.command(name, "--pilot", PID, **kwargs)

    def entry(self, ref, point):
        entries = finalize.chapter_entries("discussion", 5, True)
        return next(e for e in entries if (e["ref"], e["point"]) == (ref, point))

    def verse(self, ref):
        sheet = store.read_json(finalize.verse_path(PASSAGE, True))
        return next(v for v in sheet["verses"] if v["ref"] == ref)

    def answer(self, answer):
        """Fill every empty block of the sign-off file, as the maintainer would."""
        path = self.root / "signoff" / "ch05.md"
        text = path.read_text(encoding="utf-8")
        text = text.replace("Signed by:\n\n## ", "Signed by: A Person\n\n## ", 1)
        store.write_text(path, text.replace("Choice:\nReason:", f"Choice: {answer}\nReason: why"))

    def test_draft_to_publication(self):
        self.command("passages")
        store.write_json(config.TRANSLATION / "passages.json", {"passages": [PASSAGE]})

        self.pilot("draft")
        self.pilot("compare", expect=1)  # not frozen yet
        self.pilot("freeze")
        self.pilot("render")
        self.pilot("compare")
        self.pilot("discuss")

        self.assertEqual(self.entry("5:1", "confirm")["decision"]["method"], "unanimous")
        self.assertEqual(self.entry("5:2", "wording")["decision"]["method"], "majority")
        agreed = self.entry("5:3", "p1")
        self.assertEqual((agreed["decision"]["status"], len(agreed["rounds"])), ("agreed", 3))
        self.assertEqual(self.entry("5:4", "p1")["decision"]["status"], "disputed")
        turns = len(self.model.labels)
        self.pilot("discuss")
        self.assertEqual(len(self.model.labels), turns, "finished work costs no turns")

        self.pilot("finalize")
        self.pilot("consistency")
        self.assertEqual(self.verse("5:3")["rendering"], "Consistent 5:3.")
        self.pilot("review")
        self.assertIn("reopened", self.entry("5:2", "wording"))
        self.assertEqual(self.entry("5:2", "wording")["decision"]["status"], "agreed")

        self.pilot("signoff", expect=1)
        self.pilot("publish", expect=1)
        self.answer("B")  # not the provisional choice, so the verse is composed again
        self.assertIn("run `review`", self.pilot("signoff"))
        self.assertEqual(self.verse("5:4")["rendering"], "Composed 5:4 (as signed).")
        self.assertIn("5:4: no review of the current text", self.pilot("publish", expect=1))

        self.model.flags["5:4"] = ["The new wording loses the article.", True]
        self.pilot("review")
        self.pilot("signoff", expect=1)  # a new block; the earlier answer stays
        text = (self.root / "signoff" / "ch05.md").read_text(encoding="utf-8")
        self.assertIn("Choice: B", text)
        self.assertIn("## 5:4 recheck ", text)
        self.answer("keep")
        self.pilot("signoff")
        self.assertIn("published to", self.pilot("publish"))
        self.assertIn("published 4", self.pilot("status"))

        published = (self.root / "final" / "matthew.md").read_text(encoding="utf-8")
        for expected in ("Composed 5:4 (as signed).", "**(disputed)**", "Ambiguity, w",
                         "## Aids consulted", "not for publication"):
            self.assertIn(expected, published)
        record = (self.root / "final" / "discussion" / "ch05.md").read_text(encoding="utf-8")
        self.assertIn("The new wording loses the article.", record)
        self.assertFalse((config.TRANSLATION / "final").exists())
        self.assertEqual(list(self.root.glob("discussion/pending/*")), [])


if __name__ == "__main__":
    unittest.main()
