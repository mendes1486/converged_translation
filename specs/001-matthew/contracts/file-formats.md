# File formats

UTF-8 JSON is the source of truth. Markdown files are generated from it, except sign-off files,
which the maintainer edits.

## Draft: `translations/matthew/drafts/<agent>/chNN/<passage>.json`

The worksheet produced by `worksheet.py`, filled in (see the skill's `references/records.md`).

## Comparison: `comparison/chNN.json`

```json
{"ref": "C:V", "label": "meaning", "renderings": {"<agent>": "..."}, "difference": "..."}
```

Each `meaning` entry also has `"points": [{"id": "p1", "question": "...", "choices": []}]`.

## Discussion: `discussion/chNN.json`

```json
{"ref": "C:V", "point": "p1",
 "rounds": [{"n": 1, "positions": [{"agent": "...", "choice": "...", "argument": "...",
   "evidence": "...", "assumption": "...", "changed": false, "change_reason": ""}]}],
 "decision": {"status": "agreed", "choice": "...", "supporters": [], "dissenters": [],
   "rationale": "..."}}
```

`chNN.md` shows each verse with its opening positions, the debate, the decision, the reason and the
dissent. Disagreements are listed first in an index.

## Final verse: `verses/chNN/<passage>.json`

The draft worksheet fields, plus `points` used, `consistency_changes` and `override` (with reason).

## Review: `review/chNN.json`

```json
{"ref": "C:V", "result": "flag", "concern": "...", "rendering": "the text reviewed"}
```

`rendering` must equal the verse record's current text, or `publish` refuses. When the reviewed text
was written at sign-off, `before_signoff` keeps the earlier result.

## Sign-off: `signoff/chNN.md`

One block per disputed point or flagged verse: the options, then `Choice:` and `Reason:` lines.
Publishing fails while either is empty. An optional `Override C:V:` block, with a reason, overrules
any other rendering. A `## C:V recheck <hash>` block is added when the reviewer flags text written at
sign-off; it is answered `keep` or `revise`. Filled blocks are never rewritten.

## Published: `final/`

- `matthew.md`: reading text; supplied words in [brackets]; disputed verses marked; footnotes for
  alternatives, variants, ambiguities, idioms and wordplay; the aids consulted; SBLGNT CC BY 4.0
  attribution.
- `comparison-report.md`: every differing verse, renderings side by side.
- `traces/chNN.json`: token traces for the final renderings, with MorphGNT CC BY-SA 3.0 notice.
- Every file here carries the SBLGNT attribution and says the translation's licence is not yet chosen.
- `../provenance.json`.

## Commands (`python -m pipeline <command>`)

`probe`, `passages`, `draft`, `freeze`, `render`, `compare`, `discuss`, `finalize`,
`consistency`, `review`, `signoff`, `publish`, `status`. `discuss --stop C:V:p1` closes a point as disputed. Passages never cross a chapter. Each takes a chapter or passage, skips finished work, and exits non-zero on a failed
check. `probe` starts a real agent turn. `draft --pilot` needs a passage or chapter.
Run one command at a time.
