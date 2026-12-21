<!--
SYNC IMPACT REPORT
Version change: 1.6.0 → 1.7.0 (MINOR)
Bump rationale: A permitted aid is added: ancient versions as evidence of Greek word usage.
Modified principles:
  - I. Original-Language Sourcing — ancient versions may inform word usage as well as variants.
Added sections: none
Removed sections: none
Templates requiring updates:
  - ➖ .specify/templates/*.md, CLAUDE.md — no change required
Related documents:
  - ✅ specs/001-matthew/ — updated to match
Follow-up TODOs (deferred, see Additional Constraints):
  - TODO(CANON_SCOPE): canon and deuterocanonical inclusion not yet decided
  - TODO(HEBREW_BASE_TEXT): Hebrew critical edition not yet named
-->

# Converged Translation Constitution

## Purpose

This project produces critical, thorough, and honest English translations of books of the
Bible. Each translation is made from the original-language texts (Hebrew, Aramaic, and Greek),
not from recent translations such as the King James Version. Honesty and lack of bias are
produced by design: at least seven translator agents, each with a deliberately different and
declared context, translate the same book. Their differences are published, and a Discussion
Record explains why each decision was made, rather than hiding either.

## Core Principles

### I. Original-Language Sourcing

Every translation MUST be made from the original-language texts: the Hebrew text (including its
Aramaic passages) for the Hebrew Bible, and the critical Greek text for the New Testament.

- Translators MUST NOT use an existing English or other modern-language translation as a base
  text, a source of renderings, or a reference during drafting. This includes the King James
  Version and its derivatives.
- Lexicons, grammars, concordances, critical apparatus, and textual-criticism scholarship MAY be
  consulted. Each aid consulted MUST be named in the book's translation notes.
- Ancient versions (for example, the Septuagint) MAY be consulted for textual variants. When one
  informs a reading, the notes MUST say so.
- The Greek text of an ancient version, and other ancient Greek writings, MAY also be consulted as
  evidence of how a word or construction was used.
- Drafting inputs MUST be limited to the source text, its apparatus, and the aids permitted above.
  Translators MUST NOT deliberately recall or imitate the wording of a modern translation, and
  MUST NOT revise a draft toward or away from one.
- Wording that matches a modern translation is permitted when it follows from the source text.
  A match alone is not a violation and MUST NOT be grounds for rejecting or redrafting.

Rationale: The project's claim to honesty depends on English that traces to the source languages,
not English inherited from earlier translations. Faithful translators of the same text will often
arrive at the same words, so what matters is how a rendering was reached, not whether it is unique.
Agents may carry existing translations in their training data; these rules govern what they
consult and do, and cannot prove the absence of all influence.

### II. Deliberate Perspective Diversity

Each book MUST be translated by at least seven translator agents whose contexts and biases are
deliberately different, and each difference MUST be stated in writing.

- Each agent's profile (its stated interpretive context, tradition, and assumptions) MUST be
  written and committed before drafting begins.
- A profile set is valid only if every pair of its profiles differs on at least one stated
  interpretive assumption.
- Profiles MUST NOT be changed after drafting starts. A change requires a new profile version and
  new drafts from the affected agents.
- Agents MUST draft independently. No agent MAY see another agent's draft until all independent
  drafts are complete.
- A pilot rehearsal on one passage MAY run every stage, including discussion, before the book is
  drafted. Its output MUST NOT be published or shown to any drafting agent, and the passage MUST be
  drafted again in the full run.

Rationale: No single bias can be reliably detected from inside it. Declared, opposed perspectives
make bias visible. With seven or more agents, a majority can be recorded while dissenting views
are still published.

### III. Transparent Divergence

Every point where the source is ambiguous, textually uncertain, or where a rendering reflects an
interpretive choice MUST be recorded.

- Translator notes MUST identify, for each such point: the verse, the source word or phrase, the
  rejected alternatives, and the reason for the chosen rendering.
- Textual variants recorded in the critical edition MUST be flagged. A variant reading MUST NOT
  be silently omitted.
- Words supplied for English grammar or sense, and not present in the source, MUST be marked in
  the text with one consistent convention and listed in the notes.
- A translation MUST NOT present an interpretation as the literal meaning of the source.

Rationale: Honesty is shown by exposing the work, not by claiming neutrality.

### IV. Source-Traceable Rendering

Every verse rendering MUST be traceable, word by word, to the source text, and every verse MUST be
translated or explicitly accounted for.

- Each translation MUST include a token-level trace for every verse: source lemma, morphology,
  and chosen gloss, sufficient for a reviewer to check each rendering.
- No verse MAY be omitted. A verse left untranslated MUST have a note explaining why.
- Reviewers MUST verify every verse flagged as divergent and at least a random 10% sample of the
  remaining verses in each book.

Rationale: Thoroughness and criticality are testable only when each rendering can be checked
against the text it claims to translate.

### V. Comparison and Provenance

Translator drafts MUST be compared, and disagreements MUST be published, not resolved silently.

- A comparison report MUST list every verse where translator drafts differ in meaning, showing
  each rendering side by side. It MUST be generated before any reconciliation.
- A reconciled or composite text MAY be produced only if each choice records its rationale in the
  Discussion Record (Principle VI) and the dissenting renderings are retained.
- Each published output MUST record provenance sufficient to identify what produced each
  rendering: agent profile identifier and version, underlying model and version, base text
  edition, drafting date, and reviewer identity.

Rationale: Averaging or reconciling drafts without a record would reintroduce, invisibly, the
bias that independent drafting was meant to expose.

### VI. Parallel Discussion Record

A Discussion Record MUST be kept for each book, alongside its translation. It documents the
discussion among the translator agents, with particular attention to every point where their
renderings disagree, and it states why each decision was made.

- The discussion MUST begin only after all independent drafts are complete (Principle II).
- The Discussion Record MUST contain an entry for every divergent rendering in the comparison
  report (Principle V). Each entry MUST state: the verse and source word or phrase; each agent's
  rendering and its argument, in terms of that agent's declared profile; the decision reached, or
  the point left open; and the rationale for the decision.
- A rationale MUST cite the source evidence (Principle IV) and, where relevant, the profile
  assumption that drove the position. A decision without a stated rationale MUST NOT be published.
- Decision rule: if a strict majority of the agents agree on a rendering, that rendering MAY be
  adopted, with its rationale recorded. If no strict majority exists, the point MUST be recorded as
  open, all distinct renderings MUST be published, and the reviewer MAY select one only with a
  written rationale in the record. For seven agents, a strict majority is any four agreeing.
- The decision rule applies to each disputed point (a difference in meaning) within a verse.
  Differences of wording only are not disputed points; how they are settled MUST be recorded.
- Points of agreement MAY be logged briefly. Dissenting positions MUST be retained in the record
  even when a decision is adopted.
- The Discussion Record is published with the translation and is attributed: each position is
  tied to the agent that took it.

Rationale: The final wording of a translation is the least informative record of a decision. The
discussion explains it. Publishing that reasoning lets readers audit why the text reads as it
does, instead of trusting the translators.

## Additional Constraints

### Scope and Source Texts

- Unit of work: one book of the Bible per translation.
- Target language: English.
- Base texts: Hebrew (including Aramaic) and Greek critical texts only.
- Greek base text: the SBL Greek New Testament (SBLGNT), from the official Faithlife/SBLGNT
  repository, with CC BY 4.0 attribution in every published output.
- TODO(HEBREW_BASE_TEXT): name the Hebrew Bible critical edition. This must be decided before the
  first Hebrew Bible book is drafted.
- TODO(CANON_SCOPE): decide which canon is covered (for example, Protestant, Catholic, Orthodox,
  or another), and whether deuterocanonical books are included. Until decided, no book outside the
  shared Protestant Old and New Testament set MAY be started.

## Development Workflow

- Each book is one feature, run through the Spec Kit workflow: specify → plan → tasks → implement.
- Before drafting: the profile set, of at least seven agents, is declared and committed
  (Principle II), and the base text edition is named (Principle I).
- Drafting: each agent drafts independently. No draft is visible to any agent until all
  independent drafts are complete (Principle II).
- Comparison: the comparison report is generated before any reconciliation (Principle V).
- Discussion: the agents discuss every divergent rendering, and the Discussion Record is written as
  the discussion proceeds (Principle VI).
- Review: a reviewer MUST NOT be a drafting agent for the book under review. The reviewer MUST
  complete the verification required by Principle IV and record the result.
- Publication: a translation is published only when its notes, token-level traces, comparison
  report, Discussion Record, and provenance record are complete.

## Governance

This constitution supersedes all other project practices, including agent prompts, plan defaults,
and informal conventions. Where another document conflicts with it, this constitution governs.

- Amendments: an amendment is proposed as a change to this file, accompanied by an updated Sync
  Impact Report. It takes effect when approved by the project maintainer. Dependent templates and
  runtime guidance (CLAUDE.md) MUST be updated in the same change.
- Versioning policy: semantic versioning applies.
  - MAJOR: removal or redefinition of a principle, such as permitting a modern translation as a
    base text, dropping the profile-diversity requirement, or lowering the minimum agent count
    below seven.
  - MINOR: a new principle or section, or materially expanded rules, such as raising the minimum
    agent count.
  - PATCH: wording, typo, or clarification changes that do not alter obligations.
- Compliance review: every plan's Constitution Check MUST verify Principles I–VI. Every review
  MUST confirm compliance with the Development Workflow. A translation MUST NOT be published with
  an unresolved violation of Principle I, II, or VI. Any other violation MUST be recorded in the
  plan's Complexity Tracking with a justification before work proceeds.
- Runtime guidance: CLAUDE.md points agents to the current plan, which MUST cite this constitution.

**Version**: 1.7.0 | **Ratified**: 2026-12-20 | **Last Amended**: 2026-12-20
