"""Comparison, with a fake freeze module and a fake moderator. No real agent turns."""
import contextlib
import io
import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

from pipeline import compare, config, store

PASSAGE = {"id": "ch17-01", "first": "17:20", "last": "17:22"}


def sheets(renderings):
    """{agent: sheet}; `renderings` maps ref to a string or a list of seven strings."""
    out = {}
    for i, agent in enumerate(config.AGENTS):
        verses = []
        for ref, text in renderings.items():
            verses.append({"ref": ref, "greek": "", "literal": "", "ambiguities": [], "notes": [],
                           "variants": [], "absent_from_base_text": ref in store.ABSENT_REFS,
                           "rendering": text if isinstance(text, str) else text[i]})
        out[agent] = {"verses": verses}
    return out


class Project(unittest.TestCase):
    """Temporary translation and workspace folders, and a fake pipeline.freeze."""

    passage = PASSAGE
    frozen = True

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for name, value in (("TRANSLATION", self.root / "data"),
                            ("WORKSPACE_ROOT", self.root / "work"), ("REFERENCE_DIRS", {})):
            patcher = mock.patch.object(config, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        store.write_json(config.TRANSLATION / "passages.json", {"passages": [self.passage]})
        self.drafts = {}

        def load_frozen(passage, pilot=False):
            if not self.frozen:
                raise RuntimeError("drafts are not frozen")
            return self.drafts

        fake = types.ModuleType("pipeline.freeze")
        fake.load_frozen = load_frozen
        patcher = mock.patch.dict(sys.modules, {"pipeline.freeze": fake})
        patcher.start()
        self.addCleanup(patcher.stop)

    def quietly(self, function, *args, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()) as self.out:
            return function(*args, **kwargs)


class CompareTests(Project):
    def setUp(self):
        super().setUp()
        self.drafts = sheets({"17:20": "He said to them.", "17:21": "",
                              "17:22": ["They met."] * 6 + ["They gathered."]})
        self.calls = []

    def moderator(self, folder, task, out_name, *, label, log_path=None, validate=None, prefix=""):
        ask = json.loads((folder / "passage" / "ask.json").read_text(encoding="utf-8"))
        self.calls.append([v["ref"] for v in ask["verses"]])
        data = {"entries": [{"ref": "17:22", "label": "meaning", "difference": "The verb sense.",
                             "points": [{"question": "συστρεφομένων?",
                                         "choices": ["met", "gathered"]}]}]}
        self.assertEqual(validate(data), [])
        return data

    def test_refuses_unfrozen_drafts(self):
        self.frozen = False
        self.assertEqual(self.quietly(compare.main, [], ask=self.moderator), 1)
        self.assertEqual(self.calls, [])
        self.assertFalse((config.TRANSLATION / "comparison").exists())

    def test_identical_and_absent_are_marked_by_script(self):
        entries = compare.script_entries(store.passage_refs(PASSAGE), self.drafts)
        self.assertEqual([e["label"] for e in entries], ["identical", "absent", None])

    def test_spacing_alone_is_identical_but_brackets_are_not(self):
        same = sheets({"5:1": ["A  b."] + ["A b."] * 6})
        other = sheets({"5:1": ["A [b]."] + ["A b."] * 6})
        self.assertEqual(compare.script_entries(["5:1"], same)[0]["label"], "identical")
        self.assertIsNone(compare.script_entries(["5:1"], other)[0]["label"])

    def test_writes_comparison_and_skips_finished_work(self):
        self.assertEqual(self.quietly(compare.main, [], ask=self.moderator), 0)
        self.assertEqual(self.quietly(compare.main, [], ask=self.moderator), 0)
        self.assertEqual(self.calls, [["17:22"]])
        data = store.read_json(config.TRANSLATION / "comparison" / "ch17.json")
        self.assertEqual(data["entries"][2]["points"][0]["id"], "p1")
        self.assertEqual(len(data["entries"][2]["renderings"]), 7)
        report = (config.TRANSLATION / "comparison" / "ch17.md").read_text(encoding="utf-8")
        self.assertIn("| literary | They gathered. |", report)

    def test_moderator_must_give_a_meaning_verse_two_choices(self):
        data = {"entries": [{"ref": "5:1", "label": "meaning", "difference": "x", "points": [
            {"question": "q", "choices": ["only"]}]}]}
        self.assertTrue(compare.check_labels(["5:1"])(data))


if __name__ == "__main__":
    unittest.main()
