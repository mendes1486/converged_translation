"""finalize and consistency, with fake agent turns and temporary folders. Also the shared fixture."""
import hashlib
import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

import pipeline
from pipeline import config, consistency, finalize, store

PASSAGE = {"id": "ch17-01", "first": "17:20", "last": "17:22"}
VERSE_22 = "As they gathered in Galilee, Jesus spoke to them."
CHOICES = ["little faith", "lack of faith", "small faith"]


def positions():
    picks = [CHOICES[0]] * 3 + [CHOICES[1]] * 2 + [CHOICES[2]] * 2
    return [{"agent": a, "choice": c, "argument": "arg", "evidence": "Greek", "assumption": "A1",
             "changed": False, "change_reason": ""} for a, c in zip(config.AGENTS, picks)]


class FakeAsk:
    """Stands in for runner.ask_json: answers from the files in the workspace."""

    def __init__(self):
        self.calls = []
        self.confirms = lambda agent, ref, round_: True
        self.approvals = 4
        self.proposals = []
        self.flags = {}
        self.confirm_rounds = {}

    def __call__(self, folder, task, out_name, *, label, log_path=None, validate=None, prefix=""):
        folder = Path(folder)
        self.calls.append(label)
        read = lambda name: json.loads((folder / name).read_text(encoding="utf-8"))
        if out_name == "record.json":
            data = self.compose(read("worksheet.json"), read("decisions.json"))
        elif out_name == "votes.json" and folder.parent.name == "finalize":
            agent = folder.name
            round_ = self.confirm_rounds[agent] = self.confirm_rounds.get(agent, 0) + 1
            data = {"votes": [
                {"ref": v["ref"], "confirms": self.confirms(agent, v["ref"], round_),
                 "problem": "wrong"} for v in read("record.json")["verses"]]}
        elif out_name == "votes.json":
            yes = config.AGENTS.index(folder.name) < self.approvals
            data = {"votes": [{"id": p["id"], "approve": yes, "reason": "because"}
                              for p in read("proposals.json")]}
        elif out_name == "proposals.json":
            ids = {c["id"] for c in read("candidates.json")}
            data = {"proposals": [p for p in self.proposals if p["candidate"] in ids]}
        else:
            data = {"verses": []}
            for verse in read("records.json")["verses"]:
                flag = self.flags.pop(verse["ref"], None)
                data["verses"].append({
                    "ref": verse["ref"], "result": "flag" if flag else "ok",
                    "concern": flag[0] if flag else "",
                    "new_argument": bool(flag and flag[1]), "point": "p1" if flag else ""})
        problems = validate(data) if validate else []
        if problems:
            raise AssertionError(f"{label}: {problems}")
        return data

    def compose(self, sheet, decisions):
        fixed = {d["ref"]: d.get("fixed_rendering") for d in decisions}
        for verse in sheet["verses"]:
            for token in verse["trace"]:
                token["gloss"] = f"g{verse['ref']}"
            verse["literal"] = "literal"
            verse["rendering"] = fixed[verse["ref"]] or f"Composed {verse['ref']}."
            verse["self_check"] = "checked"
            verse["notes"] = ["a note"]
            verse["variants"] = [{"unit": "u", "note": "editions differ"}]
        return sheet


class Base(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)
        self.patch(config, "TRANSLATION", self.tmp / "matthew")
        self.patch(config, "WORKSPACE_ROOT", self.tmp / "work")
        self.patch(config, "PROFILES", self.tmp / "profiles")
        self.patch(config, "REPO", self.tmp)
        self.patch(config, "REFERENCE_DIRS", {})
        self.patch(finalize, "book_refs", lambda: ["17:20", "17:21", "17:22"])
        freeze = types.ModuleType("pipeline.freeze")
        freeze.load_frozen = lambda passage, pilot: {a: {"verses": []} for a in config.AGENTS}
        self.fake_module("freeze", freeze)

        hashes = {}
        for agent in config.AGENTS:
            path = config.PROFILES / f"{agent}.md"
            store.write_text(path, f"version: 1\n{agent}\n")
            hashes[agent] = hashlib.sha256(path.read_bytes()).hexdigest()
        store.write_json(config.TRANSLATION / "passages.json", {"passages": [PASSAGE]})
        self.seed(False, hashes)
        self.ask = FakeAsk()

    def patch(self, target, name, value):
        patcher = mock.patch.object(target, name, value, create=True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def fake_module(self, name, module):
        patcher = mock.patch.dict(sys.modules, {f"pipeline.{name}": module})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.patch(pipeline, name, module)

    def seed(self, pilot, hashes):
        root = store.data_root(pilot)
        renderings = {a: f"draft by {a}" for a in config.AGENTS}
        store.write_json(root / "comparison" / "ch17.json", {"chapter": 17, "entries": [
            {"ref": "17:20", "label": "meaning", "renderings": renderings, "difference": "faith",
             "points": [{"id": "p1", "question": "Which faith?", "choices": CHOICES}]},
            {"ref": "17:22", "label": "wording", "renderings": renderings, "difference": "style"}]})
        base = {"rounds": [], "stopped": None}
        decision = {"method": "vote", "supporters": list(config.AGENTS[:5]),
                    "dissenters": list(config.AGENTS[5:]), "rationale": "the Greek"}
        store.write_json(root / "discussion" / "ch17.json", {"chapter": 17, "entries": [
            dict(base, ref="17:20", point="p1", question="Which faith?", choices=CHOICES,
                 rounds=[{"n": 1, "positions": positions(), "new_argument": False,
                          "moderator_note": ""}],
                 decision=dict(decision, status="disputed", choice=None)),
            dict(base, ref="17:22", point="wording", question="Wording", choices=[VERSE_22],
                 decision=dict(decision, status="agreed", choice=VERSE_22))]})
        store.write_text(root / "discussion" / "ch17.md", "# Discussion\n")
        store.write_text(root / "comparison" / "ch17.md", "# Comparison\n")
        store.write_json(root / "drafts-meta.json", {
            "model": config.MODEL, "date": "2026-12-20", "profiles": hashes})

    def verses(self, pilot=False):
        sheet = store.read_json(finalize.verse_path(PASSAGE, pilot))
        return {v["ref"]: v for v in sheet["verses"]}


class FinalizeTest(Base):
    def test_records_are_complete_and_follow_the_votes(self):
        self.assertEqual(finalize.main([], ask=self.ask), 0)
        verses = self.verses()
        self.assertEqual(finalize.check(store.read_json(finalize.verse_path(PASSAGE))), [])
        self.assertEqual(verses["17:22"]["rendering"], VERSE_22)
        self.assertEqual(verses["17:20"]["points"],
                         [{"point": "p1", "choice": CHOICES[0], "status": "disputed"}])
        self.assertEqual(verses["17:21"]["rendering"], "")
        self.assertTrue(verses["17:21"]["notes"])
        self.assertEqual(verses["17:20"]["flag"], "")
        calls = len(self.ask.calls)
        finalize.main([], ask=self.ask)
        self.assertEqual(len(self.ask.calls), calls, "finished work is skipped")

    def test_four_of_seven_confirm(self):
        self.ask.confirms = lambda agent, ref, round_: config.AGENTS.index(agent) < 4
        finalize.main([], ask=self.ask)
        self.assertEqual(self.verses()["17:20"]["flag"], "")
        self.assertEqual(self.verses()["17:20"]["confirmation"]["compositions"], 1)

    def test_unconfirmed_is_composed_once_more_then_flagged(self):
        self.ask.confirms = lambda agent, ref, round_: ref != "17:20" or \
            config.AGENTS.index(agent) < 3
        finalize.main([], ask=self.ask)
        verses = self.verses()
        self.assertIn("Not confirmed", verses["17:20"]["flag"])
        self.assertEqual(verses["17:20"]["confirmation"]["compositions"], 2)
        self.assertEqual(verses["17:22"]["flag"], "")
        self.assertEqual(sum(c.startswith("recompose") for c in self.ask.calls), 1)

    def test_missing_decision_stops_finalize(self):
        path = finalize.chapter_file("discussion", 17)
        data = store.read_json(path)
        data["entries"][0]["decision"] = None
        store.write_json(path, data)
        self.assertEqual(finalize.main([], ask=self.ask), 1)
        self.assertFalse(finalize.verse_path(PASSAGE).exists())


class ConsistencyTest(Base):
    def setUp(self):
        super().setUp()
        finalize.main([], ask=self.ask)
        self.verse = self.verses()["17:20"]
        found = consistency.candidates(list(self.verses().values()))
        self.ask.proposals = [{
            "candidate": found[0]["id"], "subject": "a word", "reason": "same sense",
            "verses": [{"ref": "17:20", "rendering": "Consistent 17:20.", "supplied": [],
                        "glosses": {"1": "new gloss"}}]}]

    def test_four_votes_change_and_are_recorded(self):
        self.assertEqual(consistency.main([], ask=self.ask), 0)
        verse = self.verses()["17:20"]
        self.assertEqual(verse["rendering"], "Consistent 17:20.")
        self.assertEqual(verse["trace"][0]["gloss"], "new gloss")
        self.assertEqual(verse["consistency_changes"][0]["from"], self.verse["rendering"])
        entry = finalize.chapter_entries("discussion", 17)[-1]
        self.assertEqual((entry["point"], entry["decision"]["rationale"]),
                         ("consistency", "same sense"))
        self.assertTrue(store.read_json(consistency.log_file())["complete"])

    def test_three_votes_keep_the_text(self):
        self.ask.approvals = 3
        consistency.main([], ask=self.ask)
        self.assertEqual(self.verses()["17:20"]["rendering"], self.verse["rendering"])
        self.assertFalse(store.read_json(consistency.log_file())["proposals"][0]["adopted"])


if __name__ == "__main__":
    unittest.main()
