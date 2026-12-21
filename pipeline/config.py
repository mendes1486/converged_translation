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
MODEL = "claude-opus-5-5"
MAJORITY = 4

# Copied into every workspace (destination -> source folder), when present.
REFERENCE_DIRS = {
    "reference/nt": SOURCE / "nt",
    "reference/lxx": SOURCE / "lxx" / "text",
}
