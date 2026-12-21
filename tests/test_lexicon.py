import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path
from unittest import mock

from pipeline import config, lexicon


class Matching(unittest.TestCase):
    def test_beta_code(self):
        self.assertEqual(lexicon.from_beta("*)aarw/n, o("), "Ἀαρών, ὁ")
        self.assertEqual(lexicon.from_beta("*(/|adhs"), "ᾍδης")
        self.assertEqual(lexicon.from_beta("lo/gos"), "λόγος")

    def test_normalisation(self):
        composed = "λόγος"
        for form in ("NFC", "NFD", "NFKD"):
            found = lexicon.dodson_entries(unicodedata.normalize(form, composed))
            self.assertEqual(found[0]["strong"], "3056")
        # oxia (U+1F79) and tonos (U+03CC) are the same letter
        self.assertTrue(lexicon.dodson_entries("λ\u1f79γος"))

    def test_variants(self):
        self.assertEqual(lexicon.dodson_entries("οὕτω(ς)")[0]["headword"], "οὕτως")
        self.assertEqual(lexicon.dodson_entries("Μωϋσῆς")[0]["brief"], "Moses")
        self.assertEqual(lexicon.dodson_entries("ἠλί"), [])


class Aids(unittest.TestCase):
    def test_entry_and_concordance(self):
        text = lexicon.passage_aids(["1:1"])
        self.assertIn("## γένεσις", text)
        self.assertIn("Dodson 1078", text)
        self.assertIn("Jas 1:23", text)

    def test_once_in_nt(self):
        text = lexicon.passage_aids(["6:7"])
        section = text.split("## βατταλογέω")[1].split("## ")[0]
        self.assertIn("no entry", section)
        self.assertIn("occurs once in the NT (Mt 6:7)", section)

    def test_frequent_lemma_is_capped(self):
        text = lexicon.passage_aids(["28:19"])
        section = text.split("## καί")[1].split("## ")[0]
        self.assertIn("capped at 30", section)
        self.assertIn("28:19", section)
        self.assertNotIn("Mk ", section)

    def test_absent_and_unknown_verses(self):
        text = lexicon.passage_aids(["17:21", "18:11", "23:14"])
        self.assertIn("17:21, 18:11, 23:14", text)
        self.assertNotIn("## ", text)
        with self.assertRaises(ValueError):
            lexicon.passage_aids(["29:1"])


class ReferenceTexts(unittest.TestCase):
    def test_one_verse_per_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "nt").mkdir()
            (root / "lxx" / "data").mkdir(parents=True)
            (root / "nt" / "61-Mt-morphgnt.txt").write_text(
                "010101 N- ----NSF- ⸀Βίβλος, Βίβλος βίβλος βίβλος\n"
                "010102 N- ----NSM- Ἀβραὰμ Ἀβραὰμ Ἀβραάμ Ἀβραάμ\n", encoding="utf-8")
            (root / "lxx" / "data" / "10.Ruth.txt").write_text(
                "10.1.1 KAI\n10.1.1 ᾿Ιεσσαὶ\n10.1.2 b\n", encoding="utf-8")
            with mock.patch.object(config, "SOURCE", root):
                lexicon.build_reference_texts()
            self.assertEqual((root / "nt" / "text" / "Mt.txt").read_text(encoding="utf-8"),
                             "Mt 1:1\tΒίβλος,\nMt 1:2\tἈβραὰμ\n")
            self.assertEqual((root / "lxx" / "text" / "Ruth.txt").read_text(encoding="utf-8"),
                             "Ruth 1:1\tΚΑΙ Ἰεσσαὶ\nRuth 1:2\tb\n")


if __name__ == "__main__":
    unittest.main()
