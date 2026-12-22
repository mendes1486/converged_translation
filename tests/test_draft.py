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


def fill_data(sheet):
    """What a well-behaved translator writes: only the fields it fills."""
    return {"verses": [
        {"ref": verse["ref"], "glosses": ["g"] * len(verse["trace"]), "literal": "literal",
         "rendering": "Rendering [of it].", "self_check": "checked",
         "supplied": [{"text": "of it", "reason": "sense"}],
         "variants": [{"unit": "u", "note": "n"}]} for verse in sheet["verses"]],
        "term_list": "| x | y | | |"}


def fill(path):
    """Write the fill file for the worksheet at `path`."""
    sheet = json.loads(path.read_text(encoding="utf-8"))
    path.with_name(path.stem + ".fill.json").write_text(
        json.dumps(fill_data(sheet), ensure_ascii=False), encoding="utf-8")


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

    def turn(self, behave, folder, task, *, label, log_path=None, prefix=""):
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
        self.assertIn("fill file was not written", calls[1][1])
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
            sheet, found = draft.merge_fill(original, fill_data(json.loads(original)))
            self.assertEqual(found, [])
            self.assertEqual(draft.problems(sheet, json.loads(original)), [])
            change(sheet)
            self.assertTrue(draft.problems(sheet, json.loads(original)))

    def test_apparatus_spacing_is_not_an_alteration(self):
        original = {"passage": "p", "profile": "a", "verses": [
            {"ref": "5:11", "greek": "g", "apparatus": ["x\u00a0]\u00a0y"],
             "absent_from_base_text": False, "trace": []}]}
        sheet = json.loads(json.dumps(original))
        sheet["verses"][0]["apparatus"] = ["x ] y"]
        self.assertEqual(draft._altered(sheet, original), [])
        sheet["verses"][0]["apparatus"] = ["x ] z"]
        self.assertEqual(draft._altered(sheet, original), ["5:11: `apparatus` was altered"])

    def test_fill_file_is_merged_and_term_list_appended_in_code(self):
        self.assertEqual(self.run_draft()[0], 0)
        sheet = store.read_json(draft.workspace_path("catholic", PASSAGES[0]))
        original = json.loads(draft.pristine(PASSAGES[0], "catholic"))
        self.assertEqual(sheet["verses"][0]["greek"], original["verses"][0]["greek"])
        self.assertEqual(sheet["verses"][0]["rendering"], "Rendering [of it].")
        self.assertTrue(all(t["gloss"] == "g" for t in sheet["verses"][0]["trace"]))
        terms = (config.WORKSPACE_ROOT / "main" / "draft" / "catholic" / "term-list.md")
        self.assertIn("## ch01-02", terms.read_text(encoding="utf-8"))

    def test_fill_with_a_wrong_number_of_glosses_is_rejected(self):
        original = draft.pristine(PASSAGES[0], "catholic")
        data = fill_data(json.loads(original))
        data["verses"][0]["glosses"].pop()
        self.assertTrue(draft.merge_fill(original, data)[1])
        del data["verses"][1]
        self.assertTrue(any("missing" in p for p in draft.merge_fill(original, data)[1]))

    def test_a_usage_limit_stops_every_agent_and_keeps_finished_drafts(self):
        def behave(agent, pid, path):
            if agent == "catholic":
                raise runner.UsageLimitReached("You've hit your 5-hour limit")
            fill(path)
        with self.assertRaises(runner.UsageLimitReached):
            self.run_draft(behave)
        started = {a for a, _, _ in self.calls}
        self.assertLess(len(started), len(config.AGENTS))  # queued agents never started
        self.assertFalse(draft.fill_path("catholic", PASSAGES[0]).exists())
        self.calls.clear()  # a rerun finishes the rest and repeats no passing draft
        self.assertEqual(self.run_draft()[0], 0)
        self.assertEqual(len([a for a, p, _ in self.calls if (a, p) == ("catholic", "ch01-01")]), 1)

    def test_prefix_is_shared_first_and_private_last(self):
        seen = {}

        def run(folder, task, *, label, log_path=None, prefix=""):
            seen[label.split()[1]] = prefix
            fill(Path(folder) / "passages" / f"{label.split()[2]}.json")
        self.assertEqual(draft.main(["ch01-01"], run=run), 0)
        a, b = seen["catholic"], seen["orthodox"]
        shared = next(i for i, (x, y) in enumerate(zip(a, b)) if x != y)
        self.assertGreater(shared, a.index('<file path="aids/ch01-01.md">'))
        self.assertGreater(shared, a.index("empty worksheet"))
        self.assertLess(shared, a.index('<file path="profile.md">') + 40)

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
        self.assertFalse(draft.fill_path("classicist", PASSAGES[0]).exists())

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
