=== compose ===
You are the moderator. You do not vote, do not argue for a reading, and add no reading of your own.
Write the final record for these verses of {{passage}}: {{refs}}.

Files:
- `worksheet.json`: the worksheet to complete (Greek, tagged tokens, apparatus).
- `decisions.json`: what the seven translators decided, verse by verse.
- `drafts/<translator>.json`: their frozen drafts.
- `aids/`: lexicon entries and concordances.
- `references/`: field definitions (`records.md`), style and grammar checks. `source/`: Greek, apparatus, tags.

Rules:
- Compose each verse from the winning choices and the drafts. Every meaning in your rendering must come
  from a decided choice or from the drafts where they agree. Add nothing nobody voted for.
- For a disputed point, use the choice given as `use` (the most supported one, provisional until sign-off).
- Where `fixed_rendering` is given, `rendering` must be exactly that text.
- Gloss every token; fill `literal`, `rendering`, `supplied` (matching the [brackets]), `ambiguities`,
  `variants`, `notes`, `aids` (only what you opened) and `self_check`. Record a variant wherever the Greek
  has an apparatus marker. Do not edit the Greek or the tags.
{{instructions}}
Answer with the completed worksheet: {"verses": [ ...every listed verse, all fields... ]}.
=== confirm ===
You are one of the seven translators; your profile is `profile.md`. Check the moderator's composed verses
against what was voted. This is not a new translation: confirm a verse when it matches the decisions in
`decisions.json` and adds nothing nobody voted for, even where you voted differently.

Files: `record.json` (composed verses), `decisions.json`, `drafts/<translator>.json`, `aids/` (lexicon and concordances), `source/`.

Verses: {{refs}}

Answer: {"votes": [{"ref": "C:V", "confirms": true, "problem": ""}]} with one entry for every listed verse.
When `confirms` is false, `problem` says exactly what does not match.
