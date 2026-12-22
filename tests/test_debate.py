"""Discussion and debate with scripted fake agents. No real agent turns."""
import json
import unittest

from pipeline import compare, config, debate, discuss, runner, store
from test_compare import Project, sheets

AGENTS = config.AGENTS


class Fake:
    """Stands in for runner.ask_json. Tests override what the agents answer."""

    def __init__(self):
        self.calls = []                       # (step, name)
        self.seen = []                        # (step, name, ask, record)
        self.fail = set()                     # (step, name, occurrence)
        self.split = lambda agent, n: "c1"    # debate choice
        self.new = lambda n: False            # does round n hold a new argument?
        self.ballot = lambda agent, n: "o1"   # wording vote
        self.challenges = {}                  # agent -> list
        self.reason = "The Greek verb."

    def __call__(self, folder, task, out_name, *, label, log_path=None, validate=None, prefix=""):
        _, _, step, name = label.split()

        def read(file):
            path = folder / "passage" / file
            return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None

        asked, record = read("ask.json"), read("record.json")
        self.calls.append((step, name))
        self.seen.append((step, name, asked, record))
        if (step, name, self.calls.count((step, name))) in self.fail:
            raise runner.TurnFailed(f"{label}: simulated failure")
        data = getattr(self, step)(name, asked, record)
        problems = validate(data)
        if problems:
            raise runner.TurnFailed(f"{label}: {problems}")
        return data

    def raise_(self, name, asked, record):
        mine = self.challenges.get(name, [])
        return {"challenges": mine, "confirmed": [
            v["ref"] for v in asked["verses"]
            if v["label"] == "identical" and v["ref"] not in {c["ref"] for c in mine}]}

    def merge(self, name, asked, record):
        return {"duplicates": [], "points": [
            {"ref": c["ref"], "question": c["question"], "choices": c["choices"], "from": [c["id"]]}
            for c in asked["challenges"]]}

    def position(self, name, asked, record):
        return {"positions": [
            {"ref": p["ref"], "point": p["point"], "choice": self.split(name, p["round"]),
             "argument": "a", "evidence": "e", "assumption": "1",
             "change_reason": self.reason} for p in asked["points"]]}

    def judge(self, name, asked, record):
        n = record["latest_rounds"][0]["n"]
        return {"points": [{"ref": p["ref"], "point": p["point"], "new_argument": self.new(n),
                            "note": "checked", "rationale": "Greek evidence."}
                           for p in asked["points"]]}

    def propose(self, name, asked, record):
        n = self.calls.count(("propose", name))
        return {"proposals": [{"ref": v["ref"], "rendering": f"Proposal {n}.", "reason": "r"}
                              for v in asked["verses"]]}

    def vote_(self, name, asked, record):
        n = self.calls.count(("vote", name))
        return {"votes": [{"ref": v["ref"], "option": self.ballot(name, n), "reason": "r",
                           "change_reason": "c"} for v in asked["verses"]]}

    def tiebreak(self, name, asked, record):
        return {"ties": [{"ref": v["ref"], "option": sorted(v["tied"])[-1], "reason": "r"}
                         for v in asked["verses"]]}

    def __getattr__(self, step):
        if step in ("raise", "vote"):
            return getattr(self, step + "_")
        raise AttributeError(step)


class Base(Project):
    passage = {"id": "ch05-01", "first": "5:1", "last": "5:1"}
    label = "meaning"
    renderings = ["Blessed."] * 4 + ["Happy."] * 3

    def setUp(self):
        super().setUp()
        config.PROFILES  # profiles are read by workspace.prepare
        profiles = self.root / "profiles"
        profiles.mkdir()
        for agent in AGENTS:
            (profiles / f"{agent}.md").write_text(agent, encoding="utf-8")
        from unittest import mock
        patcher = mock.patch.object(config, "PROFILES", profiles)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.drafts = sheets({"5:1": list(self.renderings)})
        self.fake = Fake()
        points = ([{"id": "p1", "question": "Sense?", "choices": ["blessed", "happy"]}]
                  if self.label == "meaning" else [])
        entry = compare.script_entries(["5:1"], self.drafts)[0]
        entry.update(label=self.label, points=points, difference="d")
        compare.save(5, [entry], False)

    def run_discuss(self, *argv):
        return self.quietly(discuss.main, list(argv), ask=self.fake)

    def entries(self):
        return store.read_json(config.TRANSLATION / "discussion" / "ch05.json")["entries"]

    def entry(self):
        (only,) = self.entries()
        return only

    def split(self, *counts):
        """Fixed choices: counts[0] agents take c1, counts[1] take c2, and so on."""
        ids = [f"c{i}" for i, n in enumerate(counts, 1) for _ in range(n)]
        self.fake.split = lambda agent, n: ids[AGENTS.index(agent)]


class DebateTests(Base):
    def test_stops_after_two_quiet_rounds_with_a_majority(self):
        self.split(4, 3)
        self.assertEqual(self.run_discuss(), 0)
        entry = self.entry()
        self.assertEqual(len(entry["rounds"]), 2)
        decision = entry["decision"]
        self.assertEqual((decision["status"], decision["method"], decision["choice"]),
                         ("agreed", "majority", "blessed"))
        self.assertEqual((len(decision["supporters"]), len(decision["dissenters"])), (4, 3))
        self.assertIn("Greek evidence.", decision["rationale"])
        index = (config.TRANSLATION / "discussion" / "index.md").read_text(encoding="utf-8")
        self.assertIn("Debated and agreed", index)

    def test_a_new_argument_or_a_change_keeps_the_debate_open(self):
        self.fake.new = lambda n: n == 2
        self.fake.split = lambda agent, n: "c2" if agent == AGENTS[0] and n >= 4 else "c1"
        self.run_discuss()
        # Round 2 had a new argument, round 3 was quiet.
        self.assertEqual(len(self.entry()["rounds"]), 3)

    def test_a_change_resets_the_quiet_round(self):
        self.fake.split = lambda agent, n: "c2" if agent == AGENTS[0] and n >= 2 else "c1"
        self.run_discuss()
        rounds = self.entry()["rounds"]
        self.assertEqual(len(rounds), 3)
        self.assertTrue(rounds[1]["positions"][0]["changed"])
        self.assertEqual(rounds[1]["positions"][0]["change_reason"], "The Greek verb.")

    def test_change_without_a_reason_is_rejected(self):
        self.fake.reason = ""
        self.fake.split = lambda agent, n: "c2" if agent == AGENTS[0] and n == 2 else "c1"
        self.assertEqual(self.run_discuss(), 1)
        self.assertEqual(len(self.entry()["rounds"]), 1)
        self.assertIn("change_reason", self.out.getvalue())

    def test_three_two_two_is_disputed(self):
        self.drafts = sheets({"5:1": list(self.renderings)})
        self.fake.split = lambda agent, n: {0: "c1", 1: "c2"}.get(AGENTS.index(agent) // 3, "c1")
        ids = ["c1"] * 3 + ["c2"] * 2 + ["c3"] * 2

        def position(name, asked, record):
            data = Fake.position(self.fake, name, asked, record)
            index = AGENTS.index(name)
            for item in data["positions"]:
                if index >= 5 and asked["points"][0]["round"] == 1:
                    del item["choice"]
                    item["new_choice"] = "fortunate"
                else:
                    item["choice"] = ids[index]
            return data

        self.fake.position = position
        self.assertEqual(self.run_discuss(), 0)
        entry = self.entry()
        self.assertEqual(entry["choices"], ["blessed", "happy", "fortunate"])
        self.assertEqual(entry["decision"]["status"], "disputed")
        self.assertEqual(len(entry["decision"]["supporters"]), 3)

    def test_positions_are_written_from_earlier_rounds_only(self):
        self.run_discuss()
        for step, name, asked, record in self.fake.seen:
            if step == "position":
                self.assertEqual(len(record["discussion"][0]["rounds"]),
                                 asked["points"][0]["round"] - 1)

    def test_failed_turn_is_not_counted_and_resume_repeats_nothing_finished(self):
        self.split(4, 3)
        self.fake.fail = {("position", "literary", 2)}
        self.assertEqual(self.run_discuss(), 1)
        entry = self.entry()
        self.assertEqual(len(entry["rounds"]), 1)
        self.assertIsNone(entry["decision"])
        before = len(self.fake.calls)
        self.assertEqual(self.run_discuss(), 0)
        # Only the failed translator and the moderator run again.
        self.assertEqual(self.fake.calls[before:],
                         [("position", "literary"), ("judge", "moderator")])
        self.assertEqual(len(self.entry()["rounds"]), 2)
        total = len(self.fake.calls)
        self.run_discuss()
        self.assertEqual(len(self.fake.calls), total)
        self.assertEqual(list((config.TRANSLATION / "discussion" / "pending").iterdir()), [])

    def test_maintainer_stop_marks_disputed(self):
        self.split(4, 3)
        self.fake.new = lambda n: True

        def judge(name, asked, record):
            if record["latest_rounds"][0]["n"] == 3:  # while the debate is running
                self.assertEqual(discuss.main(["--stop", "5:1:p1"]), 0)
            return Fake.judge(self.fake, name, asked, record)

        self.fake.judge = judge
        self.assertEqual(self.run_discuss(), 0)
        entry = self.entry()
        self.assertTrue(entry["stopped"])
        self.assertEqual(len(entry["rounds"]), 3)
        self.assertEqual(entry["decision"]["status"], "disputed")
        self.assertEqual(self.quietly(discuss.main, ["--stop", "5:1:p1"]), 1)

    def test_warns_every_tenth_round(self):
        self.fake.new = lambda n: n <= 10
        self.run_discuss()
        self.assertEqual(self.out.getvalue().count("WARNING"), 1)
        self.assertEqual(len(self.entry()["rounds"]), 11)

    def test_reopen_once_with_a_new_argument(self):
        self.split(4, 3)
        self.run_discuss()
        entry = self.quietly(debate.debate_point, "5:1", "p1", "The perfect tense.", ask=self.fake)
        self.assertEqual(len(entry["rounds"]), 4)
        self.assertEqual(entry["decision"]["status"], "agreed")
        self.assertEqual(entry["reopened"]["at_round"], 2)
        self.assertEqual(entry["reopened"]["previous_decision"]["choice"], "blessed")
        calls = len(self.fake.calls)
        debate.debate_point("5:1", "p1", "The perfect tense.", ask=self.fake)
        self.assertEqual(len(self.fake.calls), calls)
        with self.assertRaises(ValueError):
            debate.debate_point("5:1", "p1", "Another.", ask=self.fake)
        self.assertIs(debate.reopen("5:1", "p1", "Another.", ask=self.fake), False)


class ChallengeTests(Base):
    label = "identical"
    renderings = ["Blessed."] * 7

    def test_identical_verse_is_confirmed(self):
        self.run_discuss()
        entry = self.entry()
        self.assertEqual((entry["point"], entry["decision"]["method"]), ("confirm", "unanimous"))
        self.assertEqual(len(entry["decision"]["supporters"]), 7)
        self.assertEqual(len(self.fake.calls), 7)

    def test_a_challenge_opens_a_point_and_updates_the_comparison(self):
        self.fake.challenges = {"orthodox": [{"ref": "5:1", "question": "Sense?", "reason": "r",
                                              "choices": ["blessed", "happy"]}]}
        self.assertEqual(self.run_discuss(), 0)
        self.assertEqual(self.entry()["point"], "p1")
        compared = store.read_json(compare.paths(5, False)[0])["entries"][0]
        self.assertEqual(compared["label"], "meaning")
        self.assertEqual(compared["points"][0]["raised_by"], ["orthodox"])

    def test_moderator_may_not_drop_a_challenge_or_add_a_choice(self):
        challenges = [{"id": "k1", "ref": "5:1", "choices": ["a", "b"]}]
        validate = discuss.check_merge(challenges, {"5:1": []})
        self.assertTrue(validate({"points": [], "duplicates": []}))
        self.assertTrue(validate({"duplicates": [], "points": [
            {"ref": "5:1", "question": "q", "choices": ["a", "c"], "from": ["k1"]}]}))


class WordingTests(Base):
    label = "wording"

    # Options: o1 "Blessed.", o2 "Happy.", o3 first proposal, o4 second proposal.
    def votes(self, first, second):
        rounds = [first.split(), second.split()]
        self.fake.ballot = lambda agent, n: rounds[n - 1][AGENTS.index(agent)]

    def test_majority_on_the_first_vote(self):
        self.votes("o3 o3 o3 o3 o1 o2 o2", "")
        self.assertEqual(self.run_discuss(), 0)
        entry = self.entry()
        self.assertEqual(entry["point"], "wording")
        self.assertEqual((entry["decision"]["method"], entry["decision"]["choice"]),
                         ("majority", "Proposal 1."))
        self.assertEqual(len(entry["rounds"]), 1)

    def test_falls_back_to_the_most_voted_after_a_second_proposal(self):
        self.votes("o1 o1 o1 o2 o2 o3 o3", "o4 o4 o4 o1 o1 o2 o2")
        self.run_discuss()
        entry = self.entry()
        self.assertEqual(len(entry["rounds"]), 2)
        self.assertEqual((entry["decision"]["status"], entry["decision"]["method"],
                          entry["decision"]["choice"]), ("agreed", "plurality", "Proposal 2."))
        self.assertNotIn(("tiebreak", "moderator"), self.fake.calls)

    def test_moderator_breaks_a_tie_and_resume_keeps_the_votes(self):
        self.votes("o1 o1 o1 o2 o2 o3 o3", "o1 o1 o1 o2 o2 o2 o4")
        self.fake.fail = {("tiebreak", "moderator", 1)}
        self.assertEqual(self.run_discuss(), 1)
        self.assertIsNone(self.entry()["decision"])
        before = len(self.fake.calls)
        self.assertEqual(self.run_discuss(), 0)
        self.assertEqual(self.fake.calls[before:], [("tiebreak", "moderator")])
        decision = self.entry()["decision"]
        self.assertEqual((decision["method"], decision["choice"]), ("tiebreak", "Happy."))


if __name__ == "__main__":
    unittest.main()
