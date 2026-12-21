---
description: "Tasks for the seven-agent translation of Matthew"
---

# Tasks: Translation of the Gospel of Matthew

**Input**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md),
[data-model.md](./data-model.md), [contracts/](./contracts/), [quickstart.md](./quickstart.md),
`.specify/memory/constitution.md`

**Tests**: tooling tests are included because the plan calls for them.

**Format**: `[ID] [P?] [Story?] Description`. `[P]` marks tasks that can run in parallel.
Tasks marked **MAINTAINER** need a person and cannot be done by an agent.

## Phase 1: Setup

- [X] T001 Create `pipeline/__init__.py`, `pipeline/__main__.py` (subcommand dispatcher for the commands in contracts/file-formats.md, `--pilot` flag), `pipeline/prompts/`, `profiles/`, `tests/`
- [X] T002 [P] Add `.gitignore` excluding `__pycache__/`, `*.pyc` and `source/matthew_greek.txt`
- [X] T003 [P] Download the Dodson Greek lexicon (CC0, github.com/biblicalhumanities/Dodson-Greek-Lexicon) to `source/lexicon/dodson.csv`; record origin, commit, license and SHA-256 in `source/lexicon/README.md`
- [X] T004 [P] Download the SBLGNT text and MorphGNT files for the whole New Testament to `source/nt/` and the Swete Septuagint (CC BY-SA 4.0, github.com/nathans/lxx-swete) to `source/lxx/` (word forms only, no lemmas); record origin, commit, licence and SHA-256 in a `README.md` in each
- [X] T005 [P] Write `pipeline/config.py`: paths, seven agent ids, model id `claude-opus-5-5`, majority = 4 of 7, workspace root outside the repository (override by environment variable)

## Phase 2: Foundational (blocks all stories)

- [X] T006 Write the seven profiles `profiles/{historical-critical,jewish-context,catholic,orthodox,evangelical,classicist,literary}.md`, each with `version`, perspective and numbered interpretive assumptions; no preferred English glosses or sample renderings
- [X] T007 Add `profiles/distinctness.md` showing, for all 21 pairs, one assumption on which they differ
- [X] T008 **MAINTAINER**: approve the seven profiles in `profiles/` and commit them
- [X] T009 [P] Write `pipeline/passages.py` and generate `translations/matthew/passages.json` (8 to 20 verses each, boundaries chosen from the Greek, every verse exactly once including 17:21, 18:11, 23:14)
- [X] T010 [P] Write `pipeline/lexicon.py`: per-passage lexicon entries from `source/lexicon/dodson.csv` and a concordance of each lemma across `source/nt/`; also write `source/lxx/` out as searchable verse-per-line text (no lemma concordance)
- [X] T011 Write `pipeline/runner.py`: run one `claude -p` turn in a given folder with `--tools "Read,Write,Edit,Grep,Glob"`, `--permission-mode acceptEdits`, `--strict-mcp-config`, `--disable-slash-commands`, restricted `--setting-sources`, `--model`; log model id, time and usage per turn to `translations/matthew/runs.jsonl`; on a usage limit or failed turn, wait, retry and resume, and never record a failed turn as output
- [X] T012 Write `pipeline/workspace.py`: build a per-role, per-passage folder containing only what contracts/agent-roles.md allows, including the New Testament and Septuagint texts and concordances as local files
- [X] T013 Add `python -m pipeline probe` in `pipeline/probe.py`: a translator turn tries to read a repository file by absolute path, search outside its folder, fetch a web page and report any instructions it was given beyond its files; fail if any succeeds
- [X] T014 Run the probe; if it fails, fix `pipeline/runner.py` until it passes and record the result in `specs/001-matthew/research.md`

**Checkpoint**: profiles approved and isolation proven. No drafting before this.

## Phase 3: User Story 1 - A complete, traceable English Matthew (P1)

**Goal**: seven independent, traceable drafts, frozen and readable.

**Independent test**: for one passage, seven drafts pass the checker; any verse traces to Greek
tokens; each draft renders as readable Markdown.

- [X] T015 [US1] Write `pipeline/prompts/draft.md`: follow the `koine-translation` skill inside the workspace, fill the given worksheet, follow and update your own term list, run no scripts
- [X] T016 [P] [US1] Add an "isolated drafting" section to `.claude/skills/koine-translation/SKILL.md`: worksheet and aids are provided as files; the runner runs the checks
- [X] T017 [US1] Write `pipeline/draft.py`: for each agent and passage, build the worksheet with the skill's `worksheet.py`, run the turn in its workspace, check with `check_record.py`, return failures to the same agent up to 3 times, then report; skip passing drafts; keep unfinished drafts outside the repository; run each agent's passages in book order, carrying its private term list in its workspace, with the seven agents in parallel
- [X] T018 [US1] Write `pipeline/freeze.py`: require all seven drafts for every passage in scope to pass, copy them to `translations/matthew/drafts/<agent>/chNN/`, write checksums to `translations/matthew/drafts/manifest.json`
- [X] T019 [P] [US1] Write `pipeline/render.py`: Markdown view of each frozen draft (`<passage>.md` beside the JSON) with supplied words, variants and notes visible
- [X] T020 [P] [US1] Write `tests/test_freeze.py`: freeze refuses a missing or failing draft; an edited frozen draft fails the checksum
- [X] T021 [P] [US1] Write `tests/test_passages.py`: every verse covered exactly once

**Checkpoint**: drafts exist and are readable. Not publishable yet.

## Phase 4: User Story 2 - Disagreements and reasons (P2)

**Goal**: compare, go through every verse, debate to a decision, record it all.

**Independent test**: every verse marked "meaning" has opening positions, debate turns, a decision or
disputed mark, a rationale and retained dissent.

- [X] T022 [US2] Write `pipeline/prompts/compare.md` and `pipeline/compare.py`: refuse before freeze; mark identical renderings by script; moderator labels the rest `wording` or `meaning` (criteria in research.md, `meaning` if unsure) and splits each difference in meaning into points with their choices; write `comparison/chNN.json` and `.md` with all seven side by side
- [X] T023 [US2] Write `pipeline/prompts/discuss.md` and `pipeline/discuss.py`: every verse goes to all seven; any translator may challenge a label or add a point; identical verses confirmed; wording-only verses get a moderator proposal and a vote, and without 4 of 7 one more proposal, then the most-voted option (the moderator breaks a tie among the leaders), recorded (the moderator proposes, never votes)
- [X] T024 [US2] Write `pipeline/prompts/debate.md` and `pipeline/debate.py`: one debate per point, in rounds where each position is written from the record up to the previous round, with choice, argument, Greek evidence, profile assumption, changed flag and reason; no round limit; the moderator decides and logs whether an argument is new; stop after at least two rounds when a full round has no change of position and no new argument; 4 of 7 is `agreed`, else `disputed`; warn every tenth round; resume from disk; the maintainer can stop a point (`python -m pipeline discuss --stop C:V:p1`), which marks it `disputed`
- [X] T025 [US2] Write `pipeline/render_discussion.py` to write `discussion/chNN.md` and `translations/matthew/discussion/index.md`, listing disagreements first
- [X] T026 [P] [US2] Write `tests/test_debate.py`: stop rule, majority per point, a 3-2-2 split is disputed, wording-vote fallback and tie, maintainer stop, failed turn not counted, a change without a reason is rejected, resume does not repeat rounds (use a fake runner)
- [X] T027 [P] [US2] Write `tests/test_compare.py`: refuses unfrozen drafts; identical detection

**Checkpoint**: every verse has a decision or a disputed mark.

## Phase 5: User Story 3 - Verification and publication (P3)

**Goal**: AI review, human sign-off, provenance, published files.

**Independent test**: every verse has a review result; every disputed or flagged verse has a choice
and reason; publish fails if anything is missing.

- [X] T028 [US3] Write `pipeline/prompts/finalize.md` and `pipeline/finalize.py`: the moderator composes each verse from the winning choices, adding none of its own, and writes a full record to `translations/matthew/verses/chNN/<passage>.json` (trace, literal, supplied words, ambiguities, variants, notes, aids, self check, points used); check with `check_record.py`; the seven confirm it matches the votes by at least 4 of 7, otherwise compose once more and then flag for sign-off
- [X] T029 [US3] Write `pipeline/prompts/consistency.md` and `pipeline/consistency.py`: list every lemma, name and repeated formula rendered differently across the book; the moderator proposes changes where the difference is not explained by context; the seven vote and 4 of 7 are needed to change; record each change and reason in the verse record and discussion, then recheck the record
- [X] T030 [US3] Write `pipeline/prompts/review.md` and `pipeline/review.py`: a reviewer that drafted nothing checks every final verse record against Greek, apparatus and tags and writes `review/chNN.json`; a flag raising an argument nobody addressed returns the verse to debate once, then it is finalized and reviewed again; remaining flags go to sign-off
- [X] T031 [US3] Write `pipeline/signoff.py`: generate `signoff/chNN.md` with options and empty `Choice:` and `Reason:` for every disputed point and flagged verse; parse it and optional `Override C:V:` blocks (reason required, agreed rendering kept on record); apply choices to the verse record; never overwrite filled answers
- [X] T032 [US3] Write `pipeline/publish.py`: refuse if any decision, verse record, review, sign-off, trace or provenance is missing; write `final/matthew.md` (brackets, disputed marks, footnotes, a link from each divergent verse to its discussion), `final/comparison-report.md`, `final/traces/chNN.json` and `provenance.json`; put the SBLGNT CC BY 4.0 attribution, the source-data notices on every published file, including the Discussion Record
- [X] T033 [P] [US3] Write `pipeline/status.py`: verse state per chapter across 1,071 references
- [X] T034 [P] [US3] Write `tests/test_publish.py`: publish refuses empty sign-off, missing review, or missing verse record; override without a reason rejected; attribution on every output; absent verses appear as notes

**Checkpoint**: the pipeline works end to end.

## Phase 6: Pilot, full run and polish

- [X] T035 Run all tests (`python -m unittest discover tests`) and `worksheet.py --verify`; fix failures
- [ ] T036 Run the pilot on one passage of about 12 verses with `--pilot` (output under `translations/matthew/pilot/`), through draft, freeze, compare, discuss, finalize, consistency, review and sign-off file
- [ ] T037 Write `translations/matthew/pilot/report.md`: run time, usage and rounds per verse, share of verses disputed or flagged, checker failures, aid gaps, projected cost of the full book
- [ ] T038 **MAINTAINER**: sign off the pilot verses, then approve, adjust or stop the full run
- [ ] T039 Apply pilot fixes; if a profile changes, raise its version and get approval again
- [ ] T040 Draft all of Matthew with all seven agents (`python -m pipeline draft`), redrafting the pilot passage from scratch
- [ ] T041 Freeze all drafts; ask the maintainer to commit them before comparison
- [ ] T042 Run compare and discuss for chapters 1 to 28
- [ ] T043 Run finalize for chapters 1 to 28, then the consistency pass over the whole book, then review, and generate sign-off files
- [ ] T044 **MAINTAINER**: complete `translations/matthew/signoff/ch01.md` to `ch28.md`
- [ ] T045 **MAINTAINER, deferred (not a gate)**: choose the translation's licence later (CC BY-SA 4.0 suggested, since traces derive from share-alike tags) and record it in `translations/matthew/`; the repository's `LICENSE` is not the translation's licence
- [ ] T046 Publish, then run the scenarios in `specs/001-matthew/quickstart.md`
- [ ] T047 [P] Write `README.md`: what the translation is, how to read the records, licenses, limits (same model for all agents, apparatus compares editions)

## Dependencies and order

- Setup → Foundational → US1 → US2 → US3 → Phase 6.
- The stories are testable separately with sample files, but real output flows in that order.
- T008, T014, T038 and T044 are gates.
- Full-book drafting (T040) finishes completely before any comparison (T042).

## Parallel opportunities

- Setup: T002, T003, T004, T005.
- Foundational: T009 and T010.
- US1: T016, T019, T020, T021. US2: T026, T027. US3: T033, T034.
- At run time: different agents can draft in parallel (one agent's passages run in book order); `discuss` runs one at a time, and rounds within one verse cannot.

## Implementation strategy

**First milestone**: Phases 1 to 3, run on the pilot passage, give seven readable, traceable drafts.
This is enough to judge translation quality, and nothing is publishable yet.

**Then**: add US2 and US3, run the whole pilot, and stop for the maintainer's decision before the
full book.
