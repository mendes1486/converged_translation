"""One isolated, headless agent turn. A failed turn is retried and never counts as output."""
import datetime
import json
import shutil
import subprocess
import threading
import time
from pathlib import Path

from pipeline import config

SYSTEM_PROMPT = (
    "You are one participant in a project translating the Gospel of Matthew from Greek. "
    "Work only with the files in the current folder. Use only what those files and the task "
    "give you. Write exactly the output files the task asks for.")
# Seconds to wait between retries: covers brief errors and usage-limit windows.
BACKOFF = (30, 120, 600, 1800, 3600, 3600, 3600, 3600)
TOOLS = "Read,Write,Edit,Grep,Glob"
MAX_TIMEOUTS = 2
_LOG_LOCK = threading.Lock()  # seven threads share one log file


class TurnFailed(RuntimeError):
    pass


def command():
    exe = shutil.which("claude")
    if not exe:
        raise TurnFailed("the `claude` command was not found")
    # --restricted confines the file tools to the working directory and ignores settings files.
    return [exe, "-p", "--model", config.MODEL, "--restricted", "--safe-mode",
            "--strict-mcp-config", "--tools", TOOLS, "--permission-mode", "acceptEdits",
            "--permission-prompts", "none", "--no-session-persistence",
            "--system-prompt", SYSTEM_PROMPT, "--output-format", "json"]


def _log(log_path, entry):
    if log_path:
        Path(log_path).parent.mkdir(parents=True, exist_ok=True)
        line = json.dumps(entry, ensure_ascii=False) + "\n"
        with _LOG_LOCK, open(log_path, "a", encoding="utf-8") as handle:
            handle.write(line)


def run_turn(folder, task, *, label, log_path=None, timeout=3600, sleep=time.sleep):
    """Run one fresh agent in `folder`; return the CLI's JSON result."""
    failure, timeouts = "", 0
    for attempt, wait in enumerate((0, *BACKOFF), 1):
        if wait:
            sleep(wait)
        started = datetime.datetime.now().isoformat(timespec="seconds")
        try:
            done = subprocess.run(command(), cwd=folder, input=task, capture_output=True,
                                  text=True, encoding="utf-8", timeout=timeout)
            result = json.loads(done.stdout)
            ok = done.returncode == 0 and not result.get("is_error")
            failure = "" if ok else str(result.get("result", done.stderr))[:500]
        except (subprocess.TimeoutExpired, json.JSONDecodeError) as error:
            result, ok, failure = {}, False, str(error)[:500]
            timeouts += isinstance(error, subprocess.TimeoutExpired)
        _log(log_path, {"label": label, "attempt": attempt, "started": started, "ok": ok,
                        "model": config.MODEL, "ms": result.get("duration_ms"),
                        "cost_usd": result.get("total_cost_usd"),
                        "usage": result.get("usage"), "error": failure})
        if ok:
            return result
        print(f"  {label}: attempt {attempt} failed: {failure[:160]}", flush=True)
        if timeouts >= MAX_TIMEOUTS:  # a turn that always times out would burn hours of usage
            break
    raise TurnFailed(f"{label}: gave up after {attempt} attempts: {failure}")


def ask_json(folder, task, out_name, *, label, log_path=None, validate=None, retries=3,
             run=None):
    """Run a turn that must write JSON to `out_name`. `validate(data)` returns a problem list.

    Returns the parsed data. An invalid answer is sent back to a fresh turn with the problems.
    """
    out = Path(folder) / out_name
    problems = []
    for _ in range(retries):
        out.unlink(missing_ok=True)
        note = ""
        if problems:
            note = "\n\nA previous attempt was rejected. Fix these:\n- " + "\n- ".join(problems[:40])
        (run or run_turn)(folder, f"{task}\n\nWrite your answer as JSON to `{out_name}`.{note}",
            label=label, log_path=log_path)
        if not out.exists():
            problems = [f"{out_name} was not written"]
            continue
        try:
            data = json.loads(out.read_text(encoding="utf-8-sig"))
            problems = list(validate(data)) if validate else []
        except (json.JSONDecodeError, KeyError, TypeError, AttributeError) as error:
            problems = [f"{out_name} has the wrong shape: {error!r}"]
            continue
        if not problems:
            return data
    raise TurnFailed(f"{label}: invalid answer after {retries} tries: {problems[:5]}")
