"""python -m pipeline <command> [args]. Each command is pipeline/<command>.py with main(argv)."""
import importlib
import sys

from pipeline import config, lock, runner

COMMANDS = ("probe", "passages", "draft", "freeze", "render", "compare", "discuss",
            "finalize", "consistency", "review", "signoff", "publish", "status")
# Commands that change files or start model turns; each takes the lock.
WRITES = ("draft", "freeze", "compare", "discuss", "finalize", "consistency", "review",
          "signoff", "publish")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] not in COMMANDS:
        print(__doc__)
        print("Commands:", ", ".join(COMMANDS))
        return 2
    sys.stdout.reconfigure(encoding="utf-8")
    sys.argv[0] = f"pipeline {argv[0]}"  # the name argparse shows
    module = importlib.import_module(f"pipeline.{argv[0]}")
    try:
        if argv[0] not in WRITES:  # read-only commands may run beside a long one
            return module.main(argv[1:]) or 0
        with lock.held(argv[0]):
            return module.main(argv[1:]) or 0
    except lock.Locked as error:
        print(f"{error}; not started")
        return config.EXIT_LOCKED
    except runner.UsageLimitReached as error:
        print(f"stopped at usage limit; rerun to resume ({str(error)[:120]})")
        return config.EXIT_USAGE_LIMIT


if __name__ == "__main__":
    sys.exit(main())
