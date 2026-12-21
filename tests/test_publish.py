"""review, signoff, publish and status, with fake agent turns and temporary folders."""
import contextlib
import io
import types
import unittest

from pipeline import config, consistency, finalize, publish, review, signoff, status, store
from test_finalize import CHOICES, PASSAGE, VERSE_22, Base


class PublishBase(Base):
    def setUp(self):
        super().setUp()
        store.skill()  # its import reconfigures stdout, so not while output is captured
        store.write_text(self.tmp / "LICENSE", "MIT License\n")  # the repository's, not ours
        self.quiet(finalize.main, [], ask=self.ask)
        self.quiet(consistency.main, [], ask=self.ask)

    def quiet(self, function, *args, **kwargs):
        self.output = io.StringIO()
        with contextlib.redirect_stdout(self.output):
            return function(*args, **kwargs)

    def review(self):
        return self.quiet(review.main, [], ask=self.ask)

    def signoff(self):
        return self.quiet(signoff.main, [], ask=self.ask)

    def fill(self, choice="A", extra="", signed="A Person"):
        path = signoff.path(17)
        text = path.read_text(encoding="utf-8")
        text = text.replace("Signed by:\n\n## ", f"Signed by: {signed}\n\n## ", 1)
        text = text.replace("Choice:\nReason:", f"Choice: {choice}\nReason: the context")
        store.write_text(path, text + extra)

    def publish(self):
        return publish.publish(store.load_passages())

    def assertRefused(self, fragment):
        problems = self.publish()
        self.assertTrue(any(fragment in p for p in problems), problems)
        self.assertFalse((config.TRANSLATION / "final").exists())

    def ready(self, **kwargs):
        self.review()
        self.signoff()
        self.fill(**kwargs)
        self.assertEqual(self.signoff(), 0, self.output.getvalue())


class RefusalTest(PublishBase):
    def test_missing_review(self):
        self.assertRefused("no review")

    def test_empty_signoff(self):
        self.review()
        self.assertEqual(self.signoff(), 1)
        self.assertRefused("Reason is empty")
        self.assertRefused("`Signed by:` is empty")

    def test_missing_verse_record(self):
        self.ready()
        finalize.verse_path(PASSAGE).unlink()
        self.assertRefused("no verse record")

    def test_missing_comparison_and_changed_profile(self):
        self.ready()
        store.write_text(config.PROFILES / "catholic.md", "version: 2\n")
        finalize.chapter_file("comparison", 17).unlink()
        self.assertRefused("changed since drafting")
        self.assertRefused("no comparison")

    def test_override_without_a_reason_is_rejected(self):
        self.review()
        self.signoff()
        self.fill(extra="\n## Override 17:22: Something else.\n")
        self.assertEqual(self.signoff(), 1)
        self.assertIn("17:22 override: Reason is empty", self.output.getvalue())
        self.assertEqual(self.verses()["17:22"]["rendering"], VERSE_22)
        self.assertRefused("17:22 override: Reason is empty")

    def test_answers_not_yet_applied(self):
        self.review()
        self.signoff()
        self.fill()
        self.assertRefused("sign-off not applied")


class SignoffTest(PublishBase):
    def test_filled_answers_are_never_overwritten(self):
        self.review()
        self.signoff()
        self.fill()
        before = signoff.path(17).read_text(encoding="utf-8")
        self.signoff()
        self.assertEqual(signoff.path(17).read_text(encoding="utf-8"), before)
        self.ask.flags["17:22"] = ("a late concern", False)
        finalize.chapter_file("review", 17).unlink()
        self.review()
        self.signoff()
        after = signoff.path(17).read_text(encoding="utf-8")
        self.assertTrue(after.startswith(before.rstrip("\n")))
        self.assertIn("## 17:22 flagged", after)

    def test_another_choice_recomposes_and_override_keeps_the_agreed_text(self):
        self.ready(choice="B", extra="\n## Override 17:22: Jesus spoke.\nReason: shorter\n")
        verses = self.verses()
        self.assertEqual(verses["17:20"]["points"][0]["choice"], CHOICES[1])
        self.assertTrue(any(c.startswith("signoff") for c in self.ask.calls))
        self.assertEqual(verses["17:22"]["rendering"], "Jesus spoke.")
        self.assertEqual(verses["17:22"]["override"]["agreed_rendering"], VERSE_22)
        self.assertRefused("no review of the current text")  # FR-011
        self.review()
        self.assertEqual(self.signoff(), 0, self.output.getvalue())
        self.assertEqual(self.publish(), [])

    def test_flag_on_the_signed_text_converges_without_losing_answers(self):
        plain = self.ask

        class Recording:
            calls, flags = plain.calls, plain.flags

            def __call__(self, folder, task, out_name, **kwargs):
                data = plain(folder, task, out_name, **kwargs)
                if (kwargs["label"].startswith("signoff")
                        and data["verses"][0]["rendering"].startswith("Composed")):
                    data["verses"][0]["rendering"] = "Recomposed at sign-off."
                return data

        self.ask = Recording()
        self.ready(choice="B")
        signed = self.verses()["17:20"]["rendering"]
        self.assertEqual(signed, "Recomposed at sign-off.")
        self.ask.flags["17:20"] = ("the new text drops a word", True)
        self.review()
        self.assertEqual(self.signoff(), 1)
        self.assertEqual(self.verses()["17:20"]["rendering"], signed, "not debated or recomposed")
        path = signoff.path(17)
        text = path.read_text(encoding="utf-8")
        self.assertEqual(text.count("Choice: B"), 1)
        self.assertIn("## 17:20 recheck ", text)
        self.assertRefused("recheck")

        store.write_text(path, text.replace(
            "Choice:\nReason:", "Choice: revise\nText: A revised verse.\nReason: the word"))
        self.assertEqual(self.signoff(), 0, self.output.getvalue())
        self.assertEqual(self.verses()["17:20"]["rendering"], "A revised verse.")
        self.assertRefused("no review of the current text")

        self.ask.flags["17:20"] = ("still unsure", False)
        self.review()
        self.assertEqual(self.signoff(), 1)
        text = path.read_text(encoding="utf-8")
        self.assertIn("Text: A revised verse.", text)
        composed = sum(c.startswith("signoff") for c in self.ask.calls)
        store.write_text(path, text.replace("Choice:\nReason:", "Choice: keep\nReason: it is right"))
        self.assertEqual(self.signoff(), 0, self.output.getvalue())
        self.assertEqual(sum(c.startswith("signoff") for c in self.ask.calls), composed)
        self.assertEqual(self.verses()["17:20"]["rendering"], "A revised verse.")
        self.assertEqual(self.publish(), [])

    def test_reopened_once_then_left_for_signoff(self):
        calls = []
        debate = types.ModuleType("pipeline.debate")
        debate.reopen = lambda ref, point, argument, pilot, ask: calls.append((ref, point))
        self.fake_module("debate", debate)
        self.ask.flags["17:20"] = ("nobody addressed this", True)
        original = self.ask.__call__

        def ask(folder, task, out_name, **kwargs):
            if out_name == "review.json" and calls:
                self.ask.flags["17:20"] = ("still open", True)
            return original(folder, task, out_name, **kwargs)

        self.assertEqual(self.quiet(review.main, [], ask=ask), 0, self.output.getvalue())
        self.quiet(review.main, [], ask=ask)
        self.assertEqual(calls, [("17:20", "p1")])
        entry = finalize.chapter_entries("review", 17)[0]
        self.assertEqual((entry["result"], entry["reopened"]), ("flag", True))
        self.signoff()
        self.assertIn("## 17:20 flagged", signoff.path(17).read_text(encoding="utf-8"))


class PublishedTest(PublishBase):
    def test_published_files(self):
        self.ready()
        self.assertEqual(self.publish(), [])
        root = config.TRANSLATION
        files = [p for p in (root / "final").rglob("*") if p.is_file()]
        files += [root / "provenance.json", root / "comparison" / "ch17.md",
                  root / "discussion" / "ch17.md"]
        names = {p.relative_to(root).as_posix() for p in files}
        self.assertLessEqual({"final/matthew.md", "final/comparison-report.md",
                              "final/discussion/ch17.md", "final/traces/ch17.json"}, names)
        for path in files:
            text = path.read_text(encoding="utf-8")
            for notice in ("CC BY 4.0", "CC BY-SA 3.0", "not yet chosen"):
                self.assertIn(notice, text, path)
            self.assertNotIn("MIT", text, path)
        text = (root / "final" / "matthew.md").read_text(encoding="utf-8")
        self.assertIn("**17:21** *(not in the base text)*", text)
        self.assertIn("Not in the SBLGNT base text", text)
        self.assertIn("**(disputed)**", text)
        self.assertIn(CHOICES[1], text)
        self.assertIn("discussion/ch17.md#m17-20", text)
        provenance = store.read_json(root / "provenance.json")
        self.assertEqual(provenance["reviewers"]["human"], ["A Person"])
        self.assertEqual(provenance["profiles"]["catholic"]["version"], "1")
        states = status.chapter_states(17, store.load_passages())
        self.assertEqual(states["17:20"], ("published", True, False))

        self.assertEqual(self.publish(), [], "publishing again adds no second notice")
        stamped = (root / "comparison" / "ch17.md").read_text(encoding="utf-8")
        self.assertEqual(stamped.count("<!-- notices -->"), 1)

    def test_pilot_says_no_licence_applies(self):
        hashes = store.read_json(config.TRANSLATION / "drafts-meta.json")["profiles"]
        self.seed(True, hashes)
        for command in (finalize, consistency, review, signoff):
            self.quiet(command.main, ["--pilot"], ask=self.ask)
        path = signoff.path(17, True)
        text = path.read_text(encoding="utf-8")
        text = text.replace("Signed by:\n\n## ", "Signed by: A Person\n\n## ", 1)
        store.write_text(path, text.replace("Choice:\nReason:", "Choice: A\nReason: r"))
        self.assertEqual(self.quiet(signoff.main, ["--pilot"], ask=self.ask), 0)
        self.assertEqual(self.quiet(publish.main, ["--pilot"]), 0, self.output.getvalue())
        published = config.TRANSLATION / "pilot" / "final" / "matthew.md"
        self.assertIn("PILOT", published.read_text(encoding="utf-8"))
        self.assertFalse((config.TRANSLATION / "final").exists())


if __name__ == "__main__":
    unittest.main()
