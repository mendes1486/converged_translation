# Method and quality assurance: Koine Greek (Matthew) into natural modern American English

Research date: 2026-12-20. Project context read: `.specify/memory/constitution.md` (v1.3.0), `specs/001-matthew/spec.md`, `source/README.md`.
Evidence labels: unmarked = page or PDF text read directly; "(search summary)" = seen only as a search-result summary, so verify before relying on it.

## KQ1. Formal vs functional equivalence, naturalness, and hard cases

### Takeaway
Equivalence is a continuum, and mainstream agency standards allow restructuring form for accuracy while forbidding loss, change, or embellishment of meaning. This project can put the formal layer in the token trace and write the main text in natural English, but it needs explicit, perspective-neutral rules for when a departure from Greek form must be recorded.

### Cited Findings
- Nida drew the formal/dynamic distinction for Bible translation and later preferred the term "functional equivalence" (search summary) — [Wikipedia](https://en.wikipedia.org/wiki/Dynamic_and_formal_equivalence)
- Nida described intermediate grades between the two poles, not a strict either/or (search summary) — [NPTEL module](https://archive.nptel.ac.in/content/storage2/courses/109104050/lecture7/7_3.htm)
- Forum of Bible Agencies International (2017): translate "without loss, change, distortion or embellishment of the meaning of the original text", determined by sound exegesis — [FOBAI principles](https://forum-intl.org/wp-content/uploads/2019/03/FOBAITranslationBasicPrinciplesandProceduresApril2017.pdf)
- Same document: communicate feelings and attitudes as well as information; preserve literary variety (narrative, poetry, prophecy, exhortation); represent historical and cultural context without distortion; allow no political, ideological, social, cultural, or theological agenda to distort — [FOBAI](https://forum-intl.org/wp-content/uploads/2019/03/FOBAITranslationBasicPrinciplesandProceduresApril2017.pdf)
- Same document: restructuring is often necessary because grammar and syntax do not correspond, figurative language often needs changes of form, and a translation may use as many or as few words as the meaning requires — [FOBAI](https://forum-intl.org/wp-content/uploads/2019/03/FOBAITranslationBasicPrinciplesandProceduresApril2017.pdf)
- FOBAI permits reliable translations in other languages as intermediary source texts. **This conflicts with Principle I of this project, which governs.** — [FOBAI](https://forum-intl.org/wp-content/uploads/2019/03/FOBAITranslationBasicPrinciplesandProceduresApril2017.pdf)
- Information implicit for the original audience may be made explicit when the new audience needs it; checkers should not automatically treat this as an error — [unfoldingWord Translation Academy](https://door43.org/u/unfoldingWord/en_ta/v83/04-checking.html)
- Verbal aspect is widely understood as viewpoint and is distinct from tense and Aktionsart, which arises from aspect, lexeme, and context together (search summary) — [Logos](https://www.logos.com/grow/hall-reading-greek-verbs/)
- Greek present-for-past in narrative can signal shifts in narrative dynamics and referent status rather than simply standing in for a past (search summary) — [Cambridge study of tense-switching](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/4B66DA7CC8CFA81360B1A3D621D05A9E/9781009364959int_1-30.pdf/introduction.pdf)
- Gender language: advocates of inclusive rendering argue lexicons gloss *anthropos* as person/human without necessary maleness; critics dispute extending this to singular *adelphos* ("brother"), noting Greek has *adelphe* for "sister" (search summary; both are advocacy sources) — [Ligonier guide](https://learn.ligonier.org/guides/gender-neutral-language), [Bible Researcher](https://bible-researcher.com/adelphos.html), [Themelios article](https://www.thegospelcoalition.org/themelios/article/gender-in-bible-translation-a-crucial-issue-still-mired-in-misunderstanding/)

### Inferences (recommended rules; none dictates an interpretive outcome, so all agent profiles can share them)
- **Two layers.** Trace = formal layer (lemma, morphology, literal gloss). Main text = natural contemporary American English. A departure from form is allowed; an unrecorded departure that changes, adds, or removes meaning is not.
- **Departure ladder.** Try in order, stopping at the first that is both accurate and natural: (a) keep Greek structure; (b) reorder; (c) change grammatical category or split/join sentences; (d) replace an image or idiom with its sense; (e) add explanatory content. (a)-(c) need only the trace; (d) requires a note with the literal form; (e) requires supplied-word marking plus a note, and is preferably a footnote rather than main text.
- **Idioms.** Keep the image if a modern reader would recover the intended sense; otherwise render the sense and record the literal wording. Note that "would recover" is a judgment the profile may answer differently, so record the reason.
- **Ambiguity.** List the grammatically possible readings (genitive function, middle/passive, participle relation, pronoun antecedent, indicative/imperative homographs, preposition or lexical range). Where English can stay open without sounding odd, keep it open; otherwise choose, and note the rejected readings (Principle III). Never put an interpretation in the text as "literal" (Principle III).
- **Wordplay.** Do not force an English pun that changes the sense. Render the meaning and put the Greek sound or word link in a note.
- **Supplied words.** The project needs a written threshold, or agents will mark inconsistently. Proposed: NOT marked = what Greek morphology or syntax already encodes (subject pronoun in a verb ending, "of/to/by" for a case, English auxiliaries, articles required by English). MARKED = any content word, identified referent replacing a pronoun or bare verb subject (e.g., a proper name), implied noun, or explanatory phrase with no Greek token. An implied copula should be marked or not by one stated rule. Each marked item is listed with its reason. Pick one convention (e.g., square brackets) at planning; the SBLGNT Matthew file uses ⸀ ⸂⸃-type variant sigla, so the marking must not be confused with those.
- **Untranslated tokens.** Particles or articles with no English word still get a trace row with a gloss such as "(not rendered: reason)", so omissions are distinguishable from choices.
- **Aspect and narrative.** Record tense-aspect-mood in the trace; do not force "continued/repeatedly" onto every imperfect or present. Historical present: default to English past for natural narrative and record it in the trace; keep a present only with a stated reason. Apply one rule for *kai*/*de*/*idou*-type connectives per pericope: vary or omit for English flow, but never drop a contrast or sequence signal silently.
- **Register.** Match the register of the Greek genre and speaker (plain narrative, dialogue, sermon, parable, quoted Scripture, poetry). Use contractions, if at all, under one stated rule (e.g., possible in dialogue, not in OT citation). Avoid archaisms and also current slang.
- **Inclusive language.** Perspective-neutral procedure: (1) identify the actual referent from context (male, female, mixed, unspecified); (2) note grammatical gender separately from semantic gender; (3) let the profile choose the rendering; (4) if the choice widens or narrows the gender reference relative to the Greek form, record it with the alternative. The method should not preset the answer.
- **Profile-sensitive items** (*kurios*, *christos*, *ekklesia*, *dikaiosune*, *metanoeo*, "kingdom of the heavens", *gehenna*, etc.): the method should require a recorded choice and reason, not supply the gloss.

### Gaps
- Nida and Taber's primary text, and any peer-reviewed Koine study of generic masculines, were not consulted.
- No source found giving a specific recommendation for rendering Matthew's historical presents; no source consulted on *kai*, participles, or genitive categories. The rules above on these are my judgment; a standard grammar (e.g., BDF, Wallace, Runge) should be consulted and named in the notes.
- Septuagint-influenced idiom and Semitisms in Matthew were not researched here.

## KQ2. Translation quality checking practices

### Takeaway
Established practice separates checks by question (accuracy, clarity, naturalness, key terms) and uses people who did not draft, with back translation by someone who cannot see the source. Automatic metrics do not replace expert error annotation.

### Cited Findings
- FOBAI: test with the receptor community that the translation communicates accurately, clearly and naturally, and revise in light of qualified consultant review — [FOBAI](https://forum-intl.org/wp-content/uploads/2019/03/FOBAITranslationBasicPrinciplesandProceduresApril2017.pdf)
- unfoldingWord accuracy questions ask whether anything was added, left out, or changed, comparing against the source — [Translation Academy](https://door43.org/u/unfoldingWord/en_ta/v83/04-checking.html)
- Clarity is checked by people who have not seen the source; naturalness by reading aloud and stopping wherever it does not sound like the listeners' speech, without the source text — [Translation Academy](https://door43.org/u/unfoldingWord/en_ta/v83/04-checking.html)
- Comprehension questions (who, what, when, where, how, why) are put to people new to the passage; repeated trouble on one question triggers revision — [Translation Academy](https://door43.org/u/unfoldingWord/en_ta/v83/04-checking.html)
- Back translation: done by someone who did not work on the translation, does not know the Bible well, and works only from the target text — [Translation Academy](https://door43.org/u/unfoldingWord/en_ta/v83/04-checking.html)
- Key terms: keep a list with the chosen rendering and check each is used and makes sense in every context — [Translation Academy](https://door43.org/u/unfoldingWord/en_ta/v83/04-checking.html)
- A common naturalness error is following source grammar or syntax exactly (search summary) — [unfoldingWord/Wycliffe checking manuals](https://door43.org/u/unfoldingWord/en_ta/v83/04-checking.html)
- MQM (Multidimensional Quality Metrics) as adapted for Ancient Greek used Terminology (accuracy, consistency) and Accuracy (mistranslation, overtranslation, undertranslation, addition, omission), severity Neutral/Minor/Major/Critical; one critical error could fail a passage — [Zainaldin et al. 2026](https://arxiv.org/pdf/2602.24119)
- In that study automated metrics correlated only moderately with expert judgment, only where quality varied widely, and none discriminated among high-quality translations — [Zainaldin et al.](https://arxiv.org/pdf/2602.24119)

### Inferences
- A back translation into Greek is of little value here. The useful analog is a **blind reverse check**: a fresh agent sees only the English of a pericope and states who does what to whom, the logical links, and any unclear wording; a checker compares that with the trace. The reverse-checker will likely know Matthew from training, so tell it to report only what the English says; this is weaker than the human version.
- Use the MQM categories above plus project-specific ones: unmarked supplied word, unrecorded ambiguity or variant, trace/text mismatch, suspected borrowed wording.
- Severity guide: Critical = changes who/what/negation/number/speaker or drops a clause or verse; Major = meaning shift or unrecorded interpretive choice; Minor = awkwardness or small nuance.
- Key-term ledger per agent (not shared before drafts are complete, per Principle II): lemma, default rendering, verses where it differs, reason. Consistency means "same sense, same word unless a reason is recorded", not mechanical matching.
- Synoptic and intra-Matthew repeats: where the Greek wording is identical within Matthew, English should be identical; where Greek differs, English should not be harmonized.
- The drafter should not be the only checker (supported also by the self-bias evidence in KQ3 and required by FR-011).

### Gaps
- No controlled evidence found on whether back translation or read-aloud checks work when an LLM plays the checker.
- FOBAI text does not itself define procedures for ambiguity or key terms.

## KQ3. Empirical evidence on LLMs with Ancient/Koine Greek, and mitigations

### Takeaway
LLMs handle common Greek well and degrade sharply on rare terminology; English Bible text is heavily present in training data, so borrowed wording is a live risk. I found no study measuring Claude on Koine morphology or on translating Matthew, so grounding in tagged data and independent checks are prudent engineering, not proven fixes.

### Cited Findings
- Expert MQM evaluation of 60 translations (Claude, Gemini, ChatGPT) of Galen: mean 95.2/100 on a text with published English translations vs 79.9 on a never-translated text; 5 vs 57 critical errors across 30 translations each — [Zainaldin et al. 2026](https://arxiv.org/pdf/2602.24119)
- Failure was concentrated in two terminology-dense passages; terminology rarity predicted quality (r = -.97). On the harder text 74.7% of errors were terminological; omissions (1.9-2.4%) and additions (3.4-4.7%) were a small share. Failures included wrong or partial terms and uninformative or misleading transliterations — [Zainaldin et al.](https://arxiv.org/pdf/2602.24119)
- The authors judged memorization of published translations likely to play some role but not determinative (lexical-overlap gap persisted; absolute BLEU .13-.36, below verbatim levels) — [Zainaldin et al.](https://arxiv.org/pdf/2602.24119)
- Word alignment, Ancient Greek to English (Homer etc., not NT): Claude 3.5 Sonnet F1 about 0.84-0.85 (AER about 0.15), GPT-4o F1 0.78-0.82. In the 5-shot error analysis, 64 of 138 gold alignments were wrong or partial; 27 involved adverbs/conjunctions and 11 determiners/articles — [Nadel & Crane, Computational Humanities Research](https://doi.org/10.1017/chr.2025.10010)
- Lemmatization/POS tagging of historical Greek (4th- and 15th-century texts, small test set): GPT-4o with 500 examples reached 0.933-0.942 lemmatization and 0.937-0.963 POS accuracy; no Greek-specific error breakdown — [preprint 2602.15753](https://arxiv.org/html/2602.15753)
- Koine intertextuality study: the LLM invented words that were not in the text, errors compounded over successive prompts, and it wrongly labeled common words as rare; its morphological analysis was judged accurate; shorter queries and a 1-3 chapter corpus worked best (no counts for the hallucinations) — [arXiv 2409.01882](https://arxiv.org/html/2409.01882)
- Systematic review: LLM performance on Ancient Greek is weaker than on Latin or Sanskrit, with errors such as inconsistent accentuation and confusion of ancient and modern forms (search summary) — [MDPI review](https://www.mdpi.com/2504-4990/7/3/71)
- Quoting English Bible verses (vendor-authored white paper, 10 models): unassisted exact recall 32.6% for English; 93.0% with the text supplied; accuracy varied by translation and passage. A search summary of the same work gave 47.7% for unassisted recall, so the metric definitions differ or one figure is wrong — [Apologist Project](https://apologistproject.org/scripture-quotation-in-generative-ai)
- Perturbation test on 100 Bible samples found GPT-4o flagged as memorized in 42, 3, or 2 cases depending on threshold; translation version unnamed; detection evidence, not proof — [arXiv 2505.03019](https://arxiv.org/html/2505.03019v1)
- Fine-tuned translation models sometimes emitted memorized English Bible verses instead of translating the input; varying the target versions reduced this (search summary; not chat LLMs) — [NAACL 2024](https://aclanthology.org/2024.naacl-long.253.pdf)
- LLM self-refinement amplifies the model's self-bias (MT tested) — [arXiv 2402.11436](https://arxiv.org/html/2402.11436v2) (search summary)
- Counter-evidence: a single-LLM estimate-then-refine loop (TEaR) improved MT on metrics and MQM (search summary) — [Findings of NAACL 2025](https://aclanthology.org/2025.findings-naacl.218.pdf)
- LLM-generated MQM annotations over-flag compared with humans (search summary) — [CCL 2025](https://aclanthology.org/2025.ccl-1.67.pdf); self-diagnosed errors overlap only weakly with reference annotations (search summary) — [arXiv 2605.13368](https://arxiv.org/pdf/2605.13368)

### Inferences
- Failure modes to name in the skill: (1) recalling an English verse instead of translating; (2) translating a remembered Textus Receptus/Majority or harmonized reading that SBLGNT does not have (watch longer endings, liturgical additions, Synoptic parallels, 17:21, 18:11, 23:14, which are absent from the base file); (3) plausible but wrong parsing or lemma; (4) dropped or smoothed particles, adverbs, articles; (5) confident guesses on rare words and hapaxes; (6) invented frequency or "only here" claims; (7) theological or traditional gloss presented as literal; (8) errors compounding over long sessions.
- Mitigations, in order of expected value:
  1. **Supply the Greek** of the verse from `source/sblgnt_Matt.txt`; never type or recall it.
  2. **Ground morphology in tagged data.** A candidate is the MorphGNT SBLGNT dataset (from my background knowledge; not verified in this research, so check its provenance and licence). Script-generate lemma and parsing; the agent writes only glosses, and flags any disagreement with the tags instead of silently overriding.
  3. **Trace first, English second.** Draft the token trace and a literal gloss line before the readable sentence. No study found that tests interlinear-first drafting for Koine; rationale is that it makes omissions and parsing errors visible.
  4. **Work in small units** (one pericope per fresh context).
  5. **Mechanical checks by script:** every Greek token has a trace row; verse list complete; bracketed words match the supplied-word list; every variant siglum has a note.
  6. **Look up, do not recall,** lexical rarity and concordance facts (count lemmas in the tagged file). Flag rare lemmas for extra scrutiny.
  7. **Independent check** by a different agent against the Greek; treat its flags as hypotheses to verify, given over-flagging. Self-review is a supplement only.
- **Contamination check design.** Principle I forbids consulting modern translations while drafting, and asking a drafter "does this match a published version?" both unreliable and primes recall. The five-consecutive-word test therefore belongs to a separate post-drafting step, ideally a script against lawfully held reference texts run by a non-drafter, reporting only verse numbers and pass/fail so wording never returns to drafters. Without reference texts, the project cannot honestly claim the check was done; say so in provenance.
- A redraft after a failed overlap check should restart from the trace. Short, plain Greek may coincide with published wording by necessity (names, genealogy formulas); the project needs a stated exception rule, since Principle I as written exempts only quoted material.

### Gaps
- No evidence found specifically on LLM translation of Matthew or the Greek NT scored by experts, on Claude's Koine parsing accuracy, or on how much contamination affects fresh Bible translation drafts.
- No study found showing that prompting a model to avoid existing translations actually prevents overlap.
- MorphGNT, Perseus, and other tagged resources were not verified here.

## KQ4. American English usage conventions

### Takeaway
Use standard American spelling, punctuation, and contemporary grammar under one short project style sheet. The main open choice with a cited source is divine-pronoun capitalization, which is a style decision that can signal a perspective, so it should be fixed project-wide.

### Cited Findings
- Chicago style lowercases pronouns for deity while treating capitalization as acceptable for religious readers (search summary; the Q&A page itself redirected to a login) — [Chicago Manual of Style Q&A](https://www.chicagomanualofstyle.org/qanda/data/faq/topics/Pronouns/faq0010.html)
- A quotation inside a quotation takes single quotation marks — [Purdue OWL](https://owl.purdue.edu/owl/general_writing/punctuation/quotation_marks/extended_rules_for_quotation_marks.html)
- Original texts' literary forms (narrative, poetry, prophecy, exhortation) should be represented by functionally similar forms — [FOBAI](https://forum-intl.org/wp-content/uploads/2019/03/FOBAITranslationBasicPrinciplesandProceduresApril2017.pdf)

### Inferences (proposed style sheet; standard US conventions from background knowledge unless cited above)
- American spelling; serial comma; periods and commas inside closing quotation marks; double quotes outer, single inner; for long discourses (chapters 5-7, 10, 13, 18, 24-25) reopen quotation marks on each new paragraph and close only at the end.
- Lowercase deity pronouns (Chicago default), applied identically by all agents so capitalization does not carry an interpretive claim in one draft and not another. Where the referent's divinity is itself disputed, this also avoids prejudging it. Capitalization of titles and terms (son of man, spirit, kingdom) should be flagged when it encodes an interpretation.
- Modern "you"; no "thee/shall" archaisms. Greek distinguishes singular and plural "you" and English does not: record number in the trace and add a note where it matters.
- Singular "they": allow or disallow by one stated rule; record when used to render a Greek masculine singular.
- Money, measures, time: keep the ancient unit or give a plain equivalent under one rule, with a note; do not convert to dollar amounts in the main text.
- Proper names: one spelling list; familiar English forms; record where Greek spellings differ (e.g., genealogy).
- Set poetry and OT citations as indented lines; mark citations consistently.

### Gaps
- The Chicago Manual text on singular "they", quotation punctuation, and current deity-pronoun rule was not accessed; verify before citing as authority.

## KQ5. Step-by-step per-pericope / per-verse workflow and verification checks

### Takeaway
A perspective-neutral method fixes the order of operations, the records, and the checks, and leaves every interpretive choice to the declared profile. This section synthesizes KQ1-KQ4 and the project's constitution and spec.

### Cited Findings
- Project rules: translate only from SBLGNT; no modern translations while drafting; name each aid consulted; flag variants; mark supplied words; token trace per verse; no verse omitted; agents draft independently; reviewer is not a drafter — `.specify/memory/constitution.md` and `specs/001-matthew/spec.md` (local files)
- `source/matthew_greek.txt` is unverified and differs from SBLGNT in 76 verses; it must not be used for drafting — `source/README.md` (local file)
- The SBLGNT apparatus file records readings by edition abbreviation (e.g., WH, Treg, NA28, RP), not by individual manuscripts — `source/sblgnt_Matt_apparatus.txt` (local file)
- Shorter queries worked better for LLM analysis of Koine passages — [arXiv 2409.01882](https://arxiv.org/html/2409.01882)

### Inferences (the recommended procedure)
**Note for planning:** because the apparatus compares editions, notes must not claim manuscript support from it; the spec's edge case about manuscript disagreement needs a separate textual-criticism source. As checked in the files: 6:13 has no doxology in the base text (marked with a ⸀ siglum; read the apparatus entry), and 16:2-3 is in the base text inside ⸂ ⸃, with the apparatus showing WH double-bracketing it.

**Phase A: per pericope, before any English**
1. Load the exact SBLGNT text and apparatus entries, plus tagged morphology if available. Do not rely on memory for the Greek.
2. State pericope boundaries, genre, speaker and addressee, discourse links to what precedes and follows. Read the whole pericope in Greek first.
3. List watch items: variant sigla, rare words, idioms, wordplay, ambiguous constructions, repeated key terms, OT citations, Synoptic-parallel harmonization traps.

**Phase B: per verse**
4. Token trace: surface form, lemma, morphology, literal gloss, one row per token, variant sigla kept.
5. Syntax pass: main verb(s), subjects, objects, what each participle and genitive attaches to, clause relations (purpose, result, cause, condition), negation scope, question type.
6. Ambiguity register: options, choice, rejected alternatives, reason, and the profile assumption if it drove the choice.
7. Literal working line (kept in the trace, not published as the translation).
8. Natural rendering composed from the trace, using the departure ladder. If a sentence "arrives already finished" and sounds familiar, do not trust it: rebuild it from the trace.
9. Record supplied words, untranslated tokens, variants, idioms, wordplay, key-term decisions, aids consulted.

**Phase C: per pericope, after drafting (self-checks)**
10. Accuracy, Greek to English: every token accounted for; negations, numbers, persons, tense-aspect, voice, connectives checked.
11. Addition check, English to Greek: every English content word maps to a token or is marked as supplied.
12. Text-base check: nothing present that SBLGNT lacks.
13. Clarity: reading only the English, answer who/what/to whom/why; list any phrase needing Greek knowledge to parse.
14. Naturalness: read as if aloud to a US adult; flag calqued word order, stacked "of" phrases, repeated "and", jargon, archaisms, anachronistic slang.
15. Consistency: key-term ledger, names, repeated formulas, style sheet.
16. Honesty: no interpretation labeled literal; no unsupported lexical or historical claim; uncertainty stated as uncertainty.

**Phase D: independent verification (not the drafter)**
17. Scripted checks: verse completeness, token coverage, supplied-word list matches markup, every siglum has a note, required note fields present.
18. Separate five-word overlap check (KQ3), returning pass/fail only.
19. Blind reverse check on the English (KQ2).
20. Reviewer checks all divergent verses and a random 10% or more of the rest against the Greek, logging MQM-style category and severity; draw the random sample by script.
21. Failed items are redrafted from the trace and rechecked; record what changed.

**Perspective neutrality rules for the skill text:** no preferred glosses for contested terms; no model renderings of real Matthew verses as examples (they prime identical drafts); identical record formats for all agents; a disagreement check compares meaning, not wording; the skill never says which reading is "correct" for doctrinally or critically disputed points.

**Minimum per-verse record:** reference; Greek; trace rows; rendering; supplied words; ambiguities (options/choice/reason); variants; other notes; aids consulted; self-check result.

### Gaps
- This workflow has not been tested; no study evaluates this combination for Bible translation. A pilot on a few pericopes (a genealogy section, a discourse, a parable, a rare-word passage) would show agent compliance and overlap rates.
- Spec leaves the token-trace format to planning; the fields above are a proposal.
- How to get reference texts for the overlap check lawfully is unresolved and needs the maintainer's decision.
