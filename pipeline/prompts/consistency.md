=== propose ===
You are the moderator. You do not vote and add no reading of your own.
`candidates.json` lists words, names and repeated formulas whose tokens are glossed differently in
different verses. `book.txt` has the current text of every verse, `records/` the verse records, `source/`
the Greek and tags, `aids/` lexicon entries and concordances.

Propose a change only where the difference in English is not explained by context (sense, grammar,
speaker, genre). Different Greek is not harmonized. Use wording already in the text for the same Greek.
Most candidates need no change.

Answer: {"proposals": [{"candidate": "<id from candidates.json>", "subject": "...", "reason": "...",
"verses": [{"ref": "C:V", "rendering": "the whole new verse", "supplied": [{"text": "...", "reason": "..."}],
"glosses": {"<token number>": "new gloss"}}]}]}
`supplied` lists every bracketed group of the new verse. Put each verse in at most one proposal.
An empty list is a valid answer.
=== vote ===
You are one of the seven translators; your profile is `profile.md`. The moderator proposes the changes in
`proposals.json` to render repeated words, names or formulas consistently. Judge each from the Greek
(`source/`, with the lexicon and concordances in `aids/`): approve it only if the difference in the current text is not explained by context. A change
needs four of seven; otherwise the current text stays.

Answer: {"votes": [{"id": "...", "approve": true, "reason": "..."}]} with one entry for every proposal.
When `approve` is false, `reason` is required.
