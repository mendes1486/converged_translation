"""Every verse of Matthew is in exactly one passage."""
import unittest

from pipeline import passages, store


class PassagesTest(unittest.TestCase):
    def test_every_verse_covered_exactly_once(self):
        saved = store.load_passages()
        covered = [ref for p in saved for ref in store.passage_refs(p)]
        self.assertEqual(covered, passages.book_refs())
        self.assertEqual(len(covered), len(set(covered)))
        for ref in store.ABSENT_REFS:
            self.assertIn(ref, covered)
        self.assertEqual({store.chapter_of(p) for p in saved}, set(range(1, 29)))

    def test_saved_file_is_valid_and_current(self):
        saved = store.load_passages()
        self.assertEqual(passages.validate(saved), [])
        self.assertEqual(saved, passages.build())

    def test_validate_reports_problems(self):
        good = passages.build()
        self.assertIn("1:18: not covered", passages.validate(good[:1] + good[2:]))
        self.assertIn("1:1: covered more than once", passages.validate(good[:1] + good))
        crossing = [{"id": "ch01-01", "first": "1:1", "last": "2:12"}] + good[1:]
        self.assertIn("ch01-01: crosses a chapter", passages.validate(crossing))


if __name__ == "__main__":
    unittest.main()
