"""Drafting with a fake agent turn and temporary folders; no `claude` is run."""
import contextlib
import io
import json
import sys
import tempfile
import threading
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pipeline import config, draft, runner, store  # noqa: E402

store.skill()  # before any test redirects stdout: the skill module reconfigures it on import

PASSAGES = [{"id": "ch01-01", "first": "1:1", "last": "1:2"},
            {"id": "ch01-02", "first": "1:3", "last": "1:3"}]


def fill(path):
    """What a well-behaved translator does to a worksheet."""
    sheet = json.loads(path.read_text(encoding="utf-8"))
    for verse in sheet["verses"]:
        for token in verse["trace"]:
            token["gloss"] = "g"
        verse.update(literal="literal", rendering="Rendering [of it].", self_check="checked",
                     supplied=[{"text": "of it", "reason": "sense"}],
                     variants=[{"unit": "u", "note": "n"}])
    path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        lexicon = types.ModuleType("pipeline.lexicon")
        lexicon.passage_aids = lambda refs: "aids for " + ", ".join(refs)
        for patch in (
                mock.patch.object(config, "TRANSLATION", self.tmp / "translation"),
                mock.patch.object(config, "WORKSPACE_ROOT", self.tmp / "workspaces"),
                mock.patch.object(config, "PROFILES", self.tmp / "profiles"),
                mock.patch.object(config, "REFERENCE_DIRS", {}),
                mock.patch.dict(sys.modules, {"pipeline.lexicon": lexicon})):
            patch.start()
            self.addCleanup(patch.stop)
        for agent in config.AGENTS:
            store.write_text(config.PROFILES / f"{agent}.md", f"profile of {agent}\n")
        store.write_json(config.TRANSLATION / "passages.json", {"passages": PASSAGES})
        self.calls = []
        self.lock = threading.Lock()

    def turn(self, behave, folder, task, *, label, log_path=None):
        _, agent, pid = label.split()
        with self.lock:
            self.calls.append((agent, pid, task))
        path = Path(folder) / "passages" / f"{pid}.json"
        if behave:
            behave(agent, pid, path)
        else:
            fill(path)

    def run_draft(self, behave=None, argv=()):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            status = draft.main(list(argv),
                                run=lambda *a, **k: self.turn(behave, *a, **k))
        return status, out.getvalue()

    def calls_for(self, agent):
        return [(pid, task) for a, pid, task in self.calls if a == agent]


class DraftTest(Base):
    def test_drafts_in_order_and_skips_passing_drafts(self):
        status, out = self.run_draft()
        self.assertEqual(status, 0, out)
        for agent in config.AGENTS:
            self.assertEqual([p for p, _ in self.calls_for(agent)], ["ch01-01", "ch01-02"])
        root = config.WORKSPACE_ROOT / "main" / "draft" / "catholic"
        self.assertEqual((root / "aids" / "ch01-02.md").read_text(encoding="utf-8"),
                         "aids for 1:3")
        self.assertFalse((config.TRANSLATION / "drafts").exists())
        meta = store.read_json(config.TRANSLATION / "drafts-meta.json")
        self.assertEqual(meta["model"], config.MODEL)
        self.assertEqual(set(meta["profiles"]), set(config.AGENTS))
        (root / "term-list.md").write_text("mine", encoding="utf-8")
        self.calls.clear()
        self.assertEqual(self.run_draft()[0], 0)
        self.assertEqual(self.calls, [])
        self.assertEqual((root / "term-list.md").read_text(encoding="utf-8"), "mine")

    def test_failure_is_returned_three_times_then_only_that_agent_stops(self):
        def behave(agent, pid, path):
            if agent != "orthodox":
                fill(path)
        status, out = self.run_draft(behave)
        self.assertEqual(status, 1)
        calls = self.calls_for("orthodox")
        self.assertEqual([p for p, _ in calls], ["ch01-01"] * 4)
        self.assertNotIn("rejected", calls[0][1])
        self.assertIn("tokens without a gloss", calls[1][1])
        self.assertIn("orthodox stopped at ch01-01", out)
        self.assertEqual(len(self.calls_for("catholic")), 2)

    def test_altered_source_fields_are_rejected(self):
        original = draft.pristine(PASSAGES[0], "catholic")
        path = self.tmp / "sheet.json"
        for change in (lambda s: s.update(passage="1:1-3"),
                       lambda s: s.update(profile="other"),
                       lambda s: s["verses"][0].update(ref="1:9"),
                       lambda s: s["verses"][0].update(greek="x"),
                       lambda s: s["verses"][0]["trace"][0].update(matthew_count=999),
                       lambda s: s["verses"][0]["trace"].pop(),
                       lambda s: s["verses"].append(dict(s["verses"][0]))):
            path.write_text(original, encoding="utf-8")
            fill(path)
            sheet = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(draft.problems(sheet, json.loads(original)), [])
            change(sheet)
            self.assertTrue(draft.problems(sheet, json.loads(original)))

    def test_failed_turn_output_is_discarded(self):
        def behave(agent, pid, path):
            fill(path)
            if agent == "classicist":
                raise runner.TurnFailed("usage limit")
        status, out = self.run_draft(behave)
        self.assertEqual(status, 1)
        self.assertIn("usage limit", out)
        sheet = draft.workspace_path("classicist", PASSAGES[0])
        self.assertEqual(sheet.read_text(encoding="utf-8"),
                         draft.pristine(PASSAGES[0], "classicist"))

    def test_refuses_missing_profile(self):
        (config.PROFILES / "literary.md").unlink()
        status, out = self.run_draft()
        self.assertEqual(status, 1)
        self.assertIn("literary", out)
        self.assertEqual(self.calls, [])

    def test_refuses_changed_profile(self):
        self.assertEqual(self.run_draft(argv=["ch01-01"])[0], 0)
        store.write_text(config.PROFILES / "literary.md", "rewritten\n")
        self.calls.clear()
        status, out = self.run_draft()
        self.assertEqual(status, 1)
        self.assertIn("literary changed", out)
        self.assertEqual(self.calls, [])

    def test_pilot_uses_its_own_folders(self):
        self.assertEqual(self.run_draft(argv=["ch01-02", "--pilot"])[0], 0)
        self.assertTrue((config.TRANSLATION / "pilot" / "drafts-meta.json").is_file())
        self.assertFalse((config.TRANSLATION / "drafts-meta.json").exists())


if __name__ == "__main__":
    unittest.main()
