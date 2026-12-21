# Implementation Plan: Translation of the Gospel of Matthew

**Branch**: `001-matthew` | **Date**: 2026-12-20 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/001-matthew/spec.md`, under
`.specify/memory/constitution.md` v1.7.0

## Summary

Seven translator agents, each with its own frozen profile, translate all of Matthew independently
from SBLGNT. A moderator that never votes compares the drafts. The seven then go through the book
verse by verse to agree a final rendering, voting on each disputed point and debating it for as
long as anyone has something new to say. A whole-book pass checks consistency, an AI reviewer checks every verse, a person
signs off the disputed and flagged ones, and the result is published as Markdown backed by structured data. Every original
draft and every debate turn is kept in the repository.

## Order of work

1. **Profiles**: write the seven profiles; the maintainer approves them; commit them.
2. **Tooling**: passage list, agent workspaces, comparison, debate runner, checks, publisher.
3. **Isolation probe**: confirm a drafting agent cannot read outside its workspace or use the web.
4. **Pilot**: one passage of about 12 verses through every stage. The maintainer reviews quality,
   run time, usage and sign-off effort, and approves before the full run.
5. **Draft**: all seven translate all of Matthew.
6. **Freeze**: all drafts pass the mechanical checks and are committed. No comparison starts before
   this.
7. **Compare**, **discuss and debate**, and **finalize** verse records, chapter by chapter.
8. **Consistency** pass over the whole book.
9. **Review**, **sign off**, **publish**.

## Technical Context

**Language/Version**: Python 3.12, standard library only, for tooling. Markdown and JSON for work
products.

**Primary Dependencies**: Claude Code CLI 2.1.x, run headless (`claude -p`) on `claude-opus-5-5`
for each agent turn;
the `koine-translation` skill and its scripts.

**Storage**: files in this git repository. Draft workspaces live outside the repository until the
freeze.

**Testing**: `check_record.py` for drafts; new checks for comparison, debate, review and publish
completeness; unit tests with `unittest` for the debate stop rule and majority count.

**Target Platform**: the maintainer's Windows 11 machine.

**Project Type**: command-line pipeline producing documents.

**Performance Goals**: none set. The pilot measures time and usage per passage.

**Constraints**: draft independence; no web or modern translations for agents; original drafts
never edited after the freeze; every run can resume from the files on disk.

**Scale/Scope**: 28 chapters, 1,068 verses with text plus 3 absent ones; 7 x 1,068 = 7,476 verse
drafts before any debate.

## Constitution Check

*GATE: passed before research and re-checked after design.*

| Principle | How the design meets it | Result |
|-----------|-------------------------|--------|
| I. Original-language sourcing | Workspaces hold only SBLGNT, apparatus, tags and permitted aids; agents have no web tools | Pass, with the training-data limit the constitution states |
| II. Perspective diversity | Seven profiles, pairwise distinct, committed before drafting; all drafting precedes comparison; separate workspaces | Pass |
| III. Transparent divergence | Ambiguity, variant and supplied-word fields are required and checked | Pass |
| IV. Source-traceable rendering | Token trace for every draft and final verse; AI reviewer checks 100%, above the 10% sample minimum | Pass |
| V. Comparison and provenance | Comparison report precedes discussion; provenance records profile, model, edition, date, reviewers | Pass |
| VI. Discussion record | Every divergent verse has positions, turns, decision and rationale; majority is four of seven on each disputed point | Pass |
| Development workflow | Moderator and reviewer draft nothing; publish step refuses incomplete chapters | Pass |

## Project Structure

### Documentation (this feature)

```text
specs/001-matthew/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/        # file formats and agent roles
└── tasks.md          # created by /speckit-tasks
```

### Repository layout

```text
profiles/                      # seven translator profiles, versioned
pipeline/                      # Python tooling
tests/                         # tooling tests
translations/matthew/
├── passages.json              # fixed pericope boundaries
├── pilot/                     # rehearsal only; never shown to drafting agents
├── drafts/<agent>/chNN/       # each original translation, frozen
├── comparison/chNN.json|md
├── discussion/chNN.json|md    # Discussion Record
├── verses/chNN/               # full record of every final verse
├── review/chNN.json
├── signoff/chNN.md            # the maintainer fills this in
├── provenance.json
└── final/                     # reading text, footnotes, comparison report
```

**Structure Decision**: one flat pipeline package and one data tree per book, so a later book adds
a sibling of `translations/matthew/`.

## Stage design

Run one pipeline command at a time, and in particular one `discuss` run: workspaces are per agent,
not per chapter, so two runs would overwrite each other's files. Within a run the seven agents work
in parallel.

- **Draft**: one fresh headless run per agent per passage. Its workspace holds the profile, skill
  references, a pre-filled worksheet, local aids and its own term list. It can read, search and write
  only there. Each translator drafts passages in book order so the term list carries forward; the
  seven run in parallel.
- **Compare**: the script marks identical renderings; the moderator labels the rest "wording only"
  or "meaning", using "meaning" when unsure. Any translator can challenge a label.
- **Discuss**: every verse goes to all seven. The moderator splits each difference in meaning into
  points. Identical verses are confirmed in one pass. Wording-only verses get a proposal and a
  vote, one retry, then the most-voted option, recorded.
- **Debate**: disputed points run in rounds. Each agent answers the others' arguments from the
  Greek. No round limit. The debate ends when a full round brings no change of position and no new
  argument (the moderator judges and logs why); after at least two rounds, four or more agreeing is
  a majority, otherwise the point is disputed. A warning is shown every ten rounds.
- **Finalize**: the moderator composes each verse from the winning choices, without adding its
  own, and writes the full verse record. The seven confirm it matches the votes.
- **Consistency**: repeated words, names and formulas are checked across the book; changes are
  voted on and recorded.
- **Review**: a reviewer run that drafted nothing checks every verse. A flag with an argument
  nobody addressed returns the verse to debate once, then it is reviewed again. The review is always
  of the current text: a verse whose text changes at sign-off must be reviewed again.
- **Sign-off**: the maintainer picks, with a reason, on disputed points and flagged verses, and may
  overrule any other rendering with a written reason. A flag on text written at sign-off goes back to
  the maintainer as a new `recheck` block, not to debate. Then `review` and `signoff` are run again
  until nothing is left to answer.

## Reference texts in workspaces

SBLGNT (whole New Testament) and the Swete Septuagint, plus the Dodson lexicon and concordances, so
agents can cite usage beyond Matthew.

## Deferred

The licence of the translation, to be chosen later. It does not gate publication: published files say
it is not yet chosen. The repository's MIT `LICENSE` covers the repository, not the translation.
Traces derive from CC BY-SA 3.0 tags and stay under that licence; CC BY-SA 4.0 for everything is the
simple choice, to be confirmed by the maintainer.

## Risks

- **Usage and time**: debate has no limit, so cost cannot be estimated before the pilot.
- **Shared blind spots**: all seven run on the same model. Provenance says so.
- **Conformity**: agents may drift to the majority. Opening positions are kept, and a change needs
  a stated reason.
- **Lexical aids**: without the web, agents have only a short local lexicon, concordances and
  the Greek texts. The pilot shows whether that is enough.
- **Tag license**: traces derive from CC BY-SA 3.0 tags; publish traces under that license.

## Complexity Tracking

No constitution violations.
