# Validation guide

These commands exist once the tasks are implemented. Formats: [contracts/](./contracts/).

## Prerequisites

Python 3.12, Claude Code CLI signed in, `source/` files present.

## Scenarios

1. **Sources**: `python .claude/skills/koine-translation/scripts/worksheet.py --verify` reports
   0 mismatches. (Works today.)
2. **Isolation**: `python -m pipeline probe`. A drafting agent asked to read a file in the
   repository and to open a web page fails at both.
3. **Pilot**: run `draft`, `freeze`, `compare`, `discuss`, `finalize`,
   `consistency`, `review`, `signoff`, `publish` on one
   passage with `--pilot`. Expect seven drafts, a labelled comparison, a decision or disputed mark
   for every point, a full record for every final verse, and a reading text. Run one command at a
   time (never two `discuss` runs). If sign-off changes a verse, run `review` and `signoff` again.
4. **Guards**: `compare` refuses before the freeze; `publish` refuses with an empty sign-off or a verse not reviewed in its current text (no
   licence is required);
   editing a frozen draft is detected by checksum.
5. **Resume**: interrupt `discuss` and rerun; finished rounds are not repeated.
6. **Tooling tests**: `python -m unittest discover tests` covers the whole pipeline with a fake
   model (`test_end_to_end.py`), the majority count, the stop rule
   and the guards.
7. **Full book**: `python -m pipeline status` shows all 1,071 verses published or noted absent.
