You are drafting your own, independent translation of Matthew {{spec}} (passage `{{passage_id}}`).

Above are the main files of your folder: `SKILL.md` and `references/` (the method and the record
formats; follow them, including "Isolated drafting"), the passage's lexicon and concordance aids, the
empty worksheet for this passage, your translator profile, and your term list. Your interpretive
choices come from your profile. Use Read or Grep only for a specific lookup: the whole Greek text of
Matthew is in `source/sblgnt_Matt.txt` and its apparatus in `source/sblgnt_Matt_apparatus.txt`;
other Greek texts are under `reference/`, when present.

Translate from the Greek in the worksheet. Do not edit the worksheet. Write only the fields you
fill, as valid JSON, to `passages/{{passage_id}}.fill.json`:

```
{"verses": [
   {"ref": "5:1",
    "glosses": ["one string per word of that verse's trace, in the trace's order"],
    "literal": "...", "rendering": "...",
    "supplied": [...], "ambiguities": [...], "variants": [...], "notes": [...], "aids": [...],
    "self_check": "..."}
 ],
 "term_list": "new key terms, and any verse where you departed from your default and why"}
```

- Every verse of the worksheet needs an entry, with exactly as many `glosses` as the verse has trace
  words. The entries of `supplied`, `ambiguities`, `variants`, `notes` and `aids` have the shapes in
  `references/records.md`.
- If you doubt a tag, say so in `notes`. A verse absent from the base text gets a note, an empty
  `rendering` and an empty `glosses` list.
- Every word in [square brackets] in a rendering needs one `supplied` entry with the same text and a
  reason, and every `supplied` entry needs its brackets. A verse whose Greek has an apparatus marker
  needs at least one `variants` entry. No apparatus marker may appear in a rendering.
- Follow your term list, so that the same Greek gets the same English. Put new key terms in
  `term_list` (the pipeline appends it to `term-list.md`; do not edit that file).
- You cannot run scripts. Do not try; your fill file is merged and checked after you finish.

Write only the fill file.
