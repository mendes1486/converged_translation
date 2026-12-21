# Data model

| Entity | Key | Fields | Rules |
|--------|-----|--------|-------|
| Passage | `id` (e.g. `ch05-01`) | first and last verse | Covers every verse exactly once |
| Translator profile | `agent`, `version` | perspective, stated assumptions | Pairwise distinct; immutable after drafting starts |
| Draft verse | agent, ref | worksheet fields (trace, literal, rendering, supplied, ambiguities, variants, notes, aids, self check) | Passes `check_record.py`; immutable after freeze |
| Comparison entry | ref | seven renderings, label (`identical`, `wording`, `meaning`), points | Built only from frozen drafts |
| Position | ref, point, agent, round | choice, argument, evidence, profile assumption used, changed (yes/no), reason for change | A change needs a reason |
| Decision | ref, point | status, choice, supporters, dissenters, rationale | `agreed` needs 4 or more supporters, except a wording-only vote settled by `plurality` or `tiebreak` (FR-015), recorded as `agreed` with that `method` |
| Final verse | ref | full worksheet record, decisions used, consistency changes, override and reason | Passes `check_record.py`; matches the decisions |
| Review | ref | reviewer id, result (`ok`, `flag`), concern, reviewed text, review before sign-off | Every verse, of its current text |
| Sign-off | ref | person, choice, reason, date | Every disputed or flagged verse; overrides elsewhere |
| Provenance | book | profiles and versions, model id, base text checksum, dates, reviewers | Required to publish |

## Verse states

`drafted` → `frozen` → `compared` → `discussed` → (`agreed` | `disputed`) → `finalized` →
`consistency checked` → `reviewed` → (`signed off`, for disputed or flagged) → `published`

A verse whose text changes at sign-off returns to review before it can be published.

- A flagged verse goes back to debate once if the reviewer raises an argument nobody addressed,
  then is reviewed again.
- Verses absent from SBLGNT (17:21, 18:11, 23:14) carry a note and skip comparison and debate.
