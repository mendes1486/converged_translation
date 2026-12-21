# Feature Specification: Translation of the Gospel of Matthew

**Feature Branch**: `001-matthew`

**Created**: 2026-12-20

**Status**: Draft

**Input**: Translate the Gospel of Matthew from the original Greek into English, under the Converged Translation Constitution (v1.7.0), using at least seven translator agents with declared, distinct perspectives, a comparison report, and a Discussion Record.

## Clarifications

### Session 2026-12-20

- Q: How are drafts checked against modern translations? → A: No overlap check. Matching wording is permitted; modern translations must not be used or influence the translation.
- Q: How many translator agents? → A: Seven (the constitution now sets at least seven).
- Q: Which translator perspectives? → A: Seven: historical-critical, Second Temple Jewish context, Catholic, Eastern Orthodox, Protestant evangelical, secular classicist, and literary (narrative and style).
- Q: What does the reading text show when there is no majority? → A: The agents first debate thoroughly to try to reach a majority. If none results, a person picks one rendering at sign-off with a written reason; the verse is marked disputed and the alternatives are footnoted.
- Q: What form does the finished product take? → A: Files in the repository: readable Markdown for the text and reports, with structured data behind them.
- Q: Is debate limited, and which verses are discussed? → A: No round limit; agents debate as much as needed. They go through every verse to put together the final translation.
- Q: Who is the reviewer? → A: Both. An AI agent that did no drafting checks first, then a person gives final sign-off on disputed and flagged verses.
- Q: What must four of seven agree on? → A: Each disputed point separately (a word, tense, referent and so on); the verse is then composed from the winning choices.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Read a complete, source-traceable English Matthew (Priority: P1)

A reader or scholar opens the translation of Matthew and reads all 28 chapters in English. Any verse can be traced back to the Greek words it renders, and any point where the Greek is uncertain or a word has been supplied is visibly marked.

**Why this priority**: This is the core deliverable. Without a complete, traceable text, none of the other stories has anything to attach to.

**Independent Test**: Pick any verse at random, follow its token-level trace to the Greek source words, and confirm that each English word or phrase has a recorded gloss. Confirm that the notes flag every recorded textual variant in that verse.

**Acceptance Scenarios**:

1. **Given** the published translation, **When** a reader opens Matthew 1 through 28, **Then** every verse is either translated or explicitly accounted for with a note.
2. **Given** any verse, **When** a reviewer views its trace, **Then** each rendered English word or phrase shows its source lemma, morphology, and chosen gloss.
3. **Given** a verse where the critical edition records a variant reading, **When** a reader views that verse, **Then** the variant is flagged and not silently omitted.

---

### User Story 2 - See where translators disagree and why the text reads as it does (Priority: P2)

A reader who wants to understand a contested verse opens the comparison report and sees each translator agent's rendering side by side. They then open the Discussion Record to see the argument behind each position and the stated reason for the final decision.

**Why this priority**: This is what makes the translation's honesty checkable. It depends on User Story 1 existing first.

**Independent Test**: Choose any verse listed in the comparison report. Confirm that it has a Discussion Record entry showing every agent's rendering, the decision or open status, and a rationale that cites Greek evidence.

**Acceptance Scenarios**:

1. **Given** the published translation, **When** a reader looks up a verse where the agents' renderings differ in meaning, **Then** the comparison report shows all of them side by side.
2. **Given** a divergent verse with an adopted decision, **When** a reader opens the Discussion Record, **Then** the record shows the decision, its rationale, and the dissenting positions.
3. **Given** a divergent verse with no majority after debate, **When** a reader opens the verse, **Then** it shows the rendering a person picked, is marked disputed, footnotes the other renderings, and the record shows the debate and the reason for the pick.

---

### User Story 3 - Verify that the translation meets its own standards (Priority: P3)

An AI reviewer that did not draft any part of the book checks the verses against the Greek. A person then gives final sign-off on the disputed and flagged verses. Both outcomes are recorded. The published translation carries a provenance record that identifies what produced each rendering.

**Why this priority**: Verification is what lets a reader trust the first two stories. It is needed before publication but depends on the first two stories' artifacts.

**Independent Test**: Read the review record. Confirm that every verse has a recorded AI check by a reviewer that is not a drafting agent, that every disputed and flagged verse has a person's sign-off, and that the provenance record names the profiles, model, base edition, drafting date, and both reviewers.

**Acceptance Scenarios**:

1. **Given** a completed draft, **When** review is finished, **Then** every verse has a recorded AI check and every disputed or flagged verse has a person's sign-off.
2. **Given** the published translation, **When** a reader looks at its provenance record, **Then** it names the agent profiles and versions, the underlying model and version, the base text edition, the drafting date, and both the AI and human reviewers.

---

### Edge Cases

- A verse where the text is substantially disputed, such as the Lord's Prayer doxology (6:13) or the signs-of-the-times passage (16:2–3), is flagged with its variant and the alternative readings, not presented as settled.
- A rare Greek word that appears only once in the New Testament has no established gloss. The notes must say so, and each agent's chosen gloss is recorded.
- On some point, no choice is shared by a strict majority of agents (four of seven), for example a three, two, two split after debate. A person picks one with a written reason, the verse is marked disputed, and all other distinct renderings are footnoted.
- An agent's draft happens to match the wording of a modern English translation. It stands if it follows from the Greek and no translation was consulted or deliberately imitated.
- A verse in which the English requires words not present in the Greek (for example, to form a complete English sentence). Those words are marked in the text and listed in the notes.
- A reviewer who drafted part of Matthew is assigned to review that part. The assignment is rejected and reassigned.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The translation MUST cover all 28 chapters of Matthew, with every verse translated or explicitly accounted for in a note.
- **FR-002**: Every verse MUST include a token-level trace (source lemma, morphology, chosen gloss) that a reviewer can check against the source.
- **FR-003**: The translation MUST be made from the SBL Greek New Testament (SBLGNT), using the copy and apparatus recorded in `source/README.md`, with CC BY 4.0 attribution in every published output.
- **FR-004**: The translation MUST NOT use any existing English or other modern-language translation as a base text, a source of renderings, or a reference during drafting.
- **FR-005**: Each book MUST be drafted by at least seven translator agents, each with a committed profile that differs from every other profile on at least one stated interpretive assumption.
- **FR-006**: Each agent MUST draft independently. No agent MAY see another agent's draft until all independent drafts are complete.
- **FR-007**: Textual variants recorded in the critical edition MUST be flagged in the text and in the notes. Words supplied for English sense, and not present in the Greek, MUST be marked with one consistent convention and listed in the notes.
- **FR-008**: A comparison report MUST show every verse where the agents' drafts differ in meaning, with each rendering side by side.
- **FR-009**: A Discussion Record MUST contain an entry for every divergent verse, stating each agent's rendering and argument, the decision reached or the open status, and the rationale, citing Greek evidence and the relevant profile assumption.
- **FR-010**: Before any disputed point is declared without a majority, the agents MUST debate it: each answers the others' arguments from the Greek evidence, for at least two rounds. There is no round limit. Debate ends when a full round brings no change of position and no new argument; the moderator decides whether an argument is new and records why. The agents MUST go through every verse, not only divergent ones, to put together the final translation. An agent changes position only for a stated reason; profiles do not change. The Discussion Record MUST keep each agent's opening position, final position and reason for any change. The maintainer MAY stop the debate on a point, which marks it disputed. A failed or interrupted run MUST NOT count as a position.
- **FR-011**: An AI reviewer that did no drafting MUST check every verse against the Greek, record the result, and flag any verse with an unresolved concern. A person who did no drafting MUST then sign off every disputed and every flagged verse. The person MAY overrule any other rendering only with a written reason, keeping the agreed rendering on record.
- **FR-012**: Each published output MUST include a provenance record naming the agent profiles and versions, the underlying model and version, the base text edition, the drafting date, and both reviewers.
- **FR-013**: The translation MUST NOT be published until its notes, token-level traces, comparison report, Discussion Record, and provenance record are complete.
- **FR-014**: The English MUST be natural contemporary English that remains faithful to the Greek. The literal detail (Greek lemma, morphology, and a literal gloss) MUST be carried in the token-level traces (FR-002), so the readable text does not hide how each rendering was reached.
- **FR-015**: Majority (four of seven) is taken on each disputed point, and the verse is composed from the winning choices. Where debate yields no majority on a point, a person MUST pick one choice at sign-off with a written reason. The verse MUST be marked as disputed, the other choices MUST appear in a footnote, and the point MUST stay recorded as open. Differences of wording only are settled by a vote; without a majority the moderator proposes once more, then the option with most votes is used and recorded. If the most-voted wording options tie, the moderator picks among them and records the tiebreak. If four of seven do not confirm that a composed verse matches the votes, it is composed once more and then flagged for sign-off.
- **FR-016**: The published work MUST be files in this repository: readable Markdown for the translation text, notes, comparison report and Discussion Record, backed by structured data for the traces and provenance. A website or print edition is out of scope for this feature.
- **FR-017**: Every final verse MUST have its own complete record: token trace, supplied words, ambiguities, variants, notes and aids consulted, meeting the same checks as a draft.
- **FR-018**: Before review, the whole book MUST be checked for consistent rendering of repeated words, names and formulas. Any change MUST be recorded with its reason and confirmed by a vote. A change needs four of seven; otherwise the current text stays.
- **FR-019**: Every published output MUST carry the SBLGNT attribution and the licence notices of the data it derives from. The licence of the translation itself will be chosen later; publication does not wait for it, and until then published files say it is not yet chosen.

### Key Entities

- **Verse**: One numbered verse of Matthew. Has a Greek source text, one or more agent renderings, a final rendering or an open status, and zero or more notes.
- **Token Trace**: A record for one Greek word in a verse, with its lemma, morphology, and the English gloss chosen.
- **Translator Profile**: An agent's declared interpretive context, tradition, and assumptions, with a version. Committed before drafting.
- **Agent Rendering**: One translator agent's draft of a verse, with its argument in terms of its profile.
- **Disputed Point**: One difference in meaning within a verse, with its choices, positions and outcome.
- **Final Verse Record**: The agreed rendering with its own trace, supplied words, ambiguities, variants, notes and aids.
- **Discussion Record Entry**: The record for one divergent verse, covering the renderings, the decision or open status, and the rationale.
- **Provenance Record**: The record of what produced each rendering: profiles, model, base edition, drafting date, and reviewers.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All 28 chapters of Matthew are present, and 100% of verses are either translated or explicitly accounted for in a note.
- **SC-002**: 100% of verses have a token-level trace that a reviewer can check against the Greek.
- **SC-003**: 100% of divergent verses appear in the comparison report and have a Discussion Record entry with a stated rationale or an open status.
- **SC-004**: 100% of verses have a recorded AI reviewer check and 100% of disputed and flagged verses have a person's sign-off, with zero unresolved violations of Principles I, II, or VI.
- **SC-005**: A reader can go from any divergent verse in the translation to its full decision rationale, without consulting anything outside the published work.

## Assumptions

- Matthew is the only book in scope for this feature. Later books will each become their own feature.
- The target language is English.
- Matthew is part of the shared Protestant Old and New Testament set, so the open canon-scope question (TODO(CANON_SCOPE) in the constitution) does not block this feature.
- The base text is SBLGNT (see FR-003). Textual variants are identified from its apparatus.
- Translator, moderator and reviewer agents all run on Claude Opus 5.5 (`claude-opus-5-5`).
- Pronouns for God and Jesus are lowercase. Contractions are allowed in dialogue, not in Old Testament quotations.
- Seven translator agents are used, one for each perspective below. Each profile's stated assumptions are written and committed during planning, before any drafting starts.
  1. Historical-critical: what the words meant in their first-century setting.
  2. Second Temple Jewish context: Matthew read within the Judaism of its time.
  3. Catholic interpretive tradition.
  4. Eastern Orthodox interpretive tradition.
  5. Protestant evangelical interpretive tradition.
  6. Secular classicist: Matthew treated like any other Koine text.
  7. Literary reader: narrative, structure and style.
- An AI reviewer and a person, neither of whom drafted any part of Matthew, are available for verification.
- Matching a modern translation is not itself a fault. No overlap check is run (Principle I of the constitution).
- The per-verse token-trace format is defined during planning, not in this specification.

## Specification Quality Checklist

The checklist is at `specs/001-matthew/checklists/requirements.md`. All items pass.
