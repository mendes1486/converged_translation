"""Usage-limit stop, exit code 75, the lock, effort levels and lighter drafts. No `claude` runs."""
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pipeline import __main__ as cli  # noqa: E402
from pipeline import compare, config, lock, runner  # noqa: E402

LIMIT = json.dumps({"is_error": True, "result": "You've hit your 5-hour limit \u00b7 resets 6pm"})


class RunnerTest(unittest.TestCase):
    def test_limit_message_is_recognised(self):
        self.assertTrue(runner.is_usage_limit("You've hit your 5-hour limit"))
        self.assertTrue(runner.is_usage_limit("You've hit your weekly limit"))
        self.assertFalse(runner.is_usage_limit("overloaded, try again"))

    def test_limit_stops_at_once_without_retries(self):
        slept = []
        done = mock.Mock(stdout=LIMIT, stderr="", returncode=1)
        with mock.patch.object(runner.subprocess, "run", return_value=done) as call, \
                mock.patch.object(runner, "command", return_value=["claude"]):
            with self.assertRaises(runner.UsageLimitReached):
                runner.run_turn(".", "task", label="draft a p", sleep=slept.append)
        self.assertEqual(call.call_count, 1)
        self.assertEqual(slept, [])

    def test_other_errors_retry_briefly_then_fail(self):
        slept = []
        done = mock.Mock(stdout=json.dumps({"is_error": True, "result": "overloaded"}),
                         stderr="", returncode=1)
        with mock.patch.object(runner.subprocess, "run", return_value=done), \
                mock.patch.object(runner, "command", return_value=["claude"]):
            with self.assertRaises(runner.TurnFailed):
                runner.run_turn(".", "task", label="draft a p", sleep=slept.append)
        self.assertEqual(slept, list(runner.BACKOFF))
        self.assertLessEqual(max(slept), 300)

    def test_prefix_goes_ahead_of_the_task_and_effort_is_passed(self):
        done = mock.Mock(stdout=json.dumps({"result": "ok"}), stderr="", returncode=0)
        with mock.patch.object(runner.subprocess, "run", return_value=done) as call:
            runner.run_turn(".", "TASK", label="review ch05-01", prefix="PREFIX ")
        self.assertEqual(call.call_args.kwargs["input"], "PREFIX TASK")
        argv = call.call_args.args[0]
        self.assertEqual(argv[argv.index("--effort") + 1], "high")
        self.assertEqual(argv[argv.index("--model") + 1], config.MODEL)

    def test_effort_by_stage(self):
        for label, level in (("draft catholic ch05-01", "high"), ("compose ch05-01", "high"),
                             ("recompose ch05-01", "high"), ("review ch05-01", "high"),
                             ("signoff ch05-01", "high"),
                             ("discuss ch05-01 position orthodox", "medium"),
                             ("discuss ch05-01 judge moderator", "medium"),
                             ("discuss ch05-01 raise literary", "low"),
                             ("discuss ch05-01 vote literary", "low"),
                             ("discuss ch05-01 merge moderator", "low"),
                             ("discuss ch05-01 propose moderator", "low"),
                             ("discuss ch05-01 tiebreak moderator", "low"),
                             ("compare ch05-01 moderator", "low"),
                             ("confirm ch05-01 catholic", "low"),
                             ("consistency vote 1 catholic", "low")):
            self.assertEqual(config.effort_for(label), level, label)


class CommandTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        patcher = mock.patch.object(config, "WORKSPACE_ROOT", Path(tmp.name))
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_cli(self, fake):
        with mock.patch("importlib.import_module", return_value=mock.Mock(main=fake)), \
                mock.patch("sys.stdout", new=io.TextIOWrapper(io.BytesIO(), encoding="utf-8")):
            return cli.main(["discuss", "ch05-01"])

    def test_limit_exits_75(self):
        def stop(argv):
            raise runner.UsageLimitReached("You've hit your 5-hour limit")
        self.assertEqual(self.run_cli(stop), 75)

    def test_a_second_command_is_refused_while_one_holds_the_lock(self):
        seen = []

        def inner(argv):
            seen.append(self.run_cli(lambda a: 0))
            return 0
        self.assertEqual(self.run_cli(inner), 0)
        self.assertEqual(seen, [config.EXIT_LOCKED])
        self.assertEqual(self.run_cli(lambda a: 0), 0)  # released afterwards

    def test_lock_is_released_after_a_failure(self):
        with self.assertRaises(ValueError):
            with lock.held("x"):
                raise ValueError
        with lock.held("y"):
            pass

    def test_read_only_commands_ignore_the_lock(self):
        with lock.held("discuss"):
            with mock.patch("importlib.import_module", return_value=mock.Mock(main=lambda a: 0)):
                self.assertEqual(cli.main(["status"]), 0)


class SlimTest(unittest.TestCase):
    def test_discussion_drafts_have_no_trace(self):
        sheet = {"profile": "p", "passage": "x", "tag_mismatches": [], "verses": [
            {"ref": "5:1", "greek": "g", "apparatus": [], "absent_from_base_text": False,
             "trace": [{"surface": "s", "gloss": "g"}], "literal": "l", "rendering": "r",
             "supplied": [], "ambiguities": [{"words": "w"}], "variants": [], "notes": ["n"],
             "aids": ["a"], "self_check": "c"}]}
        slim = compare.slim(sheet)
        verse = slim["verses"][0]
        self.assertNotIn("trace", verse)
        self.assertNotIn("self_check", verse)
        self.assertEqual((verse["literal"], verse["rendering"], verse["notes"]), ("l", "r", ["n"]))
        self.assertEqual(verse["ambiguities"], [{"words": "w"}])


if __name__ == "__main__":
    unittest.main()
