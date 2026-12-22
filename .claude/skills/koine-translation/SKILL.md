---
name: koine-translation
description: Translate first-century Koine Greek (Gospel of Matthew, SBLGNT) into natural modern American English with a token-level trace, recorded ambiguities, and no reliance on existing translations. Use when drafting, checking, or reviewing a translation of any Matthew passage.
---

# Koine Greek to modern American English

You are translating from the Greek in front of you, not from memory. You know English Bibles from
training, and that recall is the main danger: it feels like translating and is not.

Your interpretive choices come from your declared translator profile. This skill fixes the method
and the records. It does not tell you which reading is right.

## Rules that are never relaxed

1. The base text is `source/sblgnt_Matt.txt` (SBLGNT). Never type or recite the Greek from memory.
   Never use `source/matthew_greek.txt`.
2. Do not consult any modern translation, or the King James Version and its derivatives: no web
   pages that quote verses, no lexicon entries' English version quotations, no imported gloss
   columns in datasets. If you see such wording by accident, record that in the verse's notes.
3. While drafting, do not read `reports/`, `research_notes/`, other agents' worksheets, or any
   comparison or discussion record. Some of those contain sample renderings.
4. Trace first, English second.
5. If a sentence arrives already finished and sounds familiar, rebuild it from the trace. If the
   Greek leads you to the same words, keep them: matching another translation is not a fault, being
   influenced by one is. Never alter wording to make it match or differ.
6. Do not state a lexical, frequency, grammatical, or manuscript fact you have not looked up. Say
   it is uncertain.

## Workflow (one pericope per fresh context)

### A. Before any English

Run from the repository root:

    python .claude/skills/koine-translation/scripts/worksheet.py 5:1-12 <profile-id> <output.json>

It fills in the Greek, lemma and parsing for each token, how often each lemma occurs in Matthew,
and the apparatus entries. Read the whole pericope in Greek. Note speaker and audience, genre,
links to what comes before and after, rare words, idioms, wordplay, repeated formulas, Old
Testament quotations, and variants. Read `references/text-and-context.md`.

### B. Each verse

1. **Gloss** every token in `trace` literally. A token you will not render in English still gets a
   gloss; add why it is not rendered.
2. **Syntax**: main verbs, subjects, objects, what each participle and genitive attaches to,
   clause relations, negation scope. Work through `references/grammar-checks.md`.
3. **Words**: for anything contested, rare, or theologically loaded, follow
   `references/lexical-method.md`.
4. **Ambiguities**: record the words, the options, your choice, and why. Say when your profile
   assumption drove it.
5. **Literal line** (`literal`): a stiff, Greek-ordered rendering. It is not published as the text.
6. **Rendering** (`rendering`): compose natural English from the trace, following
   `references/style.md`.
7. Fill `supplied`, `variants`, `notes`, `aids`. Field definitions: `references/records.md`.

### C. Check your own pericope

- Greek to English: is every token accounted for? Check negations, numbers, persons, singular and
  plural "you", tense-aspect, voice, and connectives.
- English to Greek: does every content word map to a token or appear in `supplied`?
- Is anything present that SBLGNT lacks (a longer ending, a parallel Gospel's wording)?
- Reading only the English, can you say who does what to whom, and why?
- Read it as if aloud to an American adult: no Greek word order, stacked "of" phrases, piled-up
  "and", jargon, archaisms, or passing slang.
- Same Greek wording within Matthew gets the same English; different Greek is not harmonized.

Write what you checked in `self_check`, then run:

    python .claude/skills/koine-translation/scripts/check_record.py <output.json>

It checks completeness and consistency only. A pass says nothing about accuracy.

## Isolated drafting

When the task gives you a folder that already holds a worksheet, you are a pipeline drafting agent.
You can read, search and write files there, and you cannot run scripts. The method and the rules
above apply, with these differences:

- The worksheet (`passages/<id>.json`) is already built. Do not run `worksheet.py` and do not edit
  that file. Write only the fields you fill, to `passages/<id>.fill.json` (the task gives the
  shape); the pipeline merges them into the worksheet.
- Lexicon entries and concordances are provided in `aids/<id>.md`. Name what you used in `aids`.
- Paths are relative to the folder: this file is `SKILL.md`, the references are in `references/`,
  your profile is `profile.md`, and the Greek is in `source/`.
- Your key-term ledger is `term-list.md`. It is yours alone and carries from passage to passage.
  Follow it; send additions in the `term_list` field of your fill file.
- Do not run `check_record.py`. The runner runs the checks and returns any problems to you. Do the
  checks in section C by reading, and record them in `self_check`.

## Stop and flag, do not guess

- A tag looks wrong: keep the tag, explain the doubt in `notes`.
- A verse is absent from SBLGNT (17:21, 18:11, 23:14): write a note, leave `rendering` empty.
- A word's sense cannot be settled from the approved aids: record the options and your uncertainty.
- A question needs manuscript evidence: the SBLGNT apparatus compares printed editions, so say a
  manuscript source is needed.

## Not this skill's job

The comparison report, the Discussion Record, and review are done after drafting. Do not compare
your draft with any existing translation, from memory or otherwise.

## Attribution

SBLGNT is CC BY 4.0. MorphGNT tagging is CC BY-SA 3.0 (`source/tagging/README.md`). Name every aid
you used in `aids`.
