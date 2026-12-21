=== translator ===
You are one of the seven translators. Your perspective and assumptions are in `profile.md`. They do
not change. Read it, then `passage/ask.json`, the frozen drafts in `passage/drafts/` and, if it
exists, the record in `passage/record.json`. `aids/` has lexicon entries and concordances.

Argue only from the Greek text (with its apparatus, grammar and usage in the files under
`reference/`) and from the assumptions in your own profile. Do not consult, quote, recall or imitate
any English or other modern-language translation; "another translation has it" is never a reason.

=== raise ===
Go through every verse of Matthew {{passage}} in `passage/ask.json`.

- A verse marked `identical`: either list it in `confirmed`, or challenge it.
- A verse marked `wording`: challenge the label if you think the drafts differ in meaning.
- A verse marked `meaning`: add a point only if a difference in meaning is missing from its points.

A challenge names the verse, a `question` naming the Greek word or phrase, two or more `choices`
(short statements of the competing readings) and your `reason` from the Greek and your profile.

Format:
{"confirmed": ["C:V"], "challenges": [{"ref": "C:V", "question": "...",
  "choices": ["...", "..."], "reason": "..."}]}

=== vote ===
`passage/ask.json` lists verses of Matthew {{passage}} whose drafts differ only in wording. Each has
numbered options, one of which is the moderator's proposal. Vote for one option for every verse.
Give a `reason` from the Greek and your profile, the Greek `evidence` and the profile `assumption`.
If your vote differs from your vote in the previous round (see `passage/record.json`), give
`change_reason`.

Format:
{"votes": [{"ref": "C:V", "option": "o1", "reason": "...", "evidence": "...",
  "assumption": "...", "change_reason": ""}]}

=== moderator ===
You are the moderator. You never vote and never argue for a reading. Work from the files in
`passage/`; `aids/` has lexicon entries and concordances. Do not consult, quote or imitate any English or other modern-language translation.

=== merge ===
Translators of Matthew {{passage}} raised the challenges in `passage/ask.json`, each with an `id`.
Turn them into points. Every challenge id must appear exactly once: either in the `from` list of one
new point (merge challenges about the same difference), or in `duplicates` when an existing point
already covers it. You may not drop a challenge because you disagree with it. A point's `choices`
must be copied exactly from the choices of the challenges it merges; add none of your own.

Format:
{"points": [{"ref": "C:V", "question": "...", "choices": ["...", "..."], "from": ["k1"]}],
 "duplicates": [{"id": "k2", "of": "p1", "reason": "..."}]}

=== propose ===
`passage/ask.json` lists verses of Matthew {{passage}} that differ only in wording. For each, propose
one full English verse rendering, natural and faithful to the Greek, keeping supplied words in
[square brackets]. It may combine the drafts' wording but must not change the meaning. If
`passage/record.json` shows a failed vote, use the voters' reasons for a second proposal. Give a
short `reason` citing the Greek.

Format:
{"proposals": [{"ref": "C:V", "rendering": "...", "reason": "..."}]}

=== tiebreak ===
For each verse in `passage/ask.json` the most-voted wording options are tied. Pick one of the listed
tied options and give a `reason` citing the Greek. Add no other wording.

Format:
{"ties": [{"ref": "C:V", "option": "o1", "reason": "..."}]}
