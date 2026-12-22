"""Paths and fixed settings. Tests may patch TRANSLATION and WORKSPACE_ROOT."""
import os
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SOURCE = REPO / "source"
PROFILES = REPO / "profiles"
PROMPTS = REPO / "pipeline" / "prompts"
SKILL = REPO / ".claude" / "skills" / "koine-translation"
TRANSLATION = REPO / "translations" / "matthew"
# Agent working folders. Outside the repository so agents cannot reach each other's work.
WORKSPACE_ROOT = Path(os.environ.get("CT_WORKSPACE_ROOT",
                                     Path.home() / "converged_translation_workspaces"))

AGENTS = ("historical-critical", "jewish-context", "catholic", "orthodox",
          "evangelical", "classicist", "literary")
MODEL = "claude-sonnet-5-6"
MAJORITY = 4
# Turns running at once. A usage-limit stop then cuts off at most this many.
MAX_PARALLEL = 3
# Exit codes: the run stopped at the usage limit (rerun later), or another command holds the lock.
EXIT_USAGE_LIMIT = 75
EXIT_LOCKED = 73


def effort_for(label):
    """Claude Code --effort level for a turn, from its label ("draft <agent> <passage>", ...)."""
    words = label.split()
    stage = words[0] if words else ""
    if stage in ("draft", "compose", "recompose", "review", "signoff"):
        return "high"
    if stage == "discuss" and len(words) > 2 and words[2] in ("position", "judge"):
        return "medium"
    return "low"

# Copied into every workspace (destination -> source folder), when present.
REFERENCE_DIRS = {
    "reference/nt": SOURCE / "nt",
    "reference/lxx": SOURCE / "lxx" / "text",
}
