"""python -m pipeline <command> [args]. Each command is pipeline/<command>.py with main(argv)."""
import importlib
import sys

COMMANDS = ("probe", "passages", "draft", "freeze", "render", "compare", "discuss",
            "finalize", "consistency", "review", "signoff", "publish", "status")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] not in COMMANDS:
        print(__doc__)
        print("Commands:", ", ".join(COMMANDS))
        return 2
    sys.stdout.reconfigure(encoding="utf-8")
    sys.argv[0] = f"pipeline {argv[0]}"  # the name argparse shows
    return importlib.import_module(f"pipeline.{argv[0]}").main(argv[1:]) or 0


if __name__ == "__main__":
    sys.exit(main())
