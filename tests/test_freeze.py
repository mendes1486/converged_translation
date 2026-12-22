"""Freeze and render, on temporary folders."""
import contextlib
import io
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from pipeline import config, draft, freeze, render, store  # noqa: E402
import test_draft  # noqa: E402

PASSAGE = test_draft.PASSAGES[0]


def quietly(command, *argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        status = command.main(list(argv))
    return status, out.getvalue()


class FreezeTest(unittest.TestCase):
    def setUp(self):
        test_draft.Base.setUp(self)
        for agent in config.AGENTS:
            path = draft.workspace_path(agent, PASSAGE)
            original = draft.pristine(PASSAGE, agent)
            sheet, found = draft.merge_fill(original, test_draft.fill_data(json.loads(original)))
            assert not found, found
            store.write_json(path, sheet)

    def manifest(self):
        return store.read_json(config.TRANSLATION / "drafts" / "manifest.json")

    def test_freezes_and_loads(self):
        status, out = quietly(freeze, "ch01-01")
        self.assertEqual(status, 0, out)
        self.assertIn("catholic/ch01/ch01-01.json", self.manifest()["files"])
        self.assertEqual(len(self.manifest()["files"]), 7)
        self.assertEqual(set(freeze.load_frozen(PASSAGE)), set(config.AGENTS))
        self.assertEqual(freeze.verify(False), [])
        self.assertEqual(quietly(freeze, "ch01-01")[0], 0)

    def test_refuses_missing_draft(self):
        draft.workspace_path("orthodox", PASSAGE).unlink()
        status, out = quietly(freeze, "ch01-01")
        self.assertEqual(status, 1)
        self.assertIn("orthodox", out)
        self.assertFalse((config.TRANSLATION / "drafts").exists())
        with self.assertRaises(RuntimeError):
            freeze.load_frozen(PASSAGE)

    def test_refuses_failing_draft(self):
        path = draft.workspace_path("orthodox", PASSAGE)
        store.write_text(path, draft.pristine(PASSAGE, "orthodox"))
        status, out = quietly(freeze, "ch01-01")
        self.assertEqual(status, 1)
        self.assertIn("empty rendering", out)
        self.assertFalse((config.TRANSLATION / "drafts").exists())

    def test_edited_frozen_draft_fails_checksum(self):
        quietly(freeze, "ch01-01")
        path = draft.draft_path("catholic", PASSAGE)
        path.write_bytes(path.read_bytes().replace(b"Rendering", b"Edited"))
        self.assertEqual(freeze.verify(False),
                         ["catholic/ch01/ch01-01.json: checksum differs"])
        with self.assertRaises(RuntimeError):
            freeze.load_frozen(PASSAGE)
        self.assertEqual(quietly(freeze, "ch01-01")[0], 1)
        self.assertIn(b"Edited", path.read_bytes())

    def test_never_overwrites_a_frozen_file(self):
        quietly(freeze, "ch01-01")
        frozen = draft.draft_path("catholic", PASSAGE).read_bytes()
        working = draft.workspace_path("catholic", PASSAGE)
        working.write_bytes(working.read_bytes().replace(b"Rendering", b"Second thoughts"))
        status, out = quietly(freeze, "ch01-01")
        self.assertEqual(status, 1)
        self.assertIn("never replaced", out)
        self.assertEqual(draft.draft_path("catholic", PASSAGE).read_bytes(), frozen)

    def test_render(self):
        quietly(freeze, "ch01-01")
        status, out = quietly(render, "ch01-01")
        self.assertEqual(status, 0, out)
        text = draft.draft_path("literary", PASSAGE).with_suffix(".md").read_text(encoding="utf-8")
        for part in ("Rendering [of it].", "Supplied words", "Variants", "u: n"):
            self.assertIn(part, text)
        self.assertEqual(freeze.verify(False), [])


if __name__ == "__main__":
    unittest.main()
