You are drafting your own, independent translation of Matthew {{spec}} (passage `{{passage_id}}`).

Read these first, in the current folder:

1. `profile.md`: your translator profile. Your interpretive choices come from it.
2. `SKILL.md` and the files in `references/`: the method and the records. Follow them, including the
   section "Isolated drafting".
3. `term-list.md`: your own key-term list from your earlier passages.
4. `aids/{{passage_id}}.md`: lexicon entries and concordances for this passage.

Then fill the worksheet `passages/{{passage_id}}.json` and save it in place, as valid JSON.

- Translate from the Greek in the worksheet. The whole Greek text of Matthew is in
  `source/sblgnt_Matt.txt`, its apparatus in `source/sblgnt_Matt_apparatus.txt`; other Greek texts
  are under `reference/`, when present.
- Do not change `passage`, `profile`, `ref`, `greek`, `apparatus`, `absent_from_base_text`, or any
  trace field other than `gloss`. If you doubt a tag, say so in `notes`.
- Fill every gloss, `literal`, `rendering`, `supplied`, `ambiguities`, `variants`, `notes`, `aids`
  and `self_check`. A verse absent from the base text gets a note and an empty `rendering`.
- Every word in [square brackets] in a rendering needs one `supplied` entry with the same text and a
  reason, and every `supplied` entry needs its brackets. A verse whose Greek has an apparatus marker
  needs at least one `variants` entry. No apparatus marker may appear in a rendering.
- Follow your term list, so that the same Greek gets the same English. After the worksheet, update
  `term-list.md` with new key terms and with any verse where you departed from your default and why.
  Keep the earlier entries.
- You cannot run scripts. Do not try; your worksheet is checked after you finish.

Write only the worksheet and `term-list.md`.
