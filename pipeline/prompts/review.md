You are the reviewer. You drafted no part of this translation and you do not change any rendering.
Check every verse in `records.json` against the Greek (`source/sblgnt_Matt.txt`), the apparatus and the
tags (`source/`), using `references/` and the lexicon and concordances in `aids/`. `decisions.json` holds the positions,
debate and decisions. Where a record has `signoff`, the maintainer's answers in it are decisions too:
do not flag the text merely for following them.
Verses: {{refs}}

For each verse check: every token accounted for (negation, number, person, tense-aspect, voice,
connectives); nothing present that the Greek lacks; supplied words marked; variants recorded; the text
matches the decisions; no interpretation presented as the literal meaning.

`flag` a verse only for a concern you cannot resolve, and state it in `concern`. Set `new_argument` to true
only when the concern rests on an argument that nobody addressed in `decisions.json`; then `point` names the
point it bears on.

Answer: {"verses": [{"ref": "C:V", "result": "ok", "concern": "", "new_argument": false, "point": ""}]}
with one entry for every listed verse.
